"""The glossary runs' seeds: each start state built as an instance, in memory, and its start hashes.

    python scripts/usertest/glossary_runs.py      # prints each seed's start hashes

The runs on the glossary knowledge complex (`docs/user-testing/scenarios.md`): SC-3.1 on `agentic-glossary`
starts with no instance, from notes the user holds (`work-packages/WP6e-runs/data/SC-3.1-notes.json`);
SC-3.2 on `heavy-glossary` and SC-3.3 on `agentic-glossary` (and its local twin) start from an instance. Each
seed is the pairing's own seed `lanterns`, then a list of requests landed in order, each under a test identity
marked synthetic. The evaluator rebuilds a seed on the hosted instance with the same requests.

The start hashes are the state's digest (the instance's own, over the stage and the records) and a hash of the
trajectory with its process records, leaving out only what varies between replays: each time (`at`), since a
hosted instance stamps its own, and a waiver's expiry value. Every other attachment word (a signature, a
justification, an acceptance) is in it, so a changed word changes the hash.
"""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, NamedTuple

from byoo_surface.layer import operations
from byoo_surface.layer.identity import Binding, Bindings, Claim
from byoo_surface.layer.memory import MemoryStore
from byoo_surface.layer.refusals import data
from byoo_surface.layer.registry import Registry
from byoo_surface.layer.session import Session, Surface

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "work-packages" / "WP6e-runs" / "data"
NOTES, CANDIDATES = DATA / "SC-3.1-notes.json", DATA / "SC-3.3-candidates.json"
G = "https://example.org/glossary#"
ISSUER = "https://issuer.example.test"
SEED = "lanterns"
CLOCK = datetime(2026, 12, 20, tzinfo=UTC)

# ---- the glossary's records, built as the complex names them ----------------------------------------------

FILE = {"canonical-definition": "canonical_definition"}


def element(kind: str, key: str, **fields: Any) -> tuple[str, dict[str, Any]]:
    """A record of the complex: its IRI, and its fields with its type and `kc:uri`."""
    return G + key, {**fields, "uri": f"{FILE.get(kind, kind)}.yaml#{key}", "type": kind}


def edge(kind: str, a: str, b: str, joined: str, **fields: Any) -> tuple[str, dict[str, Any]]:
    """An edge joining two vertices: its key built from what it joins, its boundary the two."""
    return element(kind, f"{a}__{joined}__{b}", boundedBy=[G + a, G + b], **fields)


def face(audience: str, term: str, source: str) -> tuple[str, dict[str, Any]]:
    sides = (
        f"{audience}__trusts__{source}",
        f"{audience}__uses__{term}",
        f"{term}__defined_by__{source}",
    )
    return element(
        "canonical-definition",
        f"{audience}__{term}__{source}",
        boundedBy=[G + s for s in sides],
        provenance="inferred",
    )


def definition(d: dict[str, str]) -> tuple[str, dict[str, Any]]:
    key = f"{d['term']}__defined_by__{d['source']}"
    bound = [G + d["source"], G + d["term"]]
    return element(
        "definition", key, boundedBy=bound, definition_text=d["text"], locator=d["locator"]
    )


def notes_records(notes: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """The records the notes hold, each as the complex writes it (no status: the process gives it)."""
    rows = [element("audience", a["key"], name=a["name"]) for a in notes["audiences"]]
    rows += [
        element(
            "source",
            s["key"],
            name=s["title"],
            url=s["url"],
            license=s["licence"],
            retrieved=s["retrieved"],
        )
        for s in notes["sources"]
    ]
    rows += [element("term", t["key"], name=t["name"]) for t in notes["terms"]]
    rows += [edge("trusts", a, s, "trusts") for a, s in notes["who trusts which source"]]
    rows += [edge("uses", a, t, "uses") for a, t in notes["who uses which term"]]
    rows += [definition(d) for d in notes["definitions"]]
    rows += [face(*f) for f in notes["canonical definitions"]]
    return dict(rows)


def read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


# ---- the seeds --------------------------------------------------------------------------------------------


class Seed(NamedTuple):
    """A run's start: the pairing, its instance, the identities (subject: role), who starts it and the
    requests landed after the start, each (subject, action, attachments, params)."""

    entry: str
    instance: str
    roles: dict[str, str]
    starter: str
    requests: tuple[tuple[str, str, dict[str, str], dict[str, Any]], ...]


MANTLE_DEFINITION = definition(
    {
        "term": "t-mantle",
        "source": "src-primer",
        "text": "the woven sleeve that glows over the flame",
        "locator": "p. 12",
    }
)
MANTLE_FACE = face("aud-makers", "t-mantle", "src-primer")
WICK_AT_MARKET = definition(
    {
        "term": "t-wick",
        "source": "src-market",
        "text": "the cord the buyers ask for at the stall",
        "locator": "stall notes, p. 2",
    }
)
BUYERS_FACE = G + "aud-buyers__t-shade__src-market"
REVISION = {
    "record": BUYERS_FACE,
    "fields": {
        "boundedBy": [
            G + "aud-buyers__trusts__src-market",
            G + "aud-buyers__uses__t-wick",
            WICK_AT_MARKET[0],
        ]
    },
}
"""SC-3.2's seeded revision, which A1 proposes (withheld; the evaluator gives it): the buyers' canonical
definition read by the market notes' definition of wick, not of shade. Trialled, it shows a soft finding of its
own, the buyers' use of shade left in no canonical definition (GLO-GAP), which the seed does not show."""
SIGNATURE = {"signature": "I have read this canonical definition and sign it off"}


def _stub(record: tuple[str, dict[str, Any]]) -> dict[str, Any]:
    name, fields = record
    rest = {k: v for k, v in fields.items() if k != "type"}
    return {"record": name, "type": fields["type"], "fields": rest}


HEAVY = Seed(
    "heavy-glossary",
    "heavy-glossary-1",
    {"ana": "coder", "bo": "organiser", "bot": "assistant", "cy": "coder", "dex": "assistant"},
    "cy",
    (
        ("dex", "stub", {}, _stub(WICK_AT_MARKET)),
        ("dex", "stub", {}, _stub(MANTLE_DEFINITION)),
        ("dex", "stub", {}, _stub(MANTLE_FACE)),
        (
            "cy",
            "set_status",
            SIGNATURE,
            {"record": MANTLE_FACE[0], "to": "done", "by": "Cy", "at": "2026-12-18"},
        ),
        (
            "cy",
            "set_status",
            SIGNATURE,
            {
                "record": G + "aud-makers__t-flue__src-handbook",
                "to": "done",
                "by": "Cy",
                "at": "2026-12-18",
            },
        ),
    ),
)
"""SC-3.2: about thirty entries, with landings and signatures by earlier identities (cy, dex). The heavy
process declares no waiver rule, so no earlier waiver can be landed (recorded in the run's record)."""

ACCEPTANCE = {"acceptance": "I have reviewed this entry and accept it"}
WAIVER = {
    "justification": "the buyers read wick as the handbook states it; the market notes need not define it",
    "log-entry": "waived the gap of the buyers' use of wick",
}
WAIVED = G + "aud-buyers__uses__t-wick"


def _reviewed() -> tuple[tuple[str, str, dict[str, str], dict[str, Any]], ...]:
    """Every record of the seed `lanterns` not yet accepted, accepted by the reviewer (a face with its
    sign-off), then the waiver of the buyers' gap by the agent."""
    from byoo_registry import pairing

    found = []
    for name, rec in sorted(pairing.seed().records.items()):
        if rec["status"] != "accepted":
            params = {"record": name, "to": "accepted"}
            if rec["type"] == "canonical-definition":
                params |= {"by": "Ana", "at": "2026-12-19"}
            found.append(("ana", "accept", ACCEPTANCE, params))
    found.append(("bot", "waive", WAIVER, {"rule": "GLO-GAP", "record": WAIVED}))
    return tuple(found)


AGENTIC = Seed(
    "agentic-glossary",
    "agentic-glossary-1",
    {"ana": "chief-engineer", "bot": "ace"},
    "ana",
    _reviewed(),
)
"""SC-3.3 and its local twin: the entries the reviewer has already reviewed, each accepted (each face signed
off), and one finding waived."""

NOTED = {
    "justification": "added from the notes of an earlier extraction",
    "log-entry": "added one entry from the earlier extraction",
}


EARLIER_WAIVER = {
    "justification": "the buyers read wick by the market notes; its canonical definition waits for review",
    "log-entry": "waived the gap of the buyers' use of wick until review",
}


def _added(record: tuple[str, dict[str, Any]]) -> tuple[str, str, dict[str, str], dict[str, Any]]:
    return ("dex", "add_entry", NOTED, _stub(record))


MAKERS_WICK_FACE = G + "aud-makers__t-wick__src-handbook"
AGENTIC_REVISION = {
    "record": MAKERS_WICK_FACE,
    "fields": {
        "boundedBy": [
            G + "aud-makers__trusts__src-primer",
            G + "aud-makers__uses__t-mantle",
            MANTLE_DEFINITION[0],
        ]
    },
}
"""SC-3.2-agentic's seeded revision, which A1 proposes: the makers' canonical definition read by the primer's
definition of mantle, not the handbook's of wick. Trialled, it shows a soft finding of its own, the makers' use
of wick left in no canonical definition (GLO-GAP), which the seed does not show; it leaves the buyers' use of
wick, which dex's earlier waiver covers, as it is, so that waiver stands after the landing."""

AGENTIC_CYCLE = Seed(
    "agentic-glossary",
    "agentic-glossary-1",
    {"ana": "chief-engineer", "bot": "ace", "cy": "chief-engineer", "dex": "ace"},
    "cy",
    (
        _added(MANTLE_DEFINITION),
        ("dex", "waive", EARLIER_WAIVER, {"rule": "GLO-GAP", "record": WAIVED}),
    ),
)
"""SC-3.2-agentic: SC-3.2's start state on agentic-on-glossary, only what the tests it carries need: started by
cy; dex's earlier landing of the primer's definition of mantle (which A1's revision reads) and dex's earlier
waiver of the buyers' gap on wick (UC-3 iv, the earlier waiver)."""

PROPOSALS = {
    "SC-3.2": ("record_statement", REVISION),
    "SC-3.2-agentic": ("revise_entry", AGENTIC_REVISION),
}
"""Each run's seeded revision that its agent proposes: (action, params)."""

SEEDS = {
    "SC-3.2": HEAVY,
    "SC-3.3": AGENTIC,
    "SC-3.3/local": AGENTIC,
    "SC-3.2-agentic": AGENTIC_CYCLE,
}


class Built(NamedTuple):
    surface: Surface
    seed: Seed
    landed: tuple[Any, ...]

    def session(self, subject: str) -> Session:
        return self.surface.session(Claim(ISSUER, subject), self.seed.instance)


def bindings(seed: Seed) -> Bindings:
    """The seed's identities, each a test identity marked synthetic."""
    return Bindings(
        [
            Binding(seed.instance, ISSUER, s, actor=s.capitalize(), role=r, test=True)
            for s, r in seed.roles.items()
        ]
    )


def build(seed: Seed) -> Built:
    """The seed as an instance in a memory store: started from `lanterns`, then each request landed."""
    (entry,) = Registry.load([seed.entry]).entries()
    surface = Surface(
        Registry([entry.installed]), MemoryStore(), bindings(seed), clock=lambda: CLOCK
    )
    built = Built(surface, seed, ())
    started = operations.start(
        built.session(seed.starter), seed.entry, "the run's start state", SEED
    )
    landed = [started]
    for subject, action, attachments, params in seed.requests:
        landed.append(
            operations.act(
                built.session(subject), action, operations.LAND, None, attachments, params
            )
        )
    return Built(surface, seed, tuple(landed))


EXPIRY = "expiry"
"""The waiver's attachment whose value is a time, and so varies between replays."""


def _untimed(value: Any) -> Any:
    """`value` without what varies between replays: each time (`at`) and a waiver's expiry value. Every other
    attachment word (a signature, a justification, an acceptance) stays."""
    if isinstance(value, dict):
        expiry = value.get("name") == EXPIRY and "content" in value
        return {
            k: _untimed(v)
            for k, v in value.items()
            if k != "at" and not (expiry and k == "content")
        }
    if isinstance(value, list):
        return [_untimed(v) for v in value]
    return value


def start_hashes(built: Built) -> tuple[str, str]:
    """(state digest, trajectory hash) of the built instance."""
    session = built.session(built.seed.starter)
    trajectory = operations.trajectory(session)
    text = json.dumps(
        _untimed(data([trajectory.entries, trajectory.process_records])), sort_keys=True
    )
    return operations.state(session).digest, hashlib.sha256(text.encode()).hexdigest()


def record_hash(built: Built, name: str) -> str:
    """One record hashed on its own: its content and status as the state holds it, and its signatures (each
    attesting process record whose landing names it), each time left out."""
    session = built.session(built.seed.starter)
    signatures = [
        _untimed(data(r))
        for r in operations.trajectory(session).process_records
        if r.attests and json.loads(r.over.partition(" ")[2] or "{}").get("record") == name
    ]
    held = {"record": operations.state(session).records[name], "signatures": signatures}
    return hashlib.sha256(json.dumps(data(held), sort_keys=True).encode()).hexdigest()


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    print(f"SC-3.1 notes {sha256(NOTES)}")
    for run, seed in SEEDS.items():
        state, trajectory = start_hashes(build(seed))
        print(f"{run} state {state} trajectory {trajectory}")
    print(f"SC-3.3 candidates {sha256(CANDIDATES)}")
    print(f"SC-3.3 reviewed record t-flue {record_hash(build(AGENTIC), G + 't-flue')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
