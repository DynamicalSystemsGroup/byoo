"""R-5 (the synthetic pairing and the rename) and R-22: the surface is derived, not written.

A third pairing (`synthetic_kit`, `hives`), whose names share nothing with SCAT's or ANT's, is accepted by the
base on this tree (the four attributes, the written types, the waiver rule's parts), installed with no surface
code changed, and operated through both adapters (the MCP adapter, the command line) and the layer's library
call: the operations offered are exactly those its declarations give plus the generic operations, and for one
request set made under one identity in one role on each path the outcome is the same on every path and equals
the base's step called directly on the same state.

The rename: every declared name of the pairing (record type, fields, statuses, stages, roles, actions,
attachments, transitions, status changes, guard, check ids, tiers, reader and the waiver rule's parameters)
is replaced by a fresh one. The offered set, and every outcome of the request set on every path, is the
original's with the names replaced, and nothing else; the surface's package is byte for byte the same before
and after.

R-22 read as tests: no surface module imports either worked entry, and the test entries (`synthetic_kit`,
`forms_kit`) import nothing from the surface. R-1 and R-2 are the `git diff` checks of the base, the worked
entries and the baselines, run at each merge.
"""

from __future__ import annotations

import ast
import io
import json
import re
from typing import Any

import anyio
import pytest
import synthetic_kit as sk
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import catalogue, wiring
from byoo_surface.layer import operations as ops
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.refusals import refusal_fields
from byoo_surface.layer.registry import Installed, Registry
from byoo_surface.mcp import sdk, tools
from byoo_surface.mcp.server import Service
from surface_kit import PACKAGE, direct_step, kind_installed, package_digest, surface

from byoo.assembly.attributes import check_attributes
from byoo.assembly.tiers import check_tiers
from byoo.process import Refusal
from byoo.step import Landing, Trial, TrialCopy

SUBJECTS = ("ana", "bo", "bot")
LAST = "<last trial>"
GENERIC = frozenset(s.name for s in wiring.specs())


# ---- the synthetic pairing installed ----------------------------------------------------------------


def installed(n=sk.NAMES) -> Installed:
    got = installed_of(sk.bundle(n))
    assert isinstance(got, Installed), got
    return got


def claim(subject: str) -> Claim:
    return Claim(LOCAL, subject)


def bindings(n, instance: str) -> list[Binding]:
    return [
        Binding(instance, LOCAL, s, actor=s.capitalize(), role=n[sk.ROLE_OF[s]]) for s in SUBJECTS
    ]


def started(n=sk.NAMES, instance: str = "hives-1"):
    s = surface(installed(n), bindings=bindings(n, instance))
    got = ops.start(s.session(claim("ana"), instance), sk.KIND, "the first state", "two")
    assert type(got).__name__ == "Admitted", got
    return s, instance


def declared(pairing) -> set[str]:
    """Every name a pairing declares, as data: types and fields, statuses, stages, roles, actions,
    attachments, transitions, status changes, tiers, check ids and readers."""
    p, d = pairing.process, pairing.domain
    out = {r.name for r in p.roles} | set(p.stages) | ({p.unrecorded} - {None})
    out |= {a.name for a in p.actions} | {x.name for a in p.actions for x in a.attachments}
    out |= {t.id for t in p.transitions} | {c.id for c in p.status_changes}
    out |= {s for sc in p.status_schemes for s in sc.values}
    out |= {t.key for t in d.types} | {f.key for t in d.types for f in t.fields}
    out |= {c.id for c in d.constraints} | {t.name for t in pairing.tiers.tiers}
    out |= set(pairing.readers)
    return out


def derived(pairing) -> list[str]:
    """The operations the declarations give, computed here independently of the catalogue."""
    slug = lambda name: re.sub(r"[^A-Za-z0-9_-]+", "_", name).strip("_")
    return [
        *(f"act.{slug(a.name)}" for a in pairing.process.actions),
        *(f"read.{slug(r)}" for r in pairing.readers),
    ]


# ---- the request set ----------------------------------------------------------------------------------


def requests(n) -> list[tuple[str, str, str, dict, dict | None, str | None]]:
    """(subject, action, mode, attachments, params, trial), every declared name read from `n`."""
    plea = {n["rule"]: n["hive-hue"], n["record"]: "h2", "words": "the hue is coming"}
    return [
        ("ana", n["found_hive"], "land", {}, {"name": "h3", n["hive"]: sk.hive(n)}, None),
        ("bot", n["smoke"], "land", {}, {"record": "h1"}, None),
        ("ana", n["settle_all"], "land", {}, {"hives": {}}, None),
        ("ana", n["pardon"], "land", {}, {n["rule"]: n["hive-hue"], n["record"]: "h2"}, None),
        ("ana", n["pardon"], "land", {n["plea"]: plea}, {n["rule"]: n["hive-hue"], n["record"]: "h2"}, None),
        ("ana", n["rouse"], "land", {}, {"record": "h1", "to": n["busy"]}, None),
        ("bot", n["rouse"], "land", {}, {"record": "h2", "to": n["swarmed"]}, None),
        ("ana", n["carry"], "land", {}, {"to": "nowhere-declared"}, None),
        ("bo", n["found_hive"], "trial", {}, {"name": "h4", n["hive"]: sk.hive(n, hue=None)}, None),
        ("ana", n["found_hive"], "land", {}, None, LAST),
    ]  # fmt: skip


def arguments(mode, attachments, params, handle) -> dict[str, Any]:
    out: dict[str, Any] = {"mode": mode, **attachments}
    if params is not None:
        out["params"] = params
    if handle is not None:
        out["trial"] = handle
    return out


def masked(encoded: Any) -> Any:
    """An encoded outcome with what differs between twin runs by construction (trial handles, and the
    digests a state version is) replaced by placeholders."""
    text = json.dumps(encoded, sort_keys=True, default=str)
    text = re.sub(r"\b[0-9a-f]{40,64}\b", "<digest>", text)
    out = json.loads(text)

    def walk(v):
        if isinstance(v, dict):
            return {k: ("<handle>" if k in ("handle", "trial") else walk(x)) for k, x in v.items()}
        if isinstance(v, list):
            return [walk(x) for x in v]
        return v

    return walk(out)


def mcp_call(s, instance, subject, name, args) -> dict[str, Any]:
    service = Service(s, instance, identity=lambda _bearer: claim(subject))

    async def go():
        async with sdk.memory_client(service.server()) as client:
            return await client.call_tool(name, args)

    got = anyio.run(go)
    assert got.is_error == (got.structured["outcome"] != "result"), got  # an error result, or not
    return got.structured


def cli_call(s, instance, subject, name, args) -> dict[str, Any]:
    out = io.StringIO()
    group, _, op = name.partition(".")
    argv = ["--instance", instance, "--actor", subject]
    argv += [group, op] if group in ("act", "read") else [op]
    argv += ["--arguments-json", json.dumps(args), "--json"]
    cli_main.main(argv, environ={}, build=lambda config, open_store: s, out=out)
    return json.loads(out.getvalue())


def run_set(n) -> dict[str, list[Any]]:
    """The request set through the library, the MCP adapter and the command line, each on its own twin
    surface, and the base's step called directly; every outcome encoded and masked, by path."""
    surfaces = {path: started(n) for path in ("library", "mcp", "cli")}
    out: dict[str, list[Any]] = {"library": [], "mcp": [], "cli": [], "direct": []}
    handles: dict[str, str | None] = dict.fromkeys(surfaces)
    earlier: Trial | None = None
    lib_s, instance = surfaces["library"]
    for subject, action, mode, attachments, params, trial in requests(n):
        st = ops.state(lib_s.session(claim("ana"), instance))
        given = params if params is not None else (earlier.params if earlier else {})
        request = lib_s.session(claim(subject), instance).request(action, attachments, given)
        step = direct_step(
            lib_s.registry.lookup(sk.KIND).installed,
            TrialCopy(st.stage, dict(st.records)),
            st.version,
        )
        direct = step.trial(request) if mode == "trial" else step.land(request, earlier)
        name = catalogue.ACT + action
        for path, (s, _) in surfaces.items():
            args = arguments(mode, attachments, params, handles[path] if trial == LAST else None)
            if path == "library":
                got = ops.call(s, claim(subject), instance, name, args)
                encoded = tools.result(got).structured
            elif path == "mcp":
                encoded = mcp_call(s, instance, subject, name, args)
            else:
                encoded = cli_call(s, instance, subject, name, args)
            value = encoded.get("value")
            if isinstance(value, dict) and "handle" in value:
                handles[path] = value["handle"]
            out[path].append(masked(encoded))
        if isinstance(direct, Refusal):
            out["direct"].append(("refused", refusal_fields(direct)))
            assert lib_refusal(out["library"][-1]) == lib_refusal(masked(refusal_fields(direct))), (
                action
            )
        elif isinstance(direct, Trial):
            out["direct"].append(("tried", len(direct.changes), len(direct.findings)))
            earlier = direct
        else:
            assert isinstance(direct, Landing), direct
            out["direct"].append(("landed", direct.entry.action))
            assert out["library"][-1]["outcome"] == "result", (action, out["library"][-1])
    for path in ("mcp", "cli"):
        out[path + "-state"] = [
            masked(ops.state(surfaces[path][0].session(claim("ana"), instance)).records)
        ]
    out["library-state"] = [masked(ops.state(lib_s.session(claim("ana"), instance)).records)]
    return out


def lib_refusal(encoded: dict) -> dict:
    four = ("kind", "found", "where", "required")
    return {k: encoded[k] for k in four}


# ---- the synthetic pairing ----------------------------------------------------------------------------


def test_R5_the_synthetic_pairing_shares_no_name_with_scat_or_ant():
    mine = declared(sk.pairing()) - {sk.STATUS}  # the base's own key for a status
    for kind in ("scat", "ant"):
        theirs = declared(kind_installed(kind).pairing)
        assert not mine & theirs, (kind, mine & theirs)
    assert set(sk.NAMES) >= mine  # every declared name comes from the one table


def test_R5_the_synthetic_pairing_is_accepted_by_the_base_on_this_tree():
    for n in (sk.NAMES, sk.renamed()):
        p = sk.pairing(n)
        assert check_attributes(p.process, p.tiers) == ()  # RR-80, RR-81: four keys, each cited
        assert check_tiers(p.tiers, p.process) == ()  # RR-85: the waiver rule's parts resolve
        writing = [a for a in p.process.actions if a.effect.value in ("record", "status")]
        assert writing and all(a.writes for a in writing)  # RR-84: written types listed
        assert Registry([sk.bundle(n)]).accepted(sk.KIND).installed.pairing == p


def test_R5_the_synthetic_operation_list_is_derived_only_from_its_declaration():
    pairing = installed().pairing
    names = [s.name for s in catalogue.catalogue(pairing)]
    assert len(names) == len(set(names))
    assert names[: len(derived(pairing))] == derived(pairing)
    assert set(names) == set(derived(pairing)) | GENERIC
    # the generic part is the same for every pairing; the rest names only this pairing's declarations
    for kind in ("scat", "ant"):
        other = {s.name for s in catalogue.catalogue(kind_installed(kind).pairing)}
        assert other & GENERIC == set(names) & GENERIC
        theirs = declared(kind_installed(kind).pairing)
        own = [x.partition(".")[2] for x in names if x not in GENERIC]
        assert not set(own) & theirs, (kind, set(own) & theirs)


def test_R5_both_adapters_offer_the_synthetic_pairing_s_derived_set():
    s, instance = started()
    expected = [x.name for x in catalogue.catalogue(installed().pairing)]
    service = Service(s, instance, identity=lambda _b: claim("ana"))

    async def listed():
        async with sdk.memory_client(service.server()) as client:
            return await client.list_tools()

    assert [t["name"] for t in anyio.run(listed)] == expected
    out = io.StringIO()
    status = cli_main.main(
        ["describe", "--entry", sk.KIND, "--json"],
        environ={},
        build=lambda config, open_store: s,
        out=out,
    )
    assert status == 0
    described = json.loads(out.getvalue())["value"]["operations"]
    assert [o["name"] for o in described] == expected


def test_R5_the_synthetic_request_set_has_one_outcome_on_every_path():
    got = run_set(sk.NAMES)
    assert got["library"] == got["mcp"] == got["cli"]
    assert got["library-state"] == got["mcp-state"] == got["cli-state"]
    kinds = {d[1]["kind"] for d in got["direct"] if d[0] == "refused"}
    assert len(kinds) >= 2, kinds
    assert any(d[0] == "landed" for d in got["direct"])
    assert any(d[0] == "tried" for d in got["direct"])


def test_R5_no_surface_module_imports_a_worked_entry():
    for path in sorted((PACKAGE / "src").rglob("*.py")):
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            for m in names:
                assert not m.startswith(("scat_tools", "ant_entry")), (path, m)


# ---- the rename -----------------------------------------------------------------------------------------


def normal(value: Any) -> Any:
    """`value` as plain data, with a text that holds a JSON object (a landing's parameters, as the step
    keeps them) read and written again with its keys sorted, so that key order is not compared."""
    if isinstance(value, dict):
        return {k: normal(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [normal(v) for v in value]
    if isinstance(value, str) and value.startswith("{"):
        try:
            return json.dumps(normal(json.loads(value)), sort_keys=True)
        except ValueError:
            return value
    return value


def back(value: Any, table: dict[str, str]) -> Any:
    """`value` with every fresh name of `table` turned back into the name it replaced."""
    inverse = {v: k for k, v in table.items()}
    text = json.dumps(value, sort_keys=True)
    text = re.sub("|".join(map(re.escape, inverse)), lambda m: inverse[m.group(0)], text)
    return normal(json.loads(text))


def test_R5_the_rename_replaces_every_declared_name():
    table = sk.renamed()
    original = declared(sk.pairing()) - {sk.STATUS}  # the base's own key for a status
    fresh = declared(sk.pairing(table)) - {sk.STATUS}
    assert not original & fresh
    assert {table[x] for x in original} == fresh
    for x in fresh:
        assert not any(o in x for o in original), x  # no fresh name hides an original one


def test_R5_a_renamed_pairing_offers_the_renamed_set_with_no_surface_change():
    before = package_digest()
    table = sk.renamed()
    one = catalogue.catalogue(installed().pairing)
    two = catalogue.catalogue(installed(table).pairing)
    assert [s.name for s in one] != [s.name for s in two]
    assert back([tools.tool(s) for s in two], table) == [tools.tool(s) for s in one]
    assert package_digest() == before


def test_R5_a_renamed_pairing_behaves_the_same_modulo_the_names_on_every_path():
    before = package_digest()
    table = sk.renamed()
    original, fresh = run_set(sk.NAMES), run_set(table)
    assert fresh != original  # the names are seen in the outcomes
    assert back(fresh, table) == normal(json.loads(json.dumps(original)))
    assert package_digest() == before


# ---- R-22 -------------------------------------------------------------------------------------


@pytest.mark.parametrize("module", ["synthetic_kit.py", "forms_kit.py"])
def test_R22_the_test_entries_import_nothing_from_the_surface(module):
    tree = ast.parse((PACKAGE.parents[1] / "tests" / "surface" / module).read_text())
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            found.add(node.module or "")
        elif isinstance(node, ast.Import):
            found.update(a.name for a in node.names)
    assert not any(m.startswith("byoo_surface") for m in found), found
