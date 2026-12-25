"""WP5c U7 (R-16): the base's completeness checkers against SCAT's code, over the corpus of SCAT's suite.

Runs in SCAT's environment (it imports `scat_tools`), by `tests/domain/test_completeness_differential.py`:

    uv run --frozen --package scat-tools python tests/domain/scat_completeness_differential.py CORPUS OUT.json [COUNT] [--scratch DIR]

For each distinct vault of the corpus it makes a record of every page (id: the path; type: the page type, or
`untyped`), with the loader facts the two rules need, and runs two completeness rules stated as data:

- SCAT-LINK-DANGLING-BODY, reference resolution over `body_links` (a body link that is not a row end of a
  narrative; a name no page has is a value that is no record's id);
- SCAT-UNCODED, connectivity of a narrative over `node_links` (the pages its body links reach that are node
  pages), count 1 (the optional COUNT argument seeds a defect).

and compares the findings with those SCAT's functions return for the whole vault: for dangling, one per
(page, link name); for uncoded, one per page. Findings are compared as a SET of distinct keys, as in
`scat_differential.py`: SCAT merges findings of equal text on one line (two links to the same missing name on a
line are one problem), where the base reports each value, so multiplicity is hidden and not compared. SCAT-NOEDGES and SCAT-LINK-NOTINTABLE stay on
their functions (reasons in the test). The vaults are written under `--scratch DIR` (the test's `tmp_path`), or
without it in a temporary folder removed when the run ends.
"""

import argparse
import contextlib
import gzip
import hashlib
import json
import tempfile
from pathlib import Path

from rdflib import Namespace
from scat_tools.checks import run as checks_run
from scat_tools.checks.ctx import NODE_TYPES, PAGE_TYPES, Ctx
from scat_tools.vault import read_vault

from byoo.domain import Domain, FieldDecl, Record, RecordTypeDecl, load_registry, run

assert Namespace  # (kept for symmetry with the other helpers)

TYPES = (*sorted(PAGE_TYPES), "untyped")


def domain() -> Domain:
    def field(key, target):
        return FieldDecl(key, None, None, target)

    def rtype(key):
        fields = (field("body_links", "page"), field("node_links", "node"))
        return RecordTypeDecl(key, key, None, None, (), fields)

    return Domain({t: rtype(t) for t in TYPES}, {})


def rules(count: int):
    decl = {
        "rules": {
            "SCAT-LINK-DANGLING-BODY": {
                "kind": "completeness-reference-resolution",
                "tier": "error",
                "sense": "hard",
                "types": list(TYPES),
                "fields": ["body_links"],
            },
            "SCAT-UNCODED": {
                "kind": "completeness-connectivity",
                "tier": "warning",
                "sense": "soft",
                "types": ["narrative"],
                "fields": ["node_links"],
                "count": count,
            },
        }
    }
    return decl


def records(vault) -> list[Record]:
    ctx = Ctx(vault, None)
    out = []
    for page in vault.pages:
        row_ends = ctx.row_ends(page)
        body = []
        for link in page.body_links:
            if (link.line, link.column) in row_ends and ctx.is_narrative(page):
                continue  # a row end: SCAT-END-NOPAGE grades it, not this rule
            found = vault.by_name.get(link.target, ())
            body.append(found[0].path if found else f"name:{link.target}")
        nodes = []
        for link in page.links:
            if ctx.type_of(link.target) in NODE_TYPES:
                nodes.append(ctx.page(link.target).path)
        kind = page.type_key if ctx.typed(page) else "untyped"
        out.append(Record(page.path, kind, {"body_links": body, "node_links": nodes}))
    return out


def main(corpus_path, out_path, count="1", *, scratch):
    with gzip.open(corpus_path, "rt", encoding="utf-8") as f:
        corpus = json.load(f)
    blobs, calls = corpus["blobs"], corpus["calls"]
    dom = domain()
    reg = load_registry(rules(int(count)), dom, tiers={"error", "warning"})
    tmp = Path(scratch)
    tmp.mkdir(parents=True, exist_ok=True)
    seen, stats = set(), {r: {"oracle": 0, "base": 0, "mismatches": []} for r in reg.rules}
    for call in calls:
        vkey = hashlib.sha1(json.dumps(call["files"], sort_keys=True).encode()).hexdigest()
        if vkey in seen:
            continue
        seen.add(vkey)
        root = tmp / vkey
        for rel, h in call["files"].items():
            p = root / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(blobs[h].encode("utf-8", "surrogateescape"))
        root.mkdir(exist_ok=True)
        vault = read_vault(root)
        report = checks_run._run(vault, vault.pages, True, None, None, None)
        oracle = {r: set() for r in reg.rules}
        for p in (q.to_dict() for q in report.problems):
            if p["rule"] == "SCAT-LINK-DANGLING-BODY":
                oracle[p["rule"]].add((p["file"], "name:" + p["where"][len("link [[") : -2]))
            elif p["rule"] == "SCAT-UNCODED":
                oracle[p["rule"]].add((p["file"], ""))
        base = {r: set() for r in reg.rules}
        for f in run(reg, dom, records(vault)):
            value = f.message.split("`")[1] if f.rule == "SCAT-LINK-DANGLING-BODY" else ""
            base[f.rule].add((f.record, value))
        for r, st in stats.items():
            st["oracle"] += len(oracle[r])
            st["base"] += len(base[r])
            if oracle[r] != base[r] and len(st["mismatches"]) < 5:
                st["mismatches"].append(
                    {
                        "vault": vkey,
                        "oracle_only": sorted(oracle[r] - base[r]),
                        "base_only": sorted(base[r] - oracle[r]),
                    }
                )
            if oracle[r] != base[r]:
                st["mismatch_vaults"] = st.get("mismatch_vaults", 0) + 1
    out = {"calls": len(calls), "vaults": len(seen), "rules": stats}
    Path(out_path).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("corpus")
    ap.add_argument("out")
    ap.add_argument("count", nargs="?", default="1")
    ap.add_argument("--scratch", help="the folder the vaults are written in (else a temporary one)")
    a = ap.parse_args()
    with (
        contextlib.nullcontext(a.scratch)
        if a.scratch
        else tempfile.TemporaryDirectory(prefix="completeness-")
    ) as scratch:
        main(a.corpus, a.out, a.count, scratch=scratch)
