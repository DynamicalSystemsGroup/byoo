"""WP2b-U2: round-trip measures for the pages <-> Turtle converter (scope R-2, R-3; decisions of the ACE).

For each sample vault the converter of `convert.py` (imported, not edited) takes pages to the Turtle store and
back to pages, twice:

  source pages --convert--> store 1 --convert--> pages 1 (first conversion)
  pages 1      --convert--> store 2 --convert--> pages 2 (second round trip)

Measures (the ACE's reading of OD1: both are measured, the pass bar is canonical stability):
  1. byte-exact: pages of pages 1 that equal the source page byte for byte (reported, not required);
  2. canonical stability: pages of pages 2 that equal pages 1 byte for byte (the pass bar), and store 2 equal
     store 1 byte for byte;
  3. the diff of the first conversion as a SCAT user would see it in git (`git diff --no-index`), classified
     (whitespace, quoting, list style, comment dropped, key order, line endings, blank lines, other) with counts
     and one sample hunk per class;
  4. meaning kept: `scat_tools.vault.read_vault` on the source and on the first-conversion vault, compared
     page by page (fields and their order, body, links, errors) and for non-pages and config;
  5. behaviour (R-3): SCAT's own golden digest (`tests/test_wp42_golden.py`, run unchanged on the
     first-conversion vault) against the golden file where it covers the vault, and in every case against the
     digest of the source vault.

The converter holds structure only, so files that are not pages (indexes, README, templates) are not carried;
for the behaviour and meaning checks they are restored from the source (the "overlay": a copy of the source
vault with the converted pages and scat.toml written over it). The overlay is also what the git diff compares.

Run (no change to pyproject or the lock):
  uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/roundtrip.py [VAULT ...]
With no argument the sample set of scope R-1 is used. Results: spikes/wp2b/out/roundtrip.json (git-ignored).
Exit 0 when every vault was measured, whether or not the pass bar holds (a negative finding is a result, printed
and in the JSON as `pass_bar_met`); non-zero only when the script itself fails.
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any

import rdflib
import yaml
from rdflib import Graph
from rdflib.compare import isomorphic
from scat_tools.vault import read_vault

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import convert as cv

REPO = HERE.parents[1]
SCAT = REPO / "packages" / "scat-tools"
OUT = HERE / "out"
GOLDEN_TEST = SCAT / "tests" / "test_wp42_golden.py"
GOLDEN_JSON = SCAT / "tests" / "golden" / "wp42_outputs.json"
SAMPLE = {
    "examples": "contracts/examples",
    "spike20": "research/toolchain/spike/vault",
    "koi36": "research/range/koi/vault",
    "node-pages210": "research/node-pages/vault",
}
# golden keys (wp42_outputs.json) that cover a sample vault, with the vault-relative folder each digests
GOLDEN_COVER = {
    "examples": {"examples": ""},
    "koi36": {"koi": ""},
    "node-pages210": {"disallowed": "disallowed", "required": "required", "optional": "optional"},
}


# --------------------------------------------------------------------------- classification of differences

CLASSES = [
    "line endings or BOM",
    "whitespace",
    "quoting",
    "list style (flow vs block)",
    "comment dropped",
    "blank lines",
    "key order",
    "table padding",
    "body text",
    "other, same frontmatter meaning",
    "other, meaning differs",
]


def _ws(x: str) -> str:
    return re.sub(r"\s+", " ", x.strip())


def _unq(x: str) -> str:
    return _ws(x).replace('"', "").replace("'", "")


def _unflow(x: str) -> str:
    return re.sub(r"[\[\]{},\-\s]", "", _unq(x))


def _fm_close(lines: list[str]) -> int | None:
    """Index of the closing fence of the frontmatter, or None."""
    if not lines or lines[0].strip() != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return i
    return None


def _fm_meaning(lines: list[str]) -> Any:
    close = _fm_close(lines)
    if close is None:
        return None
    try:
        return yaml.safe_load("\n".join(lines[1:close]) + "\n")
    except yaml.YAMLError as e:
        return f"unparseable: {e}"


def classify_block(a: list[str], b: list[str], in_body: bool, same_meaning: bool) -> str:
    if in_body:
        # a table row in a body whose cells differ only in spacing is table padding, else body text
        if (
            a
            and b
            and all(x.lstrip().startswith("|") for x in a + b)
            and [_ws(x) for x in a] == [_ws(x) for x in b]
        ):
            return "table padding"
        return "body text"
    if [_ws(x) for x in a] == [_ws(x) for x in b]:
        return "whitespace"
    if not a and all(not x.strip() for x in b) or not b and all(not x.strip() for x in a):
        return "blank lines"
    a_text, b_text = [x for x in a if x.strip()], [x for x in b if x.strip()]
    if a_text and not b_text and all(x.lstrip().startswith("#") for x in a_text):
        return "comment dropped"
    if _unq("\n".join(a)) == _unq("\n".join(b)):
        return "quoting"
    if _unflow("\n".join(a)) == _unflow("\n".join(b)):
        return "list style (flow vs block)"
    return "other, same frontmatter meaning" if same_meaning else "other, meaning differs"


def diff_page(src_bytes: bytes, rt_bytes: bytes) -> list[dict]:
    """The classified blocks of one differing page: [{class, a, b, a_start, b_start}]."""
    st = src_bytes.decode("utf-8", errors="replace")
    rt = rt_bytes.decode("utf-8", errors="replace")
    blocks: list[dict] = []
    norm = st.removeprefix("\ufeff").replace("\r\n", "\n")
    if st != norm:
        blocks.append(
            {"class": "line endings or BOM", "a": [], "b": [], "a_start": 0, "b_start": 0}
        )
    if norm == rt:
        return blocks
    a_lines, b_lines = norm.split("\n"), rt.split("\n")
    close_a = _fm_close(a_lines)
    same_meaning = _fm_meaning(a_lines) == _fm_meaning(b_lines)
    ca, cb = _fm_close(a_lines), _fm_close(b_lines)
    if ca is not None and cb is not None and a_lines[ca:] == b_lines[cb:]:
        # key order: the same lines (ignoring quotes and spacing) in another order
        seq_a = [_unq(x) for x in a_lines[1:ca] if x.strip()]
        seq_b = [_unq(x) for x in b_lines[1:cb] if x.strip()]
        if seq_a != seq_b and sorted(seq_a) == sorted(seq_b):
            return [
                *blocks,
                {
                    "class": "key order",
                    "a": a_lines[:ca],
                    "b": b_lines[:cb],
                    "a_start": 1,
                    "b_start": 1,
                },
            ]
    sm = difflib.SequenceMatcher(a=a_lines, b=b_lines, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        in_body = close_a is not None and i1 > close_a
        a, b = a_lines[i1:i2], b_lines[j1:j2]
        blocks.append(
            {
                "class": classify_block(a, b, in_body, same_meaning),
                "a": a,
                "b": b,
                "a_start": i1 + 1,
                "b_start": j1 + 1,
            }
        )
    return blocks


def sample_hunk(path: str, blk: dict) -> str:
    a, b = blk["a"], blk["b"]
    head = (
        f"--- a/{path}\n+++ b/{path}\n@@ -{blk['a_start']},{len(a)} +{blk['b_start']},{len(b)} @@\n"
    )
    return head + "".join(f"-{x}\n" for x in a) + "".join(f"+{x}\n" for x in b)


# --------------------------------------------------------------------------- meaning


def _page_view(p: Any) -> dict:
    return {
        "type": p.type,
        "fields": p.fields,
        "keys": list(p.fields),
        "body": p.body,
        "links": [(lk.target, lk.column) for lk in p.body_links],
        "error": None if p.frontmatter_error is None else p.frontmatter_error.reason,
    }


def structure_compare(src: Path, rt: Path) -> dict:
    a, b = read_vault(src), read_vault(rt)
    pa, pb = {p.path: p for p in a.pages}, {p.path: p for p in b.pages}
    diffs: Counter[str] = Counter()
    named: dict[str, list[str]] = {}
    for path in sorted(set(pa) | set(pb)):
        if path not in pa or path not in pb:
            diffs["page missing on one side"] += 1
            named.setdefault("page missing on one side", []).append(path)
            continue
        va, vb = _page_view(pa[path]), _page_view(pb[path])
        for k in va:
            if va[k] != vb[k]:
                label = {"keys": "field order", "fields": "field values"}.get(k, k)
                diffs[label] += 1
                named.setdefault(label, []).append(path)
    if a.non_pages != b.non_pages:
        diffs["non-page files"] += 1
    if a.config != b.config:
        diffs["config"] += 1
    return {
        "pages_a": len(pa),
        "pages_b": len(pb),
        "differences": dict(sorted(diffs.items())),
        "first_pages": {k: v[:5] for k, v in sorted(named.items())},
        "same": not diffs,
    }


# --------------------------------------------------------------------------- git diff as a user sees it


def _hunk_bytes(diff: bytes) -> int:
    """Bytes of the hunks of a git diff (the `@@` lines and what follows), without file headers.

    The headers carry the directories compared, so counting them would make the figure depend on the path.
    """
    total, in_hunk = 0, False
    for line in diff.splitlines(keepends=True):
        if line.startswith(b"diff --git "):
            in_hunk = False
        elif line.startswith(b"@@") and not in_hunk:
            in_hunk = True
        if in_hunk:
            total += len(line)
    return total


def git_diff(a: Path, b: Path) -> dict:
    base = ["git", "-c", "core.autocrlf=false", "diff", "--no-index", "--no-color", "--no-ext-diff"]
    num = subprocess.run(
        [*base, "--numstat", str(a), str(b)], check=False, capture_output=True, text=True
    )
    full = subprocess.run([*base, str(a), str(b)], check=False, capture_output=True)
    if num.returncode not in (0, 1) or full.returncode not in (0, 1):
        raise RuntimeError(f"git diff failed: {num.stderr or full.stderr!r}")
    files = ins = dele = 0
    for line in num.stdout.splitlines():
        x, y, _ = line.split("\t", 2)
        if x == "-":
            continue
        files += 1
        ins += int(x)
        dele += int(y)
    return {
        "files_changed": files,
        "lines_added": ins,
        "lines_removed": dele,
        "diff_bytes": _hunk_bytes(full.stdout),
    }


# --------------------------------------------------------------------------- one vault


def _load_golden_module() -> Any:
    spec = importlib.util.spec_from_file_location("scat_wp42_golden", GOLDEN_TEST)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


LINE_NO = re.compile(r"\b(lines?) \d+(?:(?:-| and )\d+)?")


def behaviour(name: str, src: Path, overlay: Path, scratch: Path) -> dict:
    """SCAT's golden digest on the source and on the converted vault, as is and with line numbers masked.

    `files-after` hashes the bytes of every file after the writing operations, so it differs whenever one page
    does; it is reported on its own and is not part of "same behaviour". The masked variant replaces the number
    in `line N`, `lines N and M` of each output, because frontmatter that gains or loses a line moves every later line number.
    """
    mod = _load_golden_module()
    golden = json.loads(GOLDEN_JSON.read_text(encoding="utf-8"))
    cover = GOLDEN_COVER.get(name, {})
    # (label, source dir, converted dir, golden key or None)
    targets = [
        (key, src / sub if sub else src, overlay / sub if sub else overlay, key)
        for key, sub in cover.items()
    ] or [(name, src, overlay, None)]
    raw_text = mod._text
    mod.REPO = Path("/")
    out = []
    for label, s, o, gkey in targets:
        mod.VAULTS = {"src": str(s), "rt": str(o)}
        digests = {}
        for variant in ("raw", "masked"):
            mod._text = (
                raw_text
                if variant == "raw"
                else lambda thunk: LINE_NO.sub(r"\1 N", raw_text(thunk))
            )
            digests[variant] = (
                mod.digest("src", scratch / f"{label}-{variant}-src"),
                mod.digest("rt", scratch / f"{label}-{variant}-rt"),
            )
        mod._text = raw_text
        d_src, d_rt = digests["raw"]
        m_src, m_rt = digests["masked"]
        keys = sorted(set(d_src) | set(d_rt))
        views = [k for k in keys if k != "files-after"]
        raw_diff = [k for k in views if d_src.get(k) != d_rt.get(k)]
        masked_diff = [k for k in views if m_src.get(k) != m_rt.get(k)]
        row = {
            "target": label,
            "outputs_compared": len(views),
            "golden_applies": gkey is not None,
            "outputs_differ_raw": len(raw_diff),
            "outputs_differ_raw_first": raw_diff[:4],
            "outputs_differ_line_numbers_masked": len(masked_diff),
            "outputs_differ_masked_first": masked_diff[:4],
            "files_after_differs": d_src.get("files-after") != d_rt.get("files-after"),
            "same_as_source": not masked_diff,
            "same_as_source_raw": not raw_diff,
        }
        if gkey is not None:
            want = golden[gkey]
            gk = sorted((set(want) | set(d_rt)) - {"files-after"})
            row["golden_keys"] = len(want)
            row["source_vs_golden_differ"] = sum(1 for k in gk if d_src.get(k) != want.get(k))
            row["converted_vs_golden_differ"] = sum(1 for k in gk if d_rt.get(k) != want.get(k))
            row["source_files_after_vs_golden_differs"] = d_src.get("files-after") != want.get(
                "files-after"
            )
        out.append(row)
    return {
        "targets": out,
        "same": all(r["same_as_source"] for r in out),
        "same_raw": all(r["same_as_source_raw"] for r in out),
    }


def measure(name: str, src: Path, work: Path) -> dict:
    base = f"urn:scat:{name}:"
    src_vault = read_vault(src)
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)

    g1, rep1 = cv.pages_to_graph(src_vault, base)
    ttl1 = cv.graph_to_turtle(g1)
    pages1 = work / "pages1"
    _, rrep1 = cv.turtle_to_pages(ttl1, src_vault, pages1)

    # the first-conversion vault as a whole: the source with the converted pages written over it
    overlay = work / "overlay"
    shutil.copytree(src, overlay)
    for p in src_vault.pages:
        if (pages1 / p.path).is_file():
            (overlay / p.path).write_bytes((pages1 / p.path).read_bytes())
    if (pages1 / "scat.toml").is_file():
        (overlay / "scat.toml").write_bytes((pages1 / "scat.toml").read_bytes())

    v1 = read_vault(overlay)
    g2, rep2 = cv.pages_to_graph(v1, base)
    ttl2 = cv.graph_to_turtle(g2)
    pages2 = work / "pages2"
    _, rrep2 = cv.turtle_to_pages(ttl2, v1, pages2)
    overlay2 = work / "overlay2"
    shutil.copytree(overlay, overlay2)
    for p in v1.pages:
        (overlay2 / p.path).write_bytes((pages2 / p.path).read_bytes())
    g3, rep3 = cv.pages_to_graph(read_vault(overlay2), base)
    ttl3 = cv.graph_to_turtle(g3)
    moved = sorted({str(p).rsplit("#", 1)[-1] for _, p, _ in g1 ^ g2})
    moved_n = len(g1 ^ g2)

    paths = sorted(p.path for p in src_vault.pages)
    nonconv = sorted(set(paths) - {p.path for p in v1.pages})
    # R-2: bytes
    identical = []
    differing: list[str] = []
    for path in paths:
        a = (src / path).read_bytes()
        b = (pages1 / path).read_bytes() if (pages1 / path).is_file() else None
        (identical if a == b else differing).append(path)
    unstable = [
        p
        for p in paths
        if (pages1 / p).read_bytes() != (pages2 / p).read_bytes()
        if (pages1 / p).is_file() and (pages2 / p).is_file()
    ]
    toml_src = (src / "scat.toml").read_bytes() if (src / "scat.toml").is_file() else None
    toml_rt = (pages1 / "scat.toml").read_bytes() if (pages1 / "scat.toml").is_file() else None

    # classification of the first conversion's differences
    per_class: dict[str, dict] = {
        c: {"pages": 0, "blocks": 0, "lines_removed": 0, "lines_added": 0} for c in CLASSES
    }
    samples: dict[str, str] = {}
    page_classes: dict[str, list[str]] = {}
    for path in differing:
        blocks = diff_page((src / path).read_bytes(), (pages1 / path).read_bytes())
        seen = set()
        for blk in blocks:
            c = blk["class"]
            row = per_class[c]
            row["blocks"] += 1
            row["lines_removed"] += len(blk["a"])
            row["lines_added"] += len(blk["b"])
            if c not in seen:
                row["pages"] += 1
                seen.add(c)
            if c not in samples:
                samples[c] = sample_hunk(path, blk) if blk["a"] or blk["b"] else f"(page {path})"
        page_classes[path] = sorted(seen)
    per_class = {c: v for c, v in per_class.items() if v["blocks"]}
    class_page_sets = Counter(" + ".join(v) for v in page_classes.values())

    gd = git_diff(src, overlay)
    meaning = structure_compare(src, overlay)
    with tempfile.TemporaryDirectory() as t:
        beh = behaviour(name, src, overlay, Path(t))

    bnodes = sum(1 for s, _, o in g1 if isinstance(s, rdflib.BNode) or isinstance(o, rdflib.BNode))
    stable = not unstable and ttl2 == ttl3 and toml_src == toml_rt
    return {
        "vault": name,
        "path": str(src),
        "pages_in": len(paths),
        "pages_out": len([p for p in paths if (pages1 / p).is_file()]),
        "unreadable_copied_as_bytes": [p for p, _ in rep1.unreadable],
        "not_converted": nonconv,
        "files_not_carried": {
            "md_not_pages": rep1.non_page_md,
            "other": rep1.unmapped_files,
        },
        "warnings": [
            *rep1.warnings,
            *rrep1.warnings,
            *rep2.warnings,
            *rrep2.warnings,
            *rep3.warnings,
        ],
        "store": {
            "triples": len(g1),
            "bytes": len(ttl1),
            "blank_nodes_in_triples": bnodes,
            "store_of_converted_pages_equals_first_store": ttl1 == ttl2,
            "triples_differing_between_first_and_second_store": moved_n,
            "predicates_of_differing_triples": moved,
            "third_store_equals_second_store": ttl2 == ttl3,
        },
        "byte_exact_first_round_trip": {
            "pages_identical": len(identical),
            "pages_differ": len(differing),
            "scat_toml_identical": toml_src == toml_rt,
        },
        "canonical_stability": {
            "pages_changed_on_second_round_trip": len(unstable),
            "changed_pages": unstable[:10],
            "pass": stable,
        },
        "first_conversion_diff": {
            "git": gd,
            "classes": per_class,
            "page_class_combinations": dict(sorted(class_page_sets.items())),
            "samples": samples,
        },
        "meaning": meaning,
        "behaviour": beh,
    }


def provenance_note() -> dict:
    """The provenance golden file is about ontology terms and a docs table, not a vault (R-3, stated)."""
    path = SCAT / "ontology" / "scat.ttl"
    g1 = Graph().parse(path, format="turtle")
    g2 = Graph().parse(data=g1.serialize(format="turtle"), format="turtle")
    return {
        "fixture": "tests/golden/ttl_provenance_at_wp42.json",
        "applies_to_vault_round_trip": False,
        "why": "it holds scat:source/authored/verification of 48 ontology terms, compared by its test with the "
        "table in docs/reference/ontology-sources.md; no vault page enters it",
        "analogue_run": "ontology/scat.ttl parsed, re-serialised by rdflib, parsed again",
        "ontology_triples": len(g1),
        "isomorphic_after_reserialise": bool(isomorphic(g1, g2)),
    }


# --------------------------------------------------------------------------- output


def summary(r: dict) -> str:
    be, cs, d = (
        r["byte_exact_first_round_trip"],
        r["canonical_stability"],
        r["first_conversion_diff"],
    )
    g = d["git"]
    n = r["pages_in"]
    lines = [
        f"== {r['vault']}  ({r['path']})",
        (
            f"pages in {n}, out {r['pages_out']}, copied as bytes (unreadable) {len(r['unreadable_copied_as_bytes'])}, "
            f"not converted {len(r['not_converted'])}; store {r['store']['triples']} triples, "
            f"{r['store']['bytes']} bytes, blank nodes {r['store']['blank_nodes_in_triples']}"
        ),
        (
            f"files not carried by the store: md not pages {len(r['files_not_carried']['md_not_pages'])}, "
            f"other {len(r['files_not_carried']['other'])}"
        ),
        (
            f"byte-exact on first round trip: {be['pages_identical']} of {n} pages identical, "
            f"{be['pages_differ']} differ; scat.toml identical: {be['scat_toml_identical']}"
        ),
        (
            f"canonical stability (second round trip): {cs['pages_changed_on_second_round_trip']} of {n} pages "
            f"change, store 3 identical to store 2: {r['store']['third_store_equals_second_store']} -> "
            f"{'PASS' if cs['pass'] else 'FAIL'}"
        ),
        (
            f"store of converted pages equals store of source pages: "
            f"{r['store']['store_of_converted_pages_equals_first_store']} "
            f"({r['store']['triples_differing_between_first_and_second_store']} triples differ; "
            f"predicates {r['store']['predicates_of_differing_triples']})"
        ),
        (
            f"first-conversion diff in git: {g['files_changed']} files changed, +{g['lines_added']} "
            f"-{g['lines_removed']} lines, {g['diff_bytes']} diff bytes (hunks only)"
        ),
    ]
    for c, v in d["classes"].items():
        lines.append(
            f"  class {c}: {v['pages']} pages, {v['blocks']} blocks, -{v['lines_removed']} +{v['lines_added']} lines"
        )
    for combo, k in d["page_class_combinations"].items():
        lines.append(f"  pages with exactly [{combo}]: {k}")
    for c, s in d["samples"].items():
        lines.append(f"  sample, {c}:")
        lines.extend("    " + x for x in s.rstrip("\n").split("\n")[:14])
    m = r["meaning"]
    lines.append(
        f"meaning (read_vault, source vs converted): {'SAME' if m['same'] else 'DIFFERENT'} "
        f"({m['pages_a']} vs {m['pages_b']} pages) {m['differences'] or ''}"
    )
    for t in r["behaviour"]["targets"]:
        x = (
            f"behaviour [{t['target']}]: {t['outputs_compared']} outputs; converted vs source differ: "
            f"{t['outputs_differ_raw']} as is, {t['outputs_differ_line_numbers_masked']} with line numbers "
            f"masked -> {'SAME' if t['same_as_source'] else 'DIFFERENT'} (files-after bytes differ: "
            f"{t['files_after_differs']})"
        )
        if t["golden_applies"]:
            x += (
                f"; golden fixture ({t['golden_keys']} keys): source differs {t['source_vs_golden_differ']}, "
                f"converted differs {t['converted_vs_golden_differ']}"
            )
        else:
            x += "; no golden fixture covers this vault (second route: source vs converted)"
        if t["outputs_differ_masked_first"]:
            x += f"; first differing: {t['outputs_differ_masked_first']}"
        elif t["outputs_differ_raw_first"]:
            x += f"; as is, first differing: {t['outputs_differ_raw_first']}"
        lines.append(x)
    for w in r["warnings"]:
        lines.append(f"WARNING {w}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("vaults", nargs="*", help="vault directories (default: the sample set of R-1)")
    ap.add_argument("--out", default=str(OUT), help="scratch and result directory (git-ignored)")
    a = ap.parse_args(argv)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    if a.vaults:
        vaults = {Path(v).resolve().name: Path(v).resolve() for v in a.vaults}
    else:
        vaults = {n: SCAT / rel for n, rel in SAMPLE.items()}
    print(f"WP2b-U2 round trip: rdflib {rdflib.__version__}, python {sys.version.split()[0]}")
    results = []
    for name, src in vaults.items():
        r = measure(name, src, out / "roundtrip" / name)
        results.append(r)
        print(summary(r))
        print()
    prov = provenance_note()
    print(
        f"provenance fixture: applies to a vault round trip: {prov['applies_to_vault_round_trip']} ({prov['why']}); "
        f"analogue: scat.ttl ({prov['ontology_triples']} triples) isomorphic after rdflib re-serialise: "
        f"{prov['isomorphic_after_reserialise']}"
    )
    ok = all(
        r["canonical_stability"]["pass"]
        and r["meaning"]["same"]
        and r["behaviour"]["same"]
        and not r["warnings"]
        for r in results
    )
    raw_same = all(r["behaviour"]["same_raw"] for r in results)
    print(
        f"PASS BAR (canonical stability, meaning kept, behaviour same with line numbers masked, no warnings) "
        f"on all vaults: {ok}"
    )
    print(f"behaviour same as is (line numbers not masked) on all vaults: {raw_same}")
    payload = {
        "rdflib": rdflib.__version__,
        "python": sys.version.split()[0],
        "vaults": results,
        "provenance_fixture": prov,
        "pass_bar_met": ok,
        "behaviour_same_without_masking": raw_same,
    }
    (out / "roundtrip.json").write_text(
        json.dumps(payload, indent=1, sort_keys=True) + "\n", encoding="utf-8"
    )
    print(f"wrote {out / 'roundtrip.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
