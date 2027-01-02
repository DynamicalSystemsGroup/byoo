"""The guild at level 1, simplistic (WP40-G1.1): a phase 3 design test of the contracts, not phase 5's examples.

A guild keeps an open-source library, and work is taken up from below: a contributor claims an issue, and the game
checks the claim. At this level the game holds only that much: an issue is open or claimed, a claim names its
claimant, the first claim to arrive holds the issue, and a release reopens it. Crediting the work (from a credit
reading through a sensor), the claim limit and claim ageing are level 2's (the spike, ``../spike.md``, section 7).

Written, as ``docs/guides/tool_library.py`` is, against the contracts at their Versions on dev before WP40-T4's
revisions (WP40-L1b): parts C-P1 0.7 (the world model) and C-P2 0.8 (the rules), couplings C-K2 0.6, bindings C-B4
0.2 (who is asking) and adapter C-B5 0.22 (intake). Names are byoo's own.
"""

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld

ISSUES = ("i1", "i2", "i3")  # each issue is a case (designer's choice: three)
CARDS = {"tok-alice": Who("alice"), "tok-bob": Who("bob")}  # the contributors' accounts


def moves_to(action: str, at: Pos | None, params: dict) -> Pos:
    """Where an issue goes: a claim holds it, a release reopens it."""
    return Pos("claimed") if action == "claim" else Pos("open")


def names_a_claimant(x: base.Belief) -> bool:
    """The claim names who takes the issue up: a name that is not blank."""
    claimant = x.param("claimant")
    return isinstance(claimant, str) and bool(claimant.strip())


def game() -> GameDeclaration:
    """The game: a claim is open only for an issue no one holds; a release only for one held."""
    claim = Action(
        "claim",
        params=frozenset({"claimant"}),
        at=(None, "open"),  # never claimed, or released: no one holds it
        guards=(("MUST", "names_a_claimant"),),
    )
    release = Action("release", at=("claimed",))
    condition = Condition("names_a_claimant", names_a_claimant, frozenset())
    scope = {"open": set(), "claimed": set()}  # no stage writes a fact
    return GameDeclaration("guild", (claim, release), moves_to, scope, (condition,))


def identify(request: dict) -> dict:
    """Who is asking: a contributor whose account the guild knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = CARDS.get(request["credential"])
    refused = base.refused([("account not known", "credential")])
    return {"actor": who, "verdict": ALLOWED if who else refused}


def rig():
    """The game bound to the base, as a function that plays one move and says how it went."""
    world = EmulatedWorld({})  # a stand-in that holds nothing: the game has no hookups
    bound = bind(game(), [], Actuator(game(), world), Custodian(identify))
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState(dict.fromkeys(ISSUES))}

    def play(card: str, action: str, issue: str, **params: object) -> str:
        nonlocal state
        request = {"credential": card, "draft": Act(action, issue, params)}
        nothing_else = {
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        state, seen = resolve(state, {"request": request, **nothing_else})
        r = seen["reply.result"]  # the result: the decision and, where a move was made, its state
        d, said = r.decision, r.decision_state  # admitted, admitted with a warning, or refused
        found = [kinds for _, kinds, _ in d.refusals] if said == "refused" else d.warnings
        why = found[0] if found else ()  # the first reason: a refusal's kinds, or a warning
        said += (f" ({why[0]})" if why else "") + (f" and {r.move_state}" if r.move_state else "")
        if issue not in ISSUES:  # not an issue of the game (a list, say), so it has no stage
            return said
        at = state["held"].sigma[issue]  # the issue's stage
        return f"{said}; {issue} is {at.stage if at else 'open'}"

    return play


if __name__ == "__main__":
    play = rig()
    print("alice claims i1:  ", play("tok-alice", "claim", "i1", claimant="alice"))
    print("bob claims i1:    ", play("tok-bob", "claim", "i1", claimant="bob"))
    print("bob claims i2:    ", play("tok-bob", "claim", "i2", claimant="bob"))
    print("alice releases i1:", play("tok-alice", "release", "i1"))
    print("bob claims i1:    ", play("tok-bob", "claim", "i1", claimant="bob"))
