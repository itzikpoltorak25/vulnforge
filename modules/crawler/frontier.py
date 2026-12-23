"""URL normalization, scope enforcement and the crawl queue."""

import re
from collections import deque
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

DEFAULT_PORTS = {"http": 80, "https": 443}
_SLASHES = re.compile(r"/{2,}")


def normalize(url: str) -> str | None:
    """Canonical form used for dedupe. Returns None for anything unfetchable.

    Query params are sorted so that the same request is only crawled once, in
    the first form it was discovered with.
    """
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return None
    scheme = parts.scheme.lower()
    host = (parts.hostname or "").lower()
    if scheme not in DEFAULT_PORTS or not host:
        return None

    netloc = host if port in (None, DEFAULT_PORTS[scheme]) else f"{host}:{port}"
    path = _SLASHES.sub("/", parts.path) or "/"
    if len(path) > 1:
        path = path.rstrip("/")
    query = urlencode(sorted(parse_qsl(parts.query, keep_blank_values=True)))
    return urlunsplit((scheme, netloc, path, query, ""))


def host_of(url: str) -> str | None:
    try:
        return (urlsplit(url).hostname or "").lower() or None
    except ValueError:
        return None


def query_params(url: str) -> list[str]:
    return sorted({k for k, _ in parse_qsl(urlsplit(url).query, keep_blank_values=True)})


@dataclass(slots=True)
class _Pending:
    url: str
    depth: int
    parent: str | None


class Frontier:
    """Breadth-first queue that refuses duplicates and out-of-scope URLs."""

    def __init__(self, start_url: str, *, max_depth: int) -> None:
        self.scope_host = host_of(start_url)
        self.max_depth = max_depth
        self._queue: deque[_Pending] = deque()
        self._seen: set[str] = set()

    def push(self, url: str, *, depth: int, parent: str | None) -> bool:
        """Queue a URL if it is new, in scope and shallow enough."""
        canonical = normalize(url)
        if canonical is None or canonical in self._seen:
            return False
        if host_of(canonical) != self.scope_host or depth > self.max_depth:
            return False
        self._seen.add(canonical)
        self._queue.append(_Pending(canonical, depth, parent))
        return True

    def pop_batch(self, size: int) -> list[_Pending]:
        batch: list[_Pending] = []
        while self._queue and len(batch) < size:
            batch.append(self._queue.popleft())
        return batch

    def __len__(self) -> int:
        return len(self._queue)
