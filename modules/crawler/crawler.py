"""The crawl loop: breadth-first, bounded by pages and wall clock."""

import asyncio
import time
from urllib.parse import urljoin, urlsplit

import httpx

from modules.crawler import extract, js
from modules.crawler.config import CrawlConfig
from modules.crawler.fetcher import (
    JS_SUFFIXES,
    STATIC_SUFFIXES,
    FetchedPage,
    Fetcher,
    PageFetcher,
)
from modules.crawler.frontier import Frontier, normalize, query_params
from modules.crawler.models import CrawlResult, Endpoint, SourceKind, StopReason
from modules.crawler.robots import Robots, load_robots
from modules.scope.transport import ScopeTransport


def _page_kind(page: FetchedPage) -> str:
    content_type = page.content_type.split(";")[0].strip().lower()
    if "javascript" in content_type or "ecmascript" in content_type:
        return "js"
    if urlsplit(page.final_url).path.lower().endswith(JS_SUFFIXES):
        return "js"
    if "html" in content_type or not content_type:
        return "html"
    return "other"


async def crawl(
    config: CrawlConfig,
    *,
    transport: httpx.AsyncBaseTransport | None = None,
    fetcher: PageFetcher | None = None,
) -> CrawlResult:
    """Crawl one site and return every endpoint found, plus a request log."""
    start = normalize(config.start_url) or config.start_url
    scope = config.scope
    result = CrawlResult(start_url=start)

    verdict = scope.allows(start)
    if not verdict.allowed:
        result.stopped_reason = "out_of_scope"
        result.denied.append(f"{start} — {verdict.reason}")
        return result
    if fetcher is None:
        fetcher = Fetcher(config, transport=ScopeTransport(scope, transport))

    frontier = Frontier(start, max_depth=config.max_depth)
    frontier.push(start, depth=0, parent=None)
    result.endpoints.append(Endpoint(url=start, source="seed", depth=0))
    reported: set[str] = {start}  # one endpoint per URL, whatever revealed it

    deadline = time.monotonic() + config.max_duration_s
    stopped: StopReason = "exhausted"
    robots: Robots | None = None

    def record(
        url: str,
        *,
        source: SourceKind,
        depth: int,
        parent: str,
        method: str | None = None,
        fetchable: bool = True,
    ) -> None:
        canonical = normalize(url)
        if canonical is None:
            return
        if not scope.allows(canonical).allowed:
            return  # never enters the frontier, so it can never be fetched
        path = urlsplit(canonical).path.lower()
        if path.endswith(JS_SUFFIXES):
            # Parsed for the routes inside it, but a bundle is not a target.
            frontier.push(url, depth=depth, parent=parent)
            return
        if path.endswith(STATIC_SUFFIXES) or canonical in reported:
            return
        if robots is not None and not robots.allows(canonical):
            # Not fetched, but not forgotten: hidden paths are the interesting
            # ones, so they land in the result as leads.
            result.disallowed.append(canonical)
            return
        reported.add(canonical)
        endpoint = Endpoint(
            url=canonical,
            source=source,
            depth=depth,
            parent=parent,
            method=method,
            query_params=query_params(canonical),
        )
        if not fetchable or "EXPR" in canonical:
            # Reportable, not fetchable: runtime-built routes and the calls a
            # page makes itself. Requesting them would be a different request.
            result.endpoints.append(endpoint)
            return
        if frontier.push(url, depth=depth, parent=parent):
            result.endpoints.append(endpoint)

    async with fetcher as fetcher:
        robots = await load_robots(fetcher, start, agent=config.user_agent)
        fetcher.robots = robots  # the browser checks it per subresource too
        while True:
            if result.pages_fetched >= config.max_pages:
                stopped = "max_pages"
                break
            if time.monotonic() >= deadline:
                stopped = "time_budget"
                break

            remaining = config.max_pages - result.pages_fetched
            batch = frontier.pop_batch(min(config.concurrency, remaining))
            if not batch:
                stopped = "exhausted"
                break

            fetched = await asyncio.gather(
                *(fetcher.fetch(item.url, depth=item.depth) for item in batch)
            )

            for item, (page, log) in zip(batch, fetched, strict=True):
                result.pages_fetched += 1
                result.requests.append(log)

                if page.final_url != page.url:  # redirect target is its own endpoint
                    record(
                        page.final_url,
                        source="redirect",
                        depth=item.depth + 1,
                        parent=item.url,
                    )
                # Requests the page made itself: the surface a static parse
                # cannot see. Recorded, never re-requested.
                for found_url, found_method in page.discovered:
                    record(
                        found_url,
                        source="browser",
                        depth=item.depth + 1,
                        parent=page.final_url,
                        method=found_method,
                        fetchable=False,
                    )
                if not page.ok or page.text is None:
                    continue

                child_depth = item.depth + 1
                kind = _page_kind(page)

                if kind == "js":
                    for raw in js.extract_endpoints(page.text.encode()):
                        record(
                            urljoin(page.final_url, raw),
                            source="js",
                            depth=child_depth,
                            parent=page.final_url,
                        )
                elif kind == "html":
                    for url, method in extract.html_links(page.text, page.final_url):
                        record(
                            url,
                            source="html",
                            depth=child_depth,
                            parent=page.final_url,
                            method=method,
                        )

    result.stopped_reason = stopped
    result.denied.extend(fetcher.denied)
    for skipped in fetcher.disallowed:
        if skipped not in result.disallowed:
            result.disallowed.append(skipped)
    return result
