"""Crawler configuration."""

from pydantic import BaseModel, Field, field_validator

from modules.scope.models import Scope


class CrawlConfig(BaseModel):
    """Knobs for one crawl."""

    start_url: str
    scope: Scope  # required: a crawl that cannot name its scope does not run
    max_depth: int = Field(default=3, ge=0)
    max_pages: int = Field(default=500, ge=1)
    max_duration_s: float = Field(default=180.0, gt=0)
    rate_per_sec: float = Field(default=5.0, gt=0)
    concurrency: int = Field(default=5, ge=1)
    timeout_s: float = Field(default=10.0, gt=0)
    user_agent: str = "VulnForge/0.1 (+authorized scanning)"

    @field_validator("start_url")
    @classmethod
    def _http_only(cls, v: str) -> str:
        if not v.startswith(("http://", "https://")):
            raise ValueError("start_url must be an absolute http(s) URL")
        return v
