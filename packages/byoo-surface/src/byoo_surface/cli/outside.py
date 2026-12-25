"""The two commands of the local form that resolve a change made outside the surface (F-12, R-17; MX-8).

    byoo-surface [settings] admit-outside --justification TEXT
    byoo-surface [settings] return --outside --justification TEXT

`admit-outside` admits the state as it was changed outside, when it is in X (`stores.outside.admit_outside`);
`return --outside` returns to the last version the surface wrote (`stores.outside.return_to_written`). Each is
one admission, recorded with the actor, role and justification of the identity that runs it, which the layer
binds and checks against the operator's grant as for any other act; a refusal is the layer's own. `return`
with a snapshot's `--name` is the generic return to a snapshot, unchanged, and refuses `--outside`.

They are not in the catalogue, so they are not in `describe` and the hosted form does not offer them: an
instance whose files were changed outside answers every catalogue operation with `surface:outside-change`,
and these two are what the local operator runs then.
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from byoo_surface import forms
from byoo_surface.layer.identity import Claim
from byoo_surface.layer.refusals import BAD_ARGUMENTS, stop
from byoo_surface.layer.session import Surface
from byoo_surface.stores import outside

ADMIT = outside.ADMIT_OUTSIDE
RETURN = "return"
FLAG = "outside"
HELP = f"local form: `{ADMIT} --justification TEXT`, `{RETURN} --{FLAG} --justification TEXT`"


@dataclass(frozen=True)
class Asked:
    """A command of this module as asked: which, the justification (None when not given) and `--json`."""

    command: str
    justification: str | None
    as_json: bool


def asked(rest: Sequence[str], parser_class: type[argparse.ArgumentParser]) -> Asked | None:
    """The command `rest` asks for when it is one of the two, else None (anything else is the catalogue's)."""
    if not rest or not (rest[0] == ADMIT or (rest[0] == RETURN and f"--{FLAG}" in rest[1:])):
        return None
    parser = parser_class(prog=f"byoo-surface {rest[0]}", allow_abbrev=False)
    parser.add_argument(
        "--justification", help="why the instance is taken as it is, or returned (required)"
    )
    parser.add_argument(
        "--json", action="store_true", dest="as_json", help="print a result as JSON"
    )
    if rest[0] == RETURN:
        parser.add_argument(
            f"--{FLAG}", action="store_true", help="return to the last version written"
        )
    ns, extra = parser.parse_known_args(rest[1:])
    if extra:
        raise stop(
            BAD_ARGUMENTS,
            "arguments not declared: " + forms.bounded(" ".join(extra)),
            f"command `{rest[0]}{' --' + FLAG if rest[0] == RETURN else ''}`",
            "the option `--justification TEXT` alone (a snapshot's `--name` is `return` without `--outside`)",
        )
    return Asked(rest[0], ns.justification, ns.as_json)


def run(surface: Surface, claim: Claim | None, instance: str, command: Asked) -> Any:
    """The command run as `claim` on `instance`: the layer's answer, a refusal or a surface error."""
    session = surface.session(claim, instance)
    if command.justification is None:
        raise stop(
            BAD_ARGUMENTS,
            "required arguments missing: justification",
            f"command `{command.command}`",
            "the option `--justification TEXT`",
        )
    act = outside.admit_outside if command.command == ADMIT else outside.return_to_written
    return act(session, command.justification)
