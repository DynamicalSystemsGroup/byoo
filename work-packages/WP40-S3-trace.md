# WP40-S3 trace: the media outlet's spike

The S3 researcher's record for PM15: what was read, each call with its reason, and the checks' output. The deliverable is `notes/mission-3/games/media_outlet/spike.md`. Times from `TZ=America/New_York date`.

## What was read

- **Byoo's records**, in the worktree at `f36e6d11e`: `AGENTS.md`; `work-packages/briefs/wp40-common.txt` and `wp40-s3-brief.txt`; `work-packages/WP40-scope-of-work.md` whole; `work-packages/WP40-decisions.md`; `MISSION-3-decisions.md`, the rows from 11:59 and from 16:42 to 16:57; the glossary, `docs/vocabulary/glossary.md`, whole; `scripts/vocabulary-prose-terms.txt`; the contracts' conventions, `notes/mission-2/architecture/contracts/README.md`, sections 1 and 2, for the slots' names.
- **Public sources**: the 24 of the spike's section 1, all read on Fri 01 Jan 2027 (S23 and S24 in the review's fix round). S1 is an abstract only; S4 is a trade article reporting a platform's report, which was not read; S6 is a news release on an analysis, which was not read; S8 was read as a summary through a fetch tool; S9 was read to its first 100,000 characters; S10 as its abstract and its four section headings with their definitions. S20 was reached from `docs.bsky.app/docs/advanced-guides/rate-limits`, which redirects to `bsky.network/docs/rate-limits/`. S21 and S22 were read as the lexicon files on GitHub (raw), not through any live call. No private source was read or used, and no live platform was called.
- **Tried and not used**: the Nobel lecture PDF on nobelprize.org (HTTP 403); a copy of Ostrom (2011) on a university course site (it served a login page); the Traffic Factories GitBook (HTTP 401); the social network's API reference pages for post views (rendered by script, so the lexicons were read instead). Search-result snippets were used only to find pages; nothing is cited from a snippet. At 17:35 every link in the spike resolved (HTTP 200) except the two Tow Center pages on cjr.org, which refuse a plain command-line client (HTTP 403) but were read through the fetch tool at the same address. The two Medill pages (S6, S7) fail strict TLS checks (an incomplete certificate chain) and were read with verification off; three links redirect, S5 to `ghost.org/resources/subscription-business-metrics/`, S12 to `support.google.com/mail/answer/81126` and S17 to `docs.ghost.org/admin-api/posts/sending-a-post`.

## Calls

| Time | Call | Reason |
|---|---|---|
| 17:25 | Ostrom's components cited from S2, with S1's abstract for the seven clusters | The primary (S1) could be read only as its abstract; S2, from the Ostrom Workshop, gives the components and the seven rules on pp. 11–12 |
| 17:25 | Platforms named only as examples of a kind, in prose and in the sources' descriptions; the links and titles keep the sources' own names | Default 13; the sources must stay resolvable for R-1's review |
| 17:25 | Three kinds declared: a subscription list, a social feed, and a payment processor behind the list | The paid status of a member has its own system of record (S16, S18); leaving the processor out would hide the involuntary-churn failure |
| 17:25 | The editorial judgement is not a hookup, and is carried beside the metrics, never in them | The 16:47 row (the qualitative case) and S9's recommendation; R-4 asks for a judgement beside the numbers |
| 17:25 | Engagement counts and opens kept as measures, not metrics, in the sketch | S10's mechanisms, S9's traffic-tied pay, S11's open bias and S13's misreported counts; the designer's choice, marked so |
| 17:25 | Churn and reader regularity as the sketch's metrics | S6 and S7: regularity predicts retention better than page views or time spent |
| 17:30 | The hookups' speed cells say where a source is silent | R-1: nothing invented; three cells originally gave unsourced speeds and were revised to say what S16, S17 and S22 do and do not document |
| 17:34 | Glossary words kept to their senses: *verdict* replaced by *judgement* for the editor's review (a verdict is what a check returns), and *protocol* and *measurement* dropped from prose (section 8) | A self-review against the glossary before commit |
| 17:25 | No component picked; the open questions go to the game unit | Default 4 |
| 17:47 | The fresh review's sixteen fixes applied as PM15 sent them; each old string checked first, and each contract clause the fixes cite (C-B1.5, C-B1.13, C-B1.16, C-B3.2, C-B3.5, C-B5.5, C-P3.3) read in the contracts; S2's section 12 (p. 16), S23 and S24 (its p. 34) read before citing | The review round, under 60 lines |
| 17:25 | Ostrom's *action situation* said once to be her unit of analysis, with byoo's *situation* kept | Default 11 and the common brief |

## Checks

The output of each check, pasted after it ran.

Run at 17:36 on Fri 01 Jan 2027, after `git add` of the two files.

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ grep -i -E '<the thirteen listed words>' spike.md WP40-S3-trace.md
(no match; exit 1)
$ uv run --frozen ruff format --check notes/mission-3/games/media_outlet/spike.md work-packages/WP40-S3-trace.md
2 files already formatted
$ uv run --frozen pytest -q tests/scripts/test_no_local_paths.py
2 passed
```

The full `tests/scripts` suite was started once and stopped by its task id after some minutes, unfinished: a writer runs targeted tests, and the full suite runs at the gate.

The fix round's checks, run at 17:48 on Fri 01 Jan 2027, after `git add`.

```text
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --allow scripts/vocabulary-prose-allow.txt
vocabulary: no listed word in spec, tests, notes/mission-2/architecture/contracts, notes/mission-3, notes/directions (13 terms, 43 allowed hits)
$ grep -i -E '<the thirteen listed words>' spike.md WP40-S3-trace.md
(no match; exit 1)
$ uv run --frozen ruff format --check notes/mission-3/games/media_outlet/spike.md work-packages/WP40-S3-trace.md
2 files already formatted
$ uv run --frozen pytest -q tests/scripts/test_no_local_paths.py
2 passed
```
