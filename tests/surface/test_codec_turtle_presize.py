"""The Turtle codec stops writing a file as soon as its output passes the store setting `file_bytes`.

A file past the setting is refused. The codec used to serialise every file whole and refuse it afterwards, so a
record far past the setting cost time and memory in proportion to its whole size before its page was refused.
The write now stops within the serialisation, at the first byte past the setting, and refuses with the words of
the refusal to read a file that large, saying `more than N bytes` where it cannot know how many the whole file
would have been. A file at or under the setting is written byte for byte as before.

Every case that can grow runs in a child process with a time limit; the child ends itself above 1 GB.
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import subprocess
import sys
import textwrap

import pytest
from ant_entry import cases
from byoo_surface import forms
from forms_kit import ANT_FORM

TURTLE = forms.resolve(ANT_FORM)
BASE = "https://w3id.org/ant/cases/hotel-keys/"
NAME = BASE + "actant/a"
PATH = "cases/hotel-keys/actant.ttl"
DEFAULT = forms.FILE_BYTES
XSD = "http://www.w3.org/2001/XMLSchema#"


def refused_for(limit: int, path: str = PATH, first: str = NAME) -> str:
    return (
        f"record `{first}`: the files written do not read back: file `{path}`: more than {limit} bytes, "
        f"past the limit of {limit} bytes a file may hold (the store setting `file_bytes` raises it)"
    )


def actant(descriptions: list, **more) -> dict:
    fields = {"label": ["a"], "description": descriptions}
    return {"type": "Actant", "fields": fields, "scope": {"case": "hotel-keys"}, **more}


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
    from forms_kit import ANT_FORM
    from rdflib.plugins.serializers.turtle import TurtleSerializer

    spec = json.loads(sys.argv[1])
    turtle = forms.resolve(ANT_FORM)
    written = [0]
    put = TurtleSerializer.write

    def counted(self, text):
        written[0] += len(text)
        put(self, text)

    TurtleSerializer.write = counted
    name = "https://w3id.org/ant/cases/hotel-keys/actant/a"
    items = [("d%d-" % i) + "x" * spec["size"] for i in range(spec["items"])]
    rec = {name: {"type": "Actant", "fields": {"label": ["a"], "description": items},
                  "scope": {"case": "hotel-keys"}}}
    limits = forms.Limits(file_bytes=spec["limit"]) if spec["limit"] else None
    base = peak()
    began = time.monotonic()
    try:
        files = turtle.write(rec, limits=limits)
        outcome, text = "written", ""
    except ValueError as refused:
        outcome, text = "refused", str(refused)
    took = time.monotonic() - began
    sys.stdout.write(json.dumps({"outcome": outcome, "text": text, "took": took, "peak": peak(),
                                 "base": base, "written": written[0]}) + "\\n")
    """
)


def _child(items: int, size: int, limit: int | None, timeout: float = 20.0) -> dict:
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(sys.path)}
    spec = json.dumps({"items": items, "size": size, "limit": limit})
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
        pytest.fail(f"{items} x {size}: not finished in {timeout} s (the child was stopped)")
    assert done.returncode in (0, 3), done.stderr[-600:]
    return json.loads(done.stdout.strip().splitlines()[-1])


def _refused_early(got: dict, limit: int, seconds: float = 2.0) -> None:
    assert got["outcome"] == "refused", got["outcome"]
    stopped_at = got["written"]  # characters of Turtle the serialiser was let write
    assert stopped_at <= limit + 65_536, stopped_at
    assert got["text"] == refused_for(limit)
    assert got["took"] < seconds, got["took"]
    assert got["peak"] < 500 * 1024 * 1024, got["peak"]


# ---- a record far past the setting is refused where the output passes it --------------------------------------


def test_a_record_of_50_times_a_lowered_limit_stops_after_one_limit_of_output():
    # about 5.9 million bytes of Turtle against 100000, in 50000 statements: building the graph and the
    # serialiser's pass over it (neither can stop at the limit) cost about a second under load
    _refused_early(_child(50_000, 100, 100_000), 100_000, seconds=5.0)


def test_a_record_of_few_large_texts_stops_after_one_limit_of_output():
    # about 50 million bytes against 1 million
    _refused_early(_child(500, 100_000, 1_000_000), 1_000_000)


def test_a_record_past_the_default_limit_stops_after_one_limit_of_output():
    # 3 times the default, 48 MiB of texts (50 times the default would not fit the memory the test may use)
    _refused_early(_child(480, 100_000, None), DEFAULT)


def test_a_record_just_past_the_limit_and_one_far_past_it_are_refused_in_the_same_words():
    limit = 20_000
    near = {NAME: actant(["x" * (limit + 500)])}
    with pytest.raises(ValueError) as just:
        TURTLE.write(near, limits=forms.Limits(file_bytes=limit))
    assert str(just.value) == refused_for(limit)
    far = _child(2_000, 500, limit)
    assert far["text"] == str(just.value)


# ---- the stop is within the serialisation, and the exact boundary ---------------------------------------------


def test_the_serialiser_is_stopped_at_the_limit_not_run_to_the_end(monkeypatch):
    from rdflib.plugins.serializers.turtle import TurtleSerializer

    put, written = TurtleSerializer.write, [0]

    def counted(self, text):
        written[0] += len(text)
        put(self, text)

    monkeypatch.setattr(TurtleSerializer, "write", counted)
    record = {NAME: actant([f"d{i}-" + "y" * 60 for i in range(3_000)])}
    with pytest.raises(ValueError) as refused:
        TURTLE.write(record, limits=forms.Limits(file_bytes=10_000))
    assert str(refused.value) == refused_for(10_000)
    assert written[0] <= 10_000 + 1_000, written[0]  # the whole file is about 240000


def _boundary_cases() -> dict:
    return {
        "plain": {NAME: actant(["one", "two", {"@value": "tre", "@language": "fr"}])},
        # a number the entry writes as JSON and the file reads back differently: an exact copy follows
        "copy": {NAME: actant(["one", 1.5, {"k": [1, 2]}], unknown=[1, 2])},
        "two-records": {
            NAME: actant(["one"]),
            BASE + "actant/b": actant(["two" * 40, {"@value": "042", "@type": XSD + "integer"}]),
        },
    }


@pytest.mark.parametrize("which", sorted(_boundary_cases()))
def test_a_file_of_exactly_the_limit_is_written_and_one_byte_more_is_refused(which):
    record = _boundary_cases()[which]
    whole = TURTLE.write(record)
    longest = max(whole, key=lambda p: len(whole[p]))
    size = len(whole[longest])
    first = next(iter(record))
    assert TURTLE.write(record, limits=forms.Limits(file_bytes=size)) == whole
    with pytest.raises(ValueError) as refused:
        TURTLE.write(record, limits=forms.Limits(file_bytes=size - 1))
    assert str(refused.value) == refused_for(size - 1, longest, first)


def test_a_file_an_exact_copy_makes_one_byte_too_long_is_refused_where_the_copy_is_added():
    record = _boundary_cases()["copy"]
    final = max(len(b) for b in TURTLE.write(record).values())
    first = len(cases.written_graph(record).serialize(format="turtle").encode("utf-8"))
    assert first < final - 1  # the file without the copy fits the limit; only the copy passes it
    with pytest.raises(ValueError) as refused:
        TURTLE.write(record, limits=forms.Limits(file_bytes=final - 1))
    assert str(refused.value) == refused_for(final - 1)


def test_a_refused_write_returns_nothing_and_leaves_the_files_it_was_given_as_they_were():
    limits = forms.Limits(file_bytes=3_000)
    small = {NAME: actant(["one"])}
    before = {**TURTLE.write(small, limits=limits), "notes.txt": b"kept\n"}
    given = dict(before)
    big = {NAME: actant(["z" * 5_000])}
    with pytest.raises(ValueError) as refused:
        TURTLE.write(big, before, limits=limits)
    assert "`file_bytes`" in str(refused.value) and PATH in str(refused.value)
    assert before == given
    with pytest.raises(
        ValueError
    ):  # a second record that fits does not rescue the write of the first
        TURTLE.write({**big, BASE + "actant/c": actant(["fits"])}, before, limits=limits)
    assert before == given
    assert TURTLE.write(small, before, limits=limits)  # the files it was given stand as they were


def test_a_file_the_entry_places_in_two_files_is_refused_naming_the_first_file_past_the_limit():
    record = {
        NAME: {
            **actant(["a" * 2_000]),
            "scope": {"case": ["hotel-keys", "second-case"]},
        }
    }
    with pytest.raises(ValueError) as refused:
        TURTLE.write(record, limits=forms.Limits(file_bytes=1_000))
    assert str(refused.value) == refused_for(1_000, "cases/hotel-keys/actant.ttl")


def test_a_file_within_the_limit_beside_one_past_it_does_not_save_the_write():
    small, big = BASE + "actant/s", BASE + "actant/b"
    record = {
        small: {**actant(["s"]), "scope": {"case": "tiny"}},
        big: {**actant(["b" * 4_000]), "scope": {"case": "large"}},
    }
    with pytest.raises(ValueError) as refused:
        TURTLE.write(record, limits=forms.Limits(file_bytes=2_000))
    assert str(refused.value) == refused_for(2_000, "cases/large/actant.ttl", small)


# ---- the bytes of a file within the limit are the bytes they were --------------------------------------------

WORDS = [
    "café",
    "naïve",
    'say "hi"',
    "line\nbreak",
    "tab\there",
    "back\\slash",
    "日本語",
    "x" * 70,
    "",
    " ",
]
IRIS = ["urn:x:y", BASE + "actant/é", "https://example.org/a#frag", BASE + "p~q"]
LANGS = ["en", "en-US", "fr", "zh-Hans-CN", "x-private"]
SCOPES = [
    {"case": "hotel-keys"},
    {"case": "hotel-keys"},
    {"case": "hotel-keys", "perspective": ["p1", "p2"]},
    {"case": "other"},
    {"perspective": ["p9"]},
    {"case": ["a", "b"]},
]
KINDS = ["Actant", "Network", "Practice", "Perspective", "Translation"]
KEYS = ["label", "description", "source", "opposes", "withinNetwork", "unknownkey"]


# What the codec wrote for these seeds before the early stop, from the code at the parent of the change.
WITHIN_DIGEST, WITHIN_WRITTEN = (
    "22337586c12a2520f781075b887ac3da8ec9f4bd6069d84bae55090fc5e45ea2",
    300,
)
LOWERED_DIGEST = "e9f5ee309c515311cd7a91b624fb468a1ca828a5e88c57b8ea35d1e184463d0e"
LOWERED_WRITTEN, LOWERED_REFUSED = 171, 129


def _value(rnd: random.Random, shared: list, depth: int = 0, simple: bool = False):
    pick = rnd.choice([0, 1, 3]) if simple else rnd.randrange(9 if depth < 2 else 6)
    if pick == 0:
        return rnd.choice(WORDS)
    if pick == 1:
        return {"@value": rnd.choice(WORDS), "@language": rnd.choice(LANGS)}
    if pick == 2:
        return {"@value": str(rnd.randrange(100)).zfill(3), "@type": XSD + "integer"}
    if pick == 3:
        return {"@id": rnd.choice(IRIS)}
    if pick == 4:
        return rnd.choice([1, -2, 3.5, True, None, 2**70, 1e300])
    if pick == 5:
        return shared[rnd.randrange(len(shared))]
    if pick == 6:
        return [_value(rnd, shared, depth + 1) for _ in range(rnd.randrange(4))]
    if pick == 7:
        return {f"k{i}": _value(rnd, shared, depth + 1) for i in range(rnd.randrange(1, 4))}
    return [[_value(rnd, shared, depth + 1)], {"n": [rnd.choice(WORDS)]}]


def _records(seed: int) -> dict:
    rnd = random.Random(seed)
    shared = [["s", 1], {"s": ["t"]}, "shared text", {"@value": "ça", "@language": "fr"}]
    out = {}
    for _ in range(rnd.randrange(1, 4)):
        name = (
            rnd.choice([BASE, "https://example.org/", "urn:x:"])
            + f"r{rnd.randrange(10**6)}"
            + rnd.choice(["", "é", "%20x"])
        )
        fields = {}
        simple = seed % 3 == 0  # the plain records the file reads back as written: no exact copy
        for key in rnd.sample(KEYS[:5] if simple else KEYS, rnd.randrange(1, 5)):
            fields[key] = [
                _value(rnd, shared, 0, simple) for _ in range(1 if simple else rnd.randrange(1, 6))
            ]
        kind = rnd.choice(KINDS)
        fixed = {"Practice": {}, "Perspective": {"case": "hotel-keys"}}
        scope = fixed[kind] if kind in fixed else rnd.choice(SCOPES)
        out[name] = {"type": kind, "fields": fields, "scope": scope}
    return out


def _digest(seeds: range, limits: list) -> tuple[str, int, int]:
    """sha256 over each seed's outcome: the files written, or `refused` and, for a refusal that is not about
    the size of a file, its words. Returns it, the number written and the number refused for size."""
    sha, written, big = hashlib.sha256(), 0, 0
    for seed in seeds:
        rnd = random.Random(seed ^ 0x5EED)
        limit = rnd.choice(limits)
        try:
            files = TURTLE.write(
                _records(seed), limits=None if limit is None else forms.Limits(file_bytes=limit)
            )
            line = repr(sorted(files.items()))
            written += 1
        except ValueError as refused:
            text = str(refused)
            if "`file_bytes`" in text:
                text, big = "past file_bytes", big + 1
            line = "refused " + text
        sha.update(line.encode("utf-8", "surrogatepass") + b"\n")
    return sha.hexdigest(), written, big


def test_300_seeded_random_records_within_the_default_limit_are_written_byte_for_byte_as_before():
    digest, written, big = _digest(range(300), [None])
    assert (written, big) == (WITHIN_WRITTEN, 0), (written, big)
    assert digest == WITHIN_DIGEST


def test_300_more_under_a_lowered_limit_are_written_or_refused_as_before():
    digest, written, big = _digest(range(1000, 1300), [400, 900, 1800, 4000])
    assert (written, big) == (LOWERED_WRITTEN, LOWERED_REFUSED), (written, big)
    assert digest == LOWERED_DIGEST


def test_the_refusals_of_the_lowered_batch_say_more_than_the_limit():
    seen = 0
    for seed in range(1000, 1300):
        limit = random.Random(seed ^ 0x5EED).choice([400, 900, 1800, 4000])
        try:
            TURTLE.write(_records(seed), limits=forms.Limits(file_bytes=limit))
        except ValueError as refused:
            if "`file_bytes`" in str(refused):
                seen += 1
                assert re.search(
                    rf"file `[^`]+`: more than {limit} bytes, past the limit of {limit} bytes",
                    str(refused),
                )
    assert seen == LOWERED_REFUSED


def test_a_cut_file_with_text_kept_as_found_added_still_says_more_than_the_limit():
    cut = forms._Cut(b"x" * 11) + b"kept"  # what the codec joins to a file it cut
    token = forms._under(forms.Limits(file_bytes=10))
    try:
        with pytest.raises(ValueError) as refused:
            forms._read_bounded("a.ttl", cut)
    finally:
        forms._restore(token)
    text = str(refused.value)
    assert text.startswith("file `a.ttl`: more than 10 bytes, past the limit of 10 bytes")
