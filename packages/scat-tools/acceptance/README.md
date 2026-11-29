# User acceptance kit (UA-A, by role)

Each role of `docs/roles.md` has a brief in `briefs/`: `ua-a-<role>.md`. The coder's brief is run twice, once on the
manual path and once on the chat path. A tester gets its brief and the report template, nothing else.

| File | What it is |
|---|---|
| `briefs/ua-a-*.md` | One brief per role. |
| `report-template.md` | What a tester returns. |
| `ua-a-dispositions.md` | One row per finding. |
| `reports/` | Reports, with their screenshots and the run logs. Earlier rounds stay as history. |

Other files in this folder are history and reference, not part of the kit.

## Rules of a run

- Serve the docs site on localhost from a fresh clone of `dev` made for the round, and read it in a browser. Record
  the commit.
- The tester reads the docs through the browser and uses the tools through their screens: Claude or inference.coop in
  the browser, Obsidian, the menu-bar app, and a terminal only where the role's docs say so. It never opens `src/` or
  `tests/`.
- The tester cannot click. It names the one next action a person would take. The ACE does exactly that and returns
  the next screenshot, adding no hint and no correction. An action that cannot be done as described is a finding. The
  ACE performs the steps a tester cannot (installing, signing in, approving a prompt) and says so in the run log.
- One tester at a time, in the order of the stages: organiser, participant liaison, setup person, event coordinator,
  facilitator, note-taker, coder (manual), coder (chat), analyst. No other browser, Obsidian or chat session of the
  lab runs meanwhile.
- In a chat: one chat at a time, one message at a time, the next sent after the reply was read. No script or batch.
- Haiku for every role. A Sonnet run of the coder may be added as a comparison, labelled so.
- Each role that needs material gets a small domain of its own, not the worked example's. Check a report against the
  worked example's names; a reused name voids it.
- The run log records, for each run: the commit served, the model, start and end times, the interfaces used, and
  every file the tester opened.
- A void report is run again with a fresh tester.

## After a round

Each finding goes on `ua-a-dispositions.md`. A blocking finding is fixed by trimming or simplifying the page, never by
adding words, and re-tested by a fresh tester of that role. The final round has no blocking finding.
