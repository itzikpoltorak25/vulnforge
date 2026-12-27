"""Smoke-run the crawler: python -m modules.crawler https://target.test"""

import argparse
import asyncio
import sys
from pathlib import Path

from playwright.async_api import Error as PlaywrightError

from modules.crawler.browser import BrowserFetcher
from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl
from modules.scope.scope import ScopeError, load_scope

EXIT_OUT_OF_SCOPE = 2
EXIT_NO_BROWSER = 3


async def _crawl(config: CrawlConfig):
    try:
        return await crawl(config, fetcher=BrowserFetcher(config))
    except PlaywrightError as exc:  # chromium missing or unlaunchable
        print(
            f"browser error: {exc}\ninstall it once with: playwright install chromium",
            file=sys.stderr,
        )
        return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m modules.crawler")
    parser.add_argument("url")
    parser.add_argument(
        "--scope",
        default="scope.toml",
        metavar="PATH",
        help="scope file the target must appear in (default: scope.toml)",
    )
    parser.add_argument("--max-depth", type=int, default=3)
    parser.add_argument("--max-pages", type=int, default=500)
    parser.add_argument("--max-duration", type=float, default=None, metavar="SECONDS")
    parser.add_argument("--rate", type=float, default=None, metavar="REQ_PER_SEC")
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--json", action="store_true", help="print the full result")
    args = parser.parse_args(argv)

    try:
        scope = load_scope(args.scope)
    except ScopeError as exc:
        print(f"scope error: {exc}", file=sys.stderr)
        return EXIT_OUT_OF_SCOPE

    config = CrawlConfig(
        start_url=args.url,
        scope=scope,
        max_depth=args.max_depth,
        max_pages=args.max_pages,
        max_duration_s=(
            args.max_duration
            if args.max_duration is not None
            else scope.limits.max_duration_s or 180.0
        ),
        rate_per_sec=args.rate if args.rate is not None else scope.limits.rate_per_sec or 5.0,
        concurrency=args.concurrency,
    )
    result = asyncio.run(_crawl(config))
    if result is None:
        return EXIT_NO_BROWSER

    if args.json:
        print(result.model_dump_json(indent=2))

    if result.stopped_reason == "out_of_scope":
        reason = result.denied[0] if result.denied else args.url
        print(f"out of scope: {reason}", file=sys.stderr)
        print(f"scope file: {Path(args.scope).resolve()}", file=sys.stderr)
        return EXIT_OUT_OF_SCOPE

    if not args.json:
        reason = "complete" if result.stopped_reason == "exhausted" else result.stopped_reason
        print(f"{len(result.endpoints)} endpoints, {result.pages_fetched} pages, crawl {reason}")
        for endpoint in result.endpoints:
            method = f"[{endpoint.method}] " if endpoint.method else ""
            print(f"  d{endpoint.depth} {endpoint.source:<8} {method}{endpoint.url}")
        for note in result.disallowed:
            print(f"disallowed: {note}", file=sys.stderr)
        blocked = len(result.denied)
        if blocked:
            print(f"blocked: {blocked} out-of-scope requests", file=sys.stderr)
            print("(--json lists them)", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
