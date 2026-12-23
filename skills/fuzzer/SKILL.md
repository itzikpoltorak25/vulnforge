---
name: fuzzer
description: Use when discovering endpoints no link points to, on an authorized target.
---

# Fuzzer

Takes directories and asks what else is in them. The crawler finds what the
site links to; the fuzzer finds what it does not.

## Running it

```
python -m modules.fuzzer --target https://t.test/api \
    --rate 10 --max-duration 300 --wordlist modules/fuzzer/data/quickhits.txt
```

Multiple `--target` flags for multiple directories. `--json` dumps the result.

## Limits are scope data

`rate_per_sec`, `max_duration_s` and `wordlist` are **required**. They come
from the engagement scope, not from this module — a missing one raises instead
of falling back to a default. Nothing here decides how hard to hit a target.

`max_requests` is optional and unset by default, because it truncates a list
on an arbitrary boundary and leaves you with a partial sweep that looks
complete. Time is the honest cap. If the scope states a request count, set it
and the run reports `words_done / words_total` so the shortfall is visible.

## Choosing a wordlist

Five lists are vendored in `data/`. They differ in what they contain, not just
in size:

| List | Entries | Contents | Pick it when |
|---|---|---|---|
| `quickhits.txt` | 2,571 | Config, backup, VCS and credential files: `.env`, `.git/config`, `wp-config.php.bak` | Always worth a pass. Highest signal per request, cheapest to finish |
| `common.txt` | 4,752 | Mixed directories and filenames, alphabetical | You know nothing about the target yet |
| `raft-small-files.txt` | 11,424 | Filenames only, almost no directories | The crawl already mapped the tree and you want files inside a known directory |
| `raft-small-directories.txt` | 20,115 | Directory names | Mapping structure from the site root |
| `raft-medium-directories.txt` | 29,999 | Directory names, wider set | Only when the scope affords this much for one directory |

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
