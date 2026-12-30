# ACE orders to the PM

Orders the ACE sends the PM by message are also written here, because messages can be lost in transit
(24 Dec: two messages queued and never arrived). The newest order is at the top. The decisions rows
hold the basis.

## 24 Dec 17:25: WP8-CI1-S, Linux CI in parallel shards (step-back)

No unit merged for two hours while seven passed review: the gate cycle is the bottleneck (about 1 h on
macOS plus 1 h 50 min single-job Linux). After gate48 merges, start **WP8-CI1-S** beside class 6:
- `ci.yml` runs the gate's shards as a job matrix, taking its selections from the same source as
  `gate-shards.sh` (one list, not two);
- one job for `check.sh`'s non-test checks;
- a coverage job: the union of the shards' collected ids equals the whole collection, and it fails on a
  planted missing shard.

Green means every job is green. Target about 30 min. No runner, secret or settings change. One fresh
reviewer. See WP8-decisions.

## 24 Dec 21:20: dev merged into every unit before review and before a gate

A unit merges `origin/dev` into its branch before its review starts, and again before it enters a gate.
Seams between units (gate46, gate49, gate51, and TQ1-U2c's ledger against FW-47 and FW-48 on dev) are
cheapest to find in the unit, not in the gate.

## 24 Dec 20:25: the superset rule for Linux proofs

A gate tree that contains another gate's tree proves that gate on Linux when its own run is green. If a
later gate (here gate51, on the new 31-minute matrix) is green on macOS and on its ci/ run before an
older gate's single-job run finishes, the older gates merge at once, in order, each stating "Linux
proof: ci/<later gate> run <id>, a superset tree (ACE)". Then the later gate merges. The older runs are
cancelled after the merges. A red that only an older tree holds needs no action, since the merged state
is the proven one.

## 24 Dec 17:35: fork with live threads goes into TQ1 class 1; gate-shards.sh takes a shard list

- `pool_support.map_in_workers` forks replacement workers while its threads run (Python 3.12 warns
  "fork() in a multi-threaded process"; 228 such warnings in the locality shard alone). A child can
  deadlock, so it is a random hang. Not a future-work row: it is the first class-1 unit, right after
  class 6. Use a forkserver or spawn context, or fork before any thread starts, with a test run under
  `-W error::DeprecationWarning` that sees no such warning.
- gate48's hand-run partial missed `BYOO_FULL=1` and `BYOO_TEST_WORKERS=2`, so it ran in quick mode and
  doesn't count. After gate48 merges, `gate-shards.sh` takes a shard list
  (`<tree> <label> [workers] [shard...]`) so partial re-runs go through the script's own environment.
- The PM pushes each briefs commit right away; a local commit in the shared checkout blocks the ACE.

## 24 Dec 17:15: gate48; superseded CI runs

- **gate48** is gate47 plus U7 round 3 (a docstring of 2 lines in `bounded.py`). On macOS, only the rest
  shard runs again; ci/gate48 runs in full.
- **The load-sensitive timing case** (`test_step_version_legitimate_inputs`, the say "hi" case) is re-run
  alone. If it passes, the verdict records it and it goes into TQ1 class 6, the first unit after the
  merge. If it fails alone, it comes to the ACE.
- **Standing rule:** the PM may cancel a superseded ci/ or dev run (`gh run cancel`) when it holds a
  newer gate's run in the queue. Otherwise it finishes.

## 24 Dec 17:00: the impure-red remedy is standing

When a red's only fault is a minority of non-assertion failures and the tests are unchanged between red
and green, the PM applies the e824e4f1 remedy and records the true split in the merge row: the red
stands, with no history rewrite and no ACE ruling. Reds that are mostly non-assertion, or whose tests
changed between red and green, come to the ACE. Applied first to B3a (32 on assertions, 2 on
StopIteration).

## 24 Dec 16:50: B3 split; B3c makes FaceShape fast; hub and reach to future work

- **B3a and B3b** accepted as the split: one fresh reviewer each, in parallel; the surface shard after
  gate47; then one gate.
- **B3c (new, after B3b):** FaceShape's check as a code rule in the glossary entry, with findings equal
  to the published shape's on B2's 15 synthetic graphs and on the 1,000-record graph. The published
  shape stays as the oracle in the test. The new clause of default 9: a whole judgement on the
  1,000-record graph takes under 10 s. Red first, timed in the same run. No locality lever.
- **Future-work rows with issues:** (a) the `kc:hasElement` hub; (b) GLO-FACE's reach 2 where 1 suffices.

## 24 Dec 16:30: CI runs queue per branch; superseded runs cancelled

- ci/gate47 sat **queued** behind about ten dev runs, all on records pushes and each about two hours
  long. The ACE cancelled the superseded runs: eight dev runs (not the newest) and ci/gate45, which was
  known red and superseded. ci/gate47 then started.
- **ci.yml:** add a concurrency group per branch, without cancelling the running one:
  `concurrency: {group: ci-${{ github.ref }}, cancel-in-progress: false}`. GitHub then keeps one running
  and one pending run per branch, and a newer push replaces the pending one. A merged head's run always
  finishes, and records pushes no longer pile up. Commit it to dev as a one-line deploy change, with
  the pre-push checks.

## 24 Dec 16:05: gate47; D7's pin derived; the surface shard before review

- **gate47:** U3, N round 4, B1 round 4, U7, and B2 after it merges B1 round 4.
- **D7's pin is derived, not literal:** take the expected set from the declared `byoo_surface.entries`
  entry points in the workspace. Assert that the Containerfile's sync line and the dockerignore
  keep-list cover exactly that set, so a later entry needs only its Containerfile line. The STOP
  condition on D7's decision text stands.
- **Rule:** a unit that touches `packages/byoo-surface` or adds an entry package runs the surface
  shard (s3 + s3b) once before review.

## 24 Dec 15:45: WP6b-2 B2: the red remedy; AD-1 fixed now

- **The red (2ec5801b):** the precedent remedy (e824e4f1). It stands, with no history rewrite. The merge
  row records "48 on assertions, 30 on missing stubs (KeyError 19, AttributeError 11); the message
  overstated it".
- **AD-1:** round 2 narrows the excuse to the exact findings it explains (focus node, path and shape),
  with a red-first test that an unexplained GLO-CLOSURE finding still fails the comparison. B2's files
  only, with a PM delta check. Then B2 goes into the gate with U7, and B3 merges B2's new head.

## 24 Dec 15:10: U7 round 2 names `_MARKER`'s limit; N's `_request` accepted

- **No future-work row.** U7 round 2 may touch `src/byoo` for this alone:
  - name `_MARKER`'s 18-digit limit as a constant in `bounded.py`, saying what it is derived from (if
    that does not check out, stop and report);
  - state the typed-integer text rules in `docs/records-store.md`;
  - write the pins from the named limits.
  No behaviour changes. Same reviewer as U7.
- **N's residual `_request` point:** option (a) accepted, as the reviewer argued.

## 24 Dec 15:00: N's bound (option a); class 6 next

- N round 2 corrects `TIME_BOUND`'s docstring to the measured slowest case and says the 5× derivation
  no longer holds. The self-check stays. This replaces the 13:45 "budget in N".
- TQ1 class 6 (`budgets.py`, every wall-clock bound calibrated in the same run) is the next tier-1
  unit after N merges.
- **N's review must show:** `judged=` never makes `Session.request` accept anything it refused before,
  whether the judged part is stale, forged, mutated between act and request, or an impostor
  container. If that cannot be shown, `judged=` stays off every trust boundary.

## 24 Dec 14:40: the lock and licence pre-approval covers every WP6b-2 entry package (B2 to B5)

Same terms as B1. A package that is already locked (rdflib, for example) may be a dependency at its
locked version. A package new to the lock, or a changed locked version, comes to the ACE.

## 24 Dec 14:20: WP6b-2 B1's lock and licence, approved in advance

- **`uv.lock`:** approved if its diff only adds the agentic-entry workspace member, with no new
  third-party package and no version change. If it adds or moves a third-party package, it comes to
  the ACE.
- **LICENSE and NOTICE in `packages/agentic-entry`:** approved, copied from the other entry packages
  (Apache-2.0, DSG).
- The writer may commit both. Record it in B1's merge row.

## 24 Dec 14:10: WP6b-2 starts now; WP6e U1 waits (option a)

- **WP6e U1:** hold it, option (a). It starts when WP6b-2 has landed the glossary entry and
  agentic-on-glossary.
- **WP6b-2 B1 starts now from dev,** without waiting for M3 (the WP6b-2-decisions row). Run it beside
  N and TQ1-U3, never two writers on one file. If M3's review changes WP6b-1, fix forward and rebase.
- **Class 4's `pyproject.toml` pythonpath** was already approved in the TQ1 sizing row.

## 24 Dec 13:45: merge gate44 now; WP8-CI1-W first

- **Merge gate44 into dev now** and push. Linux had 2 failures of 37,443, both the 45 s `TIME_BOUND`
  in `test_bounded_everywhere` (layer-call-data, list 55.2 s and dict 46.6 s); macOS was green. The
  basis is in the WP8-decisions row. Delete `ci/gate44`. Then merge WP6e Amendment 1 and run
  `tests/architecture`.
- **WP8-CI1-N (PM5's name for it; dev's own runs already fail the same two cases, at 56.5 s and 46.2 s), ahead of every other unit:** time the two cases on the Linux rig at gate44's parent and
  at its head. If gate44 slowed them, fix the cause, red first. Then make the bound a budget derived
  from a calibration measured in the same run (`tests/support/budgets.py`, TQ1 class 6), not a fixed
  number and not raised. Push it to `ci/gateNN` beside the macOS gate.
- WP6e U1 and TQ1 tier 1 may start beside W, on separate files.

## 24 Dec 13:25: TQ1 pruning: all four options (the chief engineer's choice)

Class 5 is released, re-cut with the pruning (the WP8-decisions row):
- **U5a:** F1, one impostor per site; the full set at the shared validator; per-site routing checks.
- **U5b:** F2, one combined hostile text per site; the full grid at the formatter in `byoo/shown.py`;
  routing checks.
- **U5c:** F3 and F7 catalogues.
- **U5d:** F5 down to 50 seeds and F6 down to 100 pairs.
- **U5e:** the map of producer to site, and the exact duplicates removed.

Every pruned family still kills its named mutant, and a bypass of the shared code at any one site
must fail a test. Each unit records the cases removed. Schedule them after tier 1, beside tier 2.

## 24 Dec 13:15: TQ1 refactor sized (the WP8-decisions row)

- **Tier 1, after gate44 merges:** classes 3, 4, 6, 1 (8 units). `tests/README.md`, the rule for new
  tests, lands with the first unit.
- **Tier 2:** classes 2, 2b, 7 (4 units).
- **Class 5:** held for the chief engineer's pruning choice.
- **Guards:** each unit shows its named mutant killed at the parent and at the head, and its collected
  ids unchanged.
- **Scheduling:** run these beside WP6e and WP6b-2, never two writers on one file.

## 24 Dec 12:40: use the CI wait: start TQ1's audit and WP6e's re-cut now

The machine is idle (load 1.4) while Linux CI runs on `ci/gate44` (until about 13:30). Two pieces
need neither the merge nor a gate:
- **TQ1's audit:** read-only, no edits, no test runs beyond collection. Spec: the 24 Dec row in
  `WP8-decisions.md`, with FW-38 included.
- **WP6e's scope amendment to plan C plus first users:** records only, by one scope agent. Unit cuts,
  with FW-20 as a unit, and the 8 relaxed criteria as future-work rows with issues and ranked rows in
  the same commit. Run `tests/architecture` before pushing.
Neither may touch `src/` or tests while gate44 is unmerged. Report the amendment to the ACE for
approval.

## 24 Dec 11:50: FW-38 goes into TQ1

FW-38 (no test pins the version text of a quoted member with an escaped quote; issue #20) is taken up
by TQ1's refactor units, not left in future work. TQ1 still starts after CI is green on dev.

## 24 Dec 11:25: Linux CI runs on the gate tree, in parallel

- Add `'ci/**'` to `push: branches:` in `.github/workflows/ci.yml` (one line, a tests-and-deploy change;
  commit it to dev now).
- From gate44 on: push the gate tree to `ci/gateNN` when the macOS gate starts. Merge into dev only
  when both the macOS gate and that branch's GitHub CI run are green. Delete the `ci/` branch after the
  merge. CI on dev's merged head stays the recorded pass.
- The rig is for reproducing a Linux failure, not a step before every gate.

## 24 Dec 10:35: g43 re-runs approved; unit WP8-CI1-M

- **s4-rest** re-run on gate43 with the corrected path list and its collection union: approved.
- **s3 surface** re-run whole on gate43 as a second real log: approved. g43 passes if s3 and s4 both
  end rc 0. List every log, the failed s3 included, in the verdict.
- **No FW-37.** WP8-CI1-M starts right after CI1 merges: find where about 900 MB goes for a
  one-million-character input in layer-call-data and layer-call-names. Fix it test-first if it is a
  product amplification, or move a harness cost out of the measured child. Then bound the peak from
  the input size, with a stated margin. Raising the 1 GiB limit by itself is not a fix.

## 24 Dec 10:00: WP6e plan chosen (OD1): C plus the first-user runs

The chief engineer chose "C + first users". The plan is SC-2.1, SC-3.1, SC-3.2, SC-3.3, SC-4.1, SC-5.1,
SC-F.1 heavy and light, two passes: 21 of 29 criteria, with FW-20 as its one product unit. R-14 is
amended (the WP6e-decisions row). PM: re-cut WP6e's scope and units to this plan, within the frozen-list
rule, and send the amendment to the ACE for approval. File the relaxed criteria (UC-6, UC-7, UC-19,
UC-21 to UC-23, UC-28, UC-29) as future-work rows, with GitHub issues and ranked rows, in the same
commit. Start once CI1 has landed; WP6b-2 still waits for M3.

## 24 Dec 09:50: TS-E1 into the CI1 gate

TS-E1 (head 867170ab) is accepted for the gate. It is not wired into `check.sh`, because
`tests/user_testing/test_ts_e1_study.py` already runs `--check`. The 740-line script stands: it is
analysis, not product. The options go to the chief engineer, and WP6e waits on his choice.

## 24 Dec 09:25: TS-E1 review focus

The reviewer of TS-E1 checks the study's judgement inputs against the record, not only that the
script reproduces them:
- **Hours to first use** (5.6 to 16.4) rest on one unit per agent-day, four at once, a 52-minute gate
  and no rework rounds. Check them against what happened: review rounds per unit, gate reds and
  re-gates, CI on Linux. If the times are optimistic, say by how much and whether it changes which
  options are on the Pareto set.
- **The block rate** comes from code reviews; no user-test pass has run. State it as a weakness.
- **"The drafted lean scope is dominated."** Check that finding by hand: SC-4.2 against F.h and F.l,
  and what dropping UC-5 (mission R-16) gives up.

## 24 Dec 08:40: TS-E1, the WP6e test-plan trade study (start now, beside CI1)

- **What:** a trade study of WP6e's test plan, so that the chief engineer chooses how R-14 is relaxed
  from known trade-offs (his direction, verbatim, in `WP6e-decisions.md`, 24 Dec rows).
- **Form:** a unit brief from the PM (no scope of its own). It is an analysis unit: one writer and one
  fresh reviewer. It runs no repository tests, so it does not contend with CI1.
- **Designs:** candidate test plans, as sets of WP6d's scenarios (plus `SC-F.1` per process kind)
  times the number of passes (1 to 3). Each design records the product work it pulls in (for
  example FW-9 for SC-1.2).
- **Metrics per design:** criteria covered (raw, of 29, and weighted by what the chief engineer's
  use needs, with the weights stated), agent-days and calendar, the expected blocking findings,
  product work pulled in, and time to his first use.
- **Method:** enumerate the designs; find the Pareto set; fit `tradespace` to learn which metrics
  trade and where the knees are; and check how sensitive the knees are to the weights.
- **Environment:** `uv run --with 'tradespace==0.3.0'` (PyPI, 0.3.0 = the tradespace repository's
  `main`). It is outside byoo's lock and is not a byoo dependency. Record the version in the
  study's header. Do not use the local clone of tradespace.
- **Lands in:** `docs/user-testing/studies/ts-e1/`: the design table, the scoring script with
  `--check` like the other studies, the Pareto chart, and three to five named options at the
  knees. Each option says exactly which criteria it relaxes, what each relaxation costs in use,
  and what meeting all 29 would take, product work included.
- **Inputs:** `docs/user-testing/criteria.md`, WP6d's scenarios and protocol,
  `WP6e-scope-of-work.md`, `future-work.md`.
- **Then:** the ACE takes the options to the chief engineer. WP6e's approval waits on his choice.

## 24 Dec 08:05: rulings P and T (CI1)

- **P:** approved. The MRO rule, only where the parent recorded `OSError`.
- **T:** approved, with no bare literal. The option is a named multiple of the product's shown
  bound, under a named per-argument limit in `tests/support/`.

## 24 Dec 07:50: TQ1 after CI is green

A read-only test-suite audit; its spec is the 24 Dec row in `WP8-decisions.md`. No edits. The ACE
sizes the refactor from it.

From Mission 3 on, orders are recorded in the decisions files.
