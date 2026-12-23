"""Smoke-run the crawler: python -m modules.crawler https://target.test"""

import argparse
import asyncio

from modules.crawler.config import CrawlConfig
from modules.crawler.crawler import crawl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m modules.crawler")
    parser.add_argument("url")
    parser.add_argument("--max-depth", type=int, default=3)
    parser.add_argument("--max-pages", type=int, default=500)
    parser.add_argument("--max-duration", type=float, default=180.0, metavar="SECONDS")
    parser.add_argument("--rate", type=float, default=5.0, metavar="REQ_PER_SEC")
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--json", action="store_true", help="print the full result")
    args = parser.parse_args(argv)

    config = CrawlConfig(
        start_url=args.url,
        max_depth=args.max_depth,
        max_pages=args.max_pages,
        max_duration_s=args.max_duration,
        rate_per_sec=args.rate,
        concurrency=args.concurrency,
    )
    result = asyncio.run(crawl(config))

    if args.json:
        print(result.model_dump_json(indent=2))
        return 0

    print(
        f"{len(result.endpoints)} endpoints, {result.pages_fetched} pages, "
        f"stopped: {result.stopped_reason}"
    )
    for endpoint in result.endpoints:
        method = f"[{endpoint.method}] " if endpoint.method else ""
        print(f"  d{endpoint.depth} {endpoint.source:<8} {method}{endpoint.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
