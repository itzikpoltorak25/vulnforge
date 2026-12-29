"""HTTP client for the fuzzer.

Deliberately standalone: the fuzzer does not import from another module, and
another module does not import from the fuzzer. Sixty duplicated lines buy
independence between phases.

aiohttp does the requests: httpx's AsyncClient costs ~15x more per request on
the same loop (aiohttp 12k req/s vs httpx 650 at concurrency 5, in-process).
"""

import time
from dataclasses import dataclass

import aiohttp
import httpx
from aiolimiter import AsyncLimiter

from modules.fuzzer.config import FuzzConfig
from modules.fuzzer.models import FuzzRequest

MAX_BODY_BYTES = 2_000_000
TEXTUAL_PREFIXES = ("text/", "application/json", "application/xml", "application/javascript")


@dataclass(slots=True)
class Response:
    url: str
    status: int | None
    length: int
    text: str | None
    error: str | None = None

    @property
    def word_count(self) -> int:
        return len(self.text.split()) if self.text else 0


class Client:
    def __init__(self, config: FuzzConfig, *, transport: httpx.AsyncBaseTransport | None = None):
        self._config = config
        self._denied: list[str] = []
        self._session: aiohttp.ClientSession | None = None
        # Tests hand in an httpx MockTransport; production lets aiohttp run.
        self._httpx = (
            httpx.AsyncClient(
                headers={"User-Agent": config.user_agent},
                timeout=config.timeout_s,
                follow_redirects=False,
                transport=transport,
                limits=httpx.Limits(
                    max_connections=config.concurrency,
                    max_keepalive_connections=config.concurrency,
                ),
            )
            if transport is not None
            else None
        )
        # 1 request per 1/rate seconds: aiolimiter's default burst would spend
        # a whole second's allowance instantly, which is not what a scope rate
        # permits against someone else's server.
        self._limiter = AsyncLimiter(1, 1.0 / config.rate_per_sec)

    @property
    def denied(self) -> list[str]:
        return self._denied

    async def __aenter__(self) -> "Client":
        if self._httpx is None:
            self._session = aiohttp.ClientSession(
                headers={"User-Agent": self._config.user_agent},
                timeout=aiohttp.ClientTimeout(total=self._config.timeout_s),
                # one connection per worker, never more than the scope allows
                connector=aiohttp.TCPConnector(limit=self._config.concurrency),
            )
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.close()

    async def close(self) -> None:
        if self._httpx is not None:
            await self._httpx.aclose()
        if self._session is not None:
            await self._session.close()

    async def _fetch_aiohttp(self, url: str) -> Response:
        verdict = self._config.scope.allows(url)
        if not verdict.allowed:
            self._denied.append(f"{url} — {verdict.reason}")
            return Response(url=url, status=None, length=0, text=None, error="out of scope")
        assert self._session is not None
        async with self._session.get(url) as response:
            body = await response.read()
            content_type = response.headers.get("content-type", "").split(";")[0].strip().lower()
            textual = any(content_type.startswith(p) for p in TEXTUAL_PREFIXES)
            return Response(
                url=url,
                status=response.status,
                length=len(body),
                text=(
                    body.decode(response.get_encoding(), errors="replace")
                    if textual and len(body) <= MAX_BODY_BYTES
                    else None
                ),
            )

    async def get(self, url: str) -> tuple[Response, FuzzRequest]:
        started = time.perf_counter()
        size = 0

        try:
            async with self._limiter:
                if self._session is not None:
                    result = await self._fetch_aiohttp(url)
                    size = result.length
                else:
                    assert self._httpx is not None
                    response = await self._httpx.get(url)
                    body = response.content
                    size = len(body)
                    content_type = (
                        response.headers.get("content-type", "").split(";")[0].strip().lower()
                    )
                    textual = any(content_type.startswith(p) for p in TEXTUAL_PREFIXES)
                    result = Response(
                        url=url,
                        status=response.status_code,
                        length=len(body),
                        text=response.text if textual and size <= MAX_BODY_BYTES else None,
                    )
        except (httpx.HTTPError, aiohttp.ClientError, OSError) as exc:
            result = Response(
                url=url,
                status=None,
                length=0,
                text=None,
                error=f"{type(exc).__name__}: {exc}",
            )

        log = FuzzRequest(
            url=url,
            status=result.status,
            duration_ms=round((time.perf_counter() - started) * 1000, 2),
            bytes=size,
            error=result.error,
        )
        return result, log
