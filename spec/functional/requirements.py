"""The functional requirements of byoo's functional architecture (WP14c, D-4).

`notes/mission-2/functional/requirements.yaml` is the source of truth: each requirement is one
"shall" statement, traced to the conceptual architecture (`CON-n`), the mission (`mission R-n`) and
the chief engineer's rulings of 26 Dec (by time); realised by sections of `spec.md` and by blocks
and wires of :mod:`functional.byoo`; and verified by a named test or by inspection. Ids are stable:
a split requirement takes letter suffixes (FR-10a, FR-10b), and a merged one is retired, never
reused. `requirements.md` beside it is generated and never edited by hand::

    uv run --frozen python spec/functional/requirements.py          # write it
    uv run --frozen python spec/functional/requirements.py --check  # compare it

:func:`check` resolves every id the source cites; the battery (R-8) runs it and checks coverage.
"""

from __future__ import annotations

import argparse
import re
import sys
from collections.abc import Iterable, Sequence
from pathlib import Path

import yaml

if __package__ in (None, ""):  # run as a script path: put spec/ on the path for `functional`
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from functional import byoo

ROOT = Path(__file__).resolve().parents[2]
FUNCTIONAL = ROOT / "notes" / "mission-2" / "functional"
SOURCE = FUNCTIONAL / "requirements.yaml"
TARGET = SOURCE.with_suffix(".md")
CONCEPTUAL = FUNCTIONAL / "conceptual.md"
SPEC = FUNCTIONAL / "spec.md"
MISSION = ROOT / "MISSION-2.md"
DECISIONS = (
    ROOT / "work-packages" / "MISSION-2-decisions.md",
    ROOT / "work-packages" / "WP14c-decisions.md",
)
TESTS = ROOT / "tests" / "functional"

FIELDS = ("id", "statement", "traces_to", "realised_by", "verified_by", "dep", "tier")
REALISED = ("sections", "blocks", "wires")
TIERS = ("abstract", "concrete", "bound")
INSPECTION = "inspection: "
ID = re.compile(r"FR-(\d+)([a-z]?)")
INTRO = """\
Generated from `requirements.yaml` by `spec/functional/requirements.py`; do not edit by hand
(WP14c, D-4). Each requirement traces to the conceptual architecture (`conceptual.md`, `CON-n`)
and, where one applies, to a mission requirement (`MISSION-2.md`). It is realised by sections of
`spec.md` (§) and by blocks and wires of the executable resolution (`spec/functional/byoo.py`), and
verified by a test under `tests/functional/` or by inspection. Tiers: abstract (fixed by the base),
concrete (declared by a game), bound (supplied by a rig); blank where a requirement spans
tiers. A group requirement, realised by the whole resolution, is marked (group). Ids are stable: a split
requirement takes letter suffixes, and a merged one is retired (listed at the end), never reused."""


def load(path: Path = SOURCE) -> dict:
    """Read the requirements.

    Parameters
    ----------
    path : Path
        The YAML source.

    Returns
    -------
    dict
        ``requirements`` (the FR entries, in order), ``retired`` (merged ids, each with where it
        went), ``untraced`` (conceptual statements no requirement traces to, each with its reason)
        and ``findings`` (where the spec is silent on what a conceptual statement asks).
    """
    return yaml.safe_load(path.read_text(encoding="utf-8"))


# --- The ids a requirement may cite ------------------------------------------------------------


def con_ids(path: Path = CONCEPTUAL) -> list[str]:
    """The conceptual statements' ids, in the order `conceptual.md` gives them."""
    return re.findall(r"^\| (CON-\d+) \|", path.read_text(encoding="utf-8"), flags=re.MULTILINE)


def mission_ids(path: Path = MISSION) -> set[str]:
    """The mission's requirements, each spelled ``mission R-n``."""
    rows = re.findall(r"^\| (R-\d+) \|", path.read_text(encoding="utf-8"), flags=re.MULTILINE)
    return {f"mission {r}" for r in rows}


def ruling_times(paths: Sequence[Path] = DECISIONS) -> set[str]:
    """The times of the decisions recorded on 26 Dec 2026, such as ``"12:29"``."""
    found = set()
    for path in paths:
        text = path.read_text(encoding="utf-8")
        found |= set(re.findall(r"^\| Sat 26 Dec 2026, (\d\d:\d\d) \|", text, flags=re.MULTILINE))
    return found


def spec_sections(path: Path = SPEC) -> set[str]:
    """The numbered sections of `spec.md`: ``"4"`` and ``"4.2"`` for ``## 4.`` and ``### 4.2``."""
    text = path.read_text(encoding="utf-8")
    return set(re.findall(r"^#{2,3} (\d+(?:\.\d+)?)\.? ", text, flags=re.MULTILINE))


def departures(path: Path = SPEC) -> set[str]:
    """The departures `spec.md` declares, each by its ``Departure DEP-n.`` paragraph."""
    return set(re.findall(r"Departure (DEP-\d+)\.", path.read_text(encoding="utf-8")))


def blocks() -> list[str]:
    """The blocks of byoo's resolution, in section 4.2's order."""
    return [b.name for b in byoo.BLOCKS]


def wires() -> list[str]:
    """The wires of byoo's resolution: inside the resolution, then across resolutions."""
    return [*byoo.WIRES, *byoo.CROSS]


def expand(items: Iterable[str]) -> list[str]:
    """Read wire ids, each ``W-n`` or a range ``W-a to W-b``, as a list of single ids.

    Raises
    ------
    ValueError
        For an id that is not ``W-n``, or a range that runs backwards or names one wire.
    """
    out = []
    for item in items:
        ends = item.split(" to ")
        if len(ends) > 2 or not all(re.fullmatch(r"W-\d+", e) for e in ends):
            raise ValueError(f"unreadable wire id {item!r}")
        first, last = int(ends[0][2:]), int(ends[-1][2:])
        if len(ends) == 2 and last <= first:
            raise ValueError(f"the range {item!r} does not run forwards")
        out += [f"W-{n}" for n in range(first, last + 1)]
    return out


def test_nodes(folder: Path = TESTS) -> set[str]:
    """Every test function under ``tests/functional``, as a pytest node id without parameters."""
    nodes = set()
    for path in sorted(folder.glob("test_*.py")):
        rel = path.relative_to(ROOT).as_posix()
        text = path.read_text(encoding="utf-8")
        nodes |= {
            f"{rel}::{n}" for n in re.findall(r"^\s*def (test_\w+)", text, flags=re.MULTILINE)
        }
    return nodes


# --- Checks and coverage -----------------------------------------------------------------------


def check(data: dict) -> list[str]:
    """Name every problem in the requirements: schema, ids, and every reference that fails to resolve.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.

    Returns
    -------
    list of str
        The problems, each naming its requirement; empty when there are none.
    """
    cons, mission, sections = set(con_ids()), mission_ids(), spec_sections()
    known_blocks, known_wires, nodes, deps = set(blocks()), set(wires()), test_nodes(), departures()
    times = ruling_times()
    problems = check_ids(data)
    for n, fr in enumerate(data["requirements"], start=1):
        fid = fr.get("id", f"entry {n}")
        if tuple(fr) != FIELDS or tuple(fr.get("realised_by", ())) != REALISED:
            problems.append(f"{fid}: fields are not {FIELDS} with realised_by {REALISED}")
            continue
        if not re.search(r"\bshall\b", fr["statement"]):
            problems.append(f"{fid}: the statement has no 'shall'")
        for t in fr["traces_to"]:
            if t not in cons | mission | times:
                problems.append(f"{fid}: traces to {t}: no CON, mission requirement or ruling")
        if not any(t.startswith("CON-") for t in fr["traces_to"]):
            problems.append(f"{fid}: traces to no conceptual statement")
        r = fr["realised_by"]
        problems += [f"{fid}: no spec section {s}" for s in r["sections"] if s not in sections]
        problems += [f"{fid}: no block {b!r}" for b in r["blocks"] if b not in known_blocks]
        try:
            ids = expand(r["wires"])
        except ValueError:
            problems.append(f"{fid}: unreadable wires {r['wires']}")
            ids = []
        problems += [f"{fid}: no wire {w}" for w in ids if w not in known_wires]
        if not r["sections"] or not (r["blocks"] or r["wires"]):
            problems.append(f"{fid}: realised by no section, or by no block or wire")
        if not fr["verified_by"]:
            problems.append(f"{fid}: verified by nothing")
        for v in fr["verified_by"]:
            if not v.startswith(INSPECTION) and v not in nodes:
                problems.append(f"{fid}: no test {v}")
        problems += [f"{fid}: no departure {d}" for d in fr["dep"] if d not in deps]
        if fr["tier"] not in (*TIERS, None):
            problems.append(f"{fid}: tier {fr['tier']!r} is not one of {TIERS}")
    traced = {t for fr in data["requirements"] for t in fr.get("traces_to", ())}
    for u in data["untraced"]:
        if u["id"] not in cons or not u["reason"].strip():
            problems.append(f"untraced {u['id']}: not a CON id, or no reason")
        if u["id"] in traced:
            problems.append(f"untraced {u['id']}: a requirement traces to it")
    for k, f in enumerate(data["findings"], start=1):
        if f["id"] != f"FND-{k}" or not f["finding"].strip():
            problems.append(f"finding {f['id']}: expected FND-{k}, with its text")
        problems += [f"finding {f['id']}: no {c}" for c in f["con"] if c not in cons]
        if not f["con"]:
            problems.append(f"finding {f['id']}: names no conceptual statement")
    return problems


def check_ids(data: dict) -> list[str]:
    """Ids: FR-n or FR-n with a letter, unique, in order; every number used or retired."""
    problems, keys = [], []
    active = [fr.get("id", "") for fr in data["requirements"]]
    for fid in active:
        m = ID.fullmatch(fid)
        if not m:
            problems.append(f"{fid!r}: not an id of the form FR-n or FR-na")
            continue
        keys.append((int(m[1]), m[2]))
    if keys != sorted(keys) or len(set(keys)) != len(keys):
        problems.append("the ids are not unique and in ascending order")
    retired = {r["id"]: r for r in data["retired"]}
    for rid, r in retired.items():
        if not ID.fullmatch(rid) or rid in active:
            problems.append(f"retired {rid}: not an id, or still in use")
        gone = [i for i in r["into"] if i not in active]
        problems += [f"retired {rid}: merged into {i}, which is no requirement" for i in gone]
    used = {n for n, _ in keys} | {int(ID.fullmatch(r)[1]) for r in retired if ID.fullmatch(r)}
    missing = sorted(set(range(1, max(used, default=0) + 1)) - used)
    problems += [f"FR-{n}: neither a requirement nor retired" for n in missing]
    return problems


def traced_by(data: dict) -> dict[str, list[str]]:
    """Each conceptual statement, with the requirements that trace to it."""
    return {
        con: [fr["id"] for fr in data["requirements"] if con in fr["traces_to"]]
        for con in con_ids()
    }


def realising(data: dict, key: str) -> dict[str, list[str]]:
    """Each block (``key="blocks"``) or wire (``key="wires"``), with the requirements realised by it."""
    names = blocks() if key == "blocks" else wires()
    by = {name: [] for name in names}
    for fr in data["requirements"]:
        given = fr["realised_by"][key]
        for name in expand(given) if key == "wires" else given:
            by.setdefault(name, []).append(fr["id"])
    return by


def groups(data: dict) -> set[str]:
    """The group requirements: those realised by every block, or by every wire, of the resolution."""
    every_block, every_wire = set(blocks()), set(wires())
    return {
        fr["id"]
        for fr in data["requirements"]
        if set(fr["realised_by"]["blocks"]) >= every_block
        or set(expand(fr["realised_by"]["wires"])) >= every_wire
    }


# --- Rendering ---------------------------------------------------------------------------------


def _cell(text: object) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ").strip()


def _wires(ids: Sequence[str]) -> str:
    """Wire ids as text, with runs of three or more written as ranges."""
    nums = sorted(int(w[2:]) for w in ids)
    runs: list[list[int]] = []
    for n in nums:
        if runs and n == runs[-1][-1] + 1:
            runs[-1].append(n)
        else:
            runs.append([n])
    return ", ".join(
        f"W-{r[0]} to W-{r[-1]}" if len(r) > 2 else ", ".join(f"W-{n}" for n in r) for r in runs
    )


def _realised(r: dict) -> str:
    parts = ["§" + ", §".join(r["sections"])]
    if r["blocks"]:
        parts.append(
            "; ".join(r["blocks"]) if len(r["blocks"]) < len(byoo.BLOCKS) else "every block"
        )
    if r["wires"]:
        ids = expand(r["wires"])
        parts.append("every wire" if set(ids) >= set(wires()) else _wires(ids))
    return "; ".join(parts)


def render(data: dict) -> str:
    """Render the requirements as Markdown: the table, the untraced list, the findings and coverage.

    Parameters
    ----------
    data : dict
        What :func:`load` returns.

    Returns
    -------
    str
        The text of ``requirements.md``.
    """
    frs, group = data["requirements"], groups(data)
    counts = (
        f"{len(frs)} requirements, {len(data['retired'])} ids retired; "
        f"{len(con_ids())} conceptual statements, "
        f"{len(data['untraced'])} of them untraced with a reason; {len(blocks())} blocks; "
        f"{len(wires())} wires."
    )
    lines = [
        "# The functional requirements",
        "",
        INTRO,
        "",
        counts,
        "",
        "## Requirements",
        "",
        "| Id | Requirement | Traces to | Realised by | Verified by | Departure | Tier |",
        "|---|---|---|---|---|---|---|",
    ]
    for fr in frs:
        verified = "; ".join(
            v if v.startswith(INSPECTION) else f"`{v.split('::')[-1]}`" for v in fr["verified_by"]
        )
        fid = fr["id"] + (" (group)" if fr["id"] in group else "")
        cells = (
            fid,
            fr["statement"],
            ", ".join(fr["traces_to"]),
            _realised(fr["realised_by"]),
            verified,
            ", ".join(fr["dep"]),
            fr["tier"] or "",
        )
        lines.append("| " + " | ".join(_cell(c) for c in cells) + " |")
    lines += ["", "## Conceptual statements with no requirement", ""]
    lines += ["| Id | Reason |", "|---|---|"]
    lines += [f"| {u['id']} | {_cell(u['reason'])} |" for u in data["untraced"]]
    lines += ["", "## Findings: where the spec is silent on a conceptual statement", ""]
    if data["findings"]:
        lines += ["| Id | Conceptual statements | Finding |", "|---|---|---|"]
        lines += [
            f"| {f['id']} | {', '.join(f['con'])} | {_cell(f['finding'])} |"
            for f in data["findings"]
        ]
    else:
        lines.append("None open.")
    lines += ["", "## Coverage: CON × FR", ""]
    lines += ["| CON | Requirements | Count |", "|---|---|---|"]
    excused = {u["id"] for u in data["untraced"]}
    for con, ids in traced_by(data).items():
        shown = ", ".join(ids) if ids else ("untraced" if con in excused else "**none**")
        lines.append(f"| {con} | {shown} | {len(ids)} |")
    lines += ["", "## Coverage: block × FR", ""]
    lines += ["| Block | Requirements | Count |", "|---|---|---|"]
    for name, ids in realising(data, "blocks").items():
        lines.append(f"| {name} | {', '.join(ids)} | {len(ids)} |")
    lines += ["", "## Coverage: wire × FR", ""]
    lines += ["| Wire | Requirements | Count |", "|---|---|---|"]
    for name, ids in realising(data, "wires").items():
        lines.append(f"| {name} | {', '.join(ids)} | {len(ids)} |")
    lines += ["", "## Retired ids", ""]
    lines += ["| Id | Merged into | Why |", "|---|---|---|"]
    for r in data["retired"]:
        lines.append(f"| {r['id']} | {', '.join(r['into'])} | {_cell(r['why'])} |")
    return "\n".join(lines) + "\n"


def main(argv: Sequence[str] | None = None, target: Path = TARGET) -> int:
    """Check the requirements, then write ``requirements.md``, or with ``--check`` compare it.

    Parameters
    ----------
    argv : sequence of str, optional
        The command line's arguments; ``sys.argv[1:]`` when omitted.
    target : Path
        The Markdown file.

    Returns
    -------
    int
        0 on success; 1 when the requirements have problems or, with ``--check``, the file differs.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the file on disk")
    args = parser.parse_args(argv)
    data = load()
    problems = check(data)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    text = render(data)
    if args.check:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != text:
            print(f"{target.name} is stale: run without --check", file=sys.stderr)
            return 1
        return 0
    target.write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
