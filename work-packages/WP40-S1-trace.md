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

## S1b: Rennie's and Zargham's network, followed outward

Started after the fix round's commit `4e5203ed1`, on PM15's brief for S1b (the ACE's request that R-3 rest on Rennie texts read in full). Written Fri Jan  1 17:51:15 EST 2027.

### Read

Twelve sources added as S34 to S45, each in the spike's section 1 with its link and the date read, and S12 widened to its sections 6.6 and 7.4. Read in full: Rennie 2022, "Machine politics" (S34); Rennie and Potts's 2024 WoW24 draft "Contribution Systems" (S35, the Digital Library of the Commons' open copy, downloaded and read as text); Nabben 2023 (S37). Read as pages or in part: S38, S39, S40 (abstract and sections 1–3), S41, S43 (sections 1–3.2), S45 (abstract, the section on deliberation and the conclusion). Abstract only: S36 (the Springer chapter, through IDEAS), S42, S44. PDFs were fetched with plain requests to public addresses and read as extracted text in the session's scratch folder; none is committed.

Sought and not read: S08's full text (HAL showed a bot check, not attempted); the 2025 OSF preprint on governance surfaces (OSF served only its script shell); SSRN 4754267, 5355271 and 4570035 (SSRN refuses; 5355271 could not be identified); a SAGE article "Value through contribution systems" (not found by two searches).

### Calls, each with its reason

1. **Where the additions go.** Into the existing sections, not a new one, as the brief asks: eight model bullets (contribution systems; the CredSperiment as Rennie and Potts read it; CredRank; governing a detector; the governance surface; a governance layer over a platform; self-governance and its study; accountability and evidence), four measures, one roles bullet, seven failure modes, five action-situation rows widened, H2 and H6 widened, one optional hookup (H7), one metric and one optional review step in the sketch, and two open questions (9, 10).
2. **S35 over the unreachable SSRN papers.** S35 is Rennie and Potts's own open draft and the only one of their contribution-systems texts read in full; S36 is cited for its abstract alone. The spike notes that S35 shares its title with SSRN 4754267 and does not assume they are the same.
3. **H7 marked the designer's.** No source proposes a tagging bot as a game's sensor; S08 and S38 describe it as a research tool. It is offered, optional, for the non-code work H2 cannot see (open question 4).
4. **Titles shortened again.** S37's and S40's titles hold the check's listed word; both are shortened and marked.
5. **Vocabulary by hand.** S43's "platform operators" is written "those who run the platform" (section 8's *operator*); "system" stays only in the domain's *contribution system*, the VSM's numbered systems, *system of record* and the hookups table's header.
6. **Size.** The spike grew from 189 to 227 lines (47 added, 9 changed), inside the brief's 60 to 150.

### Checks (S1b)

Run after `git add`, Fri Jan  1 17:51:36 EST 2027:

- `uv run --frozen ruff format --check` on both files: `2 files already formatted`.
- `uv run --frozen ruff check --no-force-exclude notes/mission-3/games/guild/`: `All checks passed!`.
- `uv run --frozen pytest -q tests/scripts/test_no_local_paths.py`: `2 passed`.
- `uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt`: exit 0, `(13 terms, 43 allowed hits)`.
- By hand, `grep -i -w` for every word of `scripts/vocabulary-prose-terms.txt` over the spike and this trace: no hit.
- `git diff --cached --exit-code` over `spec`, `tests`, `MISSION-3.md`, `pyproject.toml`, `uv.lock` and the contracts: no change.

## S1b delta fixes

Fri Jan  1 17:58:36 EST 2027: PM15's delta-review fixes A to E applied (S40's extent, S12 §7.4 and §6.6 reworded to what they say, two stray spaces, the sketch's designer's marks and "maintainer", H7's source and time, S43's *Instance*).
Checks after `git add`: ruff format --check, test_no_local_paths and the vocabulary check, results in the commit's report.
