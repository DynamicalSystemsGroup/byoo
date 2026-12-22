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
from datetime import timedelta
from pathlib import Path

import pytest
import rdflib
import surface_kit as kit
from byoo_surface.export import build, markdown, turtle
from byoo_surface.export.build import Built, Exporter, NotCurrent, Watched
from byoo_surface.export.reading import Reading, take
from byoo_surface.layer import operations as ops
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Surface
from surface_kit import ANA, ROOT, SEED, T0, crate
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


def exported(kind: str, root: Path, *, deliverable=None, ticking: bool = False):
    """A surface with pairing `kind`, its store watched by an exporter writing under `root`, and one
    instance started from its seed by `ana`."""
    instance = f"{kind}-1"
    watched = Watched(MemoryStore())
    s = Surface(
        Registry([kit.kind_installed(kind)]),
        watched,
        kit.Bindings(kit.bindings_for(kind, instance)),
        clock=Ticking() if ticking else kit.clock,
    )
    kw = {} if deliverable is None else {"deliverable": deliverable}
    ex = Exporter(s, ANA, root, **kw)
    watched.subscribe(ex.after_landing)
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
    for r in g.subjects(rdflib.RDF.type, t("Record")):
        fields = {}
        for f in g.objects(r, t("field")):
            fields[one(g, f, t("name"))] = one(g, f, t("value"))
        records[one(g, r, t("id"))] = fields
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
        words = {"rule": soft[0].id, "record": soft[0].record, "words": "seen, and fine for now"}
        land(s, instance, ANA, action, {name: words}, {"record": soft[0].record})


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
        assert f"`{entry.action}`" in block.splitlines()[0]
        assert f"- actor: {json.dumps(entry.actor)}" in block
        assert f"- role: {json.dumps(entry.role)}" in block
        assert f"- time: {json.dumps(entry.at)}" in block
        mine, rest = rest[: len(entry.attachments)], rest[len(entry.attachments) :]
        for r in mine:  # the justification or signature itself, as it landed
            content = json.dumps(r.content, sort_keys=True, ensure_ascii=False)
            assert f"{json.dumps(r.name)}" in block and f": {content}" in block
            assert ("attesting over" in block) or not r.attests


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

    def broken(session, records):
        raise RuntimeError("the deliverable broke")

    monkeypatch.setattr(ex, "deliverable", broken)
    land(s, instance, ANA, "pack", {}, {"name": "c3", "crate": crate()})
    out = ex.outcome(instance)
    assert isinstance(out, NotCurrent) and "the deliverable broke" in out.reason


# ---- R-16: the deliverable -----------------------------------------------------------------------------


def withhold_uncoloured(session, records):
    """A fake deliverable: records marked as working material (here: a crate with no colour) stay out."""
    return {k: v for k, v in records.items() if "colour" in v}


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
        out |= {(s, rdflib.RDF.type, t("Record")), (s, t("id"), val(rid))}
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


PINNED_TURTLE = "fd2ce435f052ac4b635dc4357283f58317adbd0140da49ac458554831230c5ae"
"""The sha256 of the synthetic pairing's Turtle product after one landing, under the locked rdflib. A change
of rdflib that changes these bytes is TS-F5's revisit trigger for W1: this test names it when it happens."""


def test_R16_the_turtle_bytes_are_pinned_under_the_locked_rdflib(tmp_path):
    got = _run(tmp_path)
    assert hashlib.sha256(got["product.ttl"]).hexdigest() == PINNED_TURTLE
