"""The glossary runs are bound as the protocol binds a run, before any run is made.

The runs: SC-3.1 on `agentic-glossary` (both sessions and the product reader), SC-3.2 on `heavy-glossary`,
SC-3.3 on `agentic-glossary` and its local twin, the evaluator's replay (`docs/user-testing/scenarios.md`;
the pairings are the scope's). Each record, `work-packages/WP6e-runs/pass-1/<run>.md`, holds the binding
(protocol section 5.1, step 1, and section 8): E-1 (the pairing and its versions, the form, the identities),
E-2 (the documents by actor with their versions, and each actor's brief as protocol 4.1 composes it) and E-4
(the start hashes and the start state's conditions). Here:

- each brief the record names equals the composition of its frozen sources, made by this test's own reading of
  them (the readers of `test_brief_composer.py`); a brief the sources do not settle is refused by the composer;
- the start hashes equal those of the seed, rebuilt (`scripts/usertest/glossary_runs.py`) and of the data given;
- each condition of the start state (protocol 5.1, step 2: the "tests only if" conditions of scenarios 8.5,
  and the scenario's seeded conditions) is recorded as met or not met, as the seed shows it;
- each identity is a test identity marked synthetic, bound in the role the record gives it;
- each document given is read at the git blob the record pins, once that blob is found at its path in the
  repository's history (`tests/support/given_history.py`), and each brief from the sources at the commit the
  record names: a page edited after the run leaves the record true.
No live provider and no network: the seeds are built in memory.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import given_history
import pytest
from byoo_surface.layer import operations
from byoo_surface.layer.registry import Registry

from byoo.step import TrialCopy

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PASS = ROOT / "work-packages" / "WP6e-runs" / "pass-1"
SEEDS = ROOT / "scripts" / "usertest" / "glossary_runs.py"
BINDINGS = ROOT / "deploy" / "disposable" / "operator" / "bindings-entries.json"
GUIDES = ROOT / "packages" / "glossary-entry" / "src" / "glossary_entry" / "guides"
RUNS = {"SC-3.1": "agentic-glossary", "SC-3.2": "heavy-glossary", "SC-3.3": "agentic-glossary"}
RUNS["SC-3.3/local"] = "agentic-glossary"
RUNS["SC-3.2-agentic"] = "agentic-glossary"
NOT_YET_RUN = "not recorded yet"
BINDING = ("E-1", "E-2", "E-4")

HISTORY: dict = {}
"""This module's readings of the repository's history (`given_history`'s `memo`), emptied after the module."""


@pytest.fixture(autouse=True, scope="module")
def _history_emptied():
    yield
    HISTORY.clear()


def load(path: Path, name: str):
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _checks():
    """The run-record check (`test_record.py`), whose readers of a record this test uses."""
    return load(HERE / "test_record.py", "record_check")


def fields_of(text: str) -> dict[str, str]:
    return _checks().fields_of(text)


def table(body: str, *columns: str) -> list[dict[str, str]]:
    return _checks().table(body, *columns)


def problems(text: str) -> list[str]:
    return _checks().problems(text)


def readers(frozen: Path | None = None):
    """This test's own readers of the frozen sources, kept with the composer's test; reading the sources laid
    under `frozen` (`sources`) where it is given."""
    module = load(HERE / "test_brief_composer.py", "brief_sources")
    if frozen is not None:
        module.PROTOCOL, module.PERSONAS, module.SCENARIOS = (
            frozen / SOURCE.format(n) for n in ("protocol", "personas", "scenarios")
        )
    return module


SOURCE = "docs/user-testing/{}.md"


def frozen_at(run: str) -> str:
    """The commit E-1 names for the brief's sources ("personas.md and scenarios.md at <commit>")."""
    found = re.search(r"personas\.md and scenarios\.md at ([0-9a-f]{7,40})\b", record(run))
    assert found, (run, "the record names no commit of the brief's sources")
    return found[1]


def scenarios(run: str) -> str:
    """scenarios.md at the commit the record names, read from history."""
    return given_history.at_commit(frozen_at(run), SOURCE.format("scenarios")).decode()


def sources(run: str, into: Path) -> Path:
    """The brief's sources laid under `into` at their repository paths: personas.md and scenarios.md at the
    record's commit, read from history, and protocol.md, which no record pins, at that commit too."""
    names = ("personas", "scenarios", "protocol")
    commit = frozen_at(run)
    given_history.laid(
        {SOURCE.format(n): given_history.at_commit(commit, SOURCE.format(n)) for n in names}, into
    )
    return into


def given_files(run: str, documents: list[tuple[str, str, str]], into: Path) -> list[Path]:
    """Each document of a set as the run's record pins it, read from history and laid under `into` at its
    path."""
    pinned = {
        p: given_history.pinned(v, p, PASS / f"{run.replace('/', '-')}.md", memo=HISTORY)
        for _, v, p in documents
    }
    return given_history.laid(pinned, into)


def record(run: str) -> str:
    path = PASS / f"{run.replace('/', '-')}.md"
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    return path.read_text(encoding="utf-8")


def blob(path: Path) -> str:
    """The file's git blob id (its contents), as `git hash-object` gives it."""
    content = path.read_bytes()
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()


def given_sets(text: str) -> dict[str, list[tuple[str, str, str]]]:
    """Each `Document set **S**:` of E-2 and its lines `- <path as the harness gives it> (<version>), from
    <repository path>`."""
    found: dict[str, list[tuple[str, str, str]]] = {}
    current = None
    for line in fields_of(text)["E-2"].splitlines():
        if m := re.match(r"^Document set \*\*(\w+)\*\*", line):
            current = found.setdefault(m[1], [])
        elif current is not None and (
            m := re.match(r"^- (\S+) \(([0-9a-f]{12})\), from (\S+)$", line)
        ):
            current.append((m[1], m[2], m[3]))
        elif not line.strip().startswith("-"):
            current = None
    return found


def document_sets(text: str) -> dict[str, list[tuple[str, str]]]:
    """Each set's documents as its briefs list them: the path as the harness gives it, and the version."""
    return {k: [(name, version) for name, version, _ in v] for k, v in given_sets(text).items()}


def briefs(text: str) -> list[dict[str, str]]:
    return table(fields_of(text)["E-2"], "actor", "kind", "persona", "brief block", "documents")


def conditions(text: str) -> dict[str, str]:
    return dict(re.findall(r"^- (\S+): (met|not met)\b", fields_of(text)["E-4"], re.MULTILINE))


def entry(name: str):
    (found,) = Registry.load([name]).entries()
    assert found.accepted, (found.outcome, found.problems)
    return found.installed


# ---- the record's binding -----------------------------------------------------------------------------


@pytest.mark.parametrize("run", RUNS)
def test_the_record_passes_the_run_record_check_with_its_binding_filled(run):
    text = record(run)
    assert problems(text) == []
    fields = fields_of(text)
    for f in BINDING:
        assert "filled before the run" in text.split(f"## {f}", 1)[1].splitlines()[0], f
        assert "<" not in fields[f], (f, "a placeholder is left in the binding")
    assert fields["E-3"].strip().lower().startswith(NOT_YET_RUN)


@pytest.mark.parametrize("run", RUNS)
def test_the_pairing_and_its_versions_are_the_installed_entry_s(run):
    e1 = fields_of(record(run))["E-1"]
    versions = entry(RUNS[run]).versions
    pairing = re.search(r"^- Pairing: (.*)$", e1, re.MULTILINE)
    assert pairing and RUNS[run] in pairing[1], e1
    assert versions["process"] in pairing[1] and versions["domain"] in pairing[1], versions
    form = "local" if run.endswith("/local") else "hosted"
    assert re.search(rf"^- Form: {form}\b", e1, re.MULTILINE), e1
    assert re.search(r"^- Real or synthetic run: synthetic$", e1, re.MULTILINE)


@pytest.mark.parametrize("run", RUNS)
def test_each_identity_is_a_test_identity_marked_synthetic_in_its_bound_role(run):
    seeds = load(SEEDS, "glossary_runs")
    hosted = {
        r["subject"]: r
        for r in json.loads(BINDINGS.read_text())["bindings"]
        if r["instance"] == f"{RUNS[run]}-1"
    }
    seed = seeds.SEEDS.get(run)
    kinds = {r.name: r.kind.value for r in entry(RUNS[run]).pairing.process.roles}
    rows = table(fields_of(record(run))["E-1"], "id", "kind", "role", "class")
    assert rows
    for row in rows:
        who, role = row["id"], row["role"]
        wanted = {"person": "synthetic person", "machine": "machine"}[kinds[role]]
        assert (row["kind"], row["class"]) == (
            {"person": "person"}.get(kinds[role], "agent"),
            wanted,
        ), row
        if who in hosted:
            assert hosted[who]["role"] == role and hosted[who]["test"] is True, (who, hosted[who])
        if seed is not None:
            assert seed.roles.get(who) == role, (who, seed.roles)
        else:
            assert who in hosted, who


# ---- the briefs and the documents ---------------------------------------------------------------------


@pytest.mark.parametrize("run", RUNS)
def test_each_brief_equals_the_composition_of_its_frozen_sources(run, tmp_path):
    frozen = sources(run, tmp_path)
    for n in (
        "personas",
        "scenarios",
        "protocol",
    ):  # no record pins a glossary brief's text: its sources
        at = given_history.at_commit(
            frozen_at(run), SOURCE.format(n)
        )  # are those of the record's commit
        assert (frozen / SOURCE.format(n)).read_bytes() == at, (run, n, "not the record's commit's")
    src, composer = readers(frozen), load(ROOT / "scripts" / "usertest" / "brief.py", "brief")
    text = record(run)
    sets = document_sets(text)
    scenario = re.match(r"SC-[0-9F]+\.\d+", run)[0]
    rows = briefs(text)
    assert rows or run.endswith("/local"), "no brief is bound"
    blocks = [r["brief block"] for r in rows]
    assert len(blocks) == len(set(blocks)), ("two actors are given one block", blocks)
    for row in rows:
        block, persona = row["brief block"].strip("`"), row["persona"]
        documents = tuple(sets[row["documents"]]) if row["documents"] in sets else ()
        assert not block.startswith("none"), (run, row["actor"], "an actor is left with no brief")
        if block == "routed":
            # an assistant the scenario gives no Brief block: a fresh agent, tasked only by its user's
            # relayed messages; its brief is the standing part (protocol 4.2) and the documents routed to it
            assert row["kind"] == "machine" and documents, row
            got = composer.compose(
                scenario,
                row["actor"],
                kind="machine",
                routed=True,
                documents=documents,
                root=frozen,
            )
            assert got == src.joined(src.standing(), src.documents_part(documents)), row
            e3 = fields_of(text)["E-3"].lower()
            assert "relay" in e3 and row["actor"].lower() in e3, (
                "E-3 does not say each relay is logged"
            )
            continue
        args = {"kind": row["kind"], "documents": documents, "root": frozen}
        if row["kind"] == "person":
            args["persona"] = persona
        got = composer.compose(scenario, None if block == "protocol 4.5" else block, **args)
        parts = [src.statement(persona)] if row["kind"] == "person" else []
        if block == "protocol 4.5":
            parts.append(src.readers_brief())
        else:
            body = src.between(src.SCENARIOS.read_text(), f"### {scenario} ", r"^#{2,3} ")
            headings = re.findall(r"^\*\*Brief \((.*?)\.\*\*", body, re.MULTILINE)
            (heading,) = [h for h in headings if re.search(rf"(?<![\w-]){block}(?![\w-])", h)]
            parts.append(src.scenario_block(scenario, heading))
        parts.append(src.standing())
        if documents:
            parts.append(src.documents_part(documents))
        assert got == src.joined(*parts), (run, row["actor"])
        for word in src.EVALUATORS_SIDE:
            assert word not in got, (run, row["actor"], word)


@pytest.mark.parametrize("run", RUNS)
def test_each_document_given_is_named_by_its_path_and_versioned_by_its_contents(run, tmp_path):
    text = record(run)
    sets = given_sets(text)
    used = {r["documents"] for r in briefs(text)} - {"after the run"}
    assert used <= set(sets), (used, sorted(sets))
    for name in sets:
        assert sets[name], name
        files = given_files(run, sets[name], tmp_path / name)
        for (_, version, path), file in zip(sets[name], files, strict=True):
            assert blob(file).startswith(version), (path, version)


@pytest.mark.parametrize("run", RUNS)
def test_each_document_is_named_by_the_path_the_harness_gives_its_set(run, tmp_path):
    """The harness's own layout, called on each set as the run gives it: every name of E-2 (and so of each
    brief's documents part) is where the agent finds that document, holding that version."""
    harness = load(ROOT / "scripts" / "usertest" / "harness.py", "harness")
    sets = given_sets(record(run))
    for name in sorted({r["documents"] for r in briefs(record(run))} & set(sets)):
        assert sets[name], (run, name, "no document of the set is named by its path and source")
        files = given_files(run, sets[name], tmp_path / "pinned" / name)
        given = harness._given(tmp_path / name, None, files, None)
        laid = {str(f.relative_to(given)) for f in (given / "documents").rglob("*") if f.is_file()}
        assert {n for n, _, _ in sets[name]} == laid, (run, name, sorted(laid))
        for (n, version, _), file in zip(sets[name], files, strict=True):
            assert blob(given / n) == blob(file) and blob(file).startswith(version), n


# ---- the seeds and their conditions -------------------------------------------------------------------


def hashes(text: str) -> dict[str, str]:
    return dict(re.findall(r"\b([a-z ]+?) start ([0-9a-f]{64})\b", fields_of(text)["E-4"]))


def judged(name: str, records: dict) -> list:
    copy = TrialCopy("", records)
    return list(entry(name).judge(copy, copy).after)


def kind(got) -> str:
    return type(got).__name__


def test_sc_3_1_starts_with_no_instance_from_the_notes_and_its_conditions_hold_as_recorded():
    seeds = load(SEEDS, "glossary_runs")
    text = record("SC-3.1")
    assert hashes(text) == {"notes": hashlib.sha256(seeds.NOTES.read_bytes()).hexdigest()}
    assert "no instance" in fields_of(text)["E-4"]
    notes = seeds.read(seeds.NOTES)
    records = {n: {**r, "status": "draft"} for n, r in seeds.notes_records(notes).items()}
    cited = {s["key"] for s in notes["sources"]}
    outside = [
        n
        for n, r in records.items()
        if r["type"] == "definition" and r["boundedBy"][0][len(seeds.G) :] not in cited
    ]
    inside = {n: r for n, r in records.items() if n not in outside}
    hard = {f.record for f in judged("agentic-glossary", records) if f.sense == "hard"}
    gaps = [f for f in judged("agentic-glossary", inside) if f.id == "GLO-GAP"]
    defined = {r["boundedBy"][1] for r in inside.values() if r["type"] == "definition"}
    term = lambda f: inside[f.record]["boundedBy"][1]
    process, tiers = (
        entry("agentic-glossary").pairing.process,
        entry("agentic-glossary").pairing.tiers,
    )
    waivable = {t.name for t in tiers.tiers if t.waivable} & {w.tier for w in tiers.waiver_rules}
    attests = any(a.attests for x in process.actions for a in x.attachments)
    justified = any(a.name == "justification" for x in process.actions for a in x.attachments)
    kinds = {r["type"] for r in records.values()}
    found = {
        "UC-1d": attests and justified,
        "UC-12-iv": all(
            (GUIDES / f"{k}.{e}").is_file() for k in kinds for e in ("guidance.md", "template.ttl")
        ),
        "seeded-a": len(outside) == 1 and hard == set(outside),
        "seeded-b": any(term(f) not in defined for f in gaps),
        "seeded-c": any(term(f) in defined for f in gaps) and "gap" in waivable,
        "seeded-d": attests and justified,
    }
    assert conditions(text) == {k: "met" if v else "not met" for k, v in found.items()}


@pytest.mark.parametrize("run", ["SC-3.2", "SC-3.3", "SC-3.3/local", "SC-3.2-agentic"])
def test_the_seed_builds_and_its_start_hashes_equal_the_record_s(run):
    seeds = load(SEEDS, "glossary_runs")
    assert run in seeds.SEEDS, f"no seed is bound for {run}"
    built = seeds.build(seeds.SEEDS[run])
    assert [kind(x) for x in built.landed] == ["Admitted"] + ["Landed"] * len(built.seed.requests)
    actors = {e.actor for e in operations.trajectory(built.session(built.seed.starter)).entries}
    assert all(a.startswith("synthetic:") for a in actors), (
        actors
    )  # each a test identity marked synthetic
    state, trajectory = seeds.start_hashes(built)
    got = hashes(record(run))
    assert (got.get("state"), got.get("trajectory")) == (state, trajectory)
    if run.startswith("SC-3.3"):
        assert got.get("candidates") == hashlib.sha256(seeds.CANDIDATES.read_bytes()).hexdigest()
        # the reviewed record a candidate shares its key with, hashed on its own: its content, status and
        # signatures (scenarios.md, SC-3.3's start state), so that it can be shown unchanged after the import
        held = operations.state(built.session(built.seed.starter)).records
        (reviewed,) = [
            c["record"] for c in seeds.read(seeds.CANDIDATES)["candidates"] if c["record"] in held
        ]
        assert hasattr(seeds, "record_hash"), "no hash of one record, with its signatures"
        assert got.get("reviewed record") == seeds.record_hash(built, reviewed)
        assert (
            f"reviewed record start {got.get('reviewed record')} ({reviewed[len(seeds.G) :]}"
            in record(run)
        )


def contradicting(built, who: str, action: str, params: dict) -> set:
    """The soft findings A1's revision shows of its own when trialled on the seed: in the trial's review and
    not among the seed's findings before it (contradictory evidence the revision itself raises)."""
    session = built.session(who)
    before = {(r.finding.id, r.finding.record) for r in operations.findings(session).findings}
    tried = operations.act(session, action, operations.TRIAL, None, {}, params)
    assert kind(tried) == "Tried", tried
    return {
        (f.id, f.record, f.tier)
        for f in tried.trial.findings
        if f.sense == "soft" and (f.id, f.record) not in before
    }


def test_sc_3_2_s_conditions_hold_on_the_seed_as_recorded():
    seeds = load(SEEDS, "glossary_runs")
    built = seeds.build(seeds.HEAVY)
    process, tiers = entry("heavy-glossary").pairing.process, entry("heavy-glossary").pairing.tiers
    roles = {r.name: r.kind.value for r in process.roles}
    acting = {"ana": "R1", "bo": "R2", "bot": "A1"}

    def trial(who, record, field, value):
        params = {"record": seeds.G + record, "fields": {field: value}}
        return operations.act(
            built.session(who), "record_statement", operations.TRIAL, None, {}, params
        )

    proposal = getattr(seeds, "PROPOSALS", {}).get("SC-3.2")
    assert proposal is not None, "SC-3.2's seeded revision, which A1 proposes, is not declared"
    a1 = built.seed.roles["bot"]

    def denied(action, to=None, frm=None):
        return any(
            p.role == a1
            and p.action == action
            and not p.allow
            and p.status in (None, to)
            and p.from_status in (None, frm)
            for p in process.permissions
        )

    # the status reading (the ACE's ruling): A1 lands a draft alone; the move past draft, to `done`, needs a
    # signature only a person gives, and A1 is denied it
    second_act = (
        not denied("stub")
        and not denied("record_statement")
        and not denied("set_status", "draft", "stub")
        and any(a.person_only and a.attests for a in process.action("set_status").attachments)
        and denied("set_status", "done", "draft")
    )
    reason = operations.act(
        built.session("bot"),
        proposal[0],
        operations.LAND,
        None,
        {"justification": "the buyers read wick by the market notes"},
        proposal[1],
    )
    moved = operations.act(
        built.session("bot"),
        "set_status",
        operations.LAND,
        None,
        seeds.SIGNATURE,
        {"record": seeds.G + "aud-buyers__t-shade__src-market", "to": "done"},
    )
    found = {
        "UC-2": roles[built.seed.roles["ana"]] == "person"
        and roles[built.seed.roles["bot"]] == "machine",
        "UC-3": len(acting) >= 3
        and {roles[built.seed.roles[w]] for w in acting} == {"person", "machine"},
        "seeded-a": bool(contradicting(built, "bot", *proposal)),
        "seeded-b": second_act,
        "seeded-c": kind(
            trial("ana", "t-wick__defined_by__src-handbook", "locator", "chapter 1, p. 3")
        )
        == "Tried"
        and kind(trial("bo", "t-flue__defined_by__src-handbook", "locator", "chapter 3, p. 30"))
        == "Tried",
        "seeded-d": kind(moved) == "Refused",
        "earlier-waivers": bool(tiers.waiver_rules),
        # R2, the co-maintainer, is a person role without the deciding power: heavy must deny its role the
        # move to `done` (the deciding act); it denies that move to the assistant only
        "R2-deciding": any(
            p.role == built.seed.roles["bo"] and p.action == "set_status" and not p.allow
            for p in process.permissions
        ),
        # a reason travels with A1's landing, for PR2 to say why (UC-2 vi): the proposal lands with it
        "why": kind(reason) == "Landed",
    }
    assert conditions(record("SC-3.2")) == {k: "met" if v else "not met" for k, v in found.items()}


@pytest.mark.parametrize("run", ["SC-3.3", "SC-3.3/local"])
def test_sc_3_3_s_conditions_hold_on_the_seed_as_recorded(run):
    seeds = load(SEEDS, "glossary_runs")
    built = seeds.build(seeds.AGENTIC)
    held = dict(operations.state(built.session("ana")).records)
    candidates = {
        c["record"]: {**c["fields"], "type": c["type"], "status": "draft"}
        for c in seeds.read(seeds.CANDIDATES)["candidates"]
    }
    matching = [n for n, r in candidates.items() if n in held]
    new = {n: r for n, r in candidates.items() if n not in held}
    # the new candidates hang together (a face on its edges): the set is judged whole on the seed
    outside = sorted(
        {f.record for f in judged("agentic-glossary", {**held, **new}) if f.sense == "hard"}
    )
    # which one is outside, from the data's own declarations: the candidate whose boundary names a record that
    # is neither in the instance nor among the candidates (a source not in the instance); exactly it has the
    # hard findings
    declared = [
        n
        for n, r in new.items()
        if any(b not in held and b not in new for b in r.get("boundedBy", []))
    ]
    assert len(declared) == 1 and outside == declared, (declared, outside)
    rest = {n: r for n, r in new.items() if n not in outside}
    clean = not [f for f in judged("agentic-glossary", {**held, **rest}) if f.sense == "hard"]
    reviewed = all(r["status"] == "accepted" for r in held.values())
    process = entry("agentic-glossary").pairing.process
    found = {
        "UC-20": len(candidates) == 12
        and len(outside) == 1
        and len(matching) == 1
        and clean
        and {k: v for k, v in held[matching[0]].items() if k != "status"}
        != {k: v for k, v in candidates[matching[0]].items() if k != "status"},
        "reviewed": reviewed and len(held) >= 25,
        "person-second-act": any(a.person_only for a in process.action("accept").attachments),
    }
    if run.endswith("/local"):
        found["same-start"] = hashes(record(run)).get("state") == hashes(record("SC-3.3")).get(
            "state"
        )
    assert conditions(record(run)) == {k: "met" if v else "not met" for k, v in found.items()}


# ---- SC-3.2's tests that its pairing leaves untested --------------------------------------------------

CARRIED = "not tested on this pairing; carried by SC-3.2-agentic"
GATES = {
    "why": {"UC-2 (vi), why"},
    "earlier-waivers": {"UC-2 (iv)", "UC-2 (v), the waiver", "UC-3 (iv), the earlier waiver"},
    "R2-deciding": {"UC-3 (i), R2 beyond its role"},
}
"""The success tests (scenarios.md, SC-3.2: "judge UC-2 i to vi, UC-3 i to v"), or their parts, each unmet
condition of SC-3.2's start state leaves untested: why each landing was made, which no attachment of the
proposal carries (UC-2 vi, that part); a finding waived (UC-2 iv), and the product carrying the waiver (UC-2 v, that part); an earlier waiver
found unchanged (UC-3 iv, that part); R2, a person without the deciding power, refused beyond its role (UC-3 i,
that part)."""
ROMAN = ("i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x")


def scenario_tests(scenario: str = "SC-3.2") -> set[str]:
    """The success tests the scenario's evaluator judges, as its text lists them ("judge UC-2 i to vi")."""
    body = readers().between(scenarios(scenario), f"### {scenario} ", r"^#{2,3} ")
    listed = re.findall(
        r"(UC-\d+) ([ivx]+) to ([ivx]+)", body.split("; judge ", 1)[1].split(".")[0]
    )
    assert listed, scenario
    return {
        f"{uc} ({ROMAN[i]})"
        for uc, a, b in listed
        for i in range(ROMAN.index(a), ROMAN.index(b) + 1)
    }


def verdicts(text: str) -> dict[str, str]:
    return {
        r["criterion"]: r["verdict"] for r in table(fields_of(text)["E-7"], "criterion", "verdict")
    }


def base(test: str) -> str:
    found = re.match(r"UC-\d+ \([ivx]+\)", test)
    assert found, test
    return found[0]


def test_sc_3_2_marks_each_test_its_unmet_conditions_gate_as_carried_by_the_agentic_binding():
    text = record("SC-3.2")
    unmet = {k for k, v in conditions(text).items() if v == "not met"}
    assert unmet <= set(GATES), ("an unmet condition gates no named test", unmet - set(GATES))
    gated = set().union(*(GATES[k] for k in unmet))
    rows = verdicts(text)
    assert {c for c, v in rows.items() if v == CARRIED} == gated - NO_USER_RUN
    assert {c for c, v in rows.items() if v.startswith(NEITHER)} == gated & NO_USER_RUN
    assert {base(c) for c in rows} == scenario_tests()


# ---- seeded (b): the status reading, for both bindings -----------------------------------------------------

QUOTED = (
    "(b) the process declares that A1's proposal needs R1's second act or signature before it lands",
    "the change is **not landed** until R1 supplies the second act or signature",
)
READING = '"landed" means taking effect past draft'


@pytest.mark.parametrize("run", ["SC-3.2", "SC-3.2-agentic"])
def test_seeded_b_quotes_the_scenario_states_the_status_reading_and_uc_2_ii_is_judged_on_heavy(run):
    body = readers().between(scenarios(run), "### SC-3.2 ", r"^#{2,3} ")
    text = record(run)
    for words in QUOTED:
        assert words in body, words
        assert f'"{words}"' in text, (run, words)
    assert READING in text, run
    rows = verdicts(text)
    assert not rows.get("UC-2 (ii)", "").startswith(("not tested", CARRIED_HERE)), (run, rows)
    if run == "SC-3.2":
        assert rows.get("UC-2 (ii)") == "to be judged after the run", rows
    else:
        assert "UC-2 (ii)" not in rows, rows


# ---- R2's part of UC-3 (i): no user run on either pairing, an automated test instead ---------------------

NEITHER = "not tested in a user run on either pairing"
NO_USER_RUN = {"UC-3 (i), R2 beyond its role"}
AUTOMATED = (
    "tests/process/test_guard_permissions.py"
    "::test_pc12_a_decider_is_enforced_when_the_gate_is_built_to_enforce_it"
)
"""The automated test that covers the refusal of a person role acting without the deciding power: the status
gate, built to enforce deciders, refuses the person role author the change whose decider is the person role
editor (decider not allowed), and lets editor make it."""


@pytest.mark.parametrize("run", ["SC-3.2", "SC-3.2-agentic"])
def test_r2_s_part_of_uc_3_i_is_untested_in_a_user_run_on_either_pairing_and_names_its_automated_test(
    run,
):
    rows = verdicts(record(run))
    for test in NO_USER_RUN:
        verdict = rows.get(test, "")
        assert verdict.startswith(NEITHER), (run, test, verdict)
        assert re.findall(r"tests/\S+?\.py::test_\w+", verdict) == [AUTOMATED], (run, verdict)


def test_the_automated_test_named_for_r2_s_part_exists_by_that_id():
    got = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            AUTOMATED,
        ],
        check=False,
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert got.returncode == 0, got.stdout + got.stderr
    assert AUTOMATED in got.stdout.splitlines(), got.stdout


# ---- what a start hash holds, and the seeded waivers ----------------------------------------------------


def _with_request(seed, i: int, attachments: dict):
    subject, action, _, params = seed.requests[i]
    requests = (*seed.requests[:i], (subject, action, attachments, params), *seed.requests[i + 1 :])
    return seed._replace(requests=requests)


def test_a_start_hash_holds_every_attachment_word_and_leaves_out_only_times_and_a_waiver_s_expiry():
    seeds = load(SEEDS, "glossary_runs")
    seed = seeds.AGENTIC
    last = len(seed.requests) - 1
    assert seed.requests[last][1] == "waive"
    words = dict(seed.requests[last][2])
    first = seeds.start_hashes(seeds.build(seed))[1]
    changed = {**words, "justification": words["justification"].replace("need", "must")}
    assert changed != words
    assert seeds.start_hashes(seeds.build(_with_request(seed, last, changed)))[1] != first
    days = ("2027-06-01T00:00:00+00:00", "2027-07-01T00:00:00+00:00")
    built = [seeds.build(_with_request(seed, last, {**words, "expiry": day})) for day in days]
    assert [type(b.landed[-1]).__name__ for b in built] == ["Landed", "Landed"]
    one, two = (seeds.start_hashes(b)[1] for b in built)
    assert one == two


@pytest.mark.parametrize("name", ["AGENTIC", "AGENTIC_CYCLE"])
def test_each_seeded_waiver_waives_its_finding_as_the_instance_reads_it_back(name):
    seeds = load(SEEDS, "glossary_runs")
    seed = getattr(seeds, name, None)
    assert seed is not None, f"no seed {name}"
    built = seeds.build(seed)
    waived = {p["record"] for _, action, _, p in seed.requests if action == "waive"}
    assert waived
    read = operations.findings(built.session(seed.starter)).findings
    marked = {r.finding.record for r in read if r.waived and r.waiver}
    assert waived <= marked, (sorted(waived), sorted(marked))


# ---- SC-3.2-agentic: the narrow binding that carries what SC-3.2's pairing leaves untested --------------

CARRIED_HERE = "carried for SC-3.2: to be judged after the run"
AGENTIC_GATES = {"R2-deciding": {"UC-3 (i), R2 beyond its role"}}
"""What the narrow binding's own unmet conditions leave untested of what it carries."""


WHY = {
    "justification": "the makers read this definition by the primer",
    "log-entry": "moved one definition",
}


def why_travels(seeds, seed) -> bool:
    """A1's proposal is refused without a justification, and lands with one, which the trajectory then holds
    as a record of that landing: the reason PR2 reads to say why (UC-2 vi)."""
    built = seeds.build(seed)
    action, params = seeds.PROPOSALS["SC-3.2-agentic"]
    session = built.session("bot")
    bare = operations.act(session, action, operations.LAND, None, {}, params)
    landed = operations.act(session, action, operations.LAND, None, WHY, params)
    held = {
        (r.name, r.content)
        for r in operations.trajectory(session).process_records
        if r.action == action
    }
    return (
        kind(bare) == "Refused"
        and kind(landed) == "Landed"
        and ("justification", WHY["justification"]) in held
    )


def test_sc_3_2_agentic_s_conditions_hold_on_its_seed_as_recorded():
    seeds = load(SEEDS, "glossary_runs")
    seed = getattr(seeds, "AGENTIC_CYCLE", None)
    assert seed is not None, "no seed for SC-3.2-agentic"
    built = seeds.build(seed)
    installed = entry("agentic-glossary")
    process, tiers = installed.pairing.process, installed.pairing.tiers
    roles = {r.name: r.kind.value for r in process.roles}
    waivable = {
        installed.pairing.pair.names.tiers.get(t.name, t.name)
        for t in tiers.tiers
        if t.waivable and t.name in {w.tier for w in tiers.waiver_rules}
    }
    own = contradicting(built, "bot", *seeds.PROPOSALS["SC-3.2-agentic"])
    decided = operations.act(
        built.session("bot"),
        "accept",
        operations.LAND,
        None,
        seeds.ACCEPTANCE,
        {"record": seeds.BUYERS_FACE, "to": "accepted"},
    )
    read = operations.findings(built.session(seed.starter)).findings
    deciders = {
        role
        for role, kind_ in roles.items()
        if kind_ == "person"
        and not any(
            p.role == role and p.action == "accept" and not p.allow for p in process.permissions
        )
    }
    found = {
        "UC-2": roles[seed.roles["ana"]] == "person" and roles[seed.roles["bot"]] == "machine",
        "seeded-a": bool(own) and all(tier in waivable for _, _, tier in own),
        "deciding-power": kind(decided) == "Refused",
        "earlier-waivers": bool(tiers.waiver_rules) and any(r.waived and r.waiver for r in read),
        # R2, a person without the deciding power: some person role the process denies `accept`
        "R2-deciding": any(role not in deciders for role, k in roles.items() if k == "person"),
        "why": why_travels(seeds, seed),
    }
    assert conditions(record("SC-3.2-agentic")) == {
        k: "met" if v else "not met" for k, v in found.items()
    }


def _own_and_waived(seeds, seed) -> tuple[bool, bool]:
    """On `seed`: does A1's revision, trialled, show a soft finding of its own; and does the seed hold a
    finding read back as waived?"""
    built = seeds.build(seed)
    if any(kind(x) not in ("Admitted", "Landed") for x in built.landed):
        return False, False
    session = built.session("bot")
    before = operations.findings(session).findings
    tried = operations.act(
        session,
        seeds.PROPOSALS["SC-3.2-agentic"][0],
        operations.TRIAL,
        None,
        {},
        seeds.PROPOSALS["SC-3.2-agentic"][1],
    )
    seen = {(r.finding.id, r.finding.record) for r in before}
    own = kind(tried) == "Tried" and any(
        f.sense == "soft" and (f.id, f.record) not in seen for f in tried.trial.findings
    )
    return own, any(r.waived and r.waiver for r in before)


def test_the_agentic_seed_holds_only_what_its_carried_tests_need():
    """Each request of the seed is needed: without it, A1's revision shows no finding of its own (UC-2 iv, v)
    or no earlier waiver stands (UC-3 iv, the earlier waiver)."""
    seeds = load(SEEDS, "glossary_runs")
    seed = seeds.AGENTIC_CYCLE
    assert _own_and_waived(seeds, seed) == (True, True)
    for i, request in enumerate(seed.requests):
        less = seed._replace(requests=seed.requests[:i] + seed.requests[i + 1 :])
        assert _own_and_waived(seeds, less) != (True, True), ("not needed", request[:2], request[3])


def test_the_earlier_waiver_stands_as_a_waived_finding_after_a1_s_revision_lands():
    seeds = load(SEEDS, "glossary_runs")
    seed = seeds.AGENTIC_CYCLE
    built = seeds.build(seed)
    action, params = seeds.PROPOSALS["SC-3.2-agentic"]
    landed = operations.act(built.session("bot"), action, operations.LAND, None, WHY, params)
    assert kind(landed) == "Landed", landed
    earlier = {p["record"] for s_, a, _, p in seed.requests if a == "waive" and s_ == "dex"}
    assert earlier
    read = operations.findings(built.session(seed.starter)).findings
    standing = {r.finding.record for r in read if r.waived and r.waiver}
    assert earlier <= standing, (sorted(earlier), sorted(standing))
    note = {
        r["criterion"]: r["note"]
        for r in table(fields_of(record("SC-3.2-agentic"))["E-7"], "criterion", "note")
    }
    assert "standing" in note.get("UC-3 (iv), the earlier waiver", ""), note


def test_sc_3_2_agentic_carries_exactly_what_sc_3_2_leaves_untested_and_together_they_cover_uc_2_and_uc_3():
    whole = scenario_tests()
    assert {t.split(" ")[0] for t in whole} == {"UC-2", "UC-3"}
    heavy, agentic = verdicts(record("SC-3.2")), verdicts(record("SC-3.2-agentic"))
    carried = {c for c, v in heavy.items() if v == CARRIED or v.startswith(NEITHER)}
    assert set(agentic) == carried, (sorted(agentic), sorted(carried))
    unmet = {k for k, v in conditions(record("SC-3.2-agentic")).items() if v == "not met"}
    assert unmet <= set(AGENTIC_GATES), unmet
    gated = set().union(*(AGENTIC_GATES[k] for k in unmet))
    for test, verdict in agentic.items():
        assert base(test) in whole, test
        wanted = NEITHER if test in gated else CARRIED_HERE
        assert verdict.startswith(wanted), (test, verdict)
    judged = {base(c) for c, v in heavy.items() if v != CARRIED and not v.startswith(NEITHER)}
    assert judged | {base(c) for c in agentic} == whole
