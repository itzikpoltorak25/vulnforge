import asyncio
import time

import httpx
import pytest

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fuzzer import fuzz
from modules.scope.models import Scope, TargetRule

LAB_SCOPE = Scope(targets=[TargetRule(host="t.test")])

PAGES = {
    "/admin": "admin panel content here",
    "/admin.php": "php admin panel",
    "/config.php": "config file contents",
}
NOT_FOUND = "not found"


def site_handler(request: httpx.Request) -> httpx.Response:
    path = request.url.path
    if path in PAGES:
        return httpx.Response(200, text=PAGES[path], headers={"content-type": "text/html"})
    return httpx.Response(404, text=NOT_FOUND, headers={"content-type": "text/html"})


def wildcard_handler(request: httpx.Request) -> httpx.Response:
    return httpx.Response(200, text="single page app shell", headers={"content-type": "text/html"})


def make_config(tmp_path, words="admin\nmissing\nnope\n", **overrides) -> FuzzConfig:
    wordlist = tmp_path / "words.txt"
    wordlist.write_text(words, encoding="utf-8")
    base = {
        "targets": ["http://t.test/"],
        "wordlist": wordlist,
        "scope": LAB_SCOPE,
        "rate_per_sec": 1000.0,
        "max_requests": 100,
        "max_duration_s": 10.0,
        "concurrency": 5,
        "calibration_samples": 3,
    }
    base.update(overrides)
    return FuzzConfig(**base)


def transport(handler=site_handler) -> httpx.MockTransport:
    return httpx.MockTransport(handler)


async def test_finds_hidden_paths_and_filters_the_noise(tmp_path):
    result = await fuzz(make_config(tmp_path), transport=transport())

    assert [hit.url for hit in result.hits] == ["http://t.test/admin"]
    assert result.hits[0].status == 200
    assert result.filtered == 2
    assert result.stopped_reason == "exhausted"


async def test_wildcard_app_produces_no_hits(tmp_path):
    result = await fuzz(make_config(tmp_path), transport=transport(wildcard_handler))

    assert result.hits == []
    assert result.filtered == 3


async def test_every_request_is_logged(tmp_path):
    result = await fuzz(make_config(tmp_path), transport=transport())

    assert result.requests_sent == len(result.requests)
    assert result.requests_sent == 6  # 3 calibration probes + 3 words
    assert all(request.status is not None for request in result.requests)


async def test_max_requests_is_a_hard_stop(tmp_path):
    result = await fuzz(make_config(tmp_path, max_requests=4), transport=transport())

    assert result.requests_sent == 4
    assert result.stopped_reason == "max_requests"


async def test_time_budget_is_a_hard_stop(tmp_path):
    async def slow_handler(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0.05)
        return site_handler(request)

    result = await fuzz(
        make_config(tmp_path, max_duration_s=0.01), transport=transport(slow_handler)
    )

    assert result.stopped_reason == "time_budget"
    assert result.hits == []


async def test_extensions_are_requested(tmp_path):
    result = await fuzz(
        make_config(tmp_path, words="admin\nconfig\n", extensions=["php"]),
        transport=transport(),
    )

    urls = [hit.url for hit in result.hits]
    assert "http://t.test/admin.php" in urls
    assert "http://t.test/config.php" in urls


async def test_calibration_can_be_disabled(tmp_path):
    result = await fuzz(make_config(tmp_path, calibration_samples=0), transport=transport())

    assert result.requests_sent == 3
    assert result.filtered == 0
    assert len(result.hits) == 3


async def test_multiple_targets_get_their_own_baseline(tmp_path):
    result = await fuzz(
        make_config(tmp_path, targets=["http://t.test/api", "http://t.test/v2"]),
        transport=transport(),
    )

    assert result.targets == ["http://t.test/api", "http://t.test/v2"]
    assert result.requests_sent == 12  # 2 directories x (3 probes + 3 words)


async def test_rate_limit_spaces_requests(tmp_path):
    started = time.perf_counter()
    await fuzz(
        make_config(tmp_path, rate_per_sec=20.0, max_requests=100),
        transport=transport(),
    )
    elapsed = time.perf_counter() - started
    # 6 requests at 20/s cannot finish faster than 5 gaps of 50ms.
    assert elapsed >= 0.24, f"limiter did not throttle: {elapsed:.3f}s"


@pytest.mark.parametrize("missing", ["rate_per_sec", "wordlist", "scope"])
def test_only_rate_wordlist_and_scope_are_required(tmp_path, missing):
    kwargs = {
        "targets": ["http://t.test/"],
        "wordlist": tmp_path / "words.txt",
        "scope": LAB_SCOPE,
        "rate_per_sec": 10.0,
        "max_requests": 100,
        "max_duration_s": 10.0,
    }
    del kwargs[missing]
    with pytest.raises(ValueError, match=missing):
        FuzzConfig(**kwargs)


async def test_no_request_cap_is_the_default(tmp_path):
    result = await fuzz(make_config(tmp_path, max_requests=None), transport=transport())

    assert result.requests_sent == 6
    assert result.stopped_reason == "exhausted"


async def test_runs_until_the_wordlist_ends_by_default(tmp_path):
    result = await fuzz(
        make_config(tmp_path, max_duration_s=None, max_requests=None),
        transport=transport(),
    )

    assert result.stopped_reason == "exhausted"
    assert (result.words_done, result.words_total) == (3, 3)


async def test_words_accounting_shows_partial_runs(tmp_path):
    full = await fuzz(make_config(tmp_path), transport=transport())
    assert (full.words_done, full.words_total) == (3, 3)

    cut = await fuzz(make_config(tmp_path, max_requests=5), transport=transport())
    assert cut.stopped_reason == "max_requests"
    assert cut.words_done < cut.words_total


def test_non_http_target_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="http"):
        make_config(tmp_path, targets=["ftp://t.test/"])
