---
name: fuzzer
description: Use when discovering endpoints no link points to, on an authorized target.
---

# Fuzzer

Takes directories and asks what else is in them. The crawler finds what the
site links to; the fuzzer finds what it does not.

## Running it

```
.venv\Scripts\python -m modules.fuzzer --target https://t.test/api \
    --rate 10 --wordlist modules/fuzzer/data/quickhits.txt
```

Run it through the project's own interpreter (`.venv\Scripts\python` on
Windows, `.venv/bin/python` elsewhere) — a bare `python` is a different
environment with no dependencies in it.

Multiple `--target` flags for multiple directories. `--json` dumps the result.
`--scope` defaults to `scope.toml` in the working directory, so it only needs
passing when the engagement file lives elsewhere.

Progress goes to stderr every 5s, so a long run is never silent:

```
118/4751 words (2%) 23 req/s, 5s duration
```

`--json` turns it off so stdout stays parseable.

## Scope is enforced, not advisory

`--scope` defaults to `scope.toml` (committed, currently the local Juice Shop
lab). `scope` is a required field of `FuzzConfig`, so an unscoped run cannot
be constructed. Targets are checked before the wordlist is even read, so an
out-of-scope target costs nothing:

```
$ python -m modules.fuzzer --target http://127.0.0.1:8888 --rate 20
out of scope: http://127.0.0.1:8888 — no target rule matches 127.0.0.1:8888 (http)
scope file: /opt/data/projects/vulnforge/scope.toml
$ echo $?
2
```

One bad target refuses the whole batch rather than scanning the good ones
alone — a scope violation means the operator's config is wrong, not that the
run should be quietly trimmed.

Enforcement is structural: `fuzz()` wraps the transport in `ScopeTransport`,
so nothing reaches the wire without passing the allowlist.

`--show-wordlists` prints the bundled lists with their entry counts and which
one the CLI falls back to. Entry counts are what a run actually walks: comments
and duplicates are dropped when the file loads.

## Limits are scope data

`rate_per_sec` and `wordlist` are **required**. They come from the engagement
scope, not from this module — a missing one raises instead of falling back to
a default.

Rate is the only limit the *target* needs, so it is the only mandatory one.
`max_duration_s` and `max_requests` both protect the operator's schedule, not
the target, so both are unset by default: the run goes until the wordlist
ends. Set them when the scope states a window ("you have 20 minutes") or a
request count, and the result reports `words_done / words_total` so any cut
run announces the shortfall instead of looking finished.

Why not cap by default: these lists are alphabetical, and both caps truncate
mid-list. A `common.txt` run cut at 400 requests only ever tests the `a`
entries, and nothing in the output would say so.

## Choosing a wordlist

Five lists are vendored in `data/`. They differ in what they contain, not just
in size:

| List | Entries | Contents | Pick it when |
|---|---|---|---|
| `quickhits.txt` | 2,571 | Config, backup, VCS and credential files: `.env`, `.git/config`, `wp-config.php.bak` | Always worth a pass. Highest signal per request, cheapest to finish |
| `common.txt` | 4,751 | Mixed directories and filenames, alphabetical | You know nothing about the target yet |
| `raft-small-files.txt` | 11,424 | Filenames only, almost no directories | The crawl already mapped the tree and you want files inside a known directory |
| `raft-small-directories.txt` | 20,115 | Directory names | Mapping structure from the site root |
| `raft-medium-directories.txt` | 29,999 | Directory names, wider set | Only when the scope affords this much for one directory |
| `DirBuster-2007_directory-list-2.3-small.txt` | 87,649 | Classic DirBuster directory list | A wide directory sweep when the budget allows minutes, not seconds |
| `DirBuster-2007_directory-list-2.3-medium.txt` | 220,544 | Same list, wider | Overnight lab sweeps only |
| `DirBuster-2007_directory-list-2.3-big.txt` | 1,273,784 | Everything DirBuster ever shipped | Once, on a lab, with a fast target and nothing else to do |

Decide in this order:

1. **Compute the budget.** Affordable requests per directory =
   `(rate_per_sec × max_duration_s) / n_targets − calibration_samples`.
2. **Pick a list that fits inside it.** If the list has more entries than the
   budget, the run is cut mid-list — and these lists are alphabetical, so a
   truncated `common.txt` only ever tests the `a` entries. A smaller list you
   finish beats a bigger one you abandon.
3. **Derive extensions from evidence.** `.php` in crawled URLs means
   `--ext php`. Do not invent extensions the crawl never showed.
4. **Match the directory.** Site root gets a directories list; a known
   subdirectory gets files and `quickhits`.

`common.txt` across five directories is 24,000 requests; at 10 req/s that is
forty minutes of a twenty-minute budget. The list choice is a budget decision
before it is a taste decision.

## Speed: throughput is the smallest of three ceilings

`throughput = min(rate_per_sec, concurrency / response_time, limiter_ceiling)`

- `--rate` is the mutual allowance, one token per `1/rate` seconds.
- `--concurrency` is how many requests are in flight; the httpx pool is sized
  to it. Before that it was 100 no matter what the flag said, so anything
  above 100 was silently queued.
- The limiter itself tops out near **875 req/s** in one event loop — asking for
  `--rate 10000` measures the same as 1000. It cannot go faster.
- A slow target binds on `concurrency / response_time`. Measure the response
  time before blaming anything: `curl -o NUL -w "%{time_total}"`.

So: large target latency → raise concurrency. Fast target → the limiter is the
wall and no flag helps. `--rate 1000 --concurrency 1000` is the practical max.

## Calibration

Every directory is probed with random nonexistent paths first. Whatever comes
back defines the "this does not exist" response, and matches are filtered.

- Stable catch-all → filtered on `(status, length)`.
- Catch-all that varies per request → matched on status alone. Real hits
  sharing that status are lost; this is the known soft-404 blind spot.
- `--calibration 0` disables it. Against an app that returns 200 everywhere,
  every word becomes a hit and the output is worthless.

## What it returns

`FuzzResult`: `hits` (url, status, length), `requests` (full audit trail),
`words_done` / `words_total`, `requests_sent`, `filtered`, `stopped_reason`
(`exhausted`, `max_requests`, `time_budget`).

`filtered` matters as much as `hits`: everything filtered means the target has
a catch-all; nothing filtered means calibration found nothing to compare
against, and the hits deserve suspicion.

## Boundaries

GET only. No parameters, no fuzzing of values — that is the vuln modules' job
on params they already have. No recursion into discovered directories: the
engine decides whether a new directory earns its own run.
