# A first game: the neighbourhood tool library

This page walks through one small, complete byoo game, for a designer who has read nothing else about byoo. The
byoo words it uses are listed after the code, with links to the [glossary](../vocabulary/glossary.md).

## What you are making

A neighbourhood keeps a shelf of shared tools: a drill, a ladder, a saw. Members borrow a tool and bring it back. A
tool can be with only one member at a time, and no loan may run longer than the loan length, 14 days. A committee
sets the loan length. It can change it, but not by borrowing or returning anything: it changes the game itself.

The whole game is one file, [`tool_library.py`](tool_library.py), shown here in full in six parts.

## The code

**The header.** What the file is, then the parts of byoo it uses; you need not follow them to follow the game. byoo
is not yet an installed package, so the run command puts its `spec` and `tests` folders on the path. `support.world`
is test support's stand-in for the outside world, used because this game has no links to anything outside it.

```python
"""The neighbourhood tool library: the game of the designer's page, docs/guides/simple-game.md."""

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld
```

**What the game knows.** The loan length, the tools (each tool is a *case*: one thing that moves through the game)
and the members' cards. A real library would keep its members elsewhere; here two will do.

```python
LOAN_DAYS = 14  # the longest loan: the committee's rule, changed only by a revision
TOOLS = ("drill", "ladder", "saw")  # each tool is a case
CARDS = {"tok-ana": Who("ana"), "tok-ben": Who("ben")}  # the members' library cards
```

**How a tool moves, and the one check.** A borrow puts a tool *on loan*; a return puts it back *on shelf*. These
are the tool's *stages*. A borrow must ask for between 1 and `LOAN_DAYS` days.

```python
def moves_to(action: str, at: Pos | None, params: dict) -> Pos:
    """Where a tool goes: a borrow puts it on loan, a return puts it back on the shelf."""
    return Pos("on loan") if action == "borrow" else Pos("on shelf")


def within_loan_length(x: base.Belief) -> bool:
    """The borrow asks for at least one day and no more than the loan length."""
    return 0 < x.param("days") <= LOAN_DAYS
```

**The game.** Two actions. A borrow is open only for a tool no one holds (never lent, or back on the shelf), so a
second borrow of a tool on loan is refused. A return is open only for a tool on loan. A *guard* ties a check to an
action: `MUST` means the borrow is refused unless `within_loan_length` holds. The empty set in the `Condition` says
the check reads no fact, only the move's own `days`; the empty sets in `scope` say no stage lets a move write a fact.

```python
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
```

**Who is asking.** Each request carries a card. A known card names a member; an unknown one is refused. The base
first checks that the request is well formed (a known action, a known tool) and hands that verdict in as `after`;
if it refused, the first two lines answer "not evaluated", so a request is refused once, for its first fault.

```python
def identify(request: dict) -> dict:
    """Who is asking: a member whose card the library knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    member = CARDS.get(request["credential"])
    refused = base.refused([("card not known", "credential")])
    return {"actor": member, "verdict": ALLOWED if member else refused}
```

**Putting it to work.** `rig` binds the game to byoo's base, with every tool on the shelf, and gives back `play`,
which takes one move and says its result and where the tool now is. Admitted is not done: an admitted move is
*applied* (done at once), *queued* (waiting on something outside the game) or *stale* (it waited, things changed, and
it will not be done). Here nothing can hold a move up or change under it (the one rule reads only the move's own
days, and the stand-in world confirms each move at once), so each admitted move is applied. A move admitted with a
warning (a `SHOULD` guard not met, or one that cannot be determined) says so, with the reason. If an admitted decision
comes back with no move made, neither applied, queued nor stale, the line says the decision alone. A refused decision
has no move to apply, and a tool not in the library has no stage to show. Most of `rig` is plumbing the base needs
today; copy it as it is: the stand-in actuator, the `[]` (the game's sensors: none), `nothing_else` (no change from
outside, no receipts coming in) and `state["held"]` (where each tool is). The last block, the three moves it plays and
prints, is the part to change.

```python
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
```

Any member may return a tool, not only the one who borrowed it. A game that cares would record who holds each tool.

## The words you need

- [**game**](../vocabulary/glossary.md#start-here): a world model and rules that players play to coordinate real work.
- [**world model**](../vocabulary/glossary.md#start-here): the facts the game keeps track of, and how they change.
- [**rules**](../vocabulary/glossary.md#start-here): what a player may do, at which stage, and under what conditions.
- [**case**](../vocabulary/glossary.md#start-here): one thing moving through the game; here, one tool.
- [**stage**](../vocabulary/glossary.md#start-here): a named step a case is at; here, *on loan* or *on shelf*.
- [**action**](../vocabulary/glossary.md#start-here): a kind of thing a player can do; here, borrow and return.
- [**move**](../vocabulary/glossary.md#start-here): one action a player takes, now, which the game checks and applies.
- [**result**](../vocabulary/glossary.md#start-here): how a move was settled: refused with a reason, or admitted (with a warning, if any) and then applied, queued or stale.
- [**player**](../vocabulary/glossary.md#start-here): whoever makes moves; here, a member.
- [**bare game**](../vocabulary/glossary.md#start-here): a game with only a world model and rules, as this one is.
- [**rig**](../vocabulary/glossary.md#start-here): a game bound to what it needs to run, as `rig()` does.
- [**governance**](../vocabulary/glossary.md#start-here): whoever adopts changes to the game; here, the committee.
- [**rules of change**](../vocabulary/glossary.md#start-here): how the game's own rules may be changed, and by whom.
- [**revision**](../vocabulary/glossary.md#start-here): a change to the game, adopted and put into use as a new version.
- [**custodian**](../vocabulary/glossary.md#start-here): whoever runs the game, checks who is asking and puts adopted versions into use; here `Custodian(identify)` is its card check.
- [**base**](../vocabulary/glossary.md#start-here): byoo's own machinery, which checks and applies every move for any game.
- [**verdict**](../vocabulary/glossary.md#start-here): what a check returns: true, false or cannot be determined; for a card, verified (`ALLOWED` in the code) or a refusal.
- [**guard**](../vocabulary/glossary.md#start-here): a check an action must pass, with its strength (`MUST`).

## What a simple game can skip

- **Roles, metrics and a ledger.** A bare game has none: every member may do everything, and nothing is measured or recorded in the game. A game that adds a metric or a ledger binds one more part for it in `rig()`: for a metric, the measures that compute it, as `bind(..., oracle_calls=oracle_calls(MEASURES))`; for a ledger, the pipeline that writes its records, as `Custodian(identify, pipeline)`. `oracle_calls` and `Custodian` come from `logical.components`, and `bind` stops with an error naming any part left out.
- **Sequencing rules and the engine.** A game that declares no order for its moves is run by the base alone: one process, each move checked and applied at once. Only a game that declares an order needs the separate engine (CometBFT).
- **Couplings.** No rule here depends on another part of the game.
- **Sensors and actuators.** The game reads nothing from outside and acts on nothing outside. (The code still hands the base an actuator that does nothing, because the base asks for one today.)
- **Playbooks.** No written guidance for members beyond the rules themselves.
- **The evidence-grade profile.** Extra safeguards that make a ledger's records fit to stand as evidence, for example in an audit; with no ledger, there is nothing to safeguard.

## Changing a rule

Say the committee wants loans of up to 21 days. No member can make that happen by playing: no action changes
`LOAN_DAYS`, and none should. A change to the rules is a revision, not a move. Its rules of change say who may
propose and how it is decided; this bare game's code declares none, so they are the committee's own way of deciding.

1. **Proposed.** Someone the rules of change allow, such as the game's designer, writes the change: `LOAN_DAYS = 21` in `tool_library.py`, and the same line on this page.
2. **Adopted.** The committee decides on it as its rules of change say, for example by a vote.
3. **Put into use.** The custodian stops the old version and runs the new one; from then on a borrow of up to 21 days
   is admitted. This demo keeps its state in memory, so a restart forgets the loans out. The test's over-long borrow is
   `LOAN_DAYS + 1`, so it follows the new length: run `uv run pytest tests/guides` again to check.

A move works inside the rules in force; a revision changes which rules are in force. Play is fast, revision slow.

## Run it

From the repository's root, after installing as the [README](../../README.md) says:
```
PYTHONPATH=spec:tests uv run python docs/guides/tool_library.py
```

It prints:
```
ana borrows the drill: admitted and applied; the drill is on loan
ben borrows the drill: refused (not afforded); the drill is on loan
ana returns the drill: admitted and applied; the drill is on shelf
```

*Not afforded* means the action is not open at the tool's stage. The test `uv run pytest tests/guides` plays the
same moves, a borrow longer than the loan length, and an unknown card.
