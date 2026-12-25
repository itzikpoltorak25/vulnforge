"""Scope rules and the verdict a single URL gets."""

from dataclasses import dataclass
from urllib.parse import urlsplit

from pydantic import BaseModel, Field

DEFAULT_PORTS = {"http": 80, "https": 443}


@dataclass(slots=True)
class Verdict:
    allowed: bool
    reason: str

    def __bool__(self) -> bool:
        return self.allowed


class TargetRule(BaseModel):
    """One in-scope host, optionally narrowed by port and scheme."""

    host: str
    ports: list[int] | None = None  # None means any port on that host
    schemes: list[str] = Field(default_factory=lambda: ["http", "https"])


class Limits(BaseModel):
    """The engagement's own ceiling, whichever module reads it."""

    rate_per_sec: float | None = None
    max_duration_s: float | None = None


class Scope(BaseModel):
    targets: list[TargetRule] = Field(min_length=1)
    limits: Limits = Field(default_factory=Limits)

    def allows(self, url: str) -> Verdict:
        parts = urlsplit(url)
        scheme = parts.scheme.lower()
        host = (parts.hostname or "").lower()

        if scheme not in DEFAULT_PORTS:
            return Verdict(False, f"scheme {scheme or '(none)'} is not http or https")
        if not host:
            return Verdict(False, "url has no host")

        port = parts.port or DEFAULT_PORTS[scheme]

        for rule in self.targets:
            if not _host_matches(rule.host, host):
                continue
            if rule.ports is not None and port not in rule.ports:
                continue
            if scheme not in [s.lower() for s in rule.schemes]:
                continue
            return Verdict(True, f"matches {rule.host}")

        return Verdict(False, f"no target rule matches {host}:{port} ({scheme})")


def _host_matches(pattern: str, host: str) -> bool:
    pattern = pattern.lower().strip()
    if pattern.startswith("*."):
        suffix = pattern[1:]  # ".example.com"
        return host.endswith(suffix) and host != suffix[1:]
    return host == pattern
