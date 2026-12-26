"""The crawl loop accepts any fetcher, and records what a page requests itself."""

import httpx

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.crawler.fetcher import FetchedPage
from modules.crawler.models import RequestLog
from modules.scope.models import Scope, TargetRule

LAB = Scope(targets=[TargetRule(host="target.test")])
BASE = "http://target.test"


def config() -> CrawlConfig:
    return CrawlConfig(start_url=f"{BASE}/", scope=LAB, max_duration_s=5.0, rate_per_sec=1000.0)


class FakeBrowser:
    """Stands in for the Chromium fetcher: same seam, canned pages."""

    def __init__(self, pages: dict[str, FetchedPage]):
        self.pages = pages
        self.fetched: list[str] = []
        self.denied: list[str] = []
        self.disallowed: list[str] = []
        self.robots = None

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        return None

    async def fetch(self, url: str, *, depth: int = 0) -> tuple[FetchedPage, RequestLog]:
        self.fetched.append(url)
        page = self.pages.get(url) or FetchedPage(
            url=url, final_url=url, status=404, content_type="text/html", text=None
        )
        return page, RequestLog(url=url, status=page.status, depth=depth)


def rendered(discovered: list[tuple[str, str]], text: str = "<html></html>") -> FetchedPage:
    return FetchedPage(
        url=f"{BASE}/",
        final_url=f"{BASE}/",
        status=200,
        content_type="text/html",
        text=text,
        discovered=discovered,
    )


async def test_requests_a_page_makes_itself_are_reported_but_not_refetched():
    fetcher = FakeBrowser({f"{BASE}/": rendered([(f"{BASE}/rest/products/search?q=x", "GET")])})

    result = await crawl(config(), fetcher=fetcher)

    endpoints = {endpoint.url: endpoint for endpoint in result.endpoints}
    found = endpoints[f"{BASE}/rest/products/search?q=x"]
    assert found.source == "browser"
    assert found.method == "GET"
    assert result.pages_fetched == 1  # only the page itself was requested
    assert fetcher.fetched == [f"{BASE}/robots.txt", f"{BASE}/"]


async def test_post_calls_keep_their_method_and_are_not_replayed():
    fetcher = FakeBrowser({f"{BASE}/": rendered([(f"{BASE}/rest/user/login", "POST")])})

    result = await crawl(config(), fetcher=fetcher)

    endpoints = {endpoint.url: endpoint for endpoint in result.endpoints}
    assert endpoints[f"{BASE}/rest/user/login"].method == "POST"
    assert result.pages_fetched == 1


async def test_off_host_calls_and_assets_are_dropped():
    fetcher = FakeBrowser(
        {
            f"{BASE}/": rendered(
                [
                    ("https://evil.test/beacon", "POST"),
                    (f"{BASE}/styles.css", "GET"),
                    (f"{BASE}/api/user", "GET"),
                ]
            )
        }
    )

    result = await crawl(config(), fetcher=fetcher)

    urls = [endpoint.url for endpoint in result.endpoints]
    assert not any("evil.test" in url for url in urls)
    assert not any(url.endswith(".css") for url in urls)
    assert f"{BASE}/api/user" in urls


async def test_duplicate_calls_collapse_to_one_endpoint():
    same = (f"{BASE}/rest/basket/1", "GET")
    fetcher = FakeBrowser({f"{BASE}/": rendered([same, same, same])})

    result = await crawl(config(), fetcher=fetcher)

    urls = [endpoint.url for endpoint in result.endpoints]
    assert urls.count(f"{BASE}/rest/basket/1") == 1


async def test_a_dead_page_still_reports_what_it_managed_to_request():
    dead = rendered([(f"{BASE}/rest/captcha", "GET")])
    dead.status = 500
    dead.text = None
    fetcher = FakeBrowser({f"{BASE}/": dead})

    result = await crawl(config(), fetcher=fetcher)

    assert f"{BASE}/rest/captcha" in [endpoint.url for endpoint in result.endpoints]


async def test_browser_denials_are_carried_into_the_result():
    fetcher = FakeBrowser({f"{BASE}/": rendered([])})
    fetcher.denied.append("http://127.0.0.1:8888/ — no target rule matches")

    result = await crawl(config(), fetcher=fetcher)

    assert result.denied == fetcher.denied


async def test_the_http_fetcher_is_still_the_default():
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        return httpx.Response(200, text="<html>hi</html>", headers={"content-type": "text/html"})

    result = await crawl(config(), transport=httpx.MockTransport(handler))

    assert seen == [f"{BASE}/robots.txt", f"{BASE}/"]  # no browser involved
    assert result.pages_fetched == 1
