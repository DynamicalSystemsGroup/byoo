# WP36-T1: trace

Trades for the three gaps E1a found (`work-packages/briefs/wp36-t1-brief.txt`, under `wp36-common.txt`). Documents only: no code and no node. Worktree `../byoo-wt/WP36-T1`, branch `WP36-T1`, cut from `dev` at `acec4a7ae`. Started Fri 01 Jan 2027, 07:29.

## Read

`AGENTS.md`; `briefs/wp36-common.txt` and `wp36-t1-brief.txt`; `WP36-scope-of-work.md` (D-4, T); `WP36-decisions.md` from "E1 split" on. E1a's `declaration.py`, `tests/test_declaration.py` and trace on branch `WP36-E1a`, read at the worktree (read only) and at `256851e11`, its fix round, which landed while T1 was running (same content). `spec/logical/oracles.py` (`questions_for`, `estimate`, `rule_holds`), `components.py` (the posterior), `declarations.py` (`__post_init__`, `Metric`, `Metrics`, `records`, `writes`, `bearing`), `binding.py` (`observation`). `tests/contract_examples/fishery.py` and `route_choice.py`. Contracts C-P1.9, C-P2.6, C-P3.3 to C-P3.5, C-K2, C-K3, C-K4.7, C-B1.12, C-B5.10, C-B5.35. Mission 2's `functional/spec.md` (:105, :244, :913, :1024), `architecture/math-spec.md` (7.2, :653), `functional/glossary.md` (:171), `spec/functional/examples/game.py:204`. The design README (Studies, Findings), S3 (`metrics.md`, the form followed), `sensor.md` and `world-model.md` searched for metrics. WP33's `findings.md` (F-5, F-8), WP35's `mitigations/fourth-form.md` and `readings.md` (the form followed), `proofs/fourth_app.py`, and the coverage matrices searched for assembly rows. The glossary's section 8, read by eye.

## Calls, each with its reason

1. **Three pages, one per gap**, under `notes/mission-3/closure/trades/`, in the design record's form: the gap and its evidence, at least three options including leave as is, criteria traced, scores, sweeps, the pick, and proposed text where a contract's silence is filled.
2. **G-3 had no table.** Mission 2 recorded G-3 as a reading in a list of gaps (`spec.md:244`, `:913`; `math-spec.md:653`), not as a trade. So the old table is reconstructed from its grounds and labelled as such, with the weights shared by both tables. G-3 was written on 26 Dec (`65a6f2dcd`, `2d3f86ed7`), before C-P1.9's move update (his ruling of 30 Dec, 13:33, 1.1; `spec/`'s posterior at `1fc997c68`). The estimate's as-if code predates that and was not revisited. Neither Mission 2 spec names the move update.
3. **G1's figures, in process** (`scratchpad/t1/evidence.py`). harvest 45 from (60, 0, 30): `spec/` gives Δ (0.0, 0.0), the update (15.0, 5.0). harvest 45 from E1a's shoal start (25, 0, 5): (0.0, 0.0) against (40.0, 20.0). `stock_guard` admits under `spec/` and refuses through the update. **A correction to the brief:** restock 10 gives zero change both ways on those rows, since `depletion` is already 0 there, so "(15, 5)" is harvest's alone. To show restock, the page uses a stock of 15: `spec/` gives (0.0, 0.0) and `recovery` refuses; the update gives (0.0, -5.0) and `recovery` admits.
4. **`spec/`'s own `GameDeclaration.writes`** (what actuation sends) already applies the move update. So option D reuses it and matches E1a's `after`. No example under `tests/` binds a rule to an action that names a move update, and the fishery's harvest has no rule, so WP33's fixed sequence does not reach the gap.
5. **G2's cases, in process.** The six built as E1a's test builds them, each assembled with no refusal. The design README's findings hold S1 F2 (no kinds of fact) and S2 F2 (c) (no C-P2 assembly refusals) as neighbours, but not these five clauses. WP35's coverage reads assembly refusals as "cannot run".
6. **G3, in process** (`scratchpad/t1/g3.py`, E1a's declaration bound over `support.harness.emulated_bind` with E1a's four gauges, its measures and the warden's claims; no node). Without the census: call 0 admitted with a warning (malformed, `depletion`), call 1 the same, the assessment refused as malformed. With it: all allowed and the assessment (0.0, 0.0). But on the harvest's case `stock` came from the trawl (the update overwrote the census reading, which is F-5), while the other cases read the census. So even with the census, the source depends on which guards ran.
7. **Scores and sweeps** (`scratchpad/t1/sweep.py`, not kept): the S3 method, seed 4, 20,000 draws each, steps of 0.001. Results as pasted in each page's Robustness section.
8. **Picks.** G-3: D, the values actuation writes, **a flip of G-3's recorded reading**, for the packet, with text proposed for C-K3.6 (R-15). E1a-G2: B, `spec/`'s assembly at phase 4 with S1 F2, no flip, with a finding row drafted for the PM. E1a-G3: B, read the fused fact with WP35's M4, no flip, with one item added to `readings.md`'s phase 4 list.
9. **Past trades, for the PM (02:22 (2)).** S3's criterion 4 is rescored (`metrics.md`): M1's cell of 4 gains a third ground for "not yet in `spec/`", that the as-if state ignores the move update (E1a-G1). M2's cell reads "the same", so the two fall together, and the totals' order, the sweeps and the recommendation are unchanged. Reported under 02:22 (2). WP35's M4 (option (b)) is supported by G3's evidence and gains item (6). WP35's M6 proof is untouched, but its phase 4 item 1 needs D. G-3 itself is rescored, with the old table kept.
11. **The fresh review's fixes (07:39).** G-3's new table: B's criteria 1 and 3 back to 5, its total 3.00; the sweeps recomputed (criterion 1 above 0.726 to B; random weights D 96.8%, A 2.3%, B 0.9%; cell shifts D 100%). S3's criterion 4 rescored as call 9 says. The proposed C-K3.6 sentence's unknown-fact clause reworded. Two citations fixed (`binding.py:81`; the coverage matrix's full path), and the G3 page's overwrite named an instance of F-5's defect.
10. **Closure README not edited** (E1a's writer holds it; the PM indexes the pages at the merge).

## Checks

Run at Fri 01 Jan 2027, 07:32, in the worktree:

```text
$ uv run --frozen ruff format --check notes/mission-3/closure/trades
3 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/closure/trades
vocabulary: no listed word in notes/mission-3/closure/trades (13 terms, 0 allowed hits)
exit 0
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.39s
$ R-8 greps on notes/mission-3/closure/trades
(both greps empty)
```

`ruff check --no-force-exclude` has nothing to check, since the unit adds no Python. Section 8 was read by eye, and two uses of "system" on its own were changed to "system of record".

No private source opened.
