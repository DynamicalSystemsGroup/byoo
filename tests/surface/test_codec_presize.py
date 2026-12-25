"""The front-matter codec counts a record's values before it writes it (the store setting `expanded_values`).

A record is read back as written, and a page whose record holds more than `expanded_values` values once its
YAML aliases are expanded (shared parts counted at every place they stand) is refused. The write refuses such
a record at once, before it dumps a byte, with the words of the read-back refusal; a record at or under the
limit is written as before, byte for byte. The count walks the record once without recursion, by exact kind
(it runs no code of a subclass), and stops as soon as it passes the limit.

Every case that can hang or grow runs in a child process with a time limit; the child ends itself above 1 GB.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import subprocess
import sys
import textwrap

import pytest
from byoo_surface import forms
from forms_kit import SCAT_FORM

PAGES = forms.resolve(SCAT_FORM)
LIMIT = forms.NODES
REFUSED = (
    f"record `a.md`: the files written do not read back: file `a.md`: more than {LIMIT} values once its "
    f"YAML aliases are expanded, past the limit of {LIMIT} (the store setting `expanded_values` raises it)"
)

# tests/ is not a package: the children reach the shared peak reading by this path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), os.pardir, "support"))

CHILD = textwrap.dedent(
    """
    import json, os, sys, threading, time
    from budgets import CHILD_CEILING
    from own_peak import own_peak_bytes as peak

    def watch():
        while True:
            time.sleep(0.02)
            if peak() > CHILD_CEILING:
                sys.stdout.write(json.dumps({"outcome": "grew past 1 GB"}) + "\\n")
                sys.stdout.flush()
                os._exit(3)

    threading.Thread(target=watch, daemon=True).start()
    from byoo_surface import forms
    from forms_kit import SCAT_FORM

    pages = forms.resolve(SCAT_FORM)
    SPEC = json.loads(sys.argv[1])
    kind, size = SPEC["kind"], SPEC["size"]
    if kind == "rows":
        rec = {"type": "c", "rows": [{"id": i, "a": i} for i in range(size)]}
    elif kind == "shared":
        part = [1, 2, 3]
        rec = {"type": "c", "rows": [{"id": i, "part": part} for i in range(size)]}
    else:
        rec = {"type": "c", "v": [0] * size}
    base = peak()
    began = time.monotonic()
    try:
        files = pages.write({"a.md": rec})
        outcome, text = "written", ""
    except ValueError as refused:
        outcome, text = "refused", str(refused)
    took = time.monotonic() - began
    sys.stdout.write(json.dumps(
        {"outcome": outcome, "text": text, "took": took, "peak": peak(), "base": base}) + "\\n")
    """
)


def _child(kind: str, size: int, timeout: float = 20.0) -> dict:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    spec = json.dumps({"kind": kind, "size": size})
    try:
        done = subprocess.run(
            [sys.executable, "-c", CHILD, spec],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        pytest.fail(f"{kind} {size}: not finished in {timeout} s (the child was stopped)")
    assert done.returncode in (0, 3), done.stderr[-600:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def _refused_at_once(got: dict) -> None:
    assert got["outcome"] == "refused", got["outcome"]
    assert got["text"] == REFUSED
    assert got["took"] < 2.0, got["took"]
    assert got["peak"] < 300 * 1024 * 1024, got["peak"]


# ---- a record past the default limit is refused at once ------------------------------------------------------


def test_a_record_of_200000_rows_is_refused_at_once_with_the_read_back_words():
    _refused_at_once(_child("rows", 2 * LIMIT))


def test_a_record_of_25000_rows_that_share_a_part_is_refused_at_once():
    # each row holds the row, its id, the shared list and its 3 items: 6 values, shared or not
    _refused_at_once(_child("shared", LIMIT // 4))


def test_a_record_of_ten_million_values_is_refused_after_the_limit_not_after_a_full_walk():
    _refused_at_once(_child("flat", 10_000_000))


def test_the_default_limit_is_exact_100000_values_are_written_and_100001_refused():
    # the record, its type, the list and its items: 3 + items
    written = _child("flat", LIMIT - 3)
    assert written["outcome"] == "written", written
    _refused_at_once(_child("flat", LIMIT - 2))


# ---- the limit as the store sets it ----------------------------------------------------------------------------


def _flat(items: int) -> dict:
    return {"type": "c", "v": [0] * items}


@pytest.mark.parametrize("bound", [40, 500, 3000])
def test_a_lowered_limit_is_exact_at_the_bound_and_refused_one_value_past_it(bound):
    limits = forms.Limits(expanded_values=bound)
    assert PAGES.write({"a.md": _flat(bound - 3)}, limits=limits)
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": _flat(bound - 2)}, limits=limits)
    assert str(refused.value) == REFUSED.replace(str(LIMIT), str(bound))


def test_a_raised_limit_writes_a_record_the_default_refuses():
    record = {"a.md": _flat(LIMIT - 2)}
    with pytest.raises(ValueError):
        PAGES.write(record)
    assert PAGES.write(record, limits=forms.Limits(expanded_values=LIMIT + 1))


def _places(value) -> int:
    """The values of `value` with every shared part counted at each place it stands (a mapping's keys not)."""
    if isinstance(value, dict):
        return 1 + sum(_places(v) for v in value.values())
    if isinstance(value, list):
        return 1 + sum(_places(v) for v in value)
    return 1


def _shared_record() -> dict:
    part = [1, [2, 3], {"k": "v"}]
    row = {"part": part, "again": part}
    return {"type": "c", "rows": [row, row, {"part": part}], "same": part}


@pytest.mark.parametrize(
    "record",
    [
        _shared_record(),
        {"type": "c", "v": [[0, 0]] * 7},
        {"type": "c", "a": {"x": {"y": 1}}, "b": [{"x": {"y": 1}}] * 3, "c": {1, 2}, "d": b"by"},
        {"type": "c"},
    ],
)
def test_shared_parts_and_aliases_are_counted_at_every_place_as_a_read_back_counts_them(record):
    count = _places(record)
    assert forms._expanded(record, 10**9) == count
    assert PAGES.write({"a.md": record}, limits=forms.Limits(expanded_values=count))
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": record}, limits=forms.Limits(expanded_values=count - 1))
    assert str(refused.value) == REFUSED.replace(str(LIMIT), str(count - 1))


def test_the_refusal_has_the_words_of_the_refusal_to_read_the_page():
    limits = forms.Limits(expanded_values=50)
    files = PAGES.write({"a.md": _flat(47)}, limits=limits)
    page = files["a.md"].replace(b"0]", b"0, 0]")
    with pytest.raises(ValueError) as read:
        PAGES.read({"a.md": page}, limits=limits)
    with pytest.raises(ValueError) as write:
        PAGES.write({"a.md": _flat(48)}, limits=limits)
    assert str(write.value) == f"record `a.md`: the files written do not read back: {read.value}"


def test_a_refused_write_returns_nothing_and_leaves_the_files_it_was_given_as_they_were():
    limits = forms.Limits(expanded_values=60)
    before = {"a.md": PAGES.write({"a.md": _flat(10)}, limits=limits)["a.md"], "z.md": b"kept\n"}
    given = dict(before)
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": _flat(500)}, before, limits=limits)
    assert "`a.md`" in str(refused.value) and "`expanded_values`" in str(refused.value)
    assert before == given
    with pytest.raises(ValueError):  # a second record past the limit refuses the whole write
        PAGES.write({"b.md": _flat(10), "c.md": _flat(500)}, before, limits=limits)
    assert before == given
    assert PAGES.write({"a.md": _flat(10), "b.md": _flat(20)}, before, limits=limits)


def test_a_record_that_contains_itself_is_still_refused_for_that_and_not_for_its_size():
    loop: list = []
    loop.append(loop)
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": {"type": "c", "v": loop}}, limits=forms.Limits(expanded_values=5))
    assert "contains itself" in str(refused.value)


# ---- the count itself ------------------------------------------------------------------------------------------


def test_the_count_stops_one_value_past_the_limit():
    big = [0] * 5_000_000
    assert forms._expanded({"v": big}, 10) == 11
    assert forms._expanded(big, 7) == 8
    assert forms._expanded({"a": 1, "b": [2, 3]}, 100) == 5
    assert forms._expanded(1, 100) == 1


def test_the_count_walks_a_deep_record_without_recursion():
    deep: list = []
    for _ in range(50_000):
        deep = [deep]
    assert forms._expanded(deep, 10**9) == 50_001


CYCLE = textwrap.dedent(
    """
    import json, sys
    from byoo_surface import forms

    loop = []
    loop.append(loop)
    own = {"v": loop}
    own["me"] = own
    got = [forms._expanded({"v": loop}, 2_000_000), forms._expanded(own, 2_000_000)]
    pages = forms.resolve(__import__("forms_kit").SCAT_FORM)
    for rec in ({"type": "c", "v": loop}, {"type": "c", "v": [[]] * 5, "me": own}):
        try:
            pages.write({"a.md": rec}, limits=forms.Limits(expanded_values=10**9))
            got.append("written")
        except ValueError as refused:
            got.append(str(refused))
    sys.stdout.write(json.dumps(got))
    """
)


def test_the_count_never_follows_a_part_into_itself():
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    try:
        done = subprocess.run(
            [sys.executable, "-c", CYCLE],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("the count walked a cycle (the child was stopped)")
    assert done.returncode == 0, done.stderr[-500:]
    got = json.loads(done.stdout)
    assert got[:2] == [3, 4]
    assert all("contains itself" in x for x in got[2:]), got


def test_a_record_nested_past_what_a_read_takes_is_still_refused_for_its_depth():
    deep: list = []
    for _ in range(forms.READ_DEPTH + 5):
        deep = [deep]
    with pytest.raises(ValueError) as refused:
        PAGES.write({"a.md": {"type": "c", "v": deep}})
    assert "nested more than" in str(refused.value)


HOSTILE = textwrap.dedent(
    """
    import sys
    from byoo_surface import forms

    seen = []

    def trap(name):
        def hook(self, *a, **k):
            seen.append(name)
            while True:
                pass
        return hook

    names = ("__iter__", "__len__", "__getitem__", "__contains__", "items", "values", "keys", "get",
             "__eq__", "__hash__", "__bool__", "__instancecheck__", "__class__")
    bodies = {n: trap(n) for n in names if n not in ("__class__", "__hash__", "__instancecheck__")}

    class L(list):
        locals().update(bodies)

    class D(dict):
        locals().update(bodies)

    class S(str):
        locals().update(bodies)

    class I(int):
        locals().update(bodies)

    rec = {"a": L([1, 2, 3]), "b": D(x=1), "c": [S("x"), I(4)], "d": L([L([1])])}
    got = forms._expanded(rec, 1000)
    sys.stdout.write(f"{got} {seen}")
    """
)


def test_the_count_runs_no_code_of_a_subclass_of_a_list_a_mapping_or_a_scalar():
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    try:
        done = subprocess.run(
            [sys.executable, "-c", HOSTILE],
            check=False,
            env=env,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("the count ran the code of a subclass (the child was stopped)")
    assert done.returncode == 0, done.stderr[-500:]
    # the record, its 4 fields and the two members of the third: each subclass is one value, not walked
    assert done.stdout == "7 []"


# ---- a record under the limit is written exactly as before ----------------------------------------------------


def _scalar(r: random.Random):
    return r.choice(
        [
            None,
            True,
            False,
            r.randrange(-(10**6), 10**6),
            r.random() * r.choice([1, 1e-9, 1e12]),
            "",
            "plain",
            'with "quote" and \\ slash',
            "tab\there\nnewline",
            "é中😀",
            "x" * r.randrange(0, 40),
            b"by\x00tes",
            {r.randrange(5) for _ in range(r.randrange(4))},
            float("inf"),
        ]
    )


def _value(r: random.Random, depth: int):
    kind = r.randrange(6 if depth < 3 else 2)
    if kind <= 1:
        return _scalar(r)
    if kind <= 3:
        return [_value(r, depth + 1) for _ in range(r.randrange(5))]
    return {
        r.choice(["a", "b", "key", "k k", 7, "é"]): _value(r, depth + 1)
        for _ in range(r.randrange(4))
    }


def _outcomes(bound: int | None) -> list[str]:
    r = random.Random(20261223)
    limits = None if bound is None else forms.Limits(expanded_values=bound)
    out = []
    for i in range(300):
        rec = {"type": "c", **{f"f{j}": _value(r, 0) for j in range(r.randrange(1, 5))}}
        try:
            files = PAGES.write({f"r{i}.md": rec}, limits=limits)
            out.append(f"{i} " + hashlib.sha256(files[f"r{i}.md"]).hexdigest())
        except ValueError as refused:
            out.append(f"{i} {refused}")
    return out


def _digest(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def test_records_under_the_limit_are_written_byte_for_byte_as_before():
    lines = _outcomes(None)
    assert sum(len(line.split()[-1]) == 64 for line in lines) > 150
    assert _digest(lines) == "b256cc78edcfdfdc6b42d9021ad65aeeea28e93ca25ece7bf4890c0fcfb8fc37"


def test_records_past_a_lowered_limit_are_refused_in_the_words_they_were_refused_in_before():
    lines = _outcomes(15)
    refused = [x for x in lines if "`expanded_values`" in x]
    assert 50 < len(refused) < 250
    assert _digest(lines) == "ca89114140589bd39a5db6847b734233ae41f120f61a7ccf21cede651aeaaa04"
