"""The guild at level 3, exhaustive (WP40-G1.3): a phase 3 design test of the contracts, not phase 5's examples.

Level 2 (``../level2/guild_level2.py``) and, through it, level 1 are imported unedited. Level 3 adds, from the spike's
sketch (section 7): a repository-wide case, ``library``; the steward and ``distribute`` over the emulated reserve
(H5) under an allocation rule; the curator's re-credit after a reweighting (S03's retroactive weights); the
standards readings (H3), answered by a coupling on the credit and measured for the library; the metrics credit concentration, stale claims and days to a first claim,
with an estimate on each credit; and the contributing guide as the playbook. Hookups are emulated, with no network
call and no credential (R-9). No sequencing rule is declared: the base filling orders two claims at once (the README).
WP40-G1.3b adds H7's consented tags and the contributors table (S31), the fake-account review (S37), and the
receipts of H4's assignment and H5's payout that come after the call (the spike's questions 8 and 5).
Written against the contracts at ``CONTRACTS``'s Versions, on C-P2.6 as ``spec/`` has it (no actor in a guard, base
defect 18). A choice no source makes is the designer's, marked so.
"""

import math
import sys
from collections.abc import Mapping
from dataclasses import replace
from datetime import datetime
from pathlib import Path

LEVEL2 = str(Path(__file__).resolve().parents[1] / "level2")
if LEVEL2 not in sys.path:
    sys.path.insert(0, LEVEL2)
import guild_level2 as l2  # level 2, imported as it stands
from functional import base as ex
from functional.base import ALLOWED, Act, HeldState, Pos, Receipt, Shock, Who
from functional.evaluate import Evaluator
from logical import components, listing
from logical import declarations as dl
from logical.binding import ClockSensor
from logical.components import BASE, Custodian
from support.harness import emulated_bind
from support.world import Actuator, Sensor

CONTRACTS = {
    "parts": {"C-P1": "0.8", "C-P2": "0.11", "C-P3": "0.8", "C-P4": "0.11", "C-P5": "0.2"},
    "playbook": {"C-P6": "0.1"},
    "couplings": {"C-K1": "0.2", "C-K2": "0.7", "C-K3": "0.4", "C-K4": "0.8"},
    "ledger couplings": {"C-K5": "0.3", "C-K6": "0.3"},
    "slot": {"C-K7": "0.5"},
    "bindings": {"C-B1": "0.8", "C-B2": "0.9", "C-B3": "0.11", "C-B4": "0.2"},
    "adapter": {"C-B5": "0.25"},
}
LIBRARY = "library"  # the repository-wide case: its standards and the reserve (designer's)
POOL = 1000.0  # the reserve's pool each cycle (designer's; in emulation no money moves)
FLOOR = 7  # the least score a check may read, of S25's 0 to 10 (designer's)
CHANGE_CHECKS = ("code_review", "ci_tests")  # a merged change's (after S25's Code-Review, CI-Tests)
LIBRARY_CHECKS = {"code_review": 8, "ci_tests": 9, "security_policy": 5}  # at the start
ROLES = (*l2.ROLES, "steward")
ACCOUNTS = l2.ACCOUNTS | {"tok-sam": Who("sam", ("steward",))}
FACTS = (*l2.FACTS, "opened_at", "first_claimed_at", "recognised", "flag", "sanctions")
# a case each, with its row of the contributors table and its record of sanctions
CONTRIBUTORS = ("alice", "bob")
KINDS_OF_WORK = ("doc", "design", "mentoring", "question", "review", "talk")  # after S31's types
SCALE = ("warning", "suspension", "removal")  # S37's graduated sanctions (designer's steps)
SOURCES = {  # the sources beside level 2's H1 and H2: each one's facts and procedure (C-B1.13)
    "standards checks": (("checks",), "scorecard run"),  # H3
    "reserve": (("pool", "payouts"), "reserve statement"),  # H5
    "registry store": (("credited", "credit_by"), "registry export"),  # what the credit wrote
    "tagging bot": (("tag", "consent"), "consent bot export"),  # H7: a tag and its author's consent
}
STANDARDS, RESERVE, REGISTRY, TAGS = SOURCES


def _value(x: ex.Belief, fact: str, source: str) -> object:
    """A fact's value from ``source`` on the move's case; :class:`Unreadable` if there is no such reading."""
    r = x.observation.get((x.case, fact))
    if r is None or r.source != source:
        raise ex.Unreadable(f"no reading of {fact!r} from {source!r}")
    return r.value


def _real(v: object) -> bool:
    try:  # an int too large for a float is not a finite number here (the 09:55 rule)
        return (
            isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v) and v >= 0
        )
    except OverflowError:
        return False


def pool_funded(x: ex.Belief) -> bool:
    """The reserve reads a pool to distribute (H5's statement)."""
    return _real(v := _value(x, "pool", RESERVE)) and v > 0


def credit_entered(x: ex.Belief) -> bool:
    """Some credit is entered, each contributor's a finite number (derived across issues)."""
    v = _value(x, "credit_by", REGISTRY)
    return isinstance(v, Mapping) and all(map(_real, v.values())) and sum(v.values()) > 0


def standards_met(facts: Mapping[str, object]) -> bool | None:
    """The coupling's answer: each of the merged change's checks reads at least ``FLOOR`` (C-K7.2).
    What answers tests the fact's form itself: the base applies no fact's declared schema (F-27)."""
    if not isinstance(checks := facts["checks"], Mapping):
        return None  # unread, or not checks: cannot be determined
    return all(_real(checks.get(k)) and checks[k] >= FLOOR for k in CHANGE_CHECKS)


def _entries(v: object) -> bool:
    return isinstance(v, tuple | list) and all(isinstance(e, str) for e in v)


def tag_consented(x: ex.Belief) -> bool | None:
    """H7's tag names a kind of work the table recognises and its author consented to its use (S38);
    cannot be determined where the row, the tag or the consent is out of form (the 09:55 rule)."""
    tag, row = _value(x, "tag", TAGS), _value(x, "recognised", l2.REPOSITORY)
    consent = _value(x, "consent", TAGS)
    if not (_entries(row) and isinstance(tag, str | None) and isinstance(consent, bool | None)):
        return None
    return consent is True and tag in KINDS_OF_WORK


def graduated(x: ex.Belief) -> bool | None:
    """The sanction is none, or the next on the scale after those on record (S37's graduated scale);
    cannot be determined where the record is out of form or off the scale."""
    done, s = _value(x, "sanctions", l2.REPOSITORY), x.param("sanction")
    if not _entries(done) or tuple(done) != SCALE[: len(done)]:
        return None
    return s in ("cleared", *SCALE[len(done) : len(done) + 1])


def not_removed(x: ex.Belief) -> bool | None:
    """The claimant's own case, if it has one, is not removed by the review (F-37)."""
    if not isinstance(who := x.param("claimant"), str):
        return None
    return getattr(x.positions.get(who), "stage", None) != "removed"


def enter_tag(state: Mapping, params: Mapping, time: int) -> dict:
    """The contributor's row of the table gains the tag's kind of work (S31), once. Called before any
    guard and handed its reads unchecked (base defect 31), it gives no value for reads out of form."""
    if not _entries(row := state["recognised"]) or (tag := state["tag"]) not in KINDS_OF_WORK:
        return {}  # so each fact it writes is unknown
    return {"recognised": tuple(sorted({*row, tag}))}


def enter_sanction(state: Mapping, params: Mapping, time: int) -> dict:
    """The record gains the sanction, if any: none on record is ever taken off (designer's)."""
    if not _entries(kept := state["sanctions"]):
        return {}
    given = () if params["sanction"] == "cleared" else (params["sanction"],)
    return {"sanctions": (*kept, *given)}


WRITES = {"allocate": "payouts", "tag": "recognised", "judge": "sanctions"}
READS = {"allocate": {"credit_by", "pool"}, "tag": {"recognised", "tag"}, "judge": {"sanctions"}}


def allocate(state: Mapping, params: Mapping, time: int) -> dict:
    """The allocation rule: each contributor's share of the pool is its credit entered over all credit
    entered (after S15's share = weight / sum of weights, with credit as the weight; designer's)."""
    by, pool = state["credit_by"], state["pool"]
    return {"payouts": {w: round(pool * c / sum(by.values()), 2) for w, c in sorted(by.items())}}


def _over_issues(measure):
    """A measure over the issues alone; the unknown mark where an issue's label was never read, or a
    time does not read as one (the 09:55 rule: a malformed read is unknown, not a code failure)."""

    def over(cases: Mapping) -> float | ex.UnknownFact:
        issues = [v for c, v in cases.items() if c in l2.ISSUES]
        if any(v.get("help_wanted") is None for v in issues):  # a dark source, never an empty one
            return ex.UnknownFact("no reading of 'help_wanted' for an issue")
        try:
            return measure(issues)
        except (TypeError, ValueError) as bad:
            return ex.UnknownFact(f"an issue's time does not read as one: {type(bad).__name__}")

    return over


def _days(since: object, until: object) -> float:
    return (datetime.fromisoformat(until) - datetime.fromisoformat(since)).total_seconds() / 86400


def _at(v: Mapping, stage: str) -> bool:
    return v["σ"] is not None and v["σ"].stage == stage


@_over_issues
def concentration(issues: list) -> float:
    """The largest contributor's share of the credit entered (after S22's Contributor Absence Factor:
    over one half is a factor of one). A case moving to credited counts its reading, so the credit's
    estimate sees it (F-26)."""
    by: dict[str, float] = {}
    for v in (v for v in issues if _at(v, "credited")):
        amount = v["credited"] if v["credited"] is not None else v["cred"]
        by[v["claimant"]] = by.get(v["claimant"], 0.0) + amount
    return max(by.values()) / sum(by.values()) if sum(by.values()) else 0.0


@_over_issues
def stale_claims(issues: list) -> float:
    """The share of claims held at least the age limit (after S32's stale claims, S29's 30 days)."""
    held = [v for v in issues if _at(v, "claimed")]
    aged = [v for v in held if _days(v["claimed_at"], v["clock"]) >= l2.AGE_LIMIT]
    return len(aged) / len(held) if held else 0.0


@_over_issues
def first_claim_days(issues: list) -> float:
    """Mean days from opening to a first claim, or to now if unclaimed, over issues labelled help wanted
    (after S22's Time to First Response, a claim read as the first response; designer's)."""
    waited = [
        (v["opened_at"], v["first_claimed_at"] or v["clock"]) for v in issues if v["help_wanted"]
    ]
    days = [_days(*w) for w in waited]
    return sum(days) / len(days) if days else 0.0


def standards_shortfall(cases: Mapping) -> float | ex.UnknownFact | None:
    """The library's checks' total shortfall under ``FLOOR`` (S25); unknown if unread; None, malformed."""
    if (checks := cases.get(LIBRARY, {}).get("checks")) is None:
        return ex.UnknownFact("no reading of the library's checks")
    if not isinstance(checks, Mapping) or not all(map(_real, checks.values())):
        return None
    return float(sum(max(0, FLOOR - v) for v in checks.values()))


ISSUE = ("help_wanted", "σ")  # every issue measure reads the label, to tell a dark source
METRICS = {  # each metric: its measure, its inputs and its acceptable range (designer's ranges)
    "concentration": (concentration, (*ISSUE, "claimant", "credited", "cred"), 0.5),
    "stale_claims": (stale_claims, (*ISSUE, "claimed_at", "clock"), 0.25),
    "first_claim_days": (first_claim_days, (*ISSUE, "opened_at", "first_claimed_at", "clock"), 14),
    "standards_shortfall": (standards_shortfall, ("checks",), 3.0),
}
GUIDE = tuple(  # the contributing guide (S24's `contribution`, S31); designer's wording
    dl.Play(text, role, stage)
    for role, stage, text in (
        ("contributor", "open", "Claim only a help-wanted issue you can finish in 30 days."),
        ("contributor", "claimed", "If you cannot finish, release the claim for another."),
        ("maintainer", "claimed", "Expire a claim past 30 days only after asking its claimant."),
        ("curator", "claimed", "Credit only merged work read under the weights in force."),
        ("curator", "credited", "After a reweighting, re-credit each issue from the rerun."),
        ("steward", "kept", "Distribute once a cycle, after the re-credits: no payout is undone."),
        ("curator", "member", "Recognise only tagged work whose author consented to its use."),
        ("curator", "member", "Flag an account only on evidence; the detector stays outside."),
        ("maintainer", "flagged", "Judge each flag yourself, one step up the scale at most."),
    )
)


STAGES = {"flag": "flagged", "judge": "member"}


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """The library stays kept; a re-credit keeps an issue credited; a flag holds a contributor for
    review and a judgement returns it, or removes it at the scale's last step; otherwise level 2's map."""
    if action in ("distribute", "recognise"):
        return at
    if action in ("flag", "judge"):
        removal = action == "judge" and p.get("sanction") == SCALE[-1]
        return Pos("removed", status="closed") if removal else Pos(STAGES[action])
    return l2.tau("credit" if action == "recredit" else action, at, p)


def _act(name, params=(), at=(), writes=(), guards=(), **kw) -> dl.Action:
    must = tuple(("MUST", g) for g in guards)
    return dl.Action(name, frozenset(params), at, wr=frozenset(writes), guards=must, **kw)


def guild(weights: str = l2.WEIGHTS) -> dl.GameDeclaration:
    """Level 2's declaration at the game version ``weights``, with level 3's parts added to it."""
    lower, first = l2.guild(weights), frozenset({"first_claimed_at"})  # H4 keeps the first time
    credit, claim = lower.action("credit"), lower.action("claim")
    inform = dl.Rule("inform only")  # concentration informs the curator, never refuses (README)
    extend = {"credit": {"guards": (*credit.guards, ("MUST", "standards")), "rule": inform}}
    guards = (*claim.guards, ("MUST", "none_pending"), ("MUST", "not_removed"))
    extend |= {"claim": {"wr": claim.wr | first, "guards": guards}}
    actions = (
        *(replace(a, **extend.get(a.name, {})) for a in lower.actions),
        _act("recredit", (), ("credited",), {"credited"}, ("credit_read",), update="credit"),
        _act(
            "distribute",
            (),
            ("kept",),
            {"payouts"},
            ("pool_funded", "credit_entered", "none_pending"),
            update="allocate",
        ),
        _act(
            "recognise", (), ("member", "flagged"), {"recognised"}, ("tag_consented",), update="tag"
        ),
        _act(
            "flag",
            ("reason",),
            ("member",),
            {"flag"},  # a fixed Wr, else ``_act``'s empty one hides the declared value
            ("gives_a_reason",),
            values=lambda p: {"flag": p.get("reason")},
        ),
        _act("judge", ("sanction",), ("flagged",), {"sanctions"}, ("graduated",), update="judge"),
    )
    conditions = (
        dl.Condition("standards", lambda x: None, frozenset({"checks"})),  # the coupling answers
        dl.Condition("pool_funded", pool_funded, frozenset({"pool"})),
        dl.Condition("credit_entered", credit_entered, frozenset({"credit_by"})),
        dl.Condition("tag_consented", tag_consented, frozenset({"tag", "consent", "recognised"})),
        dl.Condition(
            "gives_a_reason", lambda x: isinstance(r := x.param("reason"), str) and bool(r.strip())
        ),
        dl.Condition("graduated", graduated, frozenset({"sanctions"})),
        dl.Condition("none_pending", lambda x: x.case not in x.actuation),  # C-B5.16, F-34
        dl.Condition("not_removed", not_removed),
    )
    grants = {("steward", "distribute", "kept"), ("maintainer", "judge", "flagged")}
    grants |= {("curator", "recognise", "member"), ("curator", "recognise", "flagged")}
    grants |= {("curator", "flag", "member")}
    grants |= {("curator", "recredit", "credited")} | {(r, dl.A_Y, None) for r in ROLES[1:]}
    ledger = (  # the registry's new entries, each from its move's event
        (
            dl.LogRule(
                "recredited", "registry", (), observation_variables=("cred",), derive=l2._source
            ),
            "recredit",
        ),
        (
            dl.LogRule("distributed", "registry", ("move_result",), False, ("credit_by", "pool")),
            "distribute",
        ),
    )
    up = lower.updates
    scope = {"open": lower.scope["open"] | first, "credited": {"credited"}, "kept": {"payouts"}}
    scope |= dict.fromkeys(("member", "flagged"), frozenset({"recognised", "flag", "sanctions"}))
    return replace(
        lower,
        actions=actions,
        tau=tau,
        scope=lower.scope | scope,
        conditions=(*lower.conditions, *conditions),
        roles=dl.Roles({r: frozenset({r}) for r in ROLES}, lower.roles.grants | grants),
        metric=dl.Metrics(tuple(dl.Metric(n, b, eps=e) for n, (_, b, e) in METRICS.items())),
        ledger=(*lower.ledger, *(rule for rule, _ in ledger)),
        events=(
            *lower.events,
            *(dl.EventKind(r.kind, action=a, fields=r.fields or ()) for r, a in ledger),
        ),
        updates=dl.Updates(
            {**up.moves, "allocate": allocate, "tag": enter_tag, "judge": enter_sanction},
            writes={**up.writes, **{u: frozenset({k}) for u, k in WRITES.items()}},
            reads={**up.reads, **{u: frozenset(r) for u, r in READS.items()}},
        ),
        playbook=GUIDE,
        sigma_reads="all",  # a claim reads its claimant's case (F-37)
        couplings=(
            dl.Coupling(
                "standards_met",
                "standards",
                {"checks": lambda v: isinstance(v, Mapping)},
                lambda v: v is None or isinstance(v, bool),
                standards_met,
            ),
        ),
    )


class Host(l2.Host):
    """Level 2's host, standing in too for the registry's store and the reserve. Each
    contributor's credit entered is derived across issues (C-P1.8), as level 2 derives open claims: the
    ledger is never read back (C-P4.6), so the allocation reads what each credit wrote."""

    def record(self, key):
        if key != (LIBRARY, "credit_by"):
            return super().record(key)
        by, token, rec = {}, 0, lambda k: super(Host, self).record(k) or (None, 0)
        for i in l2.ISSUES:
            (cred, t), (who, u) = rec((i, "credited")), rec((i, "claimant"))
            token += t + u
            if _real(cred) and isinstance(who, str):
                by[who] = by.get(who, 0.0) + cred
        return by, token


def host(opened: str) -> Host:
    """The repository at the start: level 2's, each issue opened at ``opened``, and the library's records;
    ``credit_by`` is derived, and held so that the allocation's update reads it."""
    facts = (("opened_at", opened), ("first_claimed_at", None))
    issues = {(i, k): v for i in l2.ISSUES for k, v in facts}
    library = {"checks": LIBRARY_CHECKS, "pool": POOL, "payouts": None, "credit_by": None}
    rows = {(c, k): () for c in CONTRIBUTORS for k in ("recognised", "sanctions")}
    tags = {(c, k): None for c in CONTRIBUTORS for k in ("flag", "tag", "consent")}
    library = {(LIBRARY, k): v for k, v in library.items()}
    return Host(l2.host().values() | issues | library | rows | tags)


def checks_run(world: Host, checks: Mapping[str, object]) -> None:
    """The standards checks run over each issue's merged change: outside the game (H3)."""
    for issue, c in checks.items():
        world.put((issue, "checks"), c)


def tagged(world: Host, who: str, tag: object, consent: object) -> None:
    """A member tags a message of ``who``'s with a kind of work, and its author consents or not (H7)."""
    world.put((who, "tag"), tag)
    world.put((who, "consent"), consent)


def identify(request: Mapping) -> dict:
    """H6's authority, with the steward's account."""
    if stop := ex.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who, no = ACCOUNTS.get(request["credential"]), [("credential not verified", "credential")]
    return {"actor": who, "verdict": ALLOWED if who else ex.refused(no)}


class Guild(l2.Guild):
    """Level 2's rig with level 3's host, cases, sensors, measures and listing. Its ``__init__`` and
    ``revise`` close over level 2's own host and declaration, so both are written again (F-16)."""

    def __init__(self, weights: str = l2.WEIGHTS) -> None:
        self.days, self.entries, self.heads = 0, [], {}
        self.host = host(self.now().isoformat())
        held = {**dict.fromkeys(l2.ISSUES, Pos("open")), LIBRARY: Pos("kept")}
        held = HeldState(held | dict.fromkeys(CONTRIBUTORS, Pos("member")))
        self.x = {"world": self.host.snapshot(), "held": held}
        self.revise(weights, rerun=True)

    def revise(self, weights: str, rerun: bool) -> None:
        """Put the game version with ``weights`` in force, outside play; ``rerun``: the tool runs under them."""
        self.weights, decl, h = weights, guild(weights), self.host
        self.tool = weights if rerun else getattr(self, "tool", l2.WEIGHTS)
        self.v = {"guild": weights}
        sensors = [
            Sensor(l2.REPOSITORY, h, {k: k for k in FACTS}, procedure="webhook delivery"),
            Sensor(l2.CREDIT, h, {"cred": "cred"}, procedure=l2.procedure(self.tool)),
            *(Sensor(n, h, {k: k for k in ks}, procedure=p) for n, (ks, p) in SOURCES.items()),
            ClockSensor(self.now),
        ]

        def supply(w, case, action, p):  # H4: the host's times, the first kept
            now = self.now().isoformat()
            first = w.values()[(case, "first_claimed_at")]
            return {"claimed_at": now, "first_claimed_at": first or now}

        measures = components.oracle_calls(tuple(m for m, _, _ in METRICS.values()))
        actuator, custodian = Actuator(decl, h, supply=supply), Custodian(identify, self.registry)
        self.bound = emulated_bind(decl, sensors, actuator, custodian, oracle_calls=measures)
        self.resolve = Evaluator(self.bound, **BASE).resolve

    def step(self, card, action, case, shock: Shock | None = None, receipts=(), **params):
        """Resolve one request, with ``shock``'s outside change landing before its write and the
        ``receipts`` come since; every port."""
        request = {"credential": card, "draft": Act(action, case, params)}
        given = {"disturbance input": {"disturbance": shock or Shock()}}
        given |= {"request": request, "receipt input": {"receipts": tuple(receipts)}}
        self.x, seen = self.resolve(self.x, given)
        return seen

    def move(self, card: str, action: str, case: object, shock: Shock | None = None, **params):
        """One request's reply."""
        return self.step(card, action, case, shock, **params)["reply.result"]

    def receive(self, *receipts: Receipt):
        """Settle ``receipts`` come after their calls: they ride on a maintainer's assessment (F-35)."""
        return self.step("tok-mia", dl.A_Y, None, receipts=receipts)["reply.result"]

    def assess(self, card: str):
        """The assessment: each metric against its range, or the refusal."""
        seen = self.step(card, dl.A_Y, None)
        reply = seen["reply.result"]
        return reply if reply.decision_state == "refused" else seen["metric evaluation.metrics"]

    def listing(self, card: str):
        """The actor's listing, each row with the guide's plays for its role and stage (C-B5.3)."""
        return listing.evaluate(self.bound, self.x, card)


def season() -> None:
    """A season at level 3: each move and outside event with its result, then the assessment and payouts."""
    g, ok, low = Guild(), {"code_review": 9, "ci_tests": 9}, {"code_review": 6, "ci_tests": 9}

    def done(issue, who, cred, checks):  # the host merges, the checks run, the credit tool runs
        return lambda: (
            l2.merge(g.host, issue, who),
            checks_run(g.host, {issue: checks}),
            l2.credit_run(g.host, {issue: cred}),
        )

    def estimate():
        rows = g.listing("tok-cy").rows
        return next(r.estimate.l_hat[0] for r in rows if (r.action, r.case) == ("credit", "i1"))

    bob_first, tag = Shock({("i3", "claimant"): "bob"}), ("alice", "doc", True)
    steps = (
        ("tok-alice", "claim", "i1", {"claimant": "alice"}),
        ("tok-bob", "claim", "i2", {"claimant": "bob"}),
        (
            "host: alice's change closes i1, code review 6; credit run w1: 6.0",
            done("i1", "alice", 6.0, low),
        ),
        ("tok-cy", "credit", "i1", {}),
        (
            "host: a second review of i1's change, code review 8",
            lambda: checks_run(g.host, {"i1": ok}),
        ),
        ("listing: the curator's estimate of concentration", lambda: print("   ", estimate())),
        ("tok-cy", "credit", "i1", {}),
        ("host: bob self-assigns i3 while alice's claim on it is decided", lambda: None),
        ("tok-alice", "claim", "i3", {"claimant": "alice"}, bob_first),
        ("host: bob's change closes i2; credit run w1: 2.0", done("i2", "bob", 2.0, ok)),
        ("tok-cy", "credit", "i2", {}),
        (
            "revision: weights w2; the credit tool reruns: i1 3.0",
            lambda: (g.revise("w2", True), l2.credit_run(g.host, {"i1": 3.0})),
        ),
        ("tok-cy", "recredit", "i1", {}),
        ("tok-cy", "distribute", LIBRARY, {}),
        ("tok-sam", "distribute", LIBRARY, {}),
        ("consent bot: a doc tag on a message of alice's, consented", lambda: tagged(g.host, *tag)),
        ("tok-cy", "recognise", "alice", {}),
        ("tok-cy", "flag", "bob", {"reason": "paired accounts"}),
        ("tok-mia", "judge", "bob", {"sanction": "suspension"}),
        ("tok-mia", "judge", "bob", {"sanction": "warning"}),
        (f"clock: {l2.AGE_LIMIT} days on", lambda: setattr(g, "days", l2.AGE_LIMIT)),
    )
    print(f"guild level 3, weights {g.weights}; pool {POOL}, check floor {FLOOR}")
    for step in steps:
        if len(step) == 2:
            print(f"  [{step[0]}]")
            step[1]()
            continue
        card, action, case, p, *shock = step
        said = " ".join(f"{k}={v}" for k, v in p.items())
        reply = g.move(card, action, case, *shock, **p)
        print(f"  {card:<9} {action:<10} {case:<7} {said:<14} -> {l2.line(reply)}")
    values, within, _ = g.assess("tok-mia")
    for n, v, inside in zip(METRICS, values, within):
        print(f"assessment: {n} {v:g}{'' if inside else ' (outside its range)'}")
    v = g.host.values()
    print("payouts:", v[(LIBRARY, "payouts")])
    print("contributors:", {c: (v[(c, "recognised")], v[(c, "sanctions")]) for c in CONTRIBUTORS})


if __name__ == "__main__":
    season()
