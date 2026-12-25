"""R-19 (mission D-11, R-15): the worked instances, SCAT (heavy) and ANT (light), each set, operated and
exported end to end through the MCP adapter in the hosted form and through the command line, with a record of
the run (`docs/surface/worked.md`).

Each worked instance runs one scenario twice: once hosted (the MCP adapter over streamable HTTP on a free local
port, a test token hook, the command line's blocking client for every call, the git store behind the service
with the pairing's own form, and the exporter attached to the service's after-write hook), and once through the
command line in local mode (one in-process invocation per command, each opening the same git store root and
attaching the same exporter, as an operator's surface would). Each step's outcome is normalised (no version,
handle, time or path) and the two forms must agree step for step, and on the state and the product reached.

The record is generated here: `docs/surface/worked.md` must equal, byte for byte, what this module renders
from the run; `BYOO_WRITE_WORKED=1` writes it. The data are synthetic: SCAT's small test seed, and ANT's own
worked case `hotel-keys` from the entry's snapshot of ant-rdf (CC-BY-4.0, credited in the snapshot's notice).
"""

from __future__ import annotations

import io
import json
import os
from pathlib import Path
from typing import Any

import pytest
from byoo_surface.cli import local
from byoo_surface.cli import main as cli_main
from byoo_surface.export.build import Exporter
from byoo_surface.layer import catalogue
from byoo_surface.layer.identity import LOCAL, Claim
from byoo_surface.mcp import sdk
from byoo_surface.stores.git import GitStore
from forms_kit import ANT_BUNDLE, SCAT_BUNDLE
from surface_kit import ANA, ROLES, ROOT
from test_hosted_git import hosted

DOC = ROOT / "docs" / "surface" / "worked.md"
WRITE = os.environ.get("BYOO_WRITE_WORKED") == "1"

FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
DESK = "https://w3id.org/ant/cases/hotel-keys/actant/desk"
INGEST = {
    "source": "notes",
    "candidates": {
        DESK: {
            "type": "Actant",
            "fields": {"label": ["Front desk"], "description": ["Where a guest leaves the key."]},
            "scope": {"case": "hotel-keys"},
        }
    },
    "records": [DESK],
}
TRIAL = "<the trial above>"


def scat_reader() -> str:
    (reader,) = SCAT_BUNDLE.pairing.readers
    return catalogue.operation_name(reader).removeprefix(catalogue.READ)


# Each step: (subject, operation, arguments). `TRIAL` stands for the handle of the last trial.
SCENARIOS: dict[str, list[tuple[str, str, dict[str, Any]]]] = {
    "scat": [
        ("ana", "surface.start", {"entry": "scat", "justification": "the first state", "seed": "small"}),
        ("ana", "act.stub", {"mode": "land", "params": {"name": "concerns/c2.md", "type": "concern"}}),
        ("bot", "act.record_edge", {"mode": "land", "params": {"record": "narratives/n1.md", "node": "c2"}}),
        ("ana", "act.set_status", {"mode": "land", "signature": "Ana signs", "params": {"record": "concerns/c1.md", "to": "draft"}}),
        ("bot", "act.set_status", {"mode": "land", "signature": "Bot", "params": {"record": "narratives/n1.md", "to": "done"}}),
        ("bo", "act.set_status", {"mode": "land", "params": {"record": "concerns/c2.md", "to": "done"}}),
        ("bo", "read." + "<reader>", {}),
        ("ana", "surface.snapshot", {"name": "first-pass", "justification": "the coding so far"}),
        ("bo", "surface.findings", {}),
    ],
    "ant": [
        ("ana", "surface.start", {"entry": "ant", "justification": "the first state", "seed": "hotel-keys"}),
        ("bot", "act.edit_record", {"mode": "land", "params": {"name": FOB, "fields": {"label": ["A brass fob"]}}}),
        ("bot", "act.ingest", {"mode": "trial", "params": INGEST}),
        ("ana", "act.ingest", {"mode": "land", "trial": TRIAL, "confirmation": "yes, these"}),
        ("bot", "act.waive", {"mode": "land", "justification": "w", "params": {"record": FOB}}),
        ("ana", "surface.snapshot", {"name": "first-pass", "justification": "the case so far"}),
        ("bo", "surface.findings", {}),
    ],
}  # fmt: skip
BUNDLES = {"scat": SCAT_BUNDLE, "ant": ANT_BUNDLE}
FORMS = {
    "scat": "SCAT's pages (the form `markdown-front-matter`, `scat_tools.pairing.FORM`)",
    "ant": "ANT's Turtle (the form `rdf-turtle`, `ant_entry.cases.FORM`)",
}
TOKENS = {"ana": "t-ana", "bo": "t-bo", "bot": "t-bot"}


def steps(kind: str) -> list[tuple[str, str, dict[str, Any]]]:
    reader = "read." + scat_reader() if kind == "scat" else None
    return [(w, reader if op == "read.<reader>" else op, a) for w, op, a in SCENARIOS[kind]]


def with_trial(arguments: dict[str, Any], handle: str | None) -> dict[str, Any]:
    return {k: (handle if v == TRIAL else v) for k, v in arguments.items()}


# ---- normalising an outcome ---------------------------------------------------------------------------


def normal(op: str, encoded: dict[str, Any]) -> dict[str, Any]:
    """What a step shows, with nothing that differs between runs: the outcome, a refusal's kind, a landing's
    touched records and attachments, a trial's changes, a read's size."""
    out: dict[str, Any] = {"outcome": encoded["outcome"]}
    if encoded["outcome"] != "result":
        out["kind"] = encoded["kind"]
        return out
    value = encoded.get("value")
    if isinstance(value, dict) and "landing" in value:
        landing = value["landing"]
        out["touched"] = sorted(landing.get("touched", []))
        out["attachments"] = sorted(landing["entry"].get("attachments", []))
        out["not current"] = len(value.get("not_current", []))
    elif isinstance(value, dict) and "handle" in value:
        trial = value.get("trial", {})
        out["trial touches"] = sorted(trial.get("touched", []))
        out["pending"] = sorted(trial.get("pending_attachments", []))
    elif isinstance(value, dict) and "findings" in value:
        out["findings"] = len(value["findings"])
    elif op.startswith(("surface.start", "surface.snapshot")):
        out["admitted"] = True
    else:
        out["read"] = type(value).__name__
    return out


def handle_of(encoded: dict[str, Any]) -> str | None:
    value = encoded.get("value")
    return value.get("handle") if isinstance(value, dict) else None


# ---- the product, as the operator reads it --------------------------------------------------------------


def product_summary(exporter: Exporter, instance: str) -> dict[str, Any]:
    """The current product of `instance`: its outputs, the records it holds and its triples, and the state's
    digest the manifest states (a digest of X_D: equal for equal data)."""
    from rdflib import Graph

    folder = exporter.current(instance)
    assert folder is not None, instance
    manifest = json.loads((folder / "manifest.json").read_bytes())
    graph = Graph().parse(data=(folder / "product.ttl").read_bytes().decode(), format="turtle")
    return {
        "outputs": sorted(p.name for p in folder.iterdir()),
        "triples": len(graph),
        "digest": str(manifest.get("digest", ""))[:16],
        "manifest keys": sorted(manifest),
    }


# ---- the two forms --------------------------------------------------------------------------------------


def run_hosted(kind: str, tmp: Path) -> tuple[list, dict, dict]:
    """The scenario through the MCP adapter, hosted: every call over streamable HTTP with a token."""
    store = GitStore(tmp / "hosted" / "repos")
    instance = f"{kind}-worked"
    exporter_box: list[Exporter] = []

    def attach(s):
        ex = Exporter(s, ANA, tmp / "hosted" / "products")
        ex.attach(s)
        exporter_box.append(ex)

    record = []
    with hosted(kind, store, instance, attach=attach) as url:
        listed = sdk.client(url, "t-ana").operations()
        handle = None
        for who, op, args in steps(kind):
            got = sdk.client(url, TOKENS[who]).call(op, with_trial(args, handle))
            handle = handle_of(got) or handle
            record.append((who, op, normal(op, got)))
        state = sdk.client(url, "t-bo").call("surface.state", {})
        trajectory = sdk.client(url, "t-bo").call("surface.trajectory", {})
    counts = {
        "operations offered": len(listed),
        "records": len(state["value"]["records"]),
        "trajectory entries": len(trajectory["value"]["entries"]),
    }
    return record, counts, product_summary(exporter_box[0], instance)


def run_cli(kind: str, tmp: Path) -> tuple[list, dict, dict]:
    """The scenario through the command line, local mode: one invocation per command over one store root."""
    instance = f"{kind}-worked"
    bindings = tmp / "cli" / "bindings.json"
    bindings.parent.mkdir(parents=True)
    rows = [
        {"instance": instance, "subject": s, "actor": s.capitalize(), "role": r}
        for s, r in zip(("ana", "bo", "bot"), ROLES[kind], strict=True)
    ]
    bindings.write_text(json.dumps({"bindings": rows}))
    products = tmp / "cli" / "products"
    exporters: list[Exporter] = []

    def build(config, open_store):
        s = local.build(config, open_store)
        ex = Exporter(s, Claim(LOCAL, "ana"), products)
        ex.attach(s)
        exporters.append(ex)
        return s

    head = [
        "--instance", instance,
        "--installed", f"forms_kit:{kind.upper()}_BUNDLE",
        "--bindings", str(bindings),
        "--store", str(tmp / "cli" / "repos"),
    ]  # fmt: skip

    def cli(who: str, *argv: str) -> dict[str, Any]:
        out = io.StringIO()
        cli_main.main(
            [*head, "--actor", who, *argv, "--json"],
            environ={},
            build=build,
            open_store=lambda root: GitStore(root),
            out=out,
        )
        return json.loads(out.getvalue())

    described = cli("ana", "describe", "--entry", kind)
    record = []
    handle = None
    for who, op, args in steps(kind):
        group, _, name = op.partition(".")
        command = [group, name] if group in ("act", "read") else [name]
        got = cli(who, *command, "--arguments-json", json.dumps(with_trial(args, handle)))
        handle = handle_of(got) or handle
        record.append((who, op, normal(op, got)))
    state = cli("bo", "state")
    trajectory = cli("bo", "trajectory")
    counts = {
        "operations offered": len(described["value"]["operations"]),
        "records": len(state["value"]["records"]),
        "trajectory entries": len(trajectory["value"]["entries"]),
    }
    return record, counts, product_summary(exporters[-1], instance)


# ---- the record -----------------------------------------------------------------------------------------

HEAD = """# The worked instances: a record of the run

Generated by `tests/surface/test_worked.py` (R-19; mission D-11, R-15), which fails if this file differs from
what it renders, byte for byte; `BYOO_WRITE_WORKED=1` rewrites it. Nothing here is a time, a version id, a
trial handle or a path, so the run is reproducible.

Each worked instance runs one scenario in two forms. **Hosted**: the MCP adapter served over streamable HTTP
on a local port with a test token hook (no account, no network beyond the machine), each call made with the
command line's blocking client and its own bearer token, the git store behind the service in the pairing's
own form, and the exporter attached to the service's after-write hook. **Command line**: local mode, one
invocation per command, each opening the same git store root and attaching the same exporter. Each step's
outcome is normalised; the two forms agree step for step, and on the state and the product reached.

The data are synthetic: SCAT's small test seed (two narratives and a concern), and ANT's worked case
`hotel-keys` from the entry's snapshot of ant-rdf, CC-BY-4.0, whose authors hold the credit (see
`packages/ant-entry/src/ant_entry/cases/NOTICE.md`).

The agentic instance is not run here: its process entry is not on this tree, so the agentic run moves to
WP6e's first pass, where mission R-15's agentic part is to be recorded as met (OD3 (a)).
"""


def render(kind: str, record: list, counts: dict, product: dict) -> str:
    title = {"scat": "SCAT (heavy)", "ant": "ANT (light)"}[kind]
    lines = [f"## {title}", "", f"X_D is kept in {FORMS[kind]}.", ""]
    lines += ["| # | who | operation | what it shows |", "|---|---|---|---|"]
    for i, (who, op, shown) in enumerate(record, 1):
        what = "; ".join(f"{k}: {json.dumps(v, ensure_ascii=False)}" for k, v in shown.items())
        lines.append(f"| {i} | {who} | `{op}` | {what.replace('|', '/')} |")
    lines += ["", "Reached, in both forms:", ""]
    lines += [f"- {k}: {v}" for k, v in counts.items()]
    lines += [f"- product {k}: {json.dumps(v)}" for k, v in product.items()]
    return "\n".join(lines) + "\n"


def run(kind: str, tmp: Path) -> str:
    hosted_run = run_hosted(kind, tmp)
    cli_run = run_cli(kind, tmp)
    assert hosted_run[0] == cli_run[0], (hosted_run[0], cli_run[0])  # step for step
    assert hosted_run[1] == cli_run[1]  # the same state, offer and trajectory size
    assert hosted_run[2] == cli_run[2]  # the same product
    return render(kind, *hosted_run)


@pytest.fixture(scope="module")
def runs(tmp_path_factory) -> dict[str, str]:
    return {k: run(k, tmp_path_factory.mktemp(k)) for k in ("scat", "ant")}


def doc(runs: dict[str, str]) -> str:
    return HEAD + "\n" + runs["scat"] + "\n" + runs["ant"]


def test_R19_scat_is_set_operated_and_exported_hosted_and_on_the_command_line(runs):
    text = runs["scat"]
    assert '`surface.start` | outcome: "result"' in text
    assert 'touched: ["concerns/c2.md"]' in text  # a landing through the hosted adapter
    assert "kind: " in text  # and a refusal of the base, passed through whole
    assert 'product outputs: ["manifest.json", "product.md", "product.ttl"]' in text


def test_R19_ant_is_set_operated_and_exported_hosted_and_on_the_command_line(runs):
    text = runs["ant"]
    assert 'trial touches: ["' + DESK + '"]' in text  # the dry run of the ingest
    assert 'touched: ["' + DESK + '"]' in text  # its landing on the person's second act
    assert 'touched: ["' + FOB + '"]' in text
    assert 'kind: "not-permitted"' in text  # the scribe may not waive
    assert 'product outputs: ["manifest.json", "product.md", "product.ttl"]' in text


def test_R19_the_record_of_the_run_is_the_committed_doc_byte_for_byte(runs):
    text = doc(runs)
    for word in ("T12:", "+00:00", str(ROOT), "/tmp", "/private/"):
        assert word not in text, word
    if WRITE:
        DOC.write_text(text)
    assert DOC.exists(), "docs/surface/worked.md is missing: run with BYOO_WRITE_WORKED=1"
    assert DOC.read_bytes() == text.encode()


def test_R19_the_agentic_instance_is_recorded_as_moved_not_claimed(runs):
    assert "agentic run moves to\nWP6e's first pass" in doc(runs)
