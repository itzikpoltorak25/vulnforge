"""The fuzzer refuses an out-of-scope target instead of spending a wordlist on it."""

import httpx

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.fuzzer import fuzz
from modules.scope.models import Scope, TargetRule


def lab_scope() -> Scope:
    return Scope(targets=[TargetRule(host="127.0.0.1", ports=[3000], schemes=["http"])])


def make_config(tmp_path, targets: list[str]) -> FuzzConfig:
    wordlist = tmp_path / "words.txt"
    wordlist.write_text("admin\nlogin\n", encoding="utf-8")
    return FuzzConfig(
        targets=targets,
        wordlist=wordlist,
        rate_per_sec=1000.0,
        max_duration_s=5.0,
        calibration_samples=2,
    )


async def test_out_of_scope_target_stops_the_whole_run(tmp_path):
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(404, text="nope")

    result = await fuzz(
        make_config(tmp_path, ["http://127.0.0.1:8888"]),
        scope=lab_scope(),
        transport=httpx.MockTransport(handler),
    )

    assert result.stopped_reason == "out_of_scope"
    assert result.requests_sent == 0
    assert result.hits == []
    assert seen == []
    assert "8888" in result.denied[0]


async def test_one_bad_target_refuses_the_batch(tmp_path):
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(404, text="nope")

    result = await fuzz(
        make_config(tmp_path, ["http://127.0.0.1:3000", "http://evil.test/"]),
        scope=lab_scope(),
        transport=httpx.MockTransport(handler),
    )

    assert result.stopped_reason == "out_of_scope"
    assert seen == []  # the good target is not scanned either
    assert len(result.denied) == 1


async def test_scope_is_checked_before_the_wordlist_is_touched(tmp_path):
    config = FuzzConfig(
        targets=["http://127.0.0.1:8888"],
        wordlist=tmp_path / "does-not-exist.txt",
        rate_per_sec=10.0,
    )

    result = await fuzz(config, scope=lab_scope())

    assert result.stopped_reason == "out_of_scope"


async def test_in_scope_target_runs_normally(tmp_path):
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(404, text="nope")

    result = await fuzz(
        make_config(tmp_path, ["http://127.0.0.1:3000"]),
        scope=lab_scope(),
        transport=httpx.MockTransport(handler),
    )

    assert result.stopped_reason == "exhausted"
    assert result.requests_sent == 4  # 2 calibration + 2 words
    assert result.denied == []
