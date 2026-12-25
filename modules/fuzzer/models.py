"""Data the fuzzer produces."""

from typing import Literal

from pydantic import BaseModel, Field

StopReason = Literal["exhausted", "max_requests", "time_budget", "out_of_scope"]


class Hit(BaseModel):
    """A path that exists, as far as the server will admit."""

    url: str
    status: int
    length: int | None = None


class FuzzRequest(BaseModel):
    """Audit trail for a single outbound request (README rule 2)."""

    url: str
    status: int | None = None
    duration_ms: float = 0.0
    bytes: int = 0
    error: str | None = None


class FuzzResult(BaseModel):
    targets: list[str] = Field(default_factory=list)
    hits: list[Hit] = Field(default_factory=list)
    requests: list[FuzzRequest] = Field(default_factory=list)
    words_total: int = 0
    words_done: int = 0
    requests_sent: int = 0
    filtered: int = 0
    stopped_reason: StopReason = "exhausted"
    denied: list[str] = Field(default_factory=list)
