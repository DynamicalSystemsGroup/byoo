"""WP5e-U5: the recorded probe corpus of the eight rules (generated broken vaults), in the format of the corpus.

Runs in SCAT's environment (it imports `scat_tools` and SCAT's own test helpers):

    uv run --frozen --package scat-tools python tests/domain/scat_probe_corpus.py          # write the file
    uv run --frozen --package scat-tools python tests/domain/scat_probe_corpus.py --check  # is the file current?

Either takes `--scratch DIR`, the folder the vaults are built in (the test's `tmp_path`); without it they are built
in a temporary folder removed when the run ends.

The recorded corpus (`data/scat_corpus.json.gz`) is what SCAT's own suite checks. It is a record of what SCAT's
authors thought of, so it may leave a rule thin: one of the eight might never fire in it, or a chain of statements
may never be longer than three hops. This file is generated instead of recorded: each vault is SCAT's clean fixture
vault (`tests/checks/helpers.py:base()`) with one thing broken, so that every variant of each of the eight fires, and
a family of narratives that tell chains of 5, 8 and 20 hops, a branching tree, a chain with a gap, a cycle and hops
that another narrative tells (the cases SCAT-NARRATIVE-PARTS must get right). It is replayed by the same
differential (`scat_differential.py`) as the recorded corpus, and the seeded-defect tests run on it because it is
small and every rule fires in it. The probes of `docs/rule-form/scat_side.py` are reused as they stand.
"""

import argparse
import contextlib
import gzip
import hashlib
import json
import random
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if (
    __name__ == "__main__"
):  # a program, run in SCAT's environment: it reaches the probes and SCAT's helpers
    sys.path.insert(0, str(ROOT / "docs" / "rule-form"))
    sys.path.insert(0, str(ROOT / "packages" / "scat-tools" / "tests" / "checks"))

import helpers as H  # SCAT's own test helpers
import scat_side  # the probes of the classification by run
from scat_tools.vault import read_vault

OUT = ROOT / "tests" / "domain" / "data" / "scat_corpus_probes.json.gz"
PROBES = dict(scat_side.PROBES)  # name -> (files changed, paths removed)


def concerns(n: int) -> dict[str, str]:
    return {f"concern/c{i}.md": H.doc("concern", f"C{i}") for i in range(1, n + 1)}


def told(*hops: tuple[int, int], status: str = "done") -> dict[str, str]:
    """The desk narrative telling these hops, one statement for each, in the order given (`reinforces`)."""
    items = "\n".join(f"- [[c{a}]] reinforces [[c{b}]]" for a, b in hops)
    return {scat_side.DESK: H.narrative(status=status, section="## Statements\n\n" + items + "\n")}


def scrambled(pairs: list[tuple[int, int]], seed: int) -> list[tuple[int, int]]:
    """The hops in a fixed random order and with each hop written in a random direction."""
    rng = random.Random(seed)
    out = [(a, b) if rng.random() < 0.5 else (b, a) for a, b in pairs]
    rng.shuffle(out)
    return out


def probe(name: str, files: dict[str, str]) -> None:
    PROBES[name] = (files, ())


def chain(n: int) -> list[tuple[int, int]]:
    return [(i, i + 1) for i in range(1, n + 1)]


def kiosk(*hops: tuple[int, int]) -> dict[str, str]:
    items = "\n".join(f"- [[c{a}]] reinforces [[c{b}]]" for a, b in hops)
    return {
        H.KIOSK: H.narrative(
            "Kiosk pitch", status="done", section="## Statements\n\n" + items + "\n"
        )
    }


# chains of 5, 8 and 20 hops, written out of order and in both directions: one connected part, no finding
for hops in (5, 8, 20):
    probe(f"hops-chain-{hops}", {**concerns(hops + 1), **told(*scrambled(chain(hops), hops))})
    probe(f"hops-chain-{hops}-in-order", {**concerns(hops + 1), **told(*chain(hops))})
    probe(
        f"hops-chain-{hops}-reversed",
        {**concerns(hops + 1), **told(*[(b, a) for a, b in reversed(chain(hops))])},
    )
    # the same chain with one hop left out in the middle: two parts, and the finding names the second part's first statement
    gap = [h for h in chain(hops) if h != (hops // 2, hops // 2 + 1)]
    probe(f"hops-chain-{hops}-gap", {**concerns(hops + 1), **told(*scrambled(gap, hops + 1))})
    # the missing hop is told by another narrative: connected in the vault, two parts in this narrative
    probe(
        f"hops-chain-{hops}-gap-told-elsewhere",
        {
            **concerns(hops + 1),
            **told(*scrambled(gap, hops + 2)),
            **kiosk((hops // 2, hops // 2 + 1)),
        },
    )
# a cycle (one part) and a cycle with an island (two parts)
probe("hops-cycle", {**concerns(6), **told((1, 2), (2, 3), (3, 4), (4, 5), (5, 1))})
probe("hops-cycle-island", {**concerns(8), **told((1, 2), (2, 3), (3, 1), (5, 6), (6, 7), (7, 5))})
# a branching tree of 14 hops (a binary tree of 15 nodes), written out of order: one part; and with one branch
# cut away from the rest: two parts
tree = [(i, 2 * i) for i in range(1, 8)] + [(i, 2 * i + 1) for i in range(1, 8)]
probe("hops-tree", {**concerns(15), **told(*scrambled(tree, 3))})
cut = [h for h in tree if h != (3, 7)]
probe("hops-tree-cut", {**concerns(15), **told(*scrambled(cut, 4))})
probe(
    "hops-tree-cut-told-elsewhere",
    {**concerns(15), **told(*scrambled(cut, 5)), **kiosk((3, 7))},
)
# a star (one node of many hops) and a statement that is itself a long path
probe("hops-star", {**concerns(10), **told(*scrambled([(1, i) for i in range(2, 11)], 6))})
probe(
    "hops-long-path",
    {
        **concerns(12),
        scat_side.DESK: H.narrative(
            status="done",
            section="## Statements\n\n- "
            + " reinforces ".join(f"[[c{i}]]" for i in range(1, 11))
            + "\n- [[c11]] reinforces [[c12]]\n",
        ),
    },
)
# the same pages told by two narratives, each in one part and each in two parts
probe(
    "hops-two-narratives-differ",
    {**concerns(6), **told((1, 2), (2, 3), (4, 5)), **kiosk((1, 2), (2, 3), (3, 4), (4, 5))},
)
# parts of one narrative that is judged at draft (a warning at any status) and a statement that is not a statement
probe(
    "hops-draft",
    {**concerns(6), **told((1, 2), (3, 4), status="draft")},
)
probe(
    "hops-with-bad-item",
    {
        **concerns(6),
        scat_side.DESK: H.narrative(
            status="done",
            section="## Statements\n\n- [[c1]] reinforces [[c2]]\n- [[c3]] cares for [[c4]]\n"
            "- [[c5]] reinforces [[c6]]\n",
        ),
    },
)


# SCAT-TABLE-HEADER beyond the classification's probes: a fifth cell, a missing cell, the names in capitals (right),
# a separator with colons (right) and a separator cell that is not dashes
for st in ("draft", "done"):
    good_row = scat_side.GOOD_ROW
    for name, kwargs in {
        "extra-cell": {"header": "| from | type | to | note | more |"},
        "fewer-cells": {"header": "| from | type | to |"},
        "capitals": {"header": "| From | TYPE | To | Note |"},
        "colons": {"sep": "|:---|---:|:---:|---|"},
        "sep-not-dashes": {"sep": "|---|--x-|---|---|"},
        "sep-no-dashes": {"sep": "| | | | |"},
    }.items():
        probe(f"header-{name}@{st}", scat_side.narrow(st, H.table(good_row, **kwargs)))
# SCAT-TABLE-ROW and SCAT-STATEMENT at the status that makes them an error or a warning have probes in scat_side; here
# a row with the right cells but a pipe escaped inside a cell, and a statement with an alias
probe(
    "row-escaped-bar",
    scat_side.narrow(
        "done", H.table(scat_side.GOOD_ROW, "| [[staff]] | holds | [[safe-handling]] | a \\| b |")
    ),
)
probe(
    "stmt-alias",
    scat_side.stated(
        "done", *scat_side.GOOD_ITEMS, "- [[staff|the staff]] holds [[safe-handling|safe handling]]"
    ),
)
probe(
    "stmt-ambiguous-name",
    {
        **scat_side.stated("done", *scat_side.GOOD_ITEMS, "- [[staff]] holds [[twin]]"),
        "concern/twin.md": H.doc("concern", "Twin"),
        "affordance/twin.md": H.doc("affordance", "Twin"),
    },
)
# SCAT-STATEMENT: text outside the links of an item, on one side only and on both (the shape has an `||` between the
# two lengths: a probe of each side alone is what tells it from `&&`; WP5e-U5 review)
for name, item in {
    "stmt-lead-only": "- words [[staff]] holds [[safe-handling]]",
    "stmt-trail-only": "- [[staff]] holds [[safe-handling]] and more",
    "stmt-lead-and-trail": "- words [[staff]] holds [[safe-handling]] and more",
}.items():
    probe(name, scat_side.stated("done", *scat_side.GOOD_ITEMS, item))
# SCAT-MODE-CONFIG (shipped, a relay of the loader's verdict on the attribution key)
probe("mode-key-missing", {"scat.toml": "[caps]\nstakeholder = 3\n"})
probe("mode-bad-value", {"scat.toml": "attribution = 'sometimes'\n[caps]\nstakeholder = 3\n"})


def write_vault(root: Path, name: str) -> dict[str, str]:
    files, remove = PROBES[name]
    merged = H.base()
    merged.update(files)
    for r in remove:
        merged.pop(r)
    for rel, text in merged.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return merged


def build(tmp: Path) -> dict:
    """The probe corpus, its vaults built under the folder `tmp`."""
    blobs: dict[str, str] = {}
    calls = []
    for name in sorted(PROBES):
        root = tmp / name
        merged = write_vault(root, name)
        vault = read_vault(root)
        files = {}
        for rel, text in sorted(merged.items()):
            h = hashlib.sha1(text.encode("utf-8")).hexdigest()
            blobs.setdefault(h, text)
            files[rel] = h
        calls.append(
            {
                "probe": name,
                "files": files,
                "pages": [p.path for p in vault.pages],
                "whole": True,
                "focus": None,
                "as_done": None,
                "vault_rules": None,
            }
        )
    return {"blobs": blobs, "calls": calls}


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="is the recorded file what this makes?")
    ap.add_argument("--scratch", help="the folder the vaults are built in (else a temporary one)")
    a = ap.parse_args(argv)
    with (
        contextlib.nullcontext(a.scratch)
        if a.scratch
        else tempfile.TemporaryDirectory(prefix="probe-corpus-")
    ) as scratch:
        data = json.dumps(build(Path(scratch)), separators=(",", ":"), sort_keys=True)
    if a.check:
        have = None
        if OUT.is_file():
            with gzip.open(OUT, "rt", encoding="utf-8") as f:
                have = json.load(f)
        if have is None or json.dumps(have, separators=(",", ":"), sort_keys=True) != data:
            print(
                f"{OUT} is not what this script generates; run it without --check", file=sys.stderr
            )
            return 1
        return 0
    with gzip.GzipFile(OUT, "wb", compresslevel=9, mtime=0) as f:
        f.write(data.encode("utf-8"))
    print(f"wrote {len(PROBES)} probe vaults to {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
