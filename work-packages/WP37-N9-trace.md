# WP37-N9: trace

N9's disputes reworded to the chief engineer's answer, a small records unit under `wp37-common.txt`. Worktree `../byoo-wt/WP37-N9`, branch `WP37-N9`, cut from `dev` at `fc283f2fa`. First date taken Fri 01 Jan 2027, 22:07.

## Read

`AGENTS.md`; `work-packages/briefs/wp37-common.txt`; `work-packages/WP37-decisions.md`'s rows at Fri 01 Jan 2027, 22:02 (the ACE's question) and 22:05 (his answer); the glossary's *adjudication* and *rules of change*; N9's rows in `needs-proposal.md`, `synthesis.md` and `a-trade.md`.

No web source opened; no private source opened; no command run in a reference clone.

## The ruling, as carried out

Governance supervises the designer and the custodian and does not rule inside a game. Every game, the governance game included, closes its own loop up to its sensors, actuators and oracles, so a dispute between the designer and the custodian is settled by a role the governance game declares (WP37-decisions, 22:02 and 22:05). The glossary already agrees: the rules of change name who adjudicates.

## Changes, old and new

1. **`needs-proposal.md`, N9's row.** Old: "Governance adopts or refuses changes and settles disputes between the two". New: "Governance supervises; it adopts or refuses changes, and a dispute between the two is settled by a role the governance game declares". The rest of the row is unchanged.
2. **`synthesis.md`, governance's guide (section 3).** Old: "running the second game (propose, adopt, refuse, adjudicate)". New: "running the second game (propose, adopt, refuse, and adjudication by the role it declares)".
3. **`synthesis.md`, N9's row in governance's column.** Old: "adopts, refuses and adjudicates in the second game". New: "supervises: adopts and refuses in the second game, where a role that game declares adjudicates".
4. **`synthesis.md`, F2's scenario row for N9.** Old: "a dispute taken to adjudication". New: "a dispute taken to adjudication by a role the governance game declares".
5. **`a-trade.md`, T-2 R1.** Old: "its roles are designer, governance and custodian, whose grants by stage keep the duties apart (C-K1.3);". New: "its roles are designer, governance and custodian, and a role it declares to adjudicate a dispute between the designer and the custodian, whose grants by stage keep the duties apart (C-K1.3); governance supervises and does not adjudicate;".
6. **`a-trade.md`, T-2's criterion 3 cell for R1.** Old: "propose, adopt, refuse, adjudicate, record". New: "propose, adopt, refuse, adjudicate (by a role the second game declares), record". The rating, 4, is unchanged, and so is every total.
7. **`a-trade.md`, N9's scenario.** Old: "a dispute taken to adjudication (the second game)". New: "a dispute taken to adjudication by a role the governance game declares (the second game)".
8. **`a-trade.md`, a note** after "Proposed text for him", in the page's bold-lead form, citing WP37-decisions at 22:02 and 22:05 as the reason for the rewording and saying no rating changed.

Checked and left as they are: `synthesis.md`'s N9 coverage row (line 27) and the second game's drop-in row (line 42), and `a-trade.md`'s N9 coverage row (line 22) and drop-in row (line 144). None says governance settles or adjudicates.

## Elsewhere, reported and not edited

- `MISSION-3.md`, line 36 (Governance "owns the goals and the outcomes, and adjudicates") and line 172 (the 15:56 record: governance "adjudicates"). Both are general, not N9's disputes, and the second is a record of his words.
- `notes/mission-3/documentation-scope.md`, lines 99, 189, 230 and 239: the how-to "How to adopt a revision and adjudicate an outcome", for governance. About outcomes, not N9's disputes; its wording may want the same reading when the guide is written.
- `docs/vocabulary/glossary.md` (*rules of change*, *adjudication*) and the crosswalk: adjudication by whoever the rules of change name. Consistent with the ruling.

## Checks

- `uv run --frozen ruff format --check` on the three documents and this trace.
- The vocabulary check over the prose terms and allow list.
- The four test files, after `git add`.

Their output is in the report.

## Size

Documents: 9 lines added and 7 removed, 16 counted (`git diff --numstat`). This trace is beside the count.
