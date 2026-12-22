"""R-6 and R-5, the command line's half: the commands are the catalogue, rendered, and `describe --json` lists it.

For SCAT, ANT and the synthetic `crates`, `describe --json` prints the catalogue as data, equal to the layer's
catalogue computed from the pairing's declarations, in-process and as a program. The commands the parser
offers are exactly the catalogue's operations (`act <action>`, `read <reader>`, and each generic operation by
its own name), each with one option per declared parameter, and nothing else. A copy of a pairing with an
action renamed, added or removed, or a catalogue with an operation added, changes the commands offered with
no change to the command line's code. The options describe and never gate: none is required by the parser
and none carries a set of allowed values, so a value the pairing did not declare reaches the base.
"""

from __future__ import annotations

import argparse
import dataclasses
import io
import json
import os
import subprocess
import sys

import pytest
from byoo_surface.cli import main as cli_main
from byoo_surface.layer import catalogue
from byoo_surface.layer.identity import LOCAL, Claim
from byoo_surface.layer.refusals import data
from surface_kit import PACKAGE, ROOT, kind_installed, package_digest, surface
from test_cli_paths import local_bindings, local_started, run, run_json

from byoo.process import Action, Effect

KINDS = ("crates", "scat", "ant")


def as_json(value):
    return json.loads(json.dumps(value, default=str))


def command_of(name: str) -> tuple[str, ...]:
    """The command an operation name forms, computed here independently of the command line."""
    prefix, _, rest = name.partition(".")
    return (rest,) if prefix == "surface" else (prefix, rest)


def offered(parser: argparse.ArgumentParser) -> dict[tuple[str, ...], argparse.ArgumentParser]:
    """Every command of `parser`, by its words, with its own parser."""
    out = {}

    def walk(p, path):
        subs = [a for a in p._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            out[path] = p
            return
        for name, child in subs[0].choices.items():
            walk(child, (*path, name))

    walk(parser, ())
    return out


def options(p: argparse.ArgumentParser) -> set[str]:
    return {
        s[2:]
        for a in p._actions
        for s in a.option_strings
        if s.startswith("--") and s not in {"--help", "--json", "--arguments-json", "--argument"}
    } - {o[2:] for a in cli_main.global_options()._actions for o in a.option_strings}


def parser_for(s, instance, actor="ana"):
    return cli_main.build_parser(cli_main.offer(s, Claim(LOCAL, actor), instance))


@pytest.mark.parametrize("kind", KINDS)
def test_R6_describe_json_equals_the_catalogue(kind):
    s, instance = local_started(kind)
    status, printed = run_json(s, instance, "describe", "--entry", kind, actor="ana")
    assert status == 0
    expected = catalogue.catalogue(kind_installed(kind).pairing)
    assert printed["value"]["operations"] == as_json(data(expected))
    assert printed["value"]["entry"] == kind


def test_R6_describe_json_as_a_program_equals_the_catalogue(tmp_path):
    bindings = tmp_path / "b.json"
    bindings.write_text(
        json.dumps(
            {"bindings": [{"instance": "c", "subject": "ana", "actor": "Ana", "role": "keeper"}]}
        )
    )
    got = subprocess.run(
        [sys.executable, "-m", "byoo_surface.cli", "--installed", "surface_kit:CRATES",
         "--bindings", str(bindings), "--instance", "c", "--actor", "ana",
         "describe", "--entry", "crates", "--json"],
        capture_output=True, text=True, cwd=ROOT, check=False,
        env={**os.environ, "PYTHONPATH": str(ROOT / "tests" / "surface")},
    )  # fmt: skip
    assert got.returncode == 0, got.stderr
    expected = catalogue.catalogue(kind_installed("crates").pairing)
    assert json.loads(got.stdout)["value"]["operations"] == as_json(data(expected))


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_commands_offered_are_the_catalogue_s_operations_and_nothing_else(kind):
    s, instance = local_started(kind)
    commands = offered(parser_for(s, instance))
    specs = catalogue.catalogue(kind_installed(kind).pairing)
    assert set(commands) == {command_of(spec.name) for spec in specs}
    for spec in specs:
        assert options(commands[command_of(spec.name)]) == {p.name for p in spec.parameters}


@pytest.mark.parametrize("kind", KINDS)
def test_R6_help_lists_every_command_and_every_option_with_its_description(kind):
    s, instance = local_started(kind)
    commands = offered(parser_for(s, instance))
    for spec in catalogue.catalogue(kind_installed(kind).pairing):
        text = commands[command_of(spec.name)].format_help()
        assert spec.description.split(".")[0] in " ".join(text.split())
        for p in spec.parameters:
            assert f"--{p.name}" in text


def changed_copy(installed, change: str):
    """A copy of `installed` with its second action renamed, a new action added, or it removed, every
    reference to the action in the declarations following, so that assembly still accepts the copy."""
    pairing = installed.pairing
    process = pairing.process
    old = process.actions[1].name
    name = {"rename": "quux_relabelled", "add": "quux_added", "remove": None}[change]
    if change == "add":
        process = dataclasses.replace(
            process,
            actions=(*process.actions, Action(name, Effect.READ)),
            always_admissible=process.always_admissible | {name},
        )
        return dataclasses.replace(installed, pairing=dataclasses.replace(pairing, process=process))

    def each(rows):
        if name is None:
            return tuple(r for r in rows if r.action != old)
        return tuple(dataclasses.replace(r, action=name) if r.action == old else r for r in rows)

    def names(group):
        return frozenset(n for n in group if n != old) | (
            {name} if name and old in group else set()
        )

    actions = tuple(
        dataclasses.replace(a, name=name) if a.name == old else a
        for a in process.actions
        if name is not None or a.name != old
    )
    process = dataclasses.replace(
        process,
        actions=actions,
        admissibility=each(process.admissibility),
        exemptions=each(process.exemptions),
        permissions=each(process.permissions),
        always_admissible=names(process.always_admissible),
    )
    pair = pairing.pair
    pair = dataclasses.replace(
        pair,
        operations=names(pair.operations),
        written_by={
            k: tuple(name if n == old else n for n in v if name is not None or n != old)
            for k, v in pair.written_by.items()
        },
    )
    operations = {
        (name if k == old else k): v
        for k, v in installed.operations.items()
        if name is not None or k != old
    }
    copy = dataclasses.replace(pairing, process=process, pair=pair)
    return dataclasses.replace(installed, pairing=copy, operations=operations)


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("change", ["rename", "add", "remove"])
def test_R5_a_copy_with_an_action_changed_offers_the_commands_changed_accordingly(kind, change):
    before = package_digest()
    installed = kind_installed(kind)
    first = installed.pairing.process.actions[1].name
    s = surface(changed_copy(installed, change), bindings=local_bindings(kind, "x"))
    offer = cli_main.offer(s, None, "x", kind)
    assert offer.blocked is None, offer.blocked  # the copy is accepted and offered
    old = {command_of(sp.name) for sp in catalogue.catalogue(installed.pairing)}
    got = set(offered(cli_main.build_parser(offer)))
    if change == "rename":
        assert got == (old - {("act", first)}) | {("act", "quux_relabelled")}
    elif change == "add":
        assert got == old | {("act", "quux_added")}
    else:
        assert got == old - {("act", first)}
    assert package_digest() == before  # no line of the surface changed


def test_R5_an_operation_added_to_the_catalogue_appears_as_a_command(monkeypatch):
    s, instance = local_started("crates")
    extra = catalogue.Spec(
        catalogue.GENERIC + "quux-extra",
        "An operation the catalogue gained.",
        (catalogue.Parameter("zork", "text", False, "a parameter of it"),),
        "something",
        False,
        ("generic", "quux-extra"),
    )
    monkeypatch.setattr(catalogue, "GENERIC_SPECS", (*catalogue.GENERIC_SPECS, extra))
    commands = offered(parser_for(s, instance))
    assert ("quux-extra",) in commands
    assert options(commands[("quux-extra",)]) == {"zork"}
    _, printed = run_json(s, instance, "describe", "--entry", "crates", actor="ana")
    assert printed["value"]["operations"][-1]["name"] == "surface.quux-extra"


@pytest.mark.parametrize("kind", KINDS)
def test_R5_the_options_describe_and_never_gate(kind):
    s, instance = local_started(kind)
    for words, p in offered(parser_for(s, instance)).items():
        for a in p._actions:
            if a.option_strings and not isinstance(a, argparse._HelpAction):
                assert a.choices is None, (words, a.option_strings)
                assert not a.required, (words, a.option_strings)


def test_R5_a_stage_the_pairing_did_not_declare_reaches_the_base():
    s, instance = local_started("crates")
    status, printed = run_json(
        s, instance, "act", "move", "--mode", "land", "--params", '{"to": "moon"}', actor="ana"
    )
    assert status == 3 and printed["outcome"] == "refused", printed
    assert printed["kind"] == "undeclared-move"


def test_R6_describe_without_json_lists_every_command_readably():
    s, instance = local_started("crates")
    status, text = run(s, instance, "describe", "--entry", "crates", actor="ana")
    assert status == 0
    for spec in catalogue.catalogue(kind_installed("crates").pairing):
        assert spec.name in text


def test_R4_the_vocabulary_check_passes_over_the_command_line():
    got = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "check_vocabulary.py"), "--base",
         str(PACKAGE / "src" / "byoo_surface" / "cli")],
        capture_output=True, text=True, cwd=ROOT, check=False,
    )  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr


def test_R6_the_command_line_offers_the_generic_operations_before_an_instance_is_started():
    s = surface(kind_installed("crates"), bindings=local_bindings("crates", "fresh"))
    commands = offered(cli_main.build_parser(cli_main.offer(s, None, "fresh", None)))
    assert set(commands) == {command_of(sp.name) for sp in catalogue.GENERIC_SPECS}
    # the layer's unbound, not a usage error
    assert run(s, "fresh", "act", "pack", "--mode", "land")[0] == 4


# ---- describe from the installed pairing alone: no instance, no identity ------------------------------


@pytest.mark.parametrize("kind", KINDS)
def test_R6_describe_json_needs_no_instance_and_no_identity(kind):
    s = surface(kind_installed(kind))  # no binding at all
    out = io.StringIO()
    status = cli_main.main(
        ["describe", "--entry", kind, "--json"],
        environ={},
        build=lambda config, open_store: s,
        out=out,
    )
    assert status == 0, out.getvalue()
    expected = catalogue.catalogue(kind_installed(kind).pairing)
    assert json.loads(out.getvalue())["value"]["operations"] == as_json(data(expected))


@pytest.mark.parametrize("kind", KINDS)
def test_R6_describe_json_as_a_program_needs_no_instance_and_no_identity(kind):
    got = subprocess.run(
        [sys.executable, "-m", "byoo_surface.cli", "--installed",
         f"test_cli_paths:{kind.upper()}", "describe", "--entry", kind, "--json"],
        capture_output=True, text=True, cwd=ROOT, check=False,
        env={k: v for k, v in os.environ.items() if k != "BYOO_ACTOR"}
        | {"PYTHONPATH": str(ROOT / "tests" / "surface")},
    )  # fmt: skip
    assert got.returncode == 0, got.stdout + got.stderr
    expected = catalogue.catalogue(kind_installed(kind).pairing)
    assert json.loads(got.stdout)["value"]["operations"] == as_json(data(expected))


def test_R6_describe_on_a_named_instance_still_goes_through_the_binding():
    s, instance = local_started("crates")
    status, printed = run_json(s, instance, "describe", "--entry", "crates")  # no actor
    assert status == 4 and printed["kind"] == "surface:unbound"
