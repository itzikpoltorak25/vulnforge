"""Smoke-run the fuzzer: python -m modules.fuzzer --target URL --rate R ..."""

import argparse
import asyncio
from pathlib import Path

from modules.fuzzer.config import DEFAULT_WORDLIST, FuzzConfig
from modules.fuzzer.fuzzer import fuzz


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m modules.fuzzer")
    parser.add_argument("--target", action="append", required=True, metavar="URL")
    parser.add_argument("--rate", type=float, required=True, metavar="REQ_PER_SEC")
    parser.add_argument("--max-requests", type=int, default=None, metavar="N")
    parser.add_argument("--max-duration", type=float, required=True, metavar="SECONDS")
    parser.add_argument("--wordlist", default=str(DEFAULT_WORDLIST))
    parser.add_argument("--ext", default="", metavar="php,html", help="comma-separated")
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--calibration", type=int, default=5, metavar="SAMPLES")
    parser.add_argument("--json", action="store_true", help="print the full result")
    args = parser.parse_args(argv)

    config = FuzzConfig(
        targets=args.target,
        wordlist=args.wordlist,
        rate_per_sec=args.rate,
        max_requests=args.max_requests,
        max_duration_s=args.max_duration,
        extensions=[e for e in args.ext.split(",") if e],
        concurrency=args.concurrency,
        calibration_samples=args.calibration,
    )
    result = asyncio.run(fuzz(config))

    if args.json:
        print(result.model_dump_json(indent=2))
        return 0

    print(
        f"{len(result.hits)} hits, {result.filtered} filtered, "
        f"{result.words_done}/{result.words_total} words, "
        f"{result.requests_sent} requests, stopped: {result.stopped_reason}"
    )
    print(f"  wordlist: {Path(config.wordlist).name}")
    for hit in result.hits:
        print(f"  {hit.status} {hit.length:>7} {hit.url}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
