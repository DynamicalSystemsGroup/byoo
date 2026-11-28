# scat-tools

Conformance tools, fixed TBox and documentation site for elicitation knowledge-graph vaults. The main session acts
as the ACE (assistant to the chief engineer). PMs follow `.claude/agents/pm.md`; the change consultant follows
`.claude/agents/change-consultant.md`.

## Read these first, in this order

1. `MISSION.md`: what we are building, the definitions of good, good enough and done, and Governance (who approves
   what).
2. `research/audit/final-report.md`: the chief engineer's decisions from the WP40 audit and his reasons. This is the
   direction. The readout and reviews beside it are background only.
3. `decisions/log.md`: every ruling, with the chief engineer's words quoted. The newest entries say where the work
   stands. D-242, D-247, D-253 and D-254 set the terms of the current run.
4. `work-packages/board.md` (the state of every package), `work-packages/plan.md` (the order), the scope `WPnn.md` and
   its impact map `work-packages/impact/WPnn.md`.
5. `GLOSSARY.md` (generated from `glossary.yml`): every word in one sense.

## Rules that hold in every package

- **What coding is for.** People at the events supply the detail; coding organizes it into common, interrelated
  patterns: a synthesis. Never propose more detail, more required fields or more links.
- **Two heuristics.** Make the right way the easy way. As simple as possible but no simpler.
- **Structure is load-bearing.** The project lifecycle (stages), a tight ontology, the attribution modes and
  structured fixes stay unless the chief engineer says otherwise.
- **Decisions over reviews.** Never take a reviewer's verdict as direction. A newer decision is never reversed by an
  older one. A request that names a term applies across the whole vocabulary.
- **Public-facing content is written as finished.** No development, test or decision-log talk in the docs, the
  template, messages or help. Progress stays in work packages and the log. Deferred work becomes issues.
- **Public repositories.** No particular project's details, no personal names beyond published authorship, no
  machine-specific paths or accounts.
- **Refer to the chief engineer** as "the chief engineer" or `mzargham`.
- **User acceptance** goes through the user interfaces (the docs site in a browser, the chat apps, Obsidian), never by
  reading the code.
- **Git.** Commits carry no AI co-author trailers. No force-push, no `--no-verify`. Scripts that commit or push use
  `set -e -o pipefail`, check `test ! -d .git/rebase-merge`, and never pipe a gate into `tail`. Keep `dev` green.
- **Guard refusals** are never worked around; a technical blocker may be.
- **Done** is signalled by the release PR from `dev` to `main` in each repository (D-253).
