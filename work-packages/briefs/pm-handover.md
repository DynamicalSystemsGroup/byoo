# PM handover (as of 25 Dec 2026, about 01:12, dev db9181fe; the PM6 section at the end supersedes everything above where they differ)

Written by the PM session so that a fresh PM can take over. The ACE's re-entry file is `work-packages/driver-log.md`. Refresh this file whenever a thread changes.

## What the PM does

- Keeps 4 to 8 agents working on disjoint blast zones. Per unit: create the worktree (`git worktree add ../byoo-wt/<unit> -b <unit> <base>`), write a brief (the common brief for the package plus the unit's), dispatch an implementer (Agent tool, in the background), dispatch a fresh reviewer who runs the checks and the mutants, then gate and merge (see `gate.md`). The PM never fixes the work, and never contacts the chief engineer (the ACE does).
- Writes no contract text. Contract sentences, design sentences and decisions go to the ACE verbatim, and the ACE records them. The PM keeps `work-packages/board.md`. The ACE writes `*-decisions.md`, `driver-log.md` and `INDEX.md`.
- Sends the ACE an updated burn-down chart when scope is added or a package is accepted.

## Standing rules (briefs carry them; `wp6b-brief-common.txt`, `wp6f-brief-common.txt`, `wp8-brief-common.txt`)

- Commit order: failing tests first, as a separate earlier commit that collects and fails on assertions. A defect is fixed test first, never documented, never escalated. Reviewers flag "document instead of fix".
- Triage: a finding blocks if it is a raise, hang, state change, data loss or wrong result on legitimate input, a contract or code disagreement, or a release hazard. At the hosted surface (U13, U11b, U12's MCP, CLI and git store) every hostile-input finding blocks. Hostile-input edge cases in the core go to A6c.
- Small units (chief engineer's mandate, recorded at b09e166e): one concern, about 600 changed source lines or fewer, a review judges the unit's own diff, fix forward (a new-class finding becomes a new small unit), dependent slices merge in order.
- Probes become tests: a reviewer's reproducing probes are committed by the writer. A test with a `--full`-only part must be run whole under `BYOO_FULL=1` by its writer and its reviewer.
- Resource cap: 10 CPUs, load cap 25 (1-minute); check `uptime` before heavy steps; pytest `-n 2` at most (xdist may be missing: serial); at most two agent suite runs while a gate runs; mutants one at a time under the lock (`until mkdir $S/mutant.lock 2>/dev/null; do sleep 10; done` ... `rmdir $S/mutant.lock`, always released). The gate has priority and is never restarted.
- Kill rule: list PIDs, check each command line holds your own scratch path, kill only those by PID. Never `pkill`, never by name or process group. Confidentiality: nothing from `dsg-ant-private` is read, copied or cited by anyone ("none opened"). Nothing live (no account, deploy, spend, upload, tag, release). Docker runs (Colima). The chief engineer approved one local build of `deploy/compose.yaml` (decision row 18:45 in `WP6f-decisions.md`): when U11b is ready to gate, the PM's gate runs `docker compose --file deploy/compose.yaml build` once (rebuilds are fine for later gates; run it when load is low, it is heavy), then the D7 smoke test under `BYOO_FULL=1`. Loopback only, torn down by its script, no push, no registry, nothing exposed. Every other brief keeps "no containers" (agents never build or run images).
- No AI attribution anywhere. No work-package, unit or decision ids in source (element ids like PC-, RR-, DC- are allowed).

## Where things are

- Scratchpad `S` = `/private/tmp/claude-501/s/028331487638/scratchpad` (a reboot wipes it; the briefs are copied here under `work-packages/briefs/`, so recreate the scratch directories and adjust the paths in them). Gate logs `S/gateN-*.log`, reviewers' probes `S/rv-*/`, mutant lock `S/mutant.lock`.
- The PM's running notes: `/Users/z/Library/Application Support/Claude/side-session-notes/local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f/pm4-contract-notes.md`; the gate judge is `scripts/gate-ok.sh`.
- Worktrees: `/Users/z/Documents/GitHub/byoo-wt/<unit>`; `git worktree list` before ending any turn.
- Briefs: `work-packages/briefs/*.txt`; reviewer briefs (templates) in `work-packages/briefs/reviewers/`.

## Standing rules added since 22 Dec (all binding; the briefs carry them)

- **Gate** = `work-packages/briefs/gate.md` + `gate-shards.sh <tree> <label> [workers]` (`QUICK=1` = shards without `BYOO_FULL` and SCAT; default = full gate: fast stages, 4 root shards under `BYOO_FULL=1`, SCAT suite, SCAT lint, coverage check: the union of shard `--collect-only` ids equals the whole tree's). Build a scratch tree `S/gateN` (`git worktree add $S/gateN -b gateN <dev>`, `git merge --no-ff <unit>`), check `git status --porcelain` is empty (the script refuses otherwise: exit 2), it waits for load under HOLD=15 (exit 3 after 30 min). Verdict `S/<label>-verdict.txt` ends in `DONE`. Merge `--no-ff` into local `dev` only on OK, then push `dev`, remove worktrees and branches, update `board.md`. RE-GATE RULE: `git diff --name-only <gate base>..origin/dev` may list only records (`*-decisions.md`, `driver-log.md`, `board.md`, `INDEX.md`, `notes/**`, `MISSION*.md`, `*-scope-of-work.md`, `breakdown.md`, briefs); `docs/surface/**` needs a re-gate unless the ACE says otherwise; `docs/contracts/**` and `docs/registry/**` do not count as records. Units gated on different bases need one combined gate.
- **Sized gates (ACE):** a slice touching nothing under `src/`, `packages/scat-tools/`, `packages/*-entry/`, `baselines/`, `uv.lock` gates on the quick shards plus `tests/surface` under `BYOO_FULL=1`; a slice changing `src/` call sites or `uv.lock` takes the full gate; the last slice of a stack takes the full gate. PARTIAL RE-GATE (ACE approves each): a fix inside one test file after a failed gate keeps three real logs (the file under `BYOO_FULL=1`; SCAT; the fast check); never a hand-built log; merge message says "partial re-gate (ACE, <hash>)".
- **SCAT oracle:** must read 5759 passed / 26 skipped / 5785 total (baselines/scat-tools.md; moved by the ACE for bundle.py and README.md). No existing test is narrowed or loosened; count/data-source/expectation edits are the ACE's call (send old -> new). A surviving mutant gets a killing test. A test over about 20 s skips unless `BYOO_FULL == "1"`; no `pytest.skip` in a test body (use `skipif`).
- **Red commits** fail on ASSERTIONS only (never import error, TypeError, AttributeError). **STANDING RULE:** defects are fixed test first; never documented, parked or escalated. **TRIAGE:** a finding BLOCKS only on a raise/hang/state change/data loss/wrong result on LEGITIMATE input, a contract/code disagreement, a release hazard; at the hosted surface every hostile-input finding blocks; else a LISTED FOLLOW-UP (blocks the package's acceptance, not the slice); nits never block.
- **Hang/blow-up tests (ACE 23 Dec):** SUBPROCESS with `subprocess.run(..., timeout=10)`, never in-process or in a thread; size so unfixed code is stopped well under ~1 GB; RLIMIT is NOT enforced on macOS; a DAG is never repr'd. **Differential rule:** against an OLD exponential or tree-walking implementation, only inputs the old walk finishes in under a second.
- **While a full gate runs (ACE):** its locality shard uses WORKERS=2; reviewers run NO differential/locality/suite-sized file; writers single files only. **Load:** start more work only under load 15; 25 hard cap.
- **Memory watchdog:** `python3 work-packages/briefs/watchdog.py 2048 1` (nohup; ONE copy; running, pid 89394; log `S/watchdog.log`; a second guard, `gate-guard.py 2`, pid 3037, stops our own suite-sized pytest runs outside a gate tree while a gate runs): kills by PID any python whose command line holds `/Users/z/Documents/GitHub/byoo-wt/` or the scratchpad and whose RSS is over 2048 MB (SIGTERM then SIGKILL after 1 s; SIGKILL at once above 4096 MB); processes of a gate tree (`S/gate*`) have a limit of 4 GB (`GATE_MB`; the A15 test fix lowered it from 14 GB). Restart = kill the old PID by PID, start the new one.
- **Confidentiality (binding):** `/Users/z/Documents/GitHub/dsg-ant-private` is never read, copied, quoted or cited ("none opened"); ant-rdf and glossary-complex clones are READ-ONLY (no command inside); SCAT vaults/private review content: counts and ids only. **Nothing live:** no account, deploy, spend, upload, token, tag, release; no merge to `main`; push only `dev`. Colima: ONE local `deploy/compose.yaml` build approved at U11b's gate, then the D7 smoke under `BYOO_FULL=1`.
- `pyproject.toml`, `uv.lock`, dependencies, LICENSE/NOTICE: the ACE's (show the diff first). RECORD-PUSH RULE: attribution scan before every record push (`git ls-files | while read f ...grep -IniE "generated (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)"`, skipping the three WP0 files); write "produced by", never "generated by/with". `main` tree is SHARED with the ACE: `git pull --no-rebase origin dev` before pushing. macOS: python or `sed -i.bak`. Before ending a turn: `git worktree list`. zsh: `kill ${=pids}`. Memory notes: burn-down chart when scope is added or a WP accepted; unused process states are a success; after a milestone merges to main, merge main back into dev; step-back every ~2 h.
- **Mutant slots:** `S/mutant.lock`, `S/mutant.lock2` (second only under load 15), PM slot `S/mutant.lock.pm`; one per hold, 300 s limit (`perl -e 'alarm 300; exec @ARGV'`); `rmdir` only after your own `mkdir` succeeded.

## State at 23 Dec 21:40 (dev = e4007801, pushed; M3 is PR #15 from milestone/m3 at 1e8bde1d, OPEN: the chief engineer merges it)

- **Done, merged and gated.** WP6b-1 (base, contracts, studies, A-series), WP6f (the surface: SCAT and ANT served by name, U25 disposable deployment) and WP8's units. The final gate **G39** (sharded `--full`, every shard rc 0, SCAT 5759 / 26 / 5785 = baseline) is `work-packages/evidence/g39-verdict.txt`; G38 and G38b are beside it. The two acceptance reviews are the deliverable: `WP6b-1-review.md`, `WP6f-review.md`, with the ACE's dispositions (`WP6f-decisions.md` 20:09, `WP6b-1-decisions.md` 20:14). Acceptance is the chief engineer's, by merging M3.
- **WP7 first parts merged, G40 (quick gate, ACE-accepted for docs, tests and one `check.sh` step; dev f985ec9c) and U3c (dev e4007801, no gate: docs and tests only, my checks: `tests/guide` and the unique-basename test, ruff, vocabulary, contracts).** U2 trace (`docs/architecture/check.py`, `trace.md`, one step in `scripts/check.sh`), U3(a) `work-packages/D-8-close.md`, U3(b)+(c) `docs/guide/author.md` (settings explained at first use, one shell with `PYTHONPATH=.`, `Finding` and `TierDecl` by keyword), U4 `docs/recommended-future-work.md` (66 ranked rows, with a Pending section that turns the closing test red once `WP6b-2-review.md` or `WP6e-review.md` exists).
- **Approved by the ACE 20:58:** `WP6b-2-scope-of-work.md` (units B1 agentic entry, B2 glossary schema, B3 glossary in use, B4 registry/pairing/matrix, B5 finish line + records + `docs/guide/agentic.md`; split B5a/B5b only if over ~600 lines; finish line: `uv run pytest tests/use_path -q` reproduces `docs/agentic/use-path.md` byte for byte) and `WP7-scope-of-work.md` (finish line: `docs/architecture/check.py` exit 0 and `scripts/check.sh --full` exit 0, then the chief engineer reads the cold-read record and D-13's top). **Not approved:** `WP6e-scope-of-work.md`, waiting on OD1 (is the cut a change to the mission) to the chief engineer.
- **What each remaining unit waits on:**
  - **WP6b-2 (B1..B5):** starts when M3 #15 merges. The PM writes the unit briefs (from `wp7-brief-common.txt` / `wp6b-brief-common.txt`'s rules, trimmed to the scope's requirements), runs one writer per unit and one fresh reviewer, and gates. After the merge, close the loop first (below).
  - **WP7-U1 (pairings account):** waits on WP6b-2 accepted and merged. **U2 finish** (remove `PENDING` in `check.py`, extend the id source to read `pairings.md`, refresh the SP-1/SP-2/IF-3/CPL-1/CPL-7 rows): after U1. **U5 (cold read):** after U1 and U2.
  - **WP7-U4 closing** (rank the WP6b-2 and WP6e review observations, delete the two pending lines): after WP6e. **U3's remaining part** (the studies' stale `Decision: pending` headers; note `check_studies.py` requires that exact line, so the checker changes with them; and the `docs/release/readiness.md` refresh to the final head): after WP6e and WP8's W-E.
  - **WP6e:** OD1 first; do not start it. It needs WP6b-2's agentic-on-glossary pairing.
- **Not on dev, by design:** the parked work on `feature/` branches (FW-1 to FW-17, `work-packages/future-work.md`; FW-18..33 are the new lean-scope deferrals, ranked in `docs/recommended-future-work.md`); never delete a `feature/` branch. Unmerged local branches kept: `gate37`, `WP6b-A14f`, `WP6b-A14f1`, `WP6b-A14f2`, `WP6b-A6c-2-wip`, `WP6b-A6c-2a`.
- **After M3 merges, close the loop:** merge `main` into `dev` (a merge with no file changes); `git rev-list --count origin/dev..origin/main` is 0; `git diff origin/main origin/dev -- . ':!work-packages'` holds only what dev added since; push `dev`.
- **Sizing rule (chief engineer, via the ACE):** "get to 0 outstanding... no overbuilt crap... a package I can just use." Lean units sized to what use needs; a new unit only for a gate red or a block against a requirement; observations go to future work; one fresh reviewer per round; no hardening beyond the R-items.
- **Open items of mine to hand on:** the burn-down chart is owed on each acceptance or scope change (last sent at the lean-scope approval; resend when WP6b-2 starts); `board.md` has a state section per stretch, add one when WP6b-2 starts; the PM's running notes (`pm4-contract-notes.md` in the notes folder) hold the ACE's rulings in order.
- **No units are open and no agents of mine are running.** `git worktree list` shows only the main checkout; no `byoo-surface` containers or volumes.

### The gate procedure (as run for G38 to G40; repeat it)
- **Script (since gate51b):** the gated tree's own `scripts/gate-shards.sh <tree> <label> [workers] [shard...]`, its shards from `scripts/shards.py` (see `gate.md`, the lock and guard paragraph). Start it from a COPY (`cp <tree>/scripts/gate-shards.sh $S/gate-shards-<label>.sh; bash ...`): bash reads a script as it runs. Verdict `S/<label>-verdict.txt` ends with `DONE`; judge by rc of every shard, the SCAT counts equal to the baseline, and the empty `<label>-coverage.diff`.
- **Tree:** `git worktree add ../byoo-wt/gate-trees/gateN -b gateN dev`, `git merge --no-ff <unit>`, `git status --porcelain` empty (the script refuses otherwise: exit 2). It waits for load under 15 (exit 3 after 30 minutes). Nothing else of the PM's runs while a gate runs.
- **Full gate** (default): fast stages, locality, domain, surface, bounded, rest under `BYOO_FULL=1`, SCAT suite, SCAT lint, coverage check. Takes it for any slice that changes `src/` call sites, `packages/*-entry/`, `packages/scat-tools/`, `baselines/` or `uv.lock`, and for the last slice of a stack.
- **Quick gate** (`QUICK=1`): the same shards without `BYOO_FULL`, SCAT suite or SCAT lint, plus the coverage check. The ACE accepts it for docs, tests and a check-script step only (G40). A slice that touches nothing under the paths above gates on quick plus `tests/surface` under `BYOO_FULL=1`.
- **Partial re-gate** (the ACE approves each one): only after a failed gate, only for a fix inside one test file; three real logs (the file under `BYOO_FULL=1`; SCAT; the fast check), never a hand-built log; the merge message says "partial re-gate (ACE, <hash>)". Any source change means a full re-gate.
- **Re-gate rule:** `git diff --name-only <gate base>..origin/dev` may list only records; `docs/surface/**` needs a re-gate unless the ACE says otherwise; `docs/contracts/**` and `docs/registry/**` are not records. Units gated on different bases need one combined gate.
- **After a pass:** merge the gate branch `--no-ff` into `dev`; `git diff --stat HEAD <gate> -- . ':!work-packages'` is empty; attribution scan (`git ls-files | while read f; do [ -f "$f" ] || continue; case "$f" in work-packages/WP0-*) continue;; esac; grep -IqiE "generated (by|with).*(claude|anthropic|chatgpt|openai|copilot|gemini|an? ai\b)" -- "$f" && echo "FILE $f"; done`); `git pull -q --no-rebase origin dev`; push `dev`; `git worktree remove --force <literal path>` for the gate and unit trees; delete the merged branches; `docker ps` and `docker volume ls` show nothing of `byoo-surface`. The safety check refuses `rm -rf` with a variable target: use literal absolute paths or `git worktree remove`.
- **The revert-of-merge trap:** after `git revert -m 1 <merge>`, merging the same branch again brings in nothing (git sees its commits as already merged), so a unit can look merged and be absent. To bring it back, revert the revert, never re-merge the branch. After any revert on `dev`, check that the unit's files are present before the next gate.
- **Records first:** attribution scan before every record push (briefs, handover, board, notes); write "produced by", never the pattern's own words.

### Incidents not to repeat
- A brief that quotes the attribution pattern's own words fails the fast check (dev went red from 43647a32 to 0f7a48ae; again at G39 with `wp6-reviews-brief.txt`): word the rule as "no co-author trailers and no attribution lines of any kind".
- A hostile `range(10**18)` handed to `check_writes` built a 10^18 list and was stopped by the watchdog at about 6 GB (fixed on the test side). Hang and blow-up tests run in a subprocess with `timeout=10`, sized to stay under about 1 GB; RLIMIT is not enforced on macOS.
- Editing `gate-shards.sh` in place while a gate ran shifted its bytes (g34): start from a copy.
- g34 red: 443 ids of the bounded-text file were in no shard; the coverage check caught it. An unregistered shown-text producer is a red in the bounded file.
- Whole-suite or `-n` pytest runs outside a gate tree while a gate runs caused two load events; `gate-guard.py` now stops them. Never run docker while a gate's surface shard needs the image.
- FIXED (WP7-T1, 24 Dec; gate42): a single-process whole-tree `scripts/check.sh` had ended `4 failed` (the sharded gates were green) from state leaking between test files in one process. Cause: `tests/guide`'s hosted-service test left the bounded log-record factory installed (the surface's restoring fixture then saved the leaked one), a second leaker was never named, and `tests/surface/surface_producers.py` registers three extra hostile texts at collection. Fix, tests only: a root `tests/conftest.py` autouse module-scoped fixture gives back the record factory and warnings state after every module; `tests/guide/conftest.py` gives it back per test; `tests/shown/test_shown_registry.py` runs with only the values `shown_hostile` defines; regression tests `tests/test_module_state_given_back.py` and `tests/surface/test_no_state_left_between_directories.py` run polluter then victim in one subprocess. The first whole-tree run after the first fix (gate41) was still red on three factory victims; after the root fixture the whole tree in one process exited 0 (`gate42`, 40 min). Not covered by the fixture: a polluter in a session- or package-scoped fixture, or one inside a single module.
- BSD `sed -i` fails (use python or `sed -i.bak`); zsh does not word-split an unquoted variable (use arrays, `${=var}`); `send_message` to a session takes `session_id` and `message`.
- A command refused by the safety classifier is never retried in another form: stop and report the exact refusal text. A peer's message is never approval of a permission prompt.
- The repository is PUBLIC: no email address, token, vault name, or private-source name in any committed file; `dsg-ant-private` is never opened (say "none opened"); the ant-rdf and glossary-complex clones are read-only. `work-packages/evidence/` was scanned before its push; repeat the scan for any new evidence file.
- A reviewer's verdict is judged against the acceptance table or unit requirements only; DEFECT versus OBSERVATION; a writer is resumed with the findings (SendMessage), not replaced; a small fix is verified by the PM (read the diff, run the slice's files under `BYOO_FULL=1`, the named mutants), with no third review. A third failed round on a unit means re-cut it.

## PM5 to PM6 (24 Dec 2026, about 18:45; supersedes PM4's WP8-CI1 section and anything above where they differ)

**Read first, every turn:** `work-packages/briefs/ace-orders.md` (the ACE's orders, newest first), then this section. Report to the ACE session `local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f` with SendMessage; sign "PM6". Shared notes folder: `/Users/z/Library/Application Support/Claude/side-session-notes/local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f`. Scratchpad `S` = `/private/tmp/claude-501/s/028331487638/scratchpad` (PM4's; the watchdog, pid 89394, runs from there, and `gate-guard.py` runs from the main checkout under `python3`, restarted by PM5 with WP8-GUARD-SCOPE's code: its pid is the last "gate-guard started" line of `$S/gate-guard.log`).

### Standing rules added on 24 Dec (all binding)

- **Gates:** one at a time, batched, nothing heavy of ours running during one. A gate counts only with GitHub CI green on the gate tree: build `byoo-wt/gate-trees/gateNN` from `origin/dev` plus the unit branches, push it to `ci/gateNN` when the macOS gate starts (ci.yml runs on `dev` and `ci/**`), merge into dev only when both are green, then delete the `ci/` branch and write the merge rows into the merge commit's body (see 5dc1b1a0 for the form). The quick or partial gate only for tests-, docs- or scripts-only changes. Watch for the revert-of-merge trap.
- **A gate may start before the previous one merges** (ACE, gate49): build it on the previous gate's head; if that one goes red, rebuild after the fix.
- **CI runs:** cancel a superseded `ci/` or dev run (`gh run cancel`) only when it holds a newer gate's run in the queue; otherwise let it finish. While dev's CI on a merged head runs (about 1 h 50 min, until CI1-S lands), push records to dev only when you must, batched: each push queues another run.
- **Small units:** under about 600 source lines, test first, the red shown on the parent and failing on assertions. The unit list is frozen: a unit is added only for a gate red or a block against the scope's R-items (or by the ACE's order); every other finding goes to `work-packages/future-work.md` plus `docs/recommended-future-work.md` plus a GitHub issue, in the next records batch.
- **Review:** one fresh reviewer per unit, then the PM's delta check of each fix round (diff, red's failure types, tests unchanged red to green, R-2 over `src/byoo`, `packages/scat-tools`, `packages/byoo-surface`).
- **Standing red rule (ACE):** when a red's only fault is a minority of non-assertion failures and the tests are unchanged at green, apply the e824e4f1 remedy yourself: the red stands, no history rewrite, the merge row records it. Bring the ACE only reds that are mostly non-assertion, or where tests changed between red and green.
- **Pins:** a test never reads its expected value from the code under test; pins are written from the ruling, contract or guide (refusal kinds from `docs/guide/user.md`'s table).
- **Text in `src/byoo`** gives reasons, never process roles or records: the vocabulary scan flags agentic words (for example the ACE's own name). A brief must not quote role words into a source docstring (gate47's red).
- **Entry and surface units:** run `tests/surface/test_vocabulary.py` and `tests/surface/test_deploy.py`. Any unit touching `packages/byoo-surface` or adding an entry package runs the surface shard once before review, never during a gate: `BYOO_FULL=1 BYOO_TEST_WORKERS=2 BYOO_GUARD_ALLOW=1 uv run --frozen --all-packages pytest -q -p no:cacheprovider tests/surface tests/test_bounded_everywhere.py` (about 40 min).
- **Hand-run shards** use the gate script's environment (`BYOO_FULL=1`, `BYOO_TEST_WORKERS=2`); a quick-mode run is void (PM5's first g48 partial was).
- **Pre-push for every records commit:** `uv run --frozen ruff format --check . && uv run --frozen pytest tests/architecture -q` (ruff checks python blocks in `.md` files too), the attribution scan, then `git pull --no-rebase origin dev`. Push each briefs commit at once: a local commit in the shared checkout blocks the ACE.
- **Read-only repositories** (glossary-complex, scat-tools upstream, ant-rdf, the private vaults): read by file reads or `git --git-dir=<clone>/.git show <rev>:<path>` only. Never `git status`, `git -C`, or any command with the clone as working directory (`git status` rewrites the index; PM5 did this once at 14:51). `scripts/check-refs.sh` did the same until unit CI1-W. Never run kcg. `dsg-ant-private` is never opened ("none opened").
- **Permission denials:** a denied action is never retried in another form; report it to the ACE verbatim.
- **Load:** hold at 20, cap 25; writers and reviewers single files under 18 while a gate runs. Kill only by PID after checking the command line.
- **Pre-approval, WP6b-2 B1 to B5:** a writer may commit `uv.lock` and LICENSE/NOTICE when the lock diff adds only that workspace member, no third-party package is added and no locked version moves, and LICENSE/NOTICE are copied from ant-entry. Otherwise `pyproject.toml`, `uv.lock` and LICENSE/NOTICE are the ACE's.
- **`main`:** only the chief engineer merges to it. Push only `dev` and `ci/gateNN` (the CI1-S writer had `ci/wp8-ci1-s`). Nothing live.
- **Converge to done:** nothing beyond each scope's R-items.

### Closed by PM5 (24 Dec, about 22:00)

Live units and their next steps are PM6's, in `board.md` and PM6's own notes; the table that stood here is superseded. Merged into dev since this section was written: gate49 (WP6b2-B3; 244e692d), gate50 (TQ1-U6a, WP6b2-B4, WP8-CI1-V, WP8-CI1-W; 8eadeab2, Linux proof ci/gate51b under the superset rule), gate51b (PM6: WP6b2-B4b, WP6b2-B5, WP8-CI1-S, G51-fix; d8258828), WP8-GUARD-SCOPE (the guard's scope; this push). The worktrees of every merged unit are removed (branches kept), and merged review trees in `$S` are deleted.

Rules added after 18:45 (binding):

- **Reviewer briefs** say: "never run any gate script, old or new, outside a temporary copy whose lock and image tags are your own" (ACE 19:10, after the 18:45 incident), and never run `gate-guard.py` with any argument (it has no dry mode).
- **A unit that edits a module a child process imports** lists those children in its brief and runs them (ACE 19:45, gate50's red).
- **A test file that fans out to processes** registers itself in `tests/domain/test_worker_cap.py`, and its brief names that test (gate49's red).
- **A new test folder or top-level test file** is named in `scripts/shards.py`, or the coverage check fails (gate51's red).
- **Superset rule** (ACE 20:25): when a later gate's tree contains an earlier gate's head and is green on macOS and on its `ci/` run first, the earlier gate merges on that proof ("Linux proof: ci/gateNN run <id>, a superset tree"), in order; a later red in the older run is that tree's alone and needs no action; cancel the older runs after the merges.
- **After TQ1-U4 lands**, every gate verdict records "fork-with-threads warnings: <n>" (expected 0; grep the shard logs for "multi-threaded").

### Lessons of 24 Dec

- Entry units broke the surface's vocabulary and deploy tests twice (gate46): every entry brief now names those two tests and the surface shard.
- A brief that quoted the ACE's words put a role word in a `src/byoo` docstring (gate47 red).
- A writer's test ran the real gate script under its real name, and the old guard took it for a gate and SIGTERMed a surface shard (17:33): CI1-S replaces the name match with a PID lock.
- A records push during a long CI run queues behind it: batch.
- A security question is settled by a probe, not a reading (the person-bound probe on gate48: none lands; it also found the signoff defect, unit CI1-V).
- 18:45: a reviewer ran the old gate script to try a dry run it did not have; it started a real gate, spiked the load to 48 and rebuilt the D7 image from the wrong tree (gate49b re-ran D7 on a rebuilt image). Hence the reviewer rule above.
- gate50: a test module that a server child imports as its token hook gained a top-level `from support import ...`; the child has only `tests/surface` on its path, so 7 surface tests failed. Hence the child-process rule.
- gate51: units that each added a test folder met a new shard list that did not name them; the coverage check caught it.
- A security review after gate50 found that a sign-off coupling compared a field with `==`, so a one-element list slipped past it while the graph read it as set (unit B4c). A probe settled it in a minute.
- The guard runs under the machine's python3 (3.9), the tests under 3.12: a 3.10 feature passed the tests and would have crashed the guard. Replaying the guard's own log under its interpreter caught it.

## Mutant slots (ACE, 22 Dec evening)
Two shared slots, `S/mutant.lock` and `S/mutant.lock2` (take whichever `mkdir` succeeds, release only what you took; the second only while the 1-minute load is under 15), one mutant per hold with a 300 s limit (macOS has no `timeout`: use `perl -e 'alarm 300; exec @ARGV' ...`). The PM has a third slot of its own, `S/mutant.lock.pm`, used only by the PM for the mutants that decide a merge (the delta checks of fix rounds), under the same discipline: one per hold, time-limited, load under 15, released after each. A lock that has existed for a long time is not stale by that fact: find the owner (`ps`, cwd of the process) and ask it; nobody but the holder removes it.


## PM6 to PM7 (25 Dec 2026, about 01:12, dev db9181fe; supersedes the PM5 section and everything above where they differ)

**Read first, every turn:** this section, then `work-packages/board.md`'s last "State at" section, then the shared notes `pm6-notes.md` (newest at the bottom) in `/Users/z/Library/Application Support/Claude/side-session-notes/local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f`. Report to the ACE session `local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f` by SendMessage; sign "PM7". Briefs that bind every writer and reviewer: `work-packages/briefs/BRIEF-TEMPLATE.txt` and the package's `*-common.txt`.

### What PM6 holds and hands over

- **TQ1** (tests: quality pass): the units still open, by class. Class 1: U4b (writing; first after gate53), then U1c, U1d, U1e. Class 5: U5a1 to U5a4, U5c, U5d (in gate54); U5b1 (fix round 2: routing checks that bite), then U5b2, U5b3, U5b4 (writing, routing checks in the tagged form), then U5b5 (the busy files, after gate54); U5e (the duplicates map; the ACE reads it). Follow-ons after gate54: test_named_scaling (F5), test_records_port_content (U5c's catalogue).
- **WP6e** (the user test): U2k1, U2k2 (gate54); U2k3a (passed), U2k3b (in review); then U2f, U2g, U2r. Their briefs must carry: leftover agent processes recorded and stopped by pid as a harness finding (ACE 25 Dec); the void rule (a run whose log shows a fetch of byoo's source or records is void, re-run with a fresh agent), a fresh empty home per agent user, harness findings kept apart from byoo's findings (a failure traced to the sandbox; retry the step outside that cause), pipes only for the agent's output, and the client brings its own interpreter or uses the shim, with its tools using `$TMPDIR`. The harness stops a run with TERM, never INT (ACE, Fri 25 Dec 02:45: an interrupt ignored at entry stays ignored in the sandbox script).
- **Live at hand-over** (heads in the board's last section and pm6-notes): gate54 running (macOS g54 took the lock at 01:09, `$S/g54-verdict.txt`; ci/gate54 run 51734531516); its merge message is not yet written (form: 735594b7; rows from pm6-notes). gate55 lineup: WP6e-U2k3a+b (c635eed0; its merge row says whether the python3 shim test RAN or skipped on the macOS gate), DEF-TYPEEQ (c030ef11, reviewed PASS; its s3 runs in the gate), DEF-WHY and U4b and U5b4 if their reviews pass. Reviews running: U5b4, U4b, DEF-WHY. Fix round: U5b1 (routing checks; then tell U5b2 to U5b4 the spy's API). Writers: U5b2, U5b3, U5e map.
- **Defects:** DEF-FINISH (gate54), DEF-WHY (surface shard g902 done, vocabulary fix 70b96f96, in review; at merge a row in `WP6b-2-decisions.md`: "DEF-WHY: process records gain `entry` (additive; ACE ruling 25 Dec 00:20)"), then the follow-on that moves the finish line to pair by `entry`. DEF-TYPEEQ (reviewed PASS at c030ef11; gate55).
- **WP7:** blocked on WP6e and WP8.
- **Gates:** 54 onward. gate54 lineup on the board.

### Rulings of 25 Dec (binding; recorded in the briefs named)

- **Prune (WP8-decisions, Thu 24 Dec 12:56):** F1 to one impostor per site; F2 to one combined hostile text per site, full sets at the shared validator and at the formatter; F5 to 50 seeds; F6 has no random pairs (left whole); F3/F2 exact duplicates removed. Accepted cases are never pruned. Each pruned function is checked against the code's own branches, not the map. LATER CHECKS: for each pruned site, list every later check the removed cases reached, plant one bypass per check; each must still fail a test at the head; reviewers re-plant independently (`tq1-brief-u5b.txt` and siblings).
- **Routing checks** (U5b1's review): "the formatter was called during the call" does not bite (a kinds check or a join calls it first). The spy tags what the formatter returns and the check asserts the tag in the site's echo place. Every pruned site plants a bypass that must fail.
- **Sandbox** (`wp6e-brief-u2k3-recut.txt`): the threat is the agent inside, curious and cooperative; the caller is our harness. Reads denied by default except the working folder, a fresh home, system libraries and tools (including `/Library/Developer/CommandLineTools`, the `/Library` and `/Library/Developer` entries and `/var/db/xcode_select_link`), and the client. Writes denied outside the two folders. Network open. No folder taken from the caller. The home comes from the account. A fixed temp parent. A trap on INT, TERM, HUP. Output off pytest's `-vv`. Review lists are frozen; a finding outside goes to the ACE.
- **R4 over convenience:** an approved requirement wins over a convenience ruling (forms.py keeps an inline identity check, plus an agreement test against `kind_among`).
- **DEF-WHY (a):** process records in the "why" answer gain `entry`, additive.
- **Read-only clones** (24 Dec): by file reads or `git --git-dir=<clone>/.git show/rev-parse/log` only; never `git status`, `git diff`, `git -C`, or the clone as working directory.

### Gate procedure as run for gate52 and gate53

1. Tree `byoo-wt/gate-trees/gateNN` (the guard knows a gate tree only by that name: `gate` plus digits; PM6's `gDT` was stopped by it), from `origin/dev` plus each unit, dev merged into each unit first. `uv sync --frozen --all-packages`.
2. Push to `ci/gateNN`. Copy `<tree>/scripts/gate-shards.sh` to `$S/gate-shards-gNN.sh` and run `bash $S/gate-shards-gNN.sh <tree> gNN 2` from your own scratchpad in the background; it refuses while `$S/gate.lock` names a live gate. A partial run names shards: `fast s1-locality s2-domain s3-surface s3b-bounded s4-rest scat scat-lint coverage`. Logs `$S/gNN-<shard>.log`, verdict `$S/gNN-verdict.txt` (ends in DONE).
3. Merge into dev with `--no-ff -F msgfile` only when macOS and CI are both green; the merge rows go in the body (735594b7 is the latest form). Then delete `ci/gateNN`, remove the worktrees and branches, update the board, report to the ACE.
4. A red that is a seam between units: fix it on the unit, ask the ACE for a partial re-gate of the failing shard, and push the tree with the fix to `ci/gateNNb`. CI's s2 now takes 36 to 55 min.

### Lessons of 25 Dec

- A test fix can hide a product defect: DEF-FINISH's reviewer was asked whether a reader of the answer could do what the test does without the source, and found DEF-WHY.
- A third failed round means a re-cut, and the re-cut needs a frozen list and a threat model from the ACE at once, or it does not converge.
- Writers report surprises worth a brief line (U2k3a: plain `mktemp` and the python3 shim fail inside; U2k3b: `cat` cannot write to a caller-opened file). Put them in the next brief.
- Sizes named in one unit collide with prunes in another: merge dev into prune units early; resolve by keeping dev's value where the case depends on it.

**State at hand-off (25 Dec, 01:57, dev 0b4d1309; PM6).** NOTHING IS RUNNING: no agent, no gate (no gate.lock), no background job of PM6's. gate54 merged at 7e8ceba1; the board's last section (0b4d1309) has the heads.
- **Ready for gate55:** WP6e-U2k3a+b (c635eed0), DEF-TYPEEQ (c030ef11), DEF-WHY (70b96f96), TQ1-U5b1 (41733b1f). Build `byoo-wt/gate-trees/gate55` from origin/dev, merge dev into each unit first, push ci/gate55 at once (the ACE: Linux runs alongside macOS).
- **Fix rounds to send:**
  - TQ1-U4b (83c42742): the D7 kit probe, test_deploy.py:1425, keeps its own environment with tests/surface only, as :1708 does (G1); plus the clean-up the review listed. Both are in pm6-notes at "U4b review FAIL".
  - TQ1-U5b4 (e9890912): the CLI routing check reads json.loads(out) and asserts the tag; --store gets a kept text that is not a run of one letter. Also swap to U5b1's spy: TAG, formatter_spy, bypassed, shown_through_formatter.
- **Reviews to staff:** TQ1-U5b2 (bf237243), TQ1-U5b3a (7bc149a9), TQ1-U5b3b (f2329235). Each swaps its local stand-in spy for U5b1's once U5b1 lands, and the routing check is judged per part.
- **Writers to staff:** TQ1-U5f (worktree cut at 7e8ceba1; brief 09f8189f). After the units they wait on land: the DEF-FINISH follow-on (after DEF-WHY), U5a1's _CHILD lines (after U4b), U1c to U1e (after U4b), U5b5 and the busy-file follow-ons, then WP6e U2f, U2g and U2r.
- **For the ACE:** mutant.lock2 was overwritten at 01:19 while a writer held it; restate noclobber in the next briefs.

**State at hand-off, updated (25 Dec, 02:08, dev 5b31c6d3; PM6 resumed on the ACE's word until PM7 confirms).** This supersedes the line above. IN FLIGHT (re-read branches and scratch folders to take over):
- **gate55:** tree `byoo-wt/gate-trees/gate55`, branch gate55 at 0d9ad35c = origin/dev plus WP6e-U2k3b (8454ce95, which carries U2k3a), DEF-TYPEEQ (ad0032fb: PM merge of dev, hostile catalogue entries from both sides kept), DEF-WHY (d86cbfb4), TQ1-U5b (c10ecc9d, U5b1).
  - macOS: run g55 from PM6's scratchpad; logs at `$S/g55-*.log`, verdict at `$S/g55-verdict.txt` (ends DONE).
  - Linux: ci/gate55 pushed.
  - Merge when both are green, in the form of 7e8ceba1. Rows to carry: whether the python3 shim test ran on macOS (g55-s4 or g55-fast log, test_sandbox), DEF-TYPEEQ's kinds.py mutant failing 2, the WP6b-2-decisions row for DEF-WHY.
- **Fix rounds out to writers:**
  - TQ1-U4b (branch TQ1-U4b): the D7 probe environment and the clean-up list;
  - TQ1-U5b4 (branch TQ1-U5b4): the CLI routing check reads json.loads(out) and asserts the tag; switch to U5b1's spy, merging c10ecc9d first.
  - The PM delta-checks each fix round, then gate56.
- **Reviews out** (brief work-packages/briefs/reviewers/rv-tq1-u5b-n-brief.txt):
  - TQ1-U5b2: head f553b26d (bf237243 + dev);
  - TQ1-U5b3a: head 6fc4b626 (7bc149a9 + dev);
  - TQ1-U5b3b: head 08f9e18b (f2329235 + U5b3a; PM resolved test_scope_probes' import line as `combined, impostor`).
  - After they pass, each still swaps its local stand-in spy for U5b1's (a short fix round).
- **Writer out:** TQ1-U5f, worktree byoo-wt/TQ1-U5f, scratch `$S/TQ1-U5f/`.
- **02:19 update:** TQ1-U4b round 2 at dbef26ba passed the PM's delta check (the kits probe has its own environment; the reviewer's mutant fails; the clean-up covers U5a1's _CHILD lines too, so that follow-on is closed). It is ready for gate56.
- **02:21 update:** TQ1-U5b3a's review FAILed on routing. The usage-error check at command.py:437 misses a repr write, and double-escaped traces pass. Fix round 2 is out to its writer, in byoo-wt/TQ1-U5b3a: the swap to U5b1's spy (merging c10ecc9d), per part with `cause` included, and the two plants as red. TQ1-U5b3b's review is still running.
- **02:41 update:** TQ1-U5b4 round 2 at 628824c7 passed the PM's delta check (the CLI routing check reads decoded JSON; U5b1's spy is in). It is ready for gate56, with TQ1-U4b (dbef26ba).
- **02:44 update:**
  - **gate55 macOS:** red in s4, 1 test: test_sandbox signal_stops[interrupt-to-the-group]. The gate's shards inherit SIGINT ignored, and bash cannot trap a signal ignored at entry. The other shards are green, and ci/gate55 is still running. The ACE is asked: fix in the script (default) or in the test, then gate55b re-running fast, s4 and coverage. The evidence is in pm6-notes.
  - **TQ1-U5b3a:** round 2 at a1dc0a0e passed the delta check; it goes to gate56.
  - **TQ1-U5b3b:** the review FAILed on a double-escaped trace. Round 2 is out: merge a1dc0a0e, swap to the spy, extend `bypassed` to the double-escaped head.
  - **TQ1-U5b2:** the review is still running.
- **02:48 update:** gate55b (`byoo-wt/gate-trees/gate55b`, cb102286) is gate55 plus the sandbox fix of the ACE's ruling (b), delta-checked. A partial re-gate is running on macOS, as g55b: fast, s4-rest and coverage; the other shards are carried from g55, all green. ci/gate55b is pushed and runs the full matrix. Merge row: "partial re-gate (ACE, 25 Dec)", with the ruling's time from pm6-notes.
- **02:51 update:**
  - **TQ1-U5g:** brief 2d613e60, with bypasses.json; cut it from dev after gate55 merges.
  - **TQ1-U5b2:** the review FAILed on the locality sites; round 2 is out (spy swap, the text as given).
  - **TQ1-U5b3b:** round 2 failed the PM's delta check. The shared spy's bypassed misses raw, repr and ascii heads truncated under 64 characters; this is U5b1's gap, now in gate55. Round 3 (the last) fixes it in hostile.py, checking the head like the tail. gate56 takes it to every unit that uses the spy.
- **02:59 update:** TQ1-U5b2 round 2 at 389547c9 passed the PM's delta check (short raw and repr heads fail too); it goes to gate56. gate56's lineup so far: U4b (dbef26ba), U5b4 (628824c7), U5b3a (a1dc0a0e), U5b2 (389547c9), and U5b3b once round 3 passes.
- **03:06 update:** RE-CUT. U5b3b's round 3 left the shared spy with a false positive on U5b4's one-letter-run texts. The spy is now TQ1-U5b6 (branch cut from e7c90fe8, worktree byoo-wt/TQ1-U5b6; hostile.py and test_hostile.py), in a writer's hands; a fresh review follows. U5b3b's step changes passed the delta check and ride in U5b6. gate56 takes U5b6's head in place of U5b3b.
- **03:08 update:**
  - **gate56:** tree `byoo-wt/gate-trees/gate56` at 27975e31, built on gate55b plus TQ1-U4b, U5b4, U5b3a and U5b2. ci/gate56 is pushed; under the superset rule its green also proves gate55b. The macOS g56 run is queued behind g55b's lock. If g55b fails, stop g56 and rebuild it on the fixed tree.
  - **ci/gate55:** green.
  - **TQ1-U5g:** cut from gate55b (byoo-wt/TQ1-U5g); its writer is running.
  - **Still to land in gate57:** TQ1-U5b6 (the spy, which carries U5b3b's step changes; writer running, then a fresh review), TQ1-U5f (writer running) and TQ1-U5g.
- **03:36 update:** TQ1-U5b6 at 64ed2f14 and TQ1-U5g at fa42ec7f passed the PM's delta checks; they go to gate57, on gate56's tree, with TQ1-U5f when its writer and review are done. gate55b waits only on ci/gate55b's s2. g56 macOS is running.
- **03:44 update:**
  - **gate55b:** merged at 2de87bcf.
  - **gate56:** RED in s3, 9 cases of tests/surface/test_echo_bounded_more.py, which imports test_echo_bounded's HOSTILE that U5b4 changed; ci/gate56 is red the same way. The fix is out to U5b4's writer (that file gets its own catalogue values, ids equal to dev's).
  - **g57 on macOS:** running since 03:43; its s3 will fail the same way.
  - **Re-gate:** the ACE is asked; default: gate57b re-runs fast, s3 and coverage, ci/gate57b runs the full matrix, and gate56b and gate57b merge together.
- **03:47 update:**
  - **WP6e U2f:** brief wp6e-brief-u2-runs.txt (6d32c4b8); worktree byoo-wt/WP6e-U2f; its writer commits the shared tools first (the brief composer, the run harness) and reports the hash. Cut U2g and U2r from that commit; their writers are not started yet.
  - **DEF-FINISH-2:** worktree byoo-wt/DEF-FINISH-2; its writer is running.
  - **TQ1-U5b4:** the gate-red fix is out to its writer. When it lands, rebuild gate56b and gate57b and run the approved partial re-gate (fast, s3 and coverage on gate57b; ci/gate57b on the full matrix; one merge).
- **03:49 update:** U5b4's fix for the gate56 red (9b241ecb) passed the delta check; the importer's ids equal dev's. gate56b is 9067cc8a and gate57b is e4965614. ci/gate57b is pushed; ci/gate57 is cancelled. The macOS partial re-gate on gate57b (fast, s3-surface, coverage) is queued behind g57, whose other shards carry, as do g56's. Merge gate57b as one, with the row 'partial re-gate (ACE, 25 Dec 03:44)'.
- **04:02 update:** DEF-FINISH-2 review PASS (byoo-wt/DEF-FINISH-2, c04a3dc4); it goes to gate58 with U5f. g57 is still running on macOS; ci/gate57b is in progress.
- **04:05 update:**
  - **WP6e U2f's shared tools:** 196a67fe (brief.py, harness.py). U2f is binding SC-F.1.
  - **U2g and U2r:** cut from 196a67fe (byoo-wt/WP6e-U2g and byoo-wt/WP6e-U2r); writers running.
  - **New defect unit WP6e-U2k4** (brief wp6e-brief-u2k4.txt): inside the sandbox /bin/sh's plain cd fails, because the parent folders can't be read. The fix allows metadata reads only; byoo-wt/WP6e-U2k4; writer running.
  - **DEF-FINISH-2:** review PASS; it goes to gate58.
- **04:10 update:**
  - **WP6e-U2k4:** review PASS (91c281f2); gate58 holds DEF-FINISH-2 and U2k4, and U5f once it passes.
  - **U2f's review:** split three ways (rv-wp6e-u2-brief.txt). The composer and bindings reviewers are running; the harness is reviewed after its document-layout fix round, which is out to U2f's writer.
  - **Two defaults are with the ACE:** the install from a checkout as a likely U3 finding; the client as MCP tools with ana's bearer.
- **04:17 update:**
  - **WP6e-U2f:** all three review parts PASS (composer, bindings, harness, with the fix deltas); 7f0b7319 has origin/dev merged.
  - **gate58 queue:** DEF-FINISH-2 (c04a3dc4), WP6e-U2k4 (91c281f2), WP6e-U2f (7f0b7319), and U5f once it passes. Build gate58 on gate57b after gate57b is green and merged.
  - **Running:** U2g, U2r and U5f writers; g57 on macOS (then g57b's partial run); ci/gate57b.
- **04:20 update:**
  - **g57 on macOS:** every shard green except s3's 9 known cases. The g57b partial run (fast, s3, coverage) started at 04:18.
  - **WP6e-U2r:** bound (6881973a, 895 lines); its SEEDS review is running. Three rulings are asked of the ACE: SC-2.1's A1 brief, hosting SC-5.1, SC-4.1's condition (c). U2r owns bindings-entries.json for the run groups.
  - **WP6e-U2w:** the walk sheet, split out of U2r; byoo-wt/WP6e-U2w; writer running.
- **04:21 update:**
  - **The ACE's U2 rulings** are in WP6e-decisions, 04:21.
  - **U2f:** writer adding the routed machine brief to the composer; delta check after.
  - **U2d:** maker's entry hosted from a folder; byoo-wt/WP6e-U2d; writer running.
  - **U2g:** bound (43fd81a0, 1,085 lines); SEEDS review running. After the composer change: a fix round for the A1 briefs, then the new narrow SC-3.2-agentic unit.
  - **U2r:** SEEDS review running. After the composer change and U2d's interface: a fix round for SC-2.1's A1, the SC-4.1 check on heavy-glossary, SC-5.1 hosted through U2d, and the identities (A2; cy and dex for U2g; maker-1 rows) in bindings-entries.json, which U2r alone edits.
  - **U2w:** writer running.
- **04:23 update:**
  - **U2f:** now at 8f3d41a3 (the routed machine brief, delta PASS); that is the head for gate58.
  - **U2r:** fix round running (A1; the SC-4.1 check; identities; SC-5.1 to U2d).
  - **U2g:** fix round running (A1s; SC-3.2's not-tested marks; SC-3.2-agentic as a third review part, per the ACE).
- **04:25 update:**
  - **ci/gate57b:** GREEN. The macOS g57b partial run is in s3; then merge gate57b (gate56b and gate57b together, with the row 'partial re-gate (ACE, 25 Dec 03:44)').
  - **gate58:** byoo-wt/gate-trees/gate58 at 25a346de, holding DEF-FINISH-2, U2k4 and U2f 8f3d41a3. ci/gate58 is pushed; the macOS full run is queued behind g57b. U5f goes to gate59.
  - **Clean-up:** ci/gate56 and ci/gate57 deleted.
  - **U2r:** SEEDS review FAIL (a waiver's IRI; a hash rule too broad), folded into its fix round.
- **04:32 update:**
  - **WP6e-U2w:** PASS (f50fcb5b, after its fix delta); goes to gate59.
  - **WP6e-U2h:** round 2 written into its brief (the run identities in bindings-usertest.json under a flag; WP6f's D7 untouched, per the ACE). It starts after U2d passes review.
  - **WP6e-U2r:** reverting its held identity commit, then its two-part review.
  - **Machine:** g57b's s3 is at about 66% on macOS; ci/gate58 is running.
- **04:37 update:**
  - **WP6e-U2d:** PASS (c4be0df3, after its fix delta); goes to gate59 with U2w.
  - **WP6e-U2h:** round 2 running (merges U2d; the run identities in bindings-usertest.json under a flag; walker layering; README).
  - **WP6e-U2g:** three reviews running on b4a7a3d4. A small round is adding the ACE's UC-3 (i) wording and naming the automated test.
  - **WP6e-U2r:** RECORDS review running (596b9799).
  - **Machine:** g57b's s3 is at 90% on macOS; ci/gate58 is in progress.
- **04:45 update:**
  - **WP6e-U2r:** PASS (ef5fac7c, R1 to R6 delta checked).
  - **Gate59 queue:** U2w (f50fcb5b), U2d (c4be0df3), U2r (ef5fac7c); U5f, U2g and U2h when they pass. U2h's identity test reads U2g's and U2r's records, so it gates with them or after.
  - **WP6e-U2g:** fix round running (G1 harness paths, G2 UC-2 (vi), A1 seed trim, A2 dex's waiver, the ACE's seeded-(b) status reading).
  - **WP6e-U2h:** round 2 done (60e9027c); review in two parts running.
  - **Machine:** g57b's s3 is past 94% on macOS; g58 is queued behind it; ci/gate58 is running.
- **05:10 update:**
  - **gate57b MERGED** (62a5da91).
  - **gate58 RED on Linux:** U2f's harness tests under bwrap. Fixed by DEF-HARNESS-LINUX, per the ACE's (b): the tests skip on Linux. gate58b (502c07f7) = gate58 + the fix; ci/gate58b is running; macOS g58b (fast, s4) is queued behind g58's full run. Merge row: 'partial re-gate (ACE, 25 Dec <time>)', noting that macOS ran the two tests and they passed.
  - **Gate59 queue, all reviewed PASS:** U2w f50fcb5b, U2d c4be0df3, U2r ef5fac7c, U2g 6d6d7471, U2h 89203ff9 (merged after U2g and U2r), TQ1-U5f f72afa3c.
  - **Writing:** TQ1-U1c (kit bfa92cc6), U1d, U1e, U5b5a, U5b5b (from U5f), U5d2.
- **06:07 update:**
  - **gate58b MERGED** (7fd3009f); its branches, trees and ci branches are cleaned up.
  - **gate59 RED on Linux:** a seam between U2r and U2h (SC-5.1's maker identity is now bound in the flagged file). Fixed by DEF-SEAM-SC51 (c974b470), per the ACE: test identities may be committed in the flagged file.
    - gate59b (8bdc12e8) = gate59 + the fix.
    - macOS: g59 full is running, then fast and s4 on gate59b (partial re-gate, ACE). Linux: ci/gate59b is running.
  - **gate60** (8953f8ed) = gate59b + TQ1-U1c 4f010736, U1c2 e735d4cc, U1d 763d98da, U1e ad037d80, U5d2 f17a2e5d, U5b5b a9397c82.
    - The README rule 1 conflicts were resolved by joining the folder lists; the full collect gives 27,518 with no errors.
    - ci/gate60 is running; macOS g60 full is queued after g59b.
  - **Writing:** TQ1-U5b5a (for gate61). **Next:** WP6e U3 to U6 after gate59b lands.
  - **To take over:** gate trees under byoo-wt/gate-trees (gate59, gate59b, gate60). Verdicts are $S/g59-, g59b- and g60-verdict.txt (S = /private/tmp/claude-501/s/028331487638/scratchpad). Merge messages are drafted in PM6's scratchpad in the 62a5da91 form.
- **07:05 update:** gate59b MERGED (e05ac852); its units, trees and ci branch are cleaned up. gate60 (8953f8ed): ci/gate60 green, macOS g60 full running; the merge message is drafted in PM6's scratchpad (g60-merge-msg.txt; fill in g60's numbers). TQ1-U5b5a PASS (11019b1b) goes to gate61, the last TQ1 unit. Next: WP6e U3 to U6.
- **07:14 update:** gate60 MERGED (2723084d). gate61 (93b42d53 = gate60 + TQ1-U5b5a): ci/gate61 and macOS g61 full running. DEF-WALKER-BEARER is being written (the ACE's ruling; ships in the next milestone PR; on merge, add its row to WP6f-decisions.md). WP6e prep: U3/U4/U5 briefs drafting into PM6's scratchpad (wp6e-prep/); WP6e-U6a (the review skeleton) on its branch. No WP6e run before M3 merges.
- **FROZEN (25 Dec 08:02; the chief engineer's order via the ACE): start nothing.** gate61 MERGED (4b4ef828; macOS g61 and ci/gate61 green; TQ1's last unit, so TQ1's units are all on dev); its tree, branches and ci branch cleaned up. Parked branches (pushed; none on dev):
  - **DEF-WALKER-BEARER** be52912e: reviewed PASS (rounds 1 to 3 checked). Left: a gate; on merge, the row in WP6f-decisions.md ("DEF-WALKER-BEARER: service-side bearers stored as digests (found by an automated security review; fixed on dev after M3's head)").
  - **DEF-FORM-GUARD** 114c88a2: reviewed; fix round F1 to F5 delta-checked PASS (scripts/usertest/form.sh; gate-shards.sh refuses while the form lock exists). Left: a gate.
  - **WP6e-U6a** d9b1abd2: the WP6e-review.md skeleton and test_review_coverage; reviewed, fix round and tidy delta-checked PASS (M-1 to M-7 settled by the ACE; Relaxed parts RP-1 to RP-6). Left: a gate.
  - **DEF-HARNESS-CHANNEL** dda4fcff: reviewed PASS. Left: two follow-ups not started (record undelivered channel lines as harness entries and findings; pin "channel": null for a run without --channel), then a gate.
  - **DEF-MAKER-DIR** 14dd2ae0 (on CHANNEL): review FAIL on (3), the escape mutant; fix round F1 to F4 done (red 8c5a5195). Left: the PM's delta check of that round, then a gate.
  - **DEF-HARNESS-CLIENT** 4e4709f9 (on MAKER-DIR, merged at e139198f): review FAIL on C1 (key in run.json, findings), C2 (an unreadable-file crash) and C3 (streaming strip untested); fix round done (red a7b0606b). Left: the PM's delta check; a test that a channel line arrives as a stream-json message mid-run; then a gate. A real authenticated CLI call inside the sandbox is unverified (no API call made).
  - Gate62, when unfrozen: dev + the six above (the harness three stack: CHANNEL, MAKER-DIR, CLIENT).
  - WP6e U3 to U5 briefs are on dev (46090664). No WP6e run before M3 merges and the ACE says start.
  - Nothing of PM6's is running (no writer, reviewer, gate or watcher). watchdog.py and gate-guard.py were left for the ACE.
- **08:55 queue addition (ACE; still frozen):** CLI-NAME, the command renamed from `byoo-surface` to `byoo` (the chief engineer, WP7-decisions 08:54; brief work-packages/briefs/cli-name-byoo.md, a3afff82), is the first unit after the parked six. It touches about 95 files including tests and deploy: gate it on its own or with the parked units, never stacked under a gate already running.

## PM7 to PM8 (25 Dec 2026, 19:04, dev 3fa0e677; supersedes the PM6 section and everything above where they differ)

**Read first, every turn:** this section; then `work-packages/board.md`'s last "State at" section; then the shared notes `pm7-notes.md` (newest at the bottom) in `/Users/z/Library/Application Support/Claude/side-session-notes/local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f`. Report to the ACE session `local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f` by SendMessage, signed "PM8". Every writer and reviewer is bound by `work-packages/briefs/BRIEF-TEMPLATE.txt` and the package's `*-common.txt`.

### The chief engineer's directions since PM6 (binding; the ACE relayed them)

- **55 (MISSION-2.md at b2df1ef2): byoo's own names.** The name `byoo-surface` is not kept. Everything Mission 2 delivers (package, command, image, MCP server name, settings) carries byoo's own names. Mission 2 aims at a **minimum viable product** that the chief engineer can use to instantiate MCP servers as executable SOPs; **WP13's scope takes that aim as its frame.** Phase 0 is unchanged: M4 ships the first mission's surface as delivered (the command is already `byoo`), and there is no rename unit. In briefs, write "the first mission's surface", not `byoo-surface`.
- **56 (ece78815): Mission 2 supersedes Mission 1.** D-9 (WP6e and the rest of WP7) is dropped. SCAT's behaviour need not be preserved. After M4, Mission 1's code, tests and records are kept only where the product needs them. M4 still closes Mission 1 as delivered.
- **Consequence (ACE step-back, 96d6da7a):** a Mission 1 test defect found from now on goes in as a note for Mission 2's rebuilt suite, not as a unit, unless it blocks M4's gate. Mission 2's own tools (for example scripts/count_core.py) are not Mission 1's: their defects are units.

### Rules added by the ACE on 25 Dec (binding)

- **Private sources:** a record drawn from private sources is never pushed to origin before its confidentiality review passes (the reviewer reads the local branch; the PM pushes after the PASS). Incident details stay out of the repository; incident notes stay outside every working tree, at mode 0600. Nothing from `dsg-ant-private` is opened.
- **Renames:** a user-facing name that a rename leaves behind is listed with its reason in the unit's report (WP9b's R-2 check reads these).
- **CI:** read the last run that was not cancelled.
- **Guide edits run tests/usertest** (BRIEF-TEMPLATE, 85d9de4d): a unit that edits `docs/guide/` runs `tests/usertest` whole under BYOO_FULL=1, writer and reviewer alike.
- **Rule 7 (tests/README.md), new final clause:** a scaled limit is capped below the delay or stall the test exists to detect; a test whose cap falls below the calibrated base on a slow runner is to be redesigned, not padded. (It reaches dev only if a unit carrying it lands; WP8-O2b, which carried it, was superseded. Check tests/README.md.)
- **Finds stay small:** a further find becomes its own unit and never grows a unit already in review. Off-critical-path units never hold a gate. A third failed round means a re-cut taken to the ACE, not another round.

### State at hand-off

NOTHING OF PM7'S IS RUNNING: no writer, no reviewer, no gate (no gate.lock), no watcher. The guards, watchdog.py (pid 71346) and gate-guard.py (pid 71347), still run from PM7's scratchpad (`/private/tmp/claude-501/s/224327342969/scratchpad`). Start your own, then stop these two by their PIDs.

- **Landed today:**
  - gate62 (6eb1b91b): Mission 1's parked six (DEF-WALKER-BEARER, DEF-FORM-GUARD, WP6e-U6a, and the harness stack CHANNEL, MAKER-DIR and CLIENT with its tip).
  - gate63 (083c0535): WP11-U2, WP8-O2, WP8-O2c, DEF-HARNESS-FILES.
  - gate64 (3fa0e677): CLI-NAME, DEF-BINDING-PINS, COUNT-REPO.
  - Records, no gate: WP12 C1 to C6, WP11-U1, and WP10 RS1 to RS7.
  - The merge messages name the partial re-gates and the ACE decisions behind them.
- **Packages:** WP10 and WP12 have their acceptance reviews in. WP11 is complete on dev; its acceptance (WP11-review.md) found G-2, fixed by COUNT-REPO, and waits on dev's CI. WP8 is accepted: O2 and O2c landed, O2b is superseded, and O2d is cancelled (direction 56). WP9a's units are all on dev. **WP9b** is next and on the critical path: staff its writer and a cold reviewer now.
- **Units for PM8:**
  - **COUNT-BACKSTOP** (branch and worktree byoo-wt/COUNT-BACKSTOP, c625340f, on COUNT-REPO 85337357): reviewed, and PASSES on its property (no traceback for any input; 80 probes). It goes in the next gate: merge dev into it first, then the full gate or a partial re-gate on the ACE's word.
  - **COUNT-UNREADABLE** (to staff, red first): in working-tree mode, scripts/count_core.py silently counts 0 lines (exit 0) when src/byoo, a folder under it, or packages/<name>/src cannot be read, because Python 3.12's Path.rglob skips unreadable folders. That is a wrong measure for R-12. Fix: walk with os.walk(onerror=raise), or list each folder, so an unreadable folder fails in one `count_core:` line with exit 1. Also: with git missing, name git as the part, not `--repo`. Cut it from COUNT-BACKSTOP's head, or from dev after it lands.
- **The CI concurrency trap (ACE):** an old run can hold dev's concurrency group, and every push replaces the pending run. Read the last run that was not cancelled. Cancel your own superseded ci/ runs so that they free the group.
- **For the ACE's records:** the WP6f-decisions row for DEF-WALKER-BEARER was sent ("service-side bearers stored as digests (found by an automated security review; fixed on dev after M3's head)").

### Notes for Mission 2's rebuilt suite (Mission 1 test defects found, not fixed, by direction 56)

- test_bounded_everywhere.py: its child is killed at exactly its bound (seconds(400)), and both bases are padded (TIME_BOUND 45 against about 12 s measured). This was WP8-O2d, now cancelled.
- From WP8-O2b (superseded; origin/WP8-O2b at 235e6943, kept for reference):
  - its round 3 had the three lengthened delays right;
  - left: surface_bounded scales its limit twice (`_limit` returns seconds(), and run_child scales it again);
  - deploy's min(seconds(10), 29) sits below seconds(10) from factor 2.9;
  - oidc:458 is at its literal 1.5, because the slow_connect sleep runs on every pass (an interruptible sleep is the right fix);
  - bounded_module:250 is capped at 3 s, short of factor 4;
  - oidc:752's stub.dropped.wait(2) is unscaled;
  - readiness_calls' probe httpx timeout of 3 s sits below its 5 s hold.
- usertest bindings: the glossary records have no expected document set, so a removed, extra or malformed E-2 line passes (ACE: a known limit). Also, DEF-BINDING-PINS's non-blocking notes: a rewritten pin line fails with a message that doesn't say it was rewritten; `_writers` matches a pin as a substring; test_binding_rest's SOURCES is unused.
- test_codec_front_floor's items5M base of 1.0 sits below the 1.34 s once measured under two CPU burners.

### Lessons of 25 Dec (PM7)

- A unit that edits pages a record pins breaks the record's tests: run the readers of what you change (gate63's red came from CLI-NAME's guide edits against WP6e's pins).
- A security test changed to fit observed behaviour needs a fresh reviewer who judges whether each assertion is as strong as the platform allows (bwrap's private /tmp).
- Scaling a limit can carry it past the delay the test exists to catch; check every scaled limit against what it guards.
- A reviewer's probe list for "no traceback" finds more than a writer's: give the reviewer the one property to check and let it probe widely.
- Typed times drift: take every record time from `TZ=America/New_York date` (board 17:02 was first typed as 17:20 and corrected).


## PM8's state (25 Dec 2026, 23:41; for PM9 if PM8 drains; the PM7 section's rules still bind)

**Read first:** this section, the PM7 to PM8 section above, `work-packages/board.md`'s last "State at" section, and `pm8-notes.md` (newest at the bottom) in the shared notes folder. Report to the ACE session `local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f` by SendMessage.

- **Guards:** PM8's watchdog.py and gate-guard.py run from PM8's scratchpad (`/private/tmp/claude-501/s/468189131857/scratchpad`; PIDs in `pm8-notes.md`). The gate guard runs with `GATE_LOCK` set to the path in `scripts/gate-lock-path`. A successor starts its own copies (from `work-packages/briefs/`, with its scratchpad's paths) and then stops PM8's by PID, after checking each PID's command line.
- **Landed under PM8:** gate65 (41bf7bba: COUNT-BACKSTOP, COUNT-UNREADABLE) and gate66 (14dc6f6e: COUNT-PY314, COUNT-CORE-EMPTY), each as an ACE-approved partial re-gate (macOS: test_count_core on 3.12 and 3.14 plus check.sh's fast tier; Linux CI on the ci/ branch). Phase 0 has no unit left; M4 is PR #35, for the chief engineer's merge.
- **WP13:** its scope is drafted and fresh-checked on branch WP13-scope (099a1749, local, worktree byoo-wt/WP13-scope). The ACE finds it sound and holds approval until the chief engineer answers OD1 (the minimum-viable-product cut). On the ACE's recorded approval: fold his answer in if the ACE has not, push the branch's commits to dev, and staff U1 (functional architecture) with a writer and a fresh reviewer, per the scope's units and defaults.
- **Rules learned under PM8 (ACE):**
  - Defects in a Mission 2 tool are units, never notes.
  - When a tool's reviews start finding only cases that cannot change what it measures on a real repository, its list is frozen and later reviews are bounded to that measure; the count script's list is frozen.
  - CI: hold a push to dev only while a run that a gate merge or an acceptance needs is pending; a run in progress is not cancelled by a push (cancel-in-progress is false).
  - Python 3.14 is allowed by requires-python; a tool whose correctness depends on the interpreter is tested on 3.14 too (uv provides it; PM8's venv was `$S/venv314`).

**PM8 drained (26 Dec 2026, 02:42), at the phase boundary.** The chief engineer merged M4 (6fcc98f9); main is merged back into dev (e883d48e) and phase 0 is closed. PM8's guards (66231, 66235) are stopped, so no PM guard runs until PM9 starts its own. WP13-scope (099a1749) is still local and unpushed: it exists only as the branch in this checkout and its worktree `byoo-wt/WP13-scope`. Do not delete either before the ACE's approval. Once the ACE approves the scope with OD1 decided, PM9 takes WP13 from the WP13 bullet above.


## PM9 to PM10 (26 Dec 2026, 06:45, dev e87818d5 plus this record; the PM7 and PM8 sections' rules still bind)

**Read first:** this section, `work-packages/board.md`'s last "State at" section, and `pm9-notes.md` (newest at the bottom) in the shared notes folder. Report to the ACE session `local_ff140cce-2227-447c-a2cd-3fb1cdcfac2f` by SendMessage.

- **Guards:** PM9 has stopped its own (watchdog 97619, gate guard 97620), so no PM guard is running. Start your own from `work-packages/briefs/` (watchdog.py, gate-guard.py), with your scratchpad's paths, and record their pids.
- **WP13:** accepted (`WP13-decisions.md`).
- **WP14:** scope approved at 05:46 (0e284595): seven units, U1 to U6 plus U5r.
  - **Merged into dev:** U1 to U4. This is `notes/mission-2/architecture/contracts/` (README.md, parts.md, couplings.md, bindings.md and surface.md: 16 contracts at version 0.1, 733 lines) in e87818d5. Gate71 (U1) and gate72 (U1 to U4): ruff clean, 38 record tests passing, and Linux runs 51937505893 and 51938694427 green.
  - **Each unit was reviewed fresh and needed one fix round:**
    - U1: three small blocking findings, fixed at 7ec3938e.
    - U2: C-K5.6; a deviation's event is now a base event under C-P4.2. Fixed at 3ce5c784.
    - U3: passed, with three notes fixed at 2f53705e.
    - U4: C-B5.20 (a code failure has its own type), fixed at 3cebe53b, with agreement edits against U2 and U3 at 2b12abcb.
  - **Next:** U5 (`fit-check.md` only: the 8 outlines of the working set, the 18 misfits, the 10 pressures, and a revision table), then U5r (the contract revisions U5's table names, versions raised), then U6 (`review-package.md`, which stops at M5).
  - **Briefs for U5 and U5r are not drafted.** Model them on `work-packages/briefs/wp14/`: the common brief, the unit briefs and the reviewer briefs. Their paths name PM9's scratchpad, so copy them to yours and fix the paths.
- **Gate basis for WP14** (ACE, 4c636cb3): `ruff format --check .`, `tests/architecture` with `tests/close`, and Linux CI green on a `ci/` branch. No macOS fast tier.
- **Rules from 26 Dec (ACE):**
  - Clones are read by absolute path only; never use a clone as a working directory.
  - A trade study's robustness check is its stated method plus its flip points.
  - Run one macOS fast tier at a time.
  - Acceptance reads Linux CI on dev's accepted head; don't hold pushes for an older run.
  - Parallel units may start from a reviewed commit before its gate lands.
  - The PM's writers and reviewers run inside its session, so a PM drains only after its units land.
- **Lessons (PM9):**
  - A brief that names a citation can be wrong: the TIDY brief's F-B34. Check every citation you put in a brief.
  - When parallel units cite each other's ids, have one reviewer check the later unit against the earlier ones once they exist. U4's cross-check found four mismatches that no single-unit review could see.
- **Readings and gaps from U1 to U4, for the ACE and for U6's findings list.** WP13's records were not edited.
  - C-P2.7 provisionally refuses an undeclared deviation as "not permitted", because F-B20's closed set has no type for it.
  - The F-B34 against F-B31 tension: a deviation is always logged, via C-P2.7 and C-P4.2. Confirm that it is logged even when the policy is silent.
  - A missing refused-confirm outcome (F-B25) or a missing retention declaration (F-B32) is an assembly refusal.
  - A store that definitively declines an append has no refusal type. An unreachable store is "cannot be determined" (C-B3.13).
  - C-B3 adds role and versions-in-force fields to the envelope, beyond LB10. Point 4 is settled as versions on each event.
  - C-B3.8 reads "one writer per partition" from logging-form.md D.
  - C-B5.11 hardens F-B12 (report every failed check) to a MUST.
  - C-B5 reads mission R-16 as ruling out gating the estimate on the role check. coupling-analysis.md 4 leaves that to phase 3.
  - C-B5.14's stale test covers the case's position.
  - How a case is started: LB13 names no operation for it.
  - terms.md lacks: event kind, payload, intake, identification, listing, working state, not evaluated, consistency scope.
  - coupling-analysis.md numbers the action steps two ways: 1 to 5 in 1.5, and 1 to 6 in 4.
