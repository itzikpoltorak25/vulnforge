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
| `DirBuster-2007_directory-list-2.3-small.txt` | 87,649 | The old DirBuster list, still the best hit rate per request |
| `DirBuster-2007_directory-list-2.3-medium.txt` | 220,544 | Same list, wider. 1.9 MB |
| `DirBuster-2007_directory-list-2.3-big.txt` | 1,273,784 | Every entry DirBuster ever shipped. 14 MB, 1.27M requests |

Redistributed under the MIT licence in `LICENSE`, same as upstream.

They are vendored rather than downloaded at runtime so a scan does not depend
on network access to GitHub, and so results are reproducible: the same scan
with the same config uses the same list.

Note the size before pointing one at a target. `raft-small-directories.txt`
across ten crawled directories is 200,000 requests; the `big` DirBuster list
across five is 6.4 million. Nothing stops a run early except `--max-requests`
and the engagement's duration cap.
