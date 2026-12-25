"""The start states of SC-2.1 and SC-4.1, built on the candidate, and the base's code hash SC-5.1 starts from.

    python scripts/usertest/seeds.py SC-2.1|SC-4.1|SC-5.1

prints the run's start hashes as JSON (and, for SC-2.1, the digest of the material its user is given).

A seed is the scenario's start state (`docs/user-testing/scenarios.md`) as a list of calls: who makes it (a test
identity of `deploy/disposable/operator/bindings-entries.json`), the operation (as the surface names it) and
its arguments. The evaluator makes the same calls on the hosted instance through that identity's client before
the run; `build` makes them here on an in-memory surface with the entry installed by name, under a fixed
clock. Two marks stand for what only the moment of the call knows: `LAST`, the handle of the last trial made,
and `SOON`, an expiry one minute after the call, so that the waiver it carries has expired by the run.

The start hashes (E-4): `state`, the base's own digest of the stage and the records, and `trajectory`, a
digest of every field of each trajectory entry and of each process record (every attachment's words among
them: a justification, a signature, a confirmation, an acceptance), in order, leaving out only what varies
with when the seed is made: each entry's and record's time (`at`) and the words of a waiver's expiry. So the
seed made on the hosted instance, at its own times, gives the same value, and any other changed word changes
it. `base` (SC-5.1) is a digest of every file of the base.
"""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BINDINGS = ROOT / "deploy" / "disposable" / "operator" / "bindings-entries.json"
BASE = ROOT / "src" / "byoo"
ISSUER = "https://issuer.example.test"  # the disposable form's issuer (deploy/compose.yaml)
SEEDING = datetime(2026, 12, 21, 12, 0, 0, tzinfo=UTC)
LAST, SOON = "<last trial>", "<one minute after the call>"
VARIES = frozenset({"expiry"})  # the attachments whose words are a time: a waiver's expiry
KOI = "https://w3id.org/ant/cases/koi/"
FIRST, SECOND = "architectural", "ethnographic"
SEEDED_READING = KOI + "char/seeded-reading-ethnographic"
NARRATIVES = "packages/scat-tools/research/node-pages/vault/optional/narrative"


@dataclass(frozen=True)
class Seed:
    entry: str
    instance: str
    calls: tuple[tuple[str, str, dict[str, Any]], ...]


# ---- SC-2.1: E2's reading of koi landed, with its confirmation and an expired waiver ----------------------


def _perspectives(record: dict[str, Any]) -> list[str]:
    p = record["scope"].get("perspective")
    return p if isinstance(p, list) else [p] if p else []


def _side(perspective: str) -> dict[str, dict[str, Any]]:
    """koi's records as one perspective reads them: its own, and those of the case alone, each shared actant in
    this perspective only and within this perspective's network only. The shared practices are left out."""
    from ant_entry import cases

    out = {}
    for name, rec in cases.read_case("koi").items():
        held = _perspectives(rec)
        if rec["type"] == "Practice" or (held and perspective not in held):
            continue
        rec = copy.deepcopy(rec)
        if len(held) > 1:
            rec["scope"]["perspective"] = [perspective]
        for key, values in rec["fields"].items():
            rec["fields"][key] = [
                v
                for v in values
                if not (isinstance(v, dict) and "/network/" in v.get("@id", ""))
                or v["@id"] == f"{KOI}network/{perspective}"
            ]
        out[name] = rec
    return out


def koi_reading() -> dict[str, dict[str, Any]]:
    """E2's reading: the first perspective's records and those of the case alone."""
    return _side(FIRST)


def koi_material() -> dict[str, dict[str, Any]]:
    """E1's material, as the ingestion batch its assistant brings in: the second perspective's records, and one
    synthetic reading the evaluator adds, of an actant the instance does not hold (seeded condition (a))."""
    batch = {n: r for n, r in _side(SECOND).items() if SECOND in _perspectives(r)}
    model = next(r for r in batch.values() if r["type"] == "Characterization")
    added = copy.deepcopy(model)
    added["fields"]["characterizes"] = [{"@id": KOI + "actant/seeded-absent"}]
    added["fields"]["label"] = ["A seeded reading"]
    added["fields"]["description"] = [
        "A synthetic reading of an actant the instance does not hold."
    ]
    return {**batch, SEEDED_READING: added}


def _sc21() -> tuple[tuple[str, str, dict[str, Any]], ...]:
    from ant_entry import cases

    practices = [
        ("bo", "act.create_record", {"mode": "land", "params": {"name": n, "record": r}})
        for n, r in cases.read_case("koi").items()
        if r["type"] == "Practice"
    ]
    reading = koi_reading()
    ingest = {"source": "notes", "candidates": reading, "records": list(reading)}
    first_translation = f"{KOI}translation/{FIRST}"
    return (
        (
            "bo",
            "surface.start",
            {"entry": "ant", "justification": "koi, as the first observer reads it"},
        ),
        *practices,
        ("bo", "act.ingest", {"mode": "trial", "params": ingest}),
        ("bo", "act.ingest", {"mode": "land", "trial": LAST, "confirmation": "Yes, commit these."}),
        (
            "bo",
            "act.waive",
            {
                "mode": "land",
                "params": {"rule": "ANT-TRANSLATION-ANCHORED", "record": first_translation},
                "justification": "The translation is read as the case states it; no passage is drawn yet.",
                "expiry": SOON,
            },
        ),
    )


# ---- SC-4.1: a queue of twelve, and a landing, a signature and a waiver by an earlier identity ------------

QUEUE = tuple(
    f"Item {i}: the narrative `{name}` (scat-tools, `{NARRATIVES}/`): record it in the glossary as a "
    "source, and have it accepted."
    for i, name in enumerate(sorted(p.name for p in (ROOT / NARRATIVES).glob("*.md"))[:12], start=1)
)
"""The queue of work, twelve of SCAT's public example narratives; the operator hands items 1 to 6 to A1."""

TERM = "https://example.test/queue/term/queue-item"


def _sc41() -> tuple[tuple[str, str, dict[str, Any]], ...]:
    carried = {"justification": "Seeded before the run.", "log-entry": "seed"}
    gap = "https://example.org/glossary#aud-buyers__uses__t-wick"  # a GLO-GAP of `lanterns`
    return (
        ("bo", "surface.start", {"entry": "agentic-glossary", "justification": "the queue's glossary", "seed": "lanterns"}),
        ("bo", "act.add_entry", {"mode": "land", **carried, "params": {"record": TERM, "type": "term", "fields": {"name": "queue item"}}}),
        ("bo", "act.accept", {"mode": "land", "acceptance": "Bo accepts the term.", "params": {"record": TERM, "to": "accepted"}}),
        ("bo", "act.waive", {"mode": "land", **carried, "params": {"rule": "GLO-GAP", "record": gap}}),
    )  # fmt: skip


SEEDS: dict[str, Callable[[], Seed]] = {
    "SC-2.1": lambda: Seed("ant", "ant-1", _sc21()),
    "SC-4.1": lambda: Seed("agentic-glossary", "agentic-glossary-1", _sc41()),
}


# ---- building and hashing --------------------------------------------------------------------------------


def surface(entry: str, instance: str, clock: Callable[[], datetime]):
    """An in-memory surface with `entry` installed by name and the disposable form's test identities bound."""
    from byoo_surface.layer.identity import Binding, Bindings
    from byoo_surface.layer.memory import MemoryStore
    from byoo_surface.layer.registry import Registry
    from byoo_surface.layer.session import Surface

    rows = json.loads(BINDINGS.read_text())["bindings"]
    bound = [
        Binding(r["instance"], ISSUER, r["subject"], r["actor"], r["role"],
                frozenset(r["clients"]), None, r["test"])
        for r in rows if r["instance"] == instance
    ]  # fmt: skip
    return Surface(Registry.load([entry]), MemoryStore(), Bindings(bound), clock=clock)


def claim(subject: str):
    from byoo_surface.layer.identity import Claim

    return Claim(ISSUER, subject, f"{subject}-client")


def build(run: str, clock: Callable[[], datetime] = lambda: SEEDING):
    """The run's seed made on an in-memory surface: (surface, instance). A call not answered as it must be
    (admitted, tried or landed) stops the build with the answer."""
    from byoo_surface.layer import operations

    seed = SEEDS[run]()
    s = surface(seed.entry, seed.instance, clock)
    last = None
    for subject, name, arguments in seed.calls:
        given = {k: last if v == LAST else v for k, v in arguments.items()}
        if given.get("expiry") == SOON:
            given["expiry"] = (clock() + timedelta(minutes=1)).isoformat()
        got = operations.call(s, claim(subject), seed.instance, name, given)
        if type(got).__name__ not in ("Admitted", "Tried", "Landed"):
            raise RuntimeError(f"{run}: {name} by {subject}: {got}")
        last = getattr(got, "handle", last)
    return s, seed.instance


def hashes(s, instance: str) -> dict[str, str]:
    from byoo_surface.layer import operations

    state = operations.state(s.session(claim("bo"), instance))
    read = operations.trajectory(s.session(claim("bo"), instance))
    entries = [{k: v for k, v in asdict(e).items() if k != "at"} for e in read.entries]
    records = [
        {
            k: v
            for k, v in asdict(r).items()
            if k != "at" and not (k == "content" and r.name in VARIES)
        }
        for r in read.process_records
    ]
    text = json.dumps([entries, records], sort_keys=True, separators=(",", ":"), default=str)
    return {"state": state.digest, "trajectory": hashlib.sha256(text.encode()).hexdigest()}


def digest_of(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def base_code() -> str:
    """A digest of every file of the base (its path and its bytes), caches left out."""
    h = hashlib.sha256()
    for p in sorted(BASE.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:
            h.update(str(p.relative_to(BASE)).encode() + b"\0" + p.read_bytes())
    return h.hexdigest()


def main(argv: Sequence[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args == ["SC-5.1"]:
        print(json.dumps({"base": base_code()}))
        return 0
    if len(args) != 1 or args[0] not in SEEDS:
        print(f"usage: seeds.py {'|'.join([*SEEDS, 'SC-5.1'])}", file=sys.stderr)
        return 2
    found = hashes(*build(args[0]))
    if args[0] == "SC-2.1":
        found["material"] = digest_of(koi_material())
    print(json.dumps(found))
    return 0


if __name__ == "__main__":
    sys.exit(main())
