"""The sensor-anomaly game runs: a surprising reading is held for corroboration by the game's own
conditions, guards and affordances, with no machinery of its own (17:54).

Each test is named for what it shows, so that the functional requirements can cite it (D-4).
"""

from functional import byoo
from functional.base import BASE, Act, Pos, Refusal, Shock, UnknownFact
from functional.evaluate import run
from functional.examples.sensing import Post, x0
from functional.gds_bridge import build, verify
from functional.model import Tier
from support.record import record
from support.record import run as run_kept


def ask(action, shock=None, who="wes"):
    return {
        "request": {"credential": f"tok-{who}", "draft": Act(action, "c1")},
        "disturbance input": {"disturbance": shock or Shock()},
        "receipt input": {"receipts": ()},
    }


def play(post, x, *resolutions):
    return run(
        post.binding(), x, [s if isinstance(s, dict) else ask(s) for s in resolutions], **BASE
    )


def actuated(out):
    move_result = out["reply.result"].move_result
    return move_result is not None and move_result.kind == "applied"


def refused(out):
    d = out["reply.result"].decision
    return d.refusals if isinstance(d, Refusal) else ()


def at(r):
    return r.trajectory[-1]["held"].sigma["c1"]


def accepted(r):
    return r.trajectory[-1]["world"][("c1", "accepted")][0]


def test_the_sensing_game_fills_every_slot_and_verifies_under_gds_core():
    binding = Post().binding()
    tiers = {t: {b.name for b in byoo.RESOLUTION.of_tier(t)} for t in Tier}
    assert set(binding.filling.fills) == tiers[Tier.CONCRETE]
    assert set(binding.binds) == tiers[Tier.BOUND]
    assert binding.folded == {"measure inputs", "oracle calls", "metric evaluation", "rule check"}
    verdict = verify(*build(binding.reduce()))
    assert verdict.ok and tuple(f.check_id for f in verdict.warnings) == byoo.EXPECTED_WARNINGS


def test_a_plausible_reading_is_accepted():
    r = play(Post(), x0(a=12.0, b=12.0), "accept")
    assert actuated(r.outputs[0]) and accepted(r) == 12.0 and at(r) == Pos("monitoring")


def test_a_jump_refuses_accept_and_flag_moves_the_case_to_corroboration():
    r = play(Post(), x0(a=30.0), "accept", "flag")
    assert refused(r.outputs[0]) == (("state check", ("not admissible",), ("anomalous",)),)
    assert actuated(r.outputs[1]) and at(r) == Pos("corroborating") and accepted(r) == 10.0


def test_a_corroborating_second_sensor_lets_confirm_accept_the_new_value():
    post, jump = Post(), Shock({("c1", "reading_a"): 30.0, ("c1", "reading_b"): 29.5})
    r = play(post, x0(), ask("reject", jump), "flag", "reject", "confirm")  # reported, from x0
    assert "not afforded" in refused(r.outputs[0])[0][1]  # the jump comes as outside change
    assert [z.env.n for z in post.stores["watch log"] if z.env.kind == "reading reported"] == [1, 1]
    assert refused(r.outputs[2]) == (("state check", ("not admissible",), ("contradicted",)),)
    assert actuated(r.outputs[3]) and accepted(r) == 30.0 and at(r) == Pos("monitoring")


def test_with_sensor_b_never_read_the_case_waits_at_corroborating():
    x = x0(a=30.0)
    del x["world"][("c1", "reading_b")]
    r = play(Post(), x, "flag", "confirm", "reject")
    undetermined = [("state check", ("cannot be determined",), (c,)) for c in ("corroborated",
                    "contradicted")]  # fmt: skip
    assert [refused(o) for o in r.outputs[1:]] == [(u,) for u in undetermined]
    assert at(r) == Pos("corroborating") and accepted(r) == 10.0


def test_a_reading_sensor_b_never_gave_is_the_unknown_mark_and_cannot_be_determined():
    x = x0(a=30.0)
    del x["world"][("c1", "reading_b")]
    out = run_kept(Post().binding(), x, [ask("flag"), ask("confirm")], **BASE).values[1]
    gone = UnknownFact("an unknown fact: no record of 'reading_b'")
    seen = out["observation.observation"][("c1", "reading_b")]
    assert (seen.value, seen.token) == (gone, 0)
    assert out["decide.decision"].reasons == {"corroborated": gone.reason}


def test_a_change_to_sensor_b_before_confirm_actuates_makes_confirm_stale():
    r = play(Post(), x0(a=30.0, b=29.5), "flag", ask("confirm", Shock({("c1", "reading_b"): 29.0})))
    assert r.outputs[1]["reply.result"].move_result.kind == "stale"
    assert accepted(r) == 10.0 and at(r) == Pos("corroborating")


def test_a_contradicting_second_sensor_refuses_confirm_and_reject_keeps_the_last_value():
    r = play(Post(), x0(a=30.0, b=10.0), "flag", "confirm", "reject")
    assert refused(r.outputs[1]) == (("state check", ("not admissible",), ("corroborated",)),)
    assert actuated(r.outputs[2]) and r.outputs[2]["reply.result"].move_result.written == ()
    assert accepted(r) == 10.0 and at(r) == Pos("monitoring")


def test_reports_are_logged_with_the_adapter_provenance_and_each_source_and_never_move_a_position():
    post, jump = Post(), Shock({("c1", "reading_a"): 31.0, ("c1", "reading_b"): 12.0})
    r = play(post, x0(a=30.0, b=11.0), ask("flag", jump), "flag")  # the jump arrives with a flag
    assert r.outputs[0]["reply.result"].move_result.kind == "stale"
    assert r.trajectory[1]["held"].sigma["c1"] == Pos("monitoring")  # the jump moved nothing
    assert r.trajectory[1]["world"][("c1", "reading_a")] == (31.0, 2)  # kept, never overwritten
    log = [z for z in post.stores["watch log"] if z.env.kind == "reading reported"]
    assert [(z.env.n, z.env.provenance, z.env.actor) for z in log] == [(1, "observed", None)] * 2
    assert [z.payload for z in log] == [
        {"reading_a": (31.0, "sensor a", 1)},
        {"reading_b": (12.0, "sensor b", 1)},
    ]  # reported at the next look, each read with its source and time
    assert at(r) == Pos("corroborating")  # only the second flag's actuation moved it
    kinds = [z.env.kind for z in post.stores["watch log"]]
    assert kinds.count("flagged") == 1 and kinds.count("decision") == 2


def test_the_run_s_record_names_the_versions_in_force():
    post = Post()
    r = run_kept(post.binding(), x0(a=30.0, b=11.0), [ask("flag")], **BASE)
    entries = record(post, r.values)
    assert entries and all(z.env.versions == {"sensing": "1"} for z in entries)
