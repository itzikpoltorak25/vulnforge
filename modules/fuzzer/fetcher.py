"""HTTP client for the fuzzer.

Deliberately standalone: the fuzzer does not import from another module, and
another module does not import from the fuzzer. Sixty duplicated lines buy
independence between phases.
"""

import time
from dataclasses import dataclass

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
        self._client = httpx.AsyncClient(
            headers={"User-Agent": config.user_agent},
            timeout=config.timeout_s,
            follow_redirects=False,
            transport=transport,
            # httpx defaults to 100 connections: --concurrency above that was
            # silently capped and the workers waited in a queue.
            limits=httpx.Limits(
                max_connections=config.concurrency,
                max_keepalive_connections=config.concurrency,
            ),
        )
        # 1 request per 1/rate seconds: aiolimiter's default burst would spend
        # a whole second's allowance instantly, which is not what a scope rate
        # permits against someone else's server.
        self._limiter = AsyncLimiter(1, 1.0 / config.rate_per_sec)

    async def __aenter__(self) -> "Client":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.close()

    async def close(self) -> None:
        await self._client.aclose()

    async def get(self, url: str) -> tuple[Response, FuzzRequest]:
        started = time.perf_counter()
        size = 0

        try:
            async with self._limiter:
                response = await self._client.get(url)
            size = len(response.content)
            content_type = response.headers.get("content-type", "").split(";")[0].strip().lower()
            textual = any(content_type.startswith(p) for p in TEXTUAL_PREFIXES)
            text = response.text if textual and size <= MAX_BODY_BYTES else None
            result = Response(url=url, status=response.status_code, length=size, text=text)
        except httpx.HTTPError as exc:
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
