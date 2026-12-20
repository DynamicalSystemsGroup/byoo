"""The stage layer (contracts/lifecycle.md, section 3): one stage per vault, kept in `lifecycle.toml`.

The server and the command line hold the same strength: `check_call(root, tool)` is the one refusal both give for a
call the stage does not offer, `which_stage_result` and `set_stage_result` are the two stage commands the CLI
prints, and the Python API is not gated. Importing this module needs no `mcp`; only `apply` does.

`apply(mcp, root)` wraps every registered tool so a call is first checked against the vault's stage, names each
tool's and prompt's stages in its description, adds `which_stage` and `set_stage`, adds the guide resources and
sets the server's instructions. The lists of tools, prompts and resources never change with the stage: the stage
is enforced by refusal, as a normal result (never `isError`). The stage is the file, read afresh on every call;
`set_stage` is the only writer of it. A detect predicate only advises: a person's `set_stage(to, by)` makes every move.
"""

import json
import os
import tempfile
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

from byoo.process import MoveCause, Moved, Refusal, StageEngine

from scat_tools import guides
from scat_tools.contract import SCHEMA_VERSION
from scat_tools.mcp_server import detects, prompts
from scat_tools.ops.result import Result, refused, stamp
from scat_tools.process import instance as process_instance
from scat_tools.process.port import LifecyclePort
from scat_tools.process.readers import REGISTRY
from scat_tools.vault import read_mode

if TYPE_CHECKING:
    from mcp.server.fastmcp import FastMCP
    from mcp.types import CallToolResult

FILE = "lifecycle.toml"
UNKNOWN = process_instance.UNKNOWN
STAGE_TOOLS = ("which_stage", "set_stage")
# The reading tools change nothing, so every stage offers them, and so does a vault with no stage recorded.
READING = (
    "overview",
    "find",
    "item",
    "narrative",
    "statements",
    "plot",
    "follow",
    "report_section",
)
_OWN = (
    "The CLI tools own conformance, the human user owns interpretation, the AI assistant decides nothing "
    f"({prompts.CITE}). "
)


@dataclass(frozen=True)
class State:
    """What `lifecycle.toml` says. `stage` is None when unknown; `problem` says why when the file was no help."""

    stage: str | None = None
    set_by: str | None = None
    problem: str | None = None  # why the stage is unknown, when there is a file


def read_state(root: Path) -> State:
    """The state in `<root>/lifecycle.toml`: unknown for no file, no `stage`, an unknown stage name or a bad file."""
    path = Path(root) / FILE
    if not path.exists():
        return State()
    try:
        data = tomllib.loads(path.read_bytes().decode("utf-8"))
    except (tomllib.TOMLDecodeError, UnicodeDecodeError) as e:
        return State(problem=f"`{FILE}` is not valid TOML ({e})")
    except OSError as e:
        return State(problem=f"`{FILE}` could not be read ({e})")

    def text(key: str) -> str | None:
        v = data.get(key)
        return v if isinstance(v, str) else None

    names = ", ".join(guides.STAGES)
    if "stage" not in data:
        return State(problem=f"`{FILE}` has no `stage`")
    stage = data["stage"]
    if not isinstance(stage, str) or stage not in guides.STAGES:
        return State(problem=f"`{FILE}` names the stage {stage!r}, which is not one of {names}")
    return State(stage, text("set_by"))


def _q(s: str) -> str:
    """A TOML basic string."""
    return json.dumps(s, ensure_ascii=False).replace("\x7f", "\\u007f")


def write_state(root: Path, stage: str | None, set_by: str | None) -> None:
    """Write `lifecycle.toml` atomically: a temp file in the same folder, then a replace."""
    lines = []
    if stage is not None:
        lines.append(f"stage = {_q(stage)}")
        if set_by is not None:
            lines.append(f"set_by = {_q(set_by)}")
    body = "\n".join(lines).strip("\n") + "\n"
    fd, tmp = tempfile.mkstemp(dir=root, prefix=".lifecycle-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, Path(root) / FILE)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ---- the instance, read per call (it is cached and copied by `guides`)


def _stages_of(inst: dict, tool: str) -> list[str]:
    return [n for n, s in inst["stages"].items() if tool in s["tools"]]


def _stages_phrase(names: list[str], inst: dict) -> str:
    if not names:
        return "none"
    return "all" if len(names) == len(inst["stages"]) else ", ".join(names)


def _transitions_out(inst: dict, stage: str) -> list[dict]:
    return [t for t in inst["transitions"] if t["from"] == stage]


def _exit_line(t: dict) -> str:
    to = "any stage" if t["to"] == "any" else t["to"]
    return f"{t['id']} to {to} ({t['decides']} decides: {t['trigger']})"


def _exits_text(inst: dict, stage: str) -> str:
    out = _transitions_out(inst, stage)
    return "; ".join(_exit_line(t) for t in out) if out else "none"


def _stage_lines(inst: dict) -> str:
    return "\n".join(f"  {n}: {s['work']}" for n, s in inst["stages"].items())


def _exit_doc(t: dict, root: Path) -> dict:
    p = t["predicate"]
    if p["kind"] == "detect":
        holds, detail = detects.evaluate(p["check"], root)
        predicate = {"kind": "detect", "check": p["check"], "holds": holds, "detail": detail}
    else:
        predicate = {"kind": "person", "says": p["says"]}
    return {
        "id": t["id"],
        "to": t["to"],
        "dir": t["dir"],
        "trigger": t["trigger"],
        "decides": t["decides"],
        "predicate": predicate,
    }


# ---- refusals (normal results: kind operation, ok false, nothing written)

_CLI = "On the command line, `scat set-stage --to <stage> --by <name>` does the same."


def _refusal(root: Path, operation: str, subject: str, why: str, fix: str) -> Result:
    return stamp(refused(operation.replace("_", "-"), subject, why, fix), root)


def _unknown_refusal(root: Path, tool: str, inst: dict, state: State) -> Result:
    reason = f" ({state.problem})" if state.problem else ""
    return _refusal(
        root,
        tool,
        f"tool `{tool}`",
        f"the project's stage is not recorded{reason}, so `{tool}` did not run and nothing was changed",
        "the person decides which stage the project is in; ask them, one of:\n"
        + _stage_lines(inst)
        + "\nthen, after the person says so, call `set_stage(to, by)` with the stage and the name the person gives. "
        + _CLI,
    )


def _out_of_stage_refusal(root: Path, tool: str, inst: dict, stage: str) -> Result:
    offered = _stages_of(inst, tool)
    where = ", ".join(offered) if offered else "no stage"
    return _refusal(
        root,
        tool,
        f"tool `{tool}`",
        f"`{tool}` is not offered in the {stage} stage, so it did not run and nothing was changed",
        f"`{tool}` is offered in: {where}. A move is the person's say-so; from {stage} the exits are: "
        f"{_exits_text(inst, stage)}. Ask the person, then call `set_stage(to, by)` after they say so. {_CLI}",
    )


class StageDoc:
    """A stage document (which-stage, a made move) as the command line prints it: `str()` is its text."""

    def __init__(self, doc: dict):
        self.doc = doc
        self.ok = bool(doc.get("ok", True))
        self.mode = doc.get("mode")

    def to_dict(self) -> dict:
        return self.doc

    def __str__(self) -> str:
        return self.doc["text"]

    __repr__ = __str__


def _as_result(doc: dict) -> "CallToolResult":
    import pydantic_core
    from mcp.types import CallToolResult, TextContent

    text = pydantic_core.to_json(doc, fallback=str, indent=2).decode()
    return CallToolResult(content=[TextContent(type="text", text=text)], structuredContent=doc)


def refusal_for(root: Path, tool: str) -> Result | None:
    """The refusal for a call to `tool` in the vault's stage now, or None when it may run. Both paths give it."""
    if tool in READING:
        return None
    inst = guides.instance()
    state = read_state(root)
    if state.stage is None:
        return _unknown_refusal(root, tool, inst, state)
    if tool not in inst["stages"][state.stage]["tools"]:
        return _out_of_stage_refusal(root, tool, inst, state.stage)
    return None


def check_call(root: Path, tool: str) -> dict | None:
    """`refusal_for` as the document the server returns."""
    result = refusal_for(root, tool)
    return None if result is None else result.to_dict()


def _guarded(root: Path, tool: str, inner):
    def run(**kwargs):
        doc = check_call(root, tool)
        return _as_result(doc) if doc is not None else inner(**kwargs)

    return run


# ---- the stage tools


def _base(root: Path, operation: str) -> dict:
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "stage",
        "operation": operation,
        "ok": True,
        "mode": read_mode(root),
    }


def which_stage_doc(root: Path) -> dict:
    inst = guides.instance()
    state = read_state(root)
    doc = _base(root, "which-stage")
    if state.stage is None:
        names = ", ".join(inst["stages"])
        text = (
            f"The project's stage is not recorded; the person decides it (one of {names}).\n"
            + _stage_lines(inst)
        )
        if state.problem:
            text += f"\nWhy: {state.problem}."
        text += "\nAfter the person says which, call `set_stage(to, by)`. " + _CLI
        doc |= {
            "stage": UNKNOWN,
            "set_by": None,
            "work": "No stage is recorded; a person names one.",
            "required_inputs": [],
            "tools": list(inst["stage_tools"]),
            "prompts": [],
            "stages": [{"name": n, "work": s["work"]} for n, s in inst["stages"].items()],
            "exits": [_exit_doc(t, root) for t in _transitions_out(inst, UNKNOWN)],
            "text": text,
            "guide": "scat://guide/index",
        }
        if state.problem:
            doc["problem"] = state.problem
        return doc
    spec = inst["stages"][state.stage]
    exits = [_exit_doc(t, root) for t in _transitions_out(inst, state.stage)]
    lines = [f"Stage: {state.stage}. {spec['work']}"]
    if state.set_by:
        lines.append(f"Set by {state.set_by}.")
    lines.append("Tools: " + ", ".join(spec["tools"] + list(inst["stage_tools"])) + ".")
    for e in exits:
        p = e["predicate"]
        how = (
            f"detect, {'holds' if p['holds'] else 'does not hold'} now ({p['detail']})"
            if p["kind"] == "detect"
            else f"person: {p['says']}"
        )
        lines.append(
            f"Exit {e['id']} to {e['to']} ({e['decides']} decides): {e['trigger']}; {how}."
        )
    doc |= {
        "stage": state.stage,
        "set_by": state.set_by,
        "work": spec["work"],
        "required_inputs": list(spec["required_inputs"]),
        "tools": list(spec["tools"]),
        "prompts": list(spec["prompts"]),
        "exits": exits,
        "text": "\n".join(lines),
        "guide": f"scat://guide/{state.stage}",
    }
    return doc


def _engine(root: Path, inst: dict, by: str | None = None) -> StageEngine:
    """The base's stage engine over this vault: the stage file behind the port, SCAT's stages, readers."""
    port = LifecyclePort(root, lambda r: read_state(r), lambda r, st, b: write_state(r, st, b), by)
    return StageEngine(process_instance.build(inst), port, REGISTRY)


def _plan_move(
    root: Path, to: str, by: str | None = None
) -> Result | tuple[dict, str, dict, StageEngine]:
    """A move before it is made: the refusal when it cannot be made, else the instance, the stage it leaves,
    its transition and the engine that makes it."""
    inst = guides.instance()
    names = ", ".join(inst["stages"])
    engine = _engine(root, inst, by)
    planned = engine.plan_move(to)
    frm = engine.current()
    if isinstance(planned, Refusal):
        if planned.cause is MoveCause.NOT_A_STAGE:
            return _refusal(
                root,
                "set_stage",
                f"stage {to!r}",
                f"{to!r} is not a stage; the stages are {names}",
                f"call `set_stage` with one of {names}, once the person has said which",
            )
        if planned.cause is MoveCause.ALREADY_THERE:
            return _refusal(
                root,
                "set_stage",
                f"stage `{to}`",
                f"the project is already in the {to} stage",
                f"from {frm} the exits are: {_exits_text(inst, frm)}",
            )
        return _refusal(
            root,
            "set_stage",
            f"move {frm} to {to}",
            f"no transition from {frm} to {to} is listed, so nothing moved",
            f"from {frm} the exits are: {_exits_text(inst, frm)}",
        )
    t = next(x for x in inst["transitions"] if x["id"] == planned.transition.id)
    return inst, frm, t, engine


def set_stage_result(root: Path, to: str, by: str | None) -> Result | StageDoc:
    """A move, as the command line prints it: a refusal (nothing written) or the stage document."""
    planned = _plan_move(root, to)
    if isinstance(planned, Result):
        return planned
    inst, frm, t, _ = planned
    by = (by or "").strip()
    if not by:
        return _refusal(
            root,
            "set_stage",
            f"move {frm} to {to}",
            "`by` is needed: a move is signed with the name of the person who said so, and none was given, "
            "so nothing moved and nothing was written",
            f"the person says the move and gives the name to sign with; then call `set_stage(to={to!r}, by)` "
            "with that name",
        )
    engine = _engine(root, inst, by)
    advisory = []
    p = t["predicate"]
    try:
        moved = engine.move(to, subject=Path(root))
    except OSError as e:
        return _refusal(
            root,
            "set_stage",
            f"`{FILE}`",
            f"could not write: {e}",
            "check the folder's permissions",
        )
    assert isinstance(
        moved, Moved
    )  # SCAT enforces no decider: only a refusal of the plan stops a move
    if p["kind"] == "detect" and moved.advice is not None and not moved.advice.holds:
        advisory.append(
            f'{t["id"]}: "{p["check"]}" does not hold now ({moved.advice.detail}); the move was made anyway, '
            "because a detect predicate only advises"
        )
    exits = [_exit_doc(x, root) for x in _transitions_out(inst, to)]
    text = f"Moved from {frm} to {to} ({t['id']}, {t['decides']} decides), set by {by}."
    if advisory:
        text += " " + " ".join(advisory) + "."
    return StageDoc(
        _base(root, "set-stage")
        | {
            "stage": to,
            "set_by": by,
            "moved": True,
            "from": frm,
            "to": to,
            "transition": t["id"],
            "decides": t["decides"],
            "advisory": advisory,
            "exits": exits,
            "text": text,
            "guide": f"scat://guide/{to}",
        }
    )


def set_stage_doc(root: Path, to: str, by: str | None) -> dict:
    """`set_stage_result` as the document the server returns."""
    return set_stage_result(root, to, by).to_dict()


def which_stage_result(root: Path) -> StageDoc:
    """`which_stage_doc` as the command line prints it."""
    return StageDoc(which_stage_doc(root))


# ---- asking the person (RS7): the question is bound to the call, the wait is bounded, nothing is written otherwise

WAIT = 90.0  # seconds; under the 240-second limit one client documents for a tool call
_NO_FORM = "this client shows the person no question"


def _can_ask(session) -> bool:
    """Whether the client declared a form elicitation. A URL-only declaration is not a form."""
    params = getattr(session, "client_params", None)
    caps = getattr(getattr(params, "capabilities", None), "elicitation", None)
    return caps is not None and not (caps.url is not None and caps.form is None)


def _not_asked(root: Path, to: str, frm: str, why: str) -> Result:
    """The clarification result: nothing was written; the person's word comes in chat, and the move is theirs."""
    return _refusal(
        root,
        "set_stage",
        f"move {frm} to {to}",
        f"{why}, so nothing moved and nothing was written",
        f"ask the person in chat whether to move the project to {to}; the move is the person's, and the "
        f"command line does the same: `scat set-stage --to {to} --by <name>`. If they said no, or did not "
        "answer, do not call `set_stage` again for this move unless they ask you to",
    )


async def set_stage_asking(
    ctx, root: Path, to: str, by: str | None, wait: float = WAIT
) -> Result | StageDoc:
    """A move the server asks the person about, with `ctx.elicit` bound to this call.

    No form is sent for a move that cannot be made. If the client declared no form, the call is today's:
    `by` is the name the person gave in chat, and without it the move is refused. If a form was sent and the person
    declines or cancels, the wait ends, or the answer is no use, the move is refused and nothing is written.
    The form asks for a yes and the person's own name, never a secret.
    """
    import asyncio

    from pydantic import BaseModel, Field

    planned = _plan_move(root, to)
    if isinstance(planned, Result):
        return planned
    _inst, frm, t, _ = planned
    if not _can_ask(getattr(ctx, "session", None)):
        return set_stage_result(root, to, by)

    class Move(BaseModel):
        confirm: bool = Field(title="Move the project", description=f"Yes: move {frm} to {to}")
        name: str = Field(title="Your name", description="The name to sign the move with")

    message = (
        f"The assistant asks to move the project from {frm} to {to} ({t['id']}, {t['decides']} decides: "
        f"{t['trigger']}). Only you can say yes. The name you give signs the move in `{FILE}`."
    )
    try:
        answer = await asyncio.wait_for(ctx.elicit(message, Move), timeout=wait)
    except TimeoutError:
        return _not_asked(root, to, frm, f"the person did not answer within {wait:g} seconds")
    except Exception as e:  # noqa: BLE001 - a client that cannot take the question, or sends a bad answer
        return _not_asked(root, to, frm, f"the question could not be put to the person ({e})")
    if getattr(answer, "action", None) != "accept":
        said = "declined" if getattr(answer, "action", None) == "decline" else "cancelled"
        return _not_asked(root, to, frm, f"the person {said} the move")
    data = answer.data
    if not data.confirm:
        return _not_asked(root, to, frm, "the person answered no")
    return set_stage_result(root, to, data.name.strip() or by)


# ---- the hook

_SIGNATURE = (
    "`by` is a signature slot: the name the person gave, written by the assistant. It is not proof of "
    "consent, so call this only after the person says so."
)


def apply(mcp: "FastMCP", root: Path) -> None:
    """Add the stage layer to the server `mcp` of the vault `root`."""
    from mcp.server.fastmcp import Context

    root = Path(root)
    inst = guides.instance()
    tools = mcp._tool_manager._tools
    for name, tool in list(tools.items()):
        tool.fn = _guarded(root, name, tool.fn)
        offered = "all" if name in READING else _stages_phrase(_stages_of(inst, name), inst)
        tool.description = f"{tool.description.rstrip()} Stages: {offered}."
    for name, prompt in mcp._prompt_manager._prompts.items():
        offered = _stages_phrase(
            [n for n, s in inst["stages"].items() if name in s["prompts"]], inst
        )
        prompt.description = f"{(prompt.description or '').rstrip()} Stages: {offered}."

    @mcp.tool(
        name="which_stage",
        description=(
            _OWN
            + "Say the project's stage (or unknown), who set it, the stage's work, tools and exits; for "
            "each exit its predicate, and for a detect predicate whether it holds now. Writes nothing. Works in "
            "every stage. Returns the stage document. Stages: all."
        ),
    )
    def which_stage() -> dict[str, Any]:
        return which_stage_doc(root)

    @mcp.tool(
        name="set_stage",
        description=(
            _OWN
            + "Move the project to stage `to`, only a move the stage's exits list. Where the client can show a "
            "question, the server asks the person (a yes and their name, 90 seconds at most) and writes "
            "`lifecycle.toml` only on a yes, signed with the name they type; a no, a cancel or no answer "
            "refuses the move and writes nothing, and you do not call again for it. Where the client cannot "
            "show a question, `by` is required (the name the person gave you in chat): without it the call is "
            "refused and nothing is written. A detect predicate that does not hold is reported and does not block. "
            + _SIGNATURE
            + " Returns the stage document. Stages: all."
        ),
    )
    async def set_stage(
        to: str, by: str | None = None, ctx: Context | None = None
    ) -> dict[str, Any]:
        return (await set_stage_asking(ctx, root, to, by)).to_dict()

    def _guide_resource(name: str) -> None:
        @mcp.resource(
            f"scat://guide/{name}",
            name=f"guide-{name}",
            description=f"The guide of the {name} stage."
            if name != "index"
            else "The index of the stages.",
            mime_type="text/markdown",
        )
        def guide() -> str:
            return guides.guide_text(name)

    for name in ("index", *guides.STAGES):
        _guide_resource(name)
    mcp._mcp_server.instructions = guides.guide_text("index")


__all__ = [
    "StageDoc",
    "apply",
    "check_call",
    "read_state",
    "refusal_for",
    "set_stage_asking",
    "set_stage_result",
    "which_stage_result",
    "write_state",
]
