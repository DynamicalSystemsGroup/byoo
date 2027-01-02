# The guild at level 1: the deploy record (WP40-G1.1; default 17)

This is the standard rig path as `docs/guides/simple-game.md` teaches it. The game's one file is copied into an empty folder outside the repository and run by one command. It is bound by the `rig()` the file already holds, the way that guide binds its game: the base, a stand-in world that holds nothing, and no change to byoo. The run was made Fri 01 Jan 2027, 18:36, in the session scratchpad's folder `WP40-G1.1/deploy`.

`$BYOO` is the byoo checkout (here the unit's worktree) and `$DEPLOY` is the empty folder. Each line below was typed once, in this order, and the output is pasted whole:

```sh
BYOO=<the byoo checkout>
DEPLOY=<the scratchpad>/WP40-G1.1/deploy
mkdir "$DEPLOY"
cd "$DEPLOY"
cp "$BYOO/notes/mission-3/games/guild/level1/guild_level1.py" .
PYTHONPATH="$BYOO/spec:$BYOO/tests" uv run --project "$BYOO" --frozen python guild_level1.py
```

```text
alice claims i1:   admitted; i1 is claimed
bob claims i1:     refused (not afforded); i1 is claimed
bob claims i2:     admitted; i2 is claimed
alice releases i1: admitted; i1 is open
bob claims i1:     admitted; i1 is claimed
```

The first line of output is the game's first answered move.

## Files written

| File | Lines | How |
|---|---|---|
| `guild_level1.py` | 86 | copied whole from the repository; nothing was edited after the copy |

## Totals, from an empty folder to a running game

- **Files:** 1.
- **Lines:** 86, all of them the game itself. The `rig()` and the identity check are about 30 of them, copied from the guide's pattern as it stands.
- **Commands:** 6. Two set where things are, one makes the folder, one enters it, one copies the game, and one runs it.

## Steps that wait on phase 4

- **The installed package.** byoo is not yet a package, so the run puts the checkout's `spec` and `tests` folders on the path and borrows the checkout's environment (`--project "$BYOO"`). An installed package would remove both, along with the `$BYOO` line.
- **The MCP server.** Players here call `play()` in process. Serving the game to agents over MCP waits on phase 4.
- **The command line.** There is no byoo command to start a game yet; `python guild_level1.py` stands in for it.
- **The image.** No container image is built. The run uses the checkout's locked environment.
