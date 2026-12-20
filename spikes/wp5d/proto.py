"""WP5d-U1: the prototype of the process-record store, command and reconciliation check.

Throwaway spike code (not imported by any package, not carried into the base). It reads SCAT's `read_vault`
and `rdf.build` only to get X_D; it holds X_P (records) in `<vault>/.byoo/` under one of several candidate
layouts. Subjects are page names. Status set and initial status are constants here (the pairing declares them
in the real build).

CLI (the run script drives it through subprocess):
    python proto.py init|status|signoff|waiver|rename|check ... --vault DIR [--layout NAME] [--actor A] [--at T]
"""

from __future__ import annotations

import argparse
import getpass
import hashlib
import json
import os
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import quote

from rdflib import RDF, Graph, Literal, Namespace, URIRef
from rdflib.namespace import XSD
from scat_tools import rdf as scat_rdf
from scat_tools.vault import read_vault

STATUSES = ("stub", "draft", "done")
INITIAL = "stub"
B = Namespace("urn:byoo:")
R = Namespace("urn:byoo:rec/")
SCAT = Namespace("https://w3id.org/scat#")
HEADER = (
    "@prefix b: <urn:byoo:> .\n@prefix r: <urn:byoo:rec/> .\n"
    "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .\n\n"
)
TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class Refusal(Exception):
    """A refusal in the found / where / required form of PC-25."""

    def __init__(self, found: str, where: str, required: str):
        super().__init__(f"found: {found}; where: {where}; required: {required}")


class SimulatedFailure(Exception):
    pass


class ForkError(Exception):
    pass


# ------------------------------------------------------------------------------------------ records
SPEC: dict[str, tuple[set[str], set[str]]] = {  # kind -> (required, optional) besides by/at/id/kind
    "StatusChange": ({"subject", "to"}, {"from", "after", "reason", "note", "via"}),
    "SignOff": ({"over"}, {"note", "via"}),
    "Participation": ({"signoff", "who", "role"}, {"note", "via"}),
    "Waiver": ({"constraint", "subject", "justification"}, {"expires", "note", "via"}),
    "Rename": ({"from", "to", "how"}, {"note", "via"}),
}
REFS = {"after", "signoff"}  # values are record ids
TIMES = {"at", "expires"}


def make(kind: str, by: str, at: str, **fields) -> dict:
    """A record with its id: sha256 over the canonical content, actor and time (the record-id rule)."""
    rec = {"kind": kind, "by": by, "at": at}
    for k, v in fields.items():
        if v is None or v == []:
            continue
        rec[k] = sorted(v) if k == "after" else v
    body = json.dumps(rec, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    rec["id"] = hashlib.sha256(body.encode()).hexdigest()[:16]
    return rec


def validate(rec: dict) -> None:
    kind = rec.get("kind")
    if kind not in SPEC:
        raise Refusal(f"kind {kind!r}", "record", f"one of {sorted(SPEC)}")
    req, opt = SPEC[kind]
    if not rec.get("by"):
        raise Refusal("no actor", "field `by`", "a resolvable actor")
    if not TIME_RE.match(rec.get("at", "")):
        raise Refusal(
            f"time {rec.get('at')!r}", "field `at`", "UTC to the second, YYYY-MM-DDTHH:MM:SSZ"
        )
    allowed = req | opt | {"kind", "by", "at", "id"}
    for k in rec:
        if k not in allowed:
            raise Refusal(f"unknown field {k!r}", kind, f"fields {sorted(allowed)}")
    for k in req:
        if k not in rec or rec[k] == "":
            raise Refusal(f"missing or empty {k!r}", kind, f"a non-empty {k!r}")
    if kind == "Rename" and rec["how"] not in ("rename", "merge"):
        raise Refusal(f"how={rec['how']!r}", "Rename", "rename or merge")
    if "expires" in rec and not TIME_RE.match(rec["expires"]):
        raise Refusal(f"expires {rec['expires']!r}", "Waiver", "UTC to the second")


def _esc(s: str) -> str:
    out = []
    for ch in s:
        if ch == "\\":
            out.append("\\\\")
        elif ch == '"':
            out.append('\\"')
        elif ch == "\n":
            out.append("\\n")
        elif ch == "\r":
            out.append("\\r")
        elif ch == "\t":
            out.append("\\t")
        elif ord(ch) < 0x20:
            out.append(f"\\u{ord(ch):04x}")
        else:
            out.append(ch)
    return "".join(out)


def _objects(key: str, v) -> str:
    if key in REFS:
        return ", ".join(f"r:{x}" for x in (v if isinstance(v, list) else [v]))
    if key in TIMES:
        return f'"{v}"^^xsd:dateTime'
    return f'"{_esc(str(v))}"'


def _pairs(rec: dict) -> list[tuple[str, str]]:
    return [(f"b:{k}", _objects(k, rec[k])) for k in sorted(rec) if k not in ("id", "kind")]


def render_line(rec: dict) -> str:
    parts = [f"r:{rec['id']} a b:{rec['kind']}"] + [f"{p} {o}" for p, o in _pairs(rec)]
    return " ; ".join(parts) + " .\n"


def render_block(rec: dict) -> str:
    lines = [f"r:{rec['id']} a b:{rec['kind']} ;"]
    pairs = _pairs(rec)
    for i, (p, o) in enumerate(pairs):
        lines.append(f"    {p} {o}{' ;' if i < len(pairs) - 1 else ' .'}")
    return "\n".join(lines) + "\n\n"


def rec_triples(rec: dict):
    s = R[rec["id"]]
    yield s, RDF.type, B[rec["kind"]]
    for k, v in rec.items():
        if k in ("id", "kind"):
            continue
        if k in REFS:
            for x in v if isinstance(v, list) else [v]:
                yield s, B[k], R[x]
        elif k in TIMES:
            yield s, B[k], Literal(v, datatype=XSD.dateTime)
        else:
            yield s, B[k], Literal(str(v))


def parse_text(text: str) -> list[dict]:
    g = Graph()
    g.parse(data=text, format="turtle")
    recs = []
    for s in sorted(g.subjects(RDF.type, None)):
        kind = str(g.value(s, RDF.type))[len(str(B)) :]
        rec: dict = {"kind": kind, "id": str(s)[len(str(R)) :]}
        for p, o in g.predicate_objects(s):
            if p == RDF.type:
                continue
            k = str(p)[len(str(B)) :]
            if k in REFS:
                ids = rec.setdefault(k, [])
                ids.append(str(o)[len(str(R)) :])
            elif k in TIMES:
                # rdflib normalises an xsd:dateTime read from Turtle ("...Z" comes back "...+00:00")
                rec[k] = str(o).replace("+00:00", "Z")
            else:
                rec[k] = str(o)
        if "after" in rec:
            rec["after"] = sorted(rec["after"])
        if "signoff" in rec:
            rec["signoff"] = rec["signoff"][0]
        recs.append(rec)
    return recs


def sort_key(rec: dict) -> tuple[str, str]:
    return rec["at"], rec["id"]


# ------------------------------------------------------------------------------------------ layouts
@dataclass(frozen=True)
class Layout:
    name: str
    form: str  # rdflib | blocks | lines
    mode: (
        str  # sorted (rewrite the file as its sorted records) | append (add at the end of the file)
    )
    path_fn: Callable[[dict], str]  # record -> path relative to .byoo
    single: bool
    union: bool
    attrs: str = ""  # the `.gitattributes` line, when the layout needs a setting
    doc: str = ""

    def render_file(self, recs: list[dict]) -> str:
        recs = sorted(recs, key=sort_key)
        if self.form == "rdflib":
            g = Graph()
            g.bind("b", B)
            g.bind("r", R)
            g.bind("xsd", XSD)
            for r in recs:
                for t in rec_triples(r):
                    g.add(t)
            return g.serialize(format="turtle")
        one = render_line if self.form == "lines" else render_block
        return HEADER + "".join(one(r) for r in recs)

    def render_one(self, rec: dict) -> str:
        return (render_line if self.form == "lines" else render_block)(rec)

    def remove_for_test(self, root: Path, rec: dict) -> None:
        path = root / ".byoo" / self.path_fn(rec)
        rest = [r for r in parse_text(path.read_text(encoding="utf-8")) if r["id"] != rec["id"]]
        if rest:
            path.write_text(self.render_file(rest), encoding="utf-8")
        else:
            path.unlink()


def _target(rec: dict) -> str:
    k = rec["kind"]
    return {
        "StatusChange": rec.get("subject"),
        "Waiver": rec.get("subject"),
        "SignOff": rec.get("over"),
        "Participation": rec.get("signoff"),
        "Rename": rec.get("from"),
    }[k] or "unknown"


def _single(rec: dict) -> str:
    return "records.ttl"


def _per_record(rec: dict) -> str:
    return f"records/{rec['id']}.ttl"


def _ant(rec: dict) -> str:
    return f"records/{rec['at'][:10]}/{quote(_target(rec), safe='')}.ttl"


_S = ".byoo/records.ttl merge=union"
_A = ".byoo/records/**/*.ttl merge=union"
LAYOUTS: dict[str, Layout] = {
    L.name: L
    for L in (
        Layout(
            "rdflib-single",
            "rdflib",
            "sorted",
            _single,
            True,
            False,
            doc="one canonical file, rdflib's Turtle serializer, rewritten on append",
        ),
        Layout(
            "blocks-single-sorted",
            "blocks",
            "sorted",
            _single,
            True,
            False,
            doc="one canonical file, own writer, one multi-line block per record, sorted, rewritten",
        ),
        Layout(
            "lines-single-sorted",
            "lines",
            "sorted",
            _single,
            True,
            False,
            doc="one canonical file, one line (valid Turtle) per record, sorted, rewritten",
        ),
        Layout(
            "lines-append-union",
            "lines",
            "append",
            _single,
            True,
            True,
            _S,
            doc="one file, one line per record appended at the end, git union merge",
        ),
        Layout(
            "blocks-append-union",
            "blocks",
            "append",
            _single,
            True,
            True,
            _S,
            doc="one file, one block per record appended at the end, git union merge",
        ),
        Layout(
            "file-per-record",
            "blocks",
            "append",
            _per_record,
            False,
            False,
            doc="one file per record, named by its id",
        ),
        Layout(
            "ant-date-target",
            "blocks",
            "append",
            _ant,
            False,
            False,
            doc="ant-rdf's layout as it is: one file per date and target, blocks appended",
        ),
        Layout(
            "ant-date-target-union",
            "blocks",
            "append",
            _ant,
            False,
            True,
            _A,
            doc="ant-rdf's layout plus git union merge on the files",
        ),
    )
}
DEFAULT_LAYOUT = "blocks-single-sorted"  # the demo default; not a recommendation


@dataclass
class Loaded:
    records: list[dict]
    dups: int = 0  # same id, same bytes, seen more than once (dropped)
    collisions: list[str] = field(default_factory=list)  # same id, different bytes


class Store:
    def __init__(self, root: Path | str, layout: Layout):
        self.root = Path(root)
        self.layout = layout
        self.dir = self.root / ".byoo"

    def exists(self) -> bool:
        return self.dir.is_dir()

    def init(self) -> None:
        self.dir.mkdir(exist_ok=True)
        marker = self.dir / "layout"
        if not marker.exists():
            marker.write_text(self.layout.name + "\n", encoding="utf-8")
        if self.layout.single:
            f = self.dir / "records.ttl"
            if not f.exists():
                f.write_text(self.layout.render_file([]), encoding="utf-8")
        if self.layout.attrs:
            ga = self.root / ".gitattributes"
            text = ga.read_text(encoding="utf-8") if ga.exists() else ""
            if self.layout.attrs not in text.splitlines():
                ga.write_text(
                    text
                    + ("" if not text or text.endswith("\n") else "\n")
                    + self.layout.attrs
                    + "\n",
                    encoding="utf-8",
                )

    def _path(self, rec: dict) -> Path:
        return self.dir / self.layout.path_fn(rec)

    def append(self, rec: dict) -> bool:
        return self.append_many([rec]) == 1

    def append_many(self, recs: list[dict]) -> int:
        """Append records; returns how many were new. Sorted layouts read and rewrite each file once."""
        L = self.layout
        for r in recs:
            validate(r)
        added = 0
        if L.mode == "sorted":
            by_path: dict[Path, list[dict]] = {}
            for r in recs:
                by_path.setdefault(self._path(r), []).append(r)
            for path, new in by_path.items():
                have = parse_text(path.read_text(encoding="utf-8")) if path.exists() else []
                ids = {h["id"] for h in have}
                fresh = [r for r in new if r["id"] not in ids and not ids.add(r["id"])]
                if fresh:
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(L.render_file(have + fresh), encoding="utf-8")
                    added += len(fresh)
            return added
        for r in recs:
            path = self._path(r)
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                text = path.read_text(encoding="utf-8")
                if f"r:{r['id']} " in text:
                    continue
                if not text.endswith("\n"):
                    text += "\n"
                path.write_text(text + L.render_one(r), encoding="utf-8")
            else:
                path.write_text(HEADER + L.render_one(r), encoding="utf-8")
            added += 1
        return added

    def load(self) -> Loaded:
        return load_dir(self.dir, self.layout)


def load_dir(d: Path, layout: Layout) -> Loaded:
    seen: dict[str, dict] = {}
    out = Loaded([])
    if not d.is_dir():
        return out
    for f in sorted(d.rglob("*.ttl")):
        for r in parse_text(f.read_text(encoding="utf-8")):
            if r["id"] in seen:
                if layout.render_one(seen[r["id"]]) == layout.render_one(r):
                    out.dups += 1
                else:
                    out.collisions.append(r["id"])
                continue
            seen[r["id"]] = r
    out.records = sorted(seen.values(), key=sort_key)
    return out


def layout_of(root: Path, flag: str | None) -> Layout:
    if flag:
        return LAYOUTS[flag]
    marker = Path(root) / ".byoo" / "layout"
    if marker.exists():
        return LAYOUTS[marker.read_text(encoding="utf-8").strip()]
    return LAYOUTS[DEFAULT_LAYOUT]


# ----------------------------------------------------------------------------------------------- pages
@dataclass(frozen=True)
class Page:
    name: str
    type: str | None
    status: str | None
    path: Path


def pages(root: Path | str) -> dict[str, Page]:
    root = Path(root)
    v = read_vault(root)
    return {
        p.name: Page(
            p.name, p.type_key, p.status if isinstance(p.status, str) else None, root / p.path
        )
        for p in v.pages
    }


def write_page_status(root: Path, name: str, to: str) -> None:
    """Replace the `status:` line in the frontmatter (one line changes; everything else is byte-kept)."""
    path = pages(root)[name].path
    text = path.read_bytes().decode("utf-8")
    head, sep, rest = text.partition("\n---\n")
    new, n = re.subn(r"(?m)^status:.*$", f"status: {to}", head, count=1)
    if n != 1:
        raise Refusal("no status line", str(path), "a page with a `status:` line")
    path.write_bytes((new + sep + rest).encode("utf-8"))


# ---------------------------------------------------------------------------------------- X_D side
def export_graph(root: Path | str) -> Graph:
    return scat_rdf.build(root)


_IRI = re.compile(r"^(urn:scat:[^:]+:)([a-z]+)/(.+)$")


def name_join(g: Graph) -> tuple[dict[str, URIRef], list[str]]:
    """Page name -> export IRI, by the part after `<base><type>/`; and the names that map to two IRIs."""
    m: dict[str, URIRef] = {}
    dups: list[str] = []
    for s in set(g.subjects(RDF.type, None)):
        if not isinstance(s, URIRef):
            continue
        mt = _IRI.match(str(s))
        if not mt or mt.group(2) in ("statement", "scheme"):
            continue
        name = mt.group(3)
        if name in m and m[name] != s:
            dups.append(name)
        m[name] = s
    return m, dups


def records_graph(recs: list[dict], n2i: dict[str, URIRef]) -> Graph:
    g = Graph()
    g.bind("b", B)
    for r in recs:
        for s, p, o in rec_triples(r):
            if p == B["subject"] and str(o) in n2i:
                g.add((s, p, n2i[str(o)]))
                g.add((s, B["subjectName"], o))
            else:
                g.add((s, p, o))
        if r["kind"] == "StatusChange" and "subject" in r and r["subject"] not in n2i:
            g.add((R[r["id"]], B["subjectName"], Literal(r["subject"])))
    return g


def status_disagreements(export: Graph, xp: Graph) -> list[URIRef]:
    j = Graph()
    j += export
    j += xp
    q = (
        "PREFIX b: <urn:byoo:> PREFIX scat: <https://w3id.org/scat#> "
        "SELECT DISTINCT ?p WHERE { ?r a b:StatusChange ; b:subject ?p ; b:to ?t . "
        "FILTER NOT EXISTS { ?o b:after ?r } ?p scat:status ?s . "
        'FILTER (STRAFTER(STR(?s), "#") != ?t) }'
    )
    return sorted(row[0] for row in j.query(q))


# ------------------------------------------------------------------------------- history and renames
class Resolver:
    """Subjects through the chain of Rename records, applied in (at, id) order.

    rename: every name that resolved to `from` now resolves to `to`. merge: `from` is retired (its records
    stay its own history), unless `merge_carries` (the naive reading, kept to show it forks)."""

    def __init__(self, recs: list[dict], merge_carries: bool = False):
        self.alias: dict[str, str] = {}
        self.retired: set[str] = set()
        for r in sorted((r for r in recs if r["kind"] == "Rename"), key=sort_key):
            f, t = r["from"], r["to"]
            if r["how"] == "merge" and not merge_carries:
                self.retired.add(f)
                continue
            for n in [n for n, a in self.alias.items() if a == f] + [f]:
                self.alias[n] = t
            self.alias[t] = t
            self.retired.discard(t)

    def resolve(self, name: str) -> str:
        return self.alias.get(name, name)

    def is_retired(self, name: str) -> bool:
        return name in self.retired and self.resolve(name) == name


def history(recs: list[dict], subject: str, resolver: Resolver | None = None) -> dict:
    res = resolver or Resolver(recs)
    mine = sorted(
        (r for r in recs if r["kind"] == "StatusChange" and res.resolve(r["subject"]) == subject),
        key=sort_key,
    )
    listed = {a for r in mine for a in r.get("after", [])}
    return {"records": mine, "heads": [r for r in mine if r["id"] not in listed]}


# ------------------------------------------------------------------------------------ reconciliation
def check(
    root: Path | str,
    store: Store,
    since: Path | None = None,
    pages_on: bool = True,
    merge_carries: bool = False,
    **kw,
) -> list[dict]:
    if "pages" in kw:  # the trial loop's spelling
        pages_on = kw["pages"]
    root = Path(root)
    if not store.exists():
        return []
    ld = store.load()
    recs = ld.records
    res = Resolver(recs, merge_carries)
    ids = {r["id"] for r in recs}
    out: list[dict] = []
    for cid in ld.collisions:
        out.append(
            _f(
                "id-collision",
                cid,
                [cid],
                "one id with two different byte sequences",
                "one byte sequence per id",
                ["remove the later copy by hand; ids must be unique"],
            )
        )
    for r in recs:
        body = {k: v for k, v in r.items() if k not in ("id", "kind", "by", "at")}
        if make(r["kind"], r["by"], r["at"], **body)["id"] != r["id"]:
            out.append(
                _f(
                    "altered-record",
                    r.get("subject", r["id"]),
                    [r["id"]],
                    "content does not hash to its id",
                    "a record whose id is its content hash",
                    ["restore the record from git history"],
                )
            )
        for a in r.get("after", []):
            if a not in ids:
                out.append(
                    _f(
                        "dangling-after",
                        r.get("subject", "?"),
                        [r["id"]],
                        f"after {a} is not in the store",
                        "every `after` id present",
                        [
                            "fetch the missing record",
                            "append a status change that follows the present heads",
                        ],
                    )
                )
        if r["kind"] == "StatusChange" and r["to"] not in STATUSES:
            out.append(
                _f(
                    "invalid-status",
                    r["subject"],
                    [r["id"]],
                    r["to"],
                    f"one of {STATUSES}",
                    ["append a status change to a declared status"],
                )
            )
    groups: dict[str, dict] = {}
    for s in sorted({res.resolve(r["subject"]) for r in recs if r["kind"] == "StatusChange"}):
        groups[s] = history(recs, s, res)
    pg = pages(root) if pages_on else {}
    for s, h in groups.items():
        if len(h["heads"]) > 1:
            tos = sorted({x["to"] for x in h["heads"]})
            f = _f(
                "fork",
                s,
                sorted(x["id"] for x in h["heads"]),
                f"{len(h['heads'])} heads, to {tos}",
                "one head",
                [f"append a status change that follows all heads (`status {s} TO`)"],
            )
            f["same_to"] = len(tos) == 1
            out.append(f)
        if pages_on and s not in pg and not res.is_retired(s):
            out.append(
                _f(
                    "orphan-record",
                    s,
                    [x["id"] for x in h["records"]],
                    "records of a page that is not in the vault",
                    "a page of that name, or a Rename record",
                    [f"append a Rename record (`rename {s} NEW`)", "restore the page"],
                )
            )
    if pages_on:
        for n, p in sorted(pg.items()):
            if p.status is None:
                continue
            h = groups.get(n, {"heads": []})
            if len(h["heads"]) == 1:
                head = h["heads"][0]
                if head["to"] != p.status:
                    out.append(
                        _f(
                            "unrecorded-status",
                            n,
                            [head["id"]],
                            p.status,
                            head["to"],
                            [
                                f"record the page's status (`status {n} {p.status}`)",
                                f"restore the page's status to {head['to']}",
                            ],
                        )
                    )
            elif not h["heads"] and p.status != INITIAL:
                out.append(
                    _f(
                        "unrecorded-status",
                        n,
                        [],
                        p.status,
                        f"{INITIAL} (initial, no record)",
                        [
                            f"record the page's status (`status {n} {p.status}`)",
                            f"set the page to {INITIAL}",
                        ],
                    )
                )
    if since is not None:
        old = load_dir(Path(since), store.layout).records
        for r in old:
            if r["id"] not in ids:
                out.append(
                    _f(
                        "removed-since",
                        r.get("subject", r["id"]),
                        [r["id"]],
                        "missing from the store",
                        "every earlier record present",
                        ["restore the record from the earlier copy"],
                    )
                )
    return out


def _f(
    kind: str, subject: str, records: list[str], found: str, required: str, fix: list[str]
) -> dict:
    return {
        "kind": kind,
        "subject": subject,
        "records": records,
        "found": found,
        "required": required,
        "where": f".byoo ({subject})",
        "fix": fix,
    }


def false_claims(root: Path, store: Store) -> list[str]:
    """Subjects whose head status change moves from the page's status to a status the page does not have."""
    recs = store.load().records
    pg = pages(root)
    out = []
    for n, p in pg.items():
        hd = history(recs, n)["heads"]
        if len(hd) == 1 and hd[0].get("from") == p.status and hd[0]["to"] != p.status:
            out.append(n)
    return sorted(out)


# ----------------------------------------------------------------------------------- the port (X_P read)
class Port:
    """A StatePort-shaped reader over the store (stage methods are not part of this spike)."""

    def __init__(self, root: Path, store: Store):
        self.root, self.store = Path(root), store

    def read_status_marked(self, record: str) -> tuple[str, str]:
        if record not in pages(self.root):
            raise KeyError(f"record {record!r} is not in the state")
        recs = self.store.load().records
        heads = history(recs, record)["heads"]
        if len(heads) > 1:
            raise ForkError(
                f"{record}: heads {sorted(h['id'] for h in heads)} (to {sorted({h['to'] for h in heads})})"
            )
        return (heads[0]["to"], "record") if heads else (INITIAL, "fallback")

    def read_status(self, record: str) -> str | None:
        return self.read_status_marked(record)[0]

    def records_of(self, record_type: str) -> tuple[str, ...]:
        return tuple(n for n, p in pages(self.root).items() if p.type == record_type)

    def read_stage(self) -> str:
        raise NotImplementedError

    def write_stage(self, stage: str) -> None:
        raise NotImplementedError

    def acting_role(self) -> str:
        return ""


# ----------------------------------------------------------------------------- actor, time, the actions
def resolve_actor(flag: str | None, env: dict, cwd: Path | str) -> tuple[str, str]:
    if flag:
        return flag, "flag"
    if env.get("BYOO_ACTOR"):
        return env["BYOO_ACTOR"], "env"
    genv = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    genv.update({k: v for k, v in env.items() if k.startswith("GIT_")})

    def cfg(key: str) -> str:
        r = subprocess.run(
            ["git", "-C", str(cwd), "config", key],
            capture_output=True,
            text=True,
            env=genv,
            check=False,
        )
        return r.stdout.strip() if r.returncode == 0 else ""

    name, email = cfg("user.name"), cfg("user.email")
    if name:
        return (f"{name} <{email}>" if email else name), "git"
    return getpass.getuser(), "os"


def resolve_time(flag: str | None, env: dict) -> str:
    if flag:
        return flag
    if env.get("BYOO_NOW"):
        return env["BYOO_NOW"]
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def adopt(root: Path, store: Store, by: str, at: str, via: str | None = None) -> int:
    """One baseline StatusChange per page whose status is not the initial one and that has no record."""
    recs = store.load().records
    res = Resolver(recs)
    have = {res.resolve(r["subject"]) for r in recs if r["kind"] == "StatusChange"}
    new = [
        make("StatusChange", by, at, subject=n, to=p.status, reason="adopted", via=via)
        for n, p in sorted(pages(root).items())
        if p.status and p.status != INITIAL and n not in have
    ]
    return store.append_many(new)


def set_status(
    root: Path,
    store: Store,
    subject: str,
    to: str,
    by: str,
    at: str,
    order: str = "page-first",
    fail: str | None = None,
    via: str | None = None,
) -> str:
    if to not in STATUSES:
        raise Refusal(f"status {to!r}", "to", f"one of {STATUSES}")
    pg = pages(root)
    if subject not in pg:
        raise Refusal(f"page {subject!r}", "subject", "a page of the vault")
    recs = store.load().records
    heads = history(recs, subject)["heads"]
    cur = pg[subject].status
    if len(heads) == 1 and heads[0]["to"] == to and cur == to:
        raise Refusal(f"{subject!r} is already {to} and recorded", "status", "a change")
    if len(heads) == 1 and heads[0]["to"] == to:
        write_page_status(root, subject, to)
        return "page-written"
    frm = heads[0]["to"] if len(heads) == 1 else cur
    rec = make(
        "StatusChange",
        by,
        at,
        subject=subject,
        to=to,
        after=[h["id"] for h in heads],
        via=via,
        **({"from": frm} if frm else {}),
    )
    steps = [
        ("page", lambda: cur != to and write_page_status(root, subject, to)),
        ("record", lambda: store.append(rec)),
    ]
    if order == "record-first":
        steps.reverse()
    steps[0][1]()
    if fail == "second":
        raise SimulatedFailure(f"{steps[1][0]} write failed")
    steps[1][1]()
    return "appended"


def set_rename(
    store: Store, old: str, new: str, how: str, by: str, at: str, via: str | None = None
) -> None:
    store.append(make("Rename", by, at, via=via, **{"from": old, "to": new, "how": how}))


# --------------------------------------------------------------------------------------------- the CLI
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="proto.py")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--vault", required=True)
        p.add_argument("--layout")
        p.add_argument("--actor")
        p.add_argument("--at")

    common(sub.add_parser("init", help="create the store and baseline every non-initial page"))
    common(sub.add_parser("check", help="reconcile pages and records"))
    p = sub.add_parser("status", help="set a page's status and record it")
    p.add_argument("subject")
    p.add_argument("to")
    common(p)
    p = sub.add_parser("signoff", help="a sign-off with participations")
    p.add_argument("--over", required=True)
    p.add_argument("--participant", action="append", default=[], help="WHO:ROLE")
    common(p)
    p = sub.add_parser("waiver", help="a waiver")
    p.add_argument("--constraint", required=True)
    p.add_argument("--subject", required=True)
    p.add_argument("--justification", required=True)
    p.add_argument("--expires")
    common(p)
    p = sub.add_parser("rename", help="record a rename or merge")
    p.add_argument("old")
    p.add_argument("new")
    p.add_argument("--how", default="rename", choices=["rename", "merge"])
    common(p)
    a = ap.parse_args(argv)
    root = Path(a.vault)
    store = Store(root, layout_of(root, a.layout))
    env = dict(os.environ)
    try:
        if a.cmd == "check":
            fs = check(root, store)
            for f in fs:
                print(
                    f"{f['kind']}: {f['subject']}: found {f['found']}; required {f['required']}; fix {f['fix']}"
                )
            return 1 if fs else 0
        by, via = resolve_actor(a.actor, env, root)
        at = resolve_time(a.at, env)
        if a.cmd == "init":
            store.init()
            n = adopt(root, store, by, at, via)
            print(f"adopted {n} (actor {by}, via {via})")
        elif a.cmd == "status":
            pre = pages(root).get(a.subject)
            r = set_status(root, store, a.subject, a.to, by, at, via=via)
            note = "page unchanged" if pre and pre.status == a.to else "page written"
            print(f"{r}: {a.subject} -> {a.to} by {by} at {at} via {via}; {note}")
        elif a.cmd == "signoff":
            so = make("SignOff", by, at, over=a.over, via=via)
            parts = []
            for x in a.participant:
                who, _, role = x.partition(":")
                parts.append(
                    make("Participation", by, at, signoff=so["id"], who=who, role=role, via=via)
                )
            store.append_many([so, *parts])
            print(f"appended SignOff {so['id']} with {len(parts)} participations")
        elif a.cmd == "waiver":
            r = make(
                "Waiver",
                by,
                at,
                constraint=a.constraint,
                subject=a.subject,
                justification=a.justification,
                expires=a.expires,
                via=via,
            )
            store.append(r)
            print(f"appended Waiver {r['id']}")
        elif a.cmd == "rename":
            set_rename(store, a.old, a.new, a.how, by, at, via)
            print(f"appended Rename {a.old} -> {a.new} ({a.how})")
    except Refusal as e:
        print(str(e), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
