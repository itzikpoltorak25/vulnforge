---
name: crawler
description: Use when discovering a target's endpoints before running scan modules.
---

# Crawler

Finds the endpoints of an authorized target by walking the site and reading
its JavaScript. It is the first phase of a scan and the input every vuln
module consumes.

## Running it

Smoke run, human or agent driven:

```
.venv\Scripts\python -m modules.crawler https://target.test --max-pages 200 --rate 5
```

Run it through the project's venv (`.venv\Scripts\python` on Windows,
`.venv/bin/python` elsewhere). Out-of-scope refusals collapse to a count line
on stderr; the full list is in `--json`. A clean finish prints
`crawl complete`.

The CLI crawls with Chromium by default, so a client-rendered app is actually
visited. One-time install, and exit code 3 means it is missing:

```
playwright install chromium
```

Add `--json` for the full `CrawlResult`. In code (the library default stays
plain HTTP so tests and callers do not need a browser):

```python
from modules.crawler import CrawlConfig, crawl
from modules.crawler.browser import BrowserFetcher
from modules.scope import load_scope

config = CrawlConfig(start_url="https://target.test", max_pages=200, scope=load_scope("scope.toml"))
result = await crawl(config, fetcher=BrowserFetcher(config))  # drop fetcher= for plain HTTP
```

`scope` is a required field of `CrawlConfig`, not an optional argument — a
config that cannot name its scope cannot be built, so no call path can crawl
unscoped. Pass `transport=httpx.MockTransport(...)` when testing; never hit a
real host from a test.

## Scope is enforced, not advisory

`--scope` defaults to `scope.toml` (committed, currently the local Juice Shop
lab). The seed is checked before the first request — out of scope means
nothing is sent at all:

```
$ python -m modules.crawler http://127.0.0.1:8888/
out of scope: http://127.0.0.1:8888/ — no target rule matches 127.0.0.1:8888 (http)
scope file: /opt/data/projects/vulnforge/scope.toml
$ echo $?
2
```

Enforcement is structural, not remembered. `crawl()` wraps the transport in
`ScopeTransport`, so every request — including a redirect target — passes the
allowlist before it leaves the process. Discovered URLs that fall outside
scope never enter the frontier, and a redirect to another host is recorded in
`denied` instead of followed.

## Knobs

| Field | Default | Why you would change it |
|---|---|---|
| `max_depth` | 3 | Deeper is rarely worth the budget; most apps are 2 clicks deep |
| `max_pages` | 500 | Hard cap on fetched pages, the main cost lever |
| `max_duration_s` | 180 | Wall-clock cap. A crawl must never eat the scan budget |
| `rate_per_sec` | 5 | Requests per second, evenly spaced, per crawl |
| `concurrency` | 5 | In-flight requests; the rate limiter still governs pacing |
| `timeout_s` | 10 | Per request |

`rate_per_sec` and `concurrency` are separate on purpose: concurrency keeps
the pipe full, the limiter decides how fast the pipe drains. Raising
concurrency without raising the rate buys nothing.

## What it returns

`CrawlResult`:

- `endpoints` — deduplicated, normalized URLs. Each carries `source`
  (`seed`, `html`, `js`, `redirect`), `depth`, `parent`, and `query_params`.
- `requests` — one `RequestLog` per outbound request: status, duration,
  bytes, error. This is the audit trail, do not drop it.
- `pages_fetched`, `stopped_reason` (`exhausted`, `max_pages`, `time_budget`).

Routes built at runtime appear with `EXPR` in place of the unknown part,
e.g. `/api/v1/products/EXPR/reviews`. They are reported but never fetched —
there is no valid request to make. Feed them to the fuzzer with the `EXPR`
segment replaced by a wordlist entry.

## Boundaries

Two fetchers, one crawl loop. `BrowserFetcher` renders documents in Chromium and
hands files (bundles, downloads) to plain HTTP — rendering a `.js` gives you
Chromium's wrapper, not JavaScript. The loop only needs `fetch()` and `denied`,
so either fetcher drops in.

Still out of reach:

- URLs assembled from server responses after a redirect chain the browser
  short-circuits.
- Bundles served only after login. There is no auth support yet.
- Forms are recorded with their method but only ever fetched with GET.

Scope is enforced twice under the browser: `page.route` aborts off-scope
subresources before Chromium sends them, and the HTTP side keeps its
`ScopeTransport`. A browser that could follow an off-host XHR would quietly
break the one guarantee this project makes.

## robots.txt is obeyed, and what it hides is reported

Read once per crawl, before the first page. Disallowed paths are not fetched —
and not silently dropped either, because the interesting paths are usually the
hidden ones (`/ftp` on Juice Shop):

```python
CrawlResult.disallowed  # ["http://127.0.0.1:3000/admin.html", ...]
```

The seed is the exception: it is fetched because you asked for it. Everything
below it obeys robots. Under the browser the same rule runs in `page.route`,
so an XHR to a disallowed path is aborted before Chromium sends it.

Render assets are blocked there too — the browser does not download css, images
or fonts, since nothing in this crawler looks at them.

## What counts as an endpoint

- **Render assets are dropped on sight** — css, sourcemaps, images, fonts,
  media, `.ico` — neither fetched nor reported. They are not injection surface
  and they used to make up a third of the endpoint count.
- **Bundles are read, not reported.** A `.js` URL still gets fetched and
  parsed, because that is where the SPA's routes come from; the bundle itself
  never appears in `endpoints`.
- **Downloads stay.** A linked `.zip`, `.sql` or `.pdf` is a finding, not
  noise, so it remains an endpoint.

If you widen `STATIC_SUFFIXES` in `crawler.py`, check the fuzzer first: it is
what discovers artefacts by wordlist, so anything the crawler drops must be
something the fuzzer already hunts.

## Contract for module authors

Treat `endpoints` as untrusted input. It is attacker-influenced data: a target
can point it anywhere in scope. Re-validate scope before probing, and never
follow a discovered URL to a host the operator did not authorize — pass the
same `Scope` into your own `ScopeTransport` rather than trusting this list.
