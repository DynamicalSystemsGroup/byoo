"""N8's release and return, N9's second game, N10's outage, on E4's ledger through the node (WP37-F2c).

Phase 3 proof, not the base (R-18 as MISSION-3-decisions, Fri 01 Jan 2027, 02:21 reads it).

A2's picks (``../../synthesis.md``, section 5), built on E1b's fishery, E4's ledger
(``notes/mission-3/closure/fishery/ledger.py``), F1's register sensor and F2b's drain guard, all imported
and none edited, as are WP33's and WP35's harness. This module adds:

- **the second game** (T-2's R1, N9): a game over the fishery's deployment, declared with ``spec/`` as
  built. Its world model holds the version proposed with its content (the quota's upper bound) and the
  version in force with the index it starts at; the designer proposes, governance adopts or refuses, and
  the custodian enacts what was adopted (C-K1.3, C-P2.5, C-K2.7). Its one case's chain is the record of
  revisions (C-B3.8), and :func:`plan_of` reads from it the plan the fishery runs;
- **the fishery at a version** (N8): each version's declaration is F2b's drain with F1's ``running`` on
  ``harvest`` and the quota's upper bound the revision gives; the evaluator in force at each resolution
  index is the plan's (:class:`Switch`), and every entry names it (C-B3.3);
- **the anchoring pipeline** (T-3's R1, N9's proof and N10's integrity): E4's pipeline, which also hands
  each entry's hash to governance's holder as it is appended (C-B3.9, C-P4.4). An unreachable pipeline's
  cannot be determined (C-B3.13) is WP36-E4b's, not on ``dev``;
- **learning from a report** (N11): a proposal may name the report case it answers, one WP36-E3's
  reporting raised (:func:`raised`), and its entry records it (:func:`answered`).

``python revision.py`` runs the three runs and prints their lines.
"""

import dataclasses
import json
import math
import sys
import threading
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent)]

import drain as dr
import ledger as lg
from functional import base as ex
from functional.base import Pos, Who
from functional.evaluate import Evaluator
from logical import components
from logical.components import BASE
from logical.declarations import Action, Condition, EventKind, GameDeclaration, LogRule, Roles
from support.harness import emulated_bind
from support.world import Actuator, EmulatedWorld, Sensor
from tendermint.abci import types_pb2 as abci

q, pb, ap, d = dr.q, dr.pb, dr.ap, dr.d
c6 = q.c8.rg.c6
NAME, DEPLOYMENT = "extended fishery", "fishery"
FROM = f"{NAME} from"
"""The governed game's name in every entry's versions, and the second game's one case."""
ACTORS = {"designer": ("design",), "council": ("governance",), "custodian": ("operations",)}
ACTORS |= {"tribunal": ("adjudication",)}
WHO = {f"tok-{s}": Who(f"{ap.ISSUER}#{s}", claims) for s, claims in ACTORS.items()}
ROLES = Roles(
    {"design": frozenset({"designer"}), "governance": frozenset({"governance"})}
    | {"operations": frozenset({"custodian"}), "adjudication": frozenset({"adjudicator"})},
    frozenset(
        {("designer", "propose", "*"), ("governance", "adopt", "proposed")}
        | {("governance", "refuse", "proposed"), ("custodian", "enact", "adopted")}
        | {(r, "dispute", "adopted") for r in ("designer", "custodian")}
        | {("adjudicator", "adjudicate", "in adjudication")}
    ),
)
"""C-K1.3: each duty a role's, by stage; the designer may not adopt, nor governance enact."""
STAGES = {"propose": "proposed", "adopt": "adopted", "refuse": "in force", "enact": "in force"}
STAGES |= {"dispute": "in adjudication", "upheld": "adopted", "overturned": "in force"}


def answer(fields):
    """The report case a proposal answers, if it names one (N11)."""
    return {k: fields[k] for k in ("answers",) if k in fields}


EVENTS = (
    EventKind("staged", stage=True, fields=("stage",)),
    EventKind("proposal", action="propose", fields=("version", "bound"), derive=answer),
    EventKind("enacted", action="enact", fields=("version", "at")),
    EventKind("ruled", action="adjudicate", fields=("version", "ruling")),
)
LEDGER = (
    LogRule("staged", "ledger", ("stage",), sigma=True),
    LogRule("proposal", "ledger", ("version", "bound"), derive=lambda e, *_: answer(e.payload)),
    LogRule("enacted", "ledger", ("version", "at")),
    LogRule("ruled", "ledger", ("version", "ruling")),
    LogRule("refusal", "ledger", ("decision", "move_result")),
)


def answers_raised(x):
    """A proposal naming a report case names, as text, one the reporting game raised; one naming
    none answers none (N11). Cannot be determined where the register of reports gives no reading."""
    if x.params is not None and "answers" not in x.params:
        return True
    r, case = x.observation.get((x.case, "reports")), x.param("answers")
    if r is None or not isinstance(r.value, tuple | list):
        return None  # no register, or one of no form: cannot be determined (C-K2.3)
    return isinstance(case, str) and case in r.value


def as_adopted(x):
    """The version named is the one proposed."""
    r = x.observation.get((x.case, "proposed"))
    return None if r is None else r.value == x.param("version")


def proposal_formed(x):
    """A proposal names its version as text and a finite bound not under the quota's floor."""
    v, b = x.param("version"), x.param("bound")
    try:
        real = isinstance(b, int | float) and not isinstance(b, bool) and math.isfinite(b)
    except OverflowError:  # an int too long for a float (base defect 34)
        real = False
    return isinstance(v, str) and real and b >= q.BOUNDS[0]


def settled(x):
    """No actuation on the deployment awaits its receipt; cannot be determined while one does (C-B5.16)."""
    return None if x.actuation.get(x.case) else True


def after_in_force(x):
    """An enactment's index is an integer after the one in force, so no two ranges overlap; cannot be
    determined while an actuation on the deployment has no receipt (C-B5.16)."""
    r, at = x.observation.get((x.case, "from")), x.param("at")
    whole = isinstance(at, int) and not isinstance(at, bool)
    return None if r is None or x.actuation.get(x.case) else whole and at > r.value


def revisions():
    """The second game's declaration: propose, adopt, refuse and enact, over the deployment."""
    facts = frozenset({"proposed", "bound", "in_force", "from"})
    return GameDeclaration(
        "revisions",
        (
            Action(
                "propose",
                frozenset({"version", "bound", "answers"}),
                (None, "in force"),
                values=lambda p: {"proposed": p["version"], "bound": p["bound"]},
                guards=(("MUST", "proposal_formed"), ("MUST", "answers_raised")),
            ),
            Action("adopt", at=("proposed",)),
            Action("refuse", at=("proposed",)),
            Action("dispute", at=("adopted",), guards=(("MUST", "settled"),)),
            Action(
                "adjudicate",
                frozenset({"version", "ruling"}),
                ("in adjudication",),
                valid=lambda p: p.get("ruling") in ("upheld", "overturned"),
                guards=(("MUST", "as_adopted"),),
            ),
            Action(
                "enact",
                frozenset({"version", "at"}),
                ("adopted",),
                values=lambda p: {"in_force": p["version"], "from": p["at"]},
                guards=(("MUST", "as_adopted"), ("MUST", "after_in_force")),
            ),
        ),
        lambda action, at, p: Pos(STAGES[p["ruling"] if action == "adjudicate" else action]),
        dict.fromkeys(("proposed", "adopted", "in force", "in adjudication"), facts),
        (
            Condition("as_adopted", as_adopted, frozenset({"proposed"})),
            Condition("proposal_formed", proposal_formed, frozenset()),
            Condition("after_in_force", after_in_force, frozenset({"from"})),
            Condition("settled", settled, frozenset()),
            Condition("answers_raised", answers_raised, frozenset({"reports"})),
        ),
        roles=ROLES,
        ledger=LEDGER,
        events=EVENTS,
    )


def identify(i):
    """The association's authority, as E1b's stand-in: a credential it issued is verified."""
    if stop := ex.ended(i["after"]):
        return {"actor": None, "verdict": stop}
    who = WHO.get(i["credential"]) if isinstance(i["credential"], str) else None
    no = ex.refused([("credential not verified", "credential")])
    return {"actor": who, "verdict": ex.ALLOWED if who else no}


def appended(run, i, versions):
    """E4's pipeline (``ledger.Ledgered``) with ``versions`` in force, and the anchoring pipeline: each
    entry's hash handed to governance's holder (``run.holder``) as it is appended, read, never changed."""
    raised, out = {k.kind for k in run.decl.events}, []
    for e, payload, _ in i["payloads"]:
        how = "actuated" if e.kind in raised and not e.reported else None
        more = {"metric vector": d.VECTOR_VERSION} if e.kind == "measurement" else {}
        z = ex.entry(
            e, payload, versions=versions | more, provenance=how, predecessor=run.heads.get(e.case)
        )
        run.heads[e.case] = run.holder[e.case] = z.env.hash
        out.append(z)
    run.ledger.extend(out)
    return {"entries": tuple(out)}


class Revisions(ap.Run):
    """The second game on its emulated deployment record, the custodian's delivery its actuator."""

    def __init__(self, reports=None):
        self.decl, self.ledger, self.heads, self.holder = revisions(), [], {}, {}
        start = {"proposed": "1", "bound": q.BOUNDS[1], "in_force": "1", "from": 0}
        start |= {} if reports is None else {"reports": reports}
        self.world = EmulatedWorld({(DEPLOYMENT, k): v for k, v in start.items()})
        sensor = Sensor("deployment", self.world, procedure="release record")
        custodian = components.Custodian(identify, self.pipeline)
        b = emulated_bind(self.decl, [sensor], Actuator(self.decl, self.world), custodian)
        self.ev = Evaluator(b, **BASE)
        self.x = {"world": {}, "held": ex.HeldState({DEPLOYMENT: None})}

    def pipeline(self, i):
        return appended(self, i, {"revisions": "1"})


REVISIONS = q.Game("revisions", DEPLOYMENT, Revisions)


def raised(entries):
    """The report cases a reporting run's ledger shows raised: the case of each ``reported`` entry."""
    return tuple(z.env.case for z in entries if z.env.kind == "reported")


def answering(reports):
    """The second game with the register of reports ``reports`` on the deployment's record (N11)."""
    return dataclasses.replace(REVISIONS, run=lambda: Revisions(reports))


def answered(entries):
    """The report case each enacted version's proposal answers, read from the record of revisions."""
    out, said = {}, {}
    for z in lg.chains(entries).get(DEPLOYMENT, []):
        if z.env.kind == "proposal":
            said[z.payload["version"]] = z.payload.get("answers")
        if z.env.kind == "enacted" and said.get(z.payload["version"]) is not None:
            out[z.payload["version"]] = said[z.payload["version"]]
    return out


PLAN = ((0, "1", 20.0), (9, "2", 200.0), (14, "1", 20.0))
"""The plan the record of revisions gives: each version, its upper bound and the index it starts at.
Version 2's bound of 200 is the wrong one; the fix is the return to version 1."""
OTHER, REUSED = PLAN[:2], (*PLAN[:2], (14, "2", 12.0))
"""Another plan: the custodian never returned; and one reusing version 2's name, bounded at 12."""


def move(who, action, **params):
    return (action, {"credential": f"tok-{who}", "params": params})


STEPS = [
    move("designer", "propose", version="2", bound=200.0),
    move("designer", "adopt"),
    move("council", "adopt"),
    move("custodian", "enact", version="2", at=9),
    move("designer", "propose", version="1", bound=20.0),
    move("council", "adopt"),
    move("custodian", "enact", version="2", at=14),
    move("custodian", "enact", version="1", at=14),
    move("designer", "propose", version="3", bound=2000.0),
    move("council", "refuse"),
    move("custodian", "enact", version="3", at=18),
]
"""N9: proposed, adopted and enacted; the return the same way; a third proposal refused."""


def plan_of(entries):
    """The plan the record of revisions gives: version 1 from index 0, then each enacted revision
    with the bound of its proposal, read from the deployment's chain."""
    plan, bound = [(0, "1", q.BOUNDS[1])], {}
    for z in lg.chains(entries).get(DEPLOYMENT, []):
        if z.env.kind == "proposal":
            bound[z.payload["version"]] = z.payload["bound"]
        if z.env.kind == "enacted":
            plan.append((z.payload["at"], z.payload["version"], bound[z.payload["version"]]))
    return tuple(plan)


def started(plan, n):
    """The plan's release in force at resolution index ``n``: its start index, version and bound."""
    return next(p for p in reversed(plan) if p[0] <= n)


def in_force(plan, n):
    """The version in force at resolution index ``n``."""
    return started(plan, n)[1]


def read(versions):
    """An entry's release, ``(start index, version)``: a version's name may be reused, its start not."""
    return int(versions[FROM]), versions[NAME]


def version(bound):
    """The fishery's declaration at a version: F2b's drain, F1's ``running`` on ``harvest``, the
    quota's upper bound ``bound``, and E4's ledger slot."""
    decl, lo = dr.drained(), q.BOUNDS[0]
    fits = Condition(
        "quota_in_bounds",
        lambda x: lo <= x.after("quota") <= bound,
        frozenset({"quota"}),
        posterior=True,
    )
    run = ("MUST", "running")
    acts = [
        dataclasses.replace(a, guards=(run, *a.guards)) if a.name == "harvest" else a
        for a in decl.actions
    ]
    conditions = [fits if c.name == fits.name else c for c in decl.conditions]
    conditions.append(Condition("running", pb.running, frozenset({pb.KIND})))
    return dataclasses.replace(
        decl,
        actions=tuple(acts),
        conditions=tuple(conditions),
        ledger=(*lg.SLOT[0], LogRule("quota_set", "ledger", ("quota",))),
        events=(*lg.SLOT[1], EventKind("quota_set", action="set_quota", fields=("quota",))),
    )


@dataclasses.dataclass
class Switch:
    """The evaluator of the version in force at each resolution index. ``binding`` is the first
    version's, as the carrier wraps it; its identification and pipeline serve every version."""

    binding: object
    bound: dict
    run: object
    made: dict = dataclasses.field(default_factory=dict, init=False)

    def resolve(self, x, given):
        self.run.now = now = started(self.run.plan, x["held"].n)
        if now not in self.made:
            b, kept = self.bound[now[0]], ("identify", "ledger pipeline")
            binds = b.binds | {k: self.binding.binds[k] for k in kept}
            self.made[now] = Evaluator(dataclasses.replace(b, binds=binds), **BASE)
        return self.made[now].resolve(x, given)


class Fishery(ap.Run):
    """F1's run on the office's world with the register sensor, at the version the plan gives."""

    def __init__(self, plan=PLAN):
        self.plan, self.ledger, self.heads, self.holder = plan, [], {}, {}
        self.world = pb.Office({**d.RECORDS, pb.REGISTER: "running"}, dynamics=ap.regrowth)
        sensors = [
            Sensor(n, self.world, r, procedure=p, reports=lg.REPORTS.get(n))
            for n, (r, p) in d.GAUGES.items()
        ]
        sensors.append(pb.register_sensor(self.world))
        custodian = components.Custodian(ap.AUTHORITY.identify, self.pipeline)
        self.decls = {at: version(b) for at, _, b in plan}
        bound = {
            v: emulated_bind(
                x,
                sensors,
                Actuator(x, self.world, alias=d.ALIAS),
                custodian,
                oracle_calls=components.oracle_calls(d.MEASURES),
            )
            for v, x in self.decls.items()
        }
        self.now = plan[0]
        self.ev = Switch(bound[plan[0][0]], bound, self)
        self.x = {"world": {}, "held": ex.HeldState(dict.fromkeys(d.CASES))}

    @property
    def decl(self):
        return self.decls[self.now[0]]

    def pipeline(self, i):
        return appended(self, i, {NAME: self.now[1], FROM: str(self.now[0])})


def shift(posture):
    return pb.outside(pb.KIND, posture)


HAUL, QUOTA = pb.haul(pb.SKIPPER_1, 2.0), lambda x: ("set_quota", {"params": {"quota": x}})
SEASON = [
    ("open_season", {}),
    QUOTA(40.0),
    HAUL,
    shift("reduced"),
    HAUL,
    ("restock", {"params": {"amount": 2.0}}),
    shift("draining"),
    QUOTA(8.0),
    HAUL,
    shift("running"),  # index 9: version 2 started
    QUOTA(40.0),
    HAUL,
    shift("draining"),
    QUOTA(8.0),
    shift("running"),  # index 14: the return to version 1
    QUOTA(40.0),
    QUOTA(8.0),
    HAUL,
]
"""N10's outage, *reduced* then *draining*, drains the fishery for version 2; N8's wrong bound shows
at index 10 and is drained again for the return."""


def through(game, steps, credential, again_game=None):
    """``steps`` through the node on the carrier beside ``spec/``, then a fresh application given the
    stored blocks (on ``again_game`` if given): the base, rows, lines, status, replay lines, whether
    the replay agrees, and the two applications."""
    plan, made = ap.actors.calls(game, steps, credential), []
    games = iter([game, again_game or game])

    def make():
        made.append(c6.Carried(next(games)))
        return made[-1]

    rows, replay, same = c6.replayed(
        make, lambda app, home: ap.carrier.on_node(home.rpc, [t for _, t in plan])
    )
    base = ap.actors.on_base(game, steps, credential)
    lines, status = ap.carrier.report([label for label, _ in plan], base, rows)
    keys = ("base", "rows", "lines", "status", "replay", "same", "first", "again")
    got = (base, rows, lines, status, replay, same, *made)
    return dict(zip(keys, got, strict=True))


def revised():
    """N9's second game through the node, and its replay."""
    return through(REVISIONS, STEPS, "tok-designer")


def released(plan, holder=None):
    """The fishery's season at ``plan`` through the node; the replay at ``holder``'s plan if given."""
    game = q.Game(NAME, "bay", lambda: Fishery(plan), dr.reading)
    other = holder and dataclasses.replace(game, run=lambda: Fishery(holder))
    return through(game, SEASON, dr.WARDEN, other)


NEVER = ("e1",)
E1 = ("enact", STEPS[3][1] | {"identity": "e1", "unreachable": True})
LOST = [STEPS[0], STEPS[2], E1, STEPS[3], move("custodian", "dispute")]
"""An enactment never answered (``NEVER``), then a second enactment and a dispute."""


class Silent(q.c8.GameWorker):
    """C8's worker whose system of record never answers an enactment in ``NEVER``: no receipt."""

    def act(self, fields):
        return None if json.loads(fields["asked"])["identity"] in NEVER else super().act(fields)


def unanswered(steps=LOST):
    """``steps`` on the worker under (g) with :class:`Silent`, then a replay: as ``quota.proved``."""
    plan = [t for _, t in ap.actors.calls(REVISIONS, dr.node_of(steps), "tok-designer")]
    source, made, workers = REVISIONS.run(), [], []

    def make():  # the replay's system of record fails any read
        made.append(q.c8.Worked(REVISIONS, q.c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        workers.append(w := Silent(REVISIONS, source, home.rpc))
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return q.c8.on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = c6.replayed(make, play)
    base = ap.actors.on_base(REVISIONS, steps, "tok-designer")
    return base, rows, lines, same, tuple(made), workers[0]


def first_differing(first, again):
    """The resolution index of the first result the replay gives unlike the recorded one."""
    for a, b in zip(first.log, again.log, strict=False):
        if a != b:
            return json.loads(abci.ExecTxResult.FromString(a).data)["outcome"][3]
    return None


def named(entries):
    """Each run of indices whose entries name one version: ``[(first n, last n, version), ...]``."""
    out = []
    for z in entries:
        n, v = z.env.n, z.env.versions.get(NAME)
        out[-1:] = [(out[-1][0], n, v)] if out and out[-1][2] == v else [*out[-1:], (n, n, v)]
    return out


def kept(payload, keep):
    return " ".join(f"{k}={payload[k]}" for k in keep if k in payload)


def main():
    rev = revised()
    zs, held = rev["first"].run.ledger, rev["first"].run.holder
    print("sequence revisions (N9), the second game", *rev["lines"], *rev["replay"], sep="\n")
    keep = ("stage", "version", "bound", "at")
    print(f"the record of revisions, {len(zs)} entries, each with its index:")
    print(*(f"  {z.env.n:>2} {lg.shown(z)} {kept(z.payload, keep)}" for z in zs), sep="\n")
    print(f"  the holder's check: {lg.checked(zs, held)}")
    plan = plan_of(zs)
    print(f"  the plan it gives: {plan}")
    run = released(plan)
    zs, held = run["first"].run.ledger, run["first"].run.holder
    print("\nsequence season (N8, N10) at that plan", *run["lines"], *run["replay"], sep="\n")
    print("  versions the entries name, by index:", named(zs))
    print("  the holder's check:", lg.checked(zs, held))
    last = max(k for k, z in enumerate(zs) if z.env.case == "bay")
    dropped = [x for k, x in enumerate(lg.exported(zs)) if k != last]
    gone = lg.check_export(dropped)["bay"], lg.check_export(dropped, held)["bay"]
    print("  the bay's last entry dropped: without an anchor", gone[0], "; at the holder", gone[1])
    other = released(OTHER, holder=plan)
    at = first_differing(other["first"], other["again"])
    print(
        f"\nsequence season at {OTHER}, replayed by the holder at the adopted plan",
        *other["replay"],
        sep="\n",
    )
    print(f"  the first result unlike the recorded one: index {at}")
    ok = not rev["status"] and rev["same"] and plan == PLAN and not run["status"] and run["same"]
    ok = ok and all(v.anchored for v in lg.checked(zs, held).values()) and gone[0].ok
    ok = ok and gone[1].anchored is False and not other["status"] and at == 15
    base, rows, lines, same, (first, _), w = unanswered()
    calls = ap.actors.calls(REVISIONS, dr.node_of(LOST), "tok-designer")
    print("\nsequence lost (N9, C-B5.16), the enactment e1 never answered")
    print(*q.c8.lines_of([c[:27] for c, _ in calls], base, rows, set()), *lines[1:], sep="\n")
    held = [m.move.identity for m in first.run.x["held"].queue[DEPLOYMENT]]
    print(f"  queued, no receipt: {held}; in force: {w.world.record((DEPLOYMENT, 'in_force'))}")
    ok = ok and not q.compare_worker.differs(base, rows) and same and held == list(NEVER)
    print(f"exit status {int(not ok)}")
    return int(not ok)


if __name__ == "__main__":
    sys.exit(main())
