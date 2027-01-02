"""Path B's plays on the extended fishery through the node (WP37-F1b; D-4): band, recovery, wind-down.

Phase 3 proof, not the base (R-18 as 02:21 reads it; the scope's R-6). It builds on F1's register
(``path_b.py``), E1b's application and WP36-E2's slots (``notes/mission-3/closure/fishery/``), and
WP33's and WP35's harness, all imported and none edited. It adds the band coupling (N2), the office's
provisioned agent with its role, grants, moves and plays (N2, N3, N6), a recovery stage whose restock
reads the trawl alone (N3), and the handler that holds such a restock for the warden (N3, C-B5.24).
The base is ``spec/`` alone; the node runs E1b's rules on E2's estimate from the move's update.
``python path_b_plays.py`` plays the three sequences through the node and prints them.
"""

import dataclasses
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "closure" / "fishery")]

import applied as ap
import compare
import path_b as pb
import queries
import slots
from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, Coupling, Play, Roles, Undetermined
from path_b import SCIENTIST, SKIPPER_1, SKIPPER_2
from support.harness import emulated_bind
from support.world import Actuator, Sensor

d = ap.d

LATCH, EDGE, CLEAR = "latch", 25.0, 30.0
"""The latch fact, the band's inner edge (above the floor, 20) and the edge the latch clears at."""
STEWARD = "tok-steward"
WITHDRAWN = "tok-steward-withdrawn"
AGENT = Who(f"{ap.ISSUER}#steward", ("office-agent",))
"""The office's provisioned agent: its principal the warden, its claim mapped to ``steward``."""


def band_coupling(kind, edge, clear, latch):
    """A coupling answering ``out_of_band``: the ``kind`` after the move at or above ``edge``, or at
    or above ``clear`` while ``latch`` reads amber; a fact it cannot be given, or a latch outside its
    colours, is cannot be determined."""
    colour = lambda v: v in ("green", "amber")

    def fn(facts):
        value, state = facts[kind], facts[latch]
        if isinstance(value, Undetermined) or isinstance(state, Undetermined):
            return value if isinstance(value, Undetermined) else state
        if not colour(state):
            return Undetermined(f"the {latch} fact reads no colour")
        return value >= (clear if state == "amber" else edge)

    return Coupling("band", "out_of_band", {kind: slots.real, latch: colour}, slots.answer, fn)


def trawl_reads(x):
    """The trawl reads some fish: the second gauge, which the restock reads alone."""
    r = x.observation.get((x.case, "stock_trawl"))
    return Undetermined("the trawl gives no reading") if r is None else r.value > 0


def tau(action, at, p):
    """``recover`` moves a case to recovery, and a restock keeps it there; otherwise E1a's."""
    if action == "recover" or (at is not None and at.stage == "recovery" and action == "restock"):
        return Pos("recovery")
    return d.tau(action, at, p) if action != LATCH else at


PLAYS = tuple(
    Play(text, "steward", stage)
    for text, stage in (
        ("Latch the band amber when a haul is warned in it; clear it once well inside.", "open"),
        ("When a gauge fails and the stock is under the floor, move the case to recovery.", "open"),
        ("When the register reads draining and no move is queued, close each open case.", "open"),
        ("Restock while the trawl reads; with it out, the restock is the warden's.", "recovery"),
    )
)
"""The agent's plays: latch (N2), recover (N3, at open and at recovery) and wind down (N6)."""


def declared():
    """E1a's declaration with F1's regime guard, the band coupling, recovery, the agent and its plays."""
    decl, write = d.extended(), {"rule": d.SHOWN}
    colour = lambda p: p.get(LATCH) in ("green", "amber")
    harvest = next(a for a in decl.actions if a.name == "harvest")
    more = {
        "harvest": {"guards": (*harvest.guards, ("MUST", "running"), ("SHOULD", "out_of_band"))},
        "restock": {
            "at": ("open", "recovery"),
            "guards": (("MUST", "trawl_reads"), ("MUST", "room_to_grow")),
        },
        "survey": {"at": ("open", "closed", "recovery")},
    }
    acts = [dataclasses.replace(a, **more.get(a.name, {})) for a in decl.actions]
    acts += [
        Action(
            LATCH,
            frozenset({LATCH}),
            ("open",),
            values=lambda p: {LATCH: p[LATCH]},
            valid=colour,
            **write,
        ),
        Action("recover", at=("open",), **write),
    ]
    grants = {("steward", a, "open") for a in (LATCH, "recover", "close_season")}
    trawl = frozenset({"stock_trawl"})
    conditions = (
        *(
            dataclasses.replace(c, reads=trawl) if c.name == "room_to_grow" else c
            for c in decl.conditions
        ),
        Condition("running", pb.running, frozenset({pb.KIND})),
        Condition("trawl_reads", trawl_reads, trawl),
        Condition(
            "out_of_band",
            lambda x: x.after("stock") >= EDGE,
            frozenset({"stock", LATCH}),
            posterior=True,
        ),
    )
    return dataclasses.replace(
        decl,
        actions=tuple(acts),
        tau=tau,
        scope={
            **decl.scope,
            "open": decl.scope["open"] | {LATCH},
            "recovery": frozenset({"stock"}),
        },
        conditions=conditions,
        roles=Roles(
            {**d.MU, "office-agent": frozenset({"steward"})},
            d.GRANTS | grants | {("*", "restock", "recovery")},
        ),
        shape={**decl.shape, LATCH: str},
        couplings=(band_coupling("stock", EDGE, CLEAR, LATCH),),
        playbook=PLAYS,
        ledger=ap.LEDGER,
        events=ap.EVENTS,
    )


def identify(i):
    """E1b's stand-in authority; the office's agent too, with no claims once withdrawn (C-B4.5)."""
    if i["credential"] not in (STEWARD, WITHDRAWN):
        return ap.AUTHORITY.identify(i)
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    if i["credential"] == WITHDRAWN:
        return {"actor": Who(AGENT.subject), "verdict": ex.ALLOWED}
    return {"actor": AGENT, "verdict": ex.ALLOWED}


def gauge(var):
    """A gauge's view: no reading while the world marks ``var`` out, else the stock's record."""

    def view(world, key):
        mark = world.record((key[0], var))
        return None if mark is not None and mark[0] == "out" else world.record(key)

    return view


class Run(ap.Run):
    """E1b's run on F1's office world, with the latch book, the gauges that fail and the handler; with
    ``rules`` and ``fills`` as in E1b's run."""

    def __init__(self, rules=None, fills=()):
        self.decl, self.ledger, self.heads, self.held = declared(), [], {}, []
        latches = {(c, LATCH): "green" for c in d.CASES}
        self.world = pb.Office(
            {**d.RECORDS, **latches, pb.REGISTER: "running"}, dynamics=ap.regrowth
        )
        views = {"sonar": gauge("stock_sonar"), "trawl": gauge("stock_trawl")}
        sensors = [
            Sensor(n, self.world, r, view=views.get(n), procedure=p)
            for n, (r, p) in d.GAUGES.items()
        ]
        sensors += [
            pb.register_sensor(self.world),
            Sensor("latch book", self.world, {LATCH: LATCH}, procedure="latch record"),
        ]
        b = emulated_bind(
            self.decl,
            sensors,
            Actuator(self.decl, self.world, alias=d.ALIAS),
            components.Custodian(identify, self.pipeline),
            oracle_calls=components.oracle_calls(d.MEASURES),
            handler=self.hold,
        )
        wraps = dict(fills)
        if rules is not None:
            wraps["rule check"] = lambda decl, plain: ap.several(decl, plain, *rules)
        got = b.filling.fills
        got = {**got, **{k: w(self.decl, got[k]) for k, w in wraps.items()}}
        b = dataclasses.replace(b, filling=dataclasses.replace(b.filling, fills=got))
        self.ev = Evaluator(b, **BASE)
        self.x = {"world": {}, "held": ex.HeldState(dict.fromkeys(d.CASES))}

    def hold(self, move, guard, reason):
        """The handler (C-B5.24): a restock the trawl cannot read is held for the warden."""
        if move.action != "restock" or guard[1] != "trawl_reads":
            return None
        self.held.append(
            f"{move.action} {move.case} held for the warden: {guard[0]} {guard[1]}, {reason}"
        )
        return "hold"


def reading(v):
    """The regime, the stock and the latch the call's case read, and each warning's name."""
    act, decision = v["request.draft"], v["reply.result"].decision
    seen = v["observation.observation"] or {}
    shown = [
        pb.number(r.value) for k in (pb.KIND, "stock", LATCH) if (r := seen.get((act.case, k)))
    ]
    warned = [n for _, n in getattr(decision, "warnings", ())]
    return " ".join([*shown, *(["warn", *warned] if warned else [])]) or None


BASE_GAME = ap.Game("extended fishery, path B's plays", "bay", Run, reading)
"""``spec/`` alone on the declaration."""
NODE_GAME = dataclasses.replace(
    BASE_GAME, run=lambda: Run((d.RULES, d.ENTRIES), {"measure inputs": slots.from_update})
)
"""E1b's rules, judged on E2's estimate from the move's update."""


def move(action, who=None, case=None, **params):
    args = {"credential": who, "case": case, "params": params}
    return (action, {k: v for k, v in args.items() if v})


def haul(who, amount, case=None):
    return move("harvest", who, case, haul=amount)


def outside(change):
    """The world moves by itself, carried on a survey's block (a read, so no move goes stale)."""
    return ("survey", {"credential": SCIENTIST, "outside": change})


SEQUENCES = {
    "band": [
        ("open_season", {}),
        outside({"stock": 27.0}),
        haul(SKIPPER_1, 3.0),
        outside({"stock": 27.0}),
        haul(SKIPPER_1, 1.0),
        haul(SKIPPER_1, 2.0),
        move(LATCH, STEWARD, latch="amber"),
        outside({"stock": 28.0}),
        haul(SKIPPER_1, 1.0),
        outside({"stock": 34.0}),
        haul(SKIPPER_1, 1.0),
        move(LATCH, STEWARD, latch="green"),
        outside({"stock": 21.0}),
        haul(SKIPPER_1, 2.0),
        ("open_season", {"case": "shoal"}),
        move(LATCH, WITHDRAWN, "shoal", latch="amber"),
    ],
    "recovery": [
        ("open_season", {}),
        outside({"stock": 15.0, "stock_sonar": "out"}),
        haul(SKIPPER_1, 1.0),
        move("recover", STEWARD),
        haul(SKIPPER_1, 1.0),
        move("restock", STEWARD, amount=3.0),
        ("list", {"credential": STEWARD}),
        outside({"stock_trawl": "out"}),
        move("restock", STEWARD, amount=1.0),
        move("restock", amount=1.0),
    ],
    "wind-down": [
        ("open_season", {}),
        ("open_season", {"case": "shoal"}),
        outside({pb.KIND: "reduced", "stock": 17.0}),
        haul(SKIPPER_2, 1.0, "shoal"),
        move("restock", amount=3.0),
        outside({pb.KIND: "draining"}),
        haul(SKIPPER_1, 1.0),
        ("list", {"credential": STEWARD}),
        move("close_season", STEWARD),
        move("close_season", STEWARD, "shoal"),
        move("restock", case="shoal", amount=1.0),
    ],
}
EXPECTED = {"band": [13], "recovery": [], "wind-down": []}
"""The calls where the node's rules go beyond ``spec/``'s: the band's last haul, below the floor."""


def played(name):
    """A sequence through the node beside ``spec/``, each listing an ``abci_query``: a dict of the
    labels, the base, the node's rows, the lines, the status, the listings, the calls that differ and
    what the node's handler held."""
    calls, points = queries.split(SEQUENCES[name])
    plan = ap.actors.calls(NODE_GAME, calls, ap.CREDENTIAL)
    base = ap.actors.on_base(BASE_GAME, calls, ap.CREDENTIAL)
    lists = queries.on_base(BASE_GAME, calls, points, ap.CREDENTIAL)
    made = []
    kept = dataclasses.replace(NODE_GAME, run=lambda: made.append(NODE_GAME.run()) or made[-1])
    with compare.serving(queries.ListingApp(kept)) as home:
        node, listings = queries.on_node(home.rpc, plan, points)
    labels = [label for label, _ in plan]
    lines, status = queries.report(BASE_GAME, labels, base, node, points, lists, listings)
    differ = compare.differs(base, [o for o, _, _ in node])
    keys = ("labels", "base", "node", "lines", "status", "listings", "differ", "held")
    return dict(
        zip(keys, (labels, base, node, lines, status, listings, differ, made[0].held), strict=True)
    )


def main():
    status = 0
    for name, said in (("band", "N2"), ("recovery", "N3"), ("wind-down", "N6, and N5's restock")):
        run = played(name)
        print(f"sequence {name} ({said}): spec/ alone, and E1b's rules on E2's estimate")
        print(*run["lines"], sep="\n")
        for h in run["held"]:
            print(f"  the handler: {h}")
        print()
        ok = run["differ"] == EXPECTED[name] and (run["status"] == 0 or bool(EXPECTED[name]))
        status |= not ok
    print(f"exit status {status}")
    return status


if __name__ == "__main__":
    sys.exit(main())
