# UA-M checklist (the chief engineer's test)

One page. It lists only what the chief engineer's own judgement covers (`MISSION.md`, "User acceptance", UA-M). The
candidate he tested was tools `dev` at ad496dd, which the template pinned, and template `dev` at 62e3b65. The test is done
(D-281); the release candidate that carries its fixes is tools `dev` at 9f43a30 and template `dev` at 5033afe (`release/sign-off.md`).

**Rules of the test.** Follow only the docs. Say, in a sentence, anything that stops you, that you had to guess, or
that reads wrong. The ACE writes each remark on `ua-a-dispositions.md` and gives no hint; a hint you ask for is a
finding.

## Part A: the manual path

- [ ] **A1. Preview.** The README's first section puts the docs site on localhost.
- [ ] **A2. Home and the flow.** You can say what SCAT is for. The site carries the music-note logo and one brief
      aside on improvisation, and plain words everywhere else (R-15, yours alone to judge).
- [ ] **A3. Set up.** From Getting started: a private repository made from the template on the GitHub website, the
      setup command, and a whole-vault check that says no problems (R-6, R-12).
- [ ] **A4. Obsidian.** The worked example reads well. One narrative, with its account and its `Edges told` table,
      can be coded and reviewed in Obsidian alone (R-21).
- [ ] **A5. No LLM.** Nothing in A1 to A4 needed one (R-19).
- [ ] **A6. The guides.** The planning and facilitation guides carry "yes, and" and "from this perspective", and no
      step ranks, votes or adjudicates (R-14; no test covers the absence of such a step).

## Part B: the chat path

- [ ] **B1. Install once.** Tailscale, the SCATLAB build and its first start, opened from Finder, end at a green dot.
- [ ] **B2. Claude.** The connector and the skill are added, and the check answers in a new chat.
- [ ] **B3. inference.coop.** The server entry is added, and the check answers.
- [ ] **B4. A real project of your own, in one of the two chats.** One narrative reaches `done`, set by you; a view
      is generated; the work is committed and pushed through GitHub Desktop.

## Known weaknesses, for you to mark

Mark each: **accept**, **fix first**, or **issue for later**.

| Weakness | Your mark |
|---|---|
| The UA-A testers who only read the docs quoted page text with its address, not screenshots. The mission's void rule asks for a screenshot; the ACE accepted the reports. | |
| The UA-A coder's Obsidian steps were done as file edits; A4 above is the on-screen check. | |
| The first stage move in the inference.coop chat took about 90 seconds; the cause is not confirmed. | |
| In the range run the model offered its own reading of a view, marked optional. | |
| SCATLAB's key: Reset key is not ordered against a Stop at the same moment; an unreadable keychain item is treated as empty and replaced; the old key stays on the clipboard after Reset key. | |
| The candidates list every pair of nodes an account links with no row, which testers found noisy. | |

## Verdict

Pass, in the mission's words: he is satisfied enough to give minor feedback, if any, to prepare the release. The
chief engineer's own words are quoted in `decisions/log.md`.
