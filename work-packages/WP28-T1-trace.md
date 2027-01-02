# WP28-T1: trace

The ACE's call, `work-packages/WP28-decisions.md`, Fri 01 Jan 2027, 19:24, item (2): the ten wording fixes of `work-packages/WP28-oracle-sweep.md`, section "Wording that assumes an oracle is stateless, or that asking twice gives the same answer", applied as wording, with no clause's meaning moved; the default behind them is the ACE's of 19:11 (byoo assumes nothing of an oracle's state; a question byoo asks is asked once and its answer held, C-B2.6). One item was added by the ACE's call after 19:24, relayed by PM15: the sweep's place 9, C-B5.35's re-estimate asked once and recorded. Brief: `work-packages/briefs/wp28-t1-brief.txt`. Worktree `byoo-wt/WP28-T1`, branch `WP28-T1`, made from gate pm15-33 (C-P1 0.8, C-P2 0.9, C-K2 0.7, C-B5 0.23). Written on Fri 01 Jan 2027, 19:20 to 19:30 (`TZ=America/New_York date`).

## The fixes

Each row gives the text replaced and the text put in its place; unchanged text around them is left out.

| # | Clause | Old text | New text | Sweep item | How |
|---|---|---|---|---|---|
| 1 | C-B5.4 (`adapter.md`) | "(C-P2.6, C-K7), so in any adapter session it gives what a fresh call would on the same facts, where what answers is a function of the facts it reads; the cannot be determined of one" | "(C-P2.6, C-K7). A kept answer is the one the coupling gave at that call, with its reason; byoo claims nothing of what a fresh call would give. The cannot be determined of one" | wording 1 | Word for word; the joins on either side are sentence breaks, since the fix is a sentence with its own semicolon |
| 2 | C-B5.4, first sentence | "and, on the same state, gives the same result there." | "and, on the same state, where each coupled guard reads the same answer, gives the same result there." | wording 2 | Word for word |
| 3 | C-B2.7, test form (`bindings.md`) | "and the batch fixed: output unchanged;" | "and the batch fixed: a recording stub receives the same batch and no other argument;" | wording 3 | Word for word |
| 4a | C-B5.8 | "They commute: any order, or both together, gives the same pair of results." | "They commute: with the state check's answers held fixed, any order, or both together, gives the same pair of results." | wording 4 | Word for word: WP40-T4 changed the sentence before it, not this one |
| 4b | C-B5.8, test form | "Run the state check with the role check stubbed likewise." | "Run the state check with the role check stubbed likewise, a recording stub holding the state check's answers fixed: the stub receives the same inputs, and the state result is unchanged." | wording 4 | Adapted, because the sweep gives only "a recording stub" for the test form; the sentence that runs the state check twice (unchanged by WP40-T4) now holds its answers fixed by that stub and states the result the old "likewise" implied |
| 5 | C-B5.10, test form | "the estimate, where it runs, gives the same result." | "where the estimate runs, the oracle stub receives the same batch." | wording 5 | Adapted, because dropping "where it runs" would make the test require the estimate to run under a role refusal, which the clause leaves to phase 3 (sweep place 10); kept as "where the estimate runs" |
| 6 | C-B5.11, test form | "The same inputs give the same refusal twice." | "The same inputs and the same recorded answers give the same refusal twice." | wording 6 | Word for word |
| 7 | C-B5.20, test form | "the results are equal apart from framing; no refusal reads as success." | "the results are equal apart from framing, on a rig whose oracle and coupling stubs record, or from the same recorded answers; no refusal reads as success." | wording 7 | Word for word |
| 8 | C-P4, Interface, the sequencing item (`parts.md`) | "and, from the same signals and replies, gives the same order and results on every replay (C-B5.14, C-B5.34);" | "and, from the same signals, replies and recorded answers (each estimate's, execute's and coupling's answer as the record holds it), gives the same order and results on every replay, which asks no oracle or coupling (C-B5.14, C-B5.34);" | wording 8 | Word for word; the fix's "..." keeps the present "gives the same order and results" |
| 9a | C-B5.34 | "An estimate's answer is not pooled: it is taken in the resolution that asks." | "An estimate's answer is not pooled: it is taken in the resolution that asks and recorded with the request that asked, which every replay reads." | wording 9 | Word for word |
| 9b | C-B2, Interface, run time (`bindings.md`) | "The answer to an estimate is taken in the resolution that asks." | "The answer to an estimate is taken in the resolution that asks and recorded with the request that asked, which every replay reads." | wording 9 | Word for word |
| 9c | C-B5, Interface, *C-B5 sequencing* | "an estimate's answer is not pooled but taken in the resolution that asks (C-B5.10)." | "an estimate's answer is not pooled but taken in the resolution that asks and recorded with the request that asked, which every replay reads (C-B5.10)." | wording 9 | Adapted, because the sweep names C-B5.34 and C-B2's Interface, but C-B5's Interface states the same sentence; left alone it would disagree with C-B5.34 |
| 10 | C-K4.5 (`couplings.md`) | "and for a listing as `adapter.md`'s settled point 14 says;" | "and never for a listing (settled point 14);" | wording 10 | Word for word |
| 11 | C-B5.35 | "is estimated again (C-B5.10) and must still be" | "is estimated again (C-B5.10), asked once and recorded with the move, which every replay reads, and must still be" | place 9 (the ACE's added item) | Adapted, because the relayed words say "recorded with the block", and C-B5.35 holds on every filling, the base filling included, which has no block; "the move" is the sweep's own wording for place 9 ("with the move at the index that judges it"). The switches' default and the sweep's reuse of the decision's answer are left out, as the item says. C-P4.13 does not say the potential is estimated again, so it is unchanged |

No clause id is new. No fix read as moving a meaning, so none was held back.

## Versions and revision lines

- C-B5 (`adapter.md`) 0.23 to 0.24; C-B2 (`bindings.md`) 0.7 to 0.8; C-K4 (`couplings.md`) 0.5 to 0.6; C-P4 (`parts.md`) 0.10 to 0.11. Each revision line is in its file's bold form, after the last one, in the brief's words. C-K4's says instead that C-K4.5 no longer reads as if a listing runs the estimate, since item 10 is about a listing, not about asking twice. C-B5's also names item 11.
- The design README's contracts table: C-P4 0.11, C-K4 0.6, C-B2 0.8, C-B5 0.24. No records row added; none carries the sight marker.

## Left as it is

- The design README's engine paragraph restates C-P4's old sentence ("from the same signals and replies, gives the same order and results on every replay"). The brief limits the README to the contracts table, so it is left for the ACE.
- C-P4's revision line 0.8 to 0.9 quotes the old sentence; revision lines are history.
- Research and design notes with the old phrasing (`coupling-analysis.md`, `replay.md`, `c8h-coupling-answer.md`, `time.md`, `sequencing.md`, `trade-studies/roles.md`) are out of scope.
- C-B5.4's test form "a coupling that times out is called again at the next listing" is the sweep's place 3, which is his, not a wording item.

## Checks

All run in the worktree after `git add` of the six files, on Fri 01 Jan 2027, 19:30:

- `tests/scripts/test_trade_studies.py`, `test_design_record.py`, `test_no_local_paths.py` and `tests/contract_examples`: 347 passed, 14 xfailed. `tests/test_example_traceability.py` is not present.
- `ruff format --check` on the four contract files, the design README and this trace: already formatted.
- `scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: no listed word.

## Follow-up (PM15's default, the ACE told), Fri 01 Jan 2027, 19:36

- The design README's engine paragraph: "from the same signals and replies, gives the same order and results on every replay" becomes "from the same signals, replies and recorded answers (each estimate's, execute's and coupling's answer as the record holds it), gives the same order and results on every replay, which asks no oracle or coupling", word for word as C-P4's new Interface text. The research and design notes stay as records of their time. Checks: `test_trade_studies`, `test_design_record` and `test_no_local_paths` (after `git add`) pass; `ruff format --check` is clean.
