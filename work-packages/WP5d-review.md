# WP5d: review package

| | |
|---|---|
| **Scope of work** | `work-packages/WP5d-scope-of-work.md` (R-1 to R-22; G1 to G8; D-1 to D-8; as amended at 17:59 and 18:06 for L3, a directory of one file per record) |
| **Scope approval** | Recorded in `work-packages/WP5d-decisions.md`: "Scope approval (ACE, under the mandate)", Sun 20 Dec 2026, 16:15. |
| **Work reviewed** | `dev` at `424a163c` (the merge of WP5e-U8), against the pre-package commit `4a632f5b` (the scopes of WP5c, WP5d and WP5e approved, 16:15). The units of this package that are on `dev`: U0, U1, U2, U3, U4, U5, F1, F2, U6, U7. **Unit WP5d-U8 (SCAT's one new check, the 32nd rule) is not on `dev`**: its branch `WP5d-U8` (head `104c31a6`) is in a fresh review. Everything below that depends on it is marked `pending U8`, with a placeholder, and nothing here describes the content of that branch. This branch (`WP5d-U9`) differs from `dev` at `424a163c` by this one file; its second commit merges `dev` at `2eb8e9df` and applies the ACE's rulings of Mon 21 Dec 03:51 (one paragraph of `docs/records-store.md` and this file). Units WP5d-U10 (tests only) and WP5c-F5 are in flight and unmerged. |
| **Written by** | The technical writer of unit WP5d-U9. Every command below was run by the writer in the worktree `byoo-wt/WP5d-U9` on Mon 21 Dec 2026, from about 03:10 to 04:15 New York (the machine clock), with `BYOO_FULL` unset except where a line says so. The machine was under load from other sessions (load average 7 to 17), so times are not those of a quiet machine. Dot-progress rows of pytest are omitted; everything else is as printed. Nothing was repaired while writing. The one tracked file that a command rewrote (`spikes/wp5d/results.md`, by R-1's command) was restored with `git checkout` afterwards. |
| **Not done by the writer** | `scripts/check.sh --full` (the PM's merge gate runs it, "run by the PM at merge", logs not in the repository; see R-19). The fresh review of WP5d-U8. The ACE's independent verification, which comes after this file. |
| **Acceptance record** | Verbal, quoted verbatim with the time in `work-packages/WP5d-decisions.md`. This file does not accept the work. |
| **Placeholders for the PM** | Four kinds, marked `<!-- PM: ... -->`, empty on purpose: `<!-- PM: WP5d-U8 result -->` (at R-7, R-15, R-18, R-19 and the baseline section), `<!-- PM: WP5d-U10 result -->` (R-11 and the two-clone and conflict-marker items), `<!-- PM: WP5c-F5 result -->` (R-7, R-15: the reason of the SCAT-RECORDS declaration) and `<!-- PM: paste final --full result -->` (R-19). |
| **Count as of** | The tree of `dev` at `424a163c`: 31 rule ids in SCAT's registry. WP5d-U8 adds a 32nd. |

## Summary

Of the 22 requirements: **15 met, 2 met with a note, 5 pending (U8: R-7, R-15, R-18, R-19; U10: R-11), 0 not met.** (First commit `d79366e7`: 15, 3, 4. R-11 moved from "met with note" to pending U10 by the ACE's ruling; R-13 stays "met with note", now accepted.)

- **Met with a note (2).** **R-1**: the prototype's command exits 0 and writes its results, but the file embeds the commit it was run on and is rewritten by the run, U1's claim that its asserts were written first cannot be shown, and its README's timings differ from the results (see the row). **R-13**: the export is deterministic with stable names; among identical tellings the note is not in the name's key, so a reorder swaps which note carries which name (pinned by a test). **The ACE accepted this** (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (c)), and the behaviour is now stated in `docs/records-store.md` (the paragraph "Names of tellings").
- **Pending U10 (1).** **R-11**: the engine reads X_P and X_D together, shown in the base on a synthetic vault; the scope's SCAT-side test `tests/scat_records/test_read_together.py` does not exist; the ACE's ruling (item (b)) has unit WP5d-U10 write it (tests only, unmerged). The writer's scratch probe on the real sample vault (pasted below) is not that test.
- **Pending U8 (4).** **R-7** (the base's reconciliation is met; SCAT's check, the one new rule, is U8's, and the reason of its declared exception waits on WP5c-F5), **R-15** (the clause "the one new check" is U8's; what is merged is shown), **R-18** (the ten merged units are read against the tables below, with five edits outside the tables or their regions: four with an authority on record, including `docs/records-measurements.md`, accepted by the ACE; one, a hunk in WP5c-U10's section of the baseline file, a history error the ACE has ordered fixed on the U8 branch; U8's hunks are not on `dev`), **R-19** (the fast tier is met; `--full` is the PM's and U8 raises the baseline).
- **Not met: none.** Two items are not shown by a test in the repository and are not requirement rows: the "Definition of good enough" item "two clones that append on a copy of a real vault merge to a store holding every record, with the fork case reported and cleared" (`tests/scat_records/test_two_clones.py` uses the real 13-page `examples` vault with the built store, by file copy: adoption twice, a fork per page, cleared; `tests/records/test_two_clones.py` runs real git merges on a synthetic store; only a git merge with appended records on a larger real vault was untested, and it is shown by the writer's scratch run below and the prototype), and a raw conflict-marker string offered to the base as a `status`. The ACE's ruling puts both in unit WP5d-U10 (tests only, unmerged).

| Item | Verdict | One line |
|---|---|---|
| R-1 | **met with note** | `bash spikes/wp5d/run_all.sh` exit 0 in 3:06, "asserts: all passed", 35 answers; the section on layouts is byte-identical to the committed file; the file is rewritten by the run (13 lines) |
| R-2 | met | `ts5_scoring.py --check` rc 0; `check_studies.py --require-joint` rc 0; the ACE's decision is in `WP5d-decisions.md` (17:55 rows) |
| R-3 | met | 31 passed (append-only, attribution) |
| R-4 | met | 28 passed (determinism, five processes with hash seeds, round trip) |
| R-5 | met | 5 passed; real git clones; the writer's scratch run on a copy of a real vault (71 pages) merged, forked and cleared |
| R-6 | met | 9 passed |
| R-7 | **pending U8** | base: 29 passed (`test_reconcile.py`); SCAT's check and its silence test are U8's; the reason it declares waits on WP5c-F5 |
| R-8 | met | 22 passed, the 13, 36 and 210 page vaults |
| R-9 | met | 21 passed (`test_set_status.py`) and SCAT's own 50 passed unchanged (status, done, set-status check, MCP tools) |
| R-10 | met | 71 passed in four files; the ledger adapter passes WP5c's contract (37 passed, none skipped) |
| R-11 | **pending U10** | base: 21 passed (synthetic vault); the scope's SCAT-side test file `tests/scat_records/test_read_together.py` does not exist (U10 writes it); the writer's probe on the real 210 pages is not a repository test |
| R-12 | met | 8 passed (`test_location.py`) |
| R-13 | **met with note** | 12 passed; SCAT's export tests 34 passed unchanged; the note-not-in-key reorder swap, accepted by the ACE (03:51 (c)) and stated in `docs/records-store.md` |
| R-14 | met | 10 passed (blocked `sys.modules`; seeded word and import fail); `check_vocabulary.py` rc 0 |
| R-15 | **pending U8** | merged: no-store result identical (tests), SCAT's schema and golden tests 77 passed unchanged; the one new check is U8's, and its declared reason waits on WP5c-F5 |
| R-16 | met | 17 passed; SCAT's rename and merge tests 98 passed unchanged |
| R-17 | met | 79 passed (`test_command.py`); `python -m byoo.records --help` lists every subcommand and exit status |
| R-18 | **pending U8** | the ten merged units: 73 paths; 11 outside WP5d's own paths; 5 edits outside the tables or their regions: 4 with an authority on record (`docs/records-measurements.md` accepted by the ACE, 03:51 (d)), 1 a history error ordered fixed on the U8 branch (WP5c-U10's baseline section); U8's hunks are not on `dev` |
| R-19 | **pending U8** and the PM's `--full` | fast tier met on the tree (below); SCAT collects 5775 = `Total:`; baseline raised once by this package on `dev` (U7, +1); U8 raises it by 2 and repairs WP5c-U10's section |
| R-20 | met | 487 passed, 1 skipped in the three paths; `check.sh` runs them; the skip is a `--full` test |
| R-21 | met | the five terms are keys of `glossary.yaml`; 17 passed (glossary, reference doc) |
| R-22 | met | what was left is listed below, each with its status as found |

| Goal | Verdict | Rests on |
|---|---|---|
| G1 the prototype first | met with note | R-1 (the note is the same) |
| G2 a recorded trade study | met | R-2 |
| G3 a records mechanism in the base | met | R-3, R-4, R-5, R-6, R-10, R-14, R-17 |
| G4 reconciliation | pending U8 | R-7 (the base half is met; the SCAT check is U8's) |
| G5 the engine reads X_P and X_D together | pending U10 | R-11 |
| G6 stable names for tellings | met with note | R-13 |
| G7 SCAT's users notice nothing beyond the records and one new check | pending U8 | R-8, R-9, R-12, R-15, R-16, R-19 |
| G8 part (c) can consume the waivers | met | R-10 |

## Units, merges and the verdicts the record holds

Merge commits are those of `git log --merges --grep=WP5d` (output below). The repository records a unit's review verdict only in `board.md`, in the merge commit's message and in `WP5d-decisions.md`; the reviewers' own reports are not in the repository. The last column says what those records say and nothing more.

```
$ git log --merges --grep=WP5d --format='%h %ad %s' --date=iso
e0adb37c 2026-12-21 02:04:18 -0500 Merge WP5d-U7: SCAT's adoption of the records store (adapter, adoption, write path for status, rename and merge, conflict-marker finding)
89ec1df4 2026-12-21 01:18:23 -0500 Merge dev into WP5d-U7: baseline 5749/5775 with both dated sections
76c878f5 2026-12-21 00:24:51 -0500 Merge WP5d-U6: the records command (init, one append per kind, check, check --since), the empty-store marker, the reference checked against the registry
9484c0d6 2026-12-20 23:47:58 -0500 Merge branch 'dev' into WP5d-U6
13fbb352 2026-12-20 23:44:53 -0500 Merge WP5d-F2: status change checks from against the head(s) (from-not-head, from-missing); every append verifies the store; glossary store entry
076116fd 2026-12-20 22:04:51 -0500 Merge WP5d-F1: the store follows carries renamings; a carried-away name is refused (NOT_ADMISSIBLE)
591e7874 2026-12-20 21:29:46 -0500 Merge WP5d-U5: reconciliation, the port and the combined read; L3 trigger measured
9fac4da9 2026-12-20 20:07:43 -0500 Merge WP5d-U4: records core (L3 one file per record, W1, ledger order (at, id))
5d290aca 2026-12-20 18:25:28 -0500 WP5d-U3: trade study TS-5, layout, serialisation and command interface (ACE decided)
ec565078 2026-12-20 17:54:43 -0500 WP5d-U2: stable names for tellings and a deterministic export; ordinal tested
58acac51 2026-12-20 17:17:28 -0500 WP5d-U0: the five records terms in glossary.yaml
d08fe1f2 2026-12-20 17:13:55 -0500 WP5d-U1: end-to-end prototype of the record command and reconciliation (spike readout); reviewed PASS
dc0f21a2 2026-12-20 16:14:10 -0500 WP5d-scope: draft scope of work (awaiting ACE approval)
```

(`89ec1df4` and `9484c0d6` are merges of `dev` into a unit branch, not units; `dc0f21a2` is the merge of the scope document. Ten of the thirteen are units.)

| Unit | Role (board) | Merge | What the record says |
|---|---|---|---|
| U0 | technical writer | `58acac51` (Sun 20 Dec 17:17) | board: "merged; five glossary terms". Gated by the ACE (`driver-log.md`, 16:54). No verdict word in the repository |
| U1 | prototype engineer | `d08fe1f2` (17:13) | merge message: "reviewed PASS". Board: "merged; end-to-end prototype, readout". Its review items are carried below |
| U2 | Python developer | `ec565078` (17:54) | board: "merged; deterministic export; ordinal tests added". No verdict word and no gate text in the repository |
| U3 | trade analyst | `5d290aca` (18:25) | board: "merged; TS-5 decided (L3, W1, I4)". The ACE decided at 17:55 and reviewed at 18:06 (`WP5d-decisions.md`) |
| U4 | Python developer | `9fac4da9` (20:07) | board: "two reviews, --full green". Decisions 18:19 (merge conditions) and 18:41 (ledger order is a function of content) |
| U5 | Python developer | `591e7874` (21:29) | board: "two reviews, --full green". Decisions 20:50 (narrow check accepted; remainders of U1's findings) |
| F1 | Python developer | `076116fd` (22:04) | board: "review PASS, --full green". Added after approval by the ACE (decisions 20:44, "Rename gap in the store") |
| F2 | Python developer | `13fbb352` (23:44) | board: "review PASS, --full green". Added at 22:15, 22:30 and 23:00 (decisions) |
| U6 | Python developer | `76c878f5` (Mon 21 Dec 00:24) | board: "fresh review plus two narrow checks PASS, --full green". Decisions 22:15 (review calls) |
| U7 | Python developer | `e0adb37c` (02:04) | board: "review PASS, --full green 5749/26/5775". Decisions 00:54 (author choices accepted) |
| U8 | Python developer | not merged | board: "active; SCAT's one new check (reconciliation)". Decisions 02:16 (declared as an exception) and 02:56 (the 32nd rule approved). **Pending: a fresh review is running** |
| U10 | test engineer (tests only) | not merged | decisions 03:51 (b): `tests/scat_records/test_read_together.py` (R-11), two clones of a real vault with the built store (fork reported, then cleared), and a raw conflict-marker string offered as a `status` to the base (refused, with the reason). **In flight** <!-- PM: WP5d-U10 result --> |
| F5 (WP5c-F5) | Python developer | not merged | decisions 03:51 (a): carries each declaration's own reason into `Outcome.exceptions` and prints it (a blank reason refused). Affects the SCAT-RECORDS declaration of R-7 and R-15. **In flight** <!-- PM: WP5c-F5 result --> |
| U9 | technical writer | this file (`d79366e7`, and a second commit for the 03:51 rulings) | pending the fresh reviewer |

Units merged by WP5d on `dev`: U0, U1, U2, U3, U4, U5, F1, F2, U6, U7. F1 and F2 are not in the scope's unit table; each was added after approval by the ACE's order (decisions 20:44; 22:15 to 23:00). The `--full` gate results for U4 to U7, F1 and F2 are the PM's board lines; the logs are not in the repository (R-19).

## Requirements

### R-1: the prototype answers the open questions, end to end

```
$ time bash spikes/wp5d/run_all.sh
Using CPython 3.12.12
Creating virtual environment at: .venv
   Building scat-tools @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9/packages/scat-tools
   Building byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9
      Built byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP5d-U9
(... the run prints the text it writes to results.md ...)
asserts: all passed
bash spikes/wp5d/run_all.sh  100.77s user 592.53s system 372% cpu 3:06.16 total
EXIT 0
```

`results.md` was rewritten (134 lines, 35 `ANSWER` lines, the last line `asserts: all passed`). The run changes 13 lines against the committed file, all of them by design: the header line (`at 2026-12-21 on commit 424a163c`, was `2026-12-20 on commit 770df442`), the time of `init` (1.5 s, was 4.4 s), one timestamp in Q2d, and the table of sizes and times in section 7. **Section 6, the eight layouts by three scenarios by ten trials, is byte-identical to the committed file**: the writer's `diff` of the two files shows no line of it. The writer restored the committed `results.md` with `git checkout` (`git status --short` is empty).

The questions R-1 names, each answered in `results.md` from the script's own output (the answers are quoted from the regenerated file):

| R-1 asks | `results.md` |
|---|---|
| how a subject's name joins to the export's page names | Q1a: "the store holds the page name (file stem, vault-local) ... 204 of 210 pages join; the rest are of types the export does not write as nodes: {'contributor': 6}" |
| what the actor and the time come from | Q2d: flag, else `BYOO_ACTOR`, else `git config user.name <user.email>`, else the OS user; the source is stored as `via` and is part of the id; time is the machine clock in UTC to the second, injectable |
| written before or after the page | Q4a: "AFTER the page (page first, then the record)", with the reason (a record-first failure leaves a false claim in an append-only store) |
| what a rename does to records | Q4d: one Rename record clears `orphan-record` and `unrecorded-status`; records of the old name resolve to the new, and are not rewritten |
| the record command, three kinds, on the 210-page vault | Q2a to Q2c: `git diff` on `*.md` empty after `init`; three stores, one per `scat.toml`; a status change, a sign-off with two participations and a waiver each rc 0 |
| the check on a clean state, a hand edit, a missing page, a fork | Q3a to Q3k: clean after adopt; a no-store vault silent; `unrecorded-status`, `orphan-record`, `fork` each named with fix options as data |
| two clones, different subjects and the same subject, for each layout | section 6: eight layouts, 10 trials per cell; `file-per-record`: 0 of 10 conflicts in all three scenarios, every record kept, the fork reported 10 of 10 in S2 |
| X_P and X_D read together | Q1c to Q1e: SPARQL over export plus store returns the 3 expected pages in both load orders; `read_status` answers with a marked fallback |

What the run does not measure is listed in `results.md` ("Not measured": page conflicts on the `status:` line, a real concurrent session, more than two clones, records on pages the export has no node for, Windows line endings and non-ASCII names, stores above 1000 records, a sorting merge driver).

**Notes (why this is not a plain "met").** (1) The claim in `spikes/wp5d/run.py` line 4 that "asserts were written before the demos" cannot be shown: `git log` of the file gives one commit (`c3d5391e`) that adds `proto.py` and `run.py` together. (2) The file embeds the commit it was run on and is rewritten by the run, so the committed text and a rerun never match exactly. (3) `spikes/wp5d/README.md` says loading 1000 records takes "0.11 to 0.35 s"; the committed `results.md` says 0.12 to 0.57 s (the per-file layouts), and the rerun 0.11 to 0.37 s (the reviewer's 0.11 to 0.40 s): the figure varies with load. These three were U1's minor review items (the PM's notes); none was changed (throwaway spike code, scope default). **Status: met with note.**

### R-2: choices that are hard to undo come from a recorded trade study

```
$ uv run --frozen python docs/trade-studies/ts5_scoring.py --check
ts5-records-store-layout-serialisation-and-command.md: tables equal the script output
rc 0 (11 s wall)
$ uv run --frozen python docs/trade-studies/check_studies.py --require-joint
ok   R-14 scripts import the standard library only
0 failure(s), 0 warning(s) in 4 study file(s)
rc 0 (18 s wall)
```

Note: `check_studies.py --require-joint` needs the reference checkouts, from `$BYOO_REFS` or a `byoo-refs` folder beside the repository (`docs/trade-studies/check_studies.py` lines 634 to 636: the repository's parent, then its grandparent); without them it exits 1 with 35 failures (the reviewer's run). It exits 0 here because `byoo-refs` sits beside `byoo-wt`'s parent.

The checker's lines for the new study are all `ok` (R-1 to R-9 and R-12 of `check_studies.py` over `ts5-records-store-layout-serialisation-and-command.md`; R-11 over `joint-consistency.md`, which has the TS-5 section the 17:55 row asked U3 to add). The ACE's decision is three rows of `WP5d-decisions.md`, Sun 20 Dec 17:55: **(a) L3, one file per record**; **(b) W1, rdflib's serializer as it is**, with typed `xsd:dateTime` instants in the `+00:00` form (this departs from the study's lead, W3, and the row says why); **(c) I4, a Python API with `python -m byoo.records` as a thin command**. The losing options and their triggers are in the study and in the index line of `docs/trade-studies/README.md` (losing: L1, L2, L4, L5, L6; W2, W3, W4; I1, I2, I3; each with its trigger). The study's own header still reads `Decision: pending`, in the sense of the checker (a study records none); the README line says so. The 18:06 row rescaled the L3 trigger to "over 1 s at ten times the largest real vault's record count"; U5 measured it (below, "Sizes and performance"). **Status: met.**

### R-3: records are append-only and attributed

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_append_only.py tests/records/test_attribution.py
31 passed in 1.59s
```

`test_append_only.py` has the property test (`test_earlier_records_are_a_subset_of_later_records_and_unchanged`, twelve seeded random runs), `test_the_public_interface_has_no_edit_or_remove`, `test_a_seeded_removal_in_a_scratch_copy_fails_the_since_check` and `test_a_changed_record_fails_the_since_check_and_verify`. `test_attribution.py` has the refusal when a required actor has no source (`test_an_append_with_no_resolvable_actor_is_refused_when_required`), the per-kind requirement and the injectable clock. **Status: met.**

### R-4: the store is deterministic

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_determinism.py tests/records/test_roundtrip.py
28 passed in 2.16s
```

`test_five_processes_with_different_hash_seeds_and_input_orders_give_one_byte_sequence` (five fresh processes), `test_no_blank_node_is_written`, `test_loading_a_store_and_writing_it_again_gives_the_same_bytes`, `test_one_record_appended_in_two_stores_is_one_id_and_one_byte_sequence` and `test_the_same_content_at_two_instants_is_two_records`. `test_roundtrip.py` is the byte-identical write, read and re-write test that the ACE's W1 decision made the trigger for W3. **Status: met.**

### R-5: two clones appending merge without manual editing

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_two_clones.py tests/scat_records/test_two_clones.py
5 passed in 1.85s
```

`tests/records/test_two_clones.py` builds real git clones (it skips with the reason "git is not installed" where git is missing): different records merge with no conflict and both are held; a byte-identical record in both is one record; a second merge is a no-op; the same subject from the same status in both is a fork until a change follows both heads. L3 needs no repository setting: the grep for `gitattributes` over `src/byoo/records`, the SCAT adapter and `docs/records-store.md` is empty. `tests/scat_records/test_two_clones.py` copies files (no git) for two clones that adopt one vault: a fork per page, cleared by one status change per page.

**The writer's scratch run on a copy of a real vault** (not a test in the repository; the script is pasted in the appendix, "A. Two clones of a real vault"): the `required` sub-vault of node-pages (71 pages, 67 baseline records), two git clones, each sets two stub pages to `draft` through `set_status` (one page each, and one page both), commit, merge with plain `git merge`:

```
$ uv run --frozen --all-packages python twoclone.py        (from the repository root; the script is the appendix's)
origin: pages 71 records 67 stub pages 4
alice appended 2 records, bob 2
alice merged bob's (git exit 0): records 71 | origin plus 4 appended: 71
findings: [('fork', 'mail-relay')] | subjects: 3 stub pages touched: field-notes-template renewal-cost-visibility mail-relay
bob merged alice's: records 71 | store files equal: True
a second merge: no change, records 71
appended StatusChange ac58df1d52bcbbc75d73ee1289286e2e by alice via flag at 2026-12-21T08:39:52+00:00
the status change that follows both heads: exit 0 | findings after: ()
```

Every record of both clones is held (71 = 67 + 4), no merge conflict (the page edit of `mail-relay` is identical in both clones, so the pages merge too), the two clones end with the same files, a second merge changes nothing, and the one fork (the page both clones changed) is reported and cleared by the status change that follows both heads. The prototype's section 6 (R-1) shows the same on the candidate layout `file-per-record`. **Status: met.**

### R-6: the kinds are as the table says

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_kinds.py
9 passed in 0.35s
```

`test_each_broken_record_is_refused_with_found_where_required` (one broken record per refusal), `test_a_valid_record_of_each_kind_appends_and_round_trips`, `test_a_one_element_list_stays_a_list`, `test_author_and_reviewer_in_either_order_are_different_records`. **Status: met.**

### R-7: reconciliation

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_reconcile.py
29 passed in 0.44s
```

The base side: a hand edit of `status` is found (`test_a_hand_edit_of_a_page_status_is_found`) and not reported after the command (`test_the_same_edit_followed_by_the_record_is_not_reported`); a page with no record and not at the initial status is found (a); a record whose page is gone is found (b); a fork is found naming both heads even if the page agrees with one (c) and is cleared by a change that follows both; a vault with no store reports nothing and says nothing; a page at its head's `to` is not reported. Reconciliation runs with `scat_tools` and `byoo.domain` blocked. The decisions also have the SCAT adapter name a page with git conflict markers (`conflict-markers`, U7; see R-12 and "What was left").

SCAT's check, the one new rule and its test `tests/scat_records/test_check_silent_without_store.py`, are WP5d-U8's and are not on `dev` (the file does not exist on this tree). `scat_tools.records.reconcile` is the adapter's call (U7); `scat check` itself does not yet report a store finding.

<!-- PM: WP5d-U8 result -->

The ACE ruled (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (a)) that each declared exception's own reason is shown in the assembly outcome; today the outcome prints only the kind's text. Unit WP5c-F5 (in flight, unmerged) carries each declaration's reason into `Outcome.exceptions`. This affects the reason SCAT-RECORDS declares (decisions 02:16: "the condition no DC-10 kind states").

<!-- PM: WP5c-F5 result -->

**Status: pending U8.** The base side is met by command; SCAT's check is not on `dev`.

### R-8: adoption leaves pages alone

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_adoption.py
22 passed in 8.50s
```

Parametrized over the three sample vaults (`examples`, 13 pages; `koi`, 36; `node-pages`, 210): one baseline per page not at the initial status (`test_each_page_not_at_the_initial_status_gets_one_baseline_record`), actor and time given, `test_adoption_rewrites_no_page` and `test_adoption_changes_no_byte_outside_the_store` (a `git diff` over a copy under git, via `tests/scat_records/adoptkit.py`), a second run adds nothing, the vault check and the reconciliation are clean afterwards, and `init` makes the store (directory and marker) even where no page needs a baseline. The scratch measurement under "Sizes and performance" adopts the 210 pages: 64, 67 and 67 baselines. A page with a status outside the set is listed as skipped and stays a finding (`test_a_page_with_a_status_outside_the_set_is_listed_and_still_flagged`). **Status: met.**

### R-9: the status write path

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_set_status.py
21 passed in 1.19s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/ops/test_ops_status.py tests/ops/test_ops_done.py tests/ops/test_wp8_u1_set_status_check.py tests/mcp_server/test_mcp_tools.py)
50 passed, 84 warnings in 18.40s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_machine_schema.py tests/test_wp42_golden.py tests/test_u8_schema_data.py)
77 passed in 30.52s
```

(The 84 warnings are the MCP client's `DeprecationWarning` about `streamable_http_client`, as in SCAT's own baseline.) `test_set_status.py`: one record with `from`, `to`, actor and time; the next change follows the head and names its `from`; `test_the_result_is_the_one_a_vault_with_no_store_gives` (six cases: the result document is the one without a store); a refused change appends nothing (unknown status, missing page, done refusal, no-status page); `test_a_failed_page_write_appends_nothing`; `test_a_failed_append_is_reported_and_the_reconciliation_flags_the_page`; `test_the_fix_command_of_a_refused_append_makes_the_vault_clean`; `test_a_vault_with_no_store_is_untouched`. The SCAT tests the requirement names pass unchanged (no file of `packages/scat-tools/tests` is edited by any WP5d merge: R-18). **Status: met.**

### R-10: waivers and sign-offs for part (c)

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_waivers.py tests/records/test_signoffs.py tests/records/test_reference_doc.py tests/records/test_ledger_contract.py
71 passed in 0.49s
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_ledger_contract.py
37 passed in 0.39s
```

No `SKIPPED` line: `test_ledger_contract.py` imports WP5c's `tests/tiers/ledger_contract.py` (on `dev` since WP5c-U1) and runs it against `RecordLedger` in `src/byoo/records/ledger.py`; the adapter imports nothing from `byoo.tiers` (`grep -n "byoo.tiers" src/byoo/records/*.py` finds only the docstring that says so); the test imports `Waiver` and `WaiverLedger` from `byoo.tiers`. `test_waivers.py`: a waiver by a named person with constraint, subject, justification and expiry; those that apply at a time; an expired one marked expired and not dropped; an empty justification refused; a hook that refuses stops the append and is not interpreted; a hook that admits sees the record and the store; hooks run in order; a test pairing's waiver of a made-up constraint. `test_signoffs.py`: a sign-off opens with no participant; several participations read back each with a role; swapped roles read back different. `test_reference_doc.py` checks `docs/records-store.md` against the kind registry (a kind added to the registry fails until the doc names it). The scope's last clause, "No refusal or filter semantics of PC-28 or PC-29 is in `src/byoo/records/`": the hook is the only seam (`hooks.py`); the writer read no refusal rule of a tier there. **Status: met.**

### R-11: the engine reads X_P and X_D together

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_read_together.py tests/records/test_port.py
21 passed in 0.90s
```

(a) `test_port.py`: `read_status` returns the head's `to`, a subject with no change answers the declared fallback marked as one, a fork raises `ForkFound` and is not answered silently. (b) and (c) `test_read_together.py`: "pages at status s that have a waiver" over the joined graph (`test_pages_at_a_status_that_have_a_waiver_are_the_expected_pages`), the answer the same whichever is loaded first, records loaded in pieces in any order to the same graph, a name the export does not bear is listed by `unjoined()`.

**The gap.** The scope's check names two test files, `tests/records/test_read_together.py` and `tests/scat_records/test_read_together.py`. **The second does not exist** (`ls tests/scat_records` lists `adoptkit.py conftest.py test_adapter.py test_adoption.py test_conflict_markers.py test_entry.py test_location.py test_rename_merge.py test_set_status.py test_two_clones.py`; the 22 tests of `test_adoption.py` include the join over the real export for contributor pages only). The base's tests use a synthetic vault (`tests/records/test_read_together.py` says so in its docstring). No row of `WP5d-decisions.md` waives the SCAT-side file; the ACE's last row (03:51, item (b)) has it written: "the scope's test `tests/scat_records/test_read_together.py` is written (the reading on SCAT's real vault, not a scratch script)", in the tests-only unit WP5d-U10. To see whether the requirement holds on SCAT's real sample vault, the writer ran the three questions in a scratch script (the appendix, "B. R-11 on the real sample vault"; a copy of node-pages is adopted, a waiver is appended to three `done` pages and one `draft` page of each sub-vault, and the export and the store are joined with SCAT's `node_name` and `scat:status`):

```
$ uv run --frozen --all-packages python r11_probe.py        (from the repository root; the script is the appendix's)
disallowed pages 68 | waiver at done: True | at draft: True | load order independent: True | unjoined: 0
optional pages 71 | waiver at done: True | at draft: True | load order independent: True | unjoined: 3
required pages 71 | waiver at done: True | at draft: True | load order independent: True | unjoined: 3
pages 210 | read_status equals the page's status: 210 | marked fallback: 12
```

So on the real 210 pages: `read_status` equals the page's status for all 210 (12 of them answered as the marked fallback, the pages at the initial status with no record), the waiver query returns exactly the expected pages in both load orders, and the unjoined names are the contributor pages (3 in each of two sub-vaults; the third sub-vault has none). This is the writer's evidence and **not a test in the repository**; a test at the path the scope names would make it one. <!-- PM: WP5d-U10 result -->

**The finding, stated plainly.** On SCAT's real vault, before U10, the repository covered (a) `read_status` only for renamed pages (`tests/scat_records/test_rename_merge.py` reads the new name and the two merged names) and (b) and (c) only on the synthetic vault of `tests/records/test_read_together.py`. The first commit of this file called R-11 "met with note"; the accurate reading was **not met in the repository, shown by an uncommitted probe**. It is "pending U10" now. The ACE's ruling (03:51 (b)) has unit WP5d-U10 write the test; the unit is built (branch `WP5d-U10`, head `6cbae812`), is in review and is not merged, so none of its numbers is cited here.

<!-- PM: WP5d-U10 result -->

**Status: pending U10** (the scope's SCAT-side test is not on `dev`; the writer's run shows the requirement holds on the real vault, and is not that test).

### R-12: the layout is the one the study chose, and the vault reader ignores it

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_location.py
8 passed in 3.54s
```

`test_read_vault_gives_the_same_vault_with_and_without_the_store` (three sample vaults), `test_each_sub_vault_of_node_pages_gets_a_store_of_its_own`, `test_every_record_file_is_turtle_that_rdflib_parses_and_a_person_can_read` (three sample vaults) and `test_the_store_lives_inside_the_vault_and_nowhere_else`. The store is `<vault>/.byoo/records/`, one `.ttl` file per record and the marker `.byoo-store`. **Status: met.**

### R-13: the structure export is deterministic, with stable names for tellings

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/test_export_deterministic.py
12 passed in 4.19s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_rdf_export.py tests/test_statements.py tests/test_scope.py)
34 passed in 5.47s
```

`test__export__is_one_byte_sequence_across_hash_seeds_and_read_orders`, `test__export__writes_no_blank_node`, `test__export__names_every_telling_by_content`, `test__export__telling_names_survive_a_line_inserted_and_a_telling_added`, `test__export__is_the_old_graph_with_blank_nodes_named` (isomorphism after the new names are turned back to blank nodes), and the ordinal tests of U2's second commit. Only `rdf.py` was edited (`export.py` was not; R-18).

**Note.** `test__export__reordering_the_two_statements_keeps_the_names_and_swaps_the_notes` pins that the note is not in the name's key: among identical tellings the name follows the order, not the note, so a reorder swaps which note carries which name, and neither renames nor adds a telling. R-13 says a name is "a function of its own content (narrative, the edge's ends and type, and the ordinal among identical tellings)", and the note is not in that list, so the behaviour matches the wording; the U2 reviewer asked for the wording to be decided (the PM's notes). **The ACE accepted it** (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (c): "identical tellings reordered swap which note carries which name; pinned by a test, stated in the docs"). The behaviour is stated in `docs/records-store.md`, in a paragraph "Names of tellings" added in this branch's second commit (the ACE authorised that one paragraph); the tests that check the reference doc and the export were run after the edit:

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_reference_doc.py tests/records/test_glossary.py tests/test_export_deterministic.py
29 passed in 5.97s
```

**Status: met with note** (the note is the accepted behaviour).

### R-14: the base holds no vocabulary and no policy, and is independent of both pairings

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_independence.py tests/records/test_second_pairing.py
10 passed in 1.82s
$ uv run --frozen python scripts/check_vocabulary.py
vocabulary: no SCAT or ANT word in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo (77 terms)
imports: none forbidden in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo
rc 0 (1 s wall)
```

`test_records_and_the_command_import_and_run_with_the_pairing_and_the_domain_half_blocked` (the module imports and runs with `scat_tools` and `byoo.domain` blocked in `sys.modules`), `test_the_source_imports_nothing_of_a_pairing_or_the_domain_half`, `test_a_seeded_pairing_status_word_in_a_scratch_copy_fails` and `test_a_seeded_import_of_the_pairing_fails_the_import_rule` (the seeded defects fail the checks). `test_second_pairing.py`: another pairing's status set governs and optional attribution lets the actor be absent; a subject with no declared status set takes any status; the pairing adds a kind and the store holds it. `test_reconcile.py::test_reconciliation_runs_with_the_pairing_and_the_domain_half_blocked` does the same for the reconciliation. **Status: met.**

### R-15: the one new check, and nothing else, is new to SCAT's users

What the scope's check names and what is on `dev`: `tests/scat_records/test_nothing_else.py` does not exist (it is U8's). What is merged and shows that SCAT's outputs for a vault with no store are unchanged:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_machine_schema.py tests/test_wp42_golden.py tests/test_u8_schema_data.py)
77 passed in 30.52s
```

(the same run as under R-9); `tests/scat_records/test_set_status.py::test_the_result_is_the_one_a_vault_with_no_store_gives` (six cases), `::test_a_vault_with_no_store_is_untouched`, `tests/scat_records/test_location.py::test_read_vault_gives_the_same_vault_with_and_without_the_store`, and `tests/scat_records/test_entry.py::test_check_on_a_vault_with_no_store_says_so_and_creates_nothing` (22 passed with `test_adapter.py` and `test_conflict_markers.py`). The scope's R-15 is "for a vault with a store the differences are the store file, a record per status change and the findings of the reconciliation check under its one id": the last clause, and its listing "with its tier, its sense and its status behaviour (none)", are U8's.

<!-- PM: WP5d-U8 result -->

The ACE ruled (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (a)) that each declared exception's own reason is shown in the assembly outcome; today the outcome prints only the kind's text. Unit WP5c-F5 (in flight, unmerged) carries each declaration's reason into `Outcome.exceptions`. This affects the reason SCAT-RECORDS declares (decisions 02:16: "the condition no DC-10 kind states").

<!-- PM: WP5c-F5 result -->

**Status: pending U8.**

### R-16: renames and merges follow

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/scat_records/test_rename_merge.py
17 passed in 1.64s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/ops/test_ops_rename.py tests/ops/test_ops_merge.py)
98 passed in 27.17s
```

After `rename` a Renaming that `carries` the history is appended, the earlier record of the old name resolves to the new, `reconcile` is clean and the status of the page is read from the history (`RecordStatusReader(store).read_status(NEW) == "done"`); after `merge` a Renaming that `retires` the folded name is appended and the surviving page's status is read from its own history. The base side is `tests/records/test_store_renames.py` and the reconcile tests (F1: a name a `carries` renaming left takes no further status change; it is refused with a typed reason). Without a store the operations are unchanged (SCAT's own tests pass unchanged). **Status: met.**

### R-17: the command

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_command.py
79 passed in 1.77s
$ uv run --frozen --all-packages python -m byoo.records --help
usage: python -m byoo.records [-h]
                              {init,check,status-change,sign-off,participation,waiver,renaming}
                              ...

Append process records to a vault's store and check the store.
(... the positional list and the exit statuses 0 to 6, printed by the command; `test_the_usage_text_lists_every_exit_status` pins it)
```

The usage names `init`, `check` and one subcommand per kind (`test_the_usage_text_names_init_check_and_every_kind_of_the_registry`); the exit codes are pinned (`test_the_exit_codes_are_pinned`: 0 ok; 1 a finding or a record removed or changed since; 2 usage; 3 a typed refusal, nothing written; 4 a store error; 5 `check` with no store; 6 `check --since` with no usable earlier copy); the actor sources are tested in order (`test_the_actor_sources_are_named_in_the_order_the_doc_and_the_command_use`); a command and `append_kind` write the same bytes. There is no `scat records` command (decision I4), and `tests/scat_records/test_entry.py::test_there_is_no_scat_records_command` pins it. The pairing's wrapper is `python -m scat_tools.records`. The ACE accepted the exit codes 0 to 4, the kebab-case flags, the `--since` behaviour and the no-store line with exit 5 at 22:15 (decisions). **Status: met.**

### R-18: the blast radius holds

The union of `git diff --name-only <first parent> <merge>` over the ten unit merges (U0 2 paths, U1 5, U2 2, U3 9, U4 24, U5 11, F1 6, F2 14, U6 7, U7 16: 96 entries) is **73 distinct paths** (the commands are below). Read against the scope's tables, 62 are WP5d's own paths (`src/byoo/records/**`, `tests/records/**`, `spikes/wp5d/**`, the TS-5 files, `docs/records-store.md`, `rdf.py`, `records.py`, `tests/scat_records/**`, `tests/test_export_deterministic.py`); the other 11 are listed here:

```
$ for m in d08fe1f2 58acac51 ec565078 5d290aca 9fac4da9 591e7874 076116fd 13fbb352 76c878f5 e0adb37c; do git diff --name-only $m^1 $m; done | sort -u | grep -v -E '^(src/byoo/records/|tests/records/|spikes/wp5d/|docs/trade-studies/ts5|docs/records-store\.md$|packages/scat-tools/src/scat_tools/(rdf|records)\.py$|tests/scat_records/|tests/test_export_deterministic\.py$)'
baselines/scat-tools.md
docs/records-measurements.md
docs/trade-studies/README.md
docs/trade-studies/joint-consistency.md
glossary.yaml
packages/scat-tools/src/scat_tools/ops/merge.py
packages/scat-tools/src/scat_tools/ops/rename.py
packages/scat-tools/src/scat_tools/ops/status.py
pyproject.toml
src/byoo/__init__.py
uv.lock
$ for m in <the ten merges>; do git diff --name-only $m^1 $m -- src/byoo/coupling src/byoo/assembly src/byoo/tiers src/byoo/process src/byoo/domain docs/rule-form docs/contracts tests/domain tests/assembly tests/coupling tests/tiers tests/factors tests/pairings tests/process scripts packages/scat-tools/tests packages/scat-tools/ontology packages/scat-tools/src/scat_tools/checks; done
(no output for any of the ten)
```

So no file of WP5a, WP5c, WP5e or WP5a-U6's lists, no `scripts/check.sh`, no `src/byoo/process/**` or `domain/**`, no SCAT test, no `checks/**`, no `ontology` file, no `vault.py` and no `export.py` is edited by a WP5d unit on `dev`.

**Shared files, each hunk (the scope's table):**

| Shared file | Edited by | The hunk | Region held? |
|---|---|---|---|
| `packages/scat-tools/src/scat_tools/ops/status.py` | U7 | in `set_status` only, after the page write: a local import and `if lost := records.status_changed(vault.root, page, status): done = replace(done, refused=(lost,))` (6 lines added, none changed) | yes; the refusals, the guard and the line editor are untouched |
| `ops/rename.py` | U7 | after the pages are written: a local import, `lost = None if plan else records.renamed(vault.root, pa.name, c)`, and `refused=(lost,) if lost else ()` in the result (6 lines and one keyword) | yes; the `refused=` keyword is the reporting of a failed append (R-9), not a change to WP5a's refusal logic |
| `ops/merge.py` | U7 | the same, with `records.merged(vault.root, pa.name, pb.name)` | yes, as for `rename.py` |
| `baselines/scat-tools.md` | U7 | `Passed:` 5748 to 5749, `Total:` 5774 to 5775 and one dated section naming `records.py` (the rule). **Also one hunk in another unit's dated section, authored in the conflict resolution of the merge `89ec1df4` (dev into U7; its U7-side parent has no such section, its `dev` parent reads "5747 to 5748", the merge result reads "5748 to 5749"), so `e0adb37c`'s net diff shows it**: the section "WP5c-U10: +1 guard case" read "`Passed:` goes from 5747 to 5748 and `Total:` from 5773 to 5774 (5748 passed ...)" on `dev` before the merge (`git show e0adb37c^1:baselines/scat-tools.md`) and reads "from 5748 to 5749 ... from 5774 to 5775 (5749 passed ...)" after it (`e0adb37c`; the merge `89ec1df4` of `dev` into U7 has the message "baseline 5749/5775 with both dated sections") | the rule's hunks yes; **the hunk in U10's section is outside the region** (the rule is a dated line naming the unit's own files). Both sections now state the same raise, and the sections in file order read U4 5746 to 5747, U10 5748 to 5749, U7 5748 to 5749; U10's own raise was 5747 to 5748. The first lines of the file (5749, 5775) are right. The ACE ruled it a history error (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51), item (d)) and had it fixed on the U8 branch (`baselines/scat-tools.md`: U10's section back to "5747 to 5748", U7's "5748 to 5749") |
| `glossary.yaml` | U0 (the block of five terms, appended), F2 (the `store` entry) | U0: 5 keys appended, no line changed; F2: one line of the `store` entry changed (a directory of per-record files plus a marker, not one file) | U0 yes; F2 is the entry the 22:15 row put in F2's zone |
| `src/byoo/__init__.py` | U4 | `from byoo import process, records` and `"records"` in `__all__` | yes (the export line of `byoo.records`) |
| `docs/trade-studies/README.md` | U3 | one index line (the TS-5 line) | yes |
| `packages/scat-tools/src/scat_tools/rdf.py` | U2 | the telling names (32 lines changed); `export.py` was not edited | yes |
| `checks/rules.ini`, `checks/problem.py`, `tests/domain/test_registry.py`, `docs/domain-rules.py`, `docs/domain-rules.md` | none on `dev` | not edited by a merged unit | these are U8's |

**Every edit outside the scope's tables, with its authority:**

| Path | Edited by | What | Authority |
|---|---|---|---|
| `pyproject.toml` (one dependency line) and `uv.lock` (5 lines) | U4 | `rdflib>=7.6,<8` declared as a direct dependency (the lock still resolves rdflib 7.6.0) | the scope's table says "none expected"; `WP5d-decisions.md`, Sun 20 Dec 18:19, "WP5d-U4 calls (ACE)", item (1): "pyproject change authorised for U4 only" |
| `docs/trade-studies/joint-consistency.md` | U3 | a section "TS-5 against the joint reading", one list item and one source line | `WP5d-decisions.md`, Sun 20 Dec 17:55, "TS-5 side findings": `check_studies.py --require-joint` fails without it, "U3 adds a TS-5 section there" |
| `glossary.yaml`, the `store` entry | F2 | one line | `WP5d-decisions.md`, Sun 20 Dec 22:15, "WP5d-U6 review calls", item (4): "F2's zone includes the glossary's `store` entry" |
| `docs/records-measurements.md` (new, 45 lines) | U5 | the load times and the record count of the sample vaults, the L3 trigger | the 18:06 row says "U5 measures the count on SCAT's sample vaults and states the figure" and the 20:44 row records the figure; neither names a file. **Accepted by the ACE** (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (d): "`docs/records-measurements.md` accepted") |
| `baselines/scat-tools.md`, the section "WP5c-U10: +1 guard case" | U7 (authored in the conflict resolution of `89ec1df4`; shown by the net diff of `e0adb37c`) | the numbers of another unit's dated section changed (shared-file table above) | none when it was made. **The ACE ruled it a history error** (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51, "WP5d-U8 and U9 review items (ACE)"), item (d)): "U10's section goes back to '5747 to 5748', and U7's section says '5748 to 5749'; fixed on the U8 branch, which edits that file anyway". Not on `dev` until U8 merges |

The writer reads the first three as covered and the fourth as having no authority that names it; the fifth edit outside its region is the baseline hunk in the table above, which the ACE ordered fixed on the U8 branch. `docs/records-store.md` was created by U4 (the scope's unit table gives it to U6); it is in WP5d's own table, so this is not an out-of-table edit.

**U8's hunks** (`checks/records.py`, `rules.ini`, `problem.py`, `tests/domain/test_registry.py`, `docs/domain-rules.*`, the seeded test, `baselines/scat-tools.md`) are not on `dev`.

<!-- PM: WP5d-U8 result -->

**Status: pending U8.** For the ten merged units the radius holds except for five edits outside the tables or their regions: four with an authority on record (the last, `docs/records-measurements.md`, accepted by the ACE at 03:51) and the hunk in WP5c-U10's section of the baseline file, a history error the ACE ordered fixed on the U8 branch. This branch's second commit edits one paragraph of `docs/records-store.md` (the ACE authorised it, item (c)) and this file.

### R-19: SCAT's behaviour is preserved at every unit's merge and at the end

**The fast tier on this tree** (`scripts/check.sh`, `BYOO_FULL` unset): see "Final check" at the end (the run is made with this file in place).

**SCAT's collected count equals the baseline's `Total:`:**

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider | tail -1)
5775 tests collected in 3.06s
$ head -5 baselines/scat-tools.md
Passed: 5749
Skipped: 26
Total: 5775
Environment-skips: 7
Failed: 0
```

5775 equals `Total:`. The writer did not run SCAT's whole suite (that is `scripts/check.sh --full`). The SCAT tests the writer ran, all passed: 50 (R-9), 34 (R-13), 77 (R-9, R-15), 98 (R-16) and the 664 of the two scans below. The guard case of the new file is there:

```
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider -rs tests/test_stakeholder_guard.py tests/docs/test_residue_patterns.py)
SKIPPED [13] tests/test_stakeholder_guard.py:88: names the old shape on purpose
664 passed, 13 skipped in 1.62s
$ (cd packages/scat-tools && uv run --frozen --package scat-tools pytest --collect-only -q -p no:cacheprovider tests/test_stakeholder_guard.py | grep records)
tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer[src/scat_tools/records.py]
```

(the second command's output also lists four data files whose names contain "records"; the one case for the new source file is the first line; the 13 skips are the baseline's own, "names the old shape on purpose"). These are the two SCAT scans the PM's notes name as exposed by a new file under `scat_tools/` (`test_stakeholder_guard.py`, `test_residue_patterns.py`); both pass with `records.py` on this tree.

**Which WP5d unit raised the baseline:** one, U7 (`records.py`, +1 guard case; `Passed:` 5748 to 5749 and `Total:` 5774 to 5775, dated section "Mon 21 Dec 2026, WP5d-U7: +1 guard case for a new file"). No other merged unit adds a file under `packages/scat-tools/src/scat_tools/` (U2 edits `rdf.py` and adds none). Changed SCAT tests: **none** (the loop under R-18 prints nothing for `packages/scat-tools/tests`). U8 raises it again (`checks/records.py` +1 guard case, the seeded test +1: 5751/26/5777 on its branch, per the PM).

**`--full` by merge commit, as the repository records it** (the gate logs themselves are not in the repository; the PM ran each at merge):

| Merge | What the board records |
|---|---|
| `58acac51` U0, `d08fe1f2` U1, `ec565078` U2, `5d290aca` U3 | no gate text (U0, U1 and U2 are "merged"; U1's merge message says "reviewed PASS"). U2 is the SCAT-touching one of these (`rdf.py`) and the board has no `--full` line for it |
| `9fac4da9` U4 | "two reviews, --full green" |
| `591e7874` U5 | "two reviews, --full green" |
| `076116fd` F1 | "review PASS, --full green" |
| `13fbb352` F2 | "review PASS, --full green" |
| `76c878f5` U6 | "fresh review plus two narrow checks PASS, --full green" |
| `e0adb37c` U7 | "review PASS, --full green 5749/26/5775" |

**Not run by the writer.** `scripts/check.sh --full`: the merged-tree results are the PM's ("run by the PM at merge", logs not in the repository), so "skips stay exact" (26 on macOS) is not shown by the writer's commands for the whole suite.

<!-- PM: paste final --full result -->

<!-- PM: WP5d-U8 result -->

**Status: pending U8** (and the PM's final `--full`). The fast tier on this tree, the collected count against the baseline and the one raise by this package (U7, +1, by the rule of `WP5a-decisions.md`, 14:12) are met by command.

### R-20: the package's own checks run from the one command

```
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records tests/scat_records tests/test_export_deterministic.py
SKIPPED [1] tests/records/test_load_measurement.py:93: over ~20 s on a busy machine: run with scripts/check.sh --full (sets BYOO_FULL=1)
487 passed, 1 skipped in 45.12s
$ grep -n "testpaths" pyproject.toml
27:testpaths = ["tests"]
$ for m in <the ten merges>; do git diff --name-only $m^1 $m -- scripts; done        (the loop under R-18, `scripts` among its paths)
(no output)
```

`scripts/check.sh` runs `uv run --frozen --all-packages pytest` over `tests`, so the three paths run with the rest; `check.sh` was not edited by any WP5d merge (the loop under R-18). The one skip is the measurement of 5000 records, which skips unless `BYOO_FULL=1`; the writer ran that file on its own with `BYOO_FULL=1` (under "Sizes and performance"; this is not `check.sh --full`). Tests that need git skip with the stated reason where git is missing (`pytestmark = pytest.mark.skipif(shutil.which("git") is None, reason="git is not installed")` in `tests/records/test_two_clones.py`). **Status: met.**

### R-21: the glossary and the reference

```
$ uv run --frozen python -c "import yaml; g = yaml.safe_load(open('glossary.yaml')); print({k: k in g for k in ('page','vault','store','telling','process record')})"
{'page': True, 'vault': True, 'store': True, 'telling': True, 'process record': True}
$ uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs tests/records/test_glossary.py tests/records/test_reference_doc.py
17 passed in 0.03s
```

`test_glossary.py` checks each term is a top-level key once, has a sense, and that the `store` entry names the directory and the marker and not one file. `test_reference_doc.py` checks `docs/records-store.md` against the registry and the command. **Status: met.** The glossary needs no term this package has not added: the writer found none missing ("store" was corrected by F2 for L3).

### R-22: needs found outside these goals are raised, not built

The list is "What was left" below. No stage-move record kind, no switch of SCAT's status reads to the store, no converter and no prose in the store was built: the merged tree has no `Stage` kind in the registry (`test_the_registry_holds_the_five_kinds_of_the_table`), `status_of` and `by_status` are unchanged (the loop under R-18 shows no `checks/**` or SCAT test edit), `convert.py` is only in the spike. **Status: met.**

## Sizes and performance (recorded, not gated)

The scope's default: "U1 and U9 report the append and check time on the 210-page vault and the size of the store; no threshold is set". U1's are in `spikes/wp5d/results.md` section 7 (above). U9's, for the built store, measured by the writer on a copy of node-pages (the script is the appendix's "C"; the machine's load average was about 10; in-process times, best of 3 for `check`, the first call for the others):

```
$ uv run --frozen --all-packages python measure.py        (from the repository root)
disallowed: 68 pages, adopt 0.20 s (64 baselines), store 65 files 20564 bytes, check 67 ms, set_status with record 88 ms, check after 67 ms
optional: 71 pages, adopt 0.25 s (67 baselines), store 68 files 21491 bytes, check 71 ms, set_status with record 76 ms, check after 70 ms
required: 71 pages, adopt 0.22 s (67 baselines), store 68 files 21491 bytes, check 74 ms, set_status with record 82 ms, check after 71 ms
three stores: 204 files, 64425 bytes; `check` as a command (process start included): 0.29 s
```

For the 210 pages: 198 baseline records, one file each, with a marker file per store; 204 files and 64,425 bytes after the three appended records (file sizes, not disk blocks); one `check` of a store of about 70 records takes 70 ms, one status change through `set_status` (the page write, the append and SCAT's own check call) about 80 ms, and `check` as a command with the interpreter started 0.29 s.

The L3 trigger, with the file `tests/records/test_load_measurement.py` run on its own with `BYOO_FULL=1` (not `check.sh --full`):

```
$ BYOO_FULL=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider -rs -s tests/records/test_load_measurement.py
records an adopted store holds, per sample vault: {'research/node-pages/vault/required': 71, 'research/node-pages/vault/optional': 71, 'research/node-pages/vault/disallowed': 68, 'research/range/koi/vault': 36, 'contracts/examples': 13}
load of 710 records (10 x 71): 0.268 s fastest, 0.278 s slowest of 3
load of 5000 records (10 x 500): 1.957 s fastest, 2.028 s slowest of 3
3 passed in 9.99s
```

The ACE's rescaled trigger (18:06) is "over 1 s at ten times the largest real vault's record count": the largest real vault is the 71-page one, whose pages all have a `status` (71 pages with a status; `docs/records-measurements.md` and `test_load_measurement.py` call this 71 records), while its adopted store holds **67 records** (the four pages at `stub` get none; the writer's scratch run above shows 67); ten times 71 is 710 (ten times 67 would be 670, which loads faster), and 710 load in 0.27 s here (U5 stated 0.25 to 0.56 s in `docs/records-measurements.md`). **The trigger does not fire.** The 5000-record figure (about 2 s) is the synthetic scale the 18:06 row put aside ("SCAT's vaults hold 68 to 71 pages"), and it would exceed 1 s were it a real vault.

## What was left

None of the following was built silently. Each is listed so the ACE can disposition it. "As found" is the status in the repository on this tree.

| Item | What it is | Status as found |
|---|---|---|
| Stage-move records | SCAT keeps the stage and its `set_by` in the lifecycle file; a stage-move kind was a candidate (scope non-goal, default) | **not built**; the registry has the five kinds of the table |
| SCAT's status reads from the store | `status_of`, `by_status` and `as_done` read the page (OD3 (a)); the store guards it through the check | **not switched**; "taken up when part (c)'s evaluator reads status through the port" (scope, OD3) |
| A converter between pages and Turtle | options (i) and (ii) of D-6 were not chosen; the spike's `convert.py` is not in the base | **not built** |
| Prose or structure in the store | X_D stays in pages; the export is one way | **not built** |
| SCAT-side read-together test | the scope names `tests/scat_records/test_read_together.py` (R-11); it does not exist | **in unit WP5d-U10** (tests only, in flight, unmerged; `WP5d-decisions.md`, last row (Mon 21 Dec 03:51), item (b)); the writer's run on the real 210 pages shows the requirement holds (R-11) <!-- PM: WP5d-U10 result --> |
| Two clones of a real vault, with the built store, as a test | the scope's D-7 and "good enough" item; shown by the writer's scratch run and the prototype, and in `tests/records/test_two_clones.py` for a synthetic store | **in unit WP5d-U10** (item (b): "fork reported, then cleared"; pending); `tests/scat_records/test_two_clones.py` covers the real `examples` vault by file copy (adoption twice, fork cleared); only the git merge with appended records on a larger real vault is untested until U10 merges (pending); the scratch script is the appendix's "A" |
| Note not in the telling name's key (U2) | among identical tellings a reorder swaps which note carries which name (R-13) | **accepted by the ACE** (`WP5d-decisions.md`, last row (Mon 21 Dec 03:51), item (c)); pinned by a test; stated in `docs/records-store.md`, "Names of tellings" (added by this branch's second commit) |
| `same_to` (U5 remainder 3, 20:50 row) | U1's flag for a fork whose heads share a `to` is not carried as data in the finding; the `found` text lists the `to` values | **not carried**: `grep -rn same_to src tests packages/scat-tools/src` prints nothing (it is in the spike only); stated in `docs/records-store.md`; recorded here as the ACE's row asks |
| Clock skew between clones (U5 remainder 4) | skew can change which of two concurrent renamings wins (`(at, id)` order); every clone still agrees on the result | **not measured** (stated in `docs/records-store.md`, "Not covered (3)"); recorded here as the ACE's row asks |
| A raw conflict-marker string as the base's `status` | `docs/records-store.md` ("Page-status conflicts", Not covered (1)) says the base reports it as an unrecorded status, a `None` is not judged, and neither is named as a conflict | **in unit WP5d-U10** (item (b): "offered as a `status` to the base (refused, with the reason)"; unmerged). On this tree there is **no test in the base**: `grep -rn "<<<<<<<\|raw marker" tests/records` prints nothing. SCAT's adapter names a page with markers `conflict-markers` (U7; `tests/scat_records/test_conflict_markers.py`), and `reconcile` does not judge such a page; the doc's "(1)" was not updated by U7. **It is reworded in this branch's third commit** by the ACE's row of Mon 21 Dec 04:08 ("Conflict markers as status strings"): a marker as a page's `status` is one `unrecorded-status` finding and its fix is refused under a declared status set; a marker as a record's `to` or `from` is refused only under a declared set (SCAT declares one), and with none any string is accepted (the base holds no policy). The doc cites `tests/records/test_raw_marker_status.py` as WP5d-U10's; that file is on branch `WP5d-U10` (head `6cbae812`) and **not on this branch or `dev`**, so until U10 merges the citation is a forward reference. The doc tests (`test_reference_doc.py`, `test_glossary.py`: 17 passed) do not check test names and pass |
| Contributor pages | the export writes no node for them (6 of 210); their records are in the store; `JoinedGraph.unjoined()` lists them | **decided by U7 and accepted (00:54)**; no status query over contributors; if one is needed the export grows a node (`rdf.py`); tested in `test_adoption.py::test_contributor_pages_are_adopted_like_any_page_but_the_export_has_no_node_for_them` |
| Two clones adopting one vault | make a fork per page; cured by one status change per page that follows both heads | **documented and tested** (U7 choice (d), `tests/scat_records/test_two_clones.py`); not prevented |
| `docs/records-measurements.md`; the hunk in WP5c-U10's section of `baselines/scat-tools.md` | the first accepted by the ACE (03:51 (d)); the second a history error | the second is fixed on the U8 branch (unmerged): <!-- PM: WP5d-U8 result --> |
| ant-rdf's `write_turtle` overwrites | a second waiver of one target on one day replaces the first (`write_text`) | **recorded for WP6** (decisions 17:55), ant-rdf is read only; not fixed |
| The L3 trigger at real scale | revisit if a vault's records take over 1 s to load at ten times the largest real vault | **does not fire** (0.27 s at 710, above) |
| A merge driver or a union rule | L2 wins only if GitHub's web merge honours `merge=union`; L5 fails a fresh clone | **not used** (L3 needs no setting) |
| U1's minor review items | the "asserts first" claim; `results.md` rewritten by the run with the commit in it; README timings | **not changed** (R-1) |
| Scope text | the scope's unit table says `docs/records-store.md` is U6's, but U4 created it; the "Definition of done" item "no open item remains unresolved" is the ACE's | for the ACE |
| `board.md` | the WP5d row says "U8 in flight, U9 (review) to come" and has no row for U9 | for the PM |
| WP5d-U8 | SCAT's one new check, its seeded test, the registry count, the baseline raise | **on its branch, in review; not on `dev`** |

## Process notes

These are facts, not judgements.

**(a) TS-5.** The study recommended W3 (its own block writer) for the serialisation; the ACE chose W1 (rdflib's serializer as it is) on four reasons stated in the 17:55 row, with W3 as the trigger if the byte-identical re-write test fails or an rdflib upgrade changes a new record's bytes. The ACE rescaled the L3 trigger at 18:06 after a reviewer measured 5000 one-record files loading in 1.4 to 1.9 s.

**(b) U4's calls (18:19) and the ledger order (18:41).** rdflib became a direct dependency; the ledger order is `(at, id)`, and the arrival mtime was dropped because it resets on clone. The 18:41 row dropped `order=` and `listing()`: "ledger order is a function of content". WP5c's `ledger_contract.py` gained two tests (unit WP5c-F3): the same records appended in different orders list identically, and equal `at` orders by id. No assertion was removed.

**(c) F1 (20:44).** `RecordStore.status_change` found a subject's head by exact name, so after a `carries` renaming a new status could not be appended under the new name. F1 resolves the head through the chain of `carries` renamings and refuses an append under a retired name with a typed reason.

**(d) F2 (22:15, 22:30, 23:00).** The status change checks `from` against the subject's current head or heads after the carries chain and refuses a mismatch as NOT_ADMISSIBLE with cause `from-not-head`, writing nothing. **An absent `from` is refused as `from-missing` when the subject already has a head**: absent `from` stays valid only for a subject's first record, the adoption baseline (R-8). **`from` is never filled in**: the ACE's reason is that filling it from the single head would let a caller with a stale view record a move from a status it never saw, which the check exists to catch; the command's `--from` is required except for a first record. **The fork rule**: a change follows every head, and `from` may name any one head's `to`; it is stated in `docs/records-store.md`. Every append verifies the store's integrity first, whatever the kind (one load per append). The 22:30 row adds: if a scope or kind table says otherwise, the unit stops and tells the ACE.

**(e) U6 (22:15).** Accepted, provided `docs/records-store.md` documents each: exit codes 0 to 4 (the command has 0 to 6, the 5 and 6 are the no-store line and the unusable `--since`, both decided at 22:15), registry-derived kebab names with one flag per field, a sign-off with participations as two commands, appends refused before `init`, `check` without pages judging integrity and forks only. `--since <ref>` refuses cleanly with a typed message outside a git repository and for an unknown ref.

**(f) U7's author choices (00:54), accepted:** (a) a page with no record above the initial status gets a first record (no `from`) with a note naming its earlier status; (b) on a hand-edited page `set_status` writes the page and reports the append as a typed refusal with the fix command, reconcile flags it, and running the fix makes reconcile clean (tested); (c) a rename of a page with no records appends a Renaming; (d) two clones adopting one vault make a fork, documented with its cure (one status change per page that follows both heads; tested). **Also accepted in the same row:** the order of writes is **the page first, then the record** (confirmed, not reversed: a record-first failure would leave a false claim in an append-only store); **no export node for contributor pages** (`JoinedGraph.unjoined()` lists them); **conflict markers** are caught by SCAT's `SCAT-FM-PARSE` and named `conflict-markers` by reconcile, with no new SCAT rule; adoption is `python -m scat_tools.records init`. The baseline after U10 then U7 ends at 5749/5775.

**(g) The order of writes in the command.** U1's Q4a and `docs/records-store.md` ("Order of writes: the page first, then the record") agree; `tests/scat_records/test_set_status.py` has the two failure tests.

**(h) U8's rulings (02:16 and 02:56)**, for the record only; U8 is not on `dev`: SCAT's reconcile check is declared to assembly as a declared exception (kind `exception`) under the standing mechanism; the 32nd rule `SCAT-RECORDS` and its seeded test were approved, with a new class `U` and the baseline note. This file describes none of its content.

**(i) The ACE's rulings of Mon 21 Dec 03:51** (`WP5d-decisions.md`, last row, "WP5d-U8 and U9 review items (ACE)"), applied in this branch's second commit: (a) each declared exception's own reason is shown in the assembly outcome, by unit WP5c-F5 (in flight); (b) R-11's test, two clones of a real vault with the built store, and a raw conflict-marker string offered as a `status` to the base are written in the tests-only unit WP5d-U10 (in flight); (c) R-13 accepted, stated in `docs/records-store.md`; (d) `docs/records-measurements.md` accepted, and the baseline rewrite by `e0adb37c` is a history error fixed on the U8 branch; (e) the F2 row's date is corrected by the ACE on `dev` (taken in this branch's merge of `dev` at `2eb8e9df`; it is no longer listed under "What was left").

**(j) The ACE's row of Mon 21 Dec 04:08** (`WP5d-decisions.md`, "Conflict markers as status strings (ACE, on WP5d-U10)"): "The base does not refuse marker strings on its own: a status is an opaque string unless the pairing declares a status set (the base holds no policy)"; the doc wording of "Page-status conflicts" follows it (this branch's third commit). The fresh review of the first commit (`d79366e7`) passed on numbers and statuses; its items are applied in the third commit (R-2 note, R-11 finding, baseline attribution, 67 against 71 records, the two-clone wording, the timing wording).

## Baseline

`baselines/scat-tools.md` on `dev` at `424a163c`: `Passed: 5749`, `Skipped: 26`, `Total: 5775`, `Environment-skips: 7`, `Failed: 0`. The collected count at this tree is 5775 (R-19). The log of the file shows the commits of this package that touched it: `11cd0cfb` (WP5d-U7: +1 guard case for `records.py`, Mon 21 Dec 00:43) and the merge `89ec1df4` (dev into U7, "baseline 5749/5775 with both dated sections", 01:18). The latter is the one that rewrote, in its conflict resolution, the numbers of WP5c-U10's dated section (R-18); the file's `Passed:`, `Skipped:` and `Total:` are not affected. The ACE ruled that rewrite a history error (`WP5d-decisions.md`, Mon 21 Dec 03:51, item (d)): U10's section goes back to "5747 to 5748" and U7's says "5748 to 5749", fixed on the U8 branch, which is not on `dev`; on `dev` the sections are as the log shows. The other raises are others' (WP5a-U2, WP5a-U3, WP5c-U4, WP5c-U10). This review edits no baseline file.

The rule applied is that of `WP5a-decisions.md` (Sun 20 Dec 14:12): a unit that adds a file under `packages/scat-tools/src/scat_tools/` raises `Passed:` and `Total:` by exactly the guard cases those files add, with a dated line naming the files. WP5d-U7: `records.py`, +1. WP5d-U8 (pending): `checks/records.py`, +1, and the seeded test `tests/checks/test_records_rule.py`, +1, per the ACE's 02:56 row ("5751/26/5777"); that is on its branch and is not counted here.

<!-- PM: WP5d-U8 result -->

## Definition of good enough

| Item | Verdict | Evidence |
|---|---|---|
| R-1 to R-22 met, each with its command output kept in this file | **not yet**: 15 met, 2 met with a note, 5 pending (R-7, R-15, R-18, R-19 on U8; R-11 on U10), none not met | the summary |
| The prototype's readout exists and answers its listed questions, with what it did not measure stated; the trade study decided with the losing options and their triggers | met | R-1, R-2 |
| Two clones that append on a copy of a real vault merge to a store holding every record, with the fork case reported and cleared | met by the writer's scratch run; the test is in unit WP5d-U10 (unmerged) | R-5, "What was left" |
| `scripts/check.sh --full` green at each SCAT-touching unit and at the end, under the baseline as raised only by the rule; no existing page changed by `init` | the PM's `--full` lines for U4 to U7, F1 and F2 are on the board; the final one and U8's are pending; "`init` changes no page" is met by command | R-8, R-19 |
| WP5c can record and read a waiver from `docs/records-store.md` and `src/byoo/records/` alone | met | R-10 (the ledger contract, 37 passed) |

**Definition of done** needs "no open item remains unresolved": the items marked "for the ACE" and "for the PM" in "What was left", and U8, are open.

## What the writer could not verify

- The `--full` results of every merge and the final one (not run by the writer; the PM's logs are outside the repository). "Skips stay exact" for the whole SCAT suite follows from them and is not shown here.
- The content of WP5d-U8, WP5d-U10 and WP5c-F5 and their reviews (not on `dev`; the placeholders).
- The reviewers' own reports for U1 to U7, F1 and F2 (not in the repository; the board, the merge messages and the decisions are what is cited).
- That the scratch script of R-11 and the two-clone run would pass as tests in the repository (they were run, not committed).
- Behaviour on a Windows machine or with git absent (the git-dependent tests skip with a reason; that was not exercised).

## Final check

`./scripts/check.sh` (fast, `BYOO_FULL` unset) was run on the tree that holds this file, in the background, after it was written.

```
$ time ./scripts/check.sh
==> tests
collected 1612 items
================= 1532 passed, 80 skipped in 174.98s (0:02:54) =================
==> lint
All checks passed!
==> format
310 files already formatted
==> lock
Resolved 76 packages in 5ms
==> attribution
==> contracts (docs/contracts/check.py)
(... all ok ...)
==> vocabulary (scripts/check_vocabulary.py)
vocabulary: no SCAT or ANT word in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo (77 terms)
imports: none forbidden in /Users/z/Documents/GitHub/byoo-wt/WP5d-U9/src/byoo
check passed
real	3m3.861s
rc 0
```

The run began on the tree that held this file; two prose edits to the summary followed while it ran (no code block changed; `ruff format --check work-packages/WP5d-review.md` reports the file already formatted after them). The 80 skips are tests that skip unless `BYOO_FULL=1` (each skip reason names `--full`); the writer did not list them. The root suite collects 1612 items on this tree (WP5e's review recorded 1605 on `709f51db`; the difference is other units' tests merged since, which the writer did not itemise).

**After the merge of `dev` at `2eb8e9df` and the ACE's rulings of 03:51 (second commit).** `scripts/check.sh` was run again on the merged tree with the `docs/records-store.md` paragraph and this file as edited (the machine was loaded: 7:43):

```
$ time ./scripts/check.sh
==> tests
collected 1766 items
================= 1686 passed, 80 skipped in 456.56s (0:07:36) =================
==> lint
All checks passed!
==> format
311 files already formatted
==> lock
Resolved 76 packages in 6ms
==> attribution
==> contracts (docs/contracts/check.py)
(... all ok ...)
==> vocabulary (scripts/check_vocabulary.py)
check passed
rc 0 (463 s wall)
```

The root suite grew from 1612 to 1766 items because `dev` moved (WP5c units merged); the 80 skips are unchanged. The sentence about what the writer did not itemise stands.

**After the review's items (third commit; `dev` merged at `bfa889ae`).** `scripts/check.sh` was run again with the reworded `docs/records-store.md` paragraph and this file as edited:

```
$ ./scripts/check.sh
collected 1766 items
================= 1686 passed, 80 skipped in 257.68s (0:04:17) =================
All checks passed!                              (lint)
311 files already formatted                     (format)
Resolved 76 packages in 12ms                    (lock)
check passed                                    (vocabulary)
rc 0 (269 s wall)
```

## Appendix: the writer's scratch scripts

These are not in the repository. They are the exact text the writer ran, from the repository root, with `uv run --frozen --all-packages python <file>`. They write only into a temporary directory.

**A. Two clones of a real vault (`twoclone.py`, R-5)**

```python
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from scat_tools import records
from scat_tools.ops import set_status
from scat_tools.vault import read_vault

from byoo.records import RecordStore

ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_SYSTEM": os.devnull,
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@example.org",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@example.org",
}


def git(where, *args):
    return subprocess.run(
        ["git", "-C", str(where), *args], env=ENV, check=True, capture_output=True, text=True
    ).stdout


def count(root):
    return len(list(RecordStore(records.store_path(root), records.declaration()).records()))


tmp = Path(tempfile.mkdtemp())
SRC = Path("packages/scat-tools/research/node-pages/vault/required").resolve()
origin = tmp / "origin"
shutil.copytree(SRC, origin)
records.adopt(origin, actor="origin")
git(origin, "init", "-q", "-b", "main")
git(origin, "add", "-A")
git(origin, "commit", "-q", "-m", "adopted")
a, b = tmp / "alice", tmp / "bob"
git(tmp, "clone", "-q", str(origin), str(a))
git(tmp, "clone", "-q", str(origin), str(b))
stubs = [p.name for p in read_vault(origin).pages if p.status == "stub"]
print(
    "origin: pages",
    len(read_vault(origin).pages),
    "records",
    count(origin),
    "stub pages",
    len(stubs),
)
one, two, same = stubs[0], stubs[1], stubs[2]
for clone, who, page in ((a, "alice", one), (b, "bob", two)):
    with records.use(actor=who):
        set_status(page, "draft", root=clone)
        set_status(same, "draft", root=clone)
    git(clone, "add", "-A")
    git(clone, "commit", "-q", "-m", who)
print("alice appended", count(a) - count(origin), "records, bob", count(b) - count(origin))
git(a, "pull", "-q", "--no-rebase", str(b), "main")
print(
    "alice merged bob's (git exit 0): records",
    count(a),
    "| origin plus 4 appended:",
    count(origin) + 4,
)
found = records.reconcile(a)
print(
    "findings:",
    sorted((f.kind, f.subject) for f in found),
    "| subjects: 3 stub pages touched:",
    one,
    two,
    same,
)
git(b, "pull", "-q", "--no-rebase", str(a), "main")
print(
    "bob merged alice's: records",
    count(b),
    "| store files equal:",
    sorted(p.name for p in records.store_path(a).iterdir())
    == sorted(p.name for p in records.store_path(b).iterdir()),
)
git(a, "pull", "-q", "--no-rebase", str(b), "main")
print("a second merge: no change, records", count(a))
code = records.main(
    [
        "status-change",
        "--vault",
        str(a),
        "--subject",
        same,
        "--from",
        "draft",
        "--to",
        "draft",
        "--actor",
        "alice",
    ]
)
print(
    "the status change that follows both heads: exit",
    code,
    "| findings after:",
    records.reconcile(a),
)
shutil.rmtree(tmp)
```

**B. R-11 on the real sample vault (`r11_probe.py`)**

```python
import shutil
import tempfile
from pathlib import Path

from scat_tools import rdf, records
from scat_tools.vault import read_vault

from byoo.records import JoinedGraph, RecordStatusReader, RecordStore

SRC = Path("packages/scat-tools/research/node-pages/vault").resolve()
tmp = Path(tempfile.mkdtemp())
shutil.copytree(SRC, tmp / "vault")
total = same = fallback = 0
for sub in ("disallowed", "optional", "required"):
    root = tmp / "vault" / sub
    records.adopt(root, actor="probe")
    store = RecordStore(records.store_path(root), records.declaration())
    reader = RecordStatusReader(store, fallback=records.initial_status())
    pages = read_vault(root).pages
    for p in pages:
        got = reader.read_status_marked(p.name)
        total += 1
        same += got.status == p.status
        fallback += got.source == "fallback"
    done = [p.name for p in pages if p.status == "done" and p.type != "contributor"][:3]
    draft = [p.name for p in pages if p.status == "draft" and p.type != "contributor"][:1]
    for name in done + draft:
        store.append("Waiver", constraint="c1", subject=name, justification="probe", by="probe")
    export = rdf.build(root)
    kw = {"name_of": records.node_name, "status_predicate": rdf.SCAT.status}
    j1, j2 = JoinedGraph(**kw), JoinedGraph(**kw)
    j1.load_export(export)
    j1.load_records(store.records())
    j2.load_records(store.records())
    j2.load_export(export)
    at_done = j1.pages_at_status("done", with_record="Waiver")
    at_draft = j1.pages_at_status("draft", with_record="Waiver")
    print(
        sub,
        "pages",
        len(pages),
        "| waiver at done:",
        sorted(str(n).rsplit("/", 1)[-1] for n in at_done) == sorted(done),
        "| at draft:",
        sorted(str(n).rsplit("/", 1)[-1] for n in at_draft) == sorted(draft),
        "| load order independent:",
        at_done == j2.pages_at_status("done", with_record="Waiver"),
        "| unjoined:",
        len(j1.unjoined()),
    )
print(
    "pages", total, "| read_status equals the page's status:", same, "| marked fallback:", fallback
)
shutil.rmtree(tmp)
```

**C. Sizes and times (`measure.py`)**

```python
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from scat_tools import records
from scat_tools.ops import set_status
from scat_tools.vault import read_vault

SRC = Path("packages/scat-tools/research/node-pages/vault").resolve()
tmp = Path(tempfile.mkdtemp())
shutil.copytree(SRC, tmp / "vault")


def size(root):
    files = [f for f in records.store_path(root).iterdir() if f.is_file()]
    return len(files), sum(f.stat().st_size for f in files)


def best(fn, n=3):
    out = []
    for _ in range(n):
        t = time.perf_counter()
        fn()
        out.append(time.perf_counter() - t)
    return min(out)


tot_files = tot_bytes = tot_records = 0
for sub in ("disallowed", "optional", "required"):
    root = tmp / "vault" / sub
    t = time.perf_counter()
    done = records.adopt(root, actor="measure")
    adopt_s = time.perf_counter() - t
    files, nbytes = size(root)
    n_records = files - 1  # one file per record and the empty-store marker
    check_s = best(lambda r=root: records.reconcile(r))
    stub = next(p.name for p in read_vault(root).pages if p.status == "stub")
    with records.use(actor="measure"):
        t = time.perf_counter()
        set_status(stub, "draft", root=root)
        append_s = time.perf_counter() - t
    after = best(lambda r=root: records.reconcile(r))
    print(
        f"{sub}: {len(read_vault(root).pages)} pages, adopt {adopt_s:.2f} s "
        f"({len(done.recorded)} baselines), store {files} files {nbytes} bytes, "
        f"check {check_s * 1000:.0f} ms, set_status with record {append_s * 1000:.0f} ms, "
        f"check after {after * 1000:.0f} ms"
    )
    tot_files += size(root)[0]
    tot_bytes += size(root)[1]
    tot_records += n_records + 1
t = time.perf_counter()
subprocess.run(
    [
        sys.executable,
        "-m",
        "scat_tools.records",
        "check",
        "--vault",
        str(tmp / "vault" / "required"),
    ],
    check=False,
    capture_output=True,
)
cli = time.perf_counter() - t
print(
    f"three stores: {tot_files} files, {tot_bytes} bytes; `check` as a command (process start included): {cli:.2f} s"
)
shutil.rmtree(tmp)
```
