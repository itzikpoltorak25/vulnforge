---
name: fuzzer
description: Use when discovering endpoints no link points to, on an authorized target.
---

# Fuzzer

Takes directories and asks what else is in them. The crawler finds what the
site links to; the fuzzer finds what it does not. It consumes the crawler's
targets and produces endpoints for the vuln modules.

## Running it

```
python -m modules.fuzzer --target https://t.test/api \
    --rate 10 --max-requests 2000 --max-duration 300
```

Multiple `--target` flags for multiple directories. `--json` dumps the full
result.

## The limits are scope data

`rate_per_sec`, `max_requests` and `max_duration_s` are **required**. They come
from the engagement scope, not from this module — a missing one raises instead
of falling back to a default. Whatever decides the scope fills them in; this
module only applies them.

That separation is deliberate. Nothing here makes a judgement call about how
hard to hit a target.

## Budget arithmetic, before you run

Requests = `targets × (calibration_samples + words × (1 + len(extensions)))`.

The vendored wordlists are not small:

| List | Entries |
|---|---|
| `data/common.txt` | 4,752 |
| `data/quickhits.txt` | 2,571 |
| `data/raft-small-directories.txt` | 20,115 |

`common.txt` across five directories is 24,000 requests. At 10 req/s that is
forty minutes, and `max_requests` will cut it off mid-list long before the
interesting word — decide which directory is worth the list before pointing
one at it.

## Calibration

Every directory is probed with random nonexistent paths first. Whatever comes
back defines the "this does not exist" response, and matches are filtered.

- Stable catch-all → filtered on `(status, length)`.
- Catch-all that varies per request → matched on status alone. Real hits that
  share that status are lost; this is the known soft-404 blind spot.
- `--calibration 0` disables it. Against an app that returns 200 everywhere,
  every word becomes a hit and the output is worthless.

## What it returns

`FuzzResult`: `hits` (url, status, length), `requests` (full audit trail),
`requests_sent`, `filtered`, and `stopped_reason` (`exhausted`, `max_requests`,
`time_budget`).

`filtered` matters as much as `hits`: a run where almost everything was
filtered means the target has a catch-all, and a run where nothing was
filtered means calibration found nothing to compare against.

## Boundaries

GET only. No parameters, no fuzzing of values — that is the vuln modules' job
on params they already have. No recursion into discovered directories: the
engine decides whether a new directory earns its own run.
