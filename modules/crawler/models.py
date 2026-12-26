"""Data shapes the crawler produces."""

from typing import Literal

from pydantic import BaseModel, Field

SourceKind = Literal["seed", "html", "js", "redirect", "browser"]
StopReason = Literal["exhausted", "max_pages", "time_budget", "out_of_scope"]


class Endpoint(BaseModel):
    """One discovered URL worth probing later."""

    url: str
    source: SourceKind
    depth: int
    method: str | None = None
    parent: str | None = None
    query_params: list[str] = Field(default_factory=list)


class RequestLog(BaseModel):
    """Audit trail for a single outbound request (README rule 2)."""

    url: str
    method: str = "GET"
    status: int | None = None
    duration_ms: float = 0.0
    bytes: int = 0
    depth: int = 0
    error: str | None = None


class CrawlResult(BaseModel):
    start_url: str
    endpoints: list[Endpoint] = Field(default_factory=list)
    requests: list[RequestLog] = Field(default_factory=list)
    pages_fetched: int = 0
    stopped_reason: StopReason = "exhausted"
    denied: list[str] = Field(default_factory=list)
    # Hidden by robots.txt: not fetched, reported as leads.
    disallowed: list[str] = Field(default_factory=list)
