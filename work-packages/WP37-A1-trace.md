# WP37-A1 trace: path A's prior art

Unit A1 of WP37 (`work-packages/briefs/wp37-a1-brief.txt`, under `wp37-common.txt`), on branch `WP37-A1` cut from dev at `06129c77e`, in its own worktree. Written from Fri 01 Jan 2027, 09:06 (`TZ=America/New_York date`). Output: `notes/mission-3/response-paths/a-prior-art.md`. Documents only: no node, no code.

## Read

- `AGENTS.md`; `work-packages/briefs/wp37-common.txt`; `work-packages/briefs/wp37-a1-brief.txt`, and on dev its amendment 1 and 2 paragraphs.
- `work-packages/WP37-scope-of-work.md`, whole; `work-packages/WP37-decisions.md`, and on dev the rows of 09:02 and 09:06 (amendments 1 and 2); `work-packages/MISSION-3-decisions.md`, rows of 02:22, 08:49 and 08:56.
- `docs/vocabulary/glossary.md`, whole, with section 8 read by eye.
- T2's page on branch `WP36-T2` (`git show`), whole.
- `notes/consultations/vsm-byoo-substrate.md`, G1 and section 6.
- Contracts: C-P1.6, C-P6.7 (`parts.md`); C-K1.1, C-K1.3, C-K7 (`couplings.md`); C-B3.3 (`bindings.md`); C-B5.1, C-B5.25, C-B5.27 (`adapter.md`).
- `notes/mission-3/design/sequencing.md`, section 8; `notes/mission-3/closure/fishery/declaration.py` (grants, actions, facts).
- Public web sources, each cited on the page: Cosmos SDK docs for x/upgrade and pkg.go.dev for x/circuit (fetched); CometBFT's ABCI++ methods spec on its v0.38.x branch (fetched); Anza's cluster restart guide, Compound III governance, Maker's ESM, the Simplex papers and ASTM F3269-21 (by search); FINRA's volatility guardrails page (fetched). OpenZeppelin `Pausable` is cited through T2. The academic works (Ramadge and Wonham, Wonham and Cai, Zhong and Wonham, Ostrom, Cox and others, Ashby, Leveson and others, Ames and others) and the Ethereum, OpenZeppelin timelock, NIST section, FINRA Rule 11890, LULD plan and Hodgson pages are cited as publications from knowledge.

## Calls, each with its reason

1. **Chain governance first, split in five** (halts outside the chain, upgrades at a height, the circuit module, pause guardians with timelocks, emergency shutdowns), as the brief leads.
2. **Each source read against the five questions**, in a fixed five-line form, then what byoo takes and leaves; a cross-source table in section 8.
3. **Amendment 2 met in section 9**: practices listed by level (L1, L2, L3) with their sources, L2 only where a path A source bears on it, for the synthesis's coverage table.
4. **Amendment 1 met in section 10**: six kinds of response (the brief's five plus shutdown to settlement, from Maker and the market close), each as (i), (ii), (iii), with drop-in forms noted. No candidate is weighed.
5. **Freezing a role under (i) is by stage only.** Admissibility never depends on who is moving, and a grant holds no condition (C-K1.1, C-K1.3), so a guard cannot freeze a role; this is noted for A2.
6. **Breaking past moves is not a candidate**, with its reason: byoo's ledger keeps every move; a compensating move is the nearest form.
7. **Words.** *Operator* (the amendment's word) is avoided in prose as a section 8 word; the page says "each kind of response". *Setting* stands for the row's "parameter". *Release control* is the amendment's phrase, used as in the glossary's third principle. No new term is used or proposed.
8. **The R-8 greps** were kept in mind: no dotted version other than CometBFT's branch name, and no address.
9. **Checks.** `ruff format --check` and the vocabulary check pass on the folder. `test_no_local_paths.py` fails on one line outside this unit's files, `work-packages/briefs/wp37-common.txt:4` (the brief's T2 `git show` path), present at `06129c77e`; this unit may not edit the brief (R-7), so it is reported to the PM. The page and this trace carry no local path.
10. **Fix round after fresh review (PM15's message, F1 to F8 and the optional items).** Couplings moved to (i) and the whole-game switch hedged (C-K2.7); role freezing by a guard over the role's own actions, the no-stage grant, and the custodian's access in (i), C-P5.4 and C-P5.5 cited; the meaning changes named as his; the guardian's resume left to A2; "compensating move" replaced by finality (C-B5.25, C-B3.8) and a later reversing move; section 9's manual-trip and levels cites dropped; Simplex's replay cell; Ashby's five answers; Seto's title, the Maker redirect, the timelock anchor, C-P4.7, and "starts" for "trigger".
