# WP34-U3b: trace of the platform gaps and S9's re-trade

The unit writes `notes/mission-3/research/hookup-layer/gaps.md` under `work-packages/briefs/wp34-common.txt` (with its standing rule of MISSION-3-decisions, Fri 01 Jan 2027, 02:22) and `work-packages/briefs/wp34-u3b-brief.txt`. Worked in the worktree `WP34-U3b`, on branch `WP34-U3b` from `WP34-U3` at `66a1fa9e9`, on Fri 01 Jan 2027 from about 02:37 to 02:50 (`TZ=America/New_York date` read at 02:43 and 02:46).

**No private or confidential source was opened, and nothing was run.** The confidential KOI-net specification and the private repository that holds it were not opened; no private repository was read. No code from a candidate or a clone was run and no reference clone was read. No live workspace was touched and no credential or token was used: every page was a public documentation page fetched without sign-in. The only code run was the unit's own throwaway scoring script, standard library only, in the session's scratchpad (not kept, not in the repository). The design record (`actuator.md`) was read and not edited.

## What was read in the repository

`AGENTS.md`; the two briefs; `work-packages/WP34-scope-of-work.md` whole; `work-packages/WP34-decisions.md` (all rows, the U3 cut at 02:34 and the brief at 02:36 among them); `notes/mission-3/research/hookup-layer/README.md` whole (D-1, its method paragraph); `platforms.md` at `WP34-U3` whole; `layers.md` by `git show WP34-U2:notes/mission-3/research/hookup-layer/layers.md` (sections 1 C, 2 to 9); `notes/mission-3/design/trade-studies/actuator.md` whole (S9) and the Robustness paragraph of `sensor.md`; `notes/mission-2/architecture/contracts/bindings.md` (the Interface, C-B1.2, C-B1.3, C-B1.7, C-B1.14 to C-B1.16); `adapter.md` (C-B5.26 to C-B5.28, C-B5.30, C-B5.34, C-B5.36, C-B5.37); `notes/mission-3/research/reuse/recommendation.md`, section 1 (P-3, P-4, P-6); `notes/mission-3/research/hookups.md`, the actuator entry (the Idempotency-Key draft, RFC 9110, Temporal, Stripe); `work-packages/WP34-U3-trace.md` (the form); `scripts/vocabulary-prose-terms.txt`.

## Public sources, each read on Fri 01 Jan 2027

| Source | Reason | Result |
|---|---|---|
| https://developers.google.com/workspace/drive/api/reference/rest/v3/files/generateIds | a once-only create on Drive (GD-1) | IDs "can be provided in create or copy requests"; `space`, `type` |
| https://developers.google.com/workspace/drive/api/reference/rest/v3/files/create | the same | the page says nothing of a client `id`, duplicates or retries |
| https://developers.google.com/workspace/drive/api/reference/rest/v3/files | the File's fields | `version` output only; `appProperties`; no `etag` in v3 |
| https://developers.google.com/workspace/drive/api/guides/manage-uploads | the same | uploads with pre-generated IDs may be retried safely; a retry after success is 409, no duplicate; not for most Google Workspace types or converting uploads. **New option GD-1 (d)** |
| A web search for Drive v2 `If-Match` on `files.update`; https://developers.google.com/workspace/drive/api/reference/rest/v2/files/update | a v2 precondition as an option | not documented on the reference page; only a community thread, not used. Not an option |
| https://developers.google.com/workspace/drive/api/reference/mcp/tools_list/update_file | GD-1 (a) | `etag`, FAILED_PRECONDITION; no request key; idempotent hint false; File returned |
| https://developers.google.com/workspace/drive/api/guides/search-files | GD-1 (c) | `appProperties has` is a query term; `incompleteSearch` on large corpora |
| https://developers.google.com/workspace/drive/api/guides/push | GD-2 | no data in notifications; `changes` channels a week at most, no automatic renewal; no guarantee stated |
| https://docs.slack.dev/reference/methods/chat.postMessage | SL-1 | 20 arguments, none de-duplicating; `client_msg_id` only in the error table; `ts`, `channel`; `metadata` visible workspace-wide |
| https://docs.slack.dev/reference/methods/chat.update | SL-1 (b), (c) | no precondition; only the caller's own posts (`cant_update_message`) |
| https://docs.slack.dev/apis/events-api/ | SL-2 | best-effort; three retries; two-hour cutoff; Delayed Events 24 hours; `event_id`, `event_time` |
| https://docs.slack.dev/reference/methods/conversations.history | SL-2 | `oldest`, `cursor`, `include_all_metadata`; deleted messages not addressed; lower limits for unlisted apps since 29 May 2025 |
| https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api | GH-1, GH-2 | 304 free when authorised; conditional requests for unsafe methods not supported unless an endpoint says so; no key |
| https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries | GH-1 | no automatic redelivery |
| https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/redelivering-webhooks | GH-1 (b) | past 3 days; admin access to the repository |

Carried from D-3 as read there the same day, not re-read: GitHub's contents page (the `sha` and 409), the events API limits, Drive's `files.update` and changes pages.

## Calls made, with their reasons

1. **Shared criteria.** One write set (W1 to W5) and one read set (R1 to R4), each traced to C-B1.2, C-B1.3, C-B1.14 to C-B1.16, C-B5.14, C-B5.26 to C-B5.28, C-B5.30, P-3 or maturity, keep the seven trades to one page. Weights set from the traces before any cell was written.
2. **Reach not scored.** What an option cannot write (issues under GH-2 (a), updates under add-only) traces to no clause the brief lists, so it is stated as the condition on each default, not a criterion.
3. **PC derived.** PC's cells are the mean of the Slack and Drive cells, rounded half up, so the cross-platform trade adds no judgement; the option of refusing all writes without a platform precondition is named and not weighed, being section 5's option (iii).
4. **The add-only cell.** Scored 4 on W1 (nothing overwritten; other records read unguarded), the middle of section 5's readings, and rerun at 3 and 5: only SL-1's leader changes.
5. **GD-1 revised.** The pre-generated ID, found on Drive's public uploads guide, leads GD-1 (4.20 against 4.00 and 3.90); D-3's Drive actuation call is reported to the PM for D-4, since `platforms.md` is not this unit's to edit.
6. **S9's cells.** Criterion 1 of A, B, C (5 to 4) and G (3 to 2), criterion 2 of D (3 to 2) moved on E1 to E3; every unmoved cell of criteria 1 and 2 is given its reason. E4 narrows D-3's "no platform documents an idempotency key": Drive documents a once-only upload by pre-generated ID. The script reproduced S9's printed numbers exactly (totals; flips 0.39286 and 0.52000; weight counts 2,501, 16,929, 0, 410, 28, 0, 132; shift counts 4,265 5/6, 15,714 5/6, 19 1/3) before the new cells were run. **B does not flip**; nothing is marked for the packet as a flip.
7. **Point for him.** Whether an add-only write meets C-B1.2 is stated with three options and their effect on the trades, and not decided (R-15).
8. **The standing rule.** No gap deferred: each is traded here. Past trades bearing on this evidence: S9 (re-traded here); D-3's Drive call (revised, to the PM); D-2's criterion 4 cells for C and E read the same facts and need no change. No new binary and no contract's meaning changed.

## Checks

Output of the common brief's three checks, run in the worktree before the commit:

```
$ uv run --frozen ruff format --check notes/mission-3/research/hookup-layer
3 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer
vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.38s
```

## Fix round (02:51, after the fresh review relayed by PM15)

Four fixes, no cell changed, so no robustness rerun: section 5 quotes C-B1.2's last sentence and says byoo's key and Drive's pre-generated ID are identities, and that under (i) the refusal is byoo's search except Drive's 409; PC reports the unrounded means (c 4.00, b 3.70, d 3.625, a 3.50; margin 0.30) and names the rounding's lean and (d)'s weaker-of-the-two step as a judgement; GD-1 (a) W2 stays 4 against GH-2 (a)'s 5, with the reason (GitHub's commit carries byoo's key, Drive's revision names only the signed-in user); SL-2 at R1's weight 0 ties (a), (b) and (d). Checks rerun: `3 files already formatted`; `vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)`; `2 passed in 0.39s`.
