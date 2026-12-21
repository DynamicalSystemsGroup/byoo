"""R-4: the store is deterministic: same records, any process and PYTHONHASHSEED, same bytes."""

from __future__ import annotations

import hashlib
import os
import random
import subprocess
import sys
import textwrap
from datetime import UTC, datetime

import rdflib

from byoo.records import RecordStore, from_turtle, record_id, to_turtle

SCRIPT = textwrap.dedent(
    """
    import hashlib, random, sys
    from pathlib import Path
    from byoo.records import RecordStore

    directory, shuffle = Path(sys.argv[1]), int(sys.argv[2])
    store = RecordStore(directory, actor=lambda: "alice")
    T = "2026-02-0%dT00:00:00+00:00"
    independent = [
        ("Waiver", dict(constraint="c-1", subject="r-1", justification="one", at=T % 1, by="alice")),
        ("Waiver", dict(constraint="c-1", subject="r-1", justification="one", at=T % 2, by="alice")),
        ("Waiver", dict(constraint="c-2", subject="r-9", justification="two", at=T % 3, by="bob", expires="2030-01-01T00:00:00+00:00")),
        ("StatusChange", dict(subject="r-1", to="x", at=T % 4, by="alice")),
        ("SignOff", dict(over="r-1", at=T % 5, by="carol", note="n")),
        ("Renaming", dict(**{"from": "a"}, to="b", how="carries", at=T % 6, by="alice")),
    ]
    random.Random(shuffle).shuffle(independent)
    for kind, fields in independent:
        store.append(kind, **fields)
    so = next(r for r in store.records() if r.kind == "SignOff")
    store.append("Participation", signoff=so.id, who="a", role="author", at=T % 7, by="alice")
    store.append("Participation", signoff=so.id, who="b", role="reviewer", at=T % 7, by="alice")
    h = hashlib.sha256()
    for p in sorted(directory.glob("*")):
        h.update(p.name.encode() + b"\\0" + p.read_bytes() + b"\\0")
    print(h.hexdigest())
    """
)


def run(tmp_path, name: str, seed: int, shuffle: int) -> str:
    script = tmp_path / "make.py"
    script.write_text(SCRIPT)
    env = {**os.environ, "PYTHONHASHSEED": str(seed)}
    done = subprocess.run(
        [sys.executable, str(script), str(tmp_path / name), str(shuffle)],
        check=False,
        capture_output=True,
        text=True,
        env=env,
    )
    assert done.returncode == 0, done.stderr
    return done.stdout.strip()


def test_five_processes_with_different_hash_seeds_and_input_orders_give_one_byte_sequence(tmp_path):
    seeds = (0, 1, 2, 3, 4242)
    digests = {run(tmp_path, f"s{seed}", seed, shuffle=seed) for seed in seeds}
    assert len(digests) == 1, digests


def test_the_same_run_twice_in_one_seed_is_one_byte_sequence(tmp_path):
    assert run(tmp_path, "a", 7, 0) == run(tmp_path, "b", 7, 0)


def test_loading_a_store_and_writing_it_again_gives_the_same_bytes(store, tmp_path):
    so = store.append("SignOff", over="r")
    store.append("Participation", signoff=so.id, who="a", role="author")
    store.append(
        "Waiver", constraint="c", subject="r", justification="j", expires="2031-01-01T00:00:00Z"
    )
    first = {p.name: p.read_bytes() for p in store.directory.glob("*.ttl")}
    copy = RecordStore(tmp_path / "again")
    for rec in RecordStore(store.directory).records():
        copy.append_record(rec)
    assert {p.name: p.read_bytes() for p in copy.directory.glob("*.ttl")} == first


def test_no_blank_node_is_written(store):
    so = store.append("SignOff", over="r")
    store.append("Participation", signoff=so.id, who="a", role="author")
    first = store.append("StatusChange", subject="r", to="a")
    store.append("StatusChange", subject="r", to="b", from_="a", after=[first.id])
    for path in store.directory.glob("*.ttl"):
        text = path.read_text(encoding="utf-8")
        assert "_:" not in text and "[" not in text
        g = rdflib.Graph().parse(data=text, format="turtle")
        assert not [t for t in g for n in t if isinstance(n, rdflib.BNode)]


def test_one_record_appended_in_two_stores_is_one_id_and_one_byte_sequence(make_store):
    one, two = make_store(), make_store()
    a = one.append(
        "Waiver",
        constraint="c",
        subject="s",
        justification="j",
        by="alice",
        at="2026-01-01T00:00:00+00:00",
    )
    b = two.append(
        "Waiver",
        constraint="c",
        subject="s",
        justification="j",
        by="alice",
        at="2026-01-01T00:00:00+00:00",
    )
    assert a.id == b.id
    assert (one.directory / f"{a.id}.ttl").read_bytes() == (
        two.directory / f"{b.id}.ttl"
    ).read_bytes()


def test_the_same_content_at_two_instants_is_two_records(store):
    a = store.append(
        "Waiver", constraint="c", subject="s", justification="j", at="2026-01-01T00:00:00+00:00"
    )
    b = store.append(
        "Waiver", constraint="c", subject="s", justification="j", at="2026-01-01T00:00:01+00:00"
    )
    assert a.id != b.id and len(store.records()) == 2


def test_the_id_is_content_plus_actor_and_time(store):
    base = {
        "constraint": "c",
        "subject": "s",
        "justification": "j",
        "by": "alice",
        "at": "2026-01-01T00:00:00+00:00",
    }
    ids = {store.append("Waiver", **base).id}
    for change in (
        {"constraint": "c2"},
        {"subject": "s2"},
        {"justification": "j2"},
        {"by": "bob"},
        {"at": "2026-01-01T00:00:01+00:00"},
        {"note": "n"},
        {"expires": "2030-01-01T00:00:00+00:00"},
    ):
        ids.add(store.append("Waiver", **{**base, **change}).id)
    assert len(ids) == 8
    assert all(len(i) == 32 and set(i) <= set("0123456789abcdef") for i in ids)


def test_the_id_recomputes_from_what_is_stored(store):
    r = store.append("Waiver", constraint="c", subject="s", justification="j")
    assert record_id(from_turtle(to_turtle(r))) == r.id
    assert (store.directory / f"{r.id}.ttl").exists()


def test_a_random_batch_is_order_free(make_store):
    rng = random.Random(5)
    recs = [
        {
            "constraint": f"c-{i % 3}",
            "subject": f"r-{i}",
            "justification": f"j-{i}",
            "at": datetime(2026, 1, 1, 0, 0, i, tzinfo=UTC).isoformat(),
            "by": "alice",
        }
        for i in range(20)
    ]
    one, two = make_store(), make_store()
    for f in recs:
        one.append("Waiver", **f)
    shuffled = recs[:]
    rng.shuffle(shuffled)
    for f in shuffled:
        two.append("Waiver", **f)
    digest = lambda s: hashlib.sha256(
        b"".join(p.name.encode() + p.read_bytes() for p in sorted(s.directory.glob("*")))
    ).hexdigest()
    assert digest(one) == digest(two)
    assert [r.id for r in one.records()] == [r.id for r in two.records()]


SAME_INSTANT = "2026-05-05T05:05:05+00:00"


def test_records_of_one_instant_list_by_id_whatever_the_write_order_and_file_times(tmp_path):
    contents = [
        f"content-{i}" for i in range(9)
    ]  # nine records with the one instant, different content
    listings = []
    for n, seed in enumerate((0, 1, 2, 3)):
        rng = random.Random(seed)
        order = contents[:]
        rng.shuffle(order)
        store = RecordStore(tmp_path / f"s{n}")
        for c in order:
            store.append("SignOff", over=c, at=SAME_INSTANT, by="alice")
        paths = sorted(store.directory.glob("*.ttl"))
        times = list(range(len(paths)))
        rng.shuffle(times)
        for path, t in zip(paths, times, strict=True):
            os.utime(path, ns=(10**18 + t * 10**9, 10**18 + t * 10**9))
        ids = [r.id for r in store.records()]
        assert ids == sorted(ids)  # one instant: by record id
        assert [(r["at"], r.id) for r in store.records()] == sorted((r["at"], r.id) for r in store)
        listings.append(ids)
    assert all(x == listings[0] for x in listings)


def test_the_instant_comes_before_the_id_in_the_store_order(store):
    late = store.append("SignOff", over="a", at="2026-06-01T00:00:00+00:00", by="x")
    early = [
        store.append("SignOff", over=f"b{i}", at="2026-01-01T00:00:00+00:00", by="x")
        for i in range(4)
    ]
    got = [r.id for r in store.records()]
    assert got == sorted(r.id for r in early) + [late.id]


def test_the_history_readers_break_ties_by_id_whatever_order_the_records_come_in():
    from byoo.records import Record, signoffs, status_changes, waivers_applying

    def rec(kind, **f):
        return Record(kind, {"at": SAME_INSTANT, "by": "x", **f})

    changes = [rec("StatusChange", subject="s", to=f"t{i}") for i in range(7)]
    waivers = [rec("Waiver", constraint="c", subject="s", justification=f"j{i}") for i in range(7)]
    sos = [rec("SignOff", over="s", note=f"n{i}") for i in range(7)]
    for seed in range(5):
        rng = random.Random(seed)
        mixed = [*changes, *waivers, *sos]
        rng.shuffle(mixed)
        assert [r.id for r in status_changes(mixed, "s")] == sorted(r.id for r in changes)
        assert [v.id for v in waivers_applying(mixed, "c", "s", SAME_INSTANT)] == sorted(
            r.id for r in waivers
        )
        assert [v.record.id for v in signoffs(mixed)] == sorted(r.id for r in sos)
