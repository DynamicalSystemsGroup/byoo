# WP28-G5b: trace

The bare game's actuator, traded (`work-packages/briefs/wp28-g5b-brief.txt`; the ACE's call, `WP28-decisions.md`, 12:24). Records only: no code, no contract and no `spec/` edit. Worktree `../byoo-wt/WP28-G5b`, branch `WP28-G5b`, at `02140f787` on `dev`. First date taken Fri 01 Jan 2027, 12:29.

## Read

`AGENTS.md`; the brief; `WP28-decisions.md`'s rows of 12:14 to 12:25. G-5's game and page at `WP28-G5:docs/guides/tool_library.py` and `WP28-G5:docs/guides/simple-game.md`, read by `git show`. `spec/logical/binding.py` (`bind`, the module's docstring), `spec/logical/components.py` (`board`, the custodian's adapters, the null fillings), `spec/functional/byoo.py` (`_BLOCKS`, `_DEPLOYMENT`), `spec/functional/base.py` (`TRANSITIONS`, `settled`, `declared_change`, `actuation_state`, `Shock`), `spec/logical/declarations.py` (`Action.written`, `GameDeclaration.coupled`, `has_executes`), `tests/support/world.py::Actuator`. Contracts as merged: C-B1 whole (Interface, C-B1.1 to C-B1.16, Refusals); C-B5's Interface and table, C-B5.12, C-B5.14 to C-B5.16, C-B5.25, C-B5.27; C-K2.2, C-K2.5; C-P6.1; the glossary's game profile, *bare game*, *hookup*, *actuation*, *receipt*. MISSION-3's R-2, R-4, R-12 to R-14. S9 (`trade-studies/actuator.md`) for the form.

## Calls, each with its reason

1. **Option D added.** Actuators as a collection, one per system of record, as `sensors` already is: C-B1 says a game holds any number of adapters, each for one system of record, and C-B5.15 gives each write its own status. It is a real form and not A renamed: it changes the argument's type and needs an authority per kind, which `spec/` does not declare.
2. **Two forms read and not weighed.** The custodian carrying the actuator has A's meaning with the argument moved (a physical variant); a declared "no hookups" flag repeats what the write scopes say and is a flag of the kind R-2 rules out.
3. **The predicate is the write scopes, not the action kind.** The tool library's borrow is a write action that writes no kind; C-K2.5 says a stage with no declaration writes nothing, so "writes a kind" is read from the scopes, as `Action.written` reads them under C-K2.
4. **The stale test on the position stays in the base's actuate.** A bare game has no ledger, so C-P4.13's null holds and no request reads a batch's state; but a positions-only game with a ledger may declare the batch value, where two borrows would both pass the check. So the base's filling keeps the test, and C-B5.25's table needs a settling event that is no receipt (Finding 2, proposed text 3).
5. **An actuator is required where the game writes a kind or reads an observation** (round 1, the review's fix 2). The token half of C-B5.14's stale test is the actuator's, so a game whose checks read observations binds one even where it writes no kind; an actuator bound where none is needed is not refused, so the bindings that hand `Actuator` to such games stay as they are.
6. **Line estimates** in criterion 4 are the writer's, from the functions named; they are inputs to a relative score and not a spec.
7. **Sweep.** The script ran from scratch with seed 4 and the S-studies' method, and the totals were recomputed with fractions. It is not kept.

## Size

The page is 129 lines and this trace 21, 150 in all, against about 250 and the 300 stop. Round 1 (Fri 01 Jan 2027, 12:45): the review's fixes 1 to 5 and 7, in place; then the ACE's condition (WP28-decisions, 12:45): a positions-only move passes the stale test on position and index before it settles, said in the C-B5.16 and C-B5.25 texts and their test forms.
