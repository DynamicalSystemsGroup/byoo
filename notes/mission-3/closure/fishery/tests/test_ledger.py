"""WP36-E4: the ledger and the logs through the node; each test names its clause or item.

Two runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the ledger sequence on the logging carrier, and E1b's season through the
worker under (g) with its replay. Three tests need no node: a sink that fails, the slot's refusals at
assembly, and ``spec/``'s provenance for a declared kind (E4-G1).
"""

import dataclasses
import json

import ledger as lg
import pytest
from functional import base as ex

ap = lg.ap


@pytest.fixture(scope="module")
def run():
    _, rows, lines, status, app, said = lg.on_node()
    return rows, lines, status, app.run.ledger, said


def of(zs, kind):
    return [z for z in zs if z.env.kind == kind]


def test_c_b3_8_c_b3_9_each_chain_of_the_committed_entries_holds_through_the_node(run):
    """A case's chain and the chain of no case, each from its first entry, each head its last; the
    assessment and the refusal at entry (M3's record) in the chain of no case; with the custodian's
    anchors the check meets each. The node differs from ``spec/`` only in F-4's known lines."""
    _, lines, status, zs, _ = run
    assert status == 0, "\n".join(lines)
    held = lg.chains(zs)
    assert set(held) == {"bay", None} and [len(held["bay"]), len(held[None])] == [10, 2]
    assert [z.env.kind for z in held[None]] == ["measurement", "refusal"]
    anchors = {c: v[-1].env.hash for c, v in held.items()}
    assert all(v == ex.Chain(True, None, True) for v in lg.checked(zs, anchors).values())
    bent = [*zs[:3], dataclasses.replace(zs[3], payload={"decision": None}), *zs[4:]]
    assert lg.checked(bent)["bay"] == ex.Chain(False, 3)  # altered: its position, no content


def remade(line, change):
    """An export line remade from altered content: its text, hash and id all consistent."""
    r = json.loads(line)
    text = change(r["text"])
    h = lg.hashlib.sha256(text.encode()).hexdigest()
    return json.dumps(r | {"text": text, "hash": h, "id": f"z-{h[:16]}"}, sort_keys=True)


def test_c_b3_9_the_export_checked_with_no_byoo_code_names_the_first_failure(run):
    """EV-19's export, one JSON line per entry, and its reader (``json``, ``hashlib``): it agrees with
    ``spec/``'s check, and shows an altered, dropped, repeated or reordered entry at the bay chain's
    position; a remade last entry shows only against an anchor."""
    zs, export = run[3], lg.exported(run[3])
    assert lg.check_export(export) == lg.checked(zs)
    bay = [k for k, z in enumerate(zs) if z.env.case == "bay"]
    altered = [*export]
    altered[bay[3]] = altered[bay[3]].replace("not permissible", "permissible")
    assert lg.check_export(altered)["bay"] == ex.Chain(False, 3)
    assert lg.check_export([x for k, x in enumerate(export) if k != bay[2]])["bay"].position == 2
    twice = [*export[: bay[2] + 1], export[bay[2]], *export[bay[2] + 1 :]]
    assert lg.check_export(twice)["bay"].position == 3
    swapped = [*export]
    swapped[bay[1]], swapped[bay[2]] = swapped[bay[2]], swapped[bay[1]]
    assert lg.check_export(swapped)["bay"].position == 1
    last = [*export[:-1], remade(export[-1], lambda t: t.replace("17.0", "99.0"))]
    assert lg.check_export(last)["bay"].ok
    anchor = {"bay": zs[bay[-1]].env.hash}
    assert lg.check_export(last, anchor)["bay"] == ex.Chain(False, 9, False)
    at = {c: v[-1].env.hash for c, v in lg.chains(zs).items()}
    assert lg.check_export(export, at) == lg.checked(zs, at)
    assert lg.check_export(export, {**at, "bay": None}) == lg.checked(zs, {**at, "bay": None})
    assert lg.check_export([export[k] for k in bay], at)[None] == ex.check_chain([], at[None])
    bent = [*zs[:3], dataclasses.replace(zs[3], payload={}), *zs[4:]]
    assert lg.check_export(altered, at)["bay"] == lg.checked(bent, at)["bay"]
    gone = [*altered[: bay[4]], altered[bay[4]].replace('"id"', '"ids"'), *altered[bay[4] + 1 :]]
    assert lg.check_export(gone)[("export",)] == ex.Chain(False, bay[4])  # after a failure too


BAD = {  # a line the reader cannot read; "shown": a kind, case or provenance unlike its text
    "not JSON": lambda x: "not json",
    "a JSON non-object": lambda x: "[1]",
    "no id": lambda x: x.replace('"id"', '"ids"'),
    "non-canonical text": lambda x: remade(x, lambda t: "[]"),
    "an unhashable case": lambda x: remade(x, lambda t: t.replace('"bay"]', '["bay"]]', 1)),
    "a surrogate": lambda x: x.replace("bay", "\\ud800"),
    "deep nesting": lambda x: "[" * 100_000 + "]" * 100_000,
    "None": lambda x: None,
    "shown kind": lambda x: x.replace('"kind": "', '"kind": "x'),
    "shown case": lambda x: x.replace('"case": "', '"case": "x'),
    "shown provenance": lambda x: x.replace('"provenance": "', '"provenance": "x'),
}


@pytest.mark.parametrize("name", BAD)
def test_c_b3_9_the_export_s_reader_refuses_a_malformed_line_at_its_place(run, name):
    """The 09:55 rule: a line the reader cannot read is refused at its place, never a crash."""
    zs, export = run[3], lg.exported(run[3])  # the bay's entries first: line 2 is its third
    found = lg.check_export([*export[:2], BAD[name](export[2]), *export[3:]])
    shown = "shown" in name and lg.checked(zs) | {"bay": ex.Chain(False, 2)}
    assert found == (shown or {("export",): ex.Chain(False, 2)})


def test_c_k5_the_process_rules_log_the_process_state_through_the_node(run):
    """C-K5.4: a stage change, a landing and a restock log the case's position before the move and the
    event's payload, and no fact; C-K5.5: the survey's kind, declared with no trigger, is not logged."""
    zs = run[3]
    staged = of(zs, "staged")
    assert (staged[0].payload["stage"], staged[0].payload["from"]) == ("open", None)
    assert staged[1].payload["stage"] == "closed" and staged[1].payload["from"].stage == "open"
    assert set(of(zs, "landed")[0].payload) == {"haul", "position", "from"}
    assert set(of(zs, "restocked")[0].payload) == {"amount", "position", "from"}
    assert not of(zs, "surveyed") and run[0][-1][0][:3] == ["admitted", [], "applied"]
    assert all(z.env.provenance == "actuated" for k in ("staged", "landed") for z in of(zs, k))


def test_c_k6_the_domain_rule_logs_the_fact_actuated_or_observed_through_the_node(run):
    """C-K6.4 and C-K6.6: each stock entry holds the stock alone; a write byoo actuated is logged
    actuated, and the outside change to 12 the census reports is logged observed."""
    seen = of(run[3], "stock_seen")
    assert all(set(z.payload) == {"stock"} for z in seen)
    said = [(z.env.provenance, z.payload["stock"]) for z in seen]
    assert said[0] == ("actuated", 40.0) and ("observed", 12.0) in said
    assert ("actuated", 12.0) in said  # the restock, on the stock it read


def test_wp37_n1_each_assessment_is_recorded_with_its_versions_through_the_node(run):
    """The base's measurement, named directly by the slot (C-P4.2): the metric vector and the versions
    in force, the vector's with them (C-B3.3); every other entry carries the game's version."""
    (m,) = of(run[3], "measurement")
    assert m.env.case is None and m.env.provenance == "actuated" and "y" in m.payload
    assert m.env.versions == {"extended fishery": "1", "metric vector": ap.d.VECTOR_VERSION}
    assert all(z.env.versions == lg.VERSIONS for z in run[3] if z is not m)


def test_c_b3_16_c_b3_17_one_line_per_call_to_the_sink_through_the_node(run):
    """Nine calls, nine lines, each one ASCII line within the bound, with no credential; a call's hash
    is its last entry's, and the refusal at entry's line names its record's entry."""
    rows, _, _, zs, said = run
    assert len(said) == len(rows) == 9
    assert all(len(x) <= ex.LINE_BOUND and x.isascii() and "\n" not in x for x in said)
    assert not any("tok-" in x for x in said)
    assert said[1].endswith(f"hash={of(zs, 'stock_seen')[0].env.hash}")
    assert "kinds=refused,credential not verified" in said[5]
    assert said[5].endswith(f"hash={lg.chains(zs)[None][-1].env.hash}")


def test_s11_answer_4_a_failing_sink_changes_no_result():
    """In process, as the node calls the application: every hand-over answers cannot be determined
    and each call's outcome is as with a sink that holds."""
    plan = [t for _, t in ap.actors.calls(lg.GAME, lg.SEQUENCES["ledger"], ap.CREDENTIAL)]

    def down(line):
        raise OSError("the sink is down")

    held, failing = lg.Logged(lg.GAME, [].append), lg.Logged(lg.GAME, down)
    assert ap.carrier.in_process(failing, plan) == ap.carrier.in_process(held, plan)
    assert set(failing.said) == {"cannot be determined"} and set(held.said) == {"emitted"}


@pytest.mark.parametrize(
    ("part", "planted", "says"),
    [
        ("process", ap.LogRule("surveyed_x", "ledger"), "C-K5: the trigger 'surveyed_x' names no"),
        ("process", ap.LogRule("stock_seen", "ledger"), "names no declared process kind"),
        ("process", ap.LogRule("staged", "ledger", ("skipper",)), r"names \['skipper'\]"),
        ("process", ap.LogRule("landed", "ledger", ("stock",)), r"C-K5: .* names \['stock'\]"),
        ("domain", ap.LogRule("stock_seen", "ledger", ("depletion",)), r"C-K6: .*'depletion'"),
        ("domain", ap.LogRule("stock_seen", "ledger", sigma=True), r"names \['position'\]"),
        ("domain", ap.LogRule("stock_seen", "ledger", ("provenance",)), "'provenance'"),
        ("own", ap.LogRule("landed", "ledger"), r"names the process event 'landed' \(C-P4.2\)"),
        ("own", ap.LogRule("refusals", "ledger"), r"no event of the base's \(E4-G2\)"),
        ("own", ap.LogRule("refusal", "ledger", ("skipper",)), r"C-P4.5: .* \['skipper'\]"),
        ("own", ap.LogRule("measurement", "ledger", ("depletion",)), r"C-P4.5: .*'depletion'"),
        ("own", ap.LogRule("refusal", "ledger", ("hash", "actor")), r"\['actor', 'hash'\]"),
        ("own", ap.LogRule("refusal", "ledger", sigma=True), r"C-P4.2: .* outside a coupling"),
        ("own", ap.LogRule("refusal", "ledger", observation_variables=("stock",)), "outside a"),
    ],
)
def test_c_k5_c_k6_c_p4_2_refused_at_assembly(part, planted, says):
    """The stand-in's refusals: an undeclared kind or one of the other side, a role, a fact in a process
    entry, a metric, process state or a bundle field in a domain entry, a process event in the slot."""
    decl = lg.Ledgered().decl
    lg.check_slot(decl)
    rules = {"process": lg.PROCESS, "domain": lg.DOMAIN, "own": lg.OWN}
    with pytest.raises(ValueError, match=says):
        lg.check_slot(decl, **{**rules, part: (planted,)})


ODD = ap.EventKind(
    "stock_seen", variable="stock", fields=("position",)
)  # no domain rule logs these
PLANTS = {  # each slot a round 2 refusal names
    "fields None": ({"domain": (ap.LogRule("stock_seen", "ledger", None),)}, r"C-K6: .*'position'"),
    "a bare string": ({"process": (ap.LogRule("staged", "ledger", "stage"),)}, "as a string"),
    "derive": ({"own": (ap.LogRule("refusal", "ledger", derive=dict),)}, r"outside .* \(F-3\)"),
    "not a LogRule": ({"process": ("landed",)}, "the ledger slot is malformed"),
    "None rules": ({"process": None}, "the ledger slot is malformed"),
    "None events": ({"events": None}, "the ledger slot is malformed"),
    "an unhashable kind": ({"own": (ap.LogRule(["x"], "ledger"),)}, "the ledger slot is malformed"),
    "observation variables as a string": (
        {"process": (ap.LogRule("landed", "ledger", ("haul",), observation_variables="stock"),)},
        "as a string",
    ),
    "a derived payload": (
        {"events": (*lg.EVENTS[:-1], ap.EventKind("stock_seen", variable="stock", derive=dict))}
        | {"domain": (ap.LogRule("stock_seen", "ledger", None),)},
        r"derived payload, outside .* \(F-3\)",
    ),
    "an unhashable field": ({"domain": (ap.LogRule("stock_seen", "ledger", ([],)),)}, "malformed"),
}


@pytest.mark.parametrize("name", PLANTS)
def test_c_k5_c_k6_a_malformed_slot_is_refused_naming_the_ledger_slot(name):
    """Fields None read as the kind's; a string, a derive or a malformed slot is a ``ValueError``."""
    (plant, says), decl = PLANTS[name], lg.Ledgered().decl
    decl = dataclasses.replace(decl, events=plant.get("events", (*decl.events[:-1], ODD)))
    with pytest.raises(ValueError, match=says):
        lg.check_slot(decl, **{k: v for k, v in plant.items() if k != "events"})


def test_e4_g1_spec_s_entry_logs_a_declared_kind_observed():
    """The stand-in's reason: ``spec/``'s ``entry`` gives a kind the game declares the provenance
    observed, though an actuation raised it (C-B3.2, C-K6.6)."""
    assert ex.entry(ex.Event("landed", "bay", 1, None, None, {})).env.provenance == "observed"


def test_c_b3_8_the_season_s_ledger_through_the_worker_checks_and_its_replay_exports_alike():
    """E1b's season through the worker under (g): landings settled at their receipts (M7c) and the
    records of refusals at entry (M3); each chain holds, and the replay's export is the same."""
    first, again = lg.season()
    assert all(v.ok for v in lg.checked(first).values()) and len(lg.chains(first)) == 4
    assert lg.exported(first) == lg.exported(again)
    assert lg.check_export(lg.exported(again)) == lg.checked(first)
