"""robots.txt: obeyed, and the paths it hides are still reported.

A disallowed path is often the interesting one (`/ftp` on Juice Shop), so it
goes into the result as a lead instead of being dropped on the floor.

shortcut: stdlib matcher, no `*`/`$` wildcards — swap for a RFC 9309 parser
when a target's robots.txt actually uses them.
"""

from typing import TYPE_CHECKING
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

if TYPE_CHECKING:  # fetcher imports Robots, so the type comes in only for checks
    from modules.crawler.fetcher import PageFetcher

DEFAULT = "*"


class Robots:
    """Answers 'may I fetch this?' for one site."""

    def __init__(self, parser: RobotFileParser | None, *, agent: str = DEFAULT):
        self._parser = parser
        self._agent = agent

    def allows(self, url: str) -> bool:
        if self._parser is None:  # no robots.txt is permission, not a ban
            return True
        return self._parser.can_fetch(self._agent, url)


async def load_robots(fetcher: "PageFetcher", start_url: str, *, agent: str = DEFAULT) -> Robots:
    """Read robots.txt for the seed's origin. Absent or broken means allowed."""
    parts = urlsplit(start_url)
    robots_url = f"{parts.scheme}://{parts.netloc}/robots.txt"
    page, _ = await fetcher.fetch(robots_url)
    if not page.ok or not page.text:
        return Robots(None, agent=agent)

    parser = RobotFileParser()
    parser.parse(page.text.splitlines())
    return Robots(parser, agent=agent)
