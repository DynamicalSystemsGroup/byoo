"""What the extended fishery declares beyond ``spec/``'s forms, run through the node (WP36-E1c; D-2).

Phase 3 proof, not the base (R-18 as 02:21 reads it).

On E1b's run (``applied.py``) and the harness of WP33 and WP35, imported and not edited:

- **the two blocks** (gap 3; C-P2.1, C-P2.2, C-P2.10): ``spec/`` holds a case's position as stage,
  step and status, affordance by stage and a start action as one afforded where no case is held, so
  starts, re-entry and a repeated AICC loop run through the node on :func:`shaped`'s declaration.
  ``GameDeclaration`` has no block form and none of their refusals (S2 F2 (c)), so :data:`BLOCKS` and
  :func:`check_blocks` stand beside it;
- **the kinds of fact** (gap 4; C-P1.2, C-P1.3, C-P1.6, C-P1.8): ``GameDeclaration`` declares a shape
  for each kind and nothing more (S1 F2), so :data:`WORLD` and :func:`check_world` stand beside it:
  each kind's one authority, what byoo does with it, a write's refused-confirm status, a derived kind
  and its inputs, and the world model's comparable version;
- **a deviation** (C-P2.7, C-P4.1, C-K1.6, C-B5.13, C-B5.18): ``spec/`` has no deviation (gap E1c-G1),
  so a place is declared as an action of its name, :data:`PLACES` marks it, and three fills stand in:
  the state check refuses a deviation with no rationale as not admissible, and the events and ledger
  rules raise and log an admitted deviation as a base event whatever the slot names;
- **identity-less repeats** (gap 5; C-B5.26, G-T2 with F-2): :func:`repeated` sends two identical
  calls in one batch held by C5's count rule; entry's nonce (WP35's M1) keeps them two.
"""

import dataclasses
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
import c5
from functional import base as ex
from functional.base import Pos
from logical.declarations import Action

d = ap.d


@dataclasses.dataclass(frozen=True)
class Lifecycle:
    """C-P2.1's first block: stages that may be re-entered, with no final state, and the stage a case
    enters first; ``inside`` is a step it would sit in, which C-P2.2 refuses."""

    name: str
    stages: tuple[str, ...]
    entry: str
    inside: str | None = None


@dataclasses.dataclass(frozen=True)
class Loop:
    """C-P2.1's second block, an AICC loop: steps that repeat, inside one lifecycle stage (C-P2.2)."""

    stage: str | None
    steps: tuple[str, ...]


STEPS = ("ask", "ingest", "conform", "confirm")
BLOCKS = (Lifecycle("season", ("open", "closed"), "open"), Loop("open", STEPS))
"""The season's lifecycle, and the open stage's loop of landings."""
PLACES = ("close_early",)
"""The deviation places, each declared as an action of its name (C-B5.13): the warden closes early."""


def stepped(action, at, p):
    """The position maps: a close or a deviation closes the season; a start or a re-opening enters the
    open stage at the loop's first step; a harvest moves the loop on, round its steps; else unchanged."""
    if action in ("close_season", *PLACES):
        return Pos("closed")
    if action == "open_season" or at is None:
        return Pos("open", STEPS[0])
    if action == "harvest":
        k = STEPS.index(at.aicc_step) + 1 if at.aicc_step in STEPS else 0
        return Pos("open", STEPS[k % len(STEPS)])
    return at


def shaped(decl):
    """E1a's declaration with the season opened again once closed (the start action an ordinary action
    on a held case, C-P2.10, granted the warden there), the loop's steps in the position, and the early
    close, granted the warden."""
    again = dataclasses.replace(decl.action("open_season"), at=(None, "closed"))
    early = Action("close_early", frozenset({"rationale"}), ("open",), rule=d.SHOWN)
    acts = tuple(again if a.name == "open_season" else a for a in decl.actions)
    more = {("warden", PLACES[0], "open"), ("warden", "open_season", "closed")}
    roles = dataclasses.replace(decl.roles, grants=decl.roles.grants | more)
    return dataclasses.replace(decl, actions=(*acts, early), tau=stepped, roles=roles)


def check_blocks(decl, blocks=BLOCKS):
    """C-P2.1, C-P2.2 and C-P2.10 at assembly, beside the declaration: each a ``ValueError`` naming the
    block, stage or step; a malformed list of blocks is refused, never a crash (the 09:55 rule)."""
    try:
        _blocks(decl, tuple(blocks))
    except (TypeError, AttributeError) as e:
        raise ValueError(f"the blocks are malformed: {e}") from e


def _blocks(decl, blocks):
    for b in blocks:
        if type(b) not in (Lifecycle, Loop):
            raise ValueError(
                f"{b!r} is a third block form, neither a lifecycle nor a loop (C-P2.1)"
            )
        names = b.stages if type(b) is Lifecycle else b.steps
        if type(names) is not tuple or not all(isinstance(s, str) for s in names):
            raise TypeError(f"{b!r} names its stages or steps as other than a tuple of text")
        if not names:
            raise ValueError(f"{b!r} has no stages or steps (C-P2.1)")
    lives = [b for b in blocks if type(b) is Lifecycle]
    stages = {s for b in lives for s in b.stages}
    for b in lives:
        if b.inside is not None:
            raise ValueError(f"the lifecycle {b.name!r} sits inside the step {b.inside!r} (C-P2.2)")
    for b in blocks:
        if type(b) is Loop and b.stage not in stages:
            raise ValueError(f"the loop of {b.steps} sits outside a stage (C-P2.2)")
        if type(b) is Loop and (both := sorted(stages & set(b.steps))):
            raise ValueError(
                f"the step {both[0]!r} is a stage: an AICC step is not a stage (C-P2.2)"
            )
    named = {s[0] if isinstance(s, tuple) else s for a in decl.actions for s in a.at} - {None}
    if lost := sorted(named - stages):
        raise ValueError(f"the stage {lost[0]!r} is in no lifecycle (C-P2.1)")
    entries = {b.entry for b in lives}
    for a in (a for a in decl.actions if None in a.at):
        try:
            to = decl.tau(a.name, None, {})
        except Exception as e:  # the game's position map: refused, never a crash
            raise ValueError(f"the start action {a.name!r}'s position map raised {e!r}") from e
        if getattr(to, "stage", None) not in entries & stages:
            raise ValueError(f"the start action {a.name!r} is not declared at the entry (C-P2.10)")


@dataclasses.dataclass(frozen=True)
class Kind:
    """C-P1's kind of fact: its authorities (exactly one, C-P1.2), what byoo does with it (read, write
    or observation), for a write what a refused confirm leaves (C-P1.3), and for a derived kind the
    kinds it derives from (C-P1.8; None is not derived)."""

    name: str
    authority: tuple[str, ...]
    does: str
    refused: str | None = None
    derived_from: tuple[str, ...] | None = None


@dataclasses.dataclass(frozen=True)
class World:
    """The world model's name, its comparable version (C-P1.6) and its kinds of fact."""

    name: str
    version: object
    kinds: tuple[Kind, ...]


STATUSES = ("deferred", "staged", "compensated")
DOES = ("read", "write", "observation")
WORLD = World(
    "extended fishery",
    1,
    (
        Kind("stock", ("registry",), "write", "deferred"),
        Kind("catch", ("registry",), "write", "staged"),
        Kind("quota", ("registry",), "read"),
        Kind("stock_sonar", ("sonar",), "observation"),
        Kind("stock_trawl", ("trawl",), "observation"),
        Kind("headroom", ("tally",), "observation", derived_from=("catch", "quota")),
    ),
)
"""The fishery's kinds: the registry holds the three facts, each gauge its own reading, and the tally
computes the quota's headroom from the catch and the quota, observed and never written."""


def check_world(world, decl):
    """C-P1.2, C-P1.3, C-P1.6 and C-P1.8 at assembly, beside the declaration: the version the world
    model reports, or a ``ValueError`` naming the kind; a malformed one is refused, never a crash."""
    try:
        return _world(world, decl)
    except (TypeError, AttributeError) as e:
        raise ValueError(f"the world model is malformed: {e}") from e


def _world(world, decl):
    v = world.version
    if not (type(v) is int or type(v) is tuple and v and all(type(x) is int for x in v)):
        raise ValueError(f"the world model {world.name!r} carries no comparable version (C-P1.6)")
    kinds = tuple(world.kinds)  # once: a generator would be used up by the names
    names = [k.name for k in kinds]
    if twice := sorted({n for n in names if names.count(n) > 1}):
        raise ValueError(f"two kinds named {twice[0]!r}")
    for k in kinds:
        if len(k.authority) != 1:
            raise ValueError(f"the kind {k.name!r} names {len(k.authority)} authorities (C-P1.2)")
        if k.does not in DOES:
            raise ValueError(f"the kind {k.name!r} does {k.does!r}, not one of {DOES} (C-P1.3)")
        if k.derived_from is not None:
            if not k.derived_from:
                raise ValueError(f"the kind {k.name!r} is derived with no inputs (C-P1.8)")
            if k.does != "observation":
                raise ValueError(f"the kind {k.name!r} is derived but declared {k.does!r} (C-P1.8)")
            if lost := sorted(set(k.derived_from) - set(names)):
                raise ValueError(f"the kind {k.name!r} derives from the undeclared {lost[0]!r}")
        if k.does == "write" and k.refused not in STATUSES:
            raise ValueError(f"the write {k.name!r} declares no refused-confirm status (C-P1.3)")
    used = set(decl.shape) | {v for a in decl.actions for v in a.written({})} | set(d.KINDS)
    if lost := sorted(used - set(names)):
        raise ValueError(f"the kind {lost[0]!r} names no authority (C-P1.2)")
    return v


def check_places(decl):
    """C-K1.6 at assembly: each deviation place is a declared action with a role granted to it."""
    try:
        granted = {name for _, name, _ in decl.roles.grants}
    except (TypeError, AttributeError, ValueError) as e:  # ValueError: a grant not of three
        raise ValueError(f"the grants are malformed: {e}") from e
    for p in PLACES:
        if decl.action(p) is None or p not in granted:
            raise ValueError(f"the deviation place {p!r} has no role granted (C-K1.6)")


def _rationale(params):
    return isinstance(r := params.get("rationale"), str) and bool(r.strip())


def said(decl, plain):
    """The state check, a deviation with no rationale refused as not admissible, naming its place."""

    def fill(i):
        out, u = plain(i), i["move"]
        if u is None or u.action not in PLACES or _rationale(u.params):
            return out
        v = out["verdict"]
        found = list(zip(v.kinds, v.names, strict=True)) if v.status == "refused" else []
        return {**out, "verdict": ex.refused([*found, ("not admissible", u.action)], reads=v.reads)}

    return fill


def raised(decl, plain):
    """The events, with an admitted deviation's own: a base event of kind ``deviation``."""

    def fill(i):
        out, dec, after = plain(i), i["decision"], i["held_after"]
        u = getattr(dec, "move", None)
        first = ex.repeat_events(i) is None and not isinstance(dec, ex.Refusal)
        if not (first and u is not None and u.action in PLACES):
            return out
        who = (after.n - 1, i["actor"], i["roles"] if i["actor"] else None)
        e = ex.Event(
            "deviation", u.case, *who, {"place": u.action, "rationale": u.params["rationale"]}
        )
        return {**out, "events": (*out["events"], e)}

    return fill


def logged(decl, plain):
    """The ledger rules, with every deviation's event logged whether or not the slot names it (C-P4.1):
    through the custodian's pipeline, to no store the slot names; once, where the slot names it."""
    named = any(r.kind == "deviation" for r in decl.ledger or ())

    def fill(i):
        out = plain(i)
        kept = (
            []
            if named
            else [(e, dict(e.payload), ()) for e in i["events"] if e.kind == "deviation"]
        )
        return {**out, "payloads": (*out["payloads"], *kept)}

    return fill


FILLS = {"state check": said, "raise events": raised, "ledger rules": logged}


def where(v):
    """The position of the call's case after it: stage and step, or none for a case not held."""
    act = v.get("request.draft")
    at = act and v["advance.held"].sigma.get(act.case)
    return None if not at else "/".join(filter(None, (at.stage, at.aicc_step)))


def run(slot):
    """E1b's run on :func:`shaped`'s declaration with the deviation's fills and the ledger ``slot``."""
    return ap.Run(shaped=shaped, fills=FILLS, slot=slot)


SLOTTED = dataclasses.replace(ap.GAME, run=lambda: run((ap.LEDGER, ap.EVENTS)), reading=where)
BARE = dataclasses.replace(SLOTTED, run=lambda: run(((), ap.EVENTS)))
"""The game under E1b's ledger slot, which names no trigger for a deviation, and under an empty one."""
SKIPPER = {"credential": "tok-skipper-1"}
SEQUENCE = [
    ("open_season", {}),
    ("open_season", {**SKIPPER, "case": "shoal"}),
    ("open_season", {"case": "cove"}),
    *[("harvest", {**SKIPPER, "params": {"haul": 1.0}})] * 5,
    ("open_season", {}),
    ("close_season", {"case": "cove"}),
    ("open_season", {"case": "cove"}),
    ("close_early", {**SKIPPER, "case": "cove", "params": {"rationale": "storm warning"}}),
    ("close_early", {"case": "cove"}),
    ("close_early", {"case": "cove", "params": {"rationale": "storm warning"}}),
    ("open_season", {"case": "shoal"}),
]


def on_carrier(game, steps):
    """``steps`` through the node on the carrier beside ``game`` in process: ``(base, node rows,
    lines, app)``, the app holding the node's run, its state and its ledger."""
    plan, app = ap.actors.calls(game, steps, ap.CREDENTIAL), ap.carrier.Carrier(game)
    base = ap.actors.on_base(game, steps, ap.CREDENTIAL)
    with ap.compare.serving(app) as home:
        node = ap.carrier.on_node(home.rpc, [t for _, t in plan])
    return base, node, ap.c8.drive.report([label for label, _ in plan], base, node)[0], app


STAMP = ("nonce", "tag", "until")
"""What entry adds to each request it passes: the nonce, its instant and the tag (M1, M7a)."""
REPEAT = [
    ("open_season", {"as": "tok-warden"}),
    *[("harvest", {"as": "tok-skipper-1", "params": {"haul": 2.0}})] * 2,
]


def repeated(count=3):
    """:data:`REPEAT` in one group under C5's count rule, the batch held until all three are pooled:
    ``(base, node rows, calls held, groups)``."""
    groups = c5.calls(ap.GAME, REPEAT)
    base = c5.on_base(ap.GAME, REPEAT)
    with ap.compare.serving(c5.C5App(ap.GAME, count=count)) as home:
        node, late = c5.on_node(home.rpc, groups, count=count)
    return base, node, late, groups


def main():
    status = 0
    for name, game in (("E1b's ledger slot", SLOTTED), ("an empty ledger slot", BARE)):
        base, node, lines, app = on_carrier(game, SEQUENCE)
        print(f"sequence blocks, under {name}", *lines, sep="\n")
        print(
            *(f"  {z.env.kind} {z.env.case} {z.env.provenance}" for z in app.run.ledger), sep="\n"
        )
        status |= base != [o for o, _, _ in node]
    base, node, late, groups = repeated()
    labels = [label for group in groups for label, _ in group]
    lines, bad = c5.report(labels, base, node, late)
    print("\nsequence repeat, two identity-less harvests in one batch of 3", *lines, sep="\n")
    return status | bad


if __name__ == "__main__":
    sys.exit(main())
