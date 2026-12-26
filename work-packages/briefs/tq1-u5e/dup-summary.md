# TQ1-U5e: the duplicates map (F3 and F2 exact duplicates, producer to site)

Base: worktree `TQ1-U5e` at 99cdb6ae. Map only: no repository file was edited, nothing was committed.
Files (all in this folder): `dup-map.tsv` (one row per case), `dups.json` (the pairs), `later-checks.tsv` (each
pruned site's later checks), `mut-results.tsv` (the sample's mutants), `map-counts.json`, and the tools that made
them (`plug/u5e_map_plugin.py`, `buildmap.py`, `kinds.py`, `surface_kinds.json`, `mutants.py`, `runmut.py`).

## Scope and reconciliation

Mapped: every case of `tests/test_bounded_everywhere.py`, of the six folder bounded-texts files (coupling, domain,
process, records, step, tiers), of `tests/surface/test_surface_bounded.py` (the surface folder's bounded-texts file:
it drives the same surface drivers with the same hostile catalogue as the net), and every F3 case of the 22 F3
files (the audit's `families.py` rule, first match). **6,201 cases mapped.** Collect-only, file by file, gives 8,905
in these 30 files. The 2,704 not mapped are the cases of the F3 files that the audit's rule puts in another family
(F1, F2, F4 to F8, or none), for example 1,614 of `test_records_port_content.py` (F8) and 580 of
`test_faithful_forms.py`. Per file: `map-counts.json` against `collect/*.txt` (each file: collected = mapped +
other family; every bounded-texts file, the net and `test_surface_bounded.py` are mapped whole).

Columns of `dup-map.tsv`: the producer is the traced one where the case ran under the map plugin (the registered
producers of `byoo.shown_registry` whose code was entered and gave a text, through `sys.monitoring`); for a driver
case, the registered producers of that driver; else the byoo names the test calls. The value is the case's
parameter id with a fingerprint of each parameter (length and digest). The assertion is the test's own assert lines
(and the checking helpers it calls), with their line numbers.

## Method

A pair is an exact duplicate only when both cases give the producer the same input (the same value at the same
place; the traced producer outputs are identical, or the removed case's are a subset of the kept case's), and the
case removed reaches no check the kept case does not also reach: no extra branch, value or later exact check (the
ACE's rule of 25 Dec). Candidate pairs came from identical or nested traced outputs (folder files), from equal
parameters across functions (F3 files), and from the same driver and value (the net against
`test_surface_bounded.py`); each was then read.

## Exact duplicates: 148 pairs, 148 removable ids

| Group | Pairs | Remove | Keep | Why the kept case reaches every check of the removed one |
|---|---|---|---|---|
| DD | 108 | net `test_a_hostile_value_through_a_driver...[<surface driver>-<value>]` (the quick values) | `test_surface_bounded.py::test_the_texts_a_driver_produces...[<driver>\|<value>]` | same driver, same value; the kept checks (no error, no tick at all, total length and raw characters, bytes, a tighter time) imply every check the net applies to what these drivers return; the net's refusal, `.refusal`, finding and dict checks are not reached by any of their items (`surface_kinds.json`) |
| DB | 22 | `test_process_bounded_texts.py::...not_registered...[DetectRegistry.evaluate-*]`, `[GuardRegistry.run-*]` | `[StageEngine.advise-*]`, `[StatusGate.guard-*]` | the kept case reaches the same `evaluate`/`run` call with the same empty registry, name and subject (`stage.py:175`, `status.py:82`); same test function |
| DC | 10 | `...echoes_a_name...[an action not declared-*]` | `...[writes, an action not declared-*]` | `check_writes` reaches the same raise (`ontology.py:326`) with the same text; same test function |
| DE | 5 | `test_operator_probes.py::...fz2_a_plausible_bad_value...[TOKEN_HOOK x3, INSTALLED, INSTANCE-surrogate]` | the grid `...fz2_every_setting...[<value>-<variable>]` | the same one setting change and the same `judged` checks; the grid demands the refusal for these cells (:284, :286). The only difference is the grid's `chdir(tmp_path)`; no relative path is read for these settings |
| DA | 3 | `...at_most_as_many_as_a_text_lists_and_counted[roles, attachments, types]` | `...exactly_fifty_names_and_counts_the_rest[roles-200, declared-200, writes-200]` | the same call on the same 200 names; the kept exact text implies the five range checks |

The removal's G3 list is the 148 `remove` ids of `dups.json` (rows marked `REMOVE` in `dup-map.tsv`). Kept place:
the surface's own file for the surface drivers (DD), the entry point that reaches the shared call (DB, DC), the
shared grid (DE), the exact check (DA). Busy files: the removal touches `tests/test_bounded_everywhere.py` (DD),
`tests/process/test_process_bounded_texts.py` (DA, DB, DC) and `tests/surface/test_operator_probes.py` (DE); the
removal unit checks each against the busy branches before it starts.

## Not duplicates (examined and kept), with the reason

- **The net against the folder bounded-texts files: none exact.** The net drives the folders' own tables (its
  drivers `process-sites`, `domain-registry`, `coupling-sites` run `SITES`, `REGISTRY`, `CASES`), so the producers
  are shared, but the values never are: the folders' `NAMES` (`"n" * 10**6`, `"a\nb"`, `"a\x1bb"`, ...) and the
  net's `shown_hostile.NAMES` (`"L" * 10**6`, `"line\nbreak\ttab"`, ...) hold no equal value. Audit option 6, as
  worded, removes nothing; the overlap is the same hazard on a different literal, which is U5b's prune (one combined
  hostile text per site), not an exact duplicate.
- Coupling `reason[RR-59 threshold]` inside `message[the error of an invalid declaration]` (10) and process
  `finding of check 1` inside `message of an assembly error` (450): the removed case checks each part of the
  reason or finding; the kept case sees only the message, which is cut at the bound, so a part's bound is not
  reached by it.
- Process `admissibility, an action not declared` inside step `sn22 an unknown action` (10): the removed case's
  full shown-form check (`hold`, :757) is not reached by the step's head-only check (step file :161-163).
- `attachments`/`writes`/`trial, an action not declared` give the same text; each reaches its own entry point's
  code: kept, one each.
- Domain registry `tier not declared` and `a declaration error is one printable line` (10): each checks what the
  other does not (the shown form; the `DeclarationError` message).
- Equal outputs from different inputs (an extra value or branch in the removed case): process `the stage asked`
  and `the unrecorded stage`; `a status not in the set` and `a status above a status not in the set`; domain
  loader `typed` and `language tagged`; domain `an int` and `a negative int`, `a list holding itself` and `nested`.
- `test_a_driver_enters_every_producer_registered_for_it[<surface driver>]` and
  `test_each_driver_reaches_the_producers_registered_for_it[<driver>]` (10): the net's also runs
  `"a million characters"`, a value the surface's does not.
- F3 files: the remaining equal parameters across functions (fz and lo hosts, https against http; the port and
  grace options; R17 and R19 codecs; lo1 and lo2; the records port's two entries; probe3d's two builders; b5's
  two budgets; scope probes' fixtures) are different inputs or different entry points.

## Evidence: 10 sampled pairs, one planted bypass per check the removed case reaches

See `mut-results.tsv`: baseline, both cases pass in every pair; under each mutant (on a scratch copy of the
package, first on `PYTHONPATH`), both cases fail.

| Pair | Group | Removed / kept | Checks the removed case reaches (one mutant each) | Both fail |
|---|---|---|---|---|
| P1 | DA | `..._counted[the roles that allow an action]` / `..._rest[roles-200]` | Refusal :807, length :809, fifty shown :811, ends "more" :812, count :814 (mutants in `permission.py:86-94`) | 5 of 5 |
| P2 | DA | `..._counted[the types an action may write]` / `..._rest[writes-200]` | the same five (mutants in `attachments.py:181, 189, 197`) | 5 of 5 |
| P3 | DB | `[DetectRegistry.evaluate-long]` / `[StageEngine.advise-long]` | KeyError :998, length :999, printable :1001, whole :999/:1001, one str argument :1000 (`detect.py:46`) | 5 of 5 |
| P4 | DB | `[GuardRegistry.run-newline]` / `[StatusGate.guard-newline]` | KeyError, length, printable, one str argument (`guard.py:50`); "whole" is not reached by a short name | 4 of 4 |
| P5 | DC | `[an action not declared-long]` / `[writes, an action not declared-long]` | kind :756, length, printable, whole, shown form :757 (`ontology.py:326`) | 5 of 5 |
| P6 | DC | the same, `-nul` | kind, length, printable, shown form ("whole" not reached by a short name) | 4 of 4 |
| P7 | DD | net `[forms-settings-a million characters]` / surface `[forms-settings\|a million characters]` | a raise out of the driver :296-299, line length :200/:238, printable :202, time :314 (`byoo_surface/forms.py:215-223`) | 4 of 4 |
| P8 | DD | the same, `a short odd mixed text` | the same four (time: E6b) | 4 of 4 |
| P9 | DD | the same, `a str subclass` | the same four, and a method of the value run by the base :304-305 (planted through `byoo.process.stage.refuses_unreadable`) | 5 of 5 |
| P10 | DD | the same, `4001 characters` | the same four | 4 of 4 |

Checks reached with no separate bypass: the net's byte bounds (`text_size` against `BOUND_BYTES`, :222, :241) follow
from its length and printable checks, as a printable text of at most 4,000 characters is at most 16,002 bytes
(`4 * TEXT_BOUND + 2`); and `str(KeyError)` is a `repr`, always printable, so the printable check of `str(err)` in
P3 and P4 is reached through the check of `args[0]`, which was planted.

Attempts that were not valid bypasses, redone (`mut-attempts-dropped.tsv`): a raise at the head of `forms.shown`
broke the test files' import (rc 4: no case ran), replaced by a raise on a hostile text only (E1b); a sleep inside
`forms.shown` on every call ran past the 300 s guard (rc 142), replaced by one sleep a process; a sleep of
`budgets.seconds(45) + 1` passed the net in P8 because the mutant's `budgets` and the net's `support.budgets` are two
module objects with their own calibration, replaced by a sleep past `FACTOR_LIMIT * 45` s (E6b).

## For the removal unit

- Busy: `tests/process/test_process_bounded_texts.py` is changed on `TQ1-U5a2` against 99cdb6ae (the other busy
  branches change none of the three files), so DA, DB and DC (35 ids) go to a follow-on unit after gate54; DD
  (108 ids, `tests/test_bounded_everywhere.py`) and DE (5 ids, `tests/surface/test_operator_probes.py`) are free
  now. U5b's F2 prune may itself reach the process file's cases; it should take this map's DA to DC rows first.
- DD is not a list of 108 ids in a table: the net's `CASES` would leave out the surface drivers' quick values
  (`test_surface_bounded.QUICK`), which `test_surface_bounded.py` runs in the same session by default; under
  `BYOO_FULL=1` the surface file runs every value, and the net's other values of those drivers stay.
- Rule 6 and rule 3 are untouched by the removal (no catalogue or size changes).
- Later checks per pruned site: `later-checks.tsv`; the reviewer re-plants independently.
