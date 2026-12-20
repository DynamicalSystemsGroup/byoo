# M1 reviewer's guide: D-1 and the breakdown

For the chief engineer. One sitting, about 45 minutes. Merging this PR into `main` accepts milestone M1 (the mandate of
2026-12-20, "PR per milestone"). Everything here was accepted by the ACE under that mandate. Every call the ACE made is
in `work-packages/driver-log.md`, and you can overrule any of them.

## What is in it

| Read | What | Time |
|---|---|---|
| `docs/d1-commonality-variability.md` §1 | The summary: 518 classified rows of SCAT; coupling narrow (one live `requiredFrom` threshold); policy in code where the survey said and more; 11 ANT gaps; narrative is domain vocabulary | 5 min |
| same, §6, §7 | The ANT gap verdicts (G-1 to G-14) and the lighter ANT process practice (OD-9) | 10 min |
| same, §9, §11 | Amendment candidates AC-1 to AC-10, trade-study candidates TS-1 to TS-4, the 24 inputs for the breakdown | 10 min |
| `work-packages/breakdown.md` | The plan: carve the base out of SCAT (import, then behaviour-preserving extraction), contracts designed for both pairings from the start, trade studies before dependent code; WP2 to WP7; M2 and M3 | 10 min |
| `work-packages/driver-log.md` | The ACE's calls, with their basis | 5 min |
| `MISSION.md`, `ORG.md`, `notes/architecture-practice.md` | As you approved them this morning, plus WP0's removal of the "to be confirmed in WP0" markers | skim |

## The calls to look at first

1. **The strategy (breakdown):** extract the base from imported SCAT rather than build it fresh. Basis: D-1 §1 ("the work is
   splitting, not rewriting"); your approved defaults (history kept; SCAT as the oracle).
2. **AC-4 (waivers):** the ACE read waivers as acting on soft-constraint flags, not on membership of the state space, so they
   are not coupling constraints and mission R-11 ("the coupling SCAT needs and no more") stands unamended. If you read
   waivers as coupling, R-11 needs widening to ANT's needs.
3. **STAGE_TOOLS (D-1 §12.2):** the map from stage to admissible tools is process-ontology content; refusing an out-of-stage
   call is mechanism.
4. **AC-10:** a change to the domain ontology as a governed action, moved to `notes/directions/` as outside the mission.

## How to check it yourself

```bash
scripts/check.sh
```

```bash
bash docs/d1-checks/run_all.sh
```

```bash
scripts/check-refs.sh
```

The last needs the reference clones under `/Users/z/Documents/GitHub/byoo-refs/` (`work-packages/references.md`).

## What happens meanwhile

Work continues on `dev` (WP2, WP3, WP4 in parallel). This PR is from a milestone branch, `milestone/m1`, cut from `dev` at
the commit that adds this guide, so later work does not enter it.
