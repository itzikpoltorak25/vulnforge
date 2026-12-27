"""Fetch documents with a real browser, everything else over plain HTTP.

An SPA ships an empty shell, so its surface only appears after the app runs.
A bundle is the opposite: rendering it gives Chromium's wrapper around the
text, not the JavaScript, so raw files stay on the HTTP path.

Scope: every browser subresource passes through `_guard` before it goes out,
and the HTTP side keeps its own `ScopeTransport`. Two doors, one rule.
"""

import time
from urllib.parse import urlsplit

from aiolimiter import AsyncLimiter
from playwright.async_api import Browser, BrowserContext, Page, async_playwright

from modules.crawler.config import CrawlConfig
from modules.crawler.fetcher import (
    DOCUMENT_SUFFIXES,
    MAX_BODY_BYTES,
    STATIC_SUFFIXES,
    FetchedPage,
    Fetcher,
)
from modules.crawler.models import RequestLog
from modules.crawler.robots import Robots
from modules.scope.transport import OutOfScope, ScopeTransport

NETWORK_IDLE_MS = 3_000  # SPAs that poll never go idle; settle or move on


def _is_document(url: str) -> bool:
    """A browser renders documents. Files go over plain HTTP."""
    last = urlsplit(url).path.rsplit("/", 1)[-1].lower()
    suffix = last[last.rfind(".") :] if "." in last else ""
    return suffix in DOCUMENT_SUFFIXES


class BrowserFetcher:
    """Renders documents in Chromium; hands files to the HTTP fetcher."""

    def __init__(self, config: CrawlConfig):
        self._config = config
        self._scope = config.scope
        self._denied: list[str] = []
        self._disallowed: list[str] = []
        self._current: str | None = None
        self.robots: Robots | None = None
        self._http = Fetcher(config, transport=ScopeTransport(config.scope))
        self._limiter = AsyncLimiter(1, 1.0 / config.rate_per_sec)
        self._playwright = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    @property
    def denied(self) -> list[str]:
        return self._denied + self._http.denied

    @property
    def disallowed(self) -> list[str]:
        return self._disallowed

    async def __aenter__(self) -> "BrowserFetcher":
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(headless=True)
        self._context = await self._browser.new_context(
            user_agent=self._config.user_agent, ignore_https_errors=True
        )
        await self._context.route("**/*", self._guard)
        self._page = await self._context.new_page()
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._http.aclose()
        if self._browser is not None:
            await self._browser.close()
        if self._playwright is not None:
            await self._playwright.stop()

    async def _guard(self, route) -> None:
        url = route.request.url
        if not url.startswith(("http://", "https://")):
            await route.continue_()  # data:, blob:, about: — nothing leaves
            return
        verdict = self._scope.allows(url)
        if not verdict.allowed:
            self._denied.append(f"{url} — {verdict.reason}")
            await route.abort()
            return
        if url == self._current:  # the seed is fetched because you asked for it
            await route.continue_()
            return
        path = urlsplit(url).path.lower()
        if path.endswith(STATIC_SUFFIXES):
            await route.abort()  # a render asset is not worth the bytes
            return
        if self.robots is not None and not self.robots.allows(url):
            self._disallowed.append(url)
            await route.abort()
            return
        async with self._limiter:
            await route.continue_()

    async def fetch(self, url: str, *, depth: int = 0) -> tuple[FetchedPage, RequestLog]:
        if not _is_document(url):
            return await self._http.fetch(url, depth=depth)

        assert self._page is not None, "use BrowserFetcher as an async context manager"
        # Chromium follows a 30x itself and Playwright never routes the new
        # request, so resolve the chain under the scope gate first.
        try:
            await self._http.resolve(url)
        except OutOfScope:
            fetched = FetchedPage(
                url=url,
                final_url=url,
                status=None,
                content_type="",
                text=None,
                error="out of scope: redirect target",
            )
            return fetched, RequestLog(
                url=url,
                status=None,
                duration_ms=0.0,
                bytes=0,
                depth=depth,
                error=fetched.error,
            )

        seen: list[tuple[str, str]] = []
        page = self._page
        self._current = url
        started = time.perf_counter()
        size = 0

        def remember(request) -> None:
            seen.append((request.url, request.method))

        page.on("request", remember)
        try:
            async with self._limiter:
                response = await page.goto(
                    url, wait_until="domcontentloaded", timeout=self._config.timeout_s * 1000
                )
                try:
                    await page.wait_for_load_state("networkidle", timeout=NETWORK_IDLE_MS)
                except Exception:  # noqa: BLE001 - a busy SPA is not a failure
                    pass
            html = await page.content()
            size = len(html)
            status = response.status if response is not None else None
            headers = response.headers if response is not None else {}
            fetched = FetchedPage(
                url=url,
                final_url=page.url,
                status=status,
                content_type=headers.get("content-type", "text/html"),
                text=html[:MAX_BODY_BYTES],
                discovered=seen,
            )
        except Exception as exc:  # noqa: BLE001 - one dead page must not end the crawl
            fetched = FetchedPage(
                url=url,
                final_url=url,
                status=None,
                content_type="",
                text=None,
                error=f"{type(exc).__name__}: {exc}",
                discovered=seen,
            )
        finally:
            page.remove_listener("request", remember)
            self._current = None

        log = RequestLog(
            url=url,
            status=fetched.status,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
            bytes=size,
            depth=depth,
            error=fetched.error,
        )
        return fetched, log
