"""R-5 and R-11, the command line's half: one identity in one role, the same outcome on every path.

For a request set per pairing (SCAT, ANT and the synthetic `crates`), each request is made under one local
identity in one role three ways, each on its own copy of the same started instance: through the command line
(`main(argv)` in-process), through the layer's library call (`operations.call`), and through the base's step
called directly on the same state. The printed JSON equals the library call's encoded outcome whole, and
against the base: landed with the same landing, or refused with the same kind, found, where, required, cause
and detail. A required attachment left out comes back as the base's `declaration-unmet` refusal, never as a
usage error of the parser.

Identity (T, locally): the actor comes from `--actor`, then `BYOO_ACTOR`; the role only from the operator's
binding file, through the layer. Two persons and one agent are each bound to their own role; a call with no
identity, or claiming one with no binding, is refused by the layer; there is no option to name a role; a
machine role attempting a person's act is refused by the base, unsoftened.

Exit statuses: 0 for a result (landed, tried, read), 3 for a refusal, 4 for a surface error, 2 for usage.
Every write the command line makes goes through the layer's dispatcher. Remote mode is exercised with a fake
client injected through the remote interface; the `--store` option is exercised with a fake store opener.
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import traceback

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.cli import remote
from byoo_surface.layer import catalogue
from byoo_surface.layer import operations as ops
from byoo_surface.layer.identity import LOCAL, Binding, Claim
from byoo_surface.layer.memory import MemoryStore, MemoryView
from byoo_surface.layer.refusals import (
    BAD_ARGUMENTS,
    NO_INSTANCE,
    NO_OPERATION,
    NOT_INSTALLED,
    RAISED,
    UNBOUND,
    SurfaceError,
    data,
    encode,
    refusal_fields,
)
from surface_kit import (
    PACKAGE,
    ROLES,
    ROOT,
    SEED,
    crate,
    direct_step,
    kind_installed,
    surface,
)

from byoo.process import Refusal, RefusalKind
from byoo.step import Landing, Step, TrialCopy

KINDS = ("crates", "scat", "ant")
SUBJECTS = ("ana", "bo", "bot")
FOB = "https://w3id.org/ant/cases/hotel-keys/actant/fob"
REFUSED, ERROR, USAGE, OK = 3, 4, 2, 0


def __getattr__(name: str):
    """`test_cli_paths:SCAT`, `test_cli_paths:ANT`: installed pairings an operator reference can name."""
    if name in ("SCAT", "ANT", "CRATES"):
        return kind_installed(name.lower())
    raise AttributeError(name)


# ---- helpers, shared with test_cli_describe ---------------------------------------------------------


def local_bindings(kind: str, instance: str) -> list[Binding]:
    """Two persons and one agent bound locally (issuer `local`) on `instance`, in `kind`'s roles."""
    return [
        Binding(instance, LOCAL, subject, actor=subject.capitalize(), role=role)
        for subject, role in zip(SUBJECTS, ROLES[kind], strict=True)
    ]


def local_started(kind: str, instance: str | None = None, store=None):
    """A surface with `kind` installed and one instance started from its seed by `ana`, bound locally."""
    instance = instance or f"{kind}-1"
    s = surface(kind_installed(kind), bindings=local_bindings(kind, instance), store=store)
    got = ops.start(s.session(Claim(LOCAL, "ana"), instance), kind, "the first state", SEED[kind])
    assert type(got).__name__ == "Admitted", got
    return s, instance


def run(s, instance, *argv, actor=None, environ=None, **kw):
    """Run the command line in-process against surface `s`: (exit status, stdout)."""
    out = io.StringIO()
    head = ["--instance", instance] if instance is not None else []
    if actor is not None:
        head += ["--actor", actor]
    status = cli_main.main(
        [*head, *argv],
        environ={} if environ is None else environ,
        build=lambda config, open_store: s,
        out=out,
        **kw,
    )
    return status, out.getvalue()


def run_json(s, instance, *argv, **kw):
    status, text = run(s, instance, *argv, "--json", **kw)
    return status, json.loads(text)


def act_argv(action, attachments, params, mode="land"):
    argv = ["act", action, "--mode", mode]
    if params is not None:
        argv += ["--params", json.dumps(params)]
    for k, v in attachments.items():
        argv += [f"--{k}", v]
    return argv


# ---- the request set --------------------------------------------------------------------------------

ANT_INGEST = {
    "source": "notes",
    "candidates": {
        "https://w3id.org/ant/cases/hotel-keys/actant/desk": {
            "type": "Actant",
            "fields": {
                "label": ["Front desk"],
                "description": ["The desk where a guest leaves the key."],
            },
            "scope": {"case": "hotel-keys"},
        }
    },
    "records": ["https://w3id.org/ant/cases/hotel-keys/actant/desk"],
}

# (pairing, subject, action, attachments, params, expected: None for landed, else the refusal kind)
REQUESTS = [
    ("crates", "ana", "pack", {}, {"name": "c3", "crate": crate()}, None),
    ("crates", "bot", "unpack", {}, {"record": "c1"}, RefusalKind.NOT_PERMITTED),
    ("crates", "ana", "seal", {}, {"record": "c1", "to": "shipped"}, RefusalKind.UNDECLARED_MOVE),
    ("crates", "ana", "seal", {}, {"record": "c1", "to": "molten"}, RefusalKind.UNDECLARED_MOVE),
    ("crates", "ana", "excuse", {}, {}, RefusalKind.DECLARATION_UNMET),
    (
        "crates",
        "ana",
        "load_all",
        {"stamp": "Ana"},
        {"crates": {"c7": crate()}},
        RefusalKind.PLAN_WITHOUT_PERSON,
    ),
    (
        "crates",
        "ana",
        "pack",
        {},
        {"name": "c8", "crate": crate(weight=None)},
        "not-in-state-space",
    ),
    (
        "scat",
        "ana",
        "set_status",
        {"signature": "Ana signs"},
        {"record": "concerns/c1.md", "to": "draft"},
        None,
    ),
    (
        "scat",
        "bot",
        "set_status",
        {"signature": "a machine signs"},
        {"record": "concerns/c1.md", "to": "draft"},
        RefusalKind.MACHINE_DECIDES_PERSON,
    ),
    (
        "scat",
        "ana",
        "record_edge",
        {},
        {"record": "narratives/n2.md", "node": "c1"},
        RefusalKind.NOT_ADMISSIBLE,
    ),
    ("ant", "bot", "edit_record", {}, {"name": FOB, "fields": {"label": ["A brass fob"]}}, None),
    ("ant", "bot", "remove_record", {}, {"name": FOB}, RefusalKind.NOT_PERMITTED),
    ("ant", "ana", "waive", {}, {"record": FOB}, RefusalKind.DECLARATION_UNMET),
    (
        "ant",
        "ana",
        "ingest",
        {"confirmation": "yes"},
        ANT_INGEST,
        RefusalKind.PLAN_WITHOUT_PERSON,
    ),
]


def _id(r):
    return f"{r[0]}-{r[2]}-{r[5].value if isinstance(r[5], RefusalKind) else r[5] or 'landed'}"


def _direct(s, instance, claim, action, attachments, params):
    st = ops.state(s.session(Claim(LOCAL, "ana"), instance))
    request = s.session(claim, instance).request(action, attachments, params)
    installed = s.registry.lookup(s.store.settings(instance)["entry"]).installed
    return direct_step(installed, TrialCopy(st.stage, dict(st.records)), st.version).land(request)


@pytest.mark.parametrize("request_", REQUESTS, ids=[_id(r) for r in REQUESTS])
def test_R5_the_command_line_outcome_equals_the_library_call_and_the_base_s_step(request_):
    kind, subject, action, attachments, params, expected = request_
    claim = Claim(LOCAL, subject)
    by_cli, instance = local_started(kind)
    by_library, _ = local_started(kind)
    by_base, _ = local_started(kind)
    direct = _direct(by_base, instance, claim, action, attachments, params)

    status, printed = run_json(
        by_cli, instance, *act_argv(action, attachments, params), actor=subject
    )
    library = ops.call(
        by_library,
        claim,
        instance,
        f"act.{action}",
        {"mode": "land", "params": params, **attachments},
    )
    assert printed == json.loads(json.dumps(encode(library), default=str))  # whole, on both paths

    if expected is None:
        assert isinstance(direct, Landing), direct
        assert status == OK and printed["outcome"] == "result"
        assert printed["value"]["landing"] == json.loads(json.dumps(data(direct), default=str))
    else:
        assert isinstance(direct, Refusal), direct
        assert status == REFUSED and printed["outcome"] == "refused"
        want = expected.value if isinstance(expected, RefusalKind) else expected
        assert printed["kind"] == want == direct.kind.value
        fields = json.loads(json.dumps(refusal_fields(direct), default=str))
        for name in ("kind", "found", "where", "required", "cause", "detail"):
            assert printed[name] == fields[name], name
        assert ops.state(by_cli.session(claim, instance)) == ops.state(
            by_base.session(claim, instance)
        )  # nothing written by a refusal


@pytest.mark.parametrize(
    "kind, action, params",
    [
        ("crates", "excuse", {}),
        ("ant", "waive", {"record": FOB}),
        ("crates", "load_all", {"crates": {"c4": crate()}}),
    ],
)
def test_R5_a_missing_required_attachment_is_the_base_s_declaration_unmet_not_a_usage_error(
    kind, action, params
):
    s, instance = local_started(kind)
    status, printed = run_json(s, instance, *act_argv(action, {}, params), actor="ana")
    assert status == REFUSED, printed
    if action == "load_all":  # a trial-by-default action: the base names the missing plan first
        tried_status, tried = run_json(
            s, instance, *act_argv(action, {}, params, mode="trial"), actor="ana"
        )
        assert tried_status == OK and tried["value"]["trial"]["pending_attachments"]
        status, printed = run_json(
            s, instance, "act", action, "--mode", "land", f"--trial={tried['value']['handle']}",
            actor="ana",
        )  # fmt: skip
        assert status == REFUSED
    assert printed["kind"] == RefusalKind.DECLARATION_UNMET.value
    claim = Claim(LOCAL, "ana")
    if action != "load_all":
        direct = _direct(s, instance, claim, action, {}, params)
        assert printed["required"] == direct.required and printed["found"] == direct.found


# ---- identity -----------------------------------------------------------------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R11_two_persons_and_one_agent_are_each_bound_to_their_own_role(kind):
    s, instance = local_started(kind)
    for subject, role in zip(SUBJECTS, ROLES[kind], strict=True):
        status, printed = run_json(s, instance, "whoami", actor=subject)
        assert status == OK
        assert printed["value"]["actor"] == subject.capitalize()
        assert printed["value"]["role"] == role
        assert printed["value"]["issuer"] == LOCAL


def test_R11_the_actor_comes_from_the_flag_then_the_environment():
    s, instance = local_started("crates")
    status, printed = run_json(s, instance, "whoami", environ={"BYOO_ACTOR": "bo"})
    assert status == OK and printed["value"]["actor"] == "Bo"
    status, printed = run_json(s, instance, "whoami", actor="ana", environ={"BYOO_ACTOR": "bo"})
    assert printed["value"]["actor"] == "Ana"


def test_R11_a_landing_records_the_bound_actor_and_role_not_what_the_caller_typed():
    s, instance = local_started("crates")
    status, printed = run_json(
        s, instance, *act_argv("pack", {}, {"name": "c3", "crate": crate()}), actor="bo"
    )
    assert status == OK
    entry = printed["value"]["landing"]["entry"]
    assert (entry["actor"], entry["role"]) == ("Bo", "keeper")
    last = ops.trajectory(s.session(Claim(LOCAL, "ana"), instance)).entries[-1]
    assert (last.actor, last.role) == ("Bo", "keeper")


def test_R11_a_call_with_no_identity_is_refused_by_the_layer():
    s, instance = local_started("crates")
    before = ops.state(s.session(Claim(LOCAL, "ana"), instance))
    for argv in (["whoami"], act_argv("pack", {}, {"name": "c3", "crate": crate()})):
        status, printed = run_json(s, instance, *argv)
        assert status == ERROR and printed["kind"] == UNBOUND, printed
        assert printed["found"] == "a call with no identity"
    assert ops.state(s.session(Claim(LOCAL, "ana"), instance)) == before


def test_R11_a_call_claiming_an_identity_with_no_binding_is_refused_by_the_layer():
    s, instance = local_started("crates")
    for argv in (["state"], act_argv("pack", {}, {"name": "c3", "crate": crate()})):
        status, printed = run_json(s, instance, *argv, actor="mallory")
        assert status == ERROR and printed["kind"] == UNBOUND, printed
        assert "mallory" in printed["found"]
    # bound on another instance only: refused here too
    status, printed = run_json(s, "crates-other", "state", actor="ana")
    assert status == ERROR and printed["kind"] == UNBOUND


def test_R11_no_option_names_a_role_or_an_actor_inside_a_command():
    s, instance = local_started("crates")
    status, _ = run(s, instance, "--role", "keeper", "whoami", actor="bot")
    assert status == USAGE
    status, printed = run_json(
        s, instance, "act", "pack", "--mode", "land", "--arguments-json",
        json.dumps({"actor": "Ana", "role": "keeper"}), actor="bot",
    )  # fmt: skip
    # the layer refuses names the operation does not declare
    assert status == ERROR and printed["kind"] == BAD_ARGUMENTS


def test_R11_a_machine_role_attempting_a_person_s_act_is_refused_by_the_base_unsoftened(
    monkeypatch,
):
    s, instance = local_started("crates")
    calls = []
    land = Step.land

    def counted(step, request, trial=None):
        calls.append(request)
        return land(step, request, trial)

    monkeypatch.setattr(Step, "land", counted)
    status, printed = run_json(s, instance, *act_argv("unpack", {}, {"record": "c1"}), actor="bot")
    monkeypatch.setattr(Step, "land", land)
    assert calls and (calls[-1].actor, calls[-1].role) == ("Bot", "robot")  # the step ran
    direct = _direct(s, instance, Claim(LOCAL, "bot"), "unpack", {}, {"record": "c1"})
    assert status == REFUSED and printed["kind"] == RefusalKind.NOT_PERMITTED.value
    assert (printed["found"], printed["where"], printed["required"]) == (
        direct.found,
        direct.where,
        direct.required,
    )


# ---- exit statuses ------------------------------------------------------------------------------------


def test_R5_exit_statuses_say_result_refused_error_or_usage():
    s, instance = local_started("crates")
    assert run(s, instance, "state", "--json", actor="ana")[0] == OK
    assert run(s, instance, "read", "tally", "--json", actor="ana")[0] == OK
    landed = act_argv("pack", {}, {"name": "c3", "crate": crate()})
    assert run(s, instance, *landed, actor="ana")[0] == OK
    tried = act_argv("pack", {}, {"name": "c5", "crate": crate()}, mode="trial")
    assert run(s, instance, *tried, actor="bot")[0] == OK
    assert run(s, instance, *act_argv("unpack", {}, {"record": "c1"}), actor="bot")[0] == REFUSED
    assert run(s, "crates-unknown", "state", actor="ana")[0] == ERROR
    assert run(s, instance, "act", "pack", "--no-such-option", "1", actor="ana")[0] == USAGE
    assert run(s, instance, "act", "pack", "--params", "{not json", actor="ana")[0] == USAGE
    assert run(s, instance, "no-such-command", actor="ana")[0] == USAGE
    assert run(s, instance, "--help")[0] == OK


def test_R5_a_refusal_is_printed_whole_as_json_even_without_the_json_flag():
    s, instance = local_started("crates")
    status, text = run(s, instance, *act_argv("unpack", {}, {"record": "c1"}), actor="bot")
    printed = json.loads(text)
    assert status == REFUSED
    assert {"kind", "found", "where", "required", "cause", "detail"} <= set(printed)
    status, text = run(s, "crates-unknown", "state", actor="ana")
    printed = json.loads(text)
    assert status == ERROR and printed["kind"] == UNBOUND
    assert {"found", "where", "required"} <= set(printed)


def test_R5_a_surface_error_keeps_its_namespace_and_its_parts():
    s = surface(kind_installed("crates"), bindings=local_bindings("crates", "crates-new"))
    status, printed = run_json(s, "crates-new", "state", actor="ana")
    assert status == ERROR and printed["kind"] == NO_INSTANCE
    assert printed["outcome"] == "error" and printed["required"]


# ---- every write goes through the layer ---------------------------------------------------------------


def test_R5_every_write_the_command_line_makes_goes_through_the_layer_s_dispatcher(monkeypatch):
    s, instance = local_started("crates")
    writes = []
    replace = MemoryView.replace

    def spied(view, *args, **kwargs):
        frames = [f.name for f in traceback.extract_stack()]
        writes.append("call" in frames and ("land" in frames or "admit" in frames))
        return replace(view, *args, **kwargs)

    monkeypatch.setattr(MemoryView, "replace", spied)
    called = []
    dispatch = ops.call

    def counted(*args, **kwargs):
        called.append(args[3])
        return dispatch(*args, **kwargs)

    monkeypatch.setattr(ops, "call", counted)
    landed = act_argv("pack", {}, {"name": "c3", "crate": crate()})
    assert run(s, instance, *landed, actor="ana")[0] == OK
    fresh = surface(kind_installed("crates"), bindings=local_bindings("crates", "crates-2"))
    status, _ = run(
        fresh, "crates-2", "start", "--entry", "crates", "--justification", "first", "--seed",
        "two", actor="ana",
    )  # fmt: skip
    assert status == OK
    assert writes == [True, True]
    assert "act.pack" in called and "surface.start" in called


# ---- remote mode, through the interface ---------------------------------------------------------------


class FakeRemote:
    """A remote client over a local surface, signed in as one claim: what a hosted service would answer."""

    def __init__(self, s, claim, instance):
        self.s, self.claim, self.instance = s, claim, instance
        self.sent = []

    def operations(self):
        entry = self.s.store.settings(self.instance)["entry"]
        return json.loads(json.dumps(data(ops.describe(self.s, entry).operations), default=str))

    def call(self, name, arguments):
        self.sent.append((name, dict(arguments)))
        got = ops.call(self.s, self.claim, self.instance, name, arguments)
        return json.loads(json.dumps(encode(got), default=str))


def test_R5_remote_mode_renders_the_service_s_operations_and_sends_each_command():
    local, instance = local_started("crates")
    hosted, _ = local_started("crates")
    fake = FakeRemote(hosted, Claim(LOCAL, "bo"), instance)
    params = {"name": "c3", "crate": crate()}
    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", *act_argv("pack", {}, params), "--json"],
        environ={},
        connect=lambda url: fake,
        out=out,
    )
    assert status == OK
    # no actor and no role sent: the service binds the identity its client signed in with
    assert fake.sent == [("act.pack", {"mode": "land", "params": params})]
    _, by_local = run_json(local, instance, *act_argv("pack", {}, params), actor="bo")
    assert json.loads(out.getvalue()) == by_local
    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", "act", "unpack", "--mode", "land",
         "--params", json.dumps({"record": "c1"})],
        environ={}, connect=lambda url: FakeRemote(hosted, Claim(LOCAL, "bot"), instance), out=out,
    )  # fmt: skip
    assert status == REFUSED and json.loads(out.getvalue())["kind"] == "not-permitted"


def test_R5_without_the_mcp_client_remote_mode_is_a_surface_error_and_local_mode_still_works(
    monkeypatch,
):
    """A build without the MCP adapter, made here by hiding the adapter's package from the import system."""
    monkeypatch.setitem(
        sys.modules, "byoo_surface.mcp", None
    )  # `import byoo_surface.mcp` now fails
    monkeypatch.setitem(sys.modules, "byoo_surface.mcp.sdk", None)
    out = io.StringIO()
    status = cli_main.main(["--service", "https://service.example.test/mcp", "state"], out=out)
    assert status == ERROR and json.loads(out.getvalue())["kind"] == BAD_ARGUMENTS
    assert callable(remote.connect)
    local, instance = local_started("crates")
    status, state = run_json(local, instance, "state", actor="ana")
    assert (
        status == OK
        and state["value"]["records"]
        == ops.state(local.session(Claim(LOCAL, "ana"), instance)).records
    )


def test_R5_remote_mode_against_a_hosted_service_through_the_mcp_client(tmp_path, monkeypatch):
    """The command line's default remote connection (`remote.connect`, the MCP client) against a hosted
    service over real HTTP, signed in by `BYOO_SURFACE_TOKEN`: each outcome equals the local command line's on
    a twin surface under the same identity, and the remote path never opens a store."""
    from byoo_surface.mcp.identity import TOKEN_VARIABLE
    from byoo_surface.stores.git import GitStore
    from test_hosted_git import hosted

    local, instance = local_started("crates")
    params = {"name": "c3", "crate": crate()}

    def never(root):
        raise AssertionError(f"the remote path opened a store at {root}")

    def remote_json(url, *argv):
        out = io.StringIO()
        status = cli_main.main(
            ["--service", url, *argv, "--json"], environ={}, open_store=never, out=out
        )
        return status, json.loads(out.getvalue())

    with hosted("crates", GitStore(tmp_path / "service"), instance) as url:
        monkeypatch.setenv(TOKEN_VARIABLE, "t-ana")
        began = remote_json(url, "start", "--entry", "crates", "--justification", "the first state",
                            "--seed", SEED["crates"])  # fmt: skip
        monkeypatch.setenv(TOKEN_VARIABLE, "t-bo")
        packed = remote_json(url, *act_argv("pack", {}, params))
        monkeypatch.setenv(TOKEN_VARIABLE, "t-bot")
        refused = remote_json(url, "act", "unpack", "--mode", "land", "--params",
                              json.dumps({"record": "c1"}))  # fmt: skip
        state = remote_json(url, "state")
    assert began[0] == OK, began
    by_local = run_json(local, instance, *act_argv("pack", {}, params), actor="bo")
    assert packed[0] == by_local[0] == OK
    for doc in (packed[1], by_local[1]):
        doc["value"].pop("version")  # two stores give the same state other version ids
    assert packed[1] == by_local[1]
    assert refused[0] == REFUSED and refused[1]["kind"] == "not-permitted"
    _, by_local_state = run_json(local, instance, "state", actor="ana")
    assert state[1]["value"]["records"] == by_local_state["value"]["records"]


# ---- the --store interface ----------------------------------------------------------------------------


def test_R5_the_store_option_hands_its_root_to_the_store_opener_across_invocations(tmp_path):
    bindings = tmp_path / "bindings.json"
    bindings.write_text(
        json.dumps(
            {
                "bindings": [
                    {"instance": "crates-9", "subject": s, "actor": s.capitalize(), "role": r}
                    for s, r in zip(SUBJECTS, ROLES["crates"], strict=True)
                ]
            }
        )
    )
    opened, stores = [], {}

    def open_store(root):
        opened.append(root)
        return stores.setdefault(root, MemoryStore())

    head = ["--installed", "surface_kit:CRATES", "--bindings", str(bindings), "--store", "R1"]
    head += [
        "--export",
        str(tmp_path / "products"),
        "--instance",
        "crates-9",
        "--actor",
        "ana",
        "--json",
    ]

    def go(*argv):
        out = io.StringIO()
        return cli_main.main([*head, *argv], environ={}, open_store=open_store, out=out), out

    status, _ = go("start", "--entry", "crates", "--justification", "first", "--seed", "two")
    assert status == OK
    status, out = go("act", "pack", "--mode", "land", "--params", '{"name": "c3", "crate": {}}')
    assert status in (OK, REFUSED)  # a second process, the same instance: the pairing's commands
    status, out = go("state")
    assert status == OK and "c1" in json.loads(out.getvalue())["value"]["records"]
    assert opened == ["R1", "R1", "R1"]


def test_R5_a_store_root_the_default_opener_cannot_open_is_a_surface_error(tmp_path):
    (tmp_path / "a-file").write_text("not a folder")
    out = io.StringIO()
    status = cli_main.main(
        [
            "--installed",
            "surface_kit:CRATES",
            "--store",
            str(tmp_path / "a-file"),
            "--instance",
            "i",
            "state",
        ],
        environ={},
        out=out,
    )
    assert status == ERROR and json.loads(out.getvalue())["kind"] == BAD_ARGUMENTS


# ---- as a program -------------------------------------------------------------------------------------


def _program(*argv, environ=None):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "tests" / "surface"), **(environ or {})}
    return subprocess.run(
        [sys.executable, "-m", "byoo_surface.cli", *argv],
        capture_output=True,
        text=True,
        env=env,
        cwd=ROOT,
        check=False,
    )


def test_R5_python_m_runs_the_command_line_with_its_exit_statuses(tmp_path):
    bindings = tmp_path / "b.json"
    bindings.write_text(
        json.dumps(
            {"bindings": [{"instance": "c", "subject": "ana", "actor": "Ana", "role": "keeper"}]}
        )
    )
    env = {
        "BYOO_SURFACE_INSTALLED": "surface_kit:CRATES",
        "BYOO_SURFACE_BINDINGS": str(bindings),
        "BYOO_SURFACE_INSTANCE": "c",
        "BYOO_ACTOR": "ana",
    }
    got = _program("whoami", "--json", environ=env)
    assert got.returncode == OK, got.stderr
    assert json.loads(got.stdout)["value"]["role"] == "keeper"
    assert json.loads(got.stdout)["value"]["actor"] == "Ana"  # as the binding file records it
    got = _program("state", environ=env)  # a fresh process, no store root: never started here
    assert got.returncode == ERROR and json.loads(got.stdout)["kind"] == NO_INSTANCE
    got = _program("--no-such-option", environ=env)
    assert got.returncode == USAGE


def test_R5_the_command_line_imports_no_mcp_and_names_no_pairing():
    import ast

    for path in sorted((PACKAGE / "src" / "byoo_surface" / "cli").rglob("*.py")):
        for node in ast.walk(ast.parse(path.read_text())):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            for n in names:
                assert n.split(".")[0] != "mcp", f"{path}: imports {n}"
                assert n.split(".")[0] not in {"scat_tools", "ant_entry"}, f"{path}: imports {n}"


def test_R11_the_binding_file_gives_the_actor_recorded_and_the_role(tmp_path):
    bindings = tmp_path / "bindings.json"
    rows = [
        {"instance": "c", "subject": "ana", "actor": "Ana of the yard", "role": "keeper"},
        {"instance": "c", "subject": "bot", "actor": "Bot 7", "role": "robot", "test": True},
    ]
    bindings.write_text(json.dumps({"bindings": rows}))
    head = ["--installed", "surface_kit:CRATES", "--bindings", str(bindings), "--instance", "c"]
    for subject, actor, role, test in (
        ("ana", "Ana of the yard", "keeper", False),
        ("bot", "synthetic:Bot 7", "robot", True),
    ):
        out = io.StringIO()
        status = cli_main.main([*head, "--actor", subject, "whoami", "--json"], environ={}, out=out)
        value = json.loads(out.getvalue())["value"]
        assert status == OK and (value["actor"], value["role"], value["test"]) == (
            actor,
            role,
            test,
        )
    out = io.StringIO()
    bindings.write_text("{not json")
    assert cli_main.main([*head, "--actor", "ana", "whoami"], environ={}, out=out) == ERROR
    assert json.loads(out.getvalue())["kind"] == BAD_ARGUMENTS


# ---- the fix round: collisions, raised errors, describe alone, and the points the mutants found ----


EXCUSED = json.dumps({"rule": "crate-colour", "record": "c2"})
"""The parameters of an `excuse` naming the soft finding of the seed `two` (PC-29: since WP6b-A6b a waiver's
parameters name its finding, and the step checks them)."""


def collided(name: str):
    """The crates with the attachment of `excuse` renamed to `name`."""
    import dataclasses

    from surface_kit import WORDS

    installed = kind_installed("crates")
    process = installed.pairing.process
    renamed = dataclasses.replace(WORDS, name=name)
    actions = tuple(
        dataclasses.replace(a, attachments=(renamed,)) if a.name == "excuse" else a
        for a in process.actions
    )
    # since WP6b-A6b the attachment is also named by the attributes' citation (RR-81) and by the waiver
    # rule's justification (RR-85): renamed there too, so the pairing stays one assembly accepts
    attributes = tuple(
        dataclasses.replace(
            at,
            cites=tuple(
                dataclasses.replace(c, names=("excuse", name))
                if c.kind == "attachment" and tuple(c.names) == ("excuse", WORDS.name)
                else c
                for c in at.cites
            ),
        )
        for at in process.attributes
    )
    tiers = installed.pairing.tiers
    rules = tuple(
        dataclasses.replace(r, justification=name) if r.action == "excuse" else r
        for r in tiers.waiver_rules
    )
    pairing = dataclasses.replace(
        installed.pairing,
        process=dataclasses.replace(process, actions=actions, attributes=attributes),
        tiers=dataclasses.replace(tiers, waiver_rules=rules),
    )
    return dataclasses.replace(installed, pairing=pairing)


RESERVED_NAMES = ("help", "json", "arguments-json", "argument", "mode", "trial", "params")
"""Declared names the command line or the layer takes for itself, which `catalogue.problems` refuses."""


@pytest.mark.parametrize("name", RESERVED_NAMES)
def test_R5_a_declared_name_the_command_line_reserves_is_refused_naming_it(name):
    instance = "crates-c"
    s = surface(collided(name), bindings=local_bindings("crates", instance))
    got = ops.start(s.session(Claim(LOCAL, "ana"), instance), "crates", "first", "two")
    assert isinstance(got, SurfaceError) and got.kind == NOT_INSTALLED, got
    status, printed = run_json(s, instance, "entries", actor="ana")
    assert status == OK, printed
    (listed,) = [e for e in printed["value"] if e["name"] == "crates"]
    assert listed["accepted"] is False
    (problem,) = listed["problems"]
    assert problem["kind"] == NOT_INSTALLED
    assert problem["where"] == f"declared attachment `{name}` of action `excuse`", problem
    assert (catalogue.problems(collided(name).pairing)[0].where) == problem["where"]
    status, printed = run_json(s, instance, "describe", "--entry", "crates", actor="ana")
    assert status == ERROR and printed["kind"] == NOT_INSTALLED, printed
    assert f"`{name}`" in json.dumps(printed["detail"]), printed


def test_R5_a_declared_name_close_to_the_command_line_s_own_options_has_an_option_of_its_own():
    name, instance = "h", "crates-c"
    s = surface(collided(name), bindings=local_bindings("crates", instance))
    got = ops.start(s.session(Claim(LOCAL, "ana"), instance), "crates", "first", "two")
    assert type(got).__name__ == "Admitted", got
    for argv in (["entries"], ["whoami"], ["state"]):
        assert run(s, instance, *argv, "--json", actor="ana")[0] == OK, (name, argv)
    status, printed = run_json(s, instance, "describe", "--entry", "crates", actor="ana")
    assert status == OK
    want = catalogue.catalogue(collided(name).pairing)
    assert printed["value"]["operations"] == json.loads(json.dumps(data(want), default=str))
    status, text = run(s, instance, "act", "excuse", "--help", actor="ana")
    assert status == OK and f"--{name}" in text
    # the per-name option and the namespaced form reach the layer and the base alike
    for argv in (["--h", "the words"], ["--argument", f"{name}=the words"]):
        status, printed = run_json(
            s, instance, "act", "excuse", "--mode", "land", *argv, "--params", EXCUSED, actor="ana"
        )  # fmt: skip
        twin = surface(collided(name), bindings=local_bindings("crates", instance))
        ops.start(twin.session(Claim(LOCAL, "ana"), instance), "crates", "first", "two")
        arguments = {name: "the words", "mode": "land", "params": json.loads(EXCUSED)}
        library = ops.call(twin, Claim(LOCAL, "ana"), instance, "act.excuse", arguments)
        assert printed == json.loads(json.dumps(encode(library), default=str)), argv
        assert status == OK, printed
        (rec,) = printed["value"]["landing"]["process_records"]
        assert (rec["name"], rec["content"]) == (name, "the words")
        s = surface(collided(name), bindings=local_bindings("crates", instance))
        ops.start(s.session(Claim(LOCAL, "ana"), instance), "crates", "first", "two")


def _module(tmp_path, monkeypatch, text):
    (tmp_path / "quux_installed.py").write_text(text)
    monkeypatch.syspath_prepend(str(tmp_path))
    sys.modules.pop("quux_installed", None)


def test_R5_an_installed_module_that_raises_on_import_is_a_surface_error(tmp_path, monkeypatch):
    _module(tmp_path, monkeypatch, "raise RuntimeError('broken on import')\n")
    out = io.StringIO()
    status = cli_main.main(
        ["--installed", "quux_installed:X", "--instance", "i", "describe", "--entry", "x"],
        environ={},
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == NOT_INSTALLED
    assert "broken on import" in printed["found"]


def test_R5_a_store_opener_that_raises_is_a_surface_error():
    def open_store(root):
        raise OSError("the repository is unreadable")

    out = io.StringIO()
    status = cli_main.main(
        ["--installed", "surface_kit:CRATES", "--store", "r", "--instance", "i", "state"],
        environ={},
        open_store=open_store,
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == RAISED
    assert "unreadable" in printed["found"] and "store" in printed["where"]


@pytest.mark.parametrize("where", ["operations", "call"])
def test_R5_a_remote_client_that_raises_is_a_surface_error(where):
    s, instance = local_started("crates")
    client = FakeRemote(s, Claim(LOCAL, "ana"), instance)

    def broken(*a, **k):
        raise ConnectionError("the service hung up")

    setattr(client, where, broken)
    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", "state"],
        environ={},
        connect=lambda url: client,
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == RAISED and "hung up" in printed["found"]
    assert "client of the service" in printed["where"]


def test_R5_a_raise_inside_the_layer_s_call_is_the_surface_s_own_error(monkeypatch):
    s, instance = local_started("crates")

    def broken(*a, **k):
        raise RuntimeError("deep inside")

    monkeypatch.setattr(ops, "call", broken)
    out = io.StringIO()
    status = cli_main.main(
        ["--instance", instance, "--actor", "ana", "--pairing", "crates", "state"],
        environ={},
        build=lambda c, o: s,
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == RAISED and "deep inside" in printed["found"]
    assert "operations layer" in printed["where"]


@pytest.mark.parametrize("value", ["5", "[1]", '"text"'])
def test_R5_params_of_any_json_shape_reach_the_layer(value):
    s, instance = local_started("crates")
    status, printed = run_json(
        s, instance, "act", "pack", "--mode", "land", "--params", value, actor="ana"
    )
    assert status in (REFUSED, ERROR), printed
    library = ops.call(
        local_started("crates")[0],
        Claim(LOCAL, "ana"),
        instance,
        "act.pack",
        {"mode": "land", "params": json.loads(value)},
    )
    assert printed == json.loads(json.dumps(encode(library), default=str))


def test_R11_the_bound_role_ignores_every_environment_variable():
    s, instance = local_started("crates")
    environ = {"BYOO_ROLE": "robot", "BYOO_SURFACE_ROLE": "robot", "ROLE": "robot"}
    status, printed = run_json(s, instance, "whoami", actor="ana", environ=environ)
    assert status == OK and printed["value"]["role"] == "keeper"


def test_R5_two_actions_whose_names_differ_only_in_case_are_offered_as_the_layer_offers_them():
    import dataclasses

    from byoo.process import Action, Effect

    installed = kind_installed("crates")
    process = installed.pairing.process
    process = dataclasses.replace(
        process,
        actions=(*process.actions, Action("Pack", Effect.READ)),
        always_admissible=process.always_admissible | {"Pack"},
    )
    copy = dataclasses.replace(
        installed, pairing=dataclasses.replace(installed.pairing, process=process)
    )
    s = surface(copy, bindings=local_bindings("crates", "x"))
    offer = cli_main.offer(s, None, "x", "crates")
    layer = ops.describe(s, "crates")
    if offer.blocked is None:
        names = {o["name"] for o in offer.operations}
        assert {"act.Pack", "act.pack"} <= names
        assert names == {sp.name for sp in layer.operations}
        parser = cli_main.build_parser(offer)
        acts = next(a for a in parser._actions if a.dest == "_command").choices["act"]
        group = next(a for a in acts._actions if a.dest == "_act").choices
        assert {"Pack", "pack"} <= set(group)
    else:
        assert offer.blocked == json.loads(json.dumps(encode(layer), default=str))


def test_R5_a_double_dash_after_the_settings_changes_nothing():
    s, instance = local_started("crates")
    plain = run(s, instance, "whoami", "--json", actor="ana")
    dashed = run(s, instance, "--", "whoami", "--json", actor="ana")
    assert plain == dashed and plain[0] == OK
    plain = run(s, instance, "act", "nosuch", "--mode", "land", actor="ana")
    dashed = run(s, instance, "--", "act", "nosuch", "--mode", "land", actor="ana")
    assert plain == dashed and plain[0] == ERROR


def test_R5_explicit_options_win_over_the_namespaced_forms():
    s, instance = local_started("crates")
    params = json.dumps({"name": "c3", "crate": crate()})
    status, printed = run_json(
        s, instance, "act", "pack", "--arguments-json", '{"mode": "trial"}',
        "--argument", "mode=trial", "--mode", "land", "--params", params, actor="ana",
    )  # fmt: skip
    assert status == OK and "landing" in printed["value"], printed
    status, printed = run_json(
        s, instance, "act", "pack", "--arguments-json", '{"mode": "land"}',
        "--argument", "mode=trial", "--params", params, actor="ana",
    )  # fmt: skip
    assert status == OK and "handle" in printed["value"], printed  # `--argument` over the object


def test_R5_a_repeated_option_keeps_its_last_value():
    s, instance = local_started("crates")
    params = json.dumps({"name": "c3", "crate": crate()})
    status, printed = run_json(
        s, instance, "act", "pack", "--mode", "trial", "--mode", "land", "--params", params,
        actor="ana",
    )  # fmt: skip
    assert status == OK and "landing" in printed["value"]


def test_R5_an_undeclared_action_reaches_the_layer_s_unknown_operation():
    s, instance = local_started("crates")
    status, printed = run_json(s, instance, "act", "nosuch", "--mode", "land", actor="ana")
    assert status == ERROR and printed["kind"] == NO_OPERATION


def test_R5_an_action_named_with_a_leading_dash_is_reached_after_a_double_dash():
    import dataclasses

    from byoo.process import Action, Effect

    installed = kind_installed("crates")
    process = installed.pairing.process
    process = dataclasses.replace(
        process,
        actions=(*process.actions, Action("-quux", Effect.READ)),
        always_admissible=process.always_admissible | {"-quux"},
    )
    copy = dataclasses.replace(
        installed, pairing=dataclasses.replace(installed.pairing, process=process)
    )
    clis = surface(copy, bindings=local_bindings("crates", "x"))
    lib = surface(copy, bindings=local_bindings("crates", "x"))
    for one in (clis, lib):
        ops.start(one.session(Claim(LOCAL, "ana"), "x"), "crates", "first", "two")
    offered = {o["name"] for o in cli_main.offer(clis, Claim(LOCAL, "ana"), "x").operations}
    assert "act.-quux" in offered
    status, printed = run_json(
        clis, "x", "act", "--", "-quux", "--argument", "mode=land", actor="ana"
    )
    library = ops.call(lib, Claim(LOCAL, "ana"), "x", "act.-quux", {"mode": "land"})
    assert printed == json.loads(json.dumps(encode(library), default=str))
    assert status != USAGE


@pytest.mark.parametrize(
    "setting",
    [
        ["--actor", "ana"],
        ["--instance", "i"],
        ["--installed", "surface_kit:CRATES"],
        ["--bindings", "b.json"],
        ["--store", "r"],
        ["--pairing", "crates"],
    ],
)
def test_R5_remote_mode_refuses_the_settings_of_local_mode(setting):
    s, instance = local_started("crates")
    fake = FakeRemote(s, Claim(LOCAL, "ana"), instance)
    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", *setting, "whoami"],
        environ={},
        connect=lambda url: fake,
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == BAD_ARGUMENTS
    assert setting[0] in printed["found"] and fake.sent == []


def test_R5_connecting_to_a_service_that_raises_is_a_surface_error():
    def connect(url):
        raise ConnectionError("no route to the service")

    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", "whoami"],
        environ={},
        connect=connect,
        out=out,
    )
    printed = json.loads(out.getvalue())
    assert status == ERROR and printed["kind"] == RAISED and "no route" in printed["found"]


def test_R5_remote_mode_sends_no_actor_even_one_set_in_the_environment():
    s, instance = local_started("crates")
    fake = FakeRemote(s, Claim(LOCAL, "bo"), instance)
    out = io.StringIO()
    status = cli_main.main(
        ["--service", "https://service.example.test/mcp", "whoami", "--json"],
        environ={"BYOO_ACTOR": "ana"},
        connect=lambda url: fake,
        out=out,
    )
    assert status == OK and fake.sent == [("surface.whoami", {})]
    assert json.loads(out.getvalue())["value"]["actor"] == "Bo"  # the service's identity


def test_R5_a_value_that_starts_with_a_dash_is_given_as_name_equals_value():
    s, instance = local_started("crates")
    status, printed = run_json(
        s, instance, "act", "pack", "--mode", "land", "--trial=-quux", actor="ana"
    )
    assert status == ERROR and printed["kind"] == "surface:unknown-trial", printed


# ---- last round: non-ASCII names, the double dash on the undeclared path, its precedence, the help ----


def test_R5_a_per_name_option_for_a_non_ascii_declared_name_reaches_the_base():
    instance = "crates-c"
    s = surface(collided("naïve"), bindings=local_bindings("crates", instance))
    ops.start(s.session(Claim(LOCAL, "ana"), instance), "crates", "first", "two")
    status, printed = run_json(
        s, instance, "act", "excuse", "--mode", "land", "--naïve", "the words", "--params", EXCUSED,
        actor="ana",
    )  # fmt: skip
    assert status == OK, printed
    (rec,) = printed["value"]["landing"]["process_records"]
    assert (rec["name"], rec["content"]) == ("naïve", "the words")


def test_R5_an_undeclared_dashed_name_after_a_double_dash_reaches_the_layer():
    s, instance = local_started("crates")
    status, printed = run_json(s, instance, "act", "--", "-nosuch", "--mode", "land", actor="ana")
    assert status == ERROR and printed["kind"] == NO_OPERATION, printed


def test_R5_on_the_undeclared_path_a_bare_option_wins_over_the_namespaced_argument():
    import dataclasses

    from byoo.process import Action, Effect

    installed = kind_installed("crates")
    process = installed.pairing.process
    process = dataclasses.replace(
        process,
        actions=(*process.actions, Action("-quux", Effect.READ, supports_trial=True)),
        always_admissible=process.always_admissible | {"-quux"},
    )
    copy = dataclasses.replace(
        installed, pairing=dataclasses.replace(installed.pairing, process=process)
    )
    clis = surface(copy, bindings=local_bindings("crates", "x"))
    lib = surface(copy, bindings=local_bindings("crates", "x"))
    for one in (clis, lib):
        ops.start(one.session(Claim(LOCAL, "ana"), "x"), "crates", "first", "two")
    status, printed = run_json(
        clis, "x", "act", "--", "-quux", "--mode", "trial", "--argument", "mode=land", actor="ana"
    )
    library = json.loads(
        json.dumps(encode(ops.call(lib, Claim(LOCAL, "ana"), "x", "act.-quux", {"mode": "trial"})))
    )
    assert status == OK and library["outcome"] == "result" and "trial" in library["value"]
    # a trial, as the library made with mode=trial (handles are unguessable, so set aside)
    assert printed["value"]["trial"] == library["value"]["trial"], printed
    assert "landing" not in printed["value"]


def test_R6_each_command_s_help_says_how_to_give_a_name_or_value_that_starts_with_a_dash():
    s, instance = local_started("crates")
    for argv in (["act", "pack", "--help"], ["state", "--help"]):
        status, text = run(s, instance, *argv, actor="ana")
        assert status == OK and "--argument=-x=v" in " ".join(text.split()), text
