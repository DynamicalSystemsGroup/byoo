# Checks of the WP1 record

These scripts are tests of the record (`docs/d1-commonality-variability.md` and its tables), not base code. They live outside any base code path, add no dependency to `pyproject.toml`, and read the reference checkouts of `work-packages/references.md` only through `git show` and `git ls-tree` at the recorded hashes (nothing is written there).

- `assemble.py` joins `docs/d1-parts/rows-{core,checks,ops-mcp,tbox-lifecycle}.csv` into `docs/d1-classification.csv`, `rows-{coupling,policy}.csv` into `docs/d1-coupling-policy.csv`, and normalises `gaps.csv` into `docs/d1-gaps.csv`. It fails on a bad header or a duplicate id. Standard library only.
- `check.py SUBCOMMAND` runs one check; each exits non-zero on failure.

| Subcommand | Requirement |
|---|---|
| `schema` | R-1 columns, class vocabulary, `SPLIT:` in mixed rows, unique ids |
| `coverage` | R-2 every module, `contracts/` file, `scat.ttl` term, lifecycle stage and L1-L20 has a row; no row for a missing module |
| `terms` | R-3 string literals equal to a stage, status, role or node type lie in a row |
| `resolve` | R-4 every row's path and line range resolves at its hash |
| `coupling` | R-5 every `requiredFrom` line and every `"done"` literal in `checks/` and `ops/` lies in a coupling or policy row |
| `policy` | R-6 each survey "Policy in code" location has a row |
| `gaps`, `gap-refs` | R-7 verdict vocabulary, evidence; the `file:line` citations resolve |
| `breakdown` | R-12 ids cited in the record exist, the record names each input path; prints SKIP while the record is absent |

Run everything from the repository root (needs `uv`; rdflib comes in with `--with`):

```
docs/d1-checks/run_all.sh                 # assemble, then PASS/FAIL/SKIP per check; non-zero if any fails
uv run --no-project --isolated --with rdflib python -I docs/d1-checks/check.py all
```

`--docs DIR` points the checks at another copy of the tables (used to trial that they fail when they should).
