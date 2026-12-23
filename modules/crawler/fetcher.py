"""Rate-limited HTTP fetching.

This is the seam a browser fetcher would replace later without touching the
crawl loop.
"""

import time
from dataclasses import dataclass

import httpx
from aiolimiter import AsyncLimiter

from modules.crawler.config import CrawlConfig
from modules.crawler.models import RequestLog

MAX_BODY_BYTES = 5_000_000  # minified bundles and fat HTML pages get truncated
TEXTUAL_PREFIXES = ("text/", "application/json", "application/xml", "application/javascript")


@dataclass(slots=True)
class FetchedPage:
    url: str
    final_url: str
    status: int | None
    content_type: str
    text: str | None
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and self.status < 400


def _is_textual(content_type: str) -> bool:
    base = content_type.split(";")[0].strip().lower()
    return any(base.startswith(p) for p in TEXTUAL_PREFIXES)


class Fetcher:
    def __init__(self, config: CrawlConfig, *, transport: httpx.AsyncBaseTransport | None = None):
        self._client = httpx.AsyncClient(
            headers={"User-Agent": config.user_agent},
            timeout=config.timeout_s,
            follow_redirects=True,
            transport=transport,
        )
        # shortcut: one limiter for the whole crawl, single in-scope host assumed.
        # Expressed as 1 request per 1/rate seconds: aiolimiter's default burst
        # would let the whole rate through at once, which is not what "5 req/s"
        # should mean against someone else's server.
        self._limiter = AsyncLimiter(1, 1.0 / config.rate_per_sec)

    async def __aenter__(self) -> "Fetcher":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def fetch(self, url: str, *, depth: int = 0) -> tuple[FetchedPage, RequestLog]:
        started = time.perf_counter()
        page: FetchedPage
        size = 0

        try:
            async with self._limiter:
                response = await self._client.get(url)
            size = len(response.content)
            content_type = response.headers.get("content-type", "")
            text = None
            if _is_textual(content_type) and size <= MAX_BODY_BYTES:
                text = response.text
            page = FetchedPage(
                url=url,
                final_url=str(response.url),
                status=response.status_code,
                content_type=content_type,
                text=text,
            )
        except httpx.HTTPError as exc:
            page = FetchedPage(
                url=url,
                final_url=url,
                status=None,
                content_type="",
                text=None,
                error=f"{type(exc).__name__}: {exc}",
            )

        log = RequestLog(
            url=url,
            status=page.status,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
            bytes=size,
            depth=depth,
            error=page.error,
        )
        return page, log
