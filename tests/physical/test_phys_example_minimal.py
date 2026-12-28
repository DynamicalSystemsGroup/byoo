"""EX-1 (test design 5.2): the smallest class, a draft is written and then decided.

``logical.examples.minimal`` declares the domain and the process and nothing else, so every other part is null,
yet the class runs over the emulated world (R-1). The same declarations, bound over a second source of another
representation (an append-only ledger in place of the emulated world's table), give the same verdicts and move results (R-10).
"""

from __future__ import annotations

import phys_kit as kit
from functional.base import Pos, Who
from logical.examples import minimal
from support.world import EmulatedWorld

TOKENS = {"tok-ana": Who("ana", ("author",)), "tok-ben": Who("ben", ("reviewer",))}
CASE = "d1"
START = {(CASE, "text"): "", (CASE, "note"): ""}
SCRIPT = [
    ("ana", "decide", {"verdict": "accept"}),  # not afforded before a draft is submitted
    ("ana", "write", {"text": "a first line"}),
    ("ana", "write", {"submit": True}),
    ("ben", "decide", {"verdict": "accept", "note": "good"}),
]


class LedgerEmulatedWorld(EmulatedWorld):
    """A second source of another representation: an append-only ledger, a record's token its entry's number."""

    def __init__(self, state=None, **kw):
        self.ledger = []
        super().__init__(state, **kw)

    def record(self, key):
        for n in range(len(self.ledger) - 1, -1, -1):
            if self.ledger[n][0] == key:
                return self.ledger[n][1], 1000 + 7 * n
        return None

    def put(self, key, value):
        self.ledger.append((key, value))

    def held(self):
        return tuple(dict.fromkeys(k for k, _ in self.ledger))


def run_on(emulated, decl=None):
    return kit.Run(decl or minimal.review(), emulated, None, TOKENS, {CASE: None})


def play(run):
    return [run.resolve(who, action, CASE, params) for who, action, params in SCRIPT]


@kit.covers("part_domain", "part_process", "c_k2", "kind_write", "emulated_bound")
def test_only_the_domain_and_the_process_are_declared_and_the_class_runs_on_an_emulated_world():
    decl = minimal.review()
    assert (decl.roles, decl.metric, decl.logging) == (None, None, None)  # every other part is null
    run = run_on(EmulatedWorld(START), decl)
    first, written, submitted, decided = play(run)
    assert (
        kit.refusals(first)[0][1][0] == "not afforded"
    )  # the process: decide has no draft to decide
    assert (
        kit.actuated(written) == "actuated"
        and run.emulated.values()[(CASE, "text")] == "a first line"
    )
    assert run.position(CASE) == Pos("accepted", status="closed")  # the chain of three actuations
    assert kit.actuated(submitted) == "no write" and kit.actuated(decided) == "actuated"
    assert kit.event_kinds(decided) == ["decision", "actuation", "stage entered"]
    assert {z.env.roles for z in run.store.entries} == {
        frozenset({"none"})
    }  # no role part: one role, none
    assert not run.store.logs  # no logging part: nothing is logged
    # the domain-process coupling (C-K2): the condition reads the domain, and the stage scopes the writes
    bare = run_on(EmulatedWorld(START))
    refused = bare.resolve("ben", "decide", CASE, {"verdict": "accept"})  # a draft with no text
    assert {"has_text"} <= {n for _, _, names in kit.refusals(refused) for n in names}


@kit.covers("emulated_bound", "rebound")
def test_the_same_drafts_give_the_same_verdicts_and_move_results_over_a_second_source_with_the_class_unchanged():
    decl = minimal.review()
    one, two = run_on(EmulatedWorld(START), decl), run_on(LedgerEmulatedWorld(START), decl)
    assert one.decl is two.decl is decl and type(two.emulated) is not type(one.emulated)
    resolutions = list(zip(play(one), play(two), strict=True))
    for a, b in resolutions:
        assert {p: kit.untoken(a[p]) for p in a if p != "actuate.world"} == {
            p: kit.untoken(b[p]) for p in b if p != "actuate.world"
        }
    assert one.emulated.values() == two.emulated.values() and one.held == two.held
    assert [kit.untoken(z) for z in one.store.entries] == [
        kit.untoken(z) for z in two.store.entries
    ]
    token = lambda run: run.emulated.record((CASE, "text"))[1]
    assert token(one) != token(two)  # it is another source: it numbers its records otherwise
