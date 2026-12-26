"""Render assets stay out of the scan; bundles are read but not reported."""

import httpx

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.scope.models import Scope, TargetRule

BASE = "http://target.test"

HOME = """<html><head>
<link rel="stylesheet" href="/styles.css">
<link rel="icon" href="/favicon.ico">
</head><body>
<img src="/logo.png">
<a href="/about">about</a>
<a href="/backup.zip">backup</a>
<script src="/app.js"></script>
</body></html>"""

APP_JS = b'fetch("/api/v1/users");'

# Anything not listed is a 404, so a fetch that should not happen is visible.
SITE = {
    "/": (HOME, "text/html"),
    "/about": ("<html>about</html>", "text/html"),
    "/app.js": (APP_JS.decode(), "application/javascript"),
    "/styles.css": ("body{}", "text/css"),
    "/logo.png": ("PNG", "image/png"),
    "/favicon.ico": ("ICO", "image/x-icon"),
    "/backup.zip": ("PK", "application/zip"),
}


def handler(request: httpx.Request) -> httpx.Response:
    body, content_type = SITE.get(request.url.path, ("not found", "text/html"))
    status = 200 if request.url.path in SITE else 404
    return httpx.Response(status, text=body, headers={"content-type": content_type})


async def run() -> tuple[list[str], list[str]]:
    config = CrawlConfig(
        start_url=f"{BASE}/",
        scope=Scope(targets=[TargetRule(host="target.test")]),
        max_duration_s=10.0,
        rate_per_sec=1000.0,
    )
    result = await crawl(config, transport=httpx.MockTransport(handler))
    return (
        [endpoint.url for endpoint in result.endpoints],
        [request.url for request in result.requests],
    )


async def test_render_assets_are_never_fetched_or_reported():
    endpoints, requested = await run()

    for asset in ("/styles.css", "/logo.png", "/favicon.ico"):
        assert f"{BASE}{asset}" not in endpoints
        assert f"{BASE}{asset}" not in requested


async def test_a_bundle_is_fetched_but_not_reported():
    endpoints, requested = await run()

    assert f"{BASE}/app.js" in requested  # needed for the routes inside it
    assert f"{BASE}/app.js" not in endpoints
    assert f"{BASE}/api/v1/users" in endpoints  # the route it revealed


async def test_pages_and_downloads_survive():
    endpoints, _ = await run()

    assert f"{BASE}/about" in endpoints
    assert f"{BASE}/backup.zip" in endpoints  # an artefact is a finding
