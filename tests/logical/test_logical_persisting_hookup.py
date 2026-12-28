"""The persisting hookup is bound or not: no setting turns it on or off in the logical specification.

The custodian's persisting hookup is optional (``Custodian.persist``, a callable or None). The logical
examples take it from the functional deployment as its binding does; a caller binds the hookup or leaves it
unbound with :func:`support.hookup.with_persisting_hookup`, on a board as on a functional binding.
"""

from __future__ import annotations

import pytest
from functional import byoo
from functional.examples import eligibility as fe
from functional.examples import game as fg
from functional.examples import letters as fl
from functional.examples import minimal as fm
from functional.examples import sensing as fs
from functional.examples import traceability as ft
from logical import resolution
from logical.examples import eligibility as le
from logical.examples import game as lg
from logical.examples import letters as ll
from logical.examples import minimal as lm
from logical.examples import sensing as ls
from logical.examples import traceability as lt
from support.hookup import with_persisting_hookup

HOOK = "verbose persistence"
BOARDS = {  # name: (makes the functional deployment, its logical board, bound by default)
    "minimal": (lambda: fm.Desk(lm.review()), lambda i: lm.board(i), True),
    "letters": (fl.Office, lambda i: ll.board(i, ll.letters()), True),
    "eligibility": (fe.Board, lambda i: le.board(i, le.eligibility()), True),
    "game": (fg.Floor, lambda i: lg.board(i, lg.work_queue()), True),
    "sensing": (fs.Post, lambda i: ls.board(i), False),
    "traceability": (ft.Office, lambda i: lt.board(i), False),
}


def names(binding):
    return {b.name for b in binding.reduce().blocks}


@pytest.mark.parametrize("name", BOARDS)
def test_a_board_binds_its_persisting_hookup_by_default_as_its_deployment_does(name):
    cls, board, bound = BOARDS[name]
    deployment = cls()
    binds = board(deployment).binds
    assert HOOK in binds
    if bound:
        assert binds[HOOK] == deployment.persist
    else:
        assert binds[HOOK] is None


@pytest.mark.parametrize("name", BOARDS)
def test_the_helper_turns_a_board_s_default_over_and_back(name):
    cls, board, bound = BOARDS[name]
    deployment = cls()
    default = board(deployment)
    flipped = with_persisting_hookup(default, None if bound else deployment.persist)
    assert type(flipped) is type(default) and flipped.decl is default.decl
    assert (HOOK in names(default)) is bound
    assert (HOOK in names(flipped)) is not bound
    back = with_persisting_hookup(flipped, deployment.persist if bound else None)
    assert names(back) == names(default)


def test_the_minimal_game_binds_its_persisting_hookup_and_the_helper_drops_it():
    bound = resolution.minimal()
    assert bound.binds[HOOK] == byoo._DEPLOYMENT[HOOK]
    unbound = with_persisting_hookup(bound, None)
    assert type(unbound) is type(bound) and unbound.binds[HOOK] is None
    assert names(bound) - names(unbound) == {HOOK}
