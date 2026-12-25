"""Scope is enforced before the first packet, not after."""

import httpx

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.scope.models import Scope, TargetRule

IN_SCOPE = "http://127.0.0.1:3000"
OUT_OF_SCOPE = "http://127.0.0.1:8888"


def lab_scope() -> Scope:
    return Scope(targets=[TargetRule(host="127.0.0.1", ports=[3000], schemes=["http"])])


def config(url: str) -> CrawlConfig:
    return CrawlConfig(start_url=url, max_pages=20, max_duration_s=5.0, rate_per_sec=1000.0)


def recording_handler(seen: list[str], body: str = "<html><a href='/a'>a</a></html>"):
    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, text=body, headers={"content-type": "text/html; charset=utf-8"})

    return handler


async def test_out_of_scope_seed_refuses_before_any_request():
    seen: list[str] = []
    result = await crawl(
        config(OUT_OF_SCOPE),
        scope=lab_scope(),
        transport=httpx.MockTransport(recording_handler(seen)),
    )

    assert result.stopped_reason == "out_of_scope"
    assert result.requests == []
    assert result.pages_fetched == 0
    assert result.endpoints == []
    assert seen == []  # nothing left the process
    assert "8888" in result.denied[0]


async def test_in_scope_seed_still_crawls():
    seen: list[str] = []
    result = await crawl(
        config(IN_SCOPE), scope=lab_scope(), transport=httpx.MockTransport(recording_handler(seen))
    )

    assert result.stopped_reason == "exhausted"
    assert seen
    assert result.denied == []


async def test_off_host_link_is_recorded_neither_as_endpoint_nor_request():
    body = "<html><a href='http://evil.test/x'>x</a><a href='/a'>a</a></html>"
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, text=body, headers={"content-type": "text/html"})

    result = await crawl(
        config(IN_SCOPE), scope=lab_scope(), transport=httpx.MockTransport(handler)
    )

    urls = [endpoint.url for endpoint in result.endpoints]
    assert f"{IN_SCOPE}/a" in urls
    assert not any("evil.test" in url for url in urls)
    assert not any("evil.test" in url for url in seen)


async def test_off_host_redirect_is_denied_not_followed():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if request.url.path == "/":
            return httpx.Response(302, headers={"location": "http://evil.test/landing"})
        return httpx.Response(200, text="should not be reached")

    result = await crawl(
        config(IN_SCOPE), scope=lab_scope(), transport=httpx.MockTransport(handler)
    )

    assert not any("evil.test" in url for url in seen)
    assert any("evil.test" in note for note in result.denied)
    assert result.requests and result.requests[0].error is not None
