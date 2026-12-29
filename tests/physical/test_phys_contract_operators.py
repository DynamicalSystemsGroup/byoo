"""CT-OP-1 and CT-OP-2 (test design 3.1): the operators' boundary, as a caller can observe it.

* CT-OP-1 (O-1, K-3): after a resolution on a credential, the credential's string occurs in no result, no entry, no
  refusal and no warning, whether the resolution gave a permissible decision, a refusal or an unverified credential. Every value the resolution
  carries is scanned (every port but the request's own credential), and so are the entries the stores hold.
* CT-OP-2 (O-2): permission reads roles and stage, never the actor. Two actors with the same roles (by different
  claims, with different subjects) get the same verdict on the same draft, and two actors with different roles, one
  granted and one not, get different ones.

The cases are written against the kit (:mod:`phys_kit`) alone, so a phase-4 binding passes the same file.

Note on the unverified credential: the refusal "credential not verified" is produced by the test kit's own
``authority()`` (:mod:`phys_kit`), not by spec code, which has no identify. These cases do not test the spec there;
they guard future bindings (the world adapters, the MCP and command-line adapter) and bind to the real authority in phase 4.
"""

from __future__ import annotations

from dataclasses import fields, is_dataclass, replace

import phys_kit as kit
from functional import base as ex
from functional.base import Event, Pos, Who
from logical.declarations import Roles
from logical.examples import game as lg
from logical.examples import minimal
from support.world import EmulatedWorld

HELD = {"c1": Pos("queued"), "c2": Pos("doing"), "c3": Pos("review")}
DEFECTS = {("c1", "defects"): 1, ("c2", "defects"): 1, ("c3", "defects"): 0}
SECRET = {"k7q2": Who("ann", ("worker",)), "m3x9": Who("cy", ("reviewer",))}
"""Credentials that are no part of any actor's name, so that a leak of one cannot be a leak of a name."""


def queue(tokens, decl=None) -> kit.Run:
    return kit.Run(
        decl or lg.work_queue(),
        EmulatedWorld(DEFECTS),
        None,
        {f"tok-{k}": w for k, w in tokens.items()},
        HELD,
        measures=lg.MEASURES,
    )


def text_of(value: object) -> str:
    """Every string a value holds, keys and dataclass fields included, as one text to search."""
    if is_dataclass(value) and not isinstance(value, type):
        return " ".join(text_of(getattr(value, f.name)) for f in fields(value))
    if isinstance(value, dict):
        return " ".join(text_of(k) + " " + text_of(v) for k, v in value.items())
    if isinstance(value, tuple | list | set | frozenset):
        return " ".join(text_of(x) for x in value)
    return str(value)


def leaks(run: kit.Run, credential: str) -> list[str]:
    """Where the credential's string occurs after the run's resolutions: in the values the resolutions carried (but for the
    request's own credential, the input) or in its stores."""
    found = []
    for n, (_, ports) in enumerate(run.resolutions):
        found += [
            f"resolution {n} {port}"
            for port, v in ports.items()
            if port != "request.credential" and credential in text_of(v)
        ]
    found += [f"entry {z.env.id}" for z in run.store.entries if credential in text_of(z)]
    found += [f"log {s}" for s, zs in run.store.logs.items() if credential in text_of(zs)]
    return found


def request_credential(run: kit.Run, index: int) -> str:
    return run.resolutions[index][1]["request.credential"]


def test_a_credential_occurs_in_no_result_entry_refusal_or_warning_for_a_permissible_decision_a_refusal_and_an_unverified_one():
    run = queue(SECRET)
    permissible = run.resolve("k7q2", "take", "c1")  # a permissible decision: ann is a worker
    refusal = run.resolve("k7q2", "approve", "c3")  # a refusal: a worker is not granted approve
    unverified = run.resolve("zz91", "take", "c2")  # no such credential
    assert kit.permissible(permissible) and kit.refusals(refusal)[0][1] == (
        "not permissible to the role",
    )
    assert kit.refusals(unverified)[0][:2] == ("identify", ("credential not verified",))
    for n, secret in enumerate(("tok-k7q2", "tok-k7q2", "tok-zz91")):
        assert (
            request_credential(run, n) == secret
        )  # the scan looks for what the resolution was given
        assert leaks(run, secret) == []
    kinds = [z.env.kind for z in run.store.entries]
    assert (
        kinds.count("decision") == 3 and "actuation" in kinds
    )  # every resolution persisted: the scan is not vacuous
    assert text_of(run.resolutions[1][1]["reply.result"]) != ""
    assert "tok-" not in text_of(run.resolutions[0][1]["reply.result"].decision)


def test_a_credential_occurs_in_no_warning_of_a_permissible_decision_that_carries_one():
    run = kit.Run(
        minimal.review(),
        EmulatedWorld({("d1", "text"): "x" * 300, ("d1", "note"): ""}),
        None,
        {"tok-k7q2": Who("ann", ())},
        {"d1": Pos("drafting")},
    )
    v = run.resolve("k7q2", "write", "d1", {"text": "x" * 301})
    assert (
        kit.permissible(v) and v["decide.decision"].warnings
    )  # SHOULD NOT too_long: a warning on a permissible decision
    assert leaks(run, "tok-k7q2") == [] and leaks(run, "k7q2") == []


def test_the_scan_finds_a_credential_that_is_there():
    run = queue(SECRET)
    run.resolve("k7q2", "take", "c1")
    assert leaks(run, "tok-k7q2") == []
    run.store.entries.append(
        ex.entry(Event("decision", "c1", 9, None, None, {"echo": ("tok-k7q2",)}))
    )
    assert leaks(run, "tok-k7q2") == [f"entry {run.store.entries[-1].env.id}"]
    assert (
        leaks(run, "ann") != []
    )  # the actor's name is in the entries, so a leak of a name would show


def test_two_actors_with_the_same_roles_get_the_same_verdict_on_the_same_draft():
    decl = lg.work_queue()
    mu = {**lg.MU, "night": frozenset({"worker"}), "day": frozenset({"worker"})}
    decl = replace(decl, roles=Roles(mu, decl.roles.grants))
    who = {
        "a1": Who("ann", ("day",)),
        "b2": Who("bo", ("night",)),
        "c3": Who("cat", ("worker",)),
        "d4": Who("dee", ("day", "night", "worker")),
    }
    drafts = [
        ("take", "c1", {}),
        ("fix", "c2", {"defects": 0}),
        ("approve", "c3", {}),
        ("fix", "c2", {"defects": 5}),
    ]
    seen: dict[tuple, list] = {}
    rows = []
    for token in who:
        rows.append(queue(who, decl).rows(token).rows)  # the listing on the same state
        for action, case, params in drafts:
            run = queue(who, decl)  # the same state for each draft and each actor
            seen.setdefault((action, case, repr(params)), []).append(
                run.resolve(token, action, case, params)["decide.decision"]
            )
    assert rows and all(r == rows[0] for r in rows) and rows[0]
    for draft, decisions in seen.items():
        assert len(decisions) == len(who) and all(d == decisions[0] for d in decisions), draft
    assert type(seen[("take", "c1", "{}")][0]).__name__ == "Permissible"
    assert (
        type(seen[("approve", "c3", "{}")][0]).__name__ == "Refusal"
    )  # the shared roles are no grant for approve


def test_two_actors_with_different_roles_get_different_verdicts_on_the_same_draft():
    verdicts = {}
    for token, who in (("k7q2", "worker"), ("m3x9", "reviewer")):
        run = queue(SECRET)
        verdicts[who] = (
            run.resolve(token, "approve", "c3")["decide.decision"],
            queue(SECRET).resolve(token, "take", "c1")["decide.decision"],
        )
    approve = {who: kit.refusals({"decide.decision": d[0]}) for who, d in verdicts.items()}
    take = {who: kit.refusals({"decide.decision": d[1]}) for who, d in verdicts.items()}
    assert (
        approve["worker"][0][:2] == ("role check", ("not permissible to the role",))
        and approve["reviewer"] == ()
    )
    assert (
        take["reviewer"][0][:2] == ("role check", ("not permissible to the role",))
        and take["worker"] == ()
    )


def test_the_same_actor_is_granted_at_one_stage_and_not_at_another():
    run = queue(SECRET)
    at_review = run.resolve(
        "m3x9", "approve", "c3"
    )  # c3 is at review: the reviewer's grant names that stage
    at_doing = queue(SECRET).resolve("m3x9", "approve", "c2")  # c2 is at doing
    assert kit.permissible(at_review)
    assert kit.refusals(at_doing)[0][1] == ("not permissible to the role",)
