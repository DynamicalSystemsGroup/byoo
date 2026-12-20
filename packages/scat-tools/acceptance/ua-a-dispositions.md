# UA-A dispositions

One row per finding. Disposition is one of: fixed by simplifying or trimming the docs (or a small code change where the
finding was a defect); accepted with a reason. The re-test is by a fresh tester of the same role. Reports are in
`reports/ua-a/`.

| Finding | Role | Blocking? | Disposition | Re-test |
|---|---|---|---|---|
| A merge's own fix needed tools the synthesise stage did not offer; merge refused rows it would duplicate | coder | yes | Fixed: merge joins rows that become identical, keeping both notes; synthesise offers remove-edge and set-status; index in every stage | r2 coder: merged two nodes, done narratives stayed done, no command failed |
| Who decides the caps and mode was unclear | organiser, coordinator | no | Fixed: planning states once that the organiser decides and the setup person writes them | r2 organiser: satisfied on grouping and scripts |
| The nine choices were a tick list; where answers are kept unclear; consent record contradicted itself | organiser, liaison | no | Fixed: one table of the nine choices with where each answer is kept and who fills it in; the consent record settled | r2 organiser, liaison |
| Report-stage activities of several roles had no page | organiser, liaison, coordinator, facilitator, analyst | yes (per testers) | Fixed: the report page has one line per role; what accepting the report is; what a findings session is | r2, r3 |
| The analyst had no route to a view without a terminal | analyst | yes (per tester) | Fixed: the analysis page offers the chat, the command line or the notebook, through the project's coding path | r2 analyst: partly; the route is the coding path's |
| The organiser's check against choice 4 had no step | organiser | yes (per tester) | Fixed: one line on the analysis page | r2 |
| The "Capture" menu led nowhere | facilitator | no | Fixed: a Capture index page | r3 facilitator: capture satisfied |
| Where field notes live; who compiles; hand-over | note-taker | yes (per tester) | Fixed: notes stay outside the vault in a folder the organiser names in plan.txt; one file per session; the compiled file goes there for the coder | r3 note-taker: partly |
| The prompt form lost its placeholder on the site ("From where  sit") | facilitator | no | Fixed (a defect): plain wording, and a test that no bare placeholder is left in the docs | r3 facilitator |
| Page headers named fewer roles than their sections | several | no | Fixed: every header lists the roles its sections name, held by a test | r3 |
| where-used said done narratives are "yours to reopen", contradicting merge and rename | coder | no | Fixed: it says merge and rename keep them done, and to set draft before editing one by hand | — |
| The setup page named the build script without the command; the Claude connector name was unverified | setup person | no | Fixed: the exact build command and where the app lands; a lower-case connector name | — |
| The old-shape fix head read differently from the others | setup person | no | Fixed | — |
| Invitation and consent-record templates | liaison | yes (per tester) | Accepted: consent-form templates and recommended data policies are mission non-goals; the docs name the choices and the project answers them | — |
| Agenda template, booking, scheduling guidance | coordinator | yes (per tester) | Accepted: event format, agenda and logistics guidance in depth is deferred past this release (D-243); an issue records it | — |
| A findings-session how-to; a plan.txt template; example prompts per stakeholder | facilitator, note-taker | yes (per tester) | Accepted: the same deferral (D-243); the report page says what a findings session is; an issue records the rest | — |
| What each participant is owed, and when | liaison | yes (per tester) | Accepted: it is the organiser's own answer to choice 9, which the organiser now hands to the liaison | — |
| Testers read page text rather than screenshots | all | no | Accepted for the docs-reading roles: the evidence is the quoted text with its URL; the chat and Obsidian steps are checked on screen by the ACE | — |
| The chat-path roles (setup person's connection, coder by chat) | setup person, coder | no | Run on 29 November on the release build: both chats reconnected with the kept key; the coder's chat run is the range run (`walkthroughs/range-run.md`) | — |
