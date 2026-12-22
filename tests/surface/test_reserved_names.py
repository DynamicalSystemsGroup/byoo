"""R-5 (U3-9): a declared attachment cannot take a name the surface itself uses for an action's arguments.

An action's operation carries the layer's own arguments (`mode`, `trial`, `params`) beside one argument per
declared attachment, and the adapters reserve names of their own on the command line (`help`, `json`,
`arguments-json`, `argument`). The catalogue keeps one set of reserved names: the layer's own argument names,
derived from the action specification the catalogue builds, and the adapters' names in one exported tuple.
`catalogue.problems()` refuses a pairing declaring an attachment whose name is one of them (with `_` and
`-` read alike, and letter case ignored, as a command line spells them), naming the name and the action;
the registry then lists the pairing as refused with that surface error. SCAT, ANT and the crates pass.
"""

from __future__ import annotations

import dataclasses

import pytest
from byoo_surface.layer import catalogue
from byoo_surface.layer.refusals import NOT_INSTALLED
from byoo_surface.layer.registry import Registry
from surface_kit import kind_installed

from byoo.process import Action, Attachment, Attribution, Effect

KINDS = ("crates", "scat", "ant")


def _with_attachments(installed, *names):
    pairing = installed.pairing
    first = pairing.process.actions[0]
    extra = tuple(Attachment(n, Attribution.OPTIONAL) for n in names)
    changed = dataclasses.replace(first, attachments=(*first.attachments, *extra))
    actions = (changed, *pairing.process.actions[1:])
    process = dataclasses.replace(pairing.process, actions=actions)
    return dataclasses.replace(installed, pairing=dataclasses.replace(pairing, process=process))


def test_R5_the_reserved_names_are_the_layer_s_arguments_and_the_adapters_names():
    assert catalogue.ADAPTER_RESERVED == ("help", "json", "arguments-json", "argument")
    spec = catalogue.catalogue(kind_installed("crates").pairing)[0]
    own = {p.name for p in spec.parameters if p.kind != catalogue.ATTACHMENT}
    assert own == {"mode", "trial", "params"}
    assert catalogue.LAYER_ARGUMENTS == own
    assert catalogue.RESERVED == own | set(catalogue.ADAPTER_RESERVED)


@pytest.mark.parametrize("kind", KINDS)
def test_R5_scat_ant_and_the_crates_declare_no_reserved_name(kind):
    installed = kind_installed(kind)
    assert catalogue.problems(installed.pairing) == ()
    assert Registry([installed]).lookup(kind).accepted


@pytest.mark.parametrize(
    "name",
    ["mode", "trial", "params", "help", "json", "arguments-json", "arguments_json", "Argument"],
)
def test_R5_an_attachment_with_a_reserved_name_is_refused_naming_it(name):
    installed = _with_attachments(kind_installed("crates"), name)
    found = catalogue.problems(installed.pairing)
    assert len(found) == 1, found
    (error,) = found
    action = installed.pairing.process.actions[0].name
    assert error.kind == NOT_INSTALLED
    assert name in error.found and action in error.where and name in error.where
    assert "reserve" in error.required


def test_R5_a_copy_with_every_reserved_attachment_is_refused_by_the_registry():
    names = ("mode", "trial", "params", "help", "json", "arguments-json")
    installed = _with_attachments(kind_installed("crates"), *names)
    entry = Registry([installed]).lookup("crates")
    assert not entry.accepted
    assert entry.outcome.accepted  # the base's assembly accepts it: the refusal is the surface's
    refused = {e.found.split("`")[1] for e in entry.problems if e.kind == NOT_INSTALLED}
    assert refused == set(names)


def test_R5_a_reserved_name_on_a_second_action_is_found_too():
    installed = kind_installed("crates")
    pairing = installed.pairing
    extra = Action("tag", Effect.RECORD, attachments=(Attachment("json", Attribution.REQUIRED),))
    process = dataclasses.replace(pairing.process, actions=(*pairing.process.actions, extra))
    found = catalogue.problems(dataclasses.replace(pairing, process=process))
    assert [e.where for e in found] == ["declared attachment `json` of action `tag`"]
