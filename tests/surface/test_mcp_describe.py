"""R-5 and R-6, the MCP adapter's half: the tools offered are the catalogue, rendered, and nothing else.

R-6: from a running service (the SDK's own client over its in-process streams), `tools/list` equals the
catalogue the layer derives for the pairing, for SCAT, ANT and the synthetic pairing: every tool with its
parameters and what it returns, readable back into the catalogue (`tools.specs`), and the same list
`surface.describe` returns, so a reference can be rendered from it.

R-5: the tools follow the declarations. A copy of a pairing with an action renamed, added or removed offers the
tools changed accordingly, with the surface's package unchanged; an operation the catalogue gains is offered
with no change to the adapter. The schema describes and never gates: no set of allowed values, pattern or
constant anywhere, no declared attachment in `required` (the base checks attachments), and the SDK's own input
check is off, so an ill-typed value still reaches the layer. The SDK is used by one module only.
"""

from __future__ import annotations

import ast
import dataclasses
import json
import re
import subprocess
import sys

import anyio
import pytest
from byoo_surface.layer import catalogue, wiring
from byoo_surface.mcp import sdk, tools
from byoo_surface.mcp.server import Service
from surface_kit import (
    ANA,
    PACKAGE,
    ROOT,
    bindings_for,
    kind_installed,
    package_digest,
    started,
    surface,
)

from byoo.process import Action, Attachment, Attribution, Effect

KINDS = ("crates", "scat", "ant")
GATES = {"enum", "pattern", "const", "oneOf", "anyOf", "allOf", "not", "format", "minLength"}
"""Schema keywords that would let a client or the SDK refuse a value before the base sees it."""
SDK_MODULES = ("mcp", "starlette", "uvicorn")
MCP_DIR = PACKAGE / "src" / "byoo_surface" / "mcp"


def _slug(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")


def service(installed, instance: str = "one") -> Service:
    s = surface(installed, bindings=bindings_for("crates", instance))
    return Service(s, instance, installed.name, identity=lambda _bearer: ANA)


def started_service(kind: str) -> Service:
    s, instance = started(kind)
    return Service(s, instance, identity=lambda _bearer: ANA)


def listed(svc: Service, *calls):
    """`tools/list` from a running service, and the answers to `calls` (name, arguments)."""

    async def go():
        async with sdk.memory_client(svc.server()) as client:
            got = await client.list_tools()
            return got, [await client.call_tool(n, a) for n, a in calls]

    return anyio.run(go)


@pytest.fixture(scope="module")
def three():
    return {k: kind_installed(k) for k in KINDS}


# ---- R-6: tools/list is the catalogue ---------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R6_tools_list_equals_the_catalogue(kind, three):
    pairing = three[kind].pairing
    got, (described,) = listed(service(three[kind]), ("surface.describe", {"entry": kind}))
    expected = catalogue.catalogue(pairing)
    assert tools.specs(got) == expected  # every tool, with its parameters and returns
    assert got == tools.tools(expected)
    # computed here from the declarations, independently of the catalogue
    names = [t["name"] for t in got]
    declared = [f"act.{_slug(a.name)}" for a in pairing.process.actions]
    declared += [f"read.{_slug(r)}" for r in pairing.readers]
    assert names[: len(declared)] == declared
    assert set(names[len(declared) :]) == {s.name for s in wiring.SPECS}
    # the same list `surface.describe` returns
    assert not described.is_error
    assert [o["name"] for o in described.structured["value"]["operations"]] == names


@pytest.mark.parametrize("kind", KINDS)
def test_R6_every_tool_states_its_parameters_and_what_it_returns(kind, three):
    got, _ = listed(service(three[kind]))
    for t, s in zip(got, catalogue.catalogue(three[kind].pairing), strict=True):
        assert list(t["inputSchema"]["properties"]) == [p.name for p in s.parameters], t["name"]
        for p in s.parameters:
            assert p.description in t["inputSchema"]["properties"][p.name]["description"]
        assert s.returns in t["description"]
        if s.source != (
            "generic",
            "export",
        ):  # the one that writes files, not state (tools.WRITES_FILES)
            assert t["annotations"]["readOnlyHint"] is (not s.changes_state)


def test_R6_a_listing_reads_back_whole_and_a_dropped_parameter_is_seen(three):
    got, _ = listed(service(three["crates"]))
    spec = tools.spec(got[3])
    assert spec == catalogue.catalogue(three["crates"].pairing)[3]
    short = dict(got[3])
    short["inputSchema"] = {**got[3]["inputSchema"], "properties": {}}
    assert tools.tools([spec])[0] != short


def test_R6_the_remote_client_gives_the_catalogue_as_data_and_the_encoded_outcome(three):
    from byoo_surface.layer import operations as ops
    from byoo_surface.layer.refusals import data, encode

    svc = started_service("crates")
    remote = sdk.memory_remote(svc.server())
    assert remote.operations() == data(catalogue.catalogue(three["crates"].pairing))
    call = ("act.excuse", {"mode": "land", "params": {}})
    got = remote.call(*call)
    expected = encode(ops.call(svc.surface, ANA, svc.instance, *call))
    assert got == json.loads(json.dumps(expected))
    assert {"kind", "found", "where", "required"} <= set(got) and got["outcome"] == "refused"


# ---- R-5: the tools follow the declarations ---------------------------------------------------------


def _with_actions(installed, actions, **changes):
    process = dataclasses.replace(installed.pairing.process, actions=tuple(actions), **changes)
    pairing = dataclasses.replace(installed.pairing, process=process)
    return dataclasses.replace(installed, pairing=pairing)


def test_R5_an_action_renamed_added_or_removed_changes_the_tools_and_not_the_package(three):
    before = package_digest()
    crates = three["crates"]
    acts = list(crates.pairing.process.actions)
    names = lambda inst: [t["name"] for t in listed(service(inst))[0]]
    base = names(crates)
    # renamed: the read action `weigh` becomes `heft`, in the always-admissible set too
    heft = [dataclasses.replace(acts[0], name="heft"), *acts[1:]]
    renamed = names(_with_actions(crates, heft, always_admissible=frozenset({"heft"})))
    assert "act.heft" in renamed and "act.weigh" not in renamed
    assert len(renamed) == len(base)
    # added: a further read action
    added = names(_with_actions(crates, [*acts, Action("count", Effect.READ)]))
    assert added[: len(acts) + 1] == [*base[: len(acts)], "act.count"]
    # removed
    removed = names(_with_actions(crates, acts[1:], always_admissible=frozenset()))
    assert removed == base[1:]
    assert package_digest() == before


def test_R5_an_operation_the_catalogue_gains_is_offered_with_no_change_to_the_adapter(
    monkeypatch, three
):
    extra = catalogue.Spec(
        "surface.gained",
        "An operation the catalogue gained.",
        (catalogue.Parameter("name", "text", False, "a name"),),
        "nothing",
        False,
        ("generic", "gained"),
    )
    svc = service(three["crates"])
    first, _ = listed(svc)
    assert tools.tool(extra) not in first
    monkeypatch.setattr(catalogue, "GENERIC_SPECS", (*catalogue.GENERIC_SPECS, extra))
    got, _ = listed(svc)  # the same running service: the catalogue is read, never a stored copy
    assert got[-1] == tools.tool(extra)


def _walk(node, path=()):
    if isinstance(node, dict):
        for k, v in node.items():
            yield path + (k,), k, v
            yield from _walk(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from _walk(v, path + (i,))


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_schema_describes_and_never_gates(kind, three):
    pairing = three[kind].pairing
    got, _ = listed(service(three[kind]))
    attachments = {
        f"act.{_slug(a.name)}": {at.name: at for at in a.attachments}
        for a in pairing.process.actions
    }
    words = set(pairing.process.stages) | {r.name for r in pairing.process.roles}
    for t in got:
        s = t["inputSchema"]
        gates = [p for p, k, _ in _walk(s) if k in GATES]
        assert not gates, (t["name"], gates)
        declared = attachments.get(t["name"], {})
        assert not set(s.get("required", ())) & set(declared), t["name"]
        assert set(declared) <= set(s["properties"])
        for name, at in declared.items():  # the requirement is stated, not enforced
            assert at.requirement.value in s["properties"][name]["description"]
            assert "type" not in s["properties"][name]
        for _, _, v in _walk(s):  # no declared stage or role name appears as a value to pick
            assert not (isinstance(v, list) and set(map(str, v)) & words and v != s.get("required"))
    required_attachments = [
        at
        for a in pairing.process.actions
        for at in a.attachments
        if at.requirement is Attribution.REQUIRED
    ]
    if kind != "scat":  # crates and ANT each declare a required attachment
        assert required_attachments


def test_R5_a_required_attachment_left_out_reaches_the_base(three):
    # `excuse` requires `words`; the call leaves it out, and the base, not the schema, refuses
    _, (got,) = listed(started_service("crates"), ("act.excuse", {"mode": "land", "params": {}}))
    assert got.is_error and got.structured["outcome"] == "refused"
    assert got.structured["kind"] == "declaration-unmet"


def test_R5_an_ill_typed_value_reaches_the_layer_not_the_sdk_s_check(three):
    _, (got,) = listed(started_service("crates"), ("act.pack", {"mode": 5, "params": "x"}))
    assert got.is_error and got.structured["kind"] == "surface:bad-arguments"
    assert "Input validation error" not in got.text


def test_R5_a_declared_attachment_is_not_required_even_when_marked_required():
    installed = kind_installed("crates")
    acts = list(installed.pairing.process.actions)
    must = Attachment("tag", Attribution.REQUIRED, lands=True)
    changed = _with_actions(installed, [*acts, Action("label", Effect.READ, attachments=(must,))])
    got, _ = listed(service(changed))
    (t,) = [t for t in got if t["name"] == "act.label"]
    assert "tag" in t["inputSchema"]["properties"]
    assert t["inputSchema"]["required"] == ["mode"]


# ---- the SDK in one module, and the vocabulary ------------------------------------------------------


def _imports(path):
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            yield from (a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            yield node.module


def test_R5_the_sdk_is_imported_by_one_module_only():
    users = sorted(
        str(p.relative_to(PACKAGE))
        for p in (PACKAGE / "src").rglob("*.py")
        if any(m.split(".")[0] in SDK_MODULES for m in _imports(p))
    )
    assert users == ["src/byoo_surface/mcp/sdk.py"]


def test_R4_the_mcp_adapter_passes_the_vocabulary_check():
    got = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_vocabulary.py"), "--base", str(MCP_DIR)],
        check=False,
        capture_output=True,
        text=True,
        cwd=ROOT,
    )
    assert got.returncode == 0, got.stdout + got.stderr
