"""WP2b-U3 (R-6): the n-ary case, tried and not asserted.

Spike code, throwaway. A process record with several participants (a sign-off by two people, each in a role), a
waiver of ANT's kind (author, justification, expiry) and a SCAT status change are written to the store through
`convert.py`'s `ProcessRecord` (TS-4 R), round-tripped store -> store, and written as two candidate page
conventions (A: a `records` list in the frontmatter; B: tables in the body, one row per participation). Each
convention is parsed back and compared with the records it came from, on a set that includes edge cases
(a multi-line justification with a bar, an empty string against an absent field, two roles of one person).

ANT's waiver kind: `ant:ConstraintWaiver` with waivesShape, waivesForTarget, waivedBy, date, waiverJustification
and optional waiverExpires (`ant_rdf.serialize._add_constraint_waiver`, read only, ant-rdf d71b34e). ant-rdf holds
no committed waiver instance (its `instances/waivers/` is created by the first `ant waive add`), so the examples
are built from that mapping.

Run (from the repository root; no change to pyproject or the lock):
    uv run --frozen --package scat-tools --with rdflib==7.6.0 python spikes/wp2b/nary.py
Writes spikes/wp2b/out/nary.json (git-ignored) and prints a summary. Exit 0 when every demonstration ran.
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from typing import Any

import convert as cv
import rdflib
from convert import ProcessRecord, Ref
from rdflib import Graph
from scat_tools import graph as scat_graph
from scat_tools.vault import Vault, link_target, read_vault

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
OUT = HERE / "out"
VAULT = REPO / "packages/scat-tools/research/node-pages/vault/required"
NARR = "narrative/consent-and-ethics-gate.md"
AUTH_A = "contributor/lab-member-a.md"
AUTH_B = "contributor/lab-member-b.md"
SHAPE = "https://w3id.org/ant#CharacterizationPracticeShape"


# --------------------------------------------------------------------------- the records (neutral model)

# A schema per kind: (field, type, required). Types: page, iri, date, datetime, str, int. SignOff also has
# `participants`, a list of {who: page, role: str}.
SCHEMA: dict[str, list[tuple[str, str, bool]]] = {
    "Waiver": [
        ("waivesShape", "iri", True),
        ("waivesForTarget", "page", True),
        ("waivedBy", "page", True),
        ("date", "date", True),
        ("waiverJustification", "str", True),
        ("waiverExpires", "date", False),
    ],
    "SignOff": [("over", "page", True), ("at", "date", True)],
    "StatusChange": [
        ("subject", "page", True),
        ("from", "str", True),
        ("to", "str", True),
        ("by", "page", True),
        ("at", "datetime", True),
        ("seq", "int", True),
        ("reason", "str", False),
    ],
}
PARTICIPANT = [("who", "page", True), ("role", "str", True)]
TITLES = {  # convention B column titles
    "Waiver": ["waiver", "shape", "target", "waived by", "date", "justification", "expires"],
    "SignOff": ["sign-off", "over", "at", "signer", "role"],
    "StatusChange": ["change", "page", "from", "to", "by", "at", "seq", "reason"],
}
HEADINGS = {"Waiver": "Waivers", "SignOff": "Sign-offs", "StatusChange": "Status changes"}


def records_under_test() -> list[dict]:
    """The neutral model: one dict per record; ordinary cases first, then the edge cases."""
    a, b = Ref(page=AUTH_A), Ref(page=AUTH_B)
    narr = Ref(page=NARR)
    return [
        {
            "kind": "Waiver",
            "name": "w1-practice-not-yet-identified",
            "waivesShape": Ref(iri=SHAPE),
            "waivesForTarget": narr,
            "waivedBy": a,
            "date": date(2026, 12, 20),
            "waiverJustification": "Provisional characterization pending practice identification.",
            "waiverExpires": date(2027, 3, 31),
        },
        {  # edge case: several lines, a bar, non-ASCII, no expiry
            "kind": "Waiver",
            "name": "w2-awkward-text",
            "waivesShape": Ref(iri=SHAPE),
            "waivesForTarget": narr,
            "waivedBy": b,
            "date": date(2026, 12, 21),
            "waiverJustification": "Line one.\nLine two | with a bar, caf\u00e9.",
        },
        {
            "kind": "SignOff",
            "name": "s1-two-signers",
            "over": narr,
            "at": date(2026, 12, 20),
            "participants": [{"who": a, "role": "author"}, {"who": b, "role": "reviewer"}],
        },
        {  # edge case: one person in two roles, three participations
            "kind": "SignOff",
            "name": "s2-one-person-two-roles",
            "over": narr,
            "at": date(2026, 12, 22),
            "participants": [
                {"who": a, "role": "author"},
                {"who": a, "role": "approver"},
                {"who": b, "role": "reviewer"},
            ],
        },
        {  # edge case: an empty reason against no reason (next record)
            "kind": "StatusChange",
            "name": "c1-stub-to-draft",
            "subject": narr,
            "from": "stub",
            "to": "draft",
            "by": a,
            "at": datetime(2026, 12, 18, 9, 0, 0),
            "seq": 1,
            "reason": "",
        },
        {
            "kind": "StatusChange",
            "name": "c2-draft-to-done",
            "subject": narr,
            "from": "draft",
            "to": "done",
            "by": a,
            "at": datetime(2026, 12, 20, 10, 41, 0),
            "seq": 2,
        },
    ]


# --------------------------------------------------------------------------- neutral model <-> store records


def dm_to_records(dm: list[dict], base: str) -> list[ProcessRecord]:
    out: list[ProcessRecord] = []
    for r in dm:
        fields = {k: v for k, v in r.items() if k not in ("kind", "name", "participants")}
        rec = ProcessRecord(r["kind"], r["name"], fields)
        out.append(rec)
        for i, p in enumerate(r.get("participants", []), start=1):
            out.append(
                ProcessRecord(
                    "Participation",
                    f"{r['name']}.{i}",
                    {"of": Ref(iri=str(cv._record_iri(base, rec))), "seq": i, **p},
                )
            )
    return out


def records_to_dm(recs: list[ProcessRecord], vault: Vault, base: str) -> list[dict]:
    """The neutral model from records read back from a store (page references come back as IRIs)."""
    by_iri = {str(cv.page_iri(base, p.path)): p.path for p in vault.pages}

    def back(v: Any) -> Any:
        if isinstance(v, Ref) and v.iri in by_iri:
            return Ref(page=by_iri[v.iri])
        if isinstance(v, list):
            return v[0] if len(v) == 1 else sorted(v, key=repr)
        return v

    parents: dict[str, dict] = {}
    kids: dict[str, list[ProcessRecord]] = {}
    for rec in recs:
        iri = str(cv._record_iri(base, rec))
        if rec.kind == "Participation":
            kids.setdefault(rec.fields["of"].iri, []).append(rec)
        else:
            parents[iri] = {
                "kind": rec.kind,
                "name": rec.name,
                **{k: back(v) for k, v in rec.fields.items()},
            }
    for iri, ks in kids.items():
        parents[iri]["participants"] = [
            {"who": back(k.fields["who"]), "role": back(k.fields["role"])}
            for k in sorted(ks, key=lambda k: k.fields["seq"])
        ]
    for iri, d in parents.items():
        if d["kind"] == "SignOff":
            d.setdefault("participants", [])
    return sorted(parents.values(), key=lambda d: (d["kind"], d["name"]))


def same(a: list[dict], b: list[dict]) -> tuple[bool, list[str]]:
    """Record-by-record equality, ordered participants, order of records ignored."""
    ka = {(d["kind"], d["name"]): d for d in a}
    kb = {(d["kind"], d["name"]): d for d in b}
    diffs = [f"record {k} missing after" for k in sorted(ka.keys() - kb.keys())]
    diffs += [f"record {k} appears from nowhere" for k in sorted(kb.keys() - ka.keys())]
    for k in sorted(ka.keys() & kb.keys()):
        if ka[k] != kb[k]:
            fields = sorted(
                f
                for f in set(ka[k]) | set(kb[k])
                if ka[k].get(f, "<absent>") != kb[k].get(f, "<absent>")
            )
            diffs.append(f"record {k[1]}: differs in {', '.join(fields)}")
    return not diffs, diffs


# --------------------------------------------------------------------------- the store side


def turtle_of_records(g: Graph, only: tuple[str, ...] = ()) -> str:
    """The Turtle of the process records alone (not the pages), for display; `only` keeps matching subjects."""
    sub = Graph()
    for pfx, ns in g.namespaces():
        sub.bind(pfx, ns)
    for s, p, o in g:
        if (
            ":rec/" in str(s)
            and ":rec/status/" not in str(s)
            and (not only or any(k in str(s) for k in only))
        ):
            sub.add((s, p, o))
    return sub.serialize(format="turtle")


def store_round_trip(vault: Vault, base: str, dm: list[dict]) -> dict:
    recs = dm_to_records(dm, base)
    g1, rep1 = cv.pages_to_graph(vault, base, recs)
    t1 = cv.graph_to_turtle(g1)
    g2 = cv.turtle_to_graph(t1)
    back = cv.graph_to_records(g2)
    dm2 = records_to_dm(back, vault, base)
    ok, diffs = same(dm, dm2)
    g3, _ = cv.pages_to_graph(vault, base, back)
    t3 = cv.graph_to_turtle(g3)
    base_g, _ = cv.pages_to_graph(vault, base)
    return {
        "records_written": len(recs),
        "of_which_kinds": sorted({r.kind for r in recs}),
        "triples_added_by_the_records": len(g1) - len(base_g),
        "store_to_store_equal": ok,
        "differences": diffs,
        "turtle_bytes_identical_after_second_write": t1 == t3,
        "turtle_sha256_prefix": cv._sha(t1)[:16],
        "records_turtle": turtle_of_records(g2),
        "records_turtle_shown": turtle_of_records(g2, ("w1-", "s1-two", "c2-")),
        "report_records_counter": rep1.records,
    }


def pairing_demo(vault: Vault, base: str) -> dict:
    """A flat record (two lists on one node) against participation records, for two readings of one sign-off."""
    a, b, narr = Ref(page=AUTH_A), Ref(page=AUTH_B), Ref(page=NARR)

    def flat(roles: list[str]) -> ProcessRecord:
        return ProcessRecord("SignOffFlat", "s", {"over": narr, "signer": [a, b], "role": roles})

    def turtle(recs: list[ProcessRecord]) -> bytes:
        g, _ = cv.pages_to_graph(vault, base, recs)
        return cv.graph_to_turtle(g)

    r1, r2 = flat(["author", "reviewer"]), flat(["reviewer", "author"])
    same_flat = turtle([r1]) == turtle([r2])

    def part(i: int, who: Ref, role: str) -> ProcessRecord:
        return ProcessRecord("Participation", f"s.{i}", {"seq": i, "who": who, "role": role})

    p1 = [part(1, a, "author"), part(2, b, "reviewer")]
    p2 = [part(1, a, "reviewer"), part(2, b, "author")]
    same_part = turtle(p1) == turtle(p2)
    single = ProcessRecord("SignOffFlat", "t", {"over": narr, "signer": [a], "role": ["author"]})
    g, _ = cv.pages_to_graph(vault, base, [single])
    back = cv.graph_to_records(cv.turtle_to_graph(cv.graph_to_turtle(g)))
    rec = next(r for r in back if r.kind == "SignOffFlat")
    return {
        "reading_1": "a signs as author, b signs as reviewer",
        "reading_2": "a signs as reviewer, b signs as author",
        "flat_record_two_lists_same_bytes_for_both_readings": same_flat,
        "participation_records_same_bytes_for_both_readings": same_part,
        "one_element_list_comes_back_as": "a bare value ("
        + type(rec.fields["signer"]).__name__
        + "), not a list",
        "reads_as": "a flat record with signer and role lists cannot say who signed in which role; one record per "
        "participation can. A one-element list comes back as a bare value: the store holds a set of values, "
        "so a field's list-ness is not kept.",
    }


# --------------------------------------------------------------------------- convention A: frontmatter records


def a_value(v: Any) -> Any:
    if isinstance(v, Ref):
        return f"[[{Path(v.page).stem}]]" if v.page else v.iri
    return v


def canonical(dm: list[dict]) -> list[dict]:
    """The store holds records as a set, so a page lists them in one fixed order: kind, then name."""
    return sorted(dm, key=lambda r: (r["kind"], r["name"]))


def a_render(dm: list[dict]) -> list[dict]:
    out = []
    for r in canonical(dm):
        d: dict[str, Any] = {"kind": r["kind"], "name": r["name"]}
        for f, _t, _req in SCHEMA[r["kind"]]:
            if f in r:
                d[f] = a_value(r[f])
        if r["kind"] == "SignOff":
            d["participants"] = [
                {"who": a_value(p["who"]), "role": p["role"]} for p in r["participants"]
            ]
        out.append(d)
    return out


class ParseError(Exception):
    pass


def coerce(v: Any, t: str, vault: Vault, where: str) -> Any:
    if t == "page":
        if not isinstance(v, str) or not (v.startswith("[[") and v.endswith("]]")):
            raise ParseError(f"{where}: expected a [[link]], found {v!r}")
        name = link_target(v[2:-2])
        pages = vault.by_name.get(name or "", ())
        if len(pages) != 1:
            raise ParseError(f"{where}: [[{name}]] is not exactly one page")
        return Ref(page=pages[0].path)
    if t == "iri":
        if not isinstance(v, str):
            raise ParseError(f"{where}: expected an IRI, found {v!r}")
        return Ref(iri=v)
    if t == "date":
        if isinstance(v, datetime):
            raise ParseError(f"{where}: expected a date, found a time {v!r}")
        if isinstance(v, date):
            return v
        try:
            return date.fromisoformat(str(v))
        except ValueError:
            raise ParseError(f"{where}: {v!r} is not a date (write yyyy-mm-dd)") from None
    if t == "datetime":
        if isinstance(v, datetime):
            return v
        try:
            return datetime.fromisoformat(str(v))
        except ValueError:
            raise ParseError(
                f"{where}: {v!r} is not a date and time (write yyyy-mm-ddThh:mm:ss)"
            ) from None
    if t == "int":
        if isinstance(v, bool) or not isinstance(v, int):
            try:
                return int(str(v))
            except ValueError:
                raise ParseError(f"{where}: {v!r} is not a whole number") from None
        return v
    if not isinstance(v, str):
        raise ParseError(f"{where}: expected text, found {type(v).__name__} {v!r}")
    return v


def a_parse(fields: dict, vault: Vault) -> list[dict]:
    out = []
    items = fields.get("records") or []
    for i, item in enumerate(items):
        kind = item.get("kind")
        if kind not in SCHEMA:
            raise ParseError(f"records[{i}]: unknown kind {kind!r}")
        where = f"records[{i}] {item.get('name')}"
        known = (
            {"kind", "name"}
            | {f for f, _, _ in SCHEMA[kind]}
            | ({"participants"} if kind == "SignOff" else set())
        )
        extra = sorted(set(item) - known)
        if extra:
            raise ParseError(f"{where}: unknown field(s) {extra}")
        r: dict[str, Any] = {"kind": kind, "name": item["name"]}
        for f, t, req in SCHEMA[kind]:
            if f in item:
                r[f] = coerce(item[f], t, vault, f"{where}.{f}")
            elif req:
                raise ParseError(f"{where}: missing {f}")
        if kind == "SignOff":
            r["participants"] = []
            for j, p in enumerate(item.get("participants") or []):
                r["participants"].append(
                    {
                        f: coerce(p[f], t, vault, f"{where}.participants[{j}].{f}")
                        for f, t, _ in PARTICIPANT
                        if f in p
                    }
                )
        out.append(r)
    return out


# --------------------------------------------------------------------------- convention B: body tables


def b_cell(v: Any) -> str:
    if isinstance(v, Ref):
        return f"[[{Path(v.page).stem}]]" if v.page else str(v.iri)
    if isinstance(v, datetime):
        return v.isoformat()
    if isinstance(v, date):
        return v.isoformat()
    return str(v).replace("|", "\\|").replace("\n", "<br>")


def b_render(dm: list[dict]) -> str:
    out = []
    for kind in ("Waiver", "SignOff", "StatusChange"):
        rows_of = [r for r in canonical(dm) if r["kind"] == kind]
        if not rows_of:
            continue
        titles = TITLES[kind]
        out += [
            "",
            f"## {HEADINGS[kind]}",
            "",
            "| " + " | ".join(titles) + " |",
            "|" + "---|" * len(titles),
        ]
        for r in rows_of:
            if kind == "SignOff":
                for p in r["participants"]:
                    cells = [
                        r["name"],
                        b_cell(r["over"]),
                        b_cell(r["at"]),
                        b_cell(p["who"]),
                        b_cell(p["role"]),
                    ]
                    out.append("| " + " | ".join(cells) + " |")
            else:
                cells = [r["name"]] + [b_cell(r[f]) if f in r else "" for f, _, _ in SCHEMA[kind]]
                out.append("| " + " | ".join(cells).replace("|  |", "| |") + " |")
    return "\n".join(out) + "\n"


def b_decode(raw: str) -> str:
    return raw.replace("\\|", "|").replace("<br>", "\n")


def b_parse(body: str, vault: Vault) -> list[dict]:
    lines = body.split("\n")
    out: list[dict] = []
    by_kind = {h: k for k, h in HEADINGS.items()}
    i = 0
    while i < len(lines):
        if lines[i].startswith("## ") and lines[i][3:].strip() in by_kind:
            kind = by_kind[lines[i][3:].strip()]
            j = i + 1
            rows = []
            while j < len(lines) and not lines[j].startswith("## "):
                if lines[j].lstrip().startswith("|"):
                    rows.append(j)
                j += 1
            titles = TITLES[kind]
            if len(rows) < 2:
                raise ParseError(f"## {HEADINGS[kind]}: no table")
            head = [c.text for c in scat_graph._cells(lines[rows[0]], 0)[0]]
            if head != titles:
                raise ParseError(f"## {HEADINGS[kind]}: header {head} is not {titles}")
            seen: dict[str, dict] = {}
            for n in rows[2:]:
                cells = [b_decode(c.raw) for c in scat_graph._cells(lines[n], n)[0]]
                if len(cells) != len(titles):
                    raise ParseError(f"line {n + 1}: {len(cells)} cells, expected {len(titles)}")
                name = cells[0]
                if kind == "SignOff":
                    rec = {
                        "kind": kind,
                        "name": name,
                        "over": coerce(cells[1], "page", vault, f"{name}.over"),
                        "at": coerce(cells[2], "date", vault, f"{name}.at"),
                    }
                    if name in seen:
                        for f in ("over", "at"):
                            if seen[name][f] != rec[f]:
                                raise ParseError(f"sign-off {name}: its rows disagree on {f}")
                    else:
                        seen[name] = {**rec, "participants": []}
                    seen[name]["participants"].append(
                        {
                            "who": coerce(cells[3], "page", vault, f"{name}.who"),
                            "role": cells[4],
                        }
                    )
                else:
                    r: dict[str, Any] = {"kind": kind, "name": name}
                    for (f, t, req), cell in zip(SCHEMA[kind], cells[1:]):
                        if cell == "" and t != "str" and not req:
                            continue
                        if cell == "" and not req:
                            continue  # an empty optional text cell reads as absent
                        r[f] = coerce(cell, t, vault, f"{name}.{f}")
                    seen[name] = r
            out += list(seen.values())
            i = j
        else:
            i += 1
    return out


# --------------------------------------------------------------------------- pages


@dataclass
class Example:
    vault_dir: Path
    page: str
    fields: dict
    body: str


def prepare(tmp: Path) -> tuple[Path, Example]:
    d = tmp / "required"
    shutil.copytree(VAULT, d)
    p = next(p for p in read_vault(d).pages if p.path == NARR)
    return d, Example(d, NARR, dict(p.fields), p.body)


def write_page(ex: Example, fields: dict, body: str) -> None:
    (ex.vault_dir / ex.page).write_bytes(cv.page_text(fields, body).encode("utf-8"))


def page_a(ex: Example, dm: list[dict]) -> str:
    return cv.page_text({**ex.fields, "records": a_render(dm)}, ex.body)


def page_b(ex: Example, dm: list[dict]) -> str:
    return cv.page_text(ex.fields, ex.body.rstrip("\n") + "\n" + b_render(dm))


def reread(ex: Example, text: str) -> Vault:
    (ex.vault_dir / ex.page).write_bytes(text.encode("utf-8"))
    return read_vault(ex.vault_dir)


def parse_page(conv: str, v: Vault, page: str) -> list[dict]:
    p = next(p for p in v.pages if p.path == page)
    return a_parse(p.fields, v) if conv == "A" else b_parse(p.body, v)


def run_conv(conv: str, ex: Example, dm: list[dict], base: str) -> dict:
    text = page_a(ex, dm) if conv == "A" else page_b(ex, dm)
    v = reread(ex, text)
    p = next(p for p in v.pages if p.path == ex.page)
    res: dict[str, Any] = {"page_text": text}
    try:
        dm2 = parse_page(conv, v, ex.page)
        ok, diffs = same(dm, dm2)
        res.update(page_to_records_equal=ok, differences=diffs)
    except ParseError as e:
        dm2 = []
        res.update(page_to_records_equal=False, differences=[f"parse error: {e}"])
    # page -> records -> store -> records -> page: is the page text stable after one write?
    recs = dm_to_records(dm2, base)
    g, _ = cv.pages_to_graph(v, base, recs)
    g2 = cv.turtle_to_graph(cv.graph_to_turtle(g))
    dm3 = records_to_dm(cv.graph_to_records(g2), v, base)
    text2 = page_a(ex, dm3) if conv == "A" else page_b(ex, dm3)
    ok2, d2 = same(dm, dm3)
    res.update(
        through_store_equal=ok2,
        through_store_differences=d2,
        page_text_stable_after_one_write=text2 == text,
        record_order_as_listed_is_the_canonical_order=[(r["kind"], r["name"]) for r in dm]
        == [(r["kind"], r["name"]) for r in canonical(dm)],
        scat_model_error=None if p.model_error is None else str(p.model_error).splitlines()[0],
        scat_reads_the_page=p.frontmatter_error is None,
        body_links_on_the_page=len(p.body_links),
        body_links_on_the_page_without_records=len(
            next(q for q in read_vault(VAULT).pages if q.path == ex.page).body_links
        ),
    )
    if conv == "A":
        n_dup = sum(1 for s, _, _ in g if "#f/records" in str(s))
        res["triples_convert_py_also_writes_for_the_records_key"] = n_dup
    return res


# --------------------------------------------------------------------------- hand edits (variants)


def variants(conv: str) -> list[tuple[str, str, Any]]:
    """(id, what a hand edit does, transform of the page text)."""
    if conv == "A":
        return [
            (
                "quoted-date",
                'a date written "2026-12-20" with quotes',
                lambda t: t.replace("date: 2026-12-20", 'date: "2026-12-20"'),
            ),
            (
                "prose-date",
                "a date written 20 Dec 2026",
                lambda t: t.replace("date: 2026-12-20", "date: 20 Dec 2026"),
            ),
            (
                "typo-key",
                "a field name misspelt (waivedby)",
                lambda t: t.replace("waivedBy:", "waivedby:", 1),
            ),
            (
                "unlinked-person",
                "a signer written without [[ ]]",
                lambda t: t.replace('who: "[[lab-member-b]]"', "who: lab-member-b", 1),
            ),
            (
                "drop-all-signers",
                "both participants of the first sign-off deleted",
                lambda t: t.replace(
                    '    participants:\n      - who: "[[lab-member-a]]"\n        role: author\n      - who: "[[lab-member-b]]"\n        role: reviewer\n',
                    "    participants: []\n",
                    1,
                ),
            ),
        ]
    return [
        (
            "padded-table",
            "columns padded by an editor",
            lambda t: t.replace(
                "| w1-practice-not-yet-identified |", "| w1-practice-not-yet-identified     |"
            ),
        ),
        (
            "alias-in-link",
            "a signer written [[lab-member-b|Bea]]",
            lambda t: t.replace(
                "[[lab-member-b]] | reviewer", "[[lab-member-b|Bea]] | reviewer", 1
            ),
        ),
        (
            "prose-date",
            "a date written 20 Dec 2026",
            lambda t: t.replace(
                "| 2026-12-20 | [[lab-member-a]] | author",
                "| 20 Dec 2026 | [[lab-member-a]] | author",
                1,
            ),
        ),
        (
            "rows-disagree",
            "the two rows of one sign-off disagree on the date",
            lambda t: t.replace(
                "| 2026-12-20 | [[lab-member-b]] | reviewer",
                "| 2026-12-21 | [[lab-member-b]] | reviewer",
                1,
            ),
        ),
        (
            "drop-all-signers",
            "both rows of the first sign-off deleted",
            lambda t: "\n".join(x for x in t.split("\n") if "s1-two-signers" not in x),
        ),
    ]


def run_variants(conv: str, ex: Example, dm: list[dict]) -> list[dict]:
    """Each hand edit is compared with what the unedited page parses to (the convention's own baseline)."""
    base_text = page_a(ex, dm) if conv == "A" else page_b(ex, dm)
    reference = parse_page(conv, reread(ex, base_text), ex.page)
    out = []
    for vid, what, tf in variants(conv):
        text = tf(base_text)
        v = reread(ex, text)
        try:
            dm2 = parse_page(conv, v, ex.page)
            ok, diffs = same(reference, dm2)
            outcome = (
                "same records as the unedited page"
                if ok
                else "accepted, records change: " + "; ".join(diffs)
            )
        except ParseError as e:
            outcome = f"rejected: {e}"
        out.append({"id": vid, "edit": what, "outcome": outcome})
    return out


def boundary_tests(ex: Example) -> list[dict]:
    """Records outside the ordinary set: does each convention carry them unchanged?"""
    a = Ref(page=AUTH_A)
    cases = {
        "justification holds the characters <br>": [
            {
                "kind": "Waiver",
                "name": "w9",
                "waivesShape": Ref(iri=SHAPE),
                "waivesForTarget": Ref(page=NARR),
                "waivedBy": a,
                "date": date(2026, 12, 20),
                "waiverJustification": "use <br> for a break",
            }
        ],
        "sign-off with no participant yet": [
            {
                "kind": "SignOff",
                "name": "s9",
                "over": Ref(page=NARR),
                "at": date(2026, 12, 20),
                "participants": [],
            }
        ],
        "reason is an empty string, not absent": [
            {
                "kind": "StatusChange",
                "name": "c9",
                "subject": Ref(page=NARR),
                "from": "draft",
                "to": "done",
                "by": a,
                "at": datetime(2026, 12, 20, 10, 41),
                "seq": 3,
                "reason": "",
            }
        ],
        "justification is the word yes (YAML reads it as a boolean when plain)": [
            {
                "kind": "Waiver",
                "name": "w8",
                "waivesShape": Ref(iri=SHAPE),
                "waivesForTarget": Ref(page=NARR),
                "waivedBy": a,
                "date": date(2026, 12, 20),
                "waiverJustification": "yes",
            }
        ],
    }
    res = []
    for what, dm in cases.items():
        row: dict[str, Any] = {"case": what}
        for conv in ("A", "B"):
            text = page_a(ex, dm) if conv == "A" else page_b(ex, dm)
            v = reread(ex, text)
            try:
                ok, diffs = same(dm, parse_page(conv, v, ex.page))
                row[conv] = "equal" if ok else "differs: " + "; ".join(diffs)
            except ParseError as e:
                row[conv] = f"rejected: {e}"
        res.append(row)
    return res


# --------------------------------------------------------------------------- status on the page


def latest_status(records: list[dict], subject: str) -> dict | None:
    mine = [r for r in records if r["kind"] == "StatusChange" and r["subject"].page == subject]
    return max(mine, key=lambda r: r["seq"]) if mine else None


def status_demo(ex: Example, dm: list[dict]) -> dict:
    """The page's `status` against the StatusChange records: a hand edit with no record is visible, and a write path
    can mint the record; `by` and `at` have to come from outside the page."""
    last = latest_status(dm, ex.page)
    consistent = ex.fields["status"] == last["to"]
    edited = "draft"
    flagged = edited != last["to"]
    minted = {
        "kind": "StatusChange",
        "name": f"c{last['seq'] + 1}-{last['to']}-to-{edited}",
        "subject": Ref(page=ex.page),
        "from": last["to"],
        "to": edited,
        "by": Ref(iri="urn:git:commit-author:placeholder"),
        "at": datetime(2026, 12, 20, 11, 0, 0),
        "seq": last["seq"] + 1,
    }
    return {
        "page_status": ex.fields["status"],
        "latest_record_to": last["to"],
        "page_agrees_with_records": consistent,
        "after_hand_edit_to": edited,
        "hand_edit_without_a_record_is_detected": flagged,
        "record_a_write_path_would_mint": {k: str(a_value(v)) for k, v in minted.items()},
        "needs_from_outside_the_page": [
            "by (the commit author or CLI actor)",
            "at (the commit time)",
        ],
        "check": "page status == `to` of the highest-seq StatusChange for the page; a mismatch is an unrecorded change",
    }


# --------------------------------------------------------------------------- main


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="wp2b-nary-"))
    try:
        d, ex = prepare(tmp)
        vault = read_vault(d)
        base = cv.default_base(d)
        dm = records_under_test()
        store = store_round_trip(vault, base, dm)
        pair = pairing_demo(vault, base)
        conv = {c: run_conv(c, ex, dm, base) for c in ("A", "B")}
        var = {c: run_variants(c, ex, dm) for c in ("A", "B")}
        bound = boundary_tests(ex)
        st = status_demo(ex, dm)
        # only the printable part of the pages (the narrative page's own text is the vault's)
        result = {
            "script": "nary.py",
            "rdflib": rdflib.__version__,
            "vault": "packages/scat-tools/research/node-pages/vault/required",
            "page_carrying_the_records": NARR,
            "ant_waiver_mapping": "ant:ConstraintWaiver: waivesShape, waivesForTarget, waivedBy, dcterms:date, waiverJustification, waiverExpires (ant_rdf.serialize._add_constraint_waiver, ant-rdf d71b34e); no committed instance exists",
            "store": store,
            "pairing": pair,
            "conventions": conv,
            "hand_edits": var,
            "boundary": bound,
            "status": st,
        }
        (OUT / "nary.json").write_text(
            json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, default=str) + "\n",
            encoding="utf-8",
        )

        print(
            f"WP2b-U3 nary: records through convert.py ProcessRecord, rdflib {rdflib.__version__}; vault {result['vault']}"
        )
        print("\n1. THE RECORDS AS TURTLE (store -> store)")
        print(
            f"   {store['records_written']} records ({', '.join(store['of_which_kinds'])}), "
            f"{store['triples_added_by_the_records']} triples added to the store"
        )
        print(
            f"   store -> store equal: {store['store_to_store_equal']}; second write byte-identical: "
            f"{store['turtle_bytes_identical_after_second_write']}; differences: {store['differences']}"
        )
        for line in store["records_turtle_shown"].splitlines():
            print("   | " + line)
        print("\n2. SEVERAL PARTICIPANTS: FLAT RECORD AGAINST ONE RECORD PER PARTICIPATION")
        for k in (
            "reading_1",
            "reading_2",
            "flat_record_two_lists_same_bytes_for_both_readings",
            "participation_records_same_bytes_for_both_readings",
            "one_element_list_comes_back_as",
        ):
            print(f"   {k}: {pair[k]}")
        print(f"   {pair['reads_as']}")
        for c, title in (
            ("A", "A: records in the frontmatter"),
            ("B", "B: tables in the body, one row per participation"),
        ):
            r = conv[c]
            print(f"\n3{c}. CONVENTION {title}")
            lines = r["page_text"].splitlines()
            if c == "A":
                start = next(i for i, x in enumerate(lines) if x.startswith("records:"))
                shown = lines[start : start + 36]
            else:
                start = next(i for i, x in enumerate(lines) if x.startswith("## Waivers"))
                shown = lines[start:]
            for line in shown:
                print("   | " + line)
            print(f"   page -> records equal: {r['page_to_records_equal']} {r['differences']}")
            print(
                f"   page -> store -> records equal: {r['through_store_equal']} {r['through_store_differences']}; "
                f"page text stable after one write: {r['page_text_stable_after_one_write']}; "
                f"records listed in the canonical order (kind, name) as written: {r['record_order_as_listed_is_the_canonical_order']}"
            )
            print(
                f"   SCAT reads the page: {r['scat_reads_the_page']}; model error: {r['scat_model_error']}; "
                f"body links {r['body_links_on_the_page_without_records']} -> {r['body_links_on_the_page']}"
            )
            if c == "A":
                print(
                    f"   convert.py also holds the `records` key as page-field triples: {r['triples_convert_py_also_writes_for_the_records_key']} (a convention reader must lift them out)"
                )
            print("   hand edits:")
            for v in var[c]:
                print(f"     {v['id']:<18} {v['edit']}: {v['outcome']}")
        print("\n4. BOUNDARY CASES (a record the convention must carry unchanged)")
        for b in bound:
            print(f"   {b['case']}\n       A: {b['A']}\n       B: {b['B']}")
        print("\n5. STATUS ON THE PAGE")
        for k, v in st.items():
            print(f"   {k}: {v}")
        a_ok = (
            conv["A"]["page_to_records_equal"]
            and conv["A"]["through_store_equal"]
            and all(b["A"] == "equal" for b in bound)
        )
        b_ok = (
            conv["B"]["page_to_records_equal"]
            and conv["B"]["through_store_equal"]
            and all(b["B"] == "equal" for b in bound)
        )
        print("\n6. VERDICT FROM THE RUNS ABOVE")
        print(f"   A loses nothing on the test set and all boundary cases: {a_ok}")
        print(f"   B loses nothing on the test set and all boundary cases: {b_ok}")
        print(f"\nwrote {(OUT / 'nary.json').relative_to(REPO).as_posix()}")
        result["verdict"] = {"A_loses_nothing": a_ok, "B_loses_nothing": b_ok}
        (OUT / "nary.json").write_text(
            json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False, default=str) + "\n",
            encoding="utf-8",
        )
        return 0
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main())
