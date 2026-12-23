"""Smoke-run the fuzzer: python -m modules.fuzzer --target URL --rate R ..."""

import argparse
import asyncio
from pathlib import Path

from modules.fuzzer.config import DEFAULT_WORDLIST, FuzzConfig
from modules.fuzzer.fuzzer import fuzz
from modules.fuzzer.wordlist import WordlistError, load_words


def show_wordlists() -> int:
    data_dir = Path(DEFAULT_WORDLIST).parent
    print(f"wordlists in {data_dir}")
    for path in sorted(data_dir.glob("*.txt")):
        try:
            count = len(load_words(path))
        except WordlistError:
            continue
        default = "  (CLI default)" if path == Path(DEFAULT_WORDLIST) else ""
        print(f"  {path.name:32s} {count:>7,} entries{default}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m modules.fuzzer")
    parser.add_argument("--target", action="append", metavar="URL")
    parser.add_argument("--rate", type=float, metavar="REQ_PER_SEC")
    parser.add_argument("--max-requests", type=int, default=None, metavar="N")
    parser.add_argument("--max-duration", type=float, default=None, metavar="SECONDS")
    parser.add_argument("--wordlist", default=str(DEFAULT_WORDLIST))
    parser.add_argument("--ext", default="", metavar="php,html", help="comma-separated")
    parser.add_argument("--concurrency", type=int, default=5)
    parser.add_argument("--calibration", type=int, default=5, metavar="SAMPLES")
    parser.add_argument("--json", action="store_true", help="print the full result")
    parser.add_argument(
        "--show-wordlists", action="store_true", help="list bundled wordlists and exit"
    )
    args = parser.parse_args(argv)

    if args.show_wordlists:
        return show_wordlists()
    if not args.target or args.rate is None:
        parser.error("--target and --rate are required")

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
