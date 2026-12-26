import asyncio
import time

import httpx

from modules.crawler import CrawlConfig
from modules.crawler.crawler import crawl
from modules.scope.models import Scope, TargetRule

TARGET_SCOPE = Scope(targets=[TargetRule(host="target.test")])

HOME = """<html><body>
<a href="/about">about</a>
<a href="http://elsewhere.test/x">offsite</a>
<form action="/login" method="post"></form>
<script src="/app.js"></script>
</body></html>"""

ABOUT = '<html><body><a href="/">home</a></body></html>'

APP_JS = (
    b'fetch("/api/v1/users?role=admin");'
    b'location = "/login?r=" + x + "&m=o";'
    b'const u = "/api/orders/" + id;'
)

SITE = {
    "/": (HOME, "text/html"),
    "/about": (ABOUT, "text/html"),
    "/login": ("bad credentials", "text/html"),
    "/app.js": (APP_JS.decode(), "application/javascript"),
}


def site_handler(request: httpx.Request) -> httpx.Response:
    body, content_type = SITE.get(request.url.path, ("not found", "text/html"))
    status = 200 if request.url.path in SITE else 404
    return httpx.Response(status, text=body, headers={"content-type": content_type})


def site_transport() -> httpx.MockTransport:
    return httpx.MockTransport(site_handler)


def config(**overrides) -> CrawlConfig:
    base = {
        "start_url": "http://target.test/",
        "scope": TARGET_SCOPE,
        "max_depth": 3,
        "max_pages": 500,
        "max_duration_s": 10.0,
        "rate_per_sec": 1000.0,
        "concurrency": 5,
    }
    base.update(overrides)
    return CrawlConfig(**base)


async def test_full_crawl_discovers_html_and_js_endpoints():
    result = await crawl(config(), transport=site_transport())
    urls = [endpoint.url for endpoint in result.endpoints]

    assert "http://target.test/about" in urls
    assert "http://target.test/app.js" not in urls  # a bundle is read, not a target
    assert "http://target.test/login" in urls
    assert "http://target.test/api/v1/users?role=admin" in urls
    assert result.stopped_reason == "exhausted"
    assert len(urls) == len(set(urls)), "endpoints must be deduped"


async def test_runtime_built_routes_are_reported_but_not_fetched():
    result = await crawl(config(), transport=site_transport())
    by_url = {endpoint.url: endpoint for endpoint in result.endpoints}

    # canonical URLs sort query params, so the recorded form is normalised
    assert "http://target.test/login?m=o&r=EXPR" in by_url
    assert "http://target.test/api/orders/EXPR" in by_url
    assert all("EXPR" not in request.url for request in result.requests)


async def test_offsite_links_never_enter_the_result():
    result = await crawl(config(), transport=site_transport())
    assert all("elsewhere.test" not in endpoint.url for endpoint in result.endpoints)
    assert all("elsewhere.test" not in request.url for request in result.requests)


async def test_form_method_is_recorded():
    result = await crawl(config(), transport=site_transport())
    by_url = {endpoint.url: endpoint for endpoint in result.endpoints}
    assert by_url["http://target.test/login"].method == "POST"


async def test_max_pages_stops_the_crawl():
    result = await crawl(config(max_pages=1), transport=site_transport())
    assert result.pages_fetched == 1
    assert result.stopped_reason == "max_pages"


async def test_depth_zero_stays_on_the_start_page():
    result = await crawl(config(max_depth=0), transport=site_transport())
    assert result.pages_fetched == 1
    assert [endpoint.source for endpoint in result.endpoints] == ["seed"]
    assert result.stopped_reason == "exhausted"


async def test_every_fetch_is_logged():
    result = await crawl(config(), transport=site_transport())
    assert len(result.requests) == result.pages_fetched
    assert all(request.status is not None for request in result.requests)


async def test_transport_errors_are_logged_not_raised():
    def boom(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    result = await crawl(config(), transport=httpx.MockTransport(boom))
    assert result.pages_fetched == 1
    assert result.requests[0].error is not None
    assert result.stopped_reason == "exhausted"


async def test_rate_limit_spaces_requests():
    started = time.perf_counter()
    await crawl(config(rate_per_sec=20.0, concurrency=4), transport=site_transport())
    elapsed = time.perf_counter() - started
    # 5 fetches at 20/s cannot finish faster than 4 gaps of 50ms.
    assert elapsed >= 0.19, f"limiter did not throttle: {elapsed:.3f}s"


async def test_time_budget_stops_the_crawl():
    async def slow_handler(request: httpx.Request) -> httpx.Response:
        await asyncio.sleep(0.05)
        return site_handler(request)

    # Budget starts after robots.txt, so give the crawl room for one page.
    result = await crawl(
        config(max_duration_s=0.06, concurrency=5), transport=httpx.MockTransport(slow_handler)
    )
    assert result.stopped_reason == "time_budget"
    assert result.pages_fetched == 1
