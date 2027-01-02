# The guild at level 1: the deploy record (WP40-G1.1; default 17)

This is the standard rig path as `docs/guides/simple-game.md` teaches it. The game's one file is copied into an empty folder outside the repository and run by one command. It is bound by the `rig()` the file already holds, the way that guide binds its game: the base, a stand-in world that holds nothing, and no change to byoo. It was first run Fri 01 Jan 2027, 18:36, and run again at 19:25 in the session scratchpad's folder `WP40-L1b/deploy-guild`, after WP40-L1b took the guide's fixed `play()` into the game. The environment must already be installed, as byoo's `README.md` says (`uv sync --frozen` in the checkout); installing it is not counted.

`$BYOO` is the byoo checkout (here the unit's worktree) and `$DEPLOY` is the empty folder. Each line below was typed once, in this order, and the output is pasted whole:

```sh
BYOO=<the byoo checkout>
DEPLOY=<the scratchpad>/WP40-L1b/deploy-guild
mkdir "$DEPLOY"
cd "$DEPLOY"
cp "$BYOO/notes/mission-3/games/guild/level1/guild_level1.py" .
PYTHONPATH="$BYOO/spec:$BYOO/tests" uv run --project "$BYOO" --frozen python guild_level1.py
```

```text
alice claims i1:   admitted and applied; i1 is claimed
bob claims i1:     refused (not afforded); i1 is claimed
bob claims i2:     admitted and applied; i2 is claimed
alice releases i1: admitted and applied; i1 is open
bob claims i1:     admitted and applied; i1 is claimed
```

The first line of output is the game's first answered move.

## Files written

| File | Lines | How |
|---|---|---|
| `guild_level1.py` | 93 | copied whole from the repository; nothing was edited after the copy |

## Totals, from an empty folder to a running game

- **Files:** 1.
- **Lines:** 93, all of them the game itself. The `rig()` and the identity check are about 35 of them, copied from the guide's pattern as it stands.
- **Commands:** 6. Two set where things are, one makes the folder, one enters it, one copies the game, and one runs it.

## Steps that wait on phase 4

- **The installed package.** byoo is not yet a package, so the run puts the checkout's `spec` and `tests` folders on the path and borrows the checkout's environment (`--project "$BYOO"`). An installed package would remove both, along with the `$BYOO` line.
- **The MCP server.** Players here call `play()` in process. Serving the game to agents over MCP waits on phase 4.
- **The command line.** There is no byoo command to start a game yet; `python guild_level1.py` stands in for it.
- **The image.** No container image is built. The run uses the checkout's locked environment.
