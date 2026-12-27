"""WP6b-2 R-11 (G4, D-5): the finish line, "set a process, maintain a data product", run once on the pairing
`agentic-glossary` through the real `byoo` command line, in an empty folder, with a folder store.

One run of the steps below, each a fresh process of the installed command with `--json` added after the program
name, in a temporary folder: the person (`chief`, the chief engineer) starts the instance, the agent (`agent`, the
ACE, a machine role) does the work, the person signs off a canonical definition, and in a second session, which
carries nothing of the first but the settings, the agent finds what is outstanding and revises an entry. The test
then decides every clause of UC-1a (i to iii), UC-1b (i to vii), UC-1c (i, iii) and UC-1d (i to iv)
(`docs/user-testing/criteria.md`) that a script can decide, and names the ones left to the chief engineer's run.

Each command completes within the bound of WP6b-2 default 9 (`worked.TIME_BOUND_SECONDS`, the glossary entry's
named bound on one command of the finish line), asked for through the shared budgets (`tests/support/budgets.py`,
`tests/README.md` rule 7): the base on the machine the bounds were set on, times this run's calibration. The
record `docs/agentic/use-path.md` is rendered from the run and must equal the committed file byte for byte;
`BYOO_WRITE_USE_PATH=1` rewrites it.
"""

from __future__ import annotations

import csv
import json
import os
import re
import shlex
import subprocess
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

import pytest
from glossary_entry import worked
from support import budgets

ROOT = Path(__file__).resolve().parents[2]
RECORD = ROOT / "docs" / "agentic" / "use-path.md"
GLOSSARY = ROOT / "glossary.yaml"
WRITE = os.environ.get("BYOO_WRITE_USE_PATH") == "1"
BIN = Path(sys.executable).parent
PROGRAM = "byoo"
G = "https://example.org/glossary#"
DEFINITION = f"{G}t-mantle__defined_by__src-handbook"
FACE = f"{G}aud-makers__t-mantle__src-handbook"
WICK = f"{G}aud-buyers__uses__t-wick"
NEW_LOCATOR = "chapter 4, p. 52"
SETTINGS = {
    "BYOO_SURFACE_INSTALLED": "scat,ant,agentic-glossary",
    "BYOO_SURFACE_STORE": "./glossary-store",
    "BYOO_SURFACE_INSTANCE": "glossary-1",
    "BYOO_SURFACE_BINDINGS": "roles.json",
    "BYOO_ACTOR": "agent",
}
ROLES = (
    '{"bindings": [\n'
    ' {"instance": "glossary-1", "subject": "chief", "actor": "Chief", "role": "chief-engineer"},\n'
    ' {"instance": "glossary-1", "subject": "agent", "actor": "Agent", "role": "ace"}\n'
    "]}\n"
)
CHANGE_WORDS = ("justification", "log-entry")
"""What the agentic process says every change and every waiver carries (`docs/agentic/process.md`)."""
ENFORCED = "enforced"
"""The decider of the person's sign-off as its landing records it: the pairing enforces its deciders, so the base
checked that the role deciding `accept` is the chief engineer's (PC-12, `docs/contracts/process-contract.md`;
`docs/registry/registry.md`), not only that an actor claimed it."""


@dataclass(frozen=True)
class Step:
    title: str
    line: str
    clauses: tuple[str, ...]
    exits: int = 0


def _definition(locator: str) -> str:
    fields = {
        "boundedBy": [f"{G}t-mantle", f"{G}src-handbook"],
        "definition_text": "the fine mesh that glows white over the flame",
        "locator": locator,
        "uri": "definition.yaml#t-mantle__defined_by__src-handbook",
    }
    return json.dumps({"record": DEFINITION, "type": "definition", "fields": fields})


_FACE = json.dumps(
    {
        "record": FACE,
        "type": "canonical-definition",
        "fields": {
            "boundedBy": [
                f"{G}aud-makers__trusts__src-handbook",
                f"{G}aud-makers__uses__t-mantle",
                DEFINITION,
            ],
            "provenance": "inferred",
            "uri": "canonical_definition.yaml#aud-makers__t-mantle__src-handbook",
        },
    }
)


def _accept(by: str) -> str:
    params = json.dumps({"to": "accepted", "by": by, "at": "2026-12-24"})
    return f"signoff --action accept --batch '[\"{FACE}\"]' --params '{params}'"


SESSION_1 = "Session 1: set the process, operate it, produce the product"
SESSION_2 = "Session 2: another day, a fresh session"
WALK: tuple[str | Step, ...] = (
    SESSION_1,
    Step("Read the installed pairings", "entries", ("UC-1a (i)", "UC-1a (ii)")),
    Step("Read the heavy process's attributes", "attributes --entry scat", ("UC-1a (i)",)),
    Step("Read the light process's attributes", "attributes --entry ant", ("UC-1a (i)",)),
    Step(
        "Read the agentic process's attributes, on the glossary",
        "attributes --entry agentic-glossary",
        ("UC-1a (i)",),
    ),
    Step(
        "The person starts the instance, citing an attribute",
        "--actor chief start --entry agentic-glossary --seed lanterns --justification "
        '"agentic on glossary: agents do the work and a person accepts each canonical definition '
        '(who acts, agents or people)"',
        ("UC-1a (i)", "UC-1a (iii)"),
    ),
    Step("Read the state", "state", ("UC-1a (iii)", "UC-1b (i)")),
    Step("Read the findings", "findings", ("UC-1a (iii)", "UC-1b (i)")),
    Step(
        "The agent adds the handbook's definition of mantle",
        f"act add_entry --mode land --params '{_definition('chapter 4')}' --justification "
        '"makers use mantle and no source defines it; the handbook, which they trust, does" '
        '--log-entry "added t-mantle__defined_by__src-handbook"',
        ("UC-1b (iii)",),
    ),
    Step(
        "The agent adds the makers' canonical definition of mantle",
        f"act add_entry --mode land --params '{_FACE}' --justification "
        '"the makers trust the handbook, which defines mantle, so its reading is their canonical definition" '
        '--log-entry "added aud-makers__t-mantle__src-handbook"',
        ("UC-1b (iii)",),
    ),
    Step(
        "The agent waives the buyers' gap on wick",
        f'act waive --mode land --params \'{{"rule": "GLO-GAP", "record": "{WICK}"}}\' --justification '
        '"buyers learn wick at the stall; no source they trust is in this review yet" '
        '--log-entry "waived GLO-GAP on aud-buyers__uses__t-wick"',
        ("UC-1b (v)",),
    ),
    Step("Read the findings again", "findings", ("UC-1b (v)",)),
    Step(
        "The agent tries to sign off the canonical definition itself",
        _accept("Agent") + ' --attachments \'{"acceptance": "accepted"}\'',
        ("UC-1b (iv)",),
        exits=3,
    ),
    Step(
        "The person signs it off",
        "--actor chief "
        + _accept("Chief")
        + ' --attachments \'{"acceptance": "I read the handbook on mantle: this is the makers canonical definition"}\'',
        ("UC-1b (iii)",),
    ),
    Step(
        "The agent trials a revision and leaves it for later",
        f'act revise_entry --mode trial --params \'{{"record": "{DEFINITION}", "fields": {{"locator": "{NEW_LOCATOR}"}}}}\'',
        ("UC-1b (ii)",),
    ),
    Step("Export the product", "product", ("UC-1c (i)", "UC-1c (iii)")),
    Step("Read the trajectory", "trajectory", ("UC-1b (vi)", "UC-1b (vii)")),
    SESSION_2,
    Step("Read what is outstanding", "outstanding", ("UC-1d (i)", "UC-1b (ii)")),
    Step(
        "The agent lands the revision it left",
        'act revise_entry --mode land --trial=HANDLE --justification "the handbook gives mantle on p. 52; '
        'a page lets a reader check it" --log-entry "revised the locator of t-mantle__defined_by__src-handbook"',
        ("UC-1d (ii)",),
    ),
    Step("Read the product again", "product", ("UC-1d (iii)",)),
    Step("Read why each change was made", "trajectory", ("UC-1d (iv)",)),
)
CLAUSES = (
    *(f"UC-1a ({n})" for n in ("i", "ii", "iii")),
    *(f"UC-1b ({n})" for n in ("i", "ii", "iii", "iv", "v", "vi", "vii")),
    "UC-1c (i)",
    "UC-1c (iii)",
    *(f"UC-1d ({n})" for n in ("i", "ii", "iii", "iv")),
)
"""R-11's clauses that a script decides."""
LEFT = {
    "UC-1c (ii)": "a reader who has only the product names, for three entries the evaluator chooses, the landing "
    "that made each and its words: a reader's judgement. The product's landings give actor, role, time and the "
    "words; they name what they touched only in the words (and in an acceptance's `over`), so the log entries "
    "here name the record they touched",
    "UC-1d (i), in part": "that a fresh agent or person reaches the instance using only the surface and the "
    "documents: here each command is a fresh process and session 2 carries only the settings",
    "UC-1d (iv), in part": "that the evaluator's chosen change can be explained from these alone",
}


def steps() -> list[Step]:
    return [s for s in WALK if isinstance(s, Step)]


def run_walk(cwd: Path) -> list[tuple[Step, int, dict, float, str]]:
    """Each step with its exit status, its result, its time and the trial handle it used. A session carries
    nothing of an earlier one but the settings: `HANDLE` is the handle the session's own `outstanding` lists."""
    (cwd / "roles.json").write_text(ROLES)
    out, handle = [], ""
    for item in WALK:
        if isinstance(item, str):
            handle = ""  # a fresh session
            continue
        step = item
        used = handle if "HANDLE" in step.line else ""
        env = {k: v for k, v in os.environ.items() if not k.startswith("BYOO_")} | SETTINGS
        argv = [str(BIN / PROGRAM), "--json", *shlex.split(step.line.replace("HANDLE", used))]
        began = time.perf_counter()
        done = subprocess.run(
            argv, cwd=cwd, env=env, capture_output=True, text=True, timeout=120, check=False
        )
        took = time.perf_counter() - began
        assert "Traceback" not in done.stderr, (step.line, done.stderr[-1500:])
        got = json.loads(done.stdout)
        v = got.get("value")
        if step.line == "outstanding" and isinstance(v, dict):
            listed = [t.get("handle", "") for t in v.get("trials", [])]
            handle = listed[0] if len(listed) == 1 else ""
        out.append((step, done.returncode, got, took, used))
    return out


def ledger() -> list[tuple[str, str, str]]:
    """The findings planted in the worked data, as its ledger `planted.tsv` lists them: (rule, record, tier)."""
    text = worked.PLANTED.read_text(encoding="utf-8").splitlines()
    rows = csv.DictReader(text, delimiter="\t", quoting=csv.QUOTE_NONE)
    return [(r["rule"], G + r["element"], r["tier"]) for r in rows]


def lands(line: str) -> bool:
    """Whether a step's command is one that lands (a start, an action landed, a sign-off)."""
    return bool(re.search(r"\bstart\b|--mode land|\bsignoff\b", line))


def given(step: Step) -> tuple[str, list[str]]:
    """A landing step's action, as the product names it, and the justification words the walk gave it."""
    argv = shlex.split(step.line.removeprefix("--actor chief "))
    action = {"start": "@start", "act": argv[1]}.get(argv[0]) or argv[argv.index("--action") + 1]
    said = [argv[i + 1] for i, a in enumerate(argv) if a == "--justification"]
    return action, said


def landings_in(md: str) -> list[tuple[str, list[str]]]:
    """Each landing of `product.md`'s "Landings" section (WP6f, `docs/surface/design.md` 10.1: per landing the
    action and the justification or signature), as its action and the words of its justification records."""
    part = md.split("\n## Landings\n", 1)[1].split("\n## ", 1)[0]
    out = []
    for block in re.split(r"^### \d+\. ", part, flags=re.MULTILINE)[1:]:
        head, *lines = block.split("\n")
        found = (re.fullmatch(r'- "justification": (".*")', line) for line in lines)
        out.append((json.loads(head), [json.loads(m[1]) for m in found if m]))
    return out


def carried_by(entries: list[dict], records: list[dict]) -> list[tuple[dict, list[dict]]]:
    """Each trajectory entry with the process records that landed with it, paired by each record's own
    `entry`, its position (counted from 0) in the entries, which must be a valid index. The pairing must equal
    the base's rule (`byoo.tiers.route.WaiverRoute.ledger`): each entry owns the next records, as many as the
    attachments it lists, in order. Its action, actor, role and time do not tell two landings apart: the time
    is recorded to the second. Each record must still name its entry's action, actor, role, time and
    attachment, and every record must belong to an entry."""
    for r in records:
        k = r.get("entry")
        assert type(k) is int and 0 <= k < len(entries), (r, len(entries))
    out = [(e, [r for r in records if r["entry"] == k]) for k, e in enumerate(entries)]
    positional, i = [], 0
    for e in entries:
        mine = records[i : i + len(e["attachments"])]
        i += len(mine)
        positional.append((e, mine))
    assert i == len(records), records[i:]
    assert out == positional, (out, positional)
    for e, mine in out:
        assert [(r["action"], r["actor"], r["role"], r["at"], r["name"]) for r in mine] == [
            (e["action"], e["actor"], e["role"], e["at"], name) for name in e["attachments"]
        ], (e, mine)
    return out


def version_of(value: dict) -> str | None:
    for path in (("version",), ("landed", "version"), ("trial", "version")):
        v = value
        for key in path:
            v = v.get(key) if isinstance(v, dict) else None
        if isinstance(v, str):
            return v
    return None


def short(iri: str) -> str:
    return f"`{iri.removeprefix(G)}`"


def landing_of(value: dict) -> dict:
    return value.get("landed", value)


def words(records: list[dict]) -> str:
    return "; ".join(f'{r["name"]} "{r["content"]}"' for r in records)


def shows(step: Step, got: dict, at: dict[str, int]) -> str:
    """What one step shows, normalised: no time, version id, handle or path."""
    if got["outcome"] != "result":
        return f'refused, kind `{got["kind"]}`: "{got["found"]}"; nothing was written'
    v, cmd = got["value"], step.line.removeprefix("--actor chief ").split()[0]
    if cmd == "entries":
        return "; ".join(
            f"`{e['name']}` {'accepted' if e['accepted'] else 'refused'}, seeds {', '.join(e['seeds'])}"
            for e in v
        )
    if cmd == "attributes":
        deep = v["attributes"]["how deep review goes"]["answer"].split(". ")[0].rstrip(".")
        return f'keys: {"; ".join(v["attributes"])}. How deep review goes: "{deep}."'
    if cmd == "start":
        e = v["entry"]
        return f"admitted; `{e['action']}` by {e['actor']}, role {e['role']}, carrying {', '.join(e['attachments'])}; findings: {len(e['findings'])}"
    if cmd == "state":
        statuses = Counter(r["status"] for r in v["records"].values())
        return f"records: {len(v['records'])}; statuses: {', '.join(f'{k} {n}' for k, n in sorted(statuses.items()))}"
    if cmd == "findings":
        return "; ".join(
            f"`{f['finding']['id']}` ({f['finding']['tier']}) on {short(f['finding']['record'])}, waived: {'yes' if f['waived'] else 'no'}"
            for f in v["findings"]
        )
    if cmd == "outstanding":
        trials = ", ".join(
            f"`{t['action']}` by {t['actor']}, role {t['role']}" for t in v["trials"]
        )
        return f"findings not waived: {len(v['findings'])}; trials not landed: {trials or 'none'}; the version is the one of step {at[v['version']]}"
    if cmd == "product":
        m = v["manifest"]
        files = ", ".join(sorted(f["name"] for f in v["files"]))
        return f"files: {files}; pairing `{m['pairing']['entry']}`, landings {m['landings']}, rebuilt by this read: {'yes' if v['rebuilt'] else 'no'}; its version is the one of step {at[m['version']]}"
    if cmd == "trajectory":
        return "; ".join(f"`{e['action']}` by {e['actor']}, role {e['role']}" for e in v["entries"])
    if "trial" in v:
        t = v["trial"]
        (name, (before, after)), *_ = t["changes"].items()
        changed = ", ".join(
            f'{k} "{before.get(k)}" to "{after[k]}"' for k in after if after[k] != before.get(k)
        )
        found = "; ".join(
            f"`{f['id']}` ({f['tier']}) on {short(f['record'])}" for f in t["findings"]
        )
        return f"a trial of `{t['action']}` on {short(name)}: {changed}; findings: {found or 'none'}; attachments still required: {', '.join(t['pending_attachments'])}; the version is the one of step {at[t['version']]}"
    lands = landing_of(v)["landing"]
    e = lands["entry"]
    return f"landed `{e['action']}` by {e['actor']}, role {e['role']}, on {', '.join(map(short, lands['touched'])) or 'no record (it adds to the process record only)'}; {words(lands['process_records'])}"


def render(walk: list[tuple[Step, int, dict, float, str]]) -> str:
    out = [
        "# The finish line: the agentic process on the glossary, a record of the run",
        "",
        (
            "> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). "
            "Here *operator* means the person who runs the service, whom Mission 2 calls the custodian."
        ),
        "",
        "Generated by `tests/use_path/test_use_path.py` (WP6b-2 R-11, G4), which fails if this file differs from",
        "what it renders, byte for byte; `BYOO_WRITE_USE_PATH=1` rewrites it. Nothing here is a time, a version id,",
        "a trial handle or a path. The agentic getting-started page of the user's set is the same walk, cut from this",
        "record (WP6b-2 B5), and its test checks that the two give the same commands in the same order.",
        "",
        "To follow it by hand: in an empty folder, in the environment of a checkout (`uv sync --frozen --all-packages`,",
        "then `source .venv/bin/activate`), give the settings and the binding file below, then run each command in",
        "order. The test runs each as shown, in a fresh process, with `--json` added after `byoo` to read its",
        "result; `HANDLE` is the handle that session's `outstanding` lists for the trial left. `chief` is the chief",
        "engineer, a person; `agent` is the ACE, a machine role. The records are the glossary entry's worked data,",
        f"`lanterns`, all invented. Each command finished in under {worked.TIME_BOUND_SECONDS} s (WP6b-2 default 9) on the",
        "machine the bounds were set on; on another, the bound is that times the run's calibration (`tests/support/budgets.py`).",
        "",
        "```sh",
        *(f"export {k}={v}" for k, v in SETTINGS.items()),
        "cat > roles.json <<'EOF'",
        *ROLES.rstrip("\n").split("\n"),
        "EOF",
        "```",
    ]
    at, n, results = {}, 0, iter(walk)
    for item in WALK:
        if isinstance(item, str):
            out += ["", f"## {item}"]
            continue
        step, code, got, *_ = next(results)
        n += 1
        version = version_of(got.get("value", {})) if got["outcome"] == "result" else None
        exits = f" # exits {step.exits}" if step.exits else ""
        out += [
            "",
            f"### {n}. {step.title}",
            "",
            "```sh",
            f"{PROGRAM} {step.line}{exits}",
            "```",
            "",
        ]
        out.append(f"{', '.join(step.clauses)}. Exit {code}. It shows: {shows(step, got, at)}.")
        if version and version not in at:
            at[version] = n
    out += ["", "## What the run decides, and what it leaves to the chief engineer", ""]
    out += ["| Clause | Decided at steps |", "|---|---|"]
    for clause in CLAUSES:
        where = [str(i) for i, s in enumerate(steps(), 1) if clause in s.clauses]
        out.append(f"| {clause} | {', '.join(where)} |")
    out += ["", "Left to the chief engineer's own run of this record:", ""]
    out += [f"- **{k}**: {v}." for k, v in LEFT.items()]
    return "\n".join(out) + "\n"


def test_the_finish_line(tmp_path):
    walk = run_walk(tmp_path)
    by = dict(zip([s.title for s in steps()], walk, strict=True))

    def value(title: str) -> dict:
        return by[title][2].get("value", by[title][2])

    # UC-1d (i): the fresh session reads the trial back from the store, by the handle its own `outstanding` lists
    printed = value("The agent trials a revision and leaves it for later")["handle"]
    listed = [t.get("handle") for t in value("Read what is outstanding")["trials"]]
    used = by["The agent lands the revision it left"][4]
    assert printed and listed == [printed] and used == printed, (printed, listed, used)
    for step, code, got, took, _ in walk:
        assert code == step.exits, (step.line, got)
        assert took < budgets.seconds(worked.TIME_BOUND_SECONDS), (
            f"{step.line}: {took:.1f} s (default 9)"
        )

    # UC-1a: read the attributes, pick with a cited reason, assemble, start, read back
    keys = list(value("Read the agentic process's attributes, on the glossary")["attributes"])
    reason = value("The person starts the instance, citing an attribute")["records"][0]["content"]
    assert any(k in reason for k in keys), (keys, reason)  # (i)
    pairings = {e["name"]: e for e in value("Read the installed pairings")}
    assert (
        pairings["agentic-glossary"]["accepted"] and not pairings["agentic-glossary"]["reasons"]
    )  # (ii)
    started = value("The person starts the instance, citing an attribute")
    assert started["act"] == "start" and re.fullmatch(r"[0-9a-f]{40}", started["version"])  # (iii)
    assert value("Read the state")["version"] == started["version"]
    gaps = [
        (f["finding"]["id"], f["finding"]["record"], f["finding"]["tier"])
        for f in value("Read the findings")["findings"]
    ]
    assert sorted(gaps) == sorted(ledger())  # the worked data's planted findings, and only those

    # UC-1b: operate under the process
    trial = value("The agent trials a revision and leaves it for later")
    signed = value("The person signs it off")["landed"]
    assert trial["trial"]["pending_attachments"] == list(CHANGE_WORDS)  # (ii) the review artefact
    assert trial["trial"]["changes"][DEFINITION][1]["locator"] == NEW_LOCATOR
    # its findings: the planted ones (`planted.tsv`) but the gap the walk filled, the usage its canonical
    # definition is bounded by; the waived gap is still a finding of the state, marked waived only when read
    filled = set(json.loads(_FACE)["fields"]["boundedBy"])
    found = [(f["id"], f["record"], f["tier"]) for f in trial["trial"]["findings"]]
    assert found == [p for p in ledger() if p[1] not in filled], found
    assert (
        trial["trial"]["version"]
        == signed["version"]
        == value("Read what is outstanding")["version"]
    )
    for title in (
        "The agent adds the handbook's definition of mantle",
        "The agent waives the buyers' gap on wick",
    ):
        landed = value(title)["landing"]  # (iii) and (v): the attachments the declaration requires
        assert landed["entry"]["attachments"] == list(CHANGE_WORDS), landed
        assert [r["name"] for r in landed["process_records"]] == list(CHANGE_WORDS)
    refused = by["The agent tries to sign off the canonical definition itself"][2]
    # (iv): the deciders are enforced, so the base refuses the agent's move as another role's before it reads the
    # attachments (`docs/registry/registry.md`; the kind as `docs/guide/user.md`'s table names it)
    assert refused["outcome"] == "refused" and refused["kind"] == "decider-not-allowed"
    again = value("Read the findings again")["findings"]
    assert [(f["finding"]["record"], f["waived"]) for f in again] == [(WICK, True)]  # (v)
    acceptance = signed["landing"]["process_records"]
    assert [(r["name"], r["attests"], r["role"]) for r in acceptance] == [
        ("acceptance", True, "chief-engineer")
    ]
    assert signed["landing"]["entry"]["decider"] == ENFORCED, signed["landing"]["entry"]  # PC-12
    path = value("Read the trajectory")
    actions = [(e["action"], e["actor"], e["role"]) for e in path["entries"]]
    assert ("waive", "Agent", "ace") in actions  # (vi)
    assert ("accept", "Chief", "chief-engineer") in actions
    assert all(e["at"] for e in path["entries"])
    seen, changed_by = [], []  # (vii) each new state version follows from a landing
    for step, _, got, *_ in walk:
        v = version_of(got.get("value", {})) if got["outcome"] == "result" else None
        if v and (not seen or v != seen[-1]):
            seen.append(v)
            changed_by.append(step.line)
    assert all(lands(line) for line in changed_by), changed_by
    assert len(seen) == len(value("Read why each change was made")["entries"])

    # UC-1c: the product, in the instance's form, at the instance's version
    product = value("Export the product")
    assert sorted(f["name"] for f in product["files"]) == [
        "manifest.json",
        "product.md",
        "product.ttl",
    ]
    manifest = product["manifest"]  # as the export wrote it then; the folder is rebuilt later
    assert manifest["pairing"]["entry"] == "agentic-glossary"  # (i)
    assert manifest["version"] == signed["version"]  # (iii)

    # UC-1d: a fresh session finds the trial, lands it, the product follows, and each change says why
    left = value("Read what is outstanding")["trials"]
    assert [(t["action"], t["actor"]) for t in left] == [("revise_entry", "Agent")]  # (i)
    revised = value("The agent lands the revision it left")
    assert revised["landing"]["touched"] == [DEFINITION]  # (ii)
    after = value("Read the product again")
    assert after["manifest"]["version"] == revised["version"] and after["rebuilt"] is False  # (iii)
    md = (Path(after["current"]) / "product.md").read_text()
    assert f'locator: "{NEW_LOCATOR}"' in md
    # the product carries each landing's justification, in the words the walk gave it (UC-1c)
    landed = [s for s, _, got, *_ in walk if got["outcome"] == "result" and lands(s.line)]
    assert landings_in(md) == [given(s) for s in landed]
    # the face, signed off in the person's one step (UC-1b iii)
    face = md.split(f'#### "{FACE}"')[1].split("####")[0]
    for field in ('provenance: "explicit"', 'signedOffBy: "Chief"', 'status: "accepted"'):
        assert field in face, (field, face)
    why = value("Read why each change was made")  # (iv)
    for e, carried in carried_by(why["entries"], why["process_records"]):
        assert e["actor"] and e["role"] and e["at"] and carried, e
        assert all(r["content"] for r in carried), carried
        if e["action"] == "accept":
            assert [r["name"] for r in carried if r["attests"]] == ["acceptance"]
        elif e["action"] != "@start":
            assert [r["name"] for r in carried] == list(CHANGE_WORDS), e

    # every clause is decided at a step or left with its reason, and the record is the run's
    assert set(CLAUSES) == {c for s in steps() for c in s.clauses}
    text = render(walk)
    if WRITE:
        RECORD.write_text(text)
    assert RECORD.read_text() == text, (
        "docs/agentic/use-path.md differs from the run: BYOO_WRITE_USE_PATH=1"
    )


def test_each_change_carries_only_its_own_records():
    """Two landings of one action by one actor within one second share their `at` (the step records it to the
    second); each still carries only the records that landed with it. The base's rule: a landing's attachments
    are appended to X_P in the same apply as its entry, so each entry owns the next process records, as many as
    the attachments it lists, in order (PC-31, PC-32; `byoo.tiers.route.WaiverRoute.ledger`)."""
    at = "2026-12-24T12:00:00+00:00"

    def entry(action: str, names: list[str]) -> dict:
        return {"action": action, "actor": "Agent", "role": "ace", "at": at, "attachments": names}

    def record(action: str, name: str, content: str, carrier: object) -> dict:
        return {
            "action": action,
            "actor": "Agent",
            "role": "ace",
            "at": at,
            "name": name,
            "content": content,
            "entry": carrier,
        }

    entries = [entry("add_entry", list(CHANGE_WORDS)), entry("add_entry", list(CHANGE_WORDS))]
    first = [
        record("add_entry", "justification", "one", 0),
        record("add_entry", "log-entry", "added one", 0),
    ]
    second = [
        record("add_entry", "justification", "two", 1),
        record("add_entry", "log-entry", "added two", 1),
    ]
    assert carried_by(entries, first + second) == [(entries[0], first), (entries[1], second)]
    # each record is paired by the `entry` it names (its position in the entries, from 0), which must be a
    # valid index and agree with the positional rule
    for wrong in (1, 2, -1, None, True, "0"):
        named = [{**first[0], "entry": wrong}, *first[1:], *second]
        with pytest.raises(AssertionError):
            carried_by(entries, named)


def test_the_glossary_block_holds_the_terms_of_the_package():
    """The glossary block appended by B5 (WP6b-2 D-6): each term once, a top-level key with a sense."""
    text = GLOSSARY.read_text(encoding="utf-8")
    terms = ("pairing matrix", "evidence mapping", "name map", "sign-off coupling", "finish line")
    for term in terms:
        assert len(re.findall(rf"^{re.escape(term)}: \S", text, re.MULTILINE)) == 1, term
