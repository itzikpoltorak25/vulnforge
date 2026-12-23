"""Wildcard (soft-404) baseline detection.

Most apps answer every path with something. Without a baseline, a fuzz run
against such an app reports every word in the list as a hit.
"""

import secrets
from dataclasses import dataclass, field
from typing import Protocol

from modules.fuzzer.fetcher import Response
from modules.fuzzer.models import FuzzRequest


class Getter(Protocol):
    """Anything that can issue one GET and return a response plus its log."""

    async def get(self, url: str) -> tuple[Response, FuzzRequest]: ...


@dataclass(slots=True)
class Baseline:
    """What this directory answers for a path that does not exist."""

    statuses: set[int] = field(default_factory=set)
    lengths: set[int] = field(default_factory=set)
    samples: int = 0

    @property
    def noisy(self) -> bool:
        """Samples disagreed: the catch-all response is not stable."""
        return len(self.statuses) > 1 or len(self.lengths) > 1

    def is_wildcard(self, response: Response) -> bool:
        if self.samples == 0 or response.status is None:
            return False
        if response.status not in self.statuses:
            return False
        # shortcut: a noisy catch-all is matched on status alone, so a real hit
        # that returns the same status as the catch-all is lost. Upgrade to body
        # similarity when a target actually shows reflected-input soft-404s.
        return True if self.noisy else response.length in self.lengths


async def build_baseline(
    client: Getter, target: str, samples: int
) -> tuple[Baseline, list[FuzzRequest]]:
    """Probe random paths under one directory and record what comes back."""
    baseline = Baseline()
    logs: list[FuzzRequest] = []

    for _ in range(samples):
        response, log = await client.get(f"{target}/{secrets.token_hex(16)}")
        logs.append(log)
        if response.status is None:
            continue
        baseline.samples += 1
        baseline.statuses.add(response.status)
        baseline.lengths.add(response.length)

    return baseline, logs
