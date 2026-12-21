"""Check the coupling build map (WP5c D-1; scope R-9, R-10, R-24) against SCAT's domain files and the goldens.

Run from anywhere:

    uv run --frozen docs/coupling-build.py                 check docs/coupling-build.md and print the counts
    uv run --frozen docs/coupling-build.py --update        rewrite the counts block of the map from the code
    uv run --frozen docs/coupling-build.py --final         also fail while any place is still to `move` (R-9, R-10 at the end)
    uv run --frozen docs/coupling-build.py --table F       check another copy of the map (a seeded defect)
    uv run --frozen docs/coupling-build.py --golden DIR    read another copy of the goldens (a seeded defect)

What it reads (read only; nothing is imported from scat_tools): `docs/domain-rules.py` (loaded as a module: the
token scan of the domain files, and the table of status readers of `docs/domain-rules.md`), the map, and
`tests/coupling/golden/manifest.json` with the golden files it names.

It fails (exit 1, one line per problem) when: a reader of the status-readers table has no row in the map, or a
row that is not `moved` names no reader there; the form of a row differs from that table; a disposition is not
`move`, `moved`, `keep`, `left` or `process`, or lacks what it needs (`move` and `moved`: a coupling element CC-n of
docs/contracts (a reader of form F10 that reads the process side's admissibility table: the PC-n) and a unit; `moved`: a new home; `keep`, `left`, `process`: a reason); the token hits of a domain
file, as `docs/domain-rules.py` counts them from the code, differ from the hits the rows account for at the
baseline less the hits of the rows marked `moved` (a hit that is neither declared moved nor listed fails, and so
does a hit that vanished without a row saying so); in a file with no `moved` row, the lines of the hits differ
from the lines of the rows; an F10 place has no row, disagrees with its reader row, or one of its rules has no
findings in a golden at a status it names; a golden differs from the sha-256 of the manifest, or the corpus from
the manifest's; or the counts block differs. With --final it also fails for each row still `move`: R-9 holds
when every law is moved and what remains is listed.

Standard library only.
"""

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
DOC = REPO / "docs/coupling-build.md"
GOLDEN = REPO / "tests/coupling/golden"
CONTRACTS = REPO / "docs/contracts"

BEGIN, END = "<!-- counts:begin -->", "<!-- counts:end -->"
DISPOSITIONS = ("move", "moved", "keep", "left", "process")
UNITS = {"U3", "U4", "U5", "U6", "-"}
READER_COLUMNS = ("id", "form", "place", "hits", "disp", "built", "unit", "text")
OTHER_COLUMNS = ("id", "file", "lines", "hits", "kind", "with", "disp", "text")
F10_COLUMNS = ("id", "place", "rules", "statuses", "disp", "text")
FILE_COLUMNS = ("file", "hits")
ELEMENT = re.compile(r"(?:CC|PC|DC)-\d+")


def load_domain_rules():
    spec = importlib.util.spec_from_file_location("domain_rules", REPO / "docs/domain-rules.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def cells(line: str) -> list[str]:
    return [c.strip().replace("`", "") for c in line.strip().strip("|").split("|")]


def sections(text: str) -> dict[str, list[str]]:
    """Heading -> its lines."""
    out: dict[str, list[str]] = {}
    cur = None
    for line in text.splitlines():
        if line.startswith("## "):
            cur = line[3:].strip()
            out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return out


def table(lines: list[str], columns, prefix: str, problems: list[str]) -> list[dict[str, str]]:
    rows = []
    for line in lines:
        if not line.startswith(prefix):
            continue
        c = cells(line)
        if len(c) != len(columns):
            problems.append(f"row has {len(c)} cells, not {len(columns)}: {line[:60]}")
            continue
        rows.append(dict(zip(columns, c, strict=True)))
    return rows


def contract_elements() -> set[str]:
    found: set[str] = set()
    for f in CONTRACTS.glob("*.md"):
        found |= set(
            re.findall(r"^\| ((?:CC|PC|DC)-\d+) \|", f.read_text(encoding="utf-8"), re.MULTILINE)
        )
    return found


def numbers(spec: str) -> list[int]:
    return [int(n) for n in re.findall(r"\d+", spec)]


def check_row(r: dict, kind: str, elements: set[str], out: list[str]) -> None:
    i, d = r["id"], r["disp"]
    if d not in DISPOSITIONS:
        out.append(f"{i}: disposition `{d}` is not one of {list(DISPOSITIONS)}")
        return
    text = r["text"]
    if d in {"move", "moved"} and kind == "reader":
        if not ELEMENT.fullmatch(r["built"]) or r["built"] not in elements:
            out.append(f"{i}: `{d}` needs a coupling element of docs/contracts, not `{r['built']}`")
        elif not (
            r["built"].startswith("CC-") or (r["form"] == "F10" and r["built"].startswith("PC-"))
        ):
            out.append(
                f"{i}: `{d}` is a coupling constraint (CC-n), or for wording of form F10 read from the "
                f"process side's table the PC-n it reads, not `{r['built']}`"
            )
        if r["unit"] not in UNITS - {"-"}:
            out.append(f"{i}: `{d}` needs the unit that builds it (U3 to U6), not `{r['unit']}`")
    if d == "moved" and len(text) < 10:
        out.append(f"{i}: `moved` needs the new home")
    if d in {"keep", "left", "process"} and len(text) < 20:
        out.append(f"{i}: `{d}` needs a reason (at least 20 characters)")
    if d == "move" and len(text) < 20:
        out.append(f"{i}: `move` needs the new home it is planned for")


def check_map(text: str, dr, final: bool, golden: Path) -> tuple[list[str], str]:
    out: list[str] = []
    sec = sections(text)
    readers = table(sec.get("Readers", []), READER_COLUMNS, "| SR-", out)
    others = table(sec.get("Other hits", []), OTHER_COLUMNS, "| O-", out)
    f10 = table(sec.get("F10 places", []), F10_COLUMNS, "| F10-", out)
    files = table(sec.get("Hits by file at the baseline", []), FILE_COLUMNS, "| `", out)
    elements = contract_elements()

    # the readers against docs/domain-rules.md
    drow, _, _, more = dr.read_tables(dr.DOC)
    out += more
    domain = {r["id"]: r for r in drow}
    ids = Counter(r["id"] for r in readers)
    out += [f"{i}: {n} rows" for i, n in sorted(ids.items()) if n > 1]
    by_id = {r["id"]: r for r in readers}
    for i in sorted(set(domain) - set(by_id)):
        out.append(f"{i}: a reader of docs/domain-rules.md with no row in the map")
    for i, r in sorted(by_id.items()):
        if r["disp"] != "moved" and i not in domain:
            out.append(
                f"{i}: a row that is not `moved` and names no reader of docs/domain-rules.md"
            )
        if i in domain and r["form"] != domain[i]["form"]:
            out.append(f"{i}: form `{r['form']}`, docs/domain-rules.md says `{domain[i]['form']}`")
        check_row(r, "reader", elements, out)
    for o in others:
        check_row(o, "other", elements, out)
        w = o["with"]
        if w != "-" and w not in by_id and not w.startswith("V-"):
            out.append(f"{o['id']}: goes with `{w}`, which is no reader of the map")
    # the F10 places: the readers of form F10 of the table, and the places that write the vocabulary
    f10ids = {r["id"] for r in f10}
    for i, r in sorted(by_id.items()):
        if r["form"] == "F10" and f"F10-{i}" not in f10ids:
            out.append(f"{i}: a place of form F10 with no row in the F10 places")
    if not {f"F10-V-{n}" for n in (1, 2, 3)} <= f10ids:
        out.append("the F10 places lack a row of the status vocabulary in fix options (V-1 to V-3)")

    # hits: the rows against the code
    hits = dr.reader_hits()
    baseline: Counter = Counter()
    moved_hits: Counter = Counter()
    lines_of: dict[str, set[int]] = {}
    has_moved: set[str] = set()
    for r in readers:
        m = re.fullmatch(r"(.+):(\d+)", r["place"])
        if not m:
            out.append(f"{r['id']}: place `{r['place']}` is not path:line")
            continue
        path, n = m.group(1), int(m.group(2))
        baseline[path] += int(r["hits"])
        lines_of.setdefault(path, set()).add(n)
        if r["disp"] == "moved":
            moved_hits[path] += int(r["hits"])
            has_moved.add(path)
    for o in others:
        path = o["file"]
        baseline[path] += int(o["hits"])
        lines_of.setdefault(path, set()).update(numbers(o["lines"]))
        if o["disp"] == "moved":
            moved_hits[path] += int(o["hits"])
            has_moved.add(path)
    rows = {f["file"]: int(f["hits"]) for f in files}
    for path in sorted(set(rows) | set(baseline)):
        if rows.get(path) != baseline.get(path):
            out.append(
                f"hits by file: {path}: the baseline says {rows.get(path)}, "
                f"the rows account for {baseline.get(path)}"
            )
            continue
        now = sum(hits.get(path, {}).values())
        want = baseline[path] - moved_hits[path]
        if now != want:
            out.append(
                f"{path}: has {now} hits, the map accounts for {want} "
                f"(baseline {baseline[path]}, moved {moved_hits[path]}): "
                "a hit that is neither declared moved nor listed, or one that went unrecorded"
            )
        elif path not in has_moved and set(hits.get(path, {})) != lines_of[path]:
            diff = sorted(set(hits.get(path, {})) ^ lines_of[path])
            out.append(f"{path}: the lines of the hits differ from the lines of the rows at {diff}")
    for path in sorted(set(hits) - set(rows)):
        out.append(f"{path}: has hits and no row in the hits by file")

    # the golden captures
    out += check_golden(golden, f10, readers)

    if final:
        for r in readers + others:
            if r["disp"] == "move":
                out.append(f"R-9: {r['id']} is still `move` ({r.get('unit', '')})")
    block = counts(readers, others, f10, rows, moved_hits)
    return out, block


def check_golden(golden: Path, f10: list[dict], readers: list[dict]) -> list[str]:
    out: list[str] = []
    mf = golden / "manifest.json"
    if not mf.is_file():
        return [f"{mf} is missing"]
    manifest = json.loads(mf.read_text(encoding="utf-8"))
    corpus = REPO / manifest["corpus"]
    if (
        not corpus.is_file()
        or hashlib.sha256(corpus.read_bytes()).hexdigest() != manifest["corpus_sha256"]
    ):
        out.append(f"golden: the corpus {manifest['corpus']} is not the one the manifest names")
    for name, sha in sorted(manifest["files"].items()):
        f = golden / name
        if not f.is_file():
            out.append(f"golden: {name} is missing")
        elif hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            out.append(f"golden: {name} differs from the hash of the manifest")
    by_id = {r["id"]: r for r in readers}
    for r in f10:
        if r["id"].startswith("F10-SR-"):
            row = by_id.get(r["id"][4:])
            if row is None:
                out.append(f"{r['id']}: no reader row")
            elif row["disp"] != r["disp"]:
                out.append(
                    f"{r['id']}: disposition `{r['disp']}`, its reader row says `{row['disp']}`"
                )
        else:
            check_row({**r, "built": "-", "unit": "-"}, "f10", set(), out)
        for status in [s.strip() for s in r["statuses"].split(",")]:
            cover = manifest["coverage"].get(f"status-{status}", {}).get("by_rule", {})
            for rule in [x.strip() for x in r["rules"].split(",")]:
                if not cover.get(rule):
                    out.append(f"{r['id']}: {rule} has no findings in the golden status-{status}")
    return out


def counts(readers, others, f10, rows, moved_hits) -> str:
    rd = Counter(r["disp"] for r in readers)
    od = Counter(o["disp"] for o in others)
    fd = Counter(r["disp"] for r in f10)

    def show(c: Counter) -> str:
        return ", ".join(f"{d} {c[d]}" for d in DISPOSITIONS)

    total = sum(rows.values())
    moved = sum(moved_hits.values())
    return "\n".join(
        [
            f"readers in the map: {len(readers)} ({show(rd)})",
            f"other-hit rows: {len(others)} ({show(od)})",
            f"F10 places: {len(f10)} ({show(fd)})",
            f"token hits: {total} at the baseline, moved {moved}, expected now {total - moved}",
        ]
    )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--table", type=Path, default=DOC, help="the map to check")
    ap.add_argument("--golden", type=Path, default=GOLDEN, help="the golden captures to read")
    ap.add_argument("--update", action="store_true", help="rewrite the counts block")
    ap.add_argument("--final", action="store_true", help="fail while any place is still `move`")
    args = ap.parse_args()
    text = args.table.read_text(encoding="utf-8")
    problems, block = check_map(text, load_domain_rules(), args.final, args.golden)
    m = re.search(rf"{BEGIN}\n```\n(.*?)\n?```\n{END}", text, re.DOTALL)
    if args.update and m:
        text = text[: m.start(1)] + block + "\n" + text[m.end(1) :].lstrip("\n")
        args.table.write_text(text, encoding="utf-8")
    elif not m:
        problems.append(f"the counts block ({BEGIN} ... {END}) is missing")
    elif m.group(1).strip("\n") != block:
        problems.append("the counts block differs from the counts computed here; run --update")
    print(block)
    for p in problems:
        print(f"FAIL {p}", file=sys.stderr)
    print("FAIL" if problems else "ok", f"({len(problems)} problems)" if problems else "")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
