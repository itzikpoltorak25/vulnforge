# Vendored wordlists

These files are copied verbatim from [SecLists](https://github.com/danielmiessler/SecLists),
pinned at commit `0aa4d39c6516` (master), path `Discovery/Web-Content/`.

| File | Entries | Use |
|---|---|---|
| `quickhits.txt` | 2,571 | Config, backup, VCS and credential files |
| `common.txt` | 4,751 | Mixed directories and filenames, the general baseline |
| `raft-small-files.txt` | 11,424 | Filenames, for fuzzing inside an already-mapped directory |
| `raft-small-directories.txt` | 20,115 | Directory names, for mapping structure from the root |
| `raft-medium-directories.txt` | 29,999 | Directory names, wider set, expensive |

Redistributed under the MIT licence in `LICENSE`, same as upstream.

They are vendored rather than downloaded at runtime so a scan does not depend
on network access to GitHub, and so results are reproducible: the same scan
with the same config uses the same list.

Note the size before pointing one at a target. `raft-small-directories.txt`
across ten crawled directories is 200,000 requests.
