# The media outlet, level 1: the deploy record

WP40-G3.1, default 17: the standard rig path as `docs/guides/simple-game.md` teaches it. The game's one file is copied into an empty folder outside the repository and run by one command. The file's own `rig()` binds it the way the guide binds its game: the base, the stand-in world, no change to byoo. Run again on Fri 01 Jan 2027 at 19:25 (EST), after WP40-L1b took the guide's fixed `play()` into the game. `$BYOO` stands for the repository's root and `$SCRATCH` for the session's scratch folder (this run's, named for WP40-L1b); both were set in the shell beforehand and are not counted as commands. The count presumes a byoo checkout and uv, installed as the README says; neither is counted.

## Commands typed, pasted

```text
$ mkdir -p "$SCRATCH/outlet" && ls -A "$SCRATCH/outlet"
$ cp "$BYOO/notes/mission-3/games/media_outlet/level1/media_outlet.py" "$SCRATCH/outlet/"
$ cd "$SCRATCH/outlet" && PYTHONPATH="$BYOO/spec:$BYOO/tests" uv run --frozen --project "$BYOO" python media_outlet.py
tok-ed   propose  i1: admitted and applied; i1 is proposed
tok-wri  draft    i1: admitted and applied; i1 is drafted
tok-ed   send     i1: refused (not afforded); i1 is drafted
tok-ed   review   i1: refused (malformed draft); i1 is drafted
tok-ed   review   i1: admitted and applied; i1 is reviewed
tok-ed   send     i1: admitted and applied; i1 is sent
tok-mar  post     p1: admitted and applied; p1 is posted
tok-ed   assess   i1: admitted and applied; i1 is assessed
```

The folder was empty before the copy (`ls -A` printed nothing). Afterwards it held `media_outlet.py` alone. The first move, the editor's proposal, was answered *admitted and applied*.

## Files written

| File | Lines | How |
|---|---|---|
| `media_outlet.py` | 145 | copied whole from `level1/`, with `rig()` in it |

## Totals, from an empty folder to a running game

| Files | Lines | Commands |
|---|---|---|
| 1 | 145 | 3 command lines (make the folder and check it is empty; copy the file; change into it and run it) |

The game has no hookups, so nothing else needs writing or configuring: no credential, no sensor, no system of record.

## Steps that wait on phase 4

- **The image** (an installed byoo). byoo is not yet a package, so the run puts the repository's `spec` and `tests` on `PYTHONPATH` and borrows its locked environment (`--project "$BYOO"`). With an image, the third command would be a plain `python media_outlet.py`, and the game would stop importing the stand-in world from `tests/support`.
- **The command line.** No `byoo` command runs a game file yet; the file's `__main__` plays a fixed script instead.
- **The MCP server.** No player can send a move from outside the process. Each move here is a call to `play` in the same process.
