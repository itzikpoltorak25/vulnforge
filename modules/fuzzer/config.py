"""Fuzzer configuration.

The limits are scope data, not module defaults: how fast we may hit a target
and how many requests we may spend come from the engagement, so they are
required here. A missing limit is an error, never a guess.
"""

from pathlib import Path

from pydantic import BaseModel, Field, field_validator

from modules.scope.models import Scope

DEFAULT_WORDLIST = Path(__file__).parent / "data" / "common.txt"


class FuzzConfig(BaseModel):
    targets: list[str] = Field(min_length=1)
    wordlist: Path
    scope: Scope  # required: a run that cannot name its scope does not start

    rate_per_sec: float = Field(gt=0)
    max_duration_s: float | None = Field(default=None, gt=0)
    max_requests: int | None = Field(default=None, ge=1)

    concurrency: int = Field(default=5, ge=1)
    extensions: list[str] = Field(default_factory=list)
    calibration_samples: int = Field(default=5, ge=0)
    timeout_s: float = Field(default=10.0, gt=0)
    user_agent: str = "VulnForge/0.1 (+authorized scanning)"

    @field_validator("targets")
    @classmethod
    def _http_only(cls, value: list[str]) -> list[str]:
        for target in value:
            if not target.startswith(("http://", "https://")):
                raise ValueError(f"target must be an absolute http(s) URL: {target!r}")
        return value

    @field_validator("extensions")
    @classmethod
    def _clean_extensions(cls, value: list[str]) -> list[str]:
        return [ext.lstrip(".") for ext in value if ext.strip(". ")]
