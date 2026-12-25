"""PC-3: a pairing that names a status field other than `status` is judged by the surface as by the base.

The synthetic pairing (`synthetic_kit`) is installed with the status field of its one status-bearing type
named `mood`, and a judge that reads each record's status through the state it is given (`status_of`): a
record whose status it cannot read is a hard finding, and a record in the status `swarmed` is a soft one. Where
the surface judges a state itself, it must give the judge the pairing's status fields, as the base's step does:

- the first state (`start`, from a seed) and every admission (`snapshot`, `migrate`) are judged by the pairing;
- a snapshot keeps the findings of the state it holds, so a status read through the wrong field shows there;
- a reader, and a migration part, are given the state read as the pairing reads it.

Each is run through the MCP adapter and the command line, and a record that holds a `status` key beside no
`mood` is a state the pairing refuses (a field called `status` that is not listed is domain content).
"""

from __future__ import annotations

import dataclasses
import io
import json
from collections.abc import Iterable
from typing import Any

import anyio
import pytest
import synthetic_kit as sk
from byoo_surface.cli import main as cli_main
from byoo_surface.layer.bundle import installed_of
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.migrate import Carried, Revised
from byoo_surface.layer.registry import Installed
from byoo_surface.mcp import sdk
from byoo_surface.mcp.server import Service
from surface_kit import surface

from byoo.process import StatusScheme
from byoo.step import Finding, TrialCopy, WholeJudge

N = sk.NAMES
FIELD = "mood"
INSTANCE = "hives-1"
PATHS = ("mcp", "cli")


def hive(mood: str | None = "quiet", **extra: Any) -> dict[str, Any]:
    out: dict[str, Any] = {"type": N["hive"], N["queens"]: 1, N["hue"]: "amber", **extra}
    if mood is not None:
        out[FIELD] = mood
    return out


def judge() -> WholeJudge:
    def findings(copy: TrialCopy) -> Iterable[Finding]:
        for name, rec in sorted(copy.records.items()):
            if rec.get("type") != N["hive"]:
                continue
            status = copy.status_of(name)
            if status not in (N["quiet"], N["busy"], N["swarmed"]):
                yield Finding(
                    "constraint", "hive-mood", name, N["halt"], "hard", "no readable status", FIELD
                )
            if status == N["swarmed"]:
                yield Finding("constraint", "hive-swarmed", name, N["hint"], "soft", "swarmed")

    return WholeJudge(findings)


class Marks:
    """The marks part: the record `r1` is an interpretation resting on `h1` and claiming that `h2` is swarmed."""

    def flag(self, name: str, record: Any) -> None:
        return None

    def working(self, name: str, record: Any) -> None:
        return None

    def deliverable(self, name: str, record: Any) -> bool:
        return True

    def grounds(self, name: str, record: Any) -> tuple[str, ...] | None:
        return tuple(record["grounds"]) if "grounds" in record else None

    def claim(self, name: str, record: Any, copy: TrialCopy) -> bool | None:
        if "grounds" not in record:
            return None
        return copy.status_of("h2") == N["swarmed"]


def installed(name: str = sk.KIND, version: int = 1, **changes: Any) -> Installed:
    """The synthetic pairing with its status set naming the field `mood`, and the judge above."""
    base = sk.bundle(N, name)
    process = base.pairing.process
    (scheme,) = process.status_schemes
    named = dataclasses.replace(scheme, status_field=FIELD)
    assert isinstance(named, StatusScheme)
    pairing = dataclasses.replace(
        base.pairing, process=dataclasses.replace(process, status_schemes=(named,))
    )
    seeds = {
        "two": lambda: TrialCopy(N["meadow"], {"h1": hive(), "h2": hive(N["swarmed"])}),
        "bare": lambda: TrialCopy(N["meadow"], {}),
        "decoy": lambda: TrialCopy(N["meadow"], {"h1": hive(None, status=N["quiet"])}),
    }
    bundle = dataclasses.replace(
        base,
        pairing=pairing,
        judge=judge(),
        seeds=seeds,
        versions={"process": f"{name}-process {version}", "domain": f"{name}-domain {version}"},
        **changes,
    )
    got = installed_of(bundle)
    assert isinstance(got, Installed), got
    return got


def claim(subject: str) -> Claim:
    return Claim(LOCAL, subject)


def surface_of(*pairings: Installed):
    bindings = [
        Binding(INSTANCE, LOCAL, s, actor=s.capitalize(), role=N[sk.ROLE_OF[s]])
        for s in ("ana", "bo", "bot")
    ]
    return surface(*pairings, bindings=bindings)


def mcp_call(s, name: str, args: dict[str, Any]) -> dict[str, Any]:
    service = Service(s, INSTANCE, sk.KIND, identity=lambda _bearer: claim("ana"))

    async def go():
        async with sdk.memory_client(service.server()) as client:
            return await client.call_tool(name, args)

    return anyio.run(go).structured


def cli_call(s, name: str, args: dict[str, Any]) -> dict[str, Any]:
    out = io.StringIO()
    group, _, op = name.partition(".")
    argv = ["--instance", INSTANCE, "--actor", "ana"]
    argv += [group, op] if group in ("act", "read") else [op]
    argv += ["--arguments-json", json.dumps(args), "--json"]
    cli_main.main(argv, environ={}, build=lambda config, open_store: s, out=out)
    return json.loads(out.getvalue())


def call(path: str, s, name: str, args: dict[str, Any]) -> dict[str, Any]:
    return (mcp_call if path == "mcp" else cli_call)(s, name, args)


def start(path: str, s, seed: str) -> dict[str, Any]:
    args = {"entry": sk.KIND, "justification": "the first state", "seed": seed}
    return call(path, s, "surface.start", args)


def started_bare(path: str, *pairings: Installed):
    """A surface whose instance holds two hives (one swarmed), landed by the base's step from an empty start.
    The pairing installed first is the instance's; `installed()` when none is given. A third record, `r1`, rests
    on `h1` (an interpretation, for the marks part)."""
    s = surface_of(*(pairings or (installed(),)))
    assert start(path, s, "bare")["outcome"] == "result"
    held = (("h1", hive(N["quiet"])), ("h2", hive(N["swarmed"])), ("r1", hive(grounds=["h1"])))
    for name, record in held:
        args = {"mode": "land", "params": {"name": name, N["hive"]: record}}
        got = call(path, s, "act." + N["found_hive"], args)
        assert got["outcome"] == "result", got
    return s


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_seed_whose_status_is_in_the_named_field_is_admitted(path):
    got = start(path, surface_of(installed()), "two")
    assert got["outcome"] == "result", got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_seed_with_a_status_only_in_a_field_the_pairing_does_not_name_is_refused(path):
    got = start(path, surface_of(installed()), "decoy")
    assert got["outcome"] != "result", got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_snapshot_is_admitted_and_keeps_the_findings_read_through_the_named_field(path):
    s = started_bare(path)
    taken = call(path, s, "surface.snapshot", {"name": "s1", "justification": "before"})
    assert taken["outcome"] == "result", taken
    read = call(path, s, "surface.snapshot-read", {"name": "s1"})
    assert read["outcome"] == "result", read
    ids = sorted(f["id"] for f in read["value"]["findings"])
    assert ids == ["hive-swarmed"], read


def revision(**changes: Any) -> Revised:
    return Revised.of(installed("hives-2", 2), **changes)


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_migration_is_judged_under_the_revision_s_named_field(path):
    s = started_bare(path, installed(), revision())
    args = {"revision": "hives-2", "justification": "the revision"}
    looked = call(path, s, "surface.migrate-look", {"revision": "hives-2"})
    assert looked["outcome"] == "result", looked
    got = call(path, s, "surface.migrate", args)
    assert got["outcome"] == "result", got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_migration_part_is_given_the_state_read_through_the_named_field(path):
    seen: list[Any] = []

    def carry(state: TrialCopy) -> Carried:
        seen.append(state.status_of("h2"))
        return Carried(TrialCopy(state.stage, dict(state.records)))

    s = started_bare(path, installed(), revision(migrations=carry))
    got = call(path, s, "surface.migrate", {"revision": "hives-2", "justification": "the revision"})
    assert got["outcome"] == "result", got
    assert seen and set(seen) == {N["swarmed"]}


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_reader_is_given_the_state_read_through_the_named_field(path):
    def swarmed(copy: TrialCopy) -> list[str]:
        return sorted(n for n in copy.records if copy.status_of(n) == N["swarmed"])

    s = started_bare(path, installed(readers={N["census"]: swarmed}))
    got = call(path, s, "read." + N["census"], {})
    assert got["outcome"] == "result", got
    assert got["value"]["answer"] == ["h2"], got


def marked() -> Installed:
    return installed(marks=Marks())


@pytest.mark.parametrize("path", PATHS)
def test_PC3_the_findings_are_the_base_s_findings_of_a_state_read_through_the_named_field(path):
    s = started_bare(path, marked())
    got = call(path, s, "surface.findings", {})
    assert got["outcome"] == "result", got
    assert sorted(f["finding"]["id"] for f in got["value"]["findings"]) == ["hive-swarmed"], got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_the_outstanding_findings_are_those_of_a_state_read_through_the_named_field(path):
    s = started_bare(path, marked())
    got = call(path, s, "surface.outstanding", {})
    assert got["outcome"] == "result", got
    open_ids = sorted(f["finding"]["id"] for f in got["value"]["findings"])
    assert open_ids == ["hive-swarmed"], got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_a_claim_is_judged_on_a_state_read_through_the_named_field(path):
    s = started_bare(path, marked())
    got = call(path, s, "surface.stale", {})
    assert got["outcome"] == "result", got
    assert got["value"]["unsupported"] == [], got


@pytest.mark.parametrize("path", PATHS)
def test_PC3_the_deliverable_presents_an_interpretation_whose_claim_holds_as_current(path):
    s = started_bare(path, marked())
    got = call(path, s, "surface.deliverable", {})
    assert got["outcome"] == "result", got
    by_name = {r["name"]: r for r in got["value"]["records"]}
    assert by_name["r1"]["current"] is True, got


def test_PC3_the_export_reading_keeps_the_findings_and_the_currency_of_a_state_read_through_the_named_field():
    from byoo_surface.export.reading import take
    from byoo_surface.layer import promote

    s = started_bare("mcp", marked())
    reading = take(s.session(claim("ana"), INSTANCE), promote.deliverable)
    assert sorted(r.finding.id for r in reading.findings) == ["hive-swarmed"]
    assert reading.not_current == {}
