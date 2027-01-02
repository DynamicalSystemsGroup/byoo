# The fishery at level 1: the deploy record (WP40-G0; default 17)

The fishery's level 1 is its contract example, `tests/contract_examples/fishery.py` (the scope's section 10). This record deploys it on the standard rig path as `docs/guides/simple-game.md` teaches it, the same way the four level 1 games were deployed, so that their counts stand beside it (D-2, R-11). The example is not rebuilt here; WP36 owns it.

The example has no `rig()` and no `__main__`: its own `Run` binds it for the tests through test support's `emulated_bind`. So one file is written beside the copy, `fishery_rig.py`, which binds the game as the guide's `rig()` binds its own and plays four moves. The example imports nothing else from `tests/contract_examples/`; it imports `support.harness` and `support.world` from `tests/support`, which the run puts on the path as the other four runs do.

Run on Fri 01 Jan 2027 at 20:53 (`TZ=America/New_York date`) in the session scratchpad's folder `WP40-G0/fishery`, after a first attempt at 20:52 in `WP40-G0/deploy-fishery` (below). `$BYOO` is the byoo checkout (here the unit's worktree) and `$DEPLOY` the empty folder. The environment was installed as byoo's `README.md` says; installing it is not counted.

## Commands typed, in order

```sh
BYOO=<the byoo checkout>
DEPLOY=<the scratchpad>/WP40-G0/fishery
mkdir "$DEPLOY"
ls -A "$DEPLOY" | wc -l          # 0: the folder is empty
cp "$BYOO/tests/contract_examples/fishery.py" "$DEPLOY/"
#   here fishery_rig.py was written by hand in the folder (below)
cd "$DEPLOY"
PYTHONPATH="$BYOO/spec:$BYOO/tests" uv run --project "$BYOO" --frozen python fishery_rig.py
```

The output, whole (exit status 0). The first line is the first answered move: the season opened, admitted by the base and applied.

```text
the warden opens the season: admitted and applied; catch 0, stock 40
the warden hauls 4:          admitted and applied; catch 4, stock 36
the warden hauls 8:          refused (not admissible); catch 4, stock 36
the warden hauls 6:          admitted and applied; catch 10, stock 30
```

The haul of 8 is refused by the MUST guard `under_quota`: the catch would be 12 against a quota of 10.

## Files written

| File | Lines | How |
|---|---|---|
| `fishery.py` | 269 | copied whole from `tests/contract_examples/`; not edited after the copy |
| `fishery_rig.py` | 45 | written by hand, below |

`fishery_rig.py`, whole:

```python
"""The fishery's contract example, bound by a rig() as docs/guides/simple-game.md binds its game."""

from fishery import ALIAS, CASE, MEASURES, START, Yard, fishery, gauges, regrowth
from functional.base import Act, HeldState, Shock
from functional.evaluate import Evaluator
from logical.binding import bind
from logical.components import BASE, Custodian, oracle_calls
from support.world import Actuator, EmulatedWorld


def rig():
    """The fishery bound to the base, as a function that plays one move and says how it went."""
    world = EmulatedWorld({(CASE, k): v for k, v in START.items()}, dynamics=regrowth)
    sensors = gauges(world)  # the two gauges of the stock and the tally of the catch and quota
    actuator = Actuator(fishery(), world, alias=ALIAS)
    measures = oracle_calls(MEASURES)  # the metric's measure; the guide's game has no metric
    bound = bind(fishery(), sensors, actuator, Custodian(Yard().identify), oracle_calls=measures)
    resolve = Evaluator(bound, **BASE).resolve
    state = {"world": world.snapshot(), "held": HeldState({CASE: None})}

    def play(action: str, **params: object) -> str:
        nonlocal state
        request = {"credential": "any", "draft": Act(action, CASE, params)}
        nothing_else = {
            "disturbance input": {"disturbance": Shock()},
            "receipt input": {"receipts": ()},
        }
        state, seen = resolve(state, {"request": request, **nothing_else})
        r = seen["reply.result"]  # the result: the decision and, where a move was made, its state
        d, said = r.decision, r.decision_state  # admitted, admitted with a warning, or refused
        found = [kinds for _, kinds, _ in d.refusals] if said == "refused" else d.warnings
        why = found[0] if found else ()  # the first reason: a refusal's kinds, or a warning
        said += (f" ({why[0]})" if why else "") + (f" and {r.move_state}" if r.move_state else "")
        facts = world.values()
        return f"{said}; catch {facts[(CASE, 'catch')]:g}, stock {facts[(CASE, 'stock')]:g}"

    return play


if __name__ == "__main__":
    play = rig()
    print("the warden opens the season:", play("open_season"))
    print("the warden hauls 4:         ", play("harvest", haul=4))
    print("the warden hauls 8:         ", play("harvest", haul=8))
    print("the warden hauls 6:         ", play("harvest", haul=6))
```

The `play()` body is the guide's, with the bay's catch and stock in place of a tool's stage. It takes no card and no case: the authority verifies any credential, and the bay is the one case. Beside the world it starts with (the bay's facts and its regrowth, where the guide's holds nothing), three things differ from the guide's binding: the three kit sensors in place of `[]`, the actuator's `alias` for the two gauges, and `oracle_calls`.

**The first attempt.** The rig was first written with the guide's binding as it stands, `bind(game, sensors, actuator, Custodian(identify))`. Its run stopped at `bind` with `NullPartError: 'fishery rig': 'oracle calls' is null, its owner 'metric' present`. The fishery declares a metric, `overcatch`, and the base refuses a metric with no oracle to compute its measure; the guide's game has no metric, so the guide does not show one. Adding `oracle_calls(MEASURES)` (two imports widened, a `measures` line added, and `oracle_calls=measures` passed to `bind`) made the next run answer. The clean pass above is that path typed again with the fixed file: one failed run and one edit fewer.

## Totals, from an empty folder to a running game

| Files | Lines | Commands |
|---|---|---|
| 2 (one copied, one written) | 314 (269 copied, 45 written) | 4 (`mkdir`, `cp`, `cd`, the run) |

Not counted: the two lines that set `$BYOO` and `$DEPLOY`, and the `ls` that checks the folder is empty. Nothing in byoo was changed.

## Beside the four level 1 games

Each record counted its commands a little differently, so the last column counts the same steps for all five: make the folder, copy in, enter it, run. The lines are each file as it now stands on `dev`.

| Game | Files | Lines | Lines written beside the copy | Commands, as recorded | Steps, counted alike |
|---|---|---|---|---|---|
| guild | 1 | 93 | 0 | 6 (with the two path settings) | 4 |
| firm | 1 | 127 | 0 | 4 | 4 |
| media outlet | 1 | 145 | 0 | 3 (joined by `&&`) | 4 |
| crate relay (supply chain) | 1 | 212 | 0 | 4 | 4 |
| **fishery** (contract example) | 2 | 314 | 45 | 4 | 4 |

The four games each carry their `rig()` and `__main__` in their one file; the fishery carries neither, so the deployer writes them. It is also the only one of the five with a metric, so the only one whose binding needs an oracle, and the only one whose actuator needs an alias (two gauges read one fact). The crate relay binds one sensor; the fishery binds three.

## Steps that wait on phase 4

- **The installed package.** byoo is not yet a package, so the run puts the checkout's `spec` and `tests` on the path and borrows its locked environment (`--project "$BYOO"`). The fishery also imports test support's `emulated_bind` at load, though the rig does not use it.
- **The MCP server.** The warden's moves are calls to `play()` in process; no MCP server serves the game.
- **The command line.** No byoo command starts or plays a game; `fishery_rig.py`'s `__main__` plays a fixed run.
- **The image.** No container image carries the base and the game; the run uses the checkout's environment.
