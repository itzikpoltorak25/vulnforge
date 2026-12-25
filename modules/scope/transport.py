"""The choke point every outbound request passes through."""

import httpx

from modules.scope.models import Scope


class OutOfScope(httpx.TransportError):
    """Raised instead of sending. Subclasses TransportError so callers that
    already handle transport failures log the denial and carry on."""


class ScopeTransport(httpx.AsyncBaseTransport):
    """Wraps a real transport and refuses anything the scope does not allow.

    Deny by default: a URL the scope cannot vouch for never reaches the wire,
    and the denial is recorded rather than raised past the request loop.
    """

    def __init__(self, scope: Scope, base: httpx.AsyncBaseTransport | None = None) -> None:
        self._scope = scope
        self._base = base if base is not None else httpx.AsyncHTTPTransport()
        self.denied: list[str] = []

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        verdict = self._scope.allows(str(request.url))
        if not verdict.allowed:
            note = f"{request.url} — {verdict.reason}"
            self.denied.append(note)
            raise OutOfScope(f"out of scope: {note}")
        return await self._base.handle_async_request(request)

    async def aclose(self) -> None:
        await self._base.aclose()
