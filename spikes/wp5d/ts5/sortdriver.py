"""TS-5 scratch: a sorting git merge driver for a one-record-per-line Turtle store.

Throwaway measurement code (WP5d-U3), not carried into the base. Called by git as
`python sortdriver.py %O %A %B` (ancestor, ours, theirs). The store is append-only, so the merge is the
union of the records of the two sides, written once each and sorted by (at, id); the header comes from ours.
Exit 0 means a clean merge, with the result left in the %A file.
"""

import re
import sys
from pathlib import Path

REC = re.compile(r'^r:(?P<id>[0-9a-f]+) .*b:at "(?P<at>[^"]*)"')


def split(text):
    head, recs = [], {}
    for line in text.splitlines():
        m = REC.match(line)
        if m:
            recs.setdefault(m["id"], (m["at"], line))
        else:
            head.append(line)
    return head, recs


def main(o, a, b):
    ours = Path(a).read_text(encoding="utf-8")
    theirs = Path(b).read_text(encoding="utf-8")
    head, ra = split(ours)
    _, rb = split(theirs)
    for k, v in rb.items():
        if k in ra and ra[k][1] != v[1]:
            return 1  # same id, different bytes: a collision a person must see
        ra.setdefault(k, v)
    body = [
        line
        for _, (_, line) in sorted(
            ((k, v) for k, v in ra.items()), key=lambda kv: (kv[1][0], kv[0])
        )
    ]
    Path(a).write_text(
        "\n".join(head).rstrip("\n") + "\n\n" + "\n".join(body) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
