# M4 reviewer's guide: Mission 1 closed, Mission 2 approved and researched

For the chief engineer. One sitting, about 45 minutes. Merging this PR into `main` accepts milestone M4. It closes the first mission as delivered (0.1.0, served by the `byoo` command) and carries Mission 2's approved documents and its finished research phase. Every package here was accepted under your mandate, by the ACE or by you. Every call is in `work-packages/MISSION-2-decisions.md`, the packages' `*-decisions.md` files and `work-packages/driver-log.md`, and you can overrule any of them.

**Base and head.** The base is `main` at 4503eeaf (M3, PR #15, whose head was `milestone/m3` at 5dc1b1a0, gate48). The head is `dev`, frozen as `milestone/m4`. It holds every gate from gate49 to gate64 and the records landed since. `git rev-list --count origin/dev..origin/main` is 0.

## What is in it

| Package | What it is | Acceptance |
|---|---|---|
| WP6b-2 | Entries, registries and the matrix (B3 to B5 since M3): the agentic, ANT and glossary entries, and the registry by name and version | **You:** "Accept on tests", 25 Dec (`WP6b-2-decisions.md`) |
| WP8 (TQ1) | Test quality: rule 7 (wall-clock limits through `budgets`, with the cap clause), pins, shared folders on pytest's path, and no state at import | ACE, 12d3ee79 (`WP8-review.md`); follow-ups O2 and O2c landed; O2b and O2d superseded by direction 56 |
| WP9a | Mission 1's close-out: the six parked units (gate62); the `byoo` command (CLI-NAME), DEF-BINDING-PINS and COUNT-REPO (gate64); DEF-HARNESS-FILES (gate63) | Each unit freshly reviewed and gated on macOS and Linux |
| WP6e (part) | U1, U2's units and U6a. The rest, and its runs, were dropped by direction 56 (D-9) | Units gated; the package closes unfinished by your direction |
| WP9b | The front doors: `AGENTS.md`, `README.md` and `ORG.md`'s PM row, checked against this state | ACE (`WP9b-decisions.md`) |
| Mission 2 | `MISSION-2.md`, the primer, the prior-art index and the breakdown, as you approved them (25 Dec, 13:44), with directions 55 to 57 applied | **You** |
| WP10, WP11, WP12 | Phase 1, research: seven research records, the concept audit and `scripts/count_core.py`, and the catalogue outlined as classes. Indexed in `notes/mission-2/research/README.md` (D-1) | ACE (`WP10`, `WP11` and `WP12-decisions.md`, each with a fresh review) |

**Product code.** `src/byoo` changes in 8 files, +46 and -15 lines, from two gated units:
- an exact-kind check by identity (DEF-TYPEEQ, gate55);
- the trajectory naming the entry that carries each record (DEF-WHY, gate55).

`pyproject.toml` and `uv.lock` change for the registry package (`packages/byoo-registry/`) and pytest's shared path. Everything else is tests, entries, guides and records.

## The calls to look at first

1. **Directions 55 to 57, as applied** (`MISSION-2.md`; `MISSION-2-decisions.md` from 16:59):
   - the minimum-viable-product aim;
   - no `byoo-surface` in anything Mission 2 delivers;
   - Mission 2 supersedes Mission 1, so D-9 is dropped and SCAT's behaviour need not be preserved;
   - a small core, with examples as fixtures and demonstrations.
2. **The `byoo-surface` remainder.** M4 ships the first mission's package, image and service under that name, and the startup message still says it. The command you type is `byoo`. Mission 2 renames the rest (D-5).
3. **Known limits, by direction 56:**
   - the glossary binding tests do not catch a removed, extra or malformed document line in a record;
   - two timing sites from WP8-O2b were left at their old values.

   Both sit in Mission 1 tests, which Mission 2 rebuilds. Each is named in its gate's merge message.
4. **Partial re-gates** (gate62, gate63, gate64b): each was approved by the ACE with its exact set, plus full Linux CI on the merged tree.
5. **The RS6 confidentiality incident** (`MISSION-2-decisions.md`): you decided no purge. Since then, a record drawn from private sources is pushed only after its review.

## How to check it yourself

```bash
uv sync --frozen --all-packages
```

```bash
uv run byoo --help
```

```bash
scripts/check.sh --checks
```

```bash
uv run python scripts/count_core.py --ref 5dc1b1a0
```

The last prints M3's baseline for R-12 (14,998 core lines). Linux CI on the head must be green; the PR's checks show it.

## Left for later (not in M4)

- **Yours:**
  - PC-30, the scat-tools upstream repository has no licence file;
  - the minimum-viable-product cut, which frames phase 2.
- **Off the critical path:** COUNT-BACKSTOP (reviewed, passes) and COUNT-UNREADABLE (a silent zero for an unreadable folder) land in the next gate.
- **Phase 2:** WP13, the architecture, ending in M5, your architecture review.
