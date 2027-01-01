"""The guild's declaration (WP40-G1; D-2): a phase 3 design test of the contracts, not phase 5's examples.

Written against the contracts at these Versions (``notes/mission-2/architecture/contracts/``, as merged with WP39):
parts C-P1 0.7, C-P2 0.8, C-P5 0.2; couplings C-K1 0.2, C-K2 0.6, C-K5 0.3, C-K6 0.3; bindings C-B1 0.8,
C-B3 0.11, C-B4 0.2; adapter C-B5 0.22. It imports ``spec/`` and edits none of it.

The case is the spike's (``spike.md``, section 7): a guild keeps a library on a hosted repository, and work is taken
up from below. A contributor claims an issue; the game checks the claim (the issue is open for claims, the claimant is
under the claim limit) and, once the host has merged the claimant's pull request closing the issue and the
contribution-credit tool has run, a curator credits the work with the value the credit reading gives. The credit
move has no parameter, so no amount can come from the claimant's say-so. A claim ages, and a maintainer may expire it
past the age limit. The weights the credit tool uses are the version in force: changing them is a revision, a new
game version, and a reading computed under other weights cannot be credited.

Names, parameters and layout are byoo's own; a choice no source makes is the designer's, marked so.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime

from functional import base as ex
from functional.base import Pos
from logical.declarations import (
    Action,
    Condition,
    EventKind,
    GameDeclaration,
    LogRule,
    Roles,
    Updates,
    declares,
)

CONTRACTS = {
    "parts": {"C-P1": "0.7", "C-P2": "0.8", "C-P5": "0.2"},
    "couplings": {"C-K1": "0.2", "C-K2": "0.6", "C-K5": "0.3", "C-K6": "0.3"},
    "bindings": {"C-B1": "0.8", "C-B3": "0.11", "C-B4": "0.2"},
    "adapter": {"C-B5": "0.22"},
}
"""The contract Versions this declaration is written against (R-4)."""
REPOSITORY, CREDIT = "repository events", "contribution credit"
"""The sources the game trusts: the host's event deliveries (H1) and the credit tool's runs (H2)."""
CLAIM_LIMIT = 2
"""Open claims a contributor may hold at once (designer's choice, against stale claims, spike S32)."""
AGE_LIMIT = 30
"""Days after which a claim may be expired (after the 30 days of spike S29)."""
WEIGHTS = "w1"
"""The credit tool's weights in force at the first game version (designer's choice of name)."""


def procedure(weights: str) -> str:
    """The procedure a credit reading declares: the tool's run under the named weights."""
    return f"credit run, weights {weights}"


def _reading(x: ex.Belief, fact: str, source: str) -> ex.Read | None:
    """The move's case's reading of ``fact``, where it comes from ``source``; none otherwise."""
    r = x.observation.get((x.case, fact))
    return r if r is not None and r.source == source else None


def help_wanted(x: ex.Belief) -> bool | None:
    """The host labels the issue as open for claims (after spike S29's help-wanted label)."""
    r = _reading(x, "help_wanted", REPOSITORY)
    return None if r is None else r.value is True


def under_claim_limit(x: ex.Belief) -> bool | None:
    """The claimant holds fewer than ``CLAIM_LIMIT`` open claims, as the host's count of open assignments reads.

    The count is a derived kind (C-P1.8, C-K2.3): the host computes it across the repository's issues, and each issue
    reads the same count, since a condition reads only its own case's facts.
    """
    r = _reading(x, "open_claims", REPOSITORY)
    return None if r is None else r.value.get(x.param("claimant"), 0) < CLAIM_LIMIT


def claim_aged(x: ex.Belief) -> bool | None:
    """The claim is at least ``AGE_LIMIT`` days old by the clock: the host's assignment time against the clock's."""
    at, now = _reading(x, "claimed_at", REPOSITORY), x.observation.get((x.case, "clock"))
    if at is None or now is None or at.value is None:
        return None
    return (datetime.fromisoformat(now.value) - datetime.fromisoformat(at.value)).days >= AGE_LIMIT


def merged_by_claimant(x: ex.Belief) -> bool | None:
    """A merged pull request closing the issue is read from the host, and its author is the claimant."""
    merged, claimant = _reading(x, "merged_by", REPOSITORY), _reading(x, "claimant", REPOSITORY)
    if merged is None or claimant is None:
        return None
    return merged.value is not None and merged.value == claimant.value


def credit_read(weights: str):
    """The credit tool's reading for the issue, a number computed under the weights in force."""

    def credit_read(x: ex.Belief) -> bool | None:
        r = _reading(x, "cred", CREDIT)
        if r is None:
            return None
        number = isinstance(r.value, int | float) and not isinstance(r.value, bool)
        return number and r.value >= 0 and r.procedure == procedure(weights)

    return credit_read


def credited(state: Mapping, params: Mapping, time: int) -> dict:
    """The credit move's update: the credit entered is the credit reading's value, never a parameter."""
    return {"credited": state["cred"]}


def tau(action: str, at: Pos | None, p: Mapping[str, object]) -> Pos:
    """A claim holds the issue; a release or an expiry reopens it; a credit closes it."""
    stage = {"claim": "claimed", "credit": "credited"}.get(action, "open")
    return Pos(stage, status="closed" if stage == "credited" else "open")


def _claimant(p: Mapping[str, object]) -> bool:
    return isinstance(v := p.get("claimant"), str) and bool(v.strip())


ROLES = ("contributor", "maintainer", "curator")
"""The sketch's roles less the steward, whose distribution this unit leaves out (spike, section 7)."""
MU = {r: frozenset({r}) for r in ROLES}
"""Claims to roles: the host's account roles, inherited as the game's identity (H6; designer's choice)."""
GRANTS = frozenset(
    {
        ("contributor", "claim", "open"),
        ("contributor", "release", "claimed"),
        ("maintainer", "release", "claimed"),
        ("maintainer", "expire", "claimed"),
        ("curator", "credit", "claimed"),
    }
)
EVENTS = (
    EventKind("claimed", action="claim", fields=("claimant",)),
    EventKind("credited", action="credit", fields=("move_result",)),
)


def _source(e: ex.Event, positions: Mapping, obs: Mapping) -> dict:
    """The credit reading an entry rests on, its source and procedure: the ledger's rule carries only its value."""
    r = obs.get((e.case, "cred"))
    return {"reading": None if r is None else (r.source, r.procedure)}


LEDGER = (
    LogRule("claimed", "registry", fields=("claimant",)),
    LogRule(
        "credited",
        "registry",
        fields=(),
        observation_variables=("cred", "merged_by", "claimant"),
        derive=_source,
    ),
)
"""The registry of claims and credits (S01's registry): who claimed, what merged, what was credited, from which reading."""


def guild(weights: str = WEIGHTS) -> GameDeclaration:
    """The guild's declaration at the game version whose credit weights are ``weights``."""
    unclaim = {"values": lambda p: {"claimant": None}}
    return GameDeclaration(
        "guild",
        (
            Action(
                "claim",
                frozenset({"claimant"}),
                ("open",),
                values=declares("claimant"),
                wr=frozenset({"claimant", "claimed_at"}),  # the host supplies the assignment's time
                valid=_claimant,
                guards=(("MUST", "help_wanted"), ("MUST", "under_claim_limit")),
            ),
            Action("release", at=("claimed",), **unclaim),
            Action("expire", at=("claimed",), guards=(("MUST", "claim_aged"),), **unclaim),
            Action(
                "credit",
                at=("claimed",),
                wr=frozenset({"credited"}),
                guards=(("MUST", "merged_by_claimant"), ("MUST", "credit_read")),
                update="credit",
            ),
        ),
        tau,
        {"open": {"claimant", "claimed_at"}, "claimed": {"claimant", "credited"}},
        (
            Condition("help_wanted", help_wanted, frozenset({"help_wanted"})),
            Condition("under_claim_limit", under_claim_limit, frozenset({"open_claims"})),
            Condition("claim_aged", claim_aged, frozenset({"claimed_at", "clock"})),
            Condition(
                "merged_by_claimant", merged_by_claimant, frozenset({"merged_by", "claimant"})
            ),
            Condition("credit_read", credit_read(weights), frozenset({"cred"})),
        ),
        roles=Roles(MU, GRANTS),
        ledger=LEDGER,
        events=EVENTS,
        sigma_reads="case",
        updates=Updates(
            {"credit": credited},
            writes={"credit": frozenset({"credited"})},
            reads={"credit": frozenset({"cred"})},
        ),
        shape={"credited": float},
    )
