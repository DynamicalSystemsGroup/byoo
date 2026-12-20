"""WP31-R6: the server asks the person about a stage move with `ctx.elicit`, bound to the call; nothing is written
on a decline, a cancel, a timeout or a client that declared no form; the form never asks for a secret."""

import asyncio
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock

from mcp import types
from mcp.server.fastmcp import Context
from mcp.shared.context import RequestContext
from mcp.shared.memory import create_connected_server_and_client_session as connected
from test_stage_common import call_one, valid, vault

from scat_tools.mcp_server import stage
from scat_tools.mcp_server.server import build

ACCEPT = types.ElicitResult(action="accept", content={"confirm": True, "name": "Dana Quill"})


def _state(root) -> bytes | None:
    f = root / "lifecycle.toml"
    return f.read_bytes() if f.exists() else None


def _session(form: bool | str = True) -> SimpleNamespace:
    """A stand-in for the server's session: the capability the client declared, and `elicit_form` recorded."""
    if form is True:
        caps = types.ElicitationCapability(form=types.FormElicitationCapability())
    elif form == "url":
        caps = types.ElicitationCapability(url=types.UrlElicitationCapability())
    elif form == "empty":
        caps = types.ElicitationCapability()
    else:
        caps = None
    params = SimpleNamespace(capabilities=SimpleNamespace(elicitation=caps))
    return SimpleNamespace(client_params=params, elicit_form=AsyncMock(return_value=ACCEPT))


def _ctx(session) -> Context:
    """A real `Context`, so `ctx.elicit` is the SDK's own, over a recorded session."""
    rc = RequestContext(
        request_id="req-7",
        meta=None,
        session=session,
        lifespan_context=None,
    )
    return Context(request_context=rc, fastmcp=None)


def _ask(root, ctx, to="synthesise", by=None, wait=stage.WAIT):
    return asyncio.run(stage.set_stage_asking(ctx, root, to, by, wait))


def _code_vault(tmp_path):
    return vault(tmp_path / "v", stage="code")


def test_the_request_is_sent_on_the_calls_own_request(tmp_path):
    root = _code_vault(tmp_path)
    session = _session()
    result = _ask(root, _ctx(session))
    assert result.ok and result.to_dict()["stage"] == "synthesise"
    assert result.to_dict()["set_by"] == "Dana Quill"
    (call,) = session.elicit_form.await_args_list
    assert call.kwargs["related_request_id"] == "req-7"
    assert (
        "code to synthesise" in call.kwargs["message"]
        or "from code to synthesise" in call.kwargs["message"]
    )


def test_the_form_has_a_yes_and_a_name_and_asks_for_no_secret(tmp_path):
    root = _code_vault(tmp_path)
    session = _session()
    _ask(root, _ctx(session))
    schema = session.elicit_form.await_args.kwargs["requestedSchema"]
    assert set(schema["properties"]) == {"confirm", "name"}
    words = json.dumps(schema).lower()
    for secret in ("password", "token", "key", "secret"):
        assert secret not in words


def test_a_decline_a_cancel_and_a_no_write_nothing(tmp_path):
    for answer in (
        types.ElicitResult(action="decline"),
        types.ElicitResult(action="cancel"),
        types.ElicitResult(action="accept", content={"confirm": False, "name": "Dana"}),
    ):
        root = _code_vault(tmp_path / answer.action / str(answer.content))
        before = _state(root)
        session = _session()
        session.elicit_form = AsyncMock(return_value=answer)
        result = _ask(root, _ctx(session), by="Dana")
        doc = result.to_dict()
        assert not result.ok and valid(doc) and "nothing was written" in doc["refused"][0]["why"]
        assert _state(root) == before
        assert len(session.elicit_form.await_args_list) == 1


def test_a_wait_that_ends_writes_nothing(tmp_path):
    root = _code_vault(tmp_path)
    before = _state(root)
    session = _session()

    async def never(**_):
        await asyncio.sleep(30)

    session.elicit_form = never
    result = _ask(root, _ctx(session), wait=0.05)
    assert (
        not result.ok
        and "did not answer within 0.05 seconds" in result.to_dict()["refused"][0]["why"]
    )
    assert _state(root) == before


def test_a_client_that_cannot_take_the_question_writes_nothing(tmp_path):
    root = _code_vault(tmp_path)
    before = _state(root)
    session = _session()
    session.elicit_form = AsyncMock(side_effect=RuntimeError("no stream"))
    result = _ask(root, _ctx(session), by="Dana")
    assert not result.ok and _state(root) == before


def test_the_wait_is_ninety_seconds():
    assert stage.WAIT == 90.0


def test_an_absent_capability_gives_todays_clarification_and_writes_nothing(tmp_path):
    for form in (False, "url"):
        root = _code_vault(tmp_path / str(form))
        before = _state(root)
        session = _session(form)
        result = _ask(
            root, _ctx(session)
        )  # no name given: today's refusal, the person says it in chat
        doc = result.to_dict()
        assert not result.ok and valid(doc) and "`by` is needed" in doc["refused"][0]["why"]
        assert _state(root) == before
        assert not session.elicit_form.await_args_list


def test_an_empty_declaration_counts_as_a_form(tmp_path):
    root = _code_vault(tmp_path)
    session = _session("empty")
    assert _ask(root, _ctx(session)).ok
    assert len(session.elicit_form.await_args_list) == 1


def test_no_form_is_sent_for_a_move_that_cannot_be_made(tmp_path):
    root = _code_vault(tmp_path)
    before = _state(root)
    session = _session()
    for to in ("code", "report", "nowhere"):
        result = _ask(root, _ctx(session), to=to)
        assert not result.ok
    assert not session.elicit_form.await_args_list
    assert _state(root) == before


def test_the_name_the_person_typed_signs_the_move_not_the_assistants(tmp_path):
    root = _code_vault(tmp_path)
    session = _session()
    result = _ask(root, _ctx(session), by="The Assistant")
    assert result.to_dict()["set_by"] == "Dana Quill"
    assert 'set_by = "Dana Quill"' in (root / "lifecycle.toml").read_text("utf-8")


# ---- through a real session: the SDK's own client answers the question


def _through(root, callback, args):
    async def go():
        async with connected(build(root)._mcp_server, elicitation_callback=callback) as s:
            res = await s.call_tool("set_stage", args)
            assert not res.isError, res.content
            return json.loads(res.content[0].text)

    return asyncio.run(go())


def test_through_a_session_the_accept_moves_and_the_decline_does_not(tmp_path):
    asked = []

    async def accept(context, params):
        asked.append(params.message)
        return ACCEPT

    async def decline(context, params):
        return types.ElicitResult(action="decline")

    root = _code_vault(tmp_path / "a")
    doc = _through(root, accept, {"to": "synthesise"})
    assert doc["moved"] is True and doc["set_by"] == "Dana Quill" and len(asked) == 1
    assert call_one(root, "which_stage")["stage"] == "synthesise"
    root = _code_vault(tmp_path / "d")
    before = _state(root)
    doc = _through(root, decline, {"to": "synthesise", "by": "Dana"})
    assert doc["ok"] is False and _state(root) == before


def test_through_a_session_with_no_callback_the_call_is_todays(tmp_path):
    root = _code_vault(tmp_path)
    before = _state(root)
    doc = call_one(root, "set_stage", {"to": "synthesise"})
    assert doc["ok"] is False and _state(root) == before
    assert call_one(root, "set_stage", {"to": "synthesise", "by": "Dana"})["moved"] is True


def test_the_server_is_stateful_and_streams():
    settings = build(".").settings
    assert settings.stateless_http is False and settings.json_response is False
