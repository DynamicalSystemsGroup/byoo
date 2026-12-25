"""R-5, R-9 and R-11 on the MCP path (F-12 to F-14), and R-18's hosted form in a disposable environment.

R-5 (the paths): for a request set made under one identity in one role, the outcome through the MCP adapter
(the SDK's client and server over its in-process streams) equals the layer's library call on a twin surface,
and both equal the base's step called directly on the same state: landed or refused, and for a refusal its
kind, found, where and required. The sets reach a landing, a trial and its second act, and several refusal
kinds of the base, on SCAT, ANT and the synthetic pairing.

R-9: a refusal comes back whole, as a tool result marked as an error whose structured content is the encoded
refusal, field for field equal to the base's own object, and whose text is the same object, not a message.
A surface error comes back the same way, in its own namespace.

R-11: the identity is the session's. Two persons and one agent are each bound to their own role; a call with
no identity, or one presenting another's client, is refused by the layer (`surface:unbound`); an identity
named in the arguments is an undeclared argument and is never used; a machine role attempting a person's act
is refused by the base, and the refusal reaches the caller unchanged. Hosted, over streamable HTTP on a local
port with a test token hook (no account, no network beyond the machine): the transport refuses a request with
no token, or a token for another resource, with its own 401; the layer refuses the rest.

R-3 on this path: every write a call makes goes through the base's step or the admission routine.

Locally, over stdio: a service started as a process lists the same tools and takes its actor from the
environment; with no actor, the layer refuses the call.
"""

from __future__ import annotations

import json
import os
import sys
import time
from typing import Any

import anyio
import httpx
import pytest
from byoo_surface.layer import admission, catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.memory import MemoryView
from byoo_surface.layer.refusals import BAD_ARGUMENTS, UNBOUND, refusal_fields
from byoo_surface.mcp import sdk, tools
from byoo_surface.mcp.identity import ACTOR_VARIABLE, Verified, local_actor
from byoo_surface.mcp.server import Service, hosted_app, local
from surface_kit import (
    ANA,
    BO,
    BOT,
    BOT_MARKED,
    ISSUER,
    ROLES,
    ROOT,
    SEED,
    crate,
    direct_step,
    kind_installed,
    started,
    surface,
)

from byoo.process import Refusal
from byoo.step import Landing, Step, Trial, TrialCopy

KINDS = ("crates", "scat", "ant")
LAST = "<last trial>"
FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
DESK = "https://w3id.org/ant/cases/hotel-keys/actant/desk"
INGEST = {
    "source": "notes",
    "candidates": {
        DESK: {
            "type": "Actant",
            "fields": {"label": ["Front desk"], "description": ["Where a guest leaves the key."]},
            "scope": {"case": "hotel-keys"},
        }
    },
    "records": [DESK],
}

# Each request: (identity, action, mode, attachments, params, trial). `LAST` names the last trial made.
REQUESTS: dict[str, list[tuple[Claim, str, str, dict, dict | None, str | None]]] = {
    "crates": [
        (ANA, "pack", "land", {}, {"name": "c3", "crate": crate()}, None),
        (BOT, "unpack", "land", {}, {"record": "c1"}, None),
        (ANA, "load_all", "land", {}, {"crates": {}}, None),
        (ANA, "excuse", "land", {}, {"record": "c2"}, None),
        (ANA, "seal", "land", {}, {"record": "c1", "to": "shipped"}, None),
        (BOT, "seal", "land", {}, {"record": "c1", "to": "shut"}, None),
        (BOT, "seal", "land", {}, {"record": "c1", "to": "shipped"}, None),
        (ANA, "move", "land", {}, {"to": "nowhere-declared"}, None),
        (BOT, "pack", "trial", {}, {"name": "c4", "crate": crate()}, None),
        (ANA, "pack", "land", {}, None, LAST),
    ],
    "scat": [
        (ANA, "set_status", "land", {"signature": "Ana signs"}, {"record": "concerns/c1.md", "to": "draft"}, None),
        (ANA, "set_status", "land", {}, {"record": "concerns/c1.md", "to": "done"}, None),
        (BOT, "set_status", "land", {"signature": "Bot"}, {"record": "narratives/n1.md", "to": "done"}, None),
        (BOT, "record_edge", "land", {}, {"record": "narratives/n1.md", "node": "c1"}, None),
        (BO, "stub", "land", {}, {"name": "concerns/c2.md", "type": "concern"}, None),
    ],
    "ant": [
        (BOT, "edit_record", "land", {}, {"name": FOB, "fields": {"label": ["A brass fob"]}}, None),
        (ANA, "ingest", "land", {"confirmation": "yes"}, INGEST, None),
        (BOT, "ingest", "trial", {}, INGEST, None),
        (ANA, "ingest", "land", {"confirmation": "yes, these"}, None, LAST),
        (BOT, "waive", "land", {"justification": {"rule": "r", "record": FOB, "words": "w"}}, {"record": FOB}, None),
        (ANA, "waive", "land", {}, {"record": FOB}, None),
    ],
}  # fmt: skip


def mcp(service: Service, calls) -> list[tools.Rendered]:
    """The answers to `calls` (name, arguments) through the SDK's client and server."""

    async def go():
        async with sdk.memory_client(service.server()) as client:
            return [await client.call_tool(n, a) for n, a in calls]

    return anyio.run(go)


def as_claim(claim: Claim | None):
    return lambda _bearer: claim


def _arguments(mode, attachments, params, trial):
    out: dict[str, Any] = {"mode": mode, **attachments}
    if params is not None:
        out["params"] = params
    if trial is not None:
        out["trial"] = trial
    return out


def _masked(structured: dict) -> dict:
    out = json.loads(json.dumps(structured))
    if isinstance(out.get("value"), dict) and "handle" in out["value"]:
        out["value"]["handle"] = "<handle>"
    return out


def _direct(s, instance, claim, action, mode, attachments, params, earlier):
    st = ops.state(s.session(ANA, instance))
    copy = TrialCopy(st.stage, dict(st.records))
    given = params if params is not None else (earlier.params if earlier else {})
    request = s.session(claim, instance).request(action, attachments, given)
    step = direct_step(s.registry.lookup(s.registry.entries()[0].name).installed, copy, st.version)
    return step.trial(request) if mode == "trial" else step.land(request, earlier)


# ---- R-5: one request set, three paths, one outcome -------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_mcp_outcome_equals_the_library_call_and_the_base_s_step(kind):
    over_mcp, instance = started(kind)
    library, same = started(kind)
    assert instance == same
    service = Service(over_mcp, instance)
    kinds = []
    landed = 0
    trials = {"mcp": None, "library": None}
    for claim, action, mode, attachments, params, trial in REQUESTS[kind]:
        # the layer's library call, on the twin surface, after the base's step called directly
        earlier = trials["library"].trial if trial == LAST else None
        direct = _direct(library, instance, claim, action, mode, attachments, params, earlier)
        lib = ops.act(
            library.session(claim, instance),
            action,
            mode,
            trials["library"].handle if trial == LAST else None,
            attachments,
            params,
        )
        # the MCP adapter
        handle = trials["mcp"] if trial == LAST else None
        (got,) = mcp(
            Service(over_mcp, instance, identity=as_claim(claim)),
            [(f"act.{action}", _arguments(mode, attachments, params, handle))],
        )
        assert _masked(got.structured) == _masked(tools.result(lib).structured), action
        if isinstance(direct, Refusal):
            assert isinstance(lib, ops.Refused) and lib.refusal == direct, (action, lib)
            assert got.is_error
            four = ("kind", "found", "where", "required")
            assert {k: got.structured[k] for k in four} == {
                k: refusal_fields(direct)[k] for k in four
            }
            kinds.append(direct.kind.value)
        elif isinstance(direct, Trial):
            assert isinstance(lib, ops.Tried) and not got.is_error, (action, lib)
            assert (lib.trial.changes, lib.trial.findings) == (direct.changes, direct.findings)
            assert lib.trial.pending_attachments == direct.pending_attachments
            trials["library"] = lib
            trials["mcp"] = got.structured["value"]["handle"]
        else:
            assert isinstance(direct, Landing), direct
            assert isinstance(lib, ops.Landed) and lib.landing == direct, (action, lib)
            assert not got.is_error
            landed += 1
    assert service.offered()  # the service still lists after the set
    assert ops.state(over_mcp.session(ANA, instance)) == ops.state(library.session(ANA, instance))
    assert landed >= 1
    assert len(set(kinds)) >= 2, kinds
    print(kind, "refusal kinds reached:", sorted(set(kinds)))


# ---- R-9: a refusal comes back whole ----------------------------------------------------------------


def test_R9_a_refusal_is_an_error_result_carrying_the_base_s_refusal_whole():
    s, instance = started("crates")
    direct = _direct(s, instance, BOT, "unpack", "land", {}, {"record": "c1"}, None)
    (got,) = mcp(
        Service(s, instance, identity=as_claim(BOT)),
        [("act.unpack", {"mode": "land", "params": {"record": "c1"}})],
    )
    assert got.is_error
    expected = {"outcome": "refused", **json.loads(json.dumps(refusal_fields(direct)))}
    assert {k: got.structured[k] for k in expected} == expected
    assert got.structured["required"] == direct.required and direct.required
    assert json.loads(got.text) == got.structured  # the text is the whole object, not a message


def test_R9_a_surface_error_is_an_error_result_in_its_own_namespace():
    s, instance = started("crates")
    (got,) = mcp(Service(s, instance, identity=as_claim(ANA)), [("act.none", {"mode": "land"})])
    assert got.is_error and got.structured["kind"].startswith("surface:")
    assert {"found", "where", "required"} <= set(got.structured)
    assert json.loads(got.text) == got.structured


# ---- R-11: the identity is the session's ------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R11_two_persons_and_an_agent_are_each_bound_to_their_own_role(kind):
    s, instance = started(kind)
    for claim, role in zip((ANA, BO, BOT), ROLES[kind], strict=True):
        (got,) = mcp(Service(s, instance, identity=as_claim(claim)), [("surface.whoami", {})])
        assert not got.is_error
        value = got.structured["value"]
        assert (value["actor"], value["role"], value["subject"]) == (
            claim.subject.capitalize(),
            role,
            claim.subject,
        )


def test_R11_a_call_with_no_identity_is_refused_by_the_layer():
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    calls = [("act.pack", {"mode": "land", "params": {"name": "x", "crate": crate()}})]
    (got,) = mcp(Service(s, instance, identity=as_claim(None)), calls)
    expected = ops.call(s, None, instance, *calls[0])
    assert got.is_error and got.structured == tools.result(expected).structured
    assert got.structured["kind"] == UNBOUND
    assert ops.state(s.session(ANA, instance)) == before


def test_R11_an_identity_named_in_the_arguments_is_refused_and_never_used():
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    for extra in ({"actor": "Ana"}, {"role": "keeper"}, {"subject": "ana"}):
        (got,) = mcp(
            Service(s, instance, identity=as_claim(BOT)),
            [("act.unpack", {"mode": "land", "params": {"record": "c1"}, **extra})],
        )
        assert got.is_error and got.structured["kind"] == BAD_ARGUMENTS, got.structured
    (who,) = mcp(Service(s, instance, identity=as_claim(BOT)), [("surface.whoami", {})])
    assert who.structured["value"]["role"] == "robot"
    assert ops.state(s.session(ANA, instance)) == before


def test_R11_a_machine_role_at_a_person_s_act_is_refused_by_the_base_unchanged():
    s, instance = started("ant")
    params = {"record": FOB}
    attachments = {"justification": {"rule": "r", "record": FOB, "words": "w"}}
    direct = _direct(s, instance, BOT, "waive", "land", attachments, params, None)
    assert isinstance(direct, Refusal)
    (got,) = mcp(
        Service(s, instance, identity=as_claim(BOT)),
        [("act.waive", {"mode": "land", "params": params, **attachments})],
    )
    assert got.is_error and got.structured["outcome"] == "refused"
    for k, v in json.loads(json.dumps(refusal_fields(direct))).items():
        assert got.structured[k] == v, k


# ---- R-3 on this path -------------------------------------------------------------------------------

ALLOWED = {Step.land.__code__, admission.admit.__code__}


def test_R3_every_write_through_the_mcp_path_goes_through_the_step(monkeypatch):
    callers = []
    original = MemoryView.replace

    def replace(view, copy, records, entry):
        callers.append(sys._getframe(1).f_code)
        return original(view, copy, records, entry)

    monkeypatch.setattr(MemoryView, "replace", replace)
    for kind in KINDS:
        s, instance = started(kind)
        callers.clear()
        for claim, action, mode, attachments, params, trial in REQUESTS[kind]:
            if trial is None:
                mcp(
                    Service(s, instance, identity=as_claim(claim)),
                    [(f"act.{action}", _arguments(mode, attachments, params, None))],
                )
        assert callers and set(callers) <= ALLOWED, (kind, callers)


# ---- hosted: streamable HTTP with a test token hook, on a local port --------------------------------

TOKENS = {
    "t-ana": ANA,
    "t-bo": BO,
    "t-bot": BOT,
    "t-ana-via-bot": Claim(ISSUER, "ana", "bot-client"),
    "t-eve": Claim(ISSUER, "eve", "eve-client"),
}


def hook_for(resource: str):
    """A test token verifier: a fixed table, no provider, no network, no account."""

    def hook(token: str) -> Verified | None:
        if token == "t-elsewhere":
            return Verified(ANA, "https://elsewhere.example.test/mcp")
        if token == "t-expired":
            return Verified(ANA, resource, expires=int(time.time()) - 60)
        if token == "t-bot-marked":
            return Verified(BOT_MARKED, resource)
        claim = TOKENS.get(token)
        return None if claim is None else Verified(claim, resource)

    return hook


class Hosted:
    """A hosted service over `s`'s instance, served on a free local port for a `with` block."""

    def __init__(self, s, instance):
        port = sdk.free_port()
        self.url = f"http://127.0.0.1:{port}{sdk.PATH}"
        app = hosted_app(Service(s, instance), hook_for(self.url), self.url, ISSUER)
        self._served = sdk.background_http(app, port)

    def __enter__(self):
        self._served.__enter__()
        return self

    def __exit__(self, *exc):
        return self._served.__exit__(*exc)

    def calls(self, token, calls):
        async def go():
            async with sdk.http_client(self.url, token) as client:
                return [await client.call_tool(n, a) for n, a in calls]

        return anyio.run(go)

    def listed(self, token):
        async def go():
            async with sdk.http_client(self.url, token) as client:
                return await client.list_tools()

        return anyio.run(go)


def test_R11_hosted_each_token_is_bound_to_its_own_role_and_lands_as_itself():
    s, instance = started("crates")
    with Hosted(s, instance) as h:
        assert tools.specs(h.listed("t-ana")) == catalogue.catalogue(
            s.registry.lookup("crates").installed.pairing
        )
        for token, role in (("t-ana", "keeper"), ("t-bo", "keeper"), ("t-bot", "robot")):
            (who,) = h.calls(token, [("surface.whoami", {})])
            assert who.structured["value"]["role"] == role
        (landed,) = h.calls(
            "t-bo", [("act.pack", {"mode": "land", "params": {"name": "c8", "crate": crate()}})]
        )
        assert not landed.is_error
        assert landed.structured["value"]["landing"]["entry"]["actor"] == "Bo"
        direct = _direct(s, instance, BOT, "unpack", "land", {}, {"record": "c1"}, None)
        (refused,) = h.calls(
            "t-bot", [("act.unpack", {"mode": "land", "params": {"record": "c1"}})]
        )
        assert refused.is_error and refused.structured["kind"] == direct.kind.value
        assert refused.structured["required"] == direct.required


def test_R11_hosted_another_s_client_or_an_unbound_subject_is_refused_by_the_layer():
    s, instance = started("crates")
    before = ops.state(s.session(ANA, instance))
    call = ("act.pack", {"mode": "land", "params": {"name": "x", "crate": crate()}})
    with Hosted(s, instance) as h:
        for token in ("t-ana-via-bot", "t-eve"):
            (got,) = h.calls(token, [call])
            assert got.is_error and got.structured["kind"] == UNBOUND, token
    assert ops.state(s.session(ANA, instance)) == before


def test_R11_hosted_no_token_or_a_token_for_another_resource_is_the_transport_s_401():
    s, instance = started("crates")
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    headers = {"Accept": "application/json, text/event-stream"}
    with Hosted(s, instance) as h:
        for token in (None, "t-unknown", "t-elsewhere"):
            auth = {"Authorization": f"Bearer {token}"} if token else {}
            got = httpx.post(h.url, json=body, headers={**headers, **auth}, timeout=10)
            assert got.status_code == 401, (token, got.status_code)
        got = httpx.post(
            h.url, json=body, headers={**headers, "Authorization": "Bearer t-ana"}, timeout=10
        )
        assert got.status_code == 200


def _post(url, token=None, query=""):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    headers = {"Accept": "application/json, text/event-stream"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return httpx.post(url + query, json=body, headers=headers, timeout=10).status_code


def test_R11_hosted_a_token_in_the_query_string_or_an_expired_token_is_the_transport_s_401():
    s, instance = started("crates")
    with Hosted(s, instance) as h:
        assert _post(h.url, query="?access_token=t-ana") == 401
        assert _post(h.url, "t-expired") == 401
        assert _post(h.url, "t-ana") == 200


def _status(url, headers=None, cookies=None):
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}}
    base = {"Accept": "application/json, text/event-stream"}
    with httpx.Client(cookies=cookies, timeout=10) as c:
        return c.post(url, json=body, headers={**base, **(headers or {})}).status_code


def test_R11_hosted_a_token_anywhere_but_the_bearer_header_is_the_transport_s_401():
    import base64

    s, instance = started("crates")
    basic = base64.b64encode(b"x:t-ana").decode()
    with Hosted(s, instance) as h:
        assert _status(h.url, cookies={"access_token": "t-ana"}) == 401
        assert _status(h.url, {"X-Access-Token": "t-ana"}) == 401
        assert _status(h.url, {"Authorization": f"Basic {basic}"}) == 401
        assert _status(h.url, {"Authorization": "Bearer t-ana"}) == 200


def test_R11_hosted_concurrent_callers_each_see_only_themselves():
    s, instance = started("crates")
    seen: list[tuple[str, str]] = []
    with Hosted(s, instance) as h:

        async def who(token):
            async with sdk.http_client(h.url, token) as client:
                for _ in range(5):
                    got = await client.call_tool("surface.whoami", {})
                    seen.append((token, got.structured["value"]["actor"]))

        async def both():
            async with anyio.create_task_group() as tg:
                for token in ("t-ana", "t-bot", "t-ana", "t-bot"):
                    tg.start_soon(who, token)

        anyio.run(both)
    assert len(seen) == 20
    assert all(actor == {"t-ana": "Ana", "t-bot": "Bot"}[token] for token, actor in seen), seen


def test_R11_a_local_service_cannot_be_served_as_hosted():
    s = stdio_surface()
    with pytest.raises(ValueError):
        hosted_app(
            local(s, "local-1", None, "ana"),
            hook_for("http://127.0.0.1/mcp"),
            "http://127.0.0.1/mcp",
            ISSUER,
        )


def test_R11_hosted_a_marked_token_of_a_test_identity_is_recorded_as_synthetic():
    s, instance = started("crates", test=True)
    with Hosted(s, instance) as h:
        (who,) = h.calls("t-bot-marked", [("surface.whoami", {})])
        assert who.structured["value"]["test"] is True
        (got,) = h.calls(
            "t-bot-marked",
            [("act.pack", {"mode": "land", "params": {"name": "c9", "crate": crate()}})],
        )
    assert not got.is_error, got.structured
    last = ops.trajectory(s.session(ANA, instance)).entries[-1]
    assert last.actor == "synthetic:Bot"
    # the marker is carried through: a marked token for an entry not bound as a test identity is refused
    plain, other = started("crates")
    with Hosted(plain, other) as h:
        (refused,) = h.calls("t-bot-marked", [("surface.whoami", {})])
    assert refused.is_error and refused.structured["kind"] == UNBOUND


def test_R5_hosted_an_ill_typed_call_or_a_missing_attachment_reaches_the_layer():
    s, instance = started("crates")
    with Hosted(s, instance) as h:
        typed, unmet = h.calls(
            "t-ana",
            [
                ("act.pack", {"mode": 5, "params": "x"}),
                ("act.excuse", {"mode": "land", "params": {}}),
            ],
        )
    assert typed.is_error and typed.structured["kind"] == BAD_ARGUMENTS, typed.text
    assert unmet.is_error and unmet.structured["kind"] == "declaration-unmet", unmet.text


def test_R3_every_write_through_the_hosted_path_goes_through_the_step(monkeypatch):
    callers = []
    original = MemoryView.replace

    def replace(view, copy, records, entry):
        callers.append(sys._getframe(1).f_code)
        return original(view, copy, records, entry)

    monkeypatch.setattr(MemoryView, "replace", replace)
    s, instance = started("crates")
    callers.clear()
    with Hosted(s, instance) as h:
        for token, claim in (("t-ana", ANA), ("t-bot", BOT)):
            calls = [
                (f"act.{action}", _arguments(mode, attachments, params, None))
                for who, action, mode, attachments, params, trial in REQUESTS["crates"]
                if trial is None and who == claim
            ]
            h.calls(token, calls)
    assert callers and set(callers) <= ALLOWED, callers


def test_R18_the_hosted_form_runs_on_the_memory_store_in_a_disposable_local_service():
    s, instance = started("crates")
    with Hosted(s, instance) as h:
        (st,) = h.calls("t-ana", [("surface.state", {})])
        remote = sdk.client(h.url, "t-ana")  # the command line's blocking client, with a token
        assert remote.call("surface.state", {}) == st.structured
        assert [o["name"] for o in remote.operations()] == [o["name"] for o in h.listed("t-ana")]
    assert st.structured["value"]["version"] == ops.state(s.session(ANA, instance)).version


def test_R18_the_hosted_form_runs_on_the_git_store(tmp_path):
    """The same hosted calls over the git store: each outcome equals the library call on a twin surface over
    the memory store, and the service's state is the twin's."""
    from byoo_surface.stores.git import GitStore
    from surface_kit import bindings_for

    instance = "crates-1"
    s = surface(
        kind_installed("crates"),
        bindings=bindings_for("crates", instance),
        store=GitStore(tmp_path / "service"),
    )
    begun = ops.start(s.session(ANA, instance), "crates", "the first state", SEED["crates"])
    assert type(begun).__name__ == "Admitted", begun
    twin, _ = started("crates", instance)
    params = {"name": "c3", "crate": crate()}
    with Hosted(s, instance) as h:
        (landed, st) = h.calls(
            "t-bo", [("act.pack", {"mode": "land", "params": params}), ("surface.state", {})]
        )
        remote = sdk.client(h.url, "t-ana")
        assert remote.call("surface.state", {}) == st.structured
    expected = tools.result(ops.act(twin.session(BO, instance), "pack", "land", params=params))
    assert not landed.is_error, landed.structured
    assert _versionless(landed.structured) == _versionless(expected.structured)
    assert st.structured["value"]["records"] == ops.state(twin.session(ANA, instance)).records
    assert st.structured["value"]["version"] == ops.state(s.session(ANA, instance)).version


def _versionless(structured: dict) -> dict:
    """A result's value with its version id left out: two stores give the same state other version ids."""
    return {k: v for k, v in structured["value"].items() if k != "version"}


# ---- local: stdio, the actor from the environment ---------------------------------------------------


def stdio_surface():
    """The operator's surface for the stdio test: crates started, two local identities bound."""
    s = surface(
        kind_installed("crates"),
        bindings=[
            Binding("local-1", LOCAL, "ana", "Ana", "keeper"),
            Binding("local-1", LOCAL, "bot", "Bot", "robot"),
        ],
    )
    ops.start(
        s.session(Claim(LOCAL, "ana"), "local-1"), "crates", "the first state", SEED["crates"]
    )
    return s


def _stdio(actor: str | None, calls):
    env = {k: v for k, v in os.environ.items() if k != ACTOR_VARIABLE}
    env["PYTHONPATH"] = os.pathsep.join(
        [str(ROOT / "tests" / "surface"), env.get("PYTHONPATH", "")]
    )
    if actor:
        env[ACTOR_VARIABLE] = actor
    args = ["-m", "byoo_surface.mcp", "--surface", "test_mcp_paths:stdio_surface"]
    args += ["--instance", "local-1"]

    async def go():
        async with sdk.stdio_client(sys.executable, args, env=env, cwd=str(ROOT)) as client:
            return await client.list_tools(), [await client.call_tool(n, a) for n, a in calls]

    return anyio.run(go)


def test_R11_F14_locally_over_stdio_the_actor_comes_from_the_environment():
    listed, (who, refused) = _stdio(
        "bot",
        [("surface.whoami", {}), ("act.unpack", {"mode": "land", "params": {"record": "c1"}})],
    )
    assert tools.specs(listed) == catalogue.catalogue(kind_installed("crates").pairing)
    assert who.structured["value"]["actor"] == "Bot" and who.structured["value"]["role"] == "robot"
    assert refused.is_error and refused.structured["outcome"] == "refused"
    _, (none,) = _stdio(None, [("surface.whoami", {})])
    assert none.is_error and none.structured["kind"] == UNBOUND


def test_R11_the_local_form_binds_the_named_actor_and_none_without_one():
    s = stdio_surface()
    (got,) = mcp(local(s, "local-1", None, "ana"), [("surface.whoami", {})])
    assert got.structured["value"]["role"] == "keeper"
    (none,) = mcp(local(s, "local-1", None, None), [("surface.whoami", {})])
    assert none.structured["kind"] == UNBOUND


def test_R11_an_actor_argument_never_overrides_the_local_actor():
    s = stdio_surface()
    before = ops.state(s.session(Claim(LOCAL, "ana"), "local-1"))
    (got,) = mcp(
        local(s, "local-1", None, "bot"),
        [("act.unpack", {"mode": "land", "params": {"record": "c1"}, "actor": "ana"})],
    )
    assert got.is_error and got.structured["kind"] == BAD_ARGUMENTS
    assert ops.state(s.session(Claim(LOCAL, "ana"), "local-1")) == before


def test_R11_the_local_actor_is_the_flag_then_the_environment():
    assert local_actor("ana", {ACTOR_VARIABLE: "bot"}) == "ana"
    assert local_actor(None, {ACTOR_VARIABLE: "bot"}) == "bot"
    assert local_actor(None, {}) is None
    assert local_actor("", {ACTOR_VARIABLE: ""}) is None


def test_F14_every_entry_point_binds_the_local_host_by_default():
    import inspect

    from byoo_surface.mcp import __main__ as entry

    got = entry.parser().parse_args(["--surface", "m:a", "--instance", "i", "--http"])
    assert got.host == "127.0.0.1"
    for f in (sdk.background_http, sdk.free_port):
        assert inspect.signature(f).parameters["host"].default == "127.0.0.1"
