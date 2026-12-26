"""robots.txt is obeyed, and what it hides is still reported."""

import httpx

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.crawler.robots import RobotFileParser, Robots
from modules.scope.models import Scope, TargetRule

BASE = "http://target.test"
SCOPE = Scope(targets=[TargetRule(host="target.test")])

ROBOTS = """User-agent: *
Disallow: /admin
Disallow: /rest/internal
"""

PAGE = '<html><a href="/about">a</a><a href="/admin">b</a><a href="/rest/internal/x">c</a></html>'


def make_config() -> CrawlConfig:
    return CrawlConfig(start_url=f"{BASE}/", scope=SCOPE, max_duration_s=5.0, rate_per_sec=1000.0)


def site(robots: str | None) -> tuple[httpx.MockTransport, list[str]]:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if request.url.path == "/robots.txt":
            if robots is None:
                return httpx.Response(404, text="not found")
            return httpx.Response(200, text=robots, headers={"content-type": "text/plain"})
        return httpx.Response(200, text=PAGE, headers={"content-type": "text/html"})

    return httpx.MockTransport(handler), seen


async def test_disallowed_paths_are_neither_fetched_nor_reported():
    transport, seen = site(ROBOTS)

    result = await crawl(make_config(), transport=transport)

    fetched_paths = [httpx.URL(url).path for url in seen]
    assert "/admin" not in fetched_paths
    assert "/rest/internal/x" not in fetched_paths
    assert "/about" in fetched_paths
    assert f"{BASE}/admin" in result.disallowed
    assert f"{BASE}/admin" not in [endpoint.url for endpoint in result.endpoints]


async def test_no_robots_txt_means_everything_is_allowed():
    transport, seen = site(None)

    result = await crawl(make_config(), transport=transport)

    assert f"{BASE}/admin" in [endpoint.url for endpoint in result.endpoints]
    assert result.disallowed == []
    assert any(url.endswith("/admin") for url in seen)


async def test_robots_is_read_once_per_crawl():
    transport, seen = site(ROBOTS)

    await crawl(make_config(), transport=transport)

    assert [url for url in seen if url.endswith("/robots.txt")] == [f"{BASE}/robots.txt"]


async def test_the_seed_is_fetched_even_if_robots_disallows_it():
    transport, seen = site("User-agent: *\nDisallow: /\n")

    result = await crawl(make_config(), transport=transport)

    assert f"{BASE}/" in seen  # you asked for it
    assert result.pages_fetched == 1


def test_a_robots_file_without_rules_allows_everything():
    parser = RobotFileParser()
    parser.parse(["User-agent: *"])

    assert Robots(parser).allows(f"{BASE}/anything") is True


def test_agent_specific_rules_are_honoured():
    parser = RobotFileParser()
    parser.parse(["User-agent: vulnforge", "Disallow: /private", "", "User-agent: *", "Allow: /"])

    robots = Robots(parser, agent="vulnforge/1.0")

    assert robots.allows(f"{BASE}/private") is False
    assert robots.allows(f"{BASE}/public") is True
