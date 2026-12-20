#!/usr/bin/env python3
"""Assemble the WP1 record tables from the parts in docs/d1-parts/.

Writes docs/d1-classification.csv (four classification parts, in part order),
docs/d1-coupling-policy.csv (coupling rows then policy rows) and docs/d1-gaps.csv
(gaps, verdict spellings normalised). Fails on a bad header or a duplicate id.
Standard library only. A test tool for the record, not base code.

Usage: assemble.py [--docs DIR]   (default: the docs/ directory of this repository)
"""

import csv
import sys
from pathlib import Path

ROW_HEADER = ["id", "kind", "path", "lines", "class", "reason", "ref_hash"]
GAP_HEADER = ["id", "gap", "verdict", "scat_has_or_lacks", "ant_evidence", "scat_evidence"]
CLASS_PARTS = ["rows-core.csv", "rows-checks.csv", "rows-ops-mcp.csv", "rows-tbox-lifecycle.csv"]
COUPLING_PARTS = ["rows-coupling.csv", "rows-policy.csv"]
VERDICTS = {
    "needed by ant": "needed by ANT",
    "needed-by-ant": "needed by ANT",
    "not needed": "not needed",
    "not-needed": "not needed",
    "unknown": "unknown",
}


def read(path, header):
    with open(path, newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        head = next(rd)
        if head != header:
            sys.exit(f"FAIL {path}: header {head} != {header}")
        rows = []
        for n, r in enumerate(rd, start=2):
            if len(r) != len(header):
                sys.exit(f"FAIL {path}:{n}: {len(r)} fields, expected {len(header)}")
            rows.append(r)
    return rows


def unique(rows, label):
    seen = {}
    for r in rows:
        if r[0] in seen:
            sys.exit(f"FAIL {label}: duplicate id {r[0]}")
        seen[r[0]] = 1


def write(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(f"wrote {path} ({len(rows)} rows)")


def main():
    args = sys.argv[1:]
    docs = Path(__file__).resolve().parent.parent
    while args[:1] in (["--docs"], ["--root"]):
        if args[0] == "--docs":
            docs = Path(args[1]).resolve()
        args = args[2:]
    parts = docs / "d1-parts"
    cls = [r for p in CLASS_PARTS for r in read(parts / p, ROW_HEADER)]
    unique(cls, "classification")
    cp = [r for p in COUPLING_PARTS for r in read(parts / p, ROW_HEADER)]
    unique(cp, "coupling-policy")
    both = cls + cp
    unique(both, "classification+coupling-policy")
    gaps = read(parts / "gaps.csv", GAP_HEADER)
    unique(gaps, "gaps")
    for r in gaps:
        key = r[2].strip().lower()
        if key not in VERDICTS:
            sys.exit(f"FAIL gaps: {r[0]} has verdict {r[2]!r}")
        r[2] = VERDICTS[key]
    write(docs / "d1-classification.csv", ROW_HEADER, cls)
    write(docs / "d1-coupling-policy.csv", ROW_HEADER, cp)
    write(docs / "d1-gaps.csv", GAP_HEADER, gaps)


if __name__ == "__main__":
    main()
