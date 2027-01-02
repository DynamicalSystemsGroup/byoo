"""The listing's sequences on the dock gate and the review desk (WP35-M7d, D-2; C-B5.3, C-P6).

A step ``("list", {"credential": c})`` asks the listing of the actor holding ``c`` at that point; any
other step is a call, as ``actors.py`` plays it. ``plays`` runs the desk with a playbook at a role, a
stage, both and neither, and two plays at one address (C-B5.3's test form).
"""

import dataclasses

from functional.evaluate import Evaluator
from logical import binding as bd
from logical import components
from logical import declarations as dl
from logical.components import BASE
from support.world import Actuator, Sensor

from sequences import dock_gate as dg
from sequences import review_desk as rd

PLAYS = (
    dl.Play("any role, any stage"),
    dl.Play("referees at review", "referee", "review"),
    dl.Play("referees at review, again", "referee", "review"),
    dl.Play("editors, any stage", "editor"),
    dl.Play("any role at review", None, "review"),
)


class PlaysRun(rd.Run):
    """The source's desk with ``PLAYS`` for its playbook, the rest as ``review_desk.Run``."""

    def __init__(self):
        super().__init__()
        self.decl = dataclasses.replace(self.decl, playbook=PLAYS)
        binding = bd.bind(
            self.decl,
            [Sensor("world", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(rd.identify, dg.pipeline({})),
            oracle_calls=components.oracle_calls((rd.outstanding,)),
        )
        self.ev = Evaluator(binding, **BASE)


def listed(who):
    return ("list", {"credential": who})


GAMES = {
    "dock_gate": dg.GAME,
    "review_desk": rd.GAME,
    "plays": dataclasses.replace(rd.GAME, name="review desk (five plays)", run=PlaysRun),
}
CREDENTIALS = {"dock_gate": dg.CREDENTIAL, "review_desk": rd.CREDENTIAL, "plays": rd.CREDENTIAL}
SEQUENCES = {
    "dock_gate": [
        listed("tok-guard"),
        listed("tok-none"),
        ("enter", {"identity": "m1"}),
        listed("tok-guard"),
        ("enter", {"case": "b2"}),
        ("leave", {"outside": {"confirmed": True}}),
        listed("tok-guard"),
    ],
    "review_desk": [
        *map(listed, ("tok-rae", "tok-ed", "tok-ann", "tok-zed")),
        ("request_revision", {}),
        listed("tok-rae"),
        listed("tok-ed"),
        ("report", {"credential": "tok-rae", "case": "m2", "params": {"reports": rd.AGREED}}),
        listed("tok-ed"),
        ("decide", {"case": "m2"}),
        listed("tok-ed"),
    ],
    "plays": [
        *map(listed, ("tok-rae", "tok-ed", "tok-ann")),
        ("request_revision", {}),
        listed("tok-rae"),
    ],
}
