"""WP37-F2c: N8's release and return, N9's second game, N10's outage, on E4's ledger through the node.

Three runs of the cached CometBFT v0.38.17 on 127.0.0.1, each node started and stopped by its own PID
(WP33's ``compare.started``), each followed by a fresh application given the stored blocks: the
second game, the fishery under the plan its record gives, and the fishery under another plan replayed
by governance's holder under the adopted one. Each call is compared with ``spec/``'s line by line.
"""

from types import SimpleNamespace

import pytest
import revision as rv
from functional import base as ex

ADMITTED = ["admitted", [], "applied"]
DRAINING = [[["not admissible"], ["not_draining"]]]


@pytest.fixture(scope="module")
def revised():
    return rv.revised()


@pytest.fixture(scope="module")
def released(revised):
    return rv.released(rv.plan_of(revised["first"].run.ledger))


@pytest.fixture(scope="module")
def found():
    return rv.released(rv.OTHER, holder=rv.PLAN)


def outcomes(run):
    """The node's outcome for each call, after checking it is the base's, line by line."""
    node = [o for o, *_ in run["rows"]]
    assert run["base"] == node, "\n".join(run["lines"])
    return node


def test_n9_the_designer_proposes_governance_adopts_or_refuses_the_custodian_enacts(revised):
    """C-K1.3: the designer may not adopt his own proposal, nor the custodian enact one not adopted
    (C-P2.5), nor anything once governance refused it (C-K2.7)."""
    node = outcomes(revised)
    assert [o[:3] for o in node[:1]] == [ADMITTED]
    assert node[1][:2] == ["refused", [[["not permissible to the role"], ["adopt"]]]]
    assert [o[:3] for o in node[2:4]] == [ADMITTED] * 2  # governance adopts, the custodian enacts
    assert node[6][:2] == ["refused", [[["not admissible"], ["as_adopted"]]]]
    assert [o[:3] for o in node[7:10]] == [ADMITTED] * 3  # enacted; a third proposal; refused
    assert node[10][0] == "refused" and [["not afforded"], ["enact"]] in node[10][1]


def test_n9_the_record_of_revisions_is_one_chain_at_the_holder_and_gives_the_plan(revised):
    """C-B3.8, C-B3.9: the deployment's entries are one chain, met by the holder's anchor, and the
    enacted revisions it records are the plan the fishery runs (the ledgers join by version)."""
    zs = revised["first"].run.ledger
    assert set(rv.lg.chains(zs)) == {rv.DEPLOYMENT}
    held = revised["first"].run.holder
    assert rv.lg.checked(zs, held) == {rv.DEPLOYMENT: ex.Chain(True, None, True)}
    assert rv.plan_of(zs) == rv.PLAN and revised["same"]


def test_n10_reduced_then_draining_each_refusal_naming_the_posture(released):
    """N10's posture: *reduced* refuses harvest naming ``running`` and admits the restock; *draining*
    refuses each write naming ``not_draining``, harvest naming both."""
    node = outcomes(released)
    assert node[4][:2] == ["refused", [[["not admissible"], ["running"]]]]
    assert node[5][:3] == ADMITTED
    assert node[7][:3] == ["refused", DRAINING, None]
    assert node[8][1] == [[["not admissible", "not admissible"], ["running", "not_draining"]]]


def test_n8_the_wrong_bound_the_return_and_each_entry_naming_its_version(released):
    """C-B3.3: a quota of 40 refused under version 1, admitted under the wrong bound of version 2,
    refused again after the return; every entry names the version in force at its index."""
    node = outcomes(released)
    quota_40 = [node[k][:2] for k in (1, 10, 15)]
    refused = ["refused", [[["not admissible"], ["quota_in_bounds"]]]]
    assert quota_40 == [refused, ["admitted", []], refused]
    zs = released["first"].run.ledger
    named = {z.env.n: z.env.versions[rv.NAME] for z in zs if z.env.case == "bay"}
    assert {rv.in_force(rv.PLAN, n) for n in named} == {"1", "2"}
    assert all(v == rv.in_force(rv.PLAN, n) for n, v in named.items())
    assert {named[n] for n in (10, 11, 12, 13)} == {"2"}
    assert {named[n] for n in (15, 16, 17)} == {"1"}


def test_n8_the_replay_is_exact_across_both_version_boundaries(released):
    first, again = released["first"], released["again"]
    assert released["same"] and first.log == again.log
    assert [z.env.versions for z in first.run.ledger] == [z.env.versions for z in again.run.ledger]


def test_n10_a_dropped_last_entry_shows_against_the_holders_anchor_not_without_it(released):
    """The anchoring pipeline: each entry's hash at governance's holder as it is appended, so the
    custodian's export with the bay's last entry dropped fails at the holder and passes without it."""
    zs, held = released["first"].run.ledger, released["first"].run.holder
    export = rv.lg.exported(zs)
    assert rv.lg.check_export(export, held) == rv.lg.checked(zs, held)
    assert all(c.anchored for c in rv.lg.checked(zs, held).values())
    last = max(k for k, z in enumerate(zs) if z.env.case == "bay")
    dropped = [x for k, x in enumerate(export) if k != last]
    assert rv.lg.check_export(dropped)["bay"].ok
    bay = len(rv.lg.chains(zs)["bay"])
    assert rv.lg.check_export(dropped, held)["bay"] == ex.Chain(False, bay - 2, False)


def test_n9_a_custodian_running_another_declaration_is_found_by_the_holders_replay(found):
    """The custodian never returned to version 1; the holder, replaying the stored blocks under the
    adopted plan, finds the first differing result: the quota of 40 at index 15."""
    assert not found["same"] and rv.first_differing(found["first"], found["again"]) == 15


def test_n9_a_malformed_revision_is_refused_not_a_crash():
    """The 09:55 rule: a bound that is no number, a version that is no text, and an index that is no
    integer or not after the one in force are each refused, naming the guard; the plan is unchanged."""
    m = rv.move
    steps = [m("designer", "propose", version=["2"], bound=200.0)]
    steps += [m("designer", "propose", version="2", bound="abc"), rv.STEPS[0], rv.STEPS[2]]
    steps += [m("custodian", "enact", version="2", at=a) for a in ("9", -3, 9)]
    run = rv.through(rv.REVISIONS, steps, "tok-designer")
    node = outcomes(run)
    formed = [[["not admissible"], ["proposal_formed"]]]
    after = [[["not admissible"], ["after_in_force"]]]
    assert [o[1] for o in node] == [formed, formed, [], [], after, after, []]
    assert rv.plan_of(run["first"].run.ledger) == rv.PLAN[:2] and run["same"]


def test_n9_a_bound_no_float_holds_is_refused_not_a_crash():
    """The 09:55 rule: a bound of 10**400 overflows a float, so it is not finite, not an OverflowError."""
    x = SimpleNamespace(param={"version": "2", "bound": 10**400}.get)
    assert rv.proposal_formed(x) is False


def test_the_driver_labels_a_number_no_float_holds_not_a_crash():
    """Base defect 34's pattern at the coverage driver: 10**400 is labelled, not an OverflowError."""
    assert rv.ap.actors.drive._g(10**400) == "int of 1329 bits"


def test_n9_a_dispute_is_settled_by_the_adjudicator_alone_and_recorded():
    """The custodian disputes the adopted revision: nothing is enacted in adjudication, governance's
    ruling is not permissible to the role, and the adjudicator upholds version 2, an entry naming it,
    which the custodian enacts."""
    m, s = rv.move, rv.STEPS
    steps = [s[0], s[2], m("custodian", "dispute"), m("custodian", "enact", version="2", at=9)]
    steps += [m(w, "adjudicate", version="2", ruling="upheld") for w in ("council", "tribunal")]
    run = rv.through(rv.REVISIONS, [*steps, s[3]], "tok-designer")
    node = outcomes(run)
    assert [o[:3] for o in node[:3] + node[5:]] == [ADMITTED] * 5
    assert node[4][1] == [[["not permissible to the role"], ["adjudicate"]]]
    role, stage = [["not permissible to the role"], ["enact"]], [["not afforded"], ["enact"]]
    assert node[3][1] == [role, stage]
    zs = run["first"].run.ledger
    assert "in adjudication" in [z.payload["stage"] for z in zs if z.env.kind == "staged"]
    (ruled,) = [z for z in zs if z.env.kind == "ruled"]
    assert ruled.payload == {"version": "2", "ruling": "upheld"} and run["same"]
    assert rv.plan_of(zs) == rv.PLAN[:2]


@pytest.fixture(scope="module")
def reused():
    return rv.released(rv.REUSED)


def test_n8_a_version_name_reused_is_told_apart_by_its_start_index(reused):
    """A second version 2, bounded at 12, from index 14 refuses the quota of 40 the first admitted
    at 10; each entry names its version and start, read alike from the ledger and from the plan."""
    node = outcomes(reused)
    assert node[10][0] == "admitted" and node[15][1] == [[["not admissible"], ["quota_in_bounds"]]]
    for z in reused["first"].run.ledger:
        assert rv.read(z.env.versions) == rv.started(rv.REUSED, z.env.n)[:2]


@pytest.fixture(scope="module")
def lost():
    return rv.unanswered()


def test_c_b5_16_an_enactment_whose_receipt_never_comes_stays_queued_and_unknown(lost):
    """e1 unanswered: queued; an enactment and a dispute undetermined; nothing applied or lost."""
    base, rows, _, same, (first, _), w = lost
    assert not rv.q.compare_worker.differs(base, rows)
    node = [s for _, s, _, _ in rows]
    assert node[2][2] == "queued" and node[3][1] == [[["cannot be determined"], ["after_in_force"]]]
    assert [m.move.identity for m in first.run.x["held"].queue[rv.DEPLOYMENT]] == ["e1"]
    assert w.world.record((rv.DEPLOYMENT, "in_force"))[0] == "1" and same
    assert node[4][1] == [[["cannot be determined"], ["settled"]]]


@pytest.fixture(scope="module")
def reported():
    """WP36-E3's report sequence through the node: the report case ``r1`` raised by the report move,
    triaged and escalated (``reporting.proved``, imported)."""
    import reporting

    return reporting.proved()[4][0].run.ledger


def test_n11_a_proposal_names_the_report_case_it_answers_and_its_entry_records_it(reported):
    """N11: a proposal in the second game names the report case it answers, one the reporting run
    raised; governance adopts it, the custodian enacts it, and the record of revisions gives back
    the report case each enacted version answers."""
    cases = rv.raised(reported)
    assert cases == ("r1",)
    steps = [rv.move("designer", "propose", version="2", bound=12.0, answers="r1")]
    steps += [*rv.STEPS[2:4], rv.move("designer", "propose", version="3", bound=20.0, answers="r1")]
    run = rv.through(rv.answering(cases), [*steps, rv.STEPS[9]], "tok-designer")
    assert [o[:3] for o in outcomes(run)] == [ADMITTED] * 5
    zs = run["first"].run.ledger
    proposal = next(z for z in zs if z.env.kind == "proposal")
    assert proposal.payload == {"version": "2", "bound": 12.0, "answers": "r1"}
    assert rv.answered(zs) == {"2": "r1"} and rv.plan_of(zs) == ((0, "1", 20.0), (9, "2", 12.0))
    assert rv.lg.checked(zs, run["first"].run.holder)[rv.DEPLOYMENT].anchored and run["same"]


def test_n11_a_proposal_naming_no_raised_report_case_or_one_of_no_form_is_refused():
    """The 09:55 rule: a report case not raised, a list and a number are each refused as not
    admissible, naming ``answers_raised``, not a crash; nothing is proposed."""
    steps = [
        rv.move("designer", "propose", version="2", bound=12.0, answers=a)
        for a in ("r9", ["r1"], 1)
    ]
    run = rv.through(rv.answering(("r1",)), steps, "tok-designer")
    refused = [[["not admissible"], ["answers_raised"]]]
    assert [o[:2] for o in outcomes(run)] == [["refused", refused]] * 3
    assert not [z for z in run["first"].run.ledger if z.env.kind == "proposal"] and run["same"]


def test_n11_the_register_of_reports_read_whole_or_cannot_be_determined():
    """C-K2.3: no register, or one of no form, reads cannot be determined, never by substring."""

    def x(reg):
        seen = {} if reg is None else {(rv.DEPLOYMENT, "reports"): SimpleNamespace(value=reg)}
        return SimpleNamespace(
            params={"answers": "r1"},
            param={"answers": "r1"}.get,
            observation=seen,
            case=rv.DEPLOYMENT,
        )

    assert [rv.answers_raised(x(r)) for r in (None, "r12", ("r0", "r1"))] == [None, None, True]
