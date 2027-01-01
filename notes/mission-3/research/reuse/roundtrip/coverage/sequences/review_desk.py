"""The review desk and its sequences (WP35-C2, D-2; default 2).

Drawn from ``tests/contract_examples/review_desk.py`` by reading it. It declares no hold or queue;
its plays are read only by the listing, a query (C-B5.3). The world is still: no sequence grows it.
"""

from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from game_app import Game
from logical import binding as bd
from logical import components
from logical import declarations as dl
from logical.components import BASE
from support.world import Actuator, EmulatedWorld, Sensor

from sequences.dock_gate import pipeline  # the two sources' logs are the same

CASE = "m1"
SCOPE = {"review": {"manuscript", "reports"}, "revision": {"reports"}, "decided": set()}
MU = {"authors": {"author"}, "referees": {"referee"}, "editors": {"editor"}}
GRANTS = frozenset(
    {("author", "submit", None), ("referee", "report", "review")}
    | {("editor", a, "review") for a in ("advise", "request_revision", "decide")}
    | {("editor", dl.A_Y, "*")}
)
TOKENS = {
    "tok-ann": Who("ann", ("authors",)),
    "tok-rae": Who("rae", ("referees",)),
    "tok-ed": Who("ed", ("editors",)),
}
PLAYBOOK = (
    dl.Play("Read the manuscript and give one verdict.", "referee", "review"),
    dl.Play("Decide once every report is in and they agree.", "editor", "review"),
)
START = {
    ("m1", "manuscript"): "m",
    ("m1", "reports"): ("accept", None),
    ("m3", "reports"): (None, None),
}
"""m1 as the test's ``OUTSTANDING``, with its manuscript; m3's two reports outstanding; m2's unread."""


def tau(action, at, p):
    if action == "request_revision":
        return Pos("revision")
    return Pos("decided", status="closed") if action == "decide" else Pos("review")


def reports_settled(x):
    r = x.observation.get((x.case, "reports"))
    if r is None or r.value is None:
        return dl.Undetermined("the reports have not been read")
    if None in r.value:
        return dl.Undetermined("a report is outstanding")
    return len(set(r.value)) == 1


def outstanding(cases):
    if any(c.get("reports") is None for c in cases.values()):
        return None
    return float(sum(v is None for c in cases.values() for v in c["reports"]))


def desk():
    at_review = ("review",)
    actions = (
        dl.Action("submit", frozenset({"manuscript"}), (None,), dl.declares("manuscript")),
        dl.Action("report", frozenset({"reports"}), ("review", "revision"), dl.declares("reports")),
        dl.Action("advise", frozenset(), at_review, guards=(("SHOULD", "reports_settled"),)),
        dl.Action("request_revision", frozenset(), at_review),
        dl.Action("decide", frozenset(), at_review, guards=(("MUST", "reports_settled"),)),
    )
    return dl.GameDeclaration(
        "review desk",
        actions,
        tau,
        SCOPE,
        (dl.Condition("reports_settled", reports_settled, frozenset({"reports"})),),
        roles=dl.Roles(MU, GRANTS),
        metric=dl.Metrics((dl.Metric("reports outstanding", ("reports",), dl.as_real, eps=0.0),)),
        ledger=(
            dl.LogRule("decision", "desk log", fields=("move",)),
            dl.LogRule("stage entered", "desk log", fields=("stage",), sigma=True),
        ),
        events=(dl.EventKind("stage entered", stage=True, fields=("stage",)),),
        playbook=PLAYBOOK,
    )


def identify(i):
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = TOKENS.get(i["credential"])
    return {
        "actor": who,
        "verdict": ex.ALLOWED if who else ex.refused([("credential not verified", "x")]),
    }


class Run:
    """As the source's ``Desk``: m1 and m2 at review, m3 held with no position, to be submitted."""

    def __init__(self):
        self.decl, self.world = desk(), EmulatedWorld(dict(START))
        binding = bd.bind(
            self.decl,
            [Sensor("world", self.world, procedure="emulated read")],
            Actuator(self.decl, self.world),
            components.Custodian(identify, pipeline({})),
            oracle_calls=components.oracle_calls((outstanding,)),
        )
        self.ev = Evaluator(binding, **BASE)
        held = {"m1": Pos("review"), "m2": Pos("review"), "m3": None}
        self.x = {"world": self.world.snapshot(), "held": ex.HeldState(held)}


def reading(v):
    """The case's stage after the call, the guard's reason or warning, or the measure on an assessment."""
    d, case = v["reply.result"].decision, v["request.draft"].case
    if v["request.draft"].action == dl.A_Y:
        got = getattr(d, "metrics", None)
        return None if got is None else f"y={got.values[0]:g}"
    said = [*d.reasons.values(), *(f"warned {k}" for k, _ in getattr(d, "warnings", ()))]
    pos = v["advance.held"].sigma.get(case)
    return "; ".join([pos.stage if pos else "-", *said])


GAME = Game("review desk", CASE, Run, reading)
CREDENTIAL = "tok-ed"
SPLIT, AGREED = ("accept", "reject"), ("accept", "accept")
SEQUENCES = {
    "desk": [
        (dl.A_Y, {"case": None}),
        ("decide", {"case": "m2"}),
        ("advise", {"case": "m2"}),
        ("report", {"credential": "tok-rae", "case": "m2", "params": {"reports": AGREED}}),
        (dl.A_Y, {"case": None}),
        ("decide", {}),
        ("advise", {}),
        ("report", {"credential": "tok-rae", "params": {"reports": SPLIT}}),
        ("decide", {}),
        ("advise", {}),
        ("report", {"credential": "tok-rae", "params": {"reports": AGREED}}),
        ("advise", {}),
        (dl.A_Y, {"case": None}),
        ("decide", {"case": "m2"}),
        ("decide", {"credential": "tok-ann"}),
        ("request_revision", {}),
        ("report", {"credential": "tok-rae", "params": {"reports": AGREED}}),
        ("decide", {}),
        ("submit", {"credential": "tok-ann", "case": "m3", "params": {"manuscript": "n"}}),
        ("submit", {"credential": "tok-ann", "case": "m4", "params": {"manuscript": "o"}}),
        ("decide", {"credential": "tok-zed"}),
    ],
}
