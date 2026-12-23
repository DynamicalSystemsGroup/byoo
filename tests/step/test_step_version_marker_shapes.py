"""The set of texts that get one more `<` in front is the one the first pattern (`<+` then a marker body) matched.

`_esc` once tried the pattern at every length of the run of `<` (quadratic: see `test_step_version_marker_hostile.py`);
it now takes the run off first and matches what is left. The two must give one answer for every text: here they are
compared on every text of up to four pieces of the marker words and of their near misses (every such text, not a sample),
and on seeded texts of more pieces, with runs of `<` of every length from none to twenty.
"""

from __future__ import annotations

import itertools
import random
import re

from byoo.step.state import _esc

FIRST = re.compile(
    r"<+(?:shared|pairs|a cycle|int -?0x[0-9a-f]+|deque .*|(?:Fraction|range|slice) .*|.* at 0x[0-9a-f]+)>",
    re.DOTALL,
)


def first(text):
    return "<" + text if text[:1] == "<" and FIRST.fullmatch(text) else text


PIECES = [
    "<",
    ">",
    " at 0x",
    "a",
    "1",
    "\n",
    "deque ",
    "shared",
    "pairs",
    "int ",
    "-",
    "0x",
    "a cycle",
    "range ",
    "Fraction ",
    "slice ",
    "f",
    " ",
    "g",
]


def test_every_text_of_up_to_four_pieces_is_told_as_the_first_pattern_told_it():
    wrong = []
    marked = 0
    for size in range(5):
        for pieces in itertools.product(PIECES, repeat=size):
            text = "".join(pieces)
            got = _esc(text)
            marked += got != text
            if got != first(text):
                wrong.append(text)
    assert not wrong[:5], wrong[:5]
    assert (
        marked > 50
    )  # the comparison reaches texts of the shape (it is not all texts left as they were)


def test_seeded_texts_of_more_pieces_are_told_as_the_first_pattern_told_them():
    rng = random.Random(23122026)
    wrong = []
    marked = 0
    for _ in range(60_000):
        run = "<" * rng.choice([0, 1, 1, 2, 3, 5, 20])
        pieces = [rng.choice(PIECES) for _ in range(rng.randint(0, 9))]
        text = run + "".join(pieces) + rng.choice(["", ">", ">", ">>", "\n>", "<>"])
        got = _esc(text)
        marked += got != text
        if got != first(text):
            wrong.append(text)
    assert not wrong[:5], wrong[:5]
    assert marked > 1000


def test_a_text_that_is_all_angle_brackets_or_has_none_in_front_is_left_as_it_is():
    for text in ["", "<", "<<<<", "<>", "x at 0x1>", "shared>", "deque [1]>"]:
        assert _esc(text) == first(text)
    assert _esc("<<>") == "<<>"
    assert _esc("<shared>") == "<<shared>"
    assert _esc("<<x at 0x1f>") == "<<<x at 0x1f>"
