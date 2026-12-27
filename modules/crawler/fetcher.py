"""Rate-limited HTTP fetching.

This is the seam a browser fetcher would replace later without touching the
crawl loop.
"""

import time
from dataclasses import dataclass, field
from typing import Protocol

import httpx
from aiolimiter import AsyncLimiter

from modules.crawler.config import CrawlConfig
from modules.crawler.models import RequestLog
from modules.crawler.robots import Robots

MAX_BODY_BYTES = 5_000_000  # minified bundles and fat HTML pages get truncated
TEXTUAL_PREFIXES = ("text/", "application/json", "application/xml", "application/javascript")

JS_SUFFIXES = (".js", ".mjs", ".cjs")

# Files a browser loads to render the page: never fetched, never reported. The
# crawler's job is application surface, and the fuzzer's file lists already
# hunt for artefacts. Downloads (.zip, .sql, .pdf) are not in here — those are
# findings, not noise.
STATIC_SUFFIXES = (
    ".css",
    ".map",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".svg",
    ".ico",
    ".bmp",
    ".avif",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".eot",
    ".mp4",
    ".webm",
    ".mp3",
    ".wav",
    ".ogg",
)

# What a browser fetcher renders. Everything else is a file, and rendering a
# file gives you Chromium's wrapper around it instead of its bytes.
DOCUMENT_SUFFIXES = ("", ".html", ".htm", ".php", ".asp", ".aspx", ".jsp", ".do", ".action")


@dataclass(slots=True)
class FetchedPage:
    url: str
    final_url: str
    status: int | None
    content_type: str
    text: str | None
    error: str | None = None
    # Requests the page itself made (XHR/fetch), which no static parse can see.
    discovered: list[tuple[str, str]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and self.status < 400


def _is_textual(content_type: str) -> bool:
    base = content_type.split(";")[0].strip().lower()
    return any(base.startswith(p) for p in TEXTUAL_PREFIXES)


class PageFetcher(Protocol):
    """The seam the crawl loop depends on: HTTP today, Chromium for documents."""

    robots: "Robots | None"

    @property
    def denied(self) -> list[str]: ...

    @property
    def disallowed(self) -> list[str]: ...

    async def __aenter__(self) -> "PageFetcher": ...

    async def __aexit__(self, *exc_info: object) -> None: ...

    async def fetch(self, url: str, *, depth: int = 0) -> tuple[FetchedPage, RequestLog]: ...


class Fetcher:
    robots: Robots | None = None

    def __init__(self, config: CrawlConfig, *, transport: httpx.AsyncBaseTransport | None = None):
        self._transport = transport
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

    @property
    def denied(self) -> list[str]:
        """URLs the scope gate refused, when the transport is a gate."""
        return getattr(self._transport, "denied", [])

    @property
    def disallowed(self) -> list[str]:
        """robots.txt is enforced by the crawl loop for this fetcher."""
        return []

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

    async def aclose(self) -> None:
        await self._client.aclose()

    async def resolve(self, url: str) -> str:
        """Final URL after redirects, every hop through the scope gate."""
        response = await self._client.head(url)
        return str(response.url)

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
