# WP40-S1: trace

The guild's research spike (`work-packages/briefs/wp40-s1-brief.txt`, under `wp40-common.txt`). Worktree `../byoo-wt/WP40-S1`, branch `WP40-S1`, cut from `dev` at `f36e6d11e`. Started Fri 01 Jan 2027, 17:28. Deliverable: `notes/mission-3/games/guild/spike.md`.

## Read

In the repository: `AGENTS.md`; `briefs/wp40-common.txt` and `wp40-s1-brief.txt`; `WP40-scope-of-work.md` whole; `WP40-decisions.md` (17:16, 17:17); `MISSION-3-decisions.md` rows 11:59 and 16:42 to 16:57; the glossary whole, section 8 especially; `notes/directions/guilds-game-test.md`; `scripts/vocabulary-prose-terms.txt` and `-allow.txt`; `scripts/check_vocabulary.py`'s docstring; `work-packages/WP36-E1a-trace.md` for the trace's form. No reference clone was opened; no private source was read or named.

On the web: the 33 sources in the spike's section 1, each read on Fri 01 Jan 2027, with the links given there. Sought and not read, each for the reason given in the spike: Zargham's 2019 "Network Formation Games" post and his research statement (Medium, 403); Nabben and Zargham's EPIC 2023 paper (403); Ostrom's Nobel lecture (403); Ostrom's 2011 background paper (the link served another page); Rennie's 2023 CredSperiment paper on SSRN (403; found through the reference list of S13); Schweik and English's *Internet Success* (no open copy reached); the CredSperiment notebooks (429); the P2P Foundation page on Nabben's "Governance by Algorithms" (403); the Prow command-help page (served an empty table).

## Calls, each with its reason

1. **One unit, no split.** The spike came to about 190 lines with 33 sources, under the brief's 300 to 450 and inside the 600 stop. The brief's sections are kept in its order, with two added: SourceCred's upkeep (R-3 asks that it be recorded before any use) and the published standards (the brief names them as a source family, and the sketch needs the set).
2. **SourceCred's upkeep read through GitHub's public API, without a credential.** The common brief forbids a credential; the API's unauthenticated reads gave the latest release, the latest commit and the last push. SourceCred is recorded as unmaintained and used only as the reference for the measure's shape, never as a component.
3. **Ostrom's seven components through McGinnis (S16).** Her own texts were refused or not reached; McGinnis's guide lists the components and the seven rule types with page numbers, citing Ostrom, Gardner and Walker (1994). The PDF was read page by page.
4. **Rennie's and Zargham's work.** What was reachable: the 2022 *Qualitative Inquiry* paper (abstract), Zargham and Nabben 2022 (through Nabben's post, marked as such), Nabben 2021 (post), and the 29-author "Open Problems in DAOs" with both as authors (sections 2, 3 and 8.1). Citations followed outward: from S01 to Protocol Guild, SourceCred and Freeman; from S10 to the PRAISEMAGEDDON issue; from S13's reference list to Rennie's CredSperiment paper (not reached).
5. **The Linux Foundation's material.** CHAOSS (a Linux Foundation project) for health metrics; the Foundation's 2023 maintainers study, through its blog post; the OpenSSF badge and Scorecard (OpenSSF is hosted as an LF project); Kubernetes' triage guide and membership ladder as a foundation-hosted project's practice for claims and roles.
6. **Claims.** The claim mechanics (self-assignment, 30 days to a pull request, 90 days to stale) come from Kubernetes' triage guide; the failure mode from Neary's post, which cites Apache's word "volunteeritis". No study of claim abandonment was found, so the spike cites practice and advice, not measured rates.
7. **Host permissions as a finding.** GitHub's docs show that assigning starts at the Triage role and that an assignee must have commented, have write or be an organisation member; so "contributors assign themselves" on the host needs a bot command or a role, and the sketch keeps the claim as a move in the game with the host's assignment as an actuator (H4).
8. **Titles shortened for the vocabulary check.** Two cited titles hold a word of the check's list (the expansion of *DAO*); they are shortened to *DAO*, marked "title shortened" or described, and S13 is linked by its DOI, which resolves to the page read, since the page's own address holds the word. No allow row was needed, and the allow table is outside this unit's writes.
9. **Vocabulary by hand.** *policy* is kept only inside names (*Internet Policy Review*, *Policy Studies Journal*, Scorecard's Security-Policy check); *Protocol* only in *Protocol Guild*; *control* only as Ostrom's component name; "a policy of adding tests" became "a standing practice of adding tests", and "community control" became "the community's say over weights". *Measurement* appears once, inside S01's quoted layer name.
10. **Designer's choices marked.** The set of standards, the rule-type mapping, the emulated hookups' shape where the sources stop, no oracle in the core, and the whole sketch (section 7) are marked *(designer's choice)*.

## Checks

Run after `git add`, Fri Jan  1 17:32:38 EST 2027:

- `uv run --frozen ruff format --check` on both files: `2 files already formatted`.
- `uv run --frozen ruff check --no-force-exclude notes/mission-3/games/guild/`: `All checks passed!` (no Python file yet).
- `uv run --frozen pytest -q tests/scripts/test_no_local_paths.py`: `2 passed`.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: `no listed word ... (13 terms, 43 allowed hits)`, exit 0.
- By hand, `grep -i -w` for every word of `scripts/vocabulary-prose-terms.txt` over the spike and this trace (the script does not scan `work-packages/`): no hit.
- Nothing under `spec/`, `tests/`, the contracts, `MISSION-3.md`, `pyproject.toml` or `uv.lock` changed.

## Fix round (after the fresh review)

Started Fri Jan  1 17:45:45 EST 2027. F1 to F9 applied as PM15 sent them: lazy consensus at Apache (F1); the 90-day stale label and later auto-close (F2); identity merging cited to S05, the GitHub plugin page, in three places (F3); H1's reading no longer claims linked issues in the payload (F4); SourceCred's "no commit on `main`" with the last push explained (F5); speeds and irreversibility marked as the designer's estimates (F6); this trace's sizing sentence (F7); S14 cited for no claim (F8); open question 8, host actuation after admission (F9). The optional S31 link was taken: the requirements page was read today and says what the row uses.
