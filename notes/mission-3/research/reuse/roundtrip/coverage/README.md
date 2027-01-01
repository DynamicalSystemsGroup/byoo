# Capability coverage on the round trip (WP35, D-1)

A driver that plays a named sequence of calls on one game through the pinned CometBFT node and through `spec/`, and prints the two side by side, one line a call, in WP33's form (`../README.md`, section The comparison). Its exit status is 0 when every line is the same and 1 otherwise. It is evidence for phase 4, not product; nothing in `spec/` or `tests/` imports it (`work-packages/WP35-scope-of-work.md`).

## How to run one sequence

From the repository's root, once WP33's fetch has cached the release (`run.sh` does it, or `uv run --frozen python notes/mission-3/research/reuse/roundtrip/node/fetch.py`):

```sh
uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 \
    python notes/mission-3/research/reuse/roundtrip/coverage/drive.py fishery.fixed
```

The argument is `<game>.<sequence>`: the module `sequences/<game>.py` and a name in its `SEQUENCES`. The pins are WP33's bindings' three (its default 6; `uv.lock` and `pyproject.toml` unchanged). The node is WP33's: CometBFT v0.38.17 from the per-user cache, one validator, on 127.0.0.1 at address numbers free when it starts, started and stopped by its own PID. The tests take a fourth pin, `websockets==17.4`, WP33's (the scope's default 7), as the gates run them: `uv run --frozen --with grpcio-tools==1.86.1 --with grpcio==1.86.1 --with protobuf==7.37.1 --with websockets==17.4 pytest notes/mission-3/research/reuse/roundtrip/coverage/tests -q`.

## What is reused, and what is new

- **Reused unchanged**: WP33's node and its configuration, the bindings and their server, the RPC and the wait on each commit (`compare.serving`, `compare.on_node`), the comparison's cells and `differs`, and its application (`app/fishery_app.py`).
- **`game_app.py`**: `GameApp`, WP33's application subclassed for any `Game` (its docstring says what changes).
- **`carrier.py`**: the one credential carrier (WP35-C7): entry asks the game's authority and drops the credential before the node, and `Carrier`, `GameApp` subclassed, resolves each request as the actor and roles it carries.
- **`drive.py`**: it loads a sequence, turns each call into WP33's transactions (the receipts and the emulated world's inputs, then the request, which names its case), plays them on the base and through the node, and prints the lines.
- **`sequences/`**: one module per game, holding the game and its sequences as data.

## How to add a game and a sequence

1. Write `sequences/<game>.py`. Build the game's declaration in it by reading the game's contract example in `tests/contract_examples/`, not importing it (default 2), over `spec/` and the emulated world's kit (`tests/support`). Give a `Run` class with `decl`, `world`, `ev`, `x` and `grow()`, the world's own motion. Set `GAME = Game(<name>, <case>, Run, <reading>)`.
2. Add `SEQUENCES = {<name>: [steps]}`. A step is `(name, args)`: `("grow", {})` moves the world before the next request; `("receipt", (key, says))` is a receipt the next request carries, where `says` is `done`, `mismatch`, `deferred` or `compensated`; any other name is a request of that action, with `params`, `identity`, `case` (the game's if absent), `unreachable` (the system of record cannot be reached) and `outside` (a change to the case's facts).
3. Test first in `tests/`: the sequence loads, its calls decode as WP33's transactions, and, where a game already has a base column elsewhere, the module gives the same one (as `test_the_fishery_sequence_reproduces_wp33s_labels_and_base_column` does).
4. Run it through the node once and paste the output whole in the unit's matrix fragment.

Two limits hold today, each lifted by subclassing `GameApp`: receipts and outside changes go to the game's one case (lifted by C5, several cases); WP33's outcome takes one n from each resolution's events, so a resolution that raises none cannot be shown yet (lifted by the first sequence reaching a resolution with no events).

## The matrix fragment

Each coverage unit writes `matrix-<unit>.md` and no other unit's. S joins them into `matrix.md` (D-3). The form, as `matrix-c1.md` has it:

1. A head: the unit, the sequences run, the command, and the run's time from `TZ=America/New_York date`.
2. A table, one row per contract clause the sequences exercise: the clause id (it must exist in `notes/mission-2/architecture/contracts/`), what the calls show of it, the sequences and calls that reach it, and the status. A status is one of: **passes**; **differs**, with the finding; **cannot run**, with the reason (as the scope's default 3 states for what `spec/` does not build); **stand-in**, where only a mitigation's own application runs it; **known difference**, where the harness's copy of a game carries a fix on a recorded call that the contract example awaits (`matrix.md` defines both).
3. The findings, unnumbered, each in WP33's form (what differs, the clause, the smallest change). The PM numbers them from F-13 in merge order.
4. Each run's output, pasted whole, with its exit status.
