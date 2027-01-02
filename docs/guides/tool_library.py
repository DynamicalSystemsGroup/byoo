"""The neighbourhood tool library: the game of the designer's page, docs/guides/simple-game.md."""

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld

LOAN_DAYS = 14  # the longest loan: the committee's rule, changed only by a revision
TOOLS = ("drill", "ladder", "saw")  # each tool is a case
CARDS = {"tok-ana": Who("ana"), "tok-ben": Who("ben")}  # the members' library cards


def moves_to(action: str, at: Pos | None, params: dict) -> Pos:
    """Where a tool goes: a borrow puts it on loan, a return puts it back on the shelf."""
    return Pos("on loan") if action == "borrow" else Pos("on shelf")


def within_loan_length(x: base.Belief) -> bool:
    """The borrow asks for at least one day and no more than the loan length."""
    return 0 < x.param("days") <= LOAN_DAYS


def game() -> GameDeclaration:
    """The game: two actions, the stages each is open at, and the one condition a borrow must meet."""
    borrow = Action(
        "borrow",
        params=frozenset({"days"}),
        at=(None, "on shelf"),  # never lent, or back on the shelf: no one holds it
        guards=(("MUST", "within_loan_length"),),
    )
    give_back = Action("return", at=("on loan",))
    condition = Condition("within_loan_length", within_loan_length, frozenset())
    scope = {"on loan": set(), "on shelf": set()}  # no stage writes a fact
    return GameDeclaration("tool library", (borrow, give_back), moves_to, scope, (condition,))


def identify(request: dict) -> dict:
    """Who is asking: a member whose card the library knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    member = CARDS.get(request["credential"])
    refused = base.refused([("card not known", "credential")])
    return {"actor": member, "verdict": ALLOWED if member else refused}


def rig():
    """The game bound to the base, as a function that plays one move and says how it went."""
    world = EmulatedWorld({})  # a stand-in that holds nothing: the game has no hookups
    bound = bind(game(), [], Actuator(game(), world), Custodian(identify))
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState(dict.fromkeys(TOOLS))}

    def play(card: str, action: str, tool: str, **params: object) -> str:
        nonlocal state
        request = {"credential": card, "draft": Act(action, tool, params)}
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
        if tool not in TOOLS:  # not a tool of the library (a list, say), so it has no stage
            return said
        at = state["held"].sigma[tool]  # the tool's stage
        return f"{said}; the {tool} is {at.stage if at else 'on shelf'}"

    return play


if __name__ == "__main__":
    play = rig()
    print("ana borrows the drill:", play("tok-ana", "borrow", "drill", days=7))
    print("ben borrows the drill:", play("tok-ben", "borrow", "drill", days=3))
    print("ana returns the drill:", play("tok-ana", "return", "drill"))
