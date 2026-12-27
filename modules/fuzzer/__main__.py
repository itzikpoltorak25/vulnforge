"""Smoke-run the fuzzer: python -m modules.fuzzer --target URL --rate R ..."""

import argparse
import asyncio
import sys
from pathlib import Path

from modules.fuzzer.config import DEFAULT_WORDLIST, FuzzConfig
from modules.fuzzer.fuzzer import fuzz
from modules.fuzzer.wordlist import WordlistError, load_words
from modules.scope.scope import ScopeError, load_scope

EXIT_OUT_OF_SCOPE = 2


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
    parser.add_argument(
        "--scope",
        default="scope.toml",
        metavar="PATH",
        help="scope file the targets must appear in (default: scope.toml)",
    )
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
    if not args.target:
        parser.error("--target is required")

    try:
        scope = load_scope(args.scope)
    except ScopeError as exc:
        print(f"scope error: {exc}", file=sys.stderr)
        return EXIT_OUT_OF_SCOPE

    rate = args.rate if args.rate is not None else scope.limits.rate_per_sec
    if rate is None:
        parser.error("--rate is required (scope.toml has no [limits] rate_per_sec)")

    config = FuzzConfig(
        targets=args.target,
        wordlist=args.wordlist,
        scope=scope,
        rate_per_sec=rate,
        max_requests=args.max_requests,
        max_duration_s=(
            args.max_duration if args.max_duration is not None else scope.limits.max_duration_s
        ),
        extensions=[e for e in args.ext.split(",") if e],
        concurrency=args.concurrency,
        calibration_samples=args.calibration,
    )

    def show_progress(line: str) -> None:
        print(line, file=sys.stderr, flush=True)

    result = asyncio.run(fuzz(config, progress=None if args.json else show_progress))

    if args.json:
        print(result.model_dump_json(indent=2))
        if result.stopped_reason == "out_of_scope":
            return EXIT_OUT_OF_SCOPE
        return 0

    if result.stopped_reason == "out_of_scope":
        for note in result.denied:
            print(f"out of scope: {note}", file=sys.stderr)
        print(f"scope file: {Path(args.scope).resolve()}", file=sys.stderr)
        return EXIT_OUT_OF_SCOPE

    print(
        f"{len(result.hits)} hits, {result.filtered} filtered, "
        f"{result.words_done}/{result.words_total} words, "
        f"{result.requests_sent} requests, stopped: {result.stopped_reason}"
    )
    print(f"  wordlist: {Path(config.wordlist).name}")
    for hit in result.hits:
        print(f"  {hit.status} {hit.length:>7} {hit.url}")
    for note in result.denied:
        print(f"denied: {note}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
