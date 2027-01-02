# The firm at level 1: the deploy record

WP40-G4.1, default 17: the standard rig path as `docs/guides/simple-game.md` teaches it. The game's one file was copied into an empty folder outside the repository, under the session scratchpad in a folder named for the unit, and run by one command to its first answered move. First run on Fri 01 Jan 2027 at 18:36:54, and run again at 19:26:03 (America/New_York) in a folder named for WP40-L1b, after that unit took the guide's fixed `play()` into the game. `$BYOO` is this worktree's root and `$DEPLOY` the empty folder. Both are written as variables here so that no local path is committed.

## Commands typed, as typed, with the two paths written as `$BYOO` and `$DEPLOY`

```text
mkdir -p $DEPLOY
cp $BYOO/notes/mission-3/games/firm/level1/firm.py $DEPLOY/
cd $DEPLOY
PYTHONPATH=$BYOO/spec:$BYOO/tests uv run --project $BYOO --frozen python firm.py
```

The output, whole. The first line is the first answered move:

```text
ann assigns w1 to ben: admitted and applied; w1 is with ben
ann assigns w2 to ben: refused (not admissible: qualified); w2 is unassigned
ann assigns w3 to ben: refused (not admissible: has_capacity); w3 is unassigned
ann assigns w2 to cal: admitted and applied; w2 is with cal
ben completes w1: admitted and applied; w1 is done
ann assigns w3 to ben: admitted and applied; w3 is with ben
```

## Files written

| File | Lines |
|---|---|
| `firm.py` (copied whole, `rig()` inside it, as `tool_library.py` carries its own) | 126 |

## Totals, from an empty folder to a running game

| Files | Lines | Commands |
|---|---|---|
| 1 | 126 | 4 (`mkdir`, `cp`, `cd`, the run) |

No byoo file was changed, and the run needed no configuration, no sensor, no actuator of the game's own, and no credential.

## Steps that wait on phase 4

- **The installed package.** byoo is not yet a package. So the run puts the repository's `spec` and `tests` on `PYTHONPATH` and borrows its environment with `--project`. Once byoo is installed, the run becomes `python firm.py`.
- **The MCP server.** Players reach the game through the function `play()` returned by `rig()`. No MCP server serves it yet.
- **The command line.** There is no byoo command to start or query the game. The file's own `__main__` plays a fixed set of moves.
- **The image.** No container image runs the game. The run above uses the local Python environment.
