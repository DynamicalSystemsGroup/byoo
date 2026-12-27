# WP15 common brief (every unit's rules)

Worktree: `/Users/z/Documents/GitHub/byoo-wt/WP15` (branch `WP15-int`). You write ONLY the files named in your unit's blast zone; you never commit, push, amend or reset (the PM commits). Nothing under `src/`. No edit to `pyproject.toml`/`uv.lock` unless your unit says so. Never run commands inside the reference repos (scat-tools, ant-rdf, glossary-complex, ADCS-lifecycle-demo, gds-core, tradespace, knowledgecomplex, sysml-toolkit); read them by file reads or `git --git-dir=<repo>/.git show`. Never open dsg-ant-private. The repository is public: nothing private, no governed-* names, no ~/Downloads files. No AI attribution anywhere. Use the glossary's words (`notes/mission-2/logical/glossary.md`, `glossary.yaml`) in their senses. Times in records come from `TZ=America/New_York date`.

Read first: `WP15-scope-of-work.md` (work-packages/), `notes/architecture-practice.md` ("How a physical choice is made"), `MISSION-2.md` R-12 and non-goals, `notes/mission-2/logical/boundaries.md` (sections 5-7), `notes/mission-2/logical/board.md`, `notes/mission-2/research/README.md` and the RS record(s) your topic cites, `notes/mission-2/architecture/trade-studies/` (WP13's studies are inherited; re-score only where the logical level changed a criterion). Reuse, never redo, recorded research.

## Core constraints (the criteria derive from these)
- Core runtime deps today: rdflib, pyshacl (two). R-12 limit: no more than two, and no new one except the MCP SDK where the core needs it. Everything else is an extra/optional package outside the core, or the standard library.
- Core code: fewer than 14,998 lines in total; thin. Import before write; but each import must be stable (maintained, released, licensed for use, user base beyond us).
- Floor: byoo does not own authentication, a data platform for logs, a synchronisation engine, governance, or surfaces beyond MCP and the command line.
- Requirements stay at the functional/logical level; a physical choice is recorded as a decision, not as a requirement.

## Sprint record (`notes/mission-2/physical/sprints/S<n>-<topic>.md`)
Sections, in order: `# S<n>: <question>`; **Question and why it is hard to undo**; **Handed-on items closed** (ids such as `7.3-row-4`, `P-3`, `WP13-D4`; see boundaries.md section 7); **Research reused** (RS/WP13 records cited, not repeated); **Candidates** (at most three, one of them "reuse as is" or "build" where honest; each stated concretely, with the version, licence and date checked, and the source URL); **Criteria** (each with its source: a contract, a logical requirement LR-n, or the minimal-dependency rule; weights sum to 100); **Scores** (a table, every cell with a one-line reason); **Robustness** (which weight or score changes would flip the winner, shown by computation, not assertion); **Recommendation**; and ending with this machine-readable block, which a test recomputes:

```yaml
sprint: S<n>
weights: {criterion_a: 30, criterion_b: 70}
candidates:
  cand_1: {criterion_a: 4, criterion_b: 3}
  cand_2: {criterion_a: 2, criterion_b: 5}
winner: cand_1
```
Scores are integers 1 to 5, 5 best. `winner` must be the weighted-total maximum (state a tie-break reason in prose if tied). If a choice turns out easy to reverse, close the sprint as a default: say so in one paragraph and keep the table short.

## Decision record (`notes/mission-2/physical/decisions/PD-<n>-<topic>.md`)
Format: `# PD-<n>: <title>`; **Call** (what byoo imports or writes, library, version range, licence, where it lives: core, surface, representation package or test group); **Why**; **Losing options** (and why they lost); **What reopens it**; **Traces** (the logical items and handed-on ids it serves, one per line, `logical: <id>` or `handed-on: <id>`); **Dependency effect** (core runtime: none/added/removed; extras; test groups); **Code estimate** (lines of thin code in the core, an integer, and why no import does the job). Then a machine-readable block:

```yaml
decision: PD-<n>
status: proposed
core_runtime_deps_added: []
thin_code_lines: <int>
serves: [<ids>]
```
Status is `proposed`; the ACE-side PM records the call. Keep every record short and exact (a page or two); no filler.

## Report
Return: the files written, the key calls and their basis in two or three lines each, anything flagged and not settled, and for code units every check's pasted output (red run before, green after).
