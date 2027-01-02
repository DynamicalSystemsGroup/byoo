"""WP36-E1b: the extended fishery applied through the node; each test names its clause or carried item.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``): the season through the worker under (g) and its replay, the rules on the
carrier, and the listing as a query. One test needs no node: the stand-in authority's three replies.
"""

from types import SimpleNamespace

import applied as ap
import pytest
from functional import base as ex
from logical import components, oracles

LAST = len(ap.SEQUENCES["season"]) - 1


@pytest.fixture(scope="module")
def season():
    """The season through the node with the worker under (g), then a replay of the stored blocks."""
    base, rows, lines, same, (first, again) = ap.proved("season")
    return base, rows, lines, same, first, again


def test_c_b4_1_the_stand_in_authority_gives_exactly_one_of_three_replies():
    said = {c: ap.AUTHORITY.identify({"credential": c, "after": ex.ALLOWED}) for c in ap.SAID}
    who = said["tok-harbour-master"]["actor"]
    assert (who.subject, who.claims) == (
        f"{ap.ISSUER}#harbour-master",
        ap.d.ACTORS["harbour-master"],
    )
    assert said["tok-stranger"]["verdict"].kinds == ("credential not verified",)
    assert said[ap.DOWN]["verdict"].kinds == ("authority unreachable",)  # typed apart (C-B4.2)
    for odd in (["tok-warden"], {"a": 1}):  # no text: a refusal, not a crash
        got = ap.AUTHORITY.identify({"credential": odd, "after": ex.ALLOWED})["verdict"]
        assert got.kinds == ("credential not verified",)


def test_the_season_matches_the_base_but_for_the_rules_spec_cannot_hold(season):
    """S1, S2, S3, S4 and C-K1 through the node: three cases, six actors, guards, grants and metrics."""
    base, rows, _, _, _, _ = season
    where, gap = ap.judged(base, rows)
    assert where == [LAST] and gap == {14, 15}  # F-4's known lines: refused at entry (C-B5.29)
    node = [s for _, s, _, _ in rows]
    assert base[4][1] == node[4][1] == [[["not permissible to the role"], ["close_season"]]]
    assert base[6][1] == node[6][1] == [[["not permissible to the role"], ["harvest"]]]  # C-B4.6
    assert node[5][0] == "admitted"  # two claims, the warden's grant holds (C-B4.5)
    assert node[7][1] == [
        [["not permissible to the role"], ["harvest"]],
        [["not afforded"], ["harvest"]],
    ]
    assert node[8][4] == base[8][4] == "overcatch=0 depletion=0"
    assert base[9][1] == node[9][1] == [[["not admissible"], ["under_quota"]]]  # C-K2's guard
    assert node[11][:3] == ["admitted", [], "applied"] and node[12][2] == "stale"  # a read; C-B5.27
    assert node[13][4] == base[13][4] == "overcatch=0 depletion=8 out"  # compared with its range
    assert node[14][1] == [[["credential not verified"], ["credential"]]]
    assert node[15][1] == [[["authority unreachable"], ["credential"]]]


def test_c_k4_7_every_bound_rule_judged_and_each_broken_one_named_through_the_node(season):
    """Carried item 1: the harvest's two rules hold and it is admitted; the restock's fourth form breaks
    on spec/'s estimate (a change of zero, G1), so the node refuses it naming the rule, where spec/,
    with one inform-only rule per action, admits it (stand-in: no spec/ form, C-K4.3)."""
    base, rows, _, _, _, _ = season
    assert [s[:3] for _, s, _, _ in rows[2:4]] == [["admitted", [], "applied"]] * 2
    assert base[LAST][:3] == ["admitted", [], "applied"]
    assert rows[LAST][1][:3] == ["refused", [[["improvement rule broken"], ["recovery"]]], None]
    base, node, lines = ap.ruled()  # the restock bound to two fourth-form rules: both named
    assert ap.compare.differs(base, [o for o, _, _ in node]) == [2], "\n".join(lines)
    broken = [["improvement rule broken"] * 2, ["recovery", "slow_recovery"]]
    assert node[1][0][:3] == ["admitted", [], "applied"] and node[2][0][1] == [broken]


def test_carried_item_3_a_settled_writes_entries_name_the_calls_actor(season):
    """H16 (b) (MISSION-3-decisions 15:11; C-B5.2): the landing settled at its receipt is credited to
    the skipper who called it, and nothing of the call is kept once the move has settled."""
    _, rows, _, _, first, _ = season
    assert rows[2][2] < rows[2][3]  # the reply's block, then the receipt's
    landed = [z.env for z in first.run.ledger if z.env.kind == "landed"]
    assert [(e.case, e.actor.subject) for e in landed][:2] == [
        ("bay", f"{ap.ISSUER}#skipper-1"),
        ("cove", f"{ap.ISSUER}#skipper-2"),
    ]
    assert all(e.roles for e in landed) and first.sent == {}


def test_carried_item_4_a_restart_rebuilds_results_ledger_and_app_hash_with_no_sensor_read(season):
    """F-13 on (g): each reading rides on its request's item; the replay reads none (C-B1.4)."""
    _, _, lines, same, first, again = season
    assert same and "results, ledger, app hash: same, same, same" in lines[-1]
    assert again.reads == 0 and again.run.world.missed == 0 and again.run.world.served > 0
    assert first.reads > 0 and again.cursor == first.cursor and again.looked == first.looked


def test_carried_item_2_the_listing_through_abci_query_conforms():
    """M7d's form (C-B5.3, C-B5.4): each write a rule binds is named not evaluated, with no estimate."""
    lines, status, listings = ap.listed()
    assert status == 0, "\n".join(lines)
    rows = [r for x, _ in listings for r in x["rows"]]
    writes = [r for r in rows if r[0] in ("harvest", "restock", "close_season", "open_season")]
    assert writes and all(
        r[5] == ["metric evaluation", "rule check"] and r[7] is None for r in writes
    )
    assert [x["actor"] for x, _ in listings][-1] is None  # not verified: no actor, no rows


def test_c_k4_7_an_estimate_of_no_value_is_refused_where_a_bound_rule_refuses_and_malformed_always():
    """``several`` on restock's estimate of no value: under its fourth-form rule refused whatever its
    kind; under the inform-only rule alone refused only as malformed (C-B2.4), else ``spec/``'s warning
    stands (C-K4.7); an earlier refusal is kept."""
    decl, move = ap.d.extended(), ex.Act("restock", "bay", {"amount": 5.0})
    for kind in ("malformed measure output", "cannot be determined", "code failure"):
        est = ex.refused([(kind, "depletion")])
        warned = ex.Ruling("allowed", warnings=((kind, "depletion"),))
        alone = {**ap.d.ENTRIES, "restock": ()}
        for entries, refuses in ((ap.d.ENTRIES, True), (alone, kind == "malformed measure output")):
            fill = ap.several(decl, lambda i, v=warned: {"verdict": v}, ap.d.RULES, entries)
            assert fill({"move": move, "estimate": est})["verdict"] == (est if refuses else warned)
        kept = ex.refused([("cannot be determined", "handler")])
        fill = ap.several(decl, lambda i, v=kept: {"verdict": v}, ap.d.RULES, ap.d.ENTRIES)
        assert fill({"move": move, "estimate": est})["verdict"] == kept


def test_the_09_55_rule_a_case_of_no_text_is_refused_not_a_crash():
    """A case that is a list or a dict: ``spec/``'s refusal, and no reading (never a crash), in process."""
    for odd in (["bay"], {"a": 1}):
        steps = [("open_season", {}), ("harvest", {"case": odd, "params": {"haul": 1.0}})]
        got = ap.actors.on_base(ap.GAME, steps, ap.CREDENTIAL)[-1]
        assert got[0] == "refused" and got[4] is None, got


def judged(value, measures=ap.d.MEASURES):
    """The harvest's estimate on the cove's quota ``value`` (none: unread), measures asked, verdicts."""
    decl, asked, move = ap.d.extended(), [], ex.Act("harvest", "bay", {"haul": 1.0})
    values = {k: v for k, v in {**ap.d.RECORDS, ("cove", "quota"): value}.items() if v is not None}
    seen = oracles.inputs(decl, dict.fromkeys(ap.d.CASES), values)
    fns = [lambda c, f=f: (asked.append(f), f(c))[1] for f in measures]
    q = ex.Questions(seen, seen, {})
    raw = ap.readable(decl, components.oracle_calls(fns))({"questions": q})
    est, plain = components.metric_evaluation(decl)(raw)["estimate"], components.rule_check(decl)
    fills = (ap.several(decl, plain, ap.d.RULES, e) for e in ({}, ap.d.ENTRIES))
    return est, asked, [f({"move": move, "estimate": est})["verdict"] for f in fills]


def test_an_unreadable_input_reads_unknown_before_the_measure_warned_alone_refused_when_bound():
    """A quota unread or of no form (C-P2.6; base defect 29, spec/'s side): no overcatch measure, so cannot
    be determined naming the input; inform only alone warns (C-K4.7, C-B5.24), a bound rule refuses."""
    for value in (None, float("nan"), float("inf")):
        est, asked, (alone, bound) = judged(value)
        assert asked == [ap.d.depletion] * 2 and est.names == ("overcatch",)
        assert est.kinds == ("cannot be determined",) and alone == ex.informed(est) and bound == est
        why = "of no form" if value else "not read"
        assert est.reasons == {"overcatch": f"the input 'quota' of 'cove' is {why}"}


def test_c_b2_4_a_malformed_output_over_readable_inputs_is_refused_under_every_form():
    """A measure giving -1.0 over readable inputs: malformed measure output under both (C-B2.4)."""
    est, asked, verdicts = judged(12.0, (lambda c: -1.0, ap.d.depletion))
    assert len(asked) == 4 and est.kinds == ("malformed measure output",) and verdicts == [est] * 2


SHAPE = ap.d.extended().shape


def read(row, shape=SHAPE):
    """``readable`` on one reading: an extra case's unread quota beside the cove's ``row``."""
    q = ex.Questions(({"extra": {"quota": None}, "cove": row},), None, {})
    fill = ap.readable(SimpleNamespace(shape=shape), lambda i: i["questions"].now[0])
    return fill({"questions": q})


def test_an_input_of_a_case_not_the_fishery_s_is_left_alone():
    """A case not the fishery's, such as a report's, whose inputs no measure reads: its unread input stays."""
    assert read({"quota": 1.0}) == {"extra": {"quota": None}, "cove": {"quota": 1.0}}


def test_a_bool_is_of_no_form_and_an_input_of_no_numeric_shape_is_left_alone():
    """True is not a plain number, so marked of no form; an input shaped as text, or not shaped, stays."""
    no_form = ex.UnknownFact("the input 'quota' of 'cove' is of no form")
    assert read({"quota": True})["cove"] == {"quota": no_form}
    assert read({"quota": None}, {"quota": str})["cove"] == {"quota": None}
    assert read({"quota": None}, None)["cove"] == {"quota": None}
