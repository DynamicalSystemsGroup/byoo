"""The media outlet at level 1, simplistic (WP40-G3.1): a phase 3 design test, not phase 5's examples (R-9).

A bare game: the world model and the rules on the base alone, with no roles, metrics, ledger, hookups or sensors.
Written against the contracts at C-P1 0.7, C-P2 0.8, C-K2 0.6, C-B4 0.2 and C-B5 0.22; it imports ``spec/`` and edits
none of it. The sketch is the spike's (``../spike.md``, section 5); what no source gives is the designer's.

An issue moves proposed, drafted, reviewed, sent, assessed; a post is posted. The topic's news values are free words
(open question 12), the review judges each of the code's four principles in words (S15), and a reader's reply is
words: each is a parameter the base checks for shape and then keeps nowhere, since keeping it is the ledger's work
(level 2). The send goes to a segment; nothing is sent anywhere, since sending is a hookup's work (level 2).

Run from the repository's root: ``PYTHONPATH=spec:tests uv run --frozen python notes/mission-3/games/media_outlet/level1/media_outlet.py``.
"""

from collections.abc import Mapping

from functional import base
from functional.base import ALLOWED, Act, HeldState, Pos, Shock, Who
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian
from logical.declarations import Action, Condition, GameDeclaration
from support.world import Actuator, EmulatedWorld

PRINCIPLES = ("seek truth", "minimise harm", "act independently", "be accountable")
"""The four principles of the professional code (spike S15), each judged in words at review."""
SEGMENTS = ("all", "free", "paid")
"""Who an issue is sent to: the list's free and paid segments, or both (spike section 4, H2)."""
NEXT = {
    "propose": "proposed",
    "draft": "drafted",
    "review": "reviewed",
    "send": "sent",
    "assess": "assessed",
    "post": "posted",
}
ISSUES, POSTS = ("i1", "i2"), ("p1", "p2")  # the designer's
CASES = ISSUES + POSTS
CARDS = {"tok-ed": Who("ed"), "tok-wri": Who("wri"), "tok-mar": Who("mar")}
"""The editor, the writer and the marketer: at level 1 any card may make any move (no roles)."""


def moves_to(action: str, at: Pos | None, params: Mapping) -> Pos:
    """Each move takes its case one stage on; an assessed issue is closed."""
    return Pos(NEXT[action], status="closed") if action == "assess" else Pos(NEXT[action])


def words(v: object) -> bool:
    return isinstance(v, str) and bool(v.strip())


def judged(p: Mapping) -> bool:
    """A judgement names every principle once, each with its reason in words; a score is not a reason."""
    j = p.get("judgement")
    return isinstance(j, Mapping) and set(j) == set(PRINCIPLES) and all(map(words, j.values()))


def game() -> GameDeclaration:
    """The game: six actions, the stage each is open at, and the words or segment each must carry."""
    said = lambda *names: lambda p: all(words(p.get(n)) for n in names)
    actions = (
        Action(
            "propose",
            frozenset({"topic", "news_values"}),
            (None,),
            valid=said("topic", "news_values"),
            guards=(("MUST", "an issue"),),
        ),
        Action("draft", at=("proposed",)),
        Action("review", frozenset({"judgement"}), ("drafted",), valid=judged),
        Action(
            "send",
            frozenset({"segment"}),
            ("reviewed",),
            valid=lambda p: p.get("segment") in SEGMENTS,
        ),
        Action("assess", frozenset({"reply"}), ("sent",), valid=said("reply")),
        Action(
            "post", frozenset({"text"}), (None,), valid=said("text"), guards=(("MUST", "a post"),)
        ),
    )
    kinds = (
        Condition("an issue", lambda x: x.case in ISSUES, frozenset()),
        Condition("a post", lambda x: x.case in POSTS, frozenset()),
    )
    scope = dict.fromkeys(NEXT.values(), frozenset())
    return GameDeclaration("media outlet", actions, moves_to, scope, kinds)


def identify(request: dict) -> dict:
    """Who is asking: a card the outlet knows, or a refusal."""
    if stop := base.ended(request["after"]):
        return {"actor": None, "verdict": stop}
    who = CARDS.get(request["credential"])
    return {
        "actor": who,
        "verdict": ALLOWED if who else base.refused([("card not known", "credential")]),
    }


def rig():
    """The game bound to the base, as a function that plays one move and says how it went."""
    world = EmulatedWorld({})  # a stand-in that holds nothing: the game has no hookups
    bound = bind(game(), [], Actuator(game(), world), Custodian(identify))
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState(dict.fromkeys(CASES))}

    def play(
        card: str, action: str, case: str, identity: str | None = None, **params: object
    ) -> str:
        nonlocal state
        request = {"credential": card, "draft": Act(action, case, params, identity)}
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
        if case not in CASES:  # not a case of the outlet (a list, say), so it has no stage
            return said
        at = state["held"].sigma[case]  # the case's stage
        return f"{said}; {case} is {at.stage if at else 'not begun'}"

    return play


SCRIPT = [
    ("tok-ed", "propose", "i1", {"topic": "harbour vote", "news_values": "relevance, conflict"}),
    ("tok-wri", "draft", "i1", {}),
    ("tok-ed", "send", "i1", {"segment": "paid"}),
    ("tok-ed", "review", "i1", {"judgement": dict.fromkeys(PRINCIPLES, 4)}),
    ("tok-ed", "review", "i1", {"judgement": dict.fromkeys(PRINCIPLES, "checked, with reasons")}),
    ("tok-ed", "send", "i1", {"segment": "paid"}),
    ("tok-mar", "post", "p1", {"text": "This week: the harbour vote, explained"}),
    ("tok-ed", "assess", "i1", {"reply": "a reader queried the date; checked, it was right"}),
]

if __name__ == "__main__":
    play = rig()
    for card, action, case, params in SCRIPT:
        print(f"{card:<8} {action:<8} {case}: {play(card, action, case, **params)}")
