"""The firm at level 1 (WP40-G4.1): a bare game, the world model and the rules on the base alone.

Phase 3 design test, not phase 5's examples (R-18). One file, bound by ``rig()`` as docs/guides/simple-game.md
binds the tool library. Written against C-P1 0.7, C-P2 0.8, C-K2 0.6, C-B4 0.2 and C-B5 0.22
(`notes/mission-2/architecture/contracts/`), importing ``spec/`` without editing it.

A work item is a case. Anyone assigns an unassigned item to a person on the roster, and the game refuses the
assignment past the person's qualifications or free hours; the assignee completes it, which frees the hours. The
roster and the work list are the game's own facts, fixed like the tool library's loan length and changed only by a
revision. Who holds an item is its stage, ``with <person>``: spec/ reads a guard's facts on its move's case alone
but every case's position, so hours committed are summed over every item's stage. Every name and number is the
designer's, from the spike's sketch (`../spike.md`, section 5).
"""

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld

PEOPLE = {
    "ann": (frozenset({"drafting", "structural", "seal"}), 10),
    "ben": (frozenset({"drafting"}), 30),
    "cal": (frozenset({"drafting", "structural", "seal"}), 20),
}
"""The roster: each person's qualifications and capacity in hours for the period (the designer's)."""
ITEMS = {
    "w1": (frozenset({"drafting"}), 12, "2027-01-15"),
    "w2": (frozenset({"structural", "seal"}), 8, "2027-01-22"),
    "w3": (frozenset({"drafting"}), 25, "2027-01-29"),
}
"""The work list: each item's qualifications needed, hours and deadline (carried, not checked, at level 1)."""
CARDS = {f"tok-{p}": Who(p) for p in PEOPLE}
WITH = tuple(f"with {p}" for p in PEOPLE)


def moves_to(action: str, at: Pos | None, params: dict) -> Pos:
    """Where an item goes: an assignment puts it with the assignee, a completion closes it."""
    return Pos(f"with {params['assignee']}") if action == "assign" else Pos("done", status="closed")


def qualified(x: base.Belief) -> bool:
    """The assignee holds every qualification the item needs."""
    return ITEMS[x.case][0] <= PEOPLE[x.param("assignee")][0]


def has_capacity(x: base.Belief) -> bool:
    """The item's hours fit the assignee's capacity less the hours of the items already with them."""
    who = x.param("assignee")
    held = sum(ITEMS[c][1] for c, at in x.positions.items() if at and at.stage == f"with {who}")
    return ITEMS[x.case][1] <= PEOPLE[who][1] - held


def game() -> GameDeclaration:
    """The game: assign an unassigned item, under the two MUST guards, and complete an assigned one."""
    assign = Action(
        "assign",
        params=frozenset({"assignee"}),
        at=(None,),
        valid=lambda p: isinstance(p.get("assignee"), str) and p["assignee"] in PEOPLE,
        guards=(("MUST", "qualified"), ("MUST", "has_capacity")),
    )
    complete = Action("complete", at=WITH)
    conditions = (
        Condition("qualified", qualified, frozenset()),
        Condition("has_capacity", has_capacity, frozenset()),
    )
    scope = dict.fromkeys((*WITH, "done"), frozenset())  # no stage writes a fact
    return GameDeclaration("firm", (assign, complete), moves_to, scope, conditions)


def identify(request: dict) -> dict:
    """Who is asking: a person whose card the firm knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    person = CARDS.get(request["credential"])
    refused = base.refused([("card not known", "credential")])
    return {"actor": person, "verdict": ALLOWED if person else refused}


def rig():
    """The game bound to the base, as a function that plays one move and says how it went."""
    world = EmulatedWorld({})  # a stand-in that holds nothing: the game has no hookups
    bound = bind(game(), [], Actuator(game(), world), Custodian(identify))
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState(dict.fromkeys(ITEMS))}

    def play(card: str, action: str, item: str, **params: object) -> str:
        nonlocal state
        request = {"credential": card, "draft": Act(action, item, params)}
        nothing_else = {
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        state, seen = resolve(state, {"request": request, **nothing_else})
        r = seen["reply.result"]  # the result: the decision and, where a move was made, its state
        d, said = r.decision, r.decision_state  # admitted, admitted with a warning, or refused
        if said == "refused":  # the reasons, each a kind and what it names: a refusal's first kind
            found = [(k[0], ", ".join(n)) for _, k, n in d.refusals if k]
        else:  # or a warning's kind and its guard
            found = d.warnings
        kind, names = found[0] if found else ("", "")  # the first reason, and what it names
        said += (f" ({kind}: {names})" if names else f" ({kind})") if kind else ""
        said += f" and {r.move_state}" if r.move_state else ""
        if item not in tuple(ITEMS):  # not an item of the work list (a list, say): no stage
            return said
        at = state["held"].sigma[item]  # the item's stage
        return f"{said}; {item} is {at.stage if at else 'unassigned'}"

    return play


def main() -> None:
    """Play the core and a completion, and print each move."""
    play = rig()
    print("ann assigns w1 to ben:", play("tok-ann", "assign", "w1", assignee="ben"))
    print("ann assigns w2 to ben:", play("tok-ann", "assign", "w2", assignee="ben"))
    print("ann assigns w3 to ben:", play("tok-ann", "assign", "w3", assignee="ben"))
    print("ann assigns w2 to cal:", play("tok-ann", "assign", "w2", assignee="cal"))
    print("ben completes w1:", play("tok-ben", "complete", "w1"))
    print("ann assigns w3 to ben:", play("tok-ann", "assign", "w3", assignee="ben"))


if __name__ == "__main__":
    main()
