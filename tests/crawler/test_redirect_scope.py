"""A 302 to another host must not be followed, browser or not."""

import httpx

from modules.crawler.browser import BrowserFetcher
from modules.crawler.config import CrawlConfig
from modules.crawler.fetcher import Fetcher
from modules.scope.models import Scope, TargetRule
from modules.scope.transport import ScopeTransport

SCOPE = Scope(targets=[TargetRule(host="target.test")])


def config() -> CrawlConfig:
    return CrawlConfig(
        start_url="http://target.test/go", scope=SCOPE, max_duration_s=5.0, rate_per_sec=1000.0
    )


def elsewhere() -> tuple[httpx.MockTransport, list[str]]:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if request.url.path == "/go":
            return httpx.Response(302, headers={"location": "http://other.test/landed"})
        return httpx.Response(200, text="ok", headers={"content-type": "text/html"})

    return httpx.MockTransport(handler), seen


async def test_the_http_fetcher_refuses_the_hop():
    base, seen = elsewhere()
    fetcher = Fetcher(config(), transport=ScopeTransport(SCOPE, base=base))

    page, _ = await fetcher.fetch("http://target.test/go")

    assert page.error is not None
    assert all("other.test" not in url for url in seen)
    assert any("other.test" in note for note in fetcher.denied)


class NoGoto:
    url = ""

    async def goto(self, *args: object, **kwargs: object) -> None:
        raise AssertionError("the browser navigated into an out-of-scope redirect")


async def test_the_browser_never_navigates_on_a_redirect_out_of_scope():
    base, seen = elsewhere()
    fetcher = BrowserFetcher(config())
    fetcher._http = Fetcher(config(), transport=ScopeTransport(SCOPE, base=base))
    fetcher._page = NoGoto()

    page, _ = await fetcher.fetch("http://target.test/go")

    assert page.error is not None
    assert all("other.test" not in url for url in seen)
