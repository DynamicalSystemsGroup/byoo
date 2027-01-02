"""The guild at level 2, pragmatic (WP40-G1.2): a phase 3 design test of the contracts, not phase 5's examples.

Level 1 (``../level1/guild_level1.py``) is imported unedited. Level 2 adds, from the spike's sketch (section 7), the
roles, the claim limit, claim ageing, credit from the credit tool's reading through a sensor (never the claimant's
say-so), the credit weights as the game version, and the registry ledger. Its hookups are emulated after the spike's
table, with no network call and no credential (R-9): H1, the host's events (a sensor, with one derived kind); H2, the
credit tool (a sensor whose procedure names its weights); H4, assignment (the kit's actuator); H6, the accounts (the
authority). Restored from WP40-G1's paused commit ``10f0b8a33``. Written against the contracts at ``CONTRACTS``'s
Versions, on C-P2.6 as ``spec/`` has it (no actor in a guard yet, base defect 18). A choice no source makes is the
designer's, marked so.
"""

import math
import sys
from collections import Counter
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path

LEVEL1 = str(Path(__file__).resolve().parents[1] / "level1")
if LEVEL1 not in sys.path:
    sys.path.insert(0, LEVEL1)
import guild_level1 as l1  # level 1, imported as it stands
from functional import base as ex
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical import declarations as dl
from logical.binding import ClockSensor
from logical.components import BASE, Custodian
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor

CONTRACTS = {
    "parts": {"C-P1": "0.8", "C-P2": "0.11", "C-P5": "0.2"},
    "couplings": {"C-K1": "0.2", "C-K2": "0.7", "C-K5": "0.3", "C-K6": "0.3"},
    "bindings": {"C-B1": "0.8", "C-B3": "0.11", "C-B4": "0.2"},
    "adapter": {"C-B5": "0.25"},
}
REPOSITORY, CREDIT = "repository events", "contribution credit"  # the sources trusted: H1, H2
CLAIM_LIMIT = 2  # open claims a contributor may hold at once (designer's, against S32)
AGE_LIMIT = 30  # days after which a maintainer may expire a claim (after S29)
WEIGHTS = "w1"  # the credit weights in force at the first game version (designer's name)
ISSUES = dict.fromkeys(l1.ISSUES, True) | {"i4": False}  # labelled help wanted? (designer's)
FACTS = ("help_wanted", "claimant", "claimed_at", "merged_by", "open_claims")  # H1's deliveries
ROLES = ("contributor", "maintainer", "curator")  # the sketch's, less the steward (README)
# H6: each credential to its account and repository role, inherited as the game's claim
ACCOUNTS = {card: Who(w.subject, ("contributor",)) for card, w in l1.CARDS.items()}
ACCOUNTS |= {"tok-mia": Who("mia", ("maintainer",)), "tok-cy": Who("cy", ("curator",))}


procedure = "credit run, weights {}".format  # the procedure a credit reading declares (C-B1.13)


def _read(x: ex.Belief, fact: str, source: str) -> ex.Read | None:
    r = x.observation.get((x.case, fact))
    return r if r is not None and r.source == source else None


def help_wanted(x: ex.Belief) -> bool | None:
    """The host labels the issue as open for claims (after S29's help-wanted label)."""
    r = _read(x, "help_wanted", REPOSITORY)
    return None if r is None else r.value is True


def under_claim_limit(x: ex.Belief) -> bool | None:
    """The claimant holds fewer than ``CLAIM_LIMIT`` open claims, by the host's count (a derived kind, C-P1.8)."""
    r, claimant = _read(x, "open_claims", REPOSITORY), x.param("claimant")
    if r is None:
        return None
    return isinstance(claimant, str) and r.value.get(claimant, 0) < CLAIM_LIMIT


def claim_aged(x: ex.Belief) -> bool | None:
    """The claim is at least ``AGE_LIMIT`` days old: the host's assignment time against the clock's."""
    at, now = _read(x, "claimed_at", REPOSITORY), x.observation.get((x.case, "clock"))
    if at is None or now is None or at.value is None:
        return None
    return (datetime.fromisoformat(now.value) - datetime.fromisoformat(at.value)).days >= AGE_LIMIT


def merged_by_claimant(x: ex.Belief) -> bool | None:
    """A merged pull request closing the issue is read from the host, and its author is the claimant."""
    merged, claimant = _read(x, "merged_by", REPOSITORY), _read(x, "claimant", REPOSITORY)
    if merged is None or claimant is None:
        return None
    return merged.value is not None and merged.value == claimant.value


def credit_read(weights: str):
    """The credit tool's reading for the issue: a number of credit, computed under the weights in force."""

    def credit_read(x: ex.Belief) -> bool | None:
        r = _read(x, "cred", CREDIT)
        if r is None:
            return None
        number = isinstance(r.value, int | float) and not isinstance(r.value, bool)
        try:
            finite = number and math.isfinite(r.value) and r.value >= 0
        except OverflowError:  # an int too long for a float (base defect 34)
            finite = False
        return finite and r.procedure == procedure(weights)

    return credit_read


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """A credit closes the issue; otherwise level 1's map: a claim holds it, a release or an expiry reopens it."""
    return Pos("credited", status="closed") if action == "credit" else l1.moves_to(action, at, p)


def _source(e: ex.Event, positions: Mapping, obs: Mapping) -> dict:
    """The credit reading an entry rests on, its source and procedure: the log rule carries only its value (F-9)."""
    r = obs.get((e.case, "cred"))
    return {"reading": None if r is None else (r.source, r.procedure)}


def guild(weights: str = WEIGHTS) -> dl.GameDeclaration:
    """The guild's declaration at the game version whose credit weights are ``weights``."""
    unclaim = {"values": lambda p: {"claimant": None}}
    claim_guards = ("names_a_claimant", "help_wanted", "under_claim_limit")
    credit = dl.Action(
        "credit",
        at=("claimed",),
        wr=frozenset({"credited"}),
        guards=(("MUST", "merged_by_claimant"), ("MUST", "credit_read")),
        update="credit",
    )
    conditions = (
        dl.Condition("names_a_claimant", l1.names_a_claimant),  # level 1's check, reused
        dl.Condition("help_wanted", help_wanted, frozenset({"help_wanted"})),
        dl.Condition("under_claim_limit", under_claim_limit, frozenset({"open_claims"})),
        dl.Condition("claim_aged", claim_aged, frozenset({"claimed_at", "clock"})),
        dl.Condition(
            "merged_by_claimant", merged_by_claimant, frozenset({"merged_by", "claimant"})
        ),
        dl.Condition("credit_read", credit_read(weights), frozenset({"cred"})),
    )
    grants = {("contributor", "claim", "open"), ("curator", "credit", "claimed")}
    grants |= {(r, "release", "claimed") for r in ("contributor", "maintainer")}
    grants |= {("maintainer", "expire", "claimed")}
    return dl.GameDeclaration(
        "guild",
        (
            dl.Action(
                "claim",
                frozenset({"claimant"}),
                ("open",),
                values=dl.declares("claimant"),
                wr=frozenset({"claimant", "claimed_at"}),  # the host supplies the assignment's time
                guards=tuple(("MUST", c) for c in claim_guards),
            ),
            dl.Action("release", at=("claimed",), **unclaim),
            dl.Action("expire", at=("claimed",), guards=(("MUST", "claim_aged"),), **unclaim),
            credit,
        ),
        tau,
        {"open": {"claimant", "claimed_at"}, "claimed": {"claimant", "credited"}},
        conditions,
        roles=dl.Roles({r: frozenset({r}) for r in ROLES}, frozenset(grants)),
        ledger=(  # the registry (S01): who claimed, what merged, what was credited, from which reading
            dl.LogRule("claimed", "registry", fields=("claimant",)),
            dl.LogRule(
                "credited",
                "registry",
                fields=(),
                observation_variables=("cred", "merged_by", "claimant"),
                derive=_source,
            ),
        ),
        events=(
            dl.EventKind("claimed", action="claim", fields=("claimant",)),
            dl.EventKind("credited", action="credit", fields=("move_result",)),
        ),
        sigma_reads="case",
        updates=dl.Updates(  # the credit entered is the reading's value, never a parameter
            {"credit": lambda state, params, time: {"credited": state["cred"]}},
            writes={"credit": frozenset({"credited"})},
            reads={"credit": frozenset({"cred"})},
        ),
        shape={"credited": float},
    )


class Host(EmulatedWorld):
    """The emulated repository; each account's open assignments (till a merge) are derived (C-P1.8)."""

    def record(self, key):
        if key[1] != "open_claims":
            return super().record(key)
        rows = [k for k in self.held() if k[1] in ("claimant", "merged_by")]
        value = lambda case, v: (super(Host, self).record((case, v)) or (None, 0))[0]
        held = lambda c: isinstance(value(c, "claimant"), str) and value(c, "merged_by") is None
        cases = {c for c, _ in rows if held(c)}  # an assignee that is not text is not an account
        counts = Counter(value(c, "claimant") for c in cases)
        return dict(counts), sum(super(Host, self).record(k)[1] for k in rows)


def host() -> Host:
    """The repository at the start: every issue unassigned and unmerged; the credit tool has not run."""
    rows = ("claimant", "claimed_at", "merged_by")
    start = {(i, k): None for i in ISSUES for k in rows}
    return Host(start | {(i, "help_wanted"): w for i, w in ISSUES.items()})


def merge(world: Host, issue: str, author: str) -> None:
    """The host merges a pull request by ``author`` whose closing keyword closes ``issue``: outside the game."""
    world.put((issue, "merged_by"), author)


def credit_run(world: Host, values: Mapping[str, object]) -> None:
    """The credit tool runs over the repository and publishes each issue's credit: outside the game."""
    for issue, cred in values.items():
        world.put((issue, "cred"), cred)


def identify(request: Mapping) -> dict:
    """H6's authority: a credential is verified if the host issued it."""
    if stop := ex.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = ACCOUNTS.get(request["credential"])  # a card that is not text: F-14, base defect 16
    refused = ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ALLOWED if who else refused}


class Guild:
    """A rig of the guild: the emulated host, the days on its clock, the registry and the game version in force."""

    def __init__(self, weights: str = WEIGHTS) -> None:
        self.host, self.days, self.entries, self.heads = host(), 0, [], {}
        held = HeldState(dict.fromkeys(ISSUES, Pos("open")))
        self.x = {"world": self.host.snapshot(), "held": held}
        self.revise(weights, rerun=True)

    def now(self) -> datetime:
        """The emulated clock, read by the host's assignment times and by the clock sensor."""
        return datetime(2027, 1, 4, 9, tzinfo=UTC) + timedelta(days=self.days)  # designer's

    def registry(self, i: Mapping) -> dict:
        """The registry's pipeline: each entry linked to its case's last (C-B3.8), with the version in force."""
        out = []
        for e, payload, _ in i["payloads"]:
            z = ex.entry(e, payload, versions=dict(self.v), predecessor=self.heads.get(e.case))
            self.heads[e.case] = z.env.hash
            out.append(z)
        self.entries += out
        return {"entries": tuple(out)}

    def revise(self, weights: str, rerun: bool) -> None:
        """Put the game version with ``weights`` in force, outside play; ``rerun``: the tool runs under them."""
        self.weights, decl = weights, guild(weights)
        self.tool = weights if rerun else getattr(self, "tool", WEIGHTS)
        self.v = {"guild": weights}  # the versions in force each entry carries (C-B3.3)
        sensors = [
            Sensor(REPOSITORY, self.host, {k: k for k in FACTS}, procedure="webhook delivery"),
            Sensor(CREDIT, self.host, {"cred": "cred"}, procedure=procedure(self.tool)),
            ClockSensor(self.now),
        ]
        supply = lambda w, case, a, p: {"claimed_at": self.now().isoformat()}  # H4: the host's time
        actuator = Actuator(decl, self.host, supply=supply)
        custodian = Custodian(identify, self.registry)
        self.resolve = Evaluator(emulated_bind(decl, sensors, actuator, custodian), **BASE).resolve

    def move(self, card: str, action: str, issue: str, **params: object):
        """Resolve one request through the base alone, and give its reply."""
        request = {"credential": card, "draft": Act(action, issue, params)}
        quiet = {"disturbance input": {"disturbance": Shock()}, "receipt input": {"receipts": ()}}
        self.x, seen = self.resolve(self.x, {"request": request, **quiet})
        return seen["reply.result"]


def line(reply) -> str:
    """A reply in one line: how the move ended, or every reason that refused it (C-P2.11 stacks them)."""
    if reply.decision_state == "refused":
        found = sorted({n for _, kinds, names in reply.decision.refusals for n in (*kinds, *names)})
        return f"refused ({', '.join(found)})"
    return f"{reply.decision_state} and {reply.move_state}"


def season() -> None:
    """A season's moves, and the host's events between them, each printed with its result."""
    g = Guild()
    move = lambda card, action, issue, **p: print(
        f"  {card:<9} {action:<7} {issue} {' '.join(f'{k}={v}' for k, v in p.items()):<14}"
        f" -> {line(g.move(card, action, issue, **p))}"
    )

    def world(text, *events):
        for event in events:
            event()
        print(f"  [{text}]")

    print(f"guild, weights {g.weights}; claim limit {CLAIM_LIMIT}, age limit {AGE_LIMIT} days")
    move("tok-alice", "claim", "i1", claimant="alice")
    move("tok-bob", "claim", "i1", claimant="bob")
    move("tok-alice", "claim", "i2", claimant="alice")
    move("tok-alice", "claim", "i3", claimant="alice")
    merged = (lambda: merge(g.host, "i1", "alice"), lambda: credit_run(g.host, {"i1": 5.0}))
    world("host: alice's pull request closes i1; the credit tool runs under w1: i1 5.0", *merged)
    move("tok-cy", "credit", "i1", amount=100.0)
    move("tok-alice", "credit", "i1")
    move("tok-cy", "credit", "i1")
    world(f"clock: {AGE_LIMIT} days on", lambda: setattr(g, "days", AGE_LIMIT))
    move("tok-mia", "expire", "i2")
    move("tok-bob", "claim", "i2", claimant="bob")
    merged = (lambda: merge(g.host, "i2", "bob"), lambda: credit_run(g.host, {"i2": 4.5}))
    world("host: bob's pull request closes i2; the credit tool runs under w1: i2 4.5", *merged)
    world("revision: weights w2 in force; the tool still on w1", lambda: g.revise("w2", False))
    move("tok-cy", "credit", "i2")
    rerun = (lambda: g.revise("w2", True), lambda: credit_run(g.host, {"i1": 3.0, "i2": 4.0}))
    world("the credit tool reruns under w2: i1 3.0, i2 4.0", *rerun)
    move("tok-cy", "credit", "i2")
    print("registry:")
    for e in g.entries:
        who, v = e.env.actor.subject, e.env.versions
        print(f"  {e.env.kind:<8} {e.env.case} by {who:<5} {dict(e.payload)} {v}")


if __name__ == "__main__":
    season()
