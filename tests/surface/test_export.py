"""R-16 (F-11, UC-27): the Turtle and Markdown products and their build manifest, kept current.

On the synthetic pairing, SCAT and ANT: the product states the state version; its records equal a fresh read
of the records at that version through the layer (the Turtle, which rdflib writes, is parsed back here with
rdflib); 200 hostile ids and values round-trip to exactly the expected triples; each landing carries its actor, role, time and the justification or
signature that landed with it, equal to the trajectory and X_P read through the layer; statuses are stated as
the records hold them, and a record holding none is given none. After each landing through the layer the
product is at the new version with no step by the user between (the exporter subscribed to the store's
writes). The same state exported twice, and in two processes, gives the same bytes; the manifest lists each
output's sha256, the version, the pairing and the builder. A fault injected mid-build leaves the previous
product and its manifest byte-identical and the landing landed. The deliverable interface withholds the
records it is told to, and their findings. No further form is built, so the PROV-O namespace is not used.

ANT's worked case is read only through counts and digests here: none of its text is written in this file.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import Any

import pytest
import rdflib
import surface_kit as kit
from byoo_surface.export import build, markdown, turtle
from byoo_surface.export.build import Built, Exporter, NotCurrent
from byoo_surface.export.reading import Reading, take
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from entries_kit import waiver_params
from support import budgets
from surface_kit import ANA, ROOT, SEED, T0, crate
from test_after_write import PATHS, _version
from test_operate import LANDINGS

KINDS = ("crates", "scat", "ant")
OUTPUTS = ("product.ttl", "product.md", "manifest.json")
TERM = "urn:byoo:surface:"
RDF_JSON = "http://www.w3.org/1999/02/22-rdf-syntax-ns#JSON"
XSD = "http://www.w3.org/2001/XMLSchema#"


class Ticking:
    """A clock that moves one minute on every call, so each landing has a time of its own."""

    def __init__(self) -> None:
        self.n = 0

    def __call__(self):
        self.n += 1
        return T0 + timedelta(minutes=self.n)


def exported(kind: str, root: Path, *, deliverable=None, ticking: bool = False, store=None):
    """A surface with pairing `kind`, an exporter writing under `root` attached to it as an after-write
    observer, and one instance started from its seed by `ana`."""
    instance = f"{kind}-1"
    s = Surface(
        Registry([kit.kind_installed(kind)]),
        MemoryStore() if store is None else store,
        kit.Bindings(kit.bindings_for(kind, instance)),
        clock=Ticking() if ticking else kit.clock,
    )
    kw = {} if deliverable is None else {"deliverable": deliverable}
    ex = Exporter(s, ANA, root, **kw)
    ex.attach(s)
    got = ops.start(s.session(ANA, instance), kind, "the first state", SEED[kind])
    assert isinstance(got, ops.Admitted), got
    return s, instance, ex


def land(s, instance, who, action, attachments, params):
    got = ops.act(s.session(who, instance), action, "land", None, attachments, params)
    assert isinstance(got, ops.Landed), got
    return got


def folder(ex: Exporter, instance: str) -> Path:
    got = ex.current(instance)
    assert got is not None
    return got


def files(path: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in sorted(path.iterdir())}


def manifest(ex: Exporter, instance: str) -> dict:
    return json.loads((folder(ex, instance) / "manifest.json").read_text())


# ---- reading the Turtle back (rdflib, in the test only) ---------------------------------------------


def value(lit: rdflib.term.Node):
    assert isinstance(lit, rdflib.Literal), lit
    dt = str(lit.datatype) if lit.datatype else None
    text = str(lit)
    if dt == RDF_JSON:
        return json.loads(text)
    if dt == XSD + "integer":
        return int(text)
    if dt == XSD + "double":
        return float(text)
    if dt == XSD + "boolean":
        return text == "true"
    return text


def t(name: str) -> rdflib.URIRef:
    return rdflib.URIRef(TERM + name)


def one(g: rdflib.Graph, s, p):
    got = list(g.objects(s, p))
    assert len(got) <= 1, (s, p, got)
    return value(got[0]) if got else None


def parsed(ex: Exporter, instance: str) -> dict:
    g = rdflib.Graph()
    g.parse(data=(folder(ex, instance) / "product.ttl").read_text(), format="turtle")
    (product,) = g.subjects(rdflib.RDF.type, t("Product"))
    header = {
        p.removeprefix(TERM): value(o)
        for p, o in g.predicate_objects(product)
        if isinstance(o, rdflib.Literal)
    }
    records = {}
    currency = {}
    for r in g.subjects(rdflib.RDF.type, t("Record")):
        fields = {}
        for f in g.objects(r, t("field")):
            fields[one(g, f, t("name"))] = one(g, f, t("value"))
        records[one(g, r, t("id"))] = fields
        currency[one(g, r, t("id"))] = (one(g, r, t("isCurrent")), one(g, r, t("whyNotCurrent")))
    landings = []
    for n in g.subjects(rdflib.RDF.type, t("Landing")):
        attached = []
        for a in g.objects(n, t("attached")):
            attached.append(
                (
                    one(g, a, t("position")),
                    {
                        k: one(g, a, t(k))
                        for k in (
                            "name",
                            "content",
                            "action",
                            "actor",
                            "role",
                            "at",
                            "attests",
                            "over",
                            "guidanceVersion",
                        )
                    },
                )
            )
        landings.append(
            (
                one(g, n, t("position")),
                {k: one(g, n, t(k)) for k in ("action", "actor", "role", "decider", "at")},
                one(g, n, t("attachmentNames")),
                [x for _, x in sorted(attached, key=lambda p: p[0])],
            )
        )
    landings.sort(key=lambda x: x[0])
    findings = []
    for f in g.subjects(rdflib.RDF.type, t("Finding")):
        findings.append({k: one(g, f, t(k)) for k in ("findingId", "record", "tier", "waived")})
    return {
        "header": header,
        "records": records,
        "landings": landings,
        "findings": findings,
        "currency": currency,
        "graph": g,
    }


def read_now(s, instance):
    session = s.session(ANA, instance)
    return ops.state(session), ops.trajectory(session), ops.findings(session)


# ---- R-16: the product states the version and equals a fresh read -----------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R16_the_product_states_the_state_version(kind, tmp_path):
    s, instance, ex = exported(kind, tmp_path)
    st, _, _ = read_now(s, instance)
    got = parsed(ex, instance)
    assert got["header"]["stateVersion"] == st.version
    assert got["header"]["digest"] == st.digest
    assert manifest(ex, instance)["version"] == st.version
    assert f"`{st.version}`" in (folder(ex, instance) / "product.md").read_text()


@pytest.mark.parametrize("kind", KINDS)
def test_R16_the_product_equals_a_fresh_read_of_the_records_at_its_version(kind, tmp_path):
    s, instance, ex = exported(kind, tmp_path)
    st, _, _ = read_now(s, instance)
    got = parsed(ex, instance)
    assert got["records"] == st.records
    assert got["header"]["stage"] == st.stage
    assert got["header"]["recordsInState"] == len(st.records)
    assert got["header"]["recordsInProduct"] == len(st.records)
    pv = ops.pairing_version(s.session(ANA, instance))
    assert got["header"]["entry"] == pv.entry
    assert got["header"]["madeUnder"] == pv.made_under
    assert got["header"]["current"] == pv.current


def _why_landings(kind, s, instance):
    """Two landings with a justification or signature, where the pairing declares one."""
    who, action, attachments, params = LANDINGS[kind]
    land(s, instance, who, action, attachments, params)
    session = s.session(ANA, instance)
    soft = [r.finding for r in ops.findings(session).findings if r.finding.sense == "soft"]
    if kind in ("crates", "ant") and soft:
        action, name = ("waive", "justification") if kind == "ant" else ("excuse", "words")
        words = "seen, and fine for now"
        land(s, instance, ANA, action, {name: words}, waiver_params(soft[0].id, soft[0].record))


@pytest.mark.parametrize("kind", KINDS)
def test_R16_each_landing_carries_actor_role_time_and_justification_or_signature(kind, tmp_path):
    s, instance, ex = exported(kind, tmp_path, ticking=True)
    _why_landings(kind, s, instance)
    _, tr, _ = read_now(s, instance)
    got = parsed(ex, instance)["landings"]
    assert len(got) == len(tr.entries) >= 2
    records = list(tr.process_records)
    for (position, head, names, attached), entry in zip(got, tr.entries, strict=True):
        assert head == {
            "action": entry.action,
            "actor": entry.actor,
            "role": entry.role,
            "decider": entry.decider,
            "at": entry.at,
        }
        assert names == list(entry.attachments)
        mine, records = records[: len(entry.attachments)], records[len(entry.attachments) :]
        assert attached == [
            {
                "name": r.name,
                "content": r.content,
                "action": r.action,
                "actor": r.actor,
                "role": r.role,
                "at": r.at,
                "attests": r.attests,
                "over": r.over or None,
                "guidanceVersion": r.guidance_version,
            }
            for r in mine
        ]
    assert records == []
    # the clock ticks: the times are each landing's own
    assert len({e.at for e in tr.entries}) == len(tr.entries)
    assert any(not r.action.startswith("@") for r in tr.process_records)  # a why of a landing
    md = (folder(ex, instance) / "product.md").read_text()
    blocks = md.split("\n### ")[1:]
    landing_blocks = [b for b in blocks if re.match(r"\d+\. ", b)]
    assert len(landing_blocks) == len(tr.entries)
    rest = list(tr.process_records)
    for block, entry in zip(landing_blocks, tr.entries, strict=True):
        assert json.dumps(entry.action) in block.splitlines()[0]
        assert f"- actor: {json.dumps(entry.actor)}" in block
        assert f"- role: {json.dumps(entry.role)}" in block
        assert f"- time: {json.dumps(entry.at)}" in block
        mine, rest = rest[: len(entry.attachments)], rest[len(entry.attachments) :]
        for r in mine:  # the justification or signature itself, as it landed
            head = f"- {json.dumps(r.name)}"
            if r.attests:
                head += f", attesting over {markdown.shown(r.over)}"
            (line,) = [x for x in block.splitlines() if x.startswith(head + ": ")]
            assert json.loads(line[len(head) + 2 :]) == json.loads(json.dumps(r.content))


def test_R16_the_product_holds_no_time_but_the_trajectory_s(tmp_path):
    s, instance, ex = exported("crates", tmp_path, ticking=True)
    _why_landings("crates", s, instance)
    _, tr, _ = read_now(s, instance)
    known = {e.at for e in tr.entries} | {r.at for r in tr.process_records}
    stamp = re.compile(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[^\s\"`]*")
    for name, data in files(folder(ex, instance)).items():
        found = set(stamp.findall(data.decode()))
        assert found <= known, (name, found - known)


def test_R16_statuses_are_stated_as_the_records_hold_them(tmp_path):
    s, instance, ex = exported("scat", tmp_path)
    st, _, _ = read_now(s, instance)
    md = (folder(ex, instance) / "product.md").read_text()
    sections = dict(_record_sections(md))
    assert set(sections) == set(st.records)
    for name, rec in st.records.items():
        assert f"- status: {json.dumps(rec['status'])}" in sections[name]
    assert parsed(ex, instance)["records"] == st.records


def test_R16_a_record_holding_no_status_is_given_none(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    land(
        s,
        instance,
        ANA,
        "pack",
        {},
        {"name": "c7", "crate": {"type": "crate", "weight": 2, "colour": "blue"}},
    )
    md = (folder(ex, instance) / "product.md").read_text()
    sections = dict(_record_sections(md))
    assert "status" not in sections["c7"]
    assert "status" not in parsed(ex, instance)["records"]["c7"]


def _record_sections(md: str):
    for block in md.split("\n#### ")[1:]:
        head, _, body = block.partition("\n")
        body = body.split("\n#")[0]
        yield json.loads(head), body


# ---- R-16: kept current ------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R16_after_each_landing_the_product_is_at_the_new_version_with_no_step_between(
    kind, tmp_path
):
    s, instance, ex = exported(kind, tmp_path)
    first = manifest(ex, instance)["version"]
    who, action, attachments, params = LANDINGS[kind]
    landed = land(s, instance, who, action, attachments, params)
    st, tr, _ = read_now(s, instance)
    assert landed.version == st.version != first
    assert manifest(ex, instance)["version"] == st.version
    got = parsed(ex, instance)
    assert got["header"]["stateVersion"] == st.version
    assert got["records"] == st.records
    assert len(got["landings"]) == len(tr.entries)
    assert isinstance(ex.outcome(instance), Built)


def test_R16_after_every_landing_of_a_run_the_product_is_current(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    for n in range(4):
        land(s, instance, ANA, "pack", {}, {"name": f"n{n}", "crate": crate(weight=n + 1)})
        st, _, _ = read_now(s, instance)
        assert manifest(ex, instance)["version"] == st.version
        assert parsed(ex, instance)["records"] == st.records


# ---- R-16: the same bytes, the manifest --------------------------------------------------------------


def _run(root: Path) -> dict[str, bytes]:
    s, instance, ex = exported("crates", root)
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    return files(folder(ex, instance))


def test_R16_exporting_the_same_state_twice_gives_the_same_bytes(tmp_path):
    _, instance, ex = exported("crates", tmp_path / "a")
    first = files(folder(ex, instance))
    again = ex.build(instance)
    assert isinstance(again, Built)
    assert files(folder(ex, instance)) == first
    assert _run(tmp_path / "b") == _run(tmp_path / "c")


SCRIPT = """
import hashlib, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[2])
sys.path.append(str(Path(sys.argv[2]).parent))  # tests/, for `support`
import test_export as te
print(json.dumps({k: hashlib.sha256(v).hexdigest() for k, v in te._run(Path(sys.argv[1])).items()}))
"""


def test_R16_two_processes_give_the_same_bytes(tmp_path):
    here = {k: hashlib.sha256(v).hexdigest() for k, v in _run(tmp_path / "here").items()}
    for seed in ("1", "2"):
        got = subprocess.run(
            [
                sys.executable,
                "-c",
                SCRIPT,
                str(tmp_path / f"there{seed}"),
                str(ROOT / "tests" / "surface"),
            ],
            check=True,
            capture_output=True,
            text=True,
            cwd=ROOT,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )
        assert json.loads(got.stdout.strip().splitlines()[-1]) == here


def test_R16_ordering_does_not_depend_on_the_order_records_were_written(tmp_path):
    s, instance, _ = exported("crates", tmp_path)
    reading = take(s.session(ANA, instance))
    flipped = Reading(
        **{**reading.__dict__, "records": dict(reversed(list(reading.records.items())))}
    )
    assert list(flipped.records) != list(reading.records)
    assert turtle.render(flipped) == turtle.render(reading)
    assert markdown.render(flipped) == markdown.render(reading)


@pytest.mark.parametrize("kind", KINDS)
def test_R16_the_manifest_lists_each_output_s_digest(kind, tmp_path):
    s, instance, ex = exported(kind, tmp_path)
    here = folder(ex, instance)
    got = manifest(ex, instance)
    assert sorted(p.name for p in here.iterdir()) == sorted(OUTPUTS)
    listed = {o["name"]: o for o in got["outputs"]}
    assert set(listed) == {"product.ttl", "product.md"}
    for name, o in listed.items():
        assert o["sha256"] == hashlib.sha256((here / name).read_bytes()).hexdigest()
    assert listed["product.ttl"]["form"] == "text/turtle"
    assert listed["product.md"]["form"] == "text/markdown"
    st, _, _ = read_now(s, instance)
    pv = ops.pairing_version(s.session(ANA, instance))
    assert got["version"] == st.version and got["digest"] == st.digest
    assert got["instance"] == instance
    assert got["pairing"] == {"entry": pv.entry, "made under": pv.made_under, "current": pv.current}
    assert got["builder"].startswith("byoo-surface ")


# ---- R-16: a failed build leaves the previous product whole -----------------------------------------


def test_R16_a_fault_mid_build_leaves_the_previous_product_whole(tmp_path, monkeypatch):
    s, instance, ex = exported("crates", tmp_path)
    before = files(folder(ex, instance))
    where = folder(ex, instance)
    real = build._write
    calls = []

    def faulty(path, data):
        calls.append(path)
        if len(calls) >= 2:
            raise OSError("disk full, injected")
        return real(path, data)

    monkeypatch.setattr(build, "_write", faulty)
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    st, _, _ = read_now(s, instance)
    assert landed.version == st.version  # the landing stands
    assert len(calls) == 2
    assert folder(ex, instance) == where
    assert files(folder(ex, instance)) == before  # byte-identical, manifest included
    assert manifest(ex, instance)["version"] != st.version
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and out.version == st.version
    assert "disk full, injected" in out.reason
    leftovers = [p for p in (where.parent).iterdir() if p != where]
    assert leftovers == []  # the part-built folder is gone
    monkeypatch.setattr(build, "_write", real)
    assert isinstance(ex.build(instance), Built)
    assert manifest(ex, instance)["version"] == st.version


def test_R16_a_fault_in_the_exporter_never_fails_the_landing(tmp_path, monkeypatch):
    s, instance, ex = exported("crates", tmp_path)

    def broken(session):
        raise RuntimeError("the deliverable broke")

    monkeypatch.setattr(ex, "deliverable", broken)
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    assert landed.version == read_now(s, instance)[0].version  # the landing stands
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and "the deliverable broke" in out.reason
    (told,) = landed.not_current  # and the operation's result says the product is not current
    assert told.version == landed.version and told.observer == build.OBSERVER
    assert "the deliverable broke" in told.reason and told.detail == out


# ---- R-16: the deliverable -----------------------------------------------------------------------------


@dataclass(frozen=True)
class FakePresented:
    """Shaped as the layer's promotion module presents a record: name, record, current, why."""

    name: str
    record: Any
    current: bool
    why: str | None = None


@dataclass(frozen=True)
class FakeDeliverable:
    version: str
    records: tuple[FakePresented, ...]


def presenting(keep=lambda name, rec: True, stale=None, version=None):
    """A fake deliverable shaped as the promotion module's: it reads its own view; `keep` says which records
    are in it, `stale` maps a name to the reason it is not current, `version` overrides the version read."""
    stale = stale or {}

    def deliver(session):
        view = session.view()
        copy = view.copy()
        got = view.version() if version is None else version(view.version())
        return FakeDeliverable(
            got,
            tuple(
                FakePresented(n, r, n not in stale, stale.get(n))
                for n, r in sorted(copy.records.items())
                if keep(n, r)
            ),
        )

    return deliver


withhold_uncoloured = presenting(keep=lambda name, rec: "colour" in rec)
"""Records marked as working material (here: a crate with no colour) stay out."""


def test_R16_the_deliverable_withholds_marked_records_and_their_findings(tmp_path):
    s, instance, ex = exported("crates", tmp_path, deliverable=withhold_uncoloured)
    st, _, fr = read_now(s, instance)
    assert "c2" in st.records and any(r.finding.record == "c2" for r in fr.findings)
    got = parsed(ex, instance)
    assert set(got["records"]) == {"c1"}
    assert got["records"]["c1"] == st.records["c1"]
    assert all(f["record"] != "c2" for f in got["findings"])
    assert got["header"]["recordsInState"] == 2 and got["header"]["recordsInProduct"] == 1
    md = (folder(ex, instance) / "product.md").read_text()
    assert '"c2"' not in md
    assert set(dict(_record_sections(md))) == {"c1"}


def test_R16_the_whole_state_is_the_deliverable_by_default(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    st, _, fr = read_now(s, instance)
    got = parsed(ex, instance)
    assert got["records"] == st.records
    assert sorted((f["findingId"], f["record"], f["waived"]) for f in got["findings"]) == sorted(
        (r.finding.id, r.finding.record, r.waived) for r in fr.findings
    )


def test_R16_a_waived_finding_is_stated_as_waived(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    _why_landings("crates", s, instance)
    got = {(f["findingId"], f["record"]): f["waived"] for f in parsed(ex, instance)["findings"]}
    assert got[("crate-colour", "c2")] is True
    md = (folder(ex, instance) / "product.md").read_text()
    assert "waived" in md


# ---- R-16 with R-4: no further form, no pairing word --------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R16_no_further_form_is_built_so_prov_o_is_not_used(kind, tmp_path):
    _, instance, ex = exported(kind, tmp_path)
    for data in files(folder(ex, instance)).values():
        assert b"http://www.w3.org/ns/prov#" not in data
    g = parsed(ex, instance)["graph"]
    assert not any(str(x).startswith("http://www.w3.org/ns/prov#") for x in g.all_nodes())


def test_R16_the_export_code_holds_no_pairing_word():
    got = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "check_vocabulary.py"),
            "--base",
            str(kit.PACKAGE / "src" / "byoo_surface" / "export"),
        ],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode == 0, got.stdout + got.stderr


def _canon(v) -> str:
    return hashlib.sha256(json.dumps(v, sort_keys=True).encode()).hexdigest()


def test_R16_the_ant_product_agrees_by_counts_and_digests(tmp_path):
    s, instance, ex = exported("ant", tmp_path)
    st, tr, _ = read_now(s, instance)
    got = parsed(ex, instance)
    assert len(got["records"]) == len(st.records) > 0
    assert _canon(got["records"]) == _canon(st.records)
    assert len(got["landings"]) == len(tr.entries)


# ---- R-16: hostile ids and values round-trip exactly ---------------------------------------------------

HOSTILE_PARTS = (
    '"',
    "\\",
    "\n",
    "\r\n",
    "\t",
    '"""',
    "'''",
    '; a:b "x"',
    "<http://evil>",
    "> . <urn:x> <urn:y> <urn:z> .",
    "\x00",
    "\x01\x1f\x7f",
    "é ü 漢字 \U0001f600",
    "\u2028\u2029",
    " ",
    "#",
    "/",
    "%",
    "%20%",
    "@prefix x: <urn:x> .",
    "_:b0",
    "^^xsd:integer",
    "{}[]|^`",
)


def hostile(n: int = 200) -> list[str]:
    """`n` distinct hostile strings: each part alone, then pairs and runs of them, and long ones."""
    out: list[str] = []
    k = 0
    while len(out) < n:
        a = HOSTILE_PARTS[k % len(HOSTILE_PARTS)]
        b = HOSTILE_PARTS[(k * 7 + 3) % len(HOSTILE_PARTS)]
        got = [a, a + b + str(k), f"{b}{k}{a}" * (1 + k % 5), (a + b) * 400 + str(k)][k // 50 % 4]
        if got not in out:
            out.append(got)
        k += 1
    return out


def hostile_reading(reading: Reading) -> Reading:
    values = hostile()
    records = {}
    for i, rid in enumerate(values):
        v = values[(i * 13 + 5) % len(values)]
        records[rid] = {
            values[(i + 1) % len(values)]: v,
            "plain": v,
            "listed": [v, rid, i],
            "whole": i,
            "truth": i % 2 == 0,
            "number": i + 0.25,
            "nothing": None,
        }
    return Reading(
        **{
            **reading.__dict__,
            "instance": values[17],
            "stage": values[3],
            "records": records,
            "held": len(records),
            "entries": (),
            "process": (),
            "findings": (),
        }
    )


def expected_triples(r: Reading) -> set:
    from urllib.parse import quote

    lit = rdflib.Literal
    x = rdflib.Namespace("http://www.w3.org/2001/XMLSchema#")

    def name(*parts):
        tail = "".join(f":{quote(str(p), safe='')}" for p in parts)
        return rdflib.URIRef(f"{TERM}x:{quote(r.instance, safe='')}{tail}")

    def val(v):
        if isinstance(v, str):
            return lit(v)
        if isinstance(v, bool):
            return lit("true" if v else "false", datatype=x.boolean)
        if isinstance(v, int):
            return lit(str(v), datatype=x.integer)
        if isinstance(v, float):
            return lit(repr(v), datatype=x.double)
        canon = json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        return lit(canon, datatype=rdflib.URIRef(RDF_JSON))

    out = set()
    p = name()
    out |= {
        (p, rdflib.RDF.type, t("Product")),
        (p, t("instance"), val(r.instance)),
        (p, t("stateVersion"), val(r.version)),
        (p, t("digest"), val(r.digest)),
        (p, t("entry"), val(r.entry)),
        (p, t("stage"), val(r.stage)),
        (p, t("recordsInState"), val(r.held)),
        (p, t("recordsInProduct"), val(len(r.records))),
        (p, t("madeUnder"), val(dict(r.made_under))),
        (p, t("current"), val(dict(r.current))),
    }
    for rid, fields in r.records.items():
        s = name("record", rid)
        out |= {
            (s, rdflib.RDF.type, t("Record")),
            (s, t("id"), val(rid)),
            (s, t("isCurrent"), val(rid not in r.not_current)),
        }
        for f, v in fields.items():
            fn = name("record", rid, "field", f)
            out |= {
                (s, t("field"), fn),
                (fn, rdflib.RDF.type, t("Field")),
                (fn, t("name"), val(f)),
                (fn, t("value"), val(v)),
            }
    return out


def _lexical(triples) -> set:
    """Triples with each literal as (lexical form, datatype), so typed values compare by their text."""
    return {
        tuple((str(n), str(n.datatype)) if isinstance(n, rdflib.Literal) else n for n in tr)
        for tr in triples
    }


def test_R16_two_hundred_hostile_ids_and_values_round_trip_exactly(tmp_path):
    s, instance, _ = exported("crates", tmp_path)
    r = hostile_reading(take(s.session(ANA, instance)))
    assert len(r.records) == 200
    data = turtle.render(r)
    g = rdflib.Graph()
    g.parse(data=data.decode("utf-8"), format="turtle")
    assert not any(isinstance(n, rdflib.BNode) for n in g.all_nodes())
    got, want = _lexical(g), _lexical(expected_triples(r))
    assert got - want == set()
    assert want - got == set()
    assert turtle.render(r) == data


def test_R16_the_turtle_binds_its_own_prefixes_and_no_other(tmp_path):
    _, instance, ex = exported("crates", tmp_path)
    text = (folder(ex, instance) / "product.ttl").read_text()
    head = [line for line in text.splitlines() if line.startswith("@prefix")]
    assert head == [
        "@prefix by: <urn:byoo:surface:> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
    ]
    assert not re.search(r"\bns\d+:", text)


PINNED_TURTLE = "31474c01be86ff72bf35586fadb230e4158319ff80106936c6dd3c369d53ea00"
"""The sha256 of the synthetic pairing's Turtle product after one landing, under the locked rdflib. A change
of rdflib that changes these bytes is TS-F5's revisit trigger for W1: this test names it when it happens."""


def test_R16_the_turtle_bytes_are_pinned_under_the_locked_rdflib(tmp_path):
    got = _run(tmp_path)
    assert hashlib.sha256(got["product.ttl"]).hexdigest() == PINNED_TURTLE


# ---- R-16: the deliverable as the promotion module presents it ----------------------------------------


def test_R16_every_record_of_the_default_deliverable_is_stated_current(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    st, _, _ = read_now(s, instance)
    assert parsed(ex, instance)["currency"] == {n: (True, None) for n in st.records}
    assert "not current" not in (folder(ex, instance) / "product.md").read_text()


def test_R16_a_stale_record_is_shown_not_current_with_its_reason(tmp_path):
    why = "its ground changed after it: c1"
    s, instance, ex = exported("crates", tmp_path, deliverable=presenting(stale={"c2": why}))
    st, _, _ = read_now(s, instance)
    got = parsed(ex, instance)
    assert got["records"] == st.records  # nothing withheld that it was not told to withhold
    assert got["currency"]["c2"] == (False, why)
    assert got["currency"]["c1"] == (True, None)
    sections = dict(_record_sections((folder(ex, instance) / "product.md").read_text()))
    assert f"not current: {json.dumps(why)}" in sections["c2"]
    assert "not current" not in sections["c1"]


def test_R16_a_deliverable_read_at_another_version_is_read_again(tmp_path):
    calls = []

    def once_elsewhere(v):
        calls.append(v)
        return "elsewhere" if len(calls) == 1 else v

    _s, instance, ex = exported("crates", tmp_path, deliverable=presenting(version=once_elsewhere))
    assert isinstance(ex.outcome(instance), Built) and len(calls) == 2


def test_R16_a_deliverable_always_at_another_version_leaves_the_product_not_current(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    ex.deliverable = presenting(version=lambda v: "elsewhere")
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and "elsewhere" in out.reason
    assert manifest(ex, instance)["version"] != read_now(s, instance)[0].version


def test_R16_a_deliverable_that_answers_a_surface_error_leaves_the_product_not_current(tmp_path):
    from byoo_surface.layer.refusals import SurfaceError

    s, instance, ex = exported("crates", tmp_path)
    ex.deliverable = lambda session: SurfaceError("surface:no-past", "no past", "here", "a past")
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and "surface:no-past" in out.reason


def test_R16_a_read_torn_between_two_versions_is_read_again_then_refused(tmp_path, monkeypatch):
    from byoo_surface.export import reading as reading_module
    from byoo_surface.export.reading import RETRIES, ExportFault

    s, instance, _ = exported("crates", tmp_path)
    real = reading_module.ops.trajectory
    torn = {"n": 1}

    def moved(session):
        got = real(session)
        if torn["n"] > 0:
            torn["n"] -= 1
            return ops.TrajectoryRead("moved", got.entries, got.process_records)
        return got

    monkeypatch.setattr(reading_module.ops, "trajectory", moved)
    assert take(s.session(ANA, instance)).version == read_now(s, instance)[0].version
    torn["n"] = RETRIES
    with pytest.raises(ExportFault):
        take(s.session(ANA, instance))


# ---- R-16: whole under faults, and the folders kept -----------------------------------------------------


def _complete(path: Path) -> dict:
    """The manifest of the product folder `path`, after checking every output's sha256 against it."""
    got = json.loads((path / "manifest.json").read_text())
    for o in got["outputs"]:
        assert hashlib.sha256((path / o["name"]).read_bytes()).hexdigest() == o["sha256"]
    return got


def test_R16_a_fault_on_the_manifest_write_leaves_the_previous_product(tmp_path, monkeypatch):
    s, instance, ex = exported("crates", tmp_path)
    before = files(folder(ex, instance))
    real = build._write

    def no_manifest(path, data):
        if path.name == "manifest.json":
            raise OSError("manifest write failed, injected")
        return real(path, data)

    monkeypatch.setattr(build, "_write", no_manifest)
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    assert files(folder(ex, instance)) == before
    assert isinstance(ex.outcome(instance), NotCurrent)


def test_R16_a_fault_in_the_pointer_swap_leaves_the_previous_product(tmp_path, monkeypatch):
    s, instance, ex = exported("crates", tmp_path)
    where = folder(ex, instance)
    before = files(where)

    def no_swap(a, b):
        raise OSError("rename failed, injected")

    monkeypatch.setattr(build, "_swap", no_swap)
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    assert folder(ex, instance) == where
    assert files(where) == before
    _complete(where)
    assert isinstance(ex.outcome(instance), NotCurrent)
    assert [p.name for p in ex.home(instance).iterdir() if p.name.startswith(".current")] == []


def test_R16_the_current_and_the_previous_build_are_kept_and_no_other(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    builds = ex.home(instance) / "builds"
    assert len(list(builds.iterdir())) == 1
    previous = folder(ex, instance)
    for n in range(4):
        land(s, instance, ANA, "pack", {}, {"name": f"k{n}", "crate": crate()})
        now = folder(ex, instance)
        assert sorted(builds.iterdir()) == sorted({now, previous})
        _complete(previous)
        previous = now


def test_R16_the_manifest_names_the_builder_and_its_version(tmp_path):
    from importlib import metadata

    _, instance, ex = exported("crates", tmp_path)
    version = metadata.version("byoo-surface")
    assert manifest(ex, instance)["builder"] == f"byoo-surface {version} layout 1"


def test_R16_a_rebuild_inside_a_build_fails_fast_and_names_itself(tmp_path):
    _s, instance, ex = exported("crates", tmp_path)

    def again(session):
        ex.build(instance)  # a build asked for while this exporter is building, in the same thread
        return presenting()(session)

    ex.deliverable = again
    out = ex.build(instance)
    assert isinstance(out, NotCurrent) and "Reentered" in out.reason


# ---- R-16: two exporters on one root ------------------------------------------------------------------


def test_R16_two_exporters_on_one_root_keep_current_whole_and_never_move_it_back(tmp_path):
    s, instance, a = exported("crates", tmp_path)
    b = Exporter(s, ANA, tmp_path)
    seen = []
    for n in range(4):
        land(s, instance, ANA, "pack", {}, {"name": f"t{n}", "crate": crate()})
        for ex in (b, a) if n % 2 else (a, b):
            assert isinstance(ex.build(instance), Built)
            got = _complete(folder(a, instance))
            assert folder(a, instance) == folder(b, instance)
            seen.append(got["landings"])
    assert seen == sorted(seen)
    old = take(s.session(ANA, instance))
    land(s, instance, ANA, "pack", {}, {"name": "late", "crate": crate()})
    assert isinstance(b.build(instance), Built)
    newer = folder(b, instance)
    out = a.put(old)
    assert isinstance(out, build.Superseded)
    assert folder(a, instance) == newer
    assert _complete(newer)["version"] == read_now(s, instance)[0].version
    assert sorted((a.home(instance) / "builds").iterdir()) == sorted(
        {newer, *[p for p in (a.home(instance) / "builds").iterdir() if p != newer]}
    )
    assert len(list((a.home(instance) / "builds").iterdir())) <= 2


RACE = """
import fcntl, hashlib, json, sys
from pathlib import Path
sys.path.insert(0, sys.argv[2])
sys.path.append(str(Path(sys.argv[2]).parent))  # tests/, for `support`
import test_export as te
from surface_kit import ANA, crate
root, rounds = Path(sys.argv[1]), int(sys.argv[3])
s, instance, ex = te.exported("crates", root)
seen = []
for n in range(rounds):
    te.land(s, instance, ANA, "pack", {}, {"name": f"r{n}", "crate": crate()})
    home = ex.home(instance)
    with open(home / ".lock", "a") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        got = te._complete((home / "current").resolve())
        fcntl.flock(held, fcntl.LOCK_UN)
    seen.append(got["landings"])
print(json.dumps(seen))
"""


def test_R16_two_processes_on_one_root_keep_current_whole_and_never_move_it_back(tmp_path):
    rounds = "200" if os.environ.get("BYOO_FULL") == "1" else "12"
    here = str(ROOT / "tests" / "surface")
    runs = [
        subprocess.Popen(
            [sys.executable, "-c", RACE, str(tmp_path), here, rounds],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env={**os.environ, "PYTHONHASHSEED": seed},
        )
        for seed in ("1", "2")
    ]
    for run in runs:
        out, err = run.communicate(timeout=60)
        assert run.returncode == 0, err
        seen = json.loads(out.strip().splitlines()[-1])
        assert seen == sorted(seen)
    (home,) = [p for p in tmp_path.iterdir() if p.is_dir()]
    got = _complete((home / "current").resolve())
    assert got["landings"] == int(rounds) + 1
    assert len(list((home / "builds").iterdir())) <= 2


# ---- R-16: hostile names in the Markdown --------------------------------------------------------------


def test_R16_hostile_names_do_not_break_the_markdown(tmp_path):
    from byoo.step import Finding, TrajectoryEntry

    s, instance, _ = exported("crates", tmp_path)
    r = take(s.session(ANA, instance))
    bad = (
        "a`b\n### 9. `x`\n## Records\r\n<b>\u2028### 8. u\u2029### 7. v\x85### 6. w"
        " [x](https://evil.example) ![i](u)"
    )
    hostile_r = Reading(
        **{
            **r.__dict__,
            "entries": (TrajectoryEntry(bad, bad, bad, bad, bad, (), ()),),
            "process": (),
            "findings": (ops.Reported(Finding(bad, bad, bad, bad, bad, bad), True, bad),),
            "records": {bad: {bad: bad, "status": bad}},
            "not_current": {bad: bad},
        }
    )
    md = markdown.render(hostile_r).decode()
    lines = md.splitlines()
    assert [x for x in lines if x.startswith("#")] == [
        lines[0],
        "## Records",
        f"#### {markdown.shown(bad)}",
        "## Findings",
        f"### Tier {markdown.shown(bad)}",
        "## Landings",
        f"### 1. {markdown.shown(bad)}",
    ]
    assert "`" not in md.replace("`" + r.version + "`", "").replace("`" + r.digest + "`", "")
    assert "<b>" not in md
    assert "](" not in md and "![" not in md  # no live link, no image
    assert json.loads(markdown.shown(bad)) == bad
    assert json.loads(markdown.shown([bad, {bad: [bad]}])) == [bad, {bad: [bad]}]


def test_R16_a_build_waits_for_the_lock_another_builder_holds(tmp_path):
    import fcntl
    import threading
    import time

    s, instance, ex = exported("crates", tmp_path)
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    before = folder(ex, instance)
    results = []
    with open(ex.home(instance) / ".lock", "a") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        worker = threading.Thread(target=lambda: results.append(ex.build(instance)))
        worker.start()
        time.sleep(0.3)
        assert results == [] and folder(ex, instance) == before  # waiting on the other builder
        fcntl.flock(held, fcntl.LOCK_UN)
    worker.join(10)
    assert isinstance(results[0], Built) and folder(ex, instance) != before


def test_R16_clean_up_runs_under_the_lock_so_a_second_builder_s_folder_survives(
    tmp_path, monkeypatch
):
    import fcntl

    s, instance, a = exported("crates", tmp_path)
    b = Exporter(s, ANA, tmp_path)
    for n in range(2):  # two folders kept, so the next build removes one
        land(s, instance, ANA, "pack", {}, {"name": f"u{n}", "crate": crate()})
    real = build.shutil.rmtree
    held = []

    def second_builder_tries(path, *args, **kwargs):
        with open(a.home(instance) / ".lock", "a") as probe:
            try:
                fcntl.flock(probe, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                held.append(True)  # the first builder still holds the lock while it cleans up
            else:
                fcntl.flock(probe, fcntl.LOCK_UN)
                held.append(False)
                monkeypatch.setattr(build.shutil, "rmtree", real)
                b.build(instance)  # the second builder builds in the gap
        return real(path, *args, **kwargs)

    monkeypatch.setattr(build.shutil, "rmtree", second_builder_tries)
    land(s, instance, ANA, "pack", {}, {"name": "u9", "crate": crate()})
    monkeypatch.setattr(build.shutil, "rmtree", real)
    assert held and all(held)
    got = _complete(folder(a, instance))
    assert got["version"] == read_now(s, instance)[0].version


def test_R16_a_stuck_builder_makes_the_wait_end_busy_and_the_landing_stands(tmp_path):
    import fcntl
    import time

    s, instance, ex = exported("crates", tmp_path)
    ex.wait = 0.2
    before = folder(ex, instance)
    with open(ex.home(instance) / ".lock", "a") as stuck:
        fcntl.flock(stuck, fcntl.LOCK_EX)
        t0 = time.monotonic()
        landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
        took = time.monotonic() - t0
        fcntl.flock(stuck, fcntl.LOCK_UN)
    assert landed.version == read_now(s, instance)[0].version
    out = ex.outcome(instance)
    assert isinstance(out, build.Busy) and isinstance(out, NotCurrent)
    assert out.version == landed.version and "0.2" in out.reason
    assert took < budgets.seconds(5)
    assert folder(ex, instance) == before
    assert isinstance(ex.build(instance), Built)


def test_R16_the_wait_for_another_builder_is_generous_by_default(tmp_path):
    _, _, ex = exported("crates", tmp_path)
    assert ex.wait is not None and ex.wait >= 60


# ---- R-16 through the layer's after-write hook, over both stores ---------------------------------------


@pytest.mark.parametrize("kind, drive", PATHS)
def test_R16_every_write_path_leaves_the_product_at_the_version_it_wrote(kind, drive, tmp_path):
    s, instance, run = drive(kind, tmp_path)
    ex = Exporter(s, ANA, tmp_path / "products")
    ex.attach(s)
    got = run()
    assert getattr(got, "not_current", None) == (), got
    after = _version(s, instance)
    product = _complete(folder(ex, instance))
    assert product["version"] == after
    assert isinstance(ex.outcome(instance), Built)


def test_R16_the_exporter_wraps_no_store(tmp_path):
    from byoo_surface.stores.git import GitStore

    store = GitStore(tmp_path / "repos")
    s, _, ex = exported("crates", tmp_path / "p", store=store)
    assert s.store is store
    assert s.observers == [ex.observer]


@pytest.mark.parametrize("kind", ("memory", "git"))
def test_R16_the_real_deliverable_shows_stale_interpretations_not_current_with_reasons(
    kind, tmp_path
):
    from byoo_surface.layer import promote
    from byoo_surface.stores.git import GitStore
    from sets_kit import ClaimMarks, started
    from surface_kit import BOT
    from test_staleness import _three_cases

    store = None if kind == "memory" else GitStore(tmp_path / "repos")
    s, instance = started(marks=ClaimMarks(), store=store)
    ex = Exporter(s, ANA, tmp_path / "products", deliverable=promote.deliverable)
    ex.attach(s)
    _three_cases(s, instance)
    assert isinstance(ex.outcome(instance), Built), ex.outcome(instance)
    presented = {p.name: p for p in promote.deliverable(s.session(BOT, instance)).records}
    got = parsed(ex, instance)
    assert got["header"]["stateVersion"] == _version(s, instance)
    for name in ("r1", "r2", "r3"):
        assert got["currency"][name] == (False, presented[name].why)
        assert presented[name].why
    for name in ("c2", "c3", "c4"):
        assert got["currency"][name] == (True, None)
    assert set(got["records"]) == set(presented)  # withheld: only what the deliverable leaves out
    sections = dict(_record_sections((folder(ex, instance) / "product.md").read_text()))
    for name in ("r1", "r2", "r3"):
        assert f"not current: {markdown.shown(presented[name].why)}" in sections[name]


@pytest.mark.parametrize("act", ("admit_outside", "return_to_written"))
def test_R16_an_outside_change_resolved_on_the_git_store_is_exported(act, tmp_path):
    from byoo_surface.stores import outside
    from test_after_write import _outside

    s, instance = _outside("git", tmp_path)
    ex = Exporter(s, ANA, tmp_path / "products")
    ex.attach(s)
    got = getattr(outside, act)(s.session(ANA, instance), "resolved")
    assert isinstance(got, ops.Admitted), got  # not refused: the store is the git store itself
    assert got.not_current == ()
    assert _complete(folder(ex, instance))["version"] == got.version


def test_R16_an_export_that_fails_is_reported_in_the_operation_s_result(tmp_path, monkeypatch):
    s, instance, _ex = exported("crates", tmp_path)

    def no_write(path, data):
        raise OSError("disk full, injected")

    monkeypatch.setattr(build, "_write", no_write)
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    (told,) = landed.not_current
    assert told.version == landed.version and told.observer == build.OBSERVER
    assert "disk full, injected" in told.reason
    assert isinstance(told.detail, NotCurrent)


def test_R16_a_superseded_or_busy_build_is_reported_in_the_result(tmp_path):
    import fcntl

    s, instance, ex = exported("crates", tmp_path)
    ex.wait = 0.1
    with open(ex.home(instance) / ".lock", "a") as stuck:
        fcntl.flock(stuck, fcntl.LOCK_EX)
        landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
        fcntl.flock(stuck, fcntl.LOCK_UN)
    (told,) = landed.not_current
    assert isinstance(told.detail, build.Busy) and told.version == landed.version


def test_R16_the_observer_reads_the_version_it_is_handed(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    assert ex.observer(s.session(ANA, instance), landed.version) is None
    assert manifest(ex, instance)["version"] == landed.version
    told = ex.observer(s.session(ANA, instance), "a-version-never-written")
    assert told is not None and "a-version-never-written" in told.reason


def test_R16_two_surfaces_over_one_git_store_and_one_root_keep_current_whole(tmp_path):
    from byoo_surface.stores.git import GitStore

    a, instance, ea = exported("crates", tmp_path / "p", store=GitStore(tmp_path / "repos"))
    b = Surface(
        Registry([kit.kind_installed("crates")]),
        GitStore(tmp_path / "repos"),
        kit.Bindings(kit.bindings_for("crates", instance)),
        clock=kit.clock,
    )
    eb = Exporter(b, ANA, tmp_path / "p")
    eb.attach(b)
    seen = []
    for n in range(4):
        s = (a, b)[n % 2]
        landed = land(s, instance, ANA, "pack", {}, {"name": f"g{n}", "crate": crate()})
        assert landed.not_current == ()
        got = _complete(folder(ea, instance))
        assert got["version"] == landed.version
        seen.append(got["landings"])
    assert seen == sorted(seen)
    old = take(a.session(ANA, instance))
    land(b, instance, ANA, "pack", {}, {"name": "late", "crate": crate()})
    assert isinstance(ea.put(old), build.Superseded)
    assert _complete(folder(ea, instance))["version"] == _version(b, instance)


def test_R16_a_superseded_build_is_reported_not_current_by_the_observer(tmp_path, monkeypatch):
    s, instance, ex = exported("crates", tmp_path)
    old = take(s.session(ANA, instance))
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    monkeypatch.setattr(build, "take", lambda session, deliverable: old)
    told = ex.observer(s.session(ANA, instance), landed.version)
    assert told is not None and isinstance(told.detail, build.Superseded)
    assert told.observer == build.OBSERVER and landed.version in told.reason
    assert manifest(ex, instance)["version"] == landed.version


def test_R16_an_observer_call_during_a_build_answers_reentered_under_its_own_name(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    inner = []

    def asks_again(session):
        inner.append(ex.observer(session, read_now(s, instance)[0].version))
        return presenting()(session)

    ex.deliverable = asks_again
    assert isinstance(ex.build(instance), Built)
    (told,) = inner
    assert told.observer == build.OBSERVER and "Reentered" in told.reason
    assert isinstance(told.detail, build.Reentered)


def test_R16_the_observer_builds_with_the_session_it_is_handed(tmp_path):
    from byoo_surface.layer.identity import Claim

    s, instance, _ = exported("crates", tmp_path / "a")
    unbound = Exporter(s, Claim(kit.ISSUER, "nobody-bound"), tmp_path / "b")
    unbound.attach(s)
    landed = land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    assert landed.not_current == ()
    assert isinstance(unbound.outcome(instance), Built)
    assert _complete(folder(unbound, instance))["version"] == landed.version


def test_R16_a_busy_exporter_lock_ends_the_wait_busy(tmp_path):
    import threading

    s, instance, ex = exported("crates", tmp_path)
    ex.wait = 0.05
    taken, release = threading.Event(), threading.Event()

    def hold():
        with ex._lock:
            taken.set()
            release.wait(10)

    holder = threading.Thread(target=hold)
    holder.start()
    taken.wait(5)
    results = []
    worker = threading.Thread(
        target=lambda: results.append(
            land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
        )
    )
    worker.start()
    worker.join(5)
    release.set()
    holder.join(5)
    assert results, "the landing waited for ever on the exporter's lock"
    (told,) = results[0].not_current
    assert isinstance(told.detail, build.Busy) and told.version == results[0].version


def test_R16_a_never_written_version_is_kept_as_the_outcome(tmp_path):
    s, instance, ex = exported("crates", tmp_path)
    ex.observer(s.session(ANA, instance), "a-version-never-written")
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and out.version == "a-version-never-written"
