"""The binding of three runs: SC-2.1 (light on ANT, koi), SC-4.1 (agentic on SCAT, or its fallback) and SC-5.1
(the maker's own domain), each recorded before the run in `work-packages/WP6e-runs/pass-1/<run>.md`.

Protocol section 5.1, step 1, and section 8: for each run, the pairing (the fallback where the matrix refuses the
first), the form, the seed built from the scenario's start state with its start hashes (E-4), each condition of
the start state checked against the seed and recorded as met or not, the test identities marked synthetic, the
documents with their versions (E-2) and each actor's brief as protocol 4.1 composes it. Expected values come from
the frozen documents (`docs/user-testing/`), the matrix (`docs/registry/matrix.md`), the disposable form's
binding file and the candidate's own entries, never from a record, except the versions: each document given and
each source of a brief is read at the blob the record pins, once that blob is found at its path in the
repository's history (`tests/support/given_history.py`), so a page edited after the run leaves it true. Nothing
here needs the container image or a network: each seed is built on an in-memory surface with the entry installed
by name.
"""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.metadata
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

import given_history
import pytest

ROOT = Path(__file__).resolve().parents[2]
SOURCES = ROOT / "docs" / "user-testing"
PASS_1 = ROOT / "work-packages" / "WP6e-runs" / "pass-1"
BINDINGS = ROOT / "deploy" / "disposable" / "operator" / "bindings-entries.json"

HISTORY: dict = {}
"""This module's readings of the repository's history (`given_history`'s `memo`), emptied after the module."""


@pytest.fixture(autouse=True, scope="module")
def _history_emptied():
    yield
    HISTORY.clear()


def _load(name: str, path: Path):
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def seeds():
    return _load("usertest_seeds", ROOT / "scripts" / "usertest" / "seeds.py")


def composer():
    return _load("usertest_brief", ROOT / "scripts" / "usertest" / "brief.py")


def record_problems(text: str) -> list[str]:
    return _load("usertest_record_check", Path(__file__).with_name("test_record.py")).problems(text)


# ---- what each run is given, from the scenarios' own text ---------------------------------------------

REF = ("reference/README.md", "reference/generic.md")
REGISTRY = tuple(
    sorted(p.name for p in importlib.metadata.entry_points(group="byoo_surface.entries"))
)
"""Every entry the registry declares, read from the entry-point group the hosted form serves from."""
GIVEN = {
    "SC-2.1": ("guide/light.md", "guide/user.md", "ant"),
    "SC-2.1 A1": (*REF, "reference/ant.md"),
    "SC-4.1 O1": (
        "guide/agentic.md",
        "guide/user.md",
        *REF,
        "guide/operator.md",
        "agentic-glossary",
    ),
    "SC-4.1 agent": (*REF, "guide/user.md", "agentic-glossary"),
    "SC-5.1": (
        "guide/author.md",
        *(f"contracts/{c}.md" for c in ("process-contract", "domain-contract")),
        *(f"contracts/{c}.md" for c in ("coupling-constraints", "assembly-checks")),
        *REGISTRY,
        "guide/user.md",
        *REF,
    ),
}
"""Each actor's documents, in the order the scenario's brief names their kinds; a bare name is the registry
entries the hosted surface serves for that installed pairing."""

ROUTED = {("SC-2.1", "A1")}
"""Assistants the scenario gives no Brief block: a fresh agent, briefed with the standing part and the
documents its user's brief routes through it ("through your assistant, the reference"), tasked only by its
user's relayed messages (the ACE, 25 Dec 04:21)."""

ACTORS = {  # run -> actor -> (kind, persona, the Brief block's heading words, documents)
    "SC-2.1": {
        "E1": ("person", "P2", "session 1", GIVEN["SC-2.1"]),
        "E1 (session 2)": ("person", "P2", "session 2", GIVEN["SC-2.1"]),
        "PR": ("reader", None, None, ()),
        "A1": ("machine", None, "A1", GIVEN["SC-2.1 A1"]),
    },
    "SC-4.1": {
        "O1": ("person", "P4", "operator", GIVEN["SC-4.1 O1"]),
        "A1": ("machine", None, "A1", GIVEN["SC-4.1 agent"]),
        "A2": ("machine", None, "A2", GIVEN["SC-4.1 agent"]),
    },
    "SC-5.1": {"M1": ("person", "P5", "user", GIVEN["SC-5.1"])},
}
IDENTITIES = {  # run -> subject -> (role, class) as E-1 binds it; None: the form binds no such identity
    "SC-2.1": {"ana": ("ethnographer", "synthetic person"), "bo": ("ethnographer", "synthetic person"),
               "bot": ("scribe", "machine")},
    "SC-4.1": {"ana": ("chief-engineer", "synthetic person"), "bo": ("chief-engineer", "synthetic person"),
               "bot": ("ace", "machine"), "eli": ("ace", "machine")},
    "SC-5.1": {"ana": None},
}  # fmt: skip
FLAGGED = {("SC-4.1", "eli")}
"""Identities bound only in the run identities the form reads under BYOO_DISPOSABLE_USERTEST=1."""
INSTANCE = {"SC-2.1": "ant-1", "SC-4.1": "agentic-glossary-1", "SC-5.1": "maker-1"}


def harness():
    return _load("usertest_harness", ROOT / "scripts" / "usertest" / "harness.py")


def laid_out(given: tuple[str, ...], run: str) -> dict[str, str]:
    """Where the run harness puts each given file, read back from the harness's own layout of the actor's
    given set (`documents/<path from the folder they share>`), each file as the record pins it, read from the
    repository's history; the registry entries are served, not files."""
    files = [g for g in given if "/" in g]
    if not files:
        return {}
    pinned = pins(run)
    assert all(f"docs/{g}" in pinned for g in files), (run, "a document given is not pinned", files)
    with tempfile.TemporaryDirectory() as tmp:
        sources = given_history.laid(
            {
                f"docs/{g}": given_history.pinned(
                    pinned[f"docs/{g}"], f"docs/{g}", PASS_1 / f"{run}.md", memo=HISTORY
                )
                for g in files
            },
            Path(tmp) / "pinned",
        )
        root = harness()._given(Path(tmp), None, sources, None)
        made = [p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()]
        assert len(made) == len(files), made
        out = {}
        for g, source in zip(files, sources, strict=True):
            at = max((m for m in made if f"/{g}".endswith(m.removeprefix("documents"))), key=len)
            assert (root / at).read_bytes() == source.read_bytes(), (g, at)
            out[g] = at
    return out


def pins(run: str) -> dict[str, str]:
    """Each file of E-2 by its repository path, and the git blob (a 12-hex prefix) the record versions it by."""
    e2 = record(run).split("## E-2", 1)[1].split("## E-3", 1)[0]
    out = {r[3]: r[1] for r in rows(e2, "document") if r[3].startswith("docs/")}
    assert all(re.fullmatch(r"[0-9a-f]{12}", v) for v in out.values()), (run, out)
    return out


def served(entry: str) -> tuple[str, str]:
    """The registry entries of an installed pairing (or a one-sided entry) the surface serves, versioned by the
    distribution that declares it in the entry-point group, as the matrix names a listed pairing."""
    (point,) = importlib.metadata.entry_points(group="byoo_surface.entries", name=entry)
    return (
        f"the registry entries of `{entry}`, as the surface serves them",
        f"{point.dist.name} {point.dist.version}",
    )


def documents(given: tuple[str, ...], run: str) -> list[tuple[str, str]]:
    """Each document as the actor's brief names it: a file at the path the run harness gives it, with the blob
    the record pins it by, once that blob is found at its path in history; an entry as the surface serves it."""
    at, pinned = laid_out(given, run), pins(run)
    return [served(g) if "/" not in g else (at[g], pinned[f"docs/{g}"]) for g in given]


def frozen(run: str, actor: str) -> dict[str, str]:
    """The brief's sources by name, read from history: personas.md and scenarios.md at the blobs the record
    pins (E-1's Run line); protocol.md, which no record pins, at the commit that wrote the actor's brief's
    sha256 into the record."""
    found = re.search(r"`personas\.md` ([0-9a-f]{12}), `scenarios\.md` ([0-9a-f]{12})", record(run))
    assert found, (run, "the record pins no version of personas.md and scenarios.md")
    names = ("personas", "scenarios")
    out = {
        n: given_history.pinned(
            v, f"docs/user-testing/{n}.md", PASS_1 / f"{run}.md", memo=HISTORY
        ).decode()
        for n, v in zip(names, found.groups(), strict=True)
    }
    sha = {r[0]: r[-1] for r in rows(record(run), "actor")}[actor]
    assert re.fullmatch(r"[0-9a-f]{64}", sha), (run, actor, sha)
    at = given_history.written_at(
        sha, "docs/user-testing/protocol.md", PASS_1 / f"{run}.md", memo=HISTORY
    )
    return out | {"protocol": at.decode()}


# ---- the brief, composed by this test from the frozen documents --------------------------------------


def _after(text: str, start: str) -> list[str]:
    lines = text.splitlines()
    i = next(i for i, line in enumerate(lines) if line.startswith(start))
    return lines[i + 1 :]


def _quote(lines: list[str]) -> str:
    out = []
    for line in lines:
        if line.startswith(">"):
            out.append(line[2:])
        elif out:
            break
    return "\n".join(out).strip()


def expected_brief(run: str, actor: str) -> str:
    _kind, persona, heading, given = ACTORS[run][actor]
    texts = frozen(run, actor)
    protocol = texts["protocol"]
    parts = []
    if (run, actor) in ROUTED:
        heading = ""  # no Brief block: the standing part and the documents
    if persona:
        body = []
        for line in _after(texts["personas"], f"### {persona} The statement"):
            if line.startswith("#"):
                break
            body.append(line)
        parts.append("\n\n".join(p.strip() for p in "\n".join(body).split("\n\n") if p.strip()))
    if heading is None:
        parts.append(_quote(_after(protocol, "### 4.5 ")))
    elif heading:
        section = _after(texts["scenarios"], f"### {run} ")
        section = section[: next(i for i, s in enumerate(section) if s.startswith("### "))]
        found = [i for i, s in enumerate(section) if s.startswith("**Brief (")
                 and re.search(rf"(?<![\w-]){re.escape(heading)}(?![\w-])", s.split(".**")[0])]  # fmt: skip
        assert len(found) == 1, (run, actor, found)
        parts.append(_quote(section[found[0] + 1 :]))
    parts.append(_quote(_after(protocol, "### 4.2 ")))
    if given:
        listed = "\n".join(f"- {n} ({v})" for n, v in documents(given, run))
        parts.append(f"Documents given, with their versions:\n{listed}")
    return "\n\n".join(parts) + "\n"


def composed(run: str, actor: str) -> str:
    kind, persona, heading, given = ACTORS[run][actor]
    with tempfile.TemporaryDirectory() as tmp:
        sources = {f"docs/user-testing/{n}.md": t.encode() for n, t in frozen(run, actor).items()}
        given_history.laid(sources, Path(tmp))
        return composer().compose(
            run,
            heading,
            kind=kind,
            persona=persona,
            documents=documents(given, run),
            routed=(run, actor) in ROUTED,
            root=Path(tmp),
        )


# ---- the records -----------------------------------------------------------------------------------------


def record(run: str) -> str:
    path = PASS_1 / f"{run}.md"
    assert path.is_file(), f"{path.relative_to(ROOT)} is missing"
    return path.read_text()


def rows(text: str, first: str) -> list[list[str]]:
    """The rows of the table whose header starts with `| first |`."""
    lines = text.splitlines()
    i = next((i for i, s in enumerate(lines) if s.startswith(f"| {first} |")), None)
    assert i is not None, f"no table headed {first!r}"
    out = []
    for line in lines[i + 2 :]:
        if not line.startswith("|"):
            break
        out.append([c.strip().strip("`") for c in line.strip().strip("|").split("|")])
    return out


RUNS = tuple(ACTORS)


@pytest.mark.parametrize("run", RUNS)
def test_each_record_is_a_valid_run_record(run):
    assert record_problems(record(run)) == []


@pytest.mark.parametrize("run", RUNS)
def test_each_brief_equals_its_sources_and_the_record_pins_it(run):
    pinned = {r[0]: r[-1] for r in rows(record(run), "actor")}
    for actor in ACTORS[run]:
        text = expected_brief(run, actor)
        assert composed(run, actor) == text, (run, actor)
        assert pinned.get(actor) == hashlib.sha256(text.encode()).hexdigest(), (run, actor)
    for _run, actor in ROUTED & {(run, a) for a in ACTORS[run]}:
        relayed = re.search(
            rf"{actor}'s task comes only from .*relayed messages.*recorded in E-3", record(run)
        )
        assert relayed, (run, actor, "the record says how the routed assistant is tasked")


@pytest.mark.parametrize("run", RUNS)
def test_each_record_lists_the_documents_given_with_their_versions_and_nothing_else(run):
    e2 = record(run).split("## E-2", 1)[1].split("## E-3", 1)[0]
    listed = {(r[0], r[1], r[3]): set(r[2].split(", ")) for r in rows(e2, "document")}
    wanted: dict[tuple[str, str, str], set[str]] = {}
    for actor, (_k, _p, _h, given) in ACTORS[run].items():
        for g, (name, version) in zip(given, documents(given, run), strict=True):
            source = f"docs/{g}" if "/" in g else "the registry"
            wanted.setdefault((name, version, source), set()).add(actor)
    assert listed == wanted


@pytest.mark.parametrize("run", RUNS)
def test_each_identity_is_a_test_identity_marked_synthetic(run):
    bound = json.loads(BINDINGS.read_text())["bindings"]
    e1 = {r[0]: (r[2], r[3]) for r in rows(record(run), "id")}
    assert set(e1) == set(IDENTITIES[run])
    for who, wanted in IDENTITIES[run].items():
        on = [b for b in bound if b["subject"] == who and b["instance"] == INSTANCE.get(run)]
        if wanted is None:
            assert not on, (run, who, "recorded as not bound by the disposable form")
            continue
        assert e1[who] == wanted, (run, who)
        if (run, who) in FLAGGED:
            assert not on, (run, who, "bound only under the harness flag")
            continue
        assert len(on) == 1 and on[0]["test"] is True and on[0]["role"] == wanted[0], (run, who)
    assert any(b["subject"] == "ana" and b["test"] is True for b in bound)


@pytest.mark.parametrize("run", ("SC-2.1", "SC-4.1"))
def test_each_seed_builds_and_its_start_hashes_are_the_recorded_ones(run):
    m = seeds()
    s, instance = m.build(run)
    got = m.hashes(s, instance)
    e4 = record(run).split("## E-4", 1)[1].split("## E-5", 1)[0]
    assert re.search(rf"[Ss]tate start `{got['state']}`", e4), (run, got)
    assert re.search(rf"[Tt]rajectory start `{got['trajectory']}`", e4), (run, got)
    later = m.hashes(*m.build(run, clock=lambda: m.SEEDING + timedelta(days=5)))
    assert later == got, "the start hashes depend on when the seed is made"
    from byoo_surface.layer import operations

    actors = {e.actor for e in operations.trajectory(s.session(m.claim("bo"), instance)).entries}
    assert actors == {"synthetic:Bo"}, actors


def test_sc_5_1_starts_from_the_base_s_code_hash_and_no_instance():
    e4 = record("SC-5.1").split("## E-4", 1)[1].split("## E-5", 1)[0]
    assert f"base code start `{seeds().base_code()}`" in e4
    assert "no instance" in e4


# ---- the conditions of the start states --------------------------------------------------------------


def conditions(run: str) -> dict[str, str]:
    return {r[0]: r[1] for r in rows(record(run), "condition")}


def test_sc_2_1_runs_on_its_first_pairing_and_its_conditions_hold_as_recorded():
    from ant_entry import process

    assert re.search(
        r"^\| light \|.*\| assembled \|",
        (ROOT / "docs/registry/matrix.md").read_text(),
        re.MULTILINE,
    )
    m = seeds()
    onto = process.ONTOLOGY
    attests = [a.name for a in onto.actions for x in a.attachments if x.attests]
    waive = next(a for a in onto.actions if a.name == "waive")
    assert attests == ["ingest"] and waive.attachments[0].name == process.JUSTIFICATION
    assert onto.status_schemes == () and set(process.READING) <= onto.always_admissible

    # (b) one actant both perspectives read, each by a characterization of its own
    def read(records):
        return {v["@id"] for r in records.values() if r["type"] == "Characterization"
                for v in r["fields"].get("characterizes", [])}  # fmt: skip

    assert read(m.koi_reading()) & read(m.koi_material())
    # (a) the batch: one finding that cannot be waived (refused whole), one that can
    from byoo_surface.layer import operations

    now = [m.SEEDING]
    s, inst = m.build("SC-2.1", clock=lambda: now[0])
    now[0] += timedelta(days=1)  # the run comes after the seed
    batch = m.koi_material()
    ingest = {"source": "notes", "candidates": batch, "records": list(batch)}
    refused = operations.call(
        s, m.claim("bot"), inst, "act.ingest", {"mode": "trial", "params": ingest}
    )
    assert {(f.id, f.tier, f.record) for f in refused.refusal.findings} == {
        ("ANT-XREF-CHARACTERIZATION", "tier-1", m.SEEDED_READING)
    }
    del batch[m.SEEDED_READING]
    ingest = {"source": "notes", "candidates": batch, "records": list(batch)}
    tried = operations.call(
        s, m.claim("bot"), inst, "act.ingest", {"mode": "trial", "params": ingest}
    )
    assert (m.KOI + "translation/ethnographic", "tier-2") in {
        (f.record, f.tier) for f in tried.trial.findings
    }
    # UC-11 (iv): E2's waiver is held and has expired by the run, so it excuses nothing
    found = operations.findings(s.session(m.claim("ana"), inst)).findings
    first = [f for f in found if f.finding.record == m.KOI + "translation/architectural"]
    assert first and not any(f.waived for f in first)
    actions = [e.action for e in operations.trajectory(s.session(m.claim("ana"), inst)).entries]
    assert actions[-2:] == ["ingest", "waive"]
    # (e) the brief has the user leave one change trialled and not landed
    assert "leave one change of yours trialled and not landed" in expected_brief("SC-2.1", "E1")
    assert conditions("SC-2.1") == dict.fromkeys(
        ("UC-1d", "UC-8", "UC-11 (iv)", "(a)", "(b)", "(c)", "(d)", "(e)"), "met"
    )


def test_sc_4_1_runs_on_its_fallback_and_its_conditions_hold_as_recorded():
    from agentic_entry import process

    matrix = (ROOT / "docs/registry/matrix.md").read_text()
    assert re.search(
        r"^\| agentic \| refused \([0-9]+ reasons\) \|.*\| assembled", matrix, re.MULTILINE
    )
    onto = process.ONTOLOGY
    accept = next(a for a in onto.actions if a.name == "accept")
    assert [c.decider for c in onto.status_changes] == [process.CHIEF_ENGINEER]
    assert accept.attachments[0].attests
    add = next(a for a in onto.actions if a.name == "add_entry")
    assert {x.name for x in add.attachments if x.requirement.value == "required"} == {
        process.JUSTIFICATION,
        process.LOG_ENTRY,
    }
    assert not any(a.trial_default for a in onto.actions)
    m = seeds()
    assert len(m.QUEUE) == 12
    from byoo_surface.layer import operations

    s, inst = m.build("SC-4.1")
    entries = operations.trajectory(s.session(m.claim("bo"), inst)).entries
    assert [e.action for e in entries][1:] == ["add_entry", "accept", "waive"]
    assert entries[2].decider == "enforced" and entries[2].attachments == (process.ACCEPTANCE,)
    # the waiver excuses a finding the state holds, read back from the instance, not from the action's name
    waived = [r for r in operations.findings(s.session(m.claim("ana"), inst)).findings if r.waived]
    assert [(r.finding.id, r.waiver is not None) for r in waived] == [("GLO-GAP", True)], waived
    assert conditions("SC-4.1") == {
        "start trajectory": "met",
        "(a)": "met",
        "(b)": "met",
        "(c)": "not met",
        "(d)": "met",
    }


def test_sc_4_1_was_checked_on_heavy_on_glossary_first_which_does_not_meet_its_start_state():
    """The ACE (25 Dec 04:21): SC-4.1 binds on heavy-on-glossary if it meets the other conditions, so that (c)
    is tested. It does not: no action is plan-mode by default (`record_statement` supports a trial, not by
    default), and it declares no waiver, so the start trajectory cannot hold one, nor any justification (d)."""
    from byoo_surface.layer.registry import Registry

    entry = Registry.load(["heavy-glossary"]).lookup("heavy-glossary")
    actions = entry.installed.pairing.process.actions
    assert [a.name for a in actions if a.supports_trial] == ["record_statement"]
    assert not any(a.trial_default for a in actions)
    assert entry.tool.waiver_route() is None
    named = {x.name for a in actions for x in a.attachments}
    assert named == {"signature"}, named
    checked = record("SC-4.1").split("## E-1", 1)[0]
    assert re.search(r"heavy-glossary.*checked first", checked), "the record states the check"


@pytest.mark.parametrize("run", ("SC-2.1", "SC-4.1"))
def test_the_trajectory_hash_changes_with_one_word_of_a_justification(run):
    """Only the times and a waiver's expiry vary with when a seed is made; every other word of an attachment
    (a justification, a signature, a confirmation, an acceptance) is part of the trajectory hash (UC-14, UC-16)."""
    m = seeds()
    before = m.hashes(*m.build(run))["trajectory"]
    made = m.SEEDS[run]

    def changed():
        seed = made()
        calls = list(seed.calls)
        i = next(
            i for i, c in enumerate(calls) if c[1] != "surface.start" and "justification" in c[2]
        )
        who, name, arguments = calls[i]
        calls[i] = (
            who,
            name,
            {**arguments, "justification": arguments["justification"] + " Again."},
        )
        return dataclasses.replace(seed, calls=tuple(calls))

    m.SEEDS[run] = changed
    assert m.hashes(*m.build(run))["trajectory"] != before


def test_each_served_entry_is_versioned_by_its_distribution_as_the_matrix_lists_it():
    listed = dict(
        re.findall(
            r"tried as the listed pairing `([^`]+)` \(([^)]+)\)",
            (ROOT / "docs" / "registry" / "matrix.md").read_text(),
        )
    )
    assert set(listed) >= {"ant", "scat", "agentic-glossary", "heavy-glossary"}, listed
    for entry, version in listed.items():
        assert served(entry)[1] == version, (entry, served(entry)[1], version)


def test_sc_5_1_s_maker_is_given_every_registry_entry_the_hosted_form_serves():
    """The registries are readable and the maker chooses a process by when and why each is used, so M1 is given
    every entry the registry declares (the entry-point group the hosted form serves from), not a choice of them."""
    registry = {p.name for p in importlib.metadata.entry_points(group="byoo_surface.entries")}
    given = {g for g in ACTORS["SC-5.1"]["M1"][3] if "/" not in g}
    assert given == registry, (sorted(given), sorted(registry))


UP = ROOT / "deploy" / "disposable" / "up.sh"


def test_sc_5_1_states_exactly_what_the_entry_folder_form_refuses_and_what_it_does_not_check():
    """Each refusal `up.sh --entry-folder` makes before it starts is named in the record, read from up.sh's own
    messages; the entry-point name equal to the bundle's own is a requirement the README states, which up.sh
    does not check, and the record says so rather than calling every other form refused."""
    up = UP.read_text()
    said = [
        m[1].split("{")[0].strip(' ("') for m in re.findall(r"""refuse\(f?(["'])(.*?)\1\)""", up)
    ]
    said += [
        re.split(r"\$\{|\. ", m)[0].strip(" :")
        for m in re.findall(r'echo "up\.sh: ([^"]*)"', up)
        if "entry-folder" in m
    ]
    assert len(said) >= 10, said
    binding = record("SC-5.1").split("## E-1", 1)[0]
    for words in said:
        assert words in binding, words
    assert "the name being the bundle's own" in (ROOT / "deploy" / "README.md").read_text()
    assert re.search(r"bundle's own name.*not checked by `up.sh`", binding, re.DOTALL)
    assert "refuses any other form" not in binding


def test_sc_5_1_s_form_and_instance_are_the_ones_up_sh_itself_names():
    """E-1's Form names the switch and the instance up.sh's maker's form takes and serves, read from up.sh."""
    up = UP.read_text()
    (switch,) = set(re.findall(r"^\s*(--entry-[a-z]+)\)", up, re.MULTILINE))
    (instance,) = set(re.findall(r'BYOO_SURFACE_INSTANCE="([^"$]+)"', up))
    (form,) = [line for line in record("SC-5.1").splitlines() if line.startswith("- Form:")]
    assert f"`up.sh {switch} DIR`" in form, form
    assert f"instance `{instance}`" in form, form


def test_sc_5_1_s_identity_is_bound_on_maker_1_only_in_the_flagged_run_identities():
    """ana is bound on maker-1 as a test identity only in operator/bindings-usertest.json, which the form reads
    under BYOO_DISPOSABLE_USERTEST=1; no other committed binding file names the instance."""
    assert INSTANCE["SC-5.1"] == "maker-1"
    text = record("SC-5.1")
    e1 = {r[0]: r for r in rows(text, "id")}
    assert "ana" in e1 and "maker-1" in e1["ana"][4], e1
    said = " ".join(text.split())
    assert (
        "`ana` is bound on `maker-1` only in `deploy/disposable/operator/bindings-usertest.json`, under the"
        " harness flag `BYOO_DISPOSABLE_USERTEST=1`, as a test identity"
    ) in said
    assert "still to be added" not in said
    flagged = BINDINGS.with_name("bindings-usertest.json")
    on = [b for b in json.loads(flagged.read_text())["bindings"] if b["instance"] == "maker-1"]
    assert [(b["subject"], b["role"], b["test"]) for b in on] == [("ana", e1["ana"][2], True)], on
    committed = subprocess.run(
        ["git", "ls-files", "--", "deploy"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout.split()
    files = {ROOT / f for f in committed if f.endswith(".json") and "binding" in f} - {flagged}
    assert BINDINGS in files and BINDINGS.with_name("bindings.json") in files, files
    for f in files:
        assert "maker-1" not in f.read_text(), f


@pytest.mark.parametrize("run", RUNS)
def test_each_document_is_named_at_the_path_the_run_harness_gives_it_per_actor(run):
    e2 = record(run).split("## E-2", 1)[1].split("## E-3", 1)[0]
    table = rows(e2, "document")
    for actor, (_k, _p, _h, given) in ACTORS[run].items():
        listed = expected_brief(run, actor).split("Documents given, with their versions:\n", 1)[-1]
        for g, at in laid_out(given, run).items():
            assert f"- {at} (" in listed, (run, actor, g, at)
            (row,) = [r for r in table if r[0] == at and actor in r[2].split(", ")]
            assert row[3] == f"docs/{g}", (run, actor, row)


def test_sc_4_1_binds_eli_as_a2_only_under_the_harness_flag():
    """A2 is eli, an ace on agentic-glossary-1, bound only in the run identities the disposable form reads
    under BYOO_DISPOSABLE_USERTEST=1, never in the binding file it reads by default."""
    text = record("SC-4.1")
    e1 = {r[0]: r for r in rows(text, "id")}
    assert "eli" in e1, sorted(e1)
    assert e1["eli"][1:4] == ["agent", "ace", "machine"], e1["eli"]
    assert e1["eli"][4].startswith("A2:") and "eli-client" in e1["eli"][4], e1["eli"]
    assert "a2" not in e1
    (a2,) = [r for r in rows(text, "actor") if r[0] == "A2"]
    assert a2[1] == "eli", a2
    said = " ".join(text.split())
    assert (
        "`eli` is bound on `agentic-glossary-1` only under the harness flag `BYOO_DISPOSABLE_USERTEST=1`"
        in said
    )
    assert not [b for b in json.loads(BINDINGS.read_text())["bindings"] if b["subject"] == "eli"]
