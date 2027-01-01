# The crate relay at level 1: the deploy record

WP40-G2.1's deploy record (D-2, R-11; the scope's default 17): the game taken from an empty folder outside the repository to its first answered move, on the standard rig path that `docs/guides/simple-game.md` teaches. Run on Fri 01 Jan 2027 at 18:50 (`TZ=America/New_York date`). `<scratch>` is the session's scratch folder and `<byoo>` the byoo checkout, installed as its README says; both stand in for local paths.

## Commands typed, in order

```sh
mkdir -p <scratch>/WP40-G2.1/relay
ls -A <scratch>/WP40-G2.1/relay | wc -l          # 0: the folder is empty
cp <byoo>/notes/mission-3/games/supply_chain/level1/crate_relay.py <scratch>/WP40-G2.1/relay/
cd <scratch>/WP40-G2.1/relay
PYTHONPATH=<byoo>/spec:<byoo>/tests uv run --project <byoo> --frozen python crate_relay.py
```

The last command's first lines, pasted (the whole run is the README's, the same 32 lines; exit status 0):

```text
open the chain: admitted
week demand | orders works hub depot shop | stock-backlog works hub depot shop
   1      6 |          6   6   6   6 |    18    18    18    18  admitted
   2      6 |          6   6   6   6 |    18    18    18    18  admitted
```

The first answered move is the first line: the chain opened, admitted by the base.

## Files written

| File | Lines | How |
|---|---|---|
| `crate_relay.py` | 209 | copied whole; its `rig()` binds the game as the guide's does: `bind(game(), sensors, Actuator(game(), world), Custodian(identify))`, over a stand-in world that holds the chain's facts, with one kit sensor reading them back |

## Totals, from an empty folder to a running game

| Files | Lines | Commands |
|---|---|---|
| 1 | 209 | 4 (the `ls` only checks the folder is empty, so it is not counted) |

Nothing in byoo was changed. Its `spec` and `tests` folders are put on the path, as the guide's command does, because byoo is not yet an installed package. The rig imports the stand-in world, the kit sensor and the kit actuator from `tests/support`.

## Steps that wait on phase 4

- **An installed base.** With no installed package, the run reaches into the checkout through `PYTHONPATH` and `--project`.
- **The MCP server.** Players call `play()` in process; no operations interface serves the game.
- **The command line.** No `byoo` command starts, lists or plays a game; the file's own `__main__` plays a fixed run.
- **The image.** No container image carries the base and the game.
