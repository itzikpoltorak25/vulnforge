"""The fuzz loop: walk a wordlist under each target directory, bounded."""

import asyncio
import time
from collections.abc import Callable
from urllib.parse import quote

import httpx

from modules.fuzzer.calibrate import Baseline, build_baseline
from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fetcher import Client
from modules.fuzzer.models import FuzzResult, Hit, StopReason
from modules.fuzzer.wordlist import load_words
from modules.scope.transport import ScopeTransport

PROGRESS_EVERY_S = 5.0


def _blocked(result: FuzzResult, config: FuzzConfig, deadline: float) -> StopReason | None:
    if config.max_requests is not None and result.requests_sent >= config.max_requests:
        return "max_requests"
    if time.monotonic() >= deadline:
        return "time_budget"
    return None


async def fuzz(
    config: FuzzConfig,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
    progress: Callable[[str], None] | None = None,
) -> FuzzResult:
    targets = [target.rstrip("/") for target in config.targets]
    scope = config.scope
    result = FuzzResult(targets=targets)

    for target in targets:
        verdict = scope.allows(target)
        if not verdict.allowed:
            result.denied.append(f"{target} — {verdict.reason}")
    if result.denied:
        result.stopped_reason = "out_of_scope"
        return result
    guard = ScopeTransport(scope, transport) if transport is not None else None

    words = load_words(config.wordlist, extensions=config.extensions)
    result.words_total = len(words) * len(targets)

    stopped: StopReason = "exhausted"
    started = time.monotonic()
    last_report = started
    deadline = (
        float("inf") if config.max_duration_s is None else time.monotonic() + config.max_duration_s
    )

    def charge(logs: list) -> None:
        for log in logs:
            result.requests.append(log)
        result.requests_sent += len(logs)

    async with Client(config, transport=guard) as client:
        for target in targets:
            stop = _blocked(result, config, deadline)
            baseline = Baseline()
            if stop is None and config.calibration_samples:
                cap = config.max_requests
                if cap is not None and result.requests_sent + config.calibration_samples > cap:
                    stop = "max_requests"
                else:
                    baseline, logs = await build_baseline(
                        client, target, config.calibration_samples
                    )
                    charge(logs)
            if stop is not None:
                stopped = stop
                break

            index = 0
            while index < len(words):
                stop = _blocked(result, config, deadline)
                if stop is not None:
                    stopped = stop
                    break

                size = config.concurrency
                if config.max_requests is not None:
                    size = min(size, config.max_requests - result.requests_sent)
                batch = words[index : index + size]
                index += len(batch)
                result.words_done += len(batch)

                fetched = await asyncio.gather(
                    *(client.get(f"{target}/{quote(word.lstrip('/'), safe='/')}") for word in batch)
                )
                for response, log in fetched:
                    result.requests.append(log)
                    result.requests_sent += 1
                    if response.status is None:
                        continue
                    if baseline.is_wildcard(response):
                        result.filtered += 1
                        continue
                    result.hits.append(
                        Hit(url=response.url, status=response.status, length=response.length)
                    )

                now = time.monotonic()
                if progress is not None and now - last_report >= PROGRESS_EVERY_S:
                    last_report = now
                    elapsed = now - started
                    rate = result.words_done / elapsed if elapsed else 0.0
                    progress(
                        f"{result.words_done}/{result.words_total} words "
                        f"({result.words_done / result.words_total:.0%}) "
                        f"{rate:.0f} req/s, {int(elapsed)}s duration"
                    )
            if stopped != "exhausted":
                break

    result.stopped_reason = stopped
    if guard is not None:
        result.denied.extend(guard.denied)
    result.denied.extend(client.denied)
    return result
