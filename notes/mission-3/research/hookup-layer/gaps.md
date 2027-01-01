# The hookup layer: the platform gaps, traded, and S9 re-traded

WP34's unit U3b, under `work-packages/briefs/wp34-common.txt` (its standing rule of MISSION-3-decisions, Fri 01 Jan 2027, 02:22) and `wp34-u3b-brief.txt`. It trades, in the design record's form, the six platform gaps D-3 names (`platforms.md`: SL-1, SL-2, GH-1, GH-2, GD-1, GD-2) and the C-B1.2 precondition gap D-2 names (`layers.md`, section 7; here **PC**), and re-trades S9, the actuator study (`notes/mission-3/design/trade-studies/actuator.md`), on D-3's evidence, without editing it. Research only: nothing was run, no credential was used, and no private or confidential source was opened. Every page below was read on Fri 01 Jan 2027 (section 8). The trace is `work-packages/WP34-U3b-trace.md`. Words are the glossary's.

## 1. The gaps and the evidence

| Gap | Side | Clauses | What the platform documents |
|---|---|---|---|
| SL-1 | write | C-B1.2, C-B5.26 | Slack's `chat.postMessage` and `chat.update` take no precondition and no de-duplication argument (the error table names `client_msg_id`, which is not an argument) [S-PM, S-UP]. `chat.update` changes only messages the calling token posted (`cant_update_message`) [S-UP] |
| GH-2 | write | C-B1.2, C-B5.26 | "Conditional requests for unsafe methods ... are not supported" unless an endpoint says otherwise [G-BP]; the contents `PUT` takes the blob `sha` and refuses a stale one with 409 [G-CT]; issue, comment and merge writes take neither a precondition nor a key |
| GD-1 | write | C-B1.2, C-B5.26 | Drive API v3's `files.update` documents no precondition and the v3 File has no `etag` [D-FU, D-FR]; the hosted MCP server's `update_file` takes an `etag` and fails with FAILED_PRECONDITION on a change, with no request key and its idempotent hint false [D-MU]. **Found here:** an upload with a pre-generated ID (`files.generateIds`) "can safely" be retried; a retry after success returns 409 and makes no duplicate, except for most Google Workspace types and converting uploads [D-UP, D-GI] |
| PC | write | C-B1.2 | The cross-platform form of SL-1 and GD-1: on Slack and Drive's REST API no write is refused on a token, so C or E can only check just before writing (`layers.md`, section 7) |
| SL-2 | read | C-B1.16, C-B1.3 | The Events API is "a best-effort system"; three retries within minutes, events more than two hours late dropped by default, Delayed Events adding hourly retries for 24 hours; each event carries `event_id` and `event_time` [S-EV]. `conversations.history` pages by `oldest` and `cursor`; its page does not say whether deleted messages appear; an unlisted app installed outside its own organisation after 29 May 2025 gets 1 request a minute and 15 messages [S-CH] |
| GH-1 | read | C-B1.16, C-B1.3 | "GitHub does not automatically redeliver failed deliveries" [G-FD]; a delivery may be redelivered within the past 3 days, only by people with admin access to the repository [G-RD]; the events API holds at most 300 events over 30 days and is not for real-time use (`platforms.md`, GH-1) |
| GD-2 | read | C-B1.16 | Push notifications carry no resource data; a `changes` channel lasts at most a week and is not renewed automatically; no delivery guarantee is stated [D-PU]; the changes feed resumes from a saved page token (`platforms.md`, D-C) |

## 2. The criteria, weights and method

The gaps share two sets of criteria, one per side, so the seven trades stay small. Scale 1 (poor) to 5 (good); a 2 or a 4 lies between the anchors named.

| Id | Criterion (write side) | Trace | Weight |
|---|---|---|---|
| W1 | **A stale write writes nothing.** 5: the platform refuses a write on a token; 3: a check just before writing, a window remaining; 1: no check | C-B1.2; C-B5.14 | 0.25 |
| W2 | **One act per key, a lost reply settled.** 5: the platform refuses a second act under a key or id, so the adapter may resend; 4: the key returns in readings, searched before any resend; 3: no key, byoo sends once and a lost reply stays status unknown; 1: a resend acts twice | C-B5.26; C-B1.14; C-B5.30 | 0.20 |
| W3 | **A typed receipt under the key.** 5: done with the new token and mismatch told apart by the platform, a late one observable under the key; 3: done with a token, mismatch only from byoo's own check; 1: nothing passed back | C-B1.14, C-B1.15; C-B5.27 | 0.20 |
| W4 | **The custodian's bound.** 5: least scope, one hookup per target, run by the custodian; 3: a broader scope or a key exposed beyond the hookup; 1: a hosted service the custodian does not run, acting as a person | P-3 | 0.20 |
| W5 | **Documented.** 5: the platform's reference pages alone; 3: a page with no release stage, or a rule read from an error table; 1: undocumented | maturity | 0.15 |

| Id | Criterion (read side) | Trace | Weight |
|---|---|---|---|
| R1 | **Every change reaches byoo promptly, or byoo says it cannot.** 5: every change at push speed, gaps declared as cannot be determined; 3: changes collapse between polls or wait for a later signal; 1: changes lost without a word | C-B1.16, C-B1.3 | 0.35 |
| R2 | **Each reading alone, with its source instant.** 5: one reading per change with its own time; 3: a current state per poll | C-B1.16; C-B5.28 | 0.20 |
| R3 | **No write power on the reading side.** 5: read scopes only; 1: an admin or write permission held to read | P-3 | 0.25 |
| R4 | **Documented**, as W5 | maturity | 0.20 |

The weights were set from the traces before any cell (the trace records the order). W1 leads because C-B1.2 is the clause at issue; R1 leads because C-B1.16 is the sensor's whole contract for unasked change.

**Method** (D-1's, section 5). Totals are weighted means (maximum 5). Throwaway script, not kept. Standard-library `random.Random`, seed 4. Random weights: a fresh `random.Random(4)`, 20,000 draws, each `[r.expovariate(1.0) for each criterion in table order]` normalised. Cell shifts: a fresh `random.Random(4)`, 20,000 draws, for each option in table order and each criterion in table order `r.choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. A tie among leaders shares the draw equally; totals are rounded to 9 decimals; shares are to one decimal place, rounded half up from the exact counts. Sweeps run each weight from 0 to 1 in steps of 0.00001, the others rescaled in proportion. PC's cells are derived (section 3) and then shifted as printed.

## 3. The write side

**SL-1, Slack.** (a) *Add-only, the key in metadata*: every actuation is a new post carrying byoo's key in `metadata`; before any resend the adapter reads recent history with `include_all_metadata` and posts only if the key is absent. (b) *Check, then write*: read the message, `chat.update` on a match. (c) *One actuator per channel, updating only its own posts*: byoo's writes to a channel go through one hookup, and no other token can update its posts [S-UP]. (d) *Unconditional, sent once*: a lost reply is cannot be determined (C-B1.14, C-B5.30).

| | a | b | c | d |
|---|---|---|---|---|
| W1 | 4: nothing is overwritten, so an outside value always remains (C-B1.2's test), but a post is not refused when another record the check read has moved | 3: a window between the read and the update | 4: no other token can change the post between read and update, and a deletion makes the update fail; other records the check read are unguarded, as in (a) | 2: no check; an update overwrites what is there |
| W2 | 4: the key returns in history and in `message_metadata_posted` events [S-PM], searched before a resend; a window between search and post | 3: no key; sent once | 3: as (b) | 3: as (b) |
| W3 | 4: `channel` and `ts` returned for done [S-PM]; a reading carrying the key observes a late one; no mismatch from the platform | 3: done with `ts`; a mismatch only from byoo's read | 3: done with `ts`; a deletion's error read as mismatch | 2: done only; no mismatch ever found |
| W4 | 3: a history scope on the actuator, and metadata "accessible to any app or user in the workspace" [S-PM] | 4: `chat:write` and a history scope | 5: `chat:write`, one hookup per channel, bounded by membership | 4: `chat:write` |
| W5 | 4: documented metadata and history arguments | 5: documented methods | 4: the guard is an error-table rule | 5: documented |
| **Total** | **3.80** | **3.50** | **3.80** | **3.05** |

Robustness: (a) and (c) tie at 3.80. Sweeps: (a) leads with W2 or W3 above 0.2, (c) with W4 above 0.2; W1 moves neither; (b) leads with W5 above 0.34616. Weights (counts 9,863; 2,456; 7,681; 0): a 49.3%, b 12.3%, c 38.4%, d 0.0%. Shifts (9,636 1/6; 2,604 5/6; 7,547; 212): a 48.2%, b 13.0%, c 37.7%, d 1.1%. **Default confirmed**: (a) for new posts, (c) where a post must be updated. Which leads turns on section 5: with (a)'s W1 at 5, (a) 4.05 leads; at 3, (c) leads.

**GH-2, GitHub.** (a) *Contents only*: files through the contents `PUT` with the blob `sha`, the key in the commit message. (b) *The key in the body*: an issue or comment carries the key in a hidden marker, listed before a resend. (c) *Accept a repeat*, each reported as its own actuation (D-3's). (d) *Unconditional, sent once*.

| | a | b | c | d |
|---|---|---|---|---|
| W1 | 5: a stale `sha` is refused with 409 and nothing is written [G-CT] | 3: a comment overwrites nothing, an issue edit overwrites unguarded [G-BP] | 2: no check | 2: no check |
| W2 | 5: a resend after success carries a `sha` no longer current and is refused, so it acts once; the commit's key shows it was byoo's | 4: a key found in a listing stops a resend; a window remains | 1: a resend acts twice | 3: sent once |
| W3 | 5: the new commit and content `sha` on done; 409 a mismatch [G-CT] | 3: the created object; no mismatch | 2: two receipts for one move | 3: the created object |
| W4 | 5: Contents write on named repositories | 4: Issues write, with reads to list | 4: Issues write | 4: Issues write |
| W5 | 5: documented | 4: the marker is byoo's convention | 5 | 5 |
| **Total** | **5.00** | **3.55** | **2.65** | **3.25** |

Robustness: (a) leads in every sweep (at W5's weight 1.0 it ties (c) and (d)). Weights (20,000; 0; 0; 0): a 100.0%. Shifts (19,931; 68; 0; 1): a 99.7%, b 0.3%, c 0.0%, d 0.0%. **Default confirmed**: (a) where the game's writes can be files, (b) otherwise. What (a) cannot reach, issues and comments, no cell scores; it is the condition on the default.

**GD-1, Google Drive.** (a) *Through Google's MCP server*: `update_file` or `upload_file_revision` with the `etag` read [D-MU]. (b) *Check `version`, then `files.update`*. (c) *New files only, the key in `appProperties`*, searched by `appProperties has` before a resend [D-SF]. (d) *New files only, with pre-generated IDs* [D-UP, D-GI].

| | a | b | c | d |
|---|---|---|---|---|
| W1 | 5: FAILED_PRECONDITION if the file changed since the `etag` [D-MU] | 3: a window | 4: add-only, as SL-1 (a) | 4: add-only |
| W2 | 4: no key, idempotent hint false, but a resend after success carries a stale `etag` and fails, so it acts once; not 5 as GH-2 (a), because nothing byoo writes tells its own earlier write from another's after the refusal (the revision names the signed-in user, who may be a person), where GitHub's commit message carries byoo's key | 3: no key; sent once | 4: a key search before a resend; a window, and `incompleteSearch` on a large corpus [D-SF] | 5: a retry after success returns 409 and makes no duplicate [D-UP] |
| W3 | 5: the File with its new `etag`, or the Revision's `fileEtag`; FAILED_PRECONDITION apart | 3: the File with `version`; a mismatch only from byoo's check | 4: the File; the key readable in the changes feed | 4: the File; a 409 on resend read as an earlier done, confirmed by `files.get` |
| W4 | 2: hosted by Google, acting as the signed-in user, bounded by Google's and the administrator's settings (`platforms.md`, D-B1) | 4: the custodian's OAuth client, `drive.file` | 4: as (b) | 4: as (b) |
| W5 | 3: a tool reference, no release stage or date on the server's page | 5: documented | 4: documented, results may be incomplete | 4: documented, but not for most Google Workspace types |
| **Total** | **3.90** | **3.50** | **4.00** | **4.20** |

Robustness: (d) leads by 0.20 over (c). Sweeps: (a) leads with W1 above 0.42308 or W3 above 0.38462, or W4 below 0.05883; (b) with W5 above 0.5; at W2's weight 0, (c) ties (d). Weights (4,398; 1,636; 0; 13,966): a 22.0%, b 8.2%, c 0.0%, d 69.8%. Shifts (1,997 5/6; 579 1/6; 6,760 1/2; 10,662 1/2): a 10.0%, b 2.9%, c 33.8%, d 53.3%. **Default revised**: D-3's was (a) where the hosted server is acceptable, else (c). Now (d) for new files of the types it covers; (a) for updates of existing files where the custodian accepts the hosted server; (c) for new Google Workspace files; never (b). D-3's call for Drive's actuation (wrap D-B1, else D-C under (c)) becomes: wrap D-C under (d) first, D-B1 for updates; reported to the PM for D-4.

**PC, the C-B1.2 precondition across Slack and Drive.** From D-2's section 7, with the pre-generated ID added: (a) *check then write on both* (SL-1 b, GD-1 b); (b) *Drive through its MCP server, Slack checked* (SL-1 b, GD-1 a); (c) *only records byoo writes* (SL-1 a, GD-1 d); (d) *Slack add-only, Drive's updates through its MCP server and its creates by pre-generated ID* (SL-1 a; GD-1 a and d, each criterion at the weaker of the two). Each cell is the mean of the Slack and Drive cells above, rounded half up, so no new judgement enters.

| | a | b | c | d |
|---|---|---|---|---|
| W1 | 3: (3, 3) | 4: (3, 5) | 4: (4, 4) | 4: (4, 4) |
| W2 | 3: (3, 3) | 4: (3, 4) | 5: (4, 5) | 4: (4, 4) |
| W3 | 3: (3, 3) | 4: (3, 5) | 4: (4, 4) | 4: (4, 4) |
| W4 | 4: (4, 4) | 3: (4, 2) | 4: (3, 4) | 3: (3, 2) |
| W5 | 5: (5, 5) | 4: (5, 3) | 4: (4, 4) | 4: (4, 3) |
| **Total** | **3.50** | **3.80** | **4.20** | **3.80** |

Unrounded, the means give c 4.00, b 3.70, d 3.625, a 3.50: the leader is the same and the margin 0.30, not 0.40. Half-up rounding favours the higher of two platforms, and (d)'s weaker-of-the-two step for Drive is a judgement, not a mean.

Robustness: (c) leads by 0.40; only W5 above 0.5 moves it, to (a); at weight 1.0 of W1 or W3, (b), (c) and (d) tie, and of W4, (a) and (c). Weights (1,636; 0; 18,364; 0): a 8.2%, c 91.8%. Shifts (696; 3,743; 11,697 1/6; 3,863 5/6): a 3.5%, b 18.7%, c 58.5%, d 19.3%. **Default**: (c), with (d)'s Drive updates where a game must update an existing file. D-2 named no default (what C-B1.2 means is his); the trade's leader is stated, not decided. Read and not weighed: refusing every write where the platform has no precondition, which meets C-B1.2 by giving up Slack's actuation (section 5, option iii).

**The add-only cells, moved.** The add-only options' W1 (SL-1 a, GD-1 c and d) rests on section 5's question, so they were rerun at 3 and at 5. At 3: SL-1 (c) 3.80 leads (a) 3.55; GD-1 (d) 3.95, (a) 3.90; PC (c) 3.95, (b) 3.80. At 5: SL-1 (a) 4.05; GD-1 (d) 4.45; PC (c) 4.45. Only SL-1's leader changes.

## 4. The read side

**SL-2, Slack.** (a) *Events, with catch-up* from `conversations.history` after the last `ts` over any gap, a deletion in a gap read as cannot be determined. (b) (a) *with Delayed Events on*. (c) *Polling* `conversations.history` only. (d) *Events with Delayed Events, no catch-up*.

| | a | b | c | d |
|---|---|---|---|---|
| R1 | 4: missed messages recovered by `oldest` and `cursor` [S-CH]; a deletion or edit in a gap declared; events over two hours late dropped by default [S-EV] | 5: hourly retries for 24 hours leave only longer outages, still declared | 2: deletions not documented as seen, edits only as current state, at the poll's delay | 3: a gap over 24 hours is lost without a word |
| R2 | 4: each event with `event_id`, `event_time` and the message's `ts`; catch-up collapses edits | 4: as (a) | 3: a current state per poll | 4: as (a) |
| R3 | 5: history read only; the Request URL is the custodian's | 5 | 5 | 5 |
| R4 | 5: documented | 5: a documented option | 3: an unlisted app gets 1 request a minute [S-CH] | 5 |
| **Total** | **4.45** | **4.80** | **3.15** | **4.10** |

Robustness: (b) leads in every sweep (at R1's weight 0 it ties (a) and (d)). Weights (0; 20,000; 0; 0): b 100.0%. Shifts (5,743 1/3; 12,889 1/3; 0; 1,367 1/3): a 28.7%, b 64.4%, c 0.0%, d 6.8%. **Default confirmed**: D-3's (a) with (b) on, which is (b) here.

**GH-1, GitHub.** (a) *Webhooks, reconciled by ETag reads*: each reading keyed by `X-GitHub-Delivery`, a conditional `GET` finding what a lost delivery missed, a gap it cannot close read as cannot be determined. (b) *Webhooks, failed deliveries listed and redelivered* [G-FD, G-RD]. (c) *Polling with ETags* only. (d) *Webhooks, with the events API as catch-up*.

| | a | b | c | d |
|---|---|---|---|---|
| R1 | 4: a lost delivery's change found at the next read, as a state, so changes between reads collapse; gaps declared | 5: each failed delivery of the past 3 days redelivered as itself; older gaps declared | 3: changes only at the poll, collapsed | 3: not for real-time use, 300 events at most |
| R2 | 4: deliveries alone, reconciled readings collapsed | 5: every event its own delivery | 3: a state per poll | 4: each event with its own id and time |
| R3 | 5: read permissions; the webhook installed once by the custodian | 2: redelivery needs admin access to the repository [G-RD], a write power on the reading side | 5 | 5 |
| R4 | 5: documented | 5: documented | 5: a 304 costs no primary rate limit when authorised [G-BP] | 3: documented as not for real-time use |
| **Total** | **4.45** | **4.25** | **3.90** | **3.70** |

Robustness: (a) leads by 0.20. Sweeps: (b) leads with R1 above 0.45834, R2 above 0.33334, or R3 below 0.19643. Weights (11,259; 8,741; 0; 0): a 56.3%, b 43.7%. Shifts (12,888; 4,346 1/6; 1,699 2/3; 1,066 1/6): a 64.4%, b 21.7%, c 8.5%, d 5.3%. **Default confirmed**, narrowly: (b) buys whole events at the price of an admin permission on the reading side, the P-3 finding D-3 records for Activepieces' triggers.

**GD-2, Google Drive.** (a) *Push as the signal, a schedule as the floor*: each notification prompts `changes.list` from the saved token, channels renewed before they expire, and a scheduled `changes.list` besides. (b) *The schedule only*. (c) *Push only*, renewed, no floor.

| | a | b | c |
|---|---|---|---|
| R1 | 5: no change the feed holds is lost, and a lost notification waits only for the floor | 4: no loss, but seen only at the schedule | 4: a lost notification (no guarantee stated [D-PU]) delays a change to the next signal |
| R2 | 4: each change entry with its `time`; a file's state between reads collapses (`layers.md`, section 1, C) | 4: as (a) | 4: as (a) |
| R3 | 5: read scopes; the push address is the custodian's | 5 | 5 |
| R4 | 5: documented | 5 | 5 |
| **Total** | **4.80** | **4.45** | **4.45** |

Robustness: (a) leads in every sweep (at R1's weight 0 all three tie). Weights (20,000; 0; 0): a 100.0%. Shifts (10,634; 4,717 1/2; 4,648 1/2): a 53.2%, b 23.6%, c 23.2%. **Default confirmed.**

## 5. A point for him (R-15): does an add-only write meet C-B1.2?

C-B1.2 says a write "carries the tokens its check read" and is refused on a mismatch of any; C-B1's Interface says the write carries "the token the check read for every record in the write's scope". A post to a channel, or a new file, creates a record: there is nothing to overwrite, and the outside value always remains, as C-B1.2's test asks. But if the check read other records (the thread's last message, a folder's contents), the platform will not refuse the post when one of them has moved. The options:

- **(i) Yes.** A new record's scope is the record alone, its token read as absent; a write is refused if byoo's key is already there. Add-only writes meet C-B1.2, with a window only for byoo's own resend (SL-1 a, GD-1 c), or none (GD-1 d). That refusal is byoo's own search for SL-1 (a) and GD-1 (c); only Drive's 409 on a pre-generated ID is the platform's.
- **(ii) No.** The tokens are every record the check read. An add-only write on Slack or Drive then has C or E's window like any other, recorded as the platform's limit (D-1's anchor 3).
- **(iii) Only where a platform refuses.** A hookup affords only the writes its platform refuses on a token, so Slack gets no actuator and Drive writes only through its MCP server or by pre-generated ID.

C-B1.2's last sentence bears on all three: "An identity passed with a write adds no way round a token." byoo's key in Slack's metadata and Drive's pre-generated ID are identities, so under (i) they may stand as the new record's token only if an absent record's token is a token at all; under (ii) and (iii) they settle a repeat and never a stale check.

Effect, not a choice: SL-1's leader is (c) under (ii) and (a) under (i) (section 3); GD-1's and PC's leaders hold under all three; S9's recommendation holds under all three (section 6). Not decided here.

## 6. S9 re-trade on this evidence

**The evidence.** E1: Slack's posts and updates take no precondition and no documented key [S-PM, S-UP]. E2: Drive API v3's `files.update` takes no precondition and the File has no `etag`; only the hosted MCP server's tools take one [D-FU, D-FR, D-MU]. E3: GitHub supports no conditional write but the contents `sha` and no key on any write [G-BP, G-CT]. E4, found here, narrowing D-3's "no idempotency key": Drive's pre-generated IDs make a repeated upload act once, for the file types they cover [D-UP]. On two of three platforms most writes are therefore unconditional at the platform, and only Drive's creates have a documented once-only form.

**Cells moved, with reasons.**

- **Criterion 1, A, B and C: 5 to 4.** The 5 rested on `tests/support/world.py::Actuator._stale`, an emulated actuator that refuses on a token. At the three platforms that refusal exists for GitHub's contents and Drive's MCP writes only (E1 to E3); elsewhere byoo's adapter checks then writes. The token, the whole-scope refusal and the stale test at the point of use stay own code (C-B1.6, C-B5.14); "a mismatch writes nothing" fails at the platform. At 3 instead, the order holds (below).
- **Criterion 1, G: 3 to 2.** G's 3 credited `resourceVersion` enforced by the API server; that is the cluster's rule over its own objects. No platform takes a `resourceVersion` or an `If-Match` on a write (E1 to E3), so G reaches them only by a check before writing, where D and E sit.
- **Criterion 2, D: 3 to 2.** D's cell read Temporal's retries with idempotency "enforced by the external service"; none of the three documents a key for these writes (E1 to E3), so a retried activity whose first attempt acted and timed out acts again. E4 covers Drive's creates only.

**Cells not moved.** Criterion 2 of A, B and C: the identity is spent before actuation, a repeat never reaches the actuator (`never_replayed`), and byoo never resends; a lost receipt leaves the move queued with status unknown (C-B5.30, C-B5.16). A platform key would let the adapter resend and settle a lost reply, which is W2 in the gap trades, not S9's criterion 2. Criterion 1 of D, E and F already scored the precondition as own code or absent. Criterion 2 of E (byoo's own implementation of the draft), F (a delivery's identifier, on the receipt side) and G (already no identity).

| Criterion (weight) | A | B | C | D | E | F | G |
|---|---|---|---|---|---|---|---|
| 1 (0.20) | 5 → **4** | 5 → **4** | 5 → **4** | 2 | 2 | 1 | 3 → **2** |
| 2 (0.15) | 4 | 5 | 3 | 3 → **2** | 4 | 3 | 2 |
| 3 (0.20) | 4 | 5 | 3 | 3 | 3 | 3 | 2 |
| 4 (0.20) | 3 | 4 | 2 | 3 | 1 | 1 | 3 |
| 5 (0.15) | 5 | 4 | 3 | 1 | 4 | 4 | 1 |
| 6 (0.10) | 2 | 2 | 2 | 4 | 3 | 3 | 4 |
| **Total, old → new** | 3.95 → **3.75** | 4.35 → **4.15** | 3.10 → **2.90** | 2.60 → **2.45** | 2.70 | 2.35 | 2.45 → **2.25** |

**Robustness, rerun** by S9's method paragraph (seed 4; the old counts reproduce exactly). Sweeps here by steps of 0.00001.

| | Old (as S9 prints it) | New |
|---|---|---|
| Lead | B 4.35 over A 3.95 (0.40) | B 4.15 over A 3.75 (0.40) |
| Criterion 5's flip | above 0.393, A | above 0.39286, A (unchanged) |
| Criterion 6's flip | above 0.520, D | above 0.51352, D |
| Criteria 1 to 4 | none; at criterion 1's weight 1.0, A, B and C tie | the same |
| Random weights | A 12.5% (2,501), B 84.6% (16,929), D 2.1% (410), E 0.1% (28), G 0.7% (132) | A 12.4% (2,487), B 84.7% (16,932), D 2.6% (518), E 0.3% (63), G 0.0% (0) |
| Cell shifts | A 21.3% (4,265 5/6), B 78.6% (15,714 5/6), C 0.1% (19 1/3) | A 23.4% (4,672 5/6), B 76.4% (15,271 5/6), C 0.2% (48 1/2), E 0.0% (6 5/6) |

With A, B and C at 3 on criterion 1 instead: B 3.95, A 3.55, C 2.70, E 2.70; criterion 6's flip above 0.48572; weights B 83.8% (16,750); shifts B 76.2% (15,245 2/3). **The recommendation (B) does not flip**: the platforms' gap costs every own-code option the same point, and B's lead over A rests, as before, on criterion 4. Nothing is marked for the packet as a flip; the rescore goes to the PM as evidence for the design record's keeper. The gap defaults (GH-2 a, GD-1 d and a, SL-1 a) restore the platform's refusal for the writes they cover.

## 7. A lean, looked for, and what would reopen

- **Towards own code.** The gap options are all byoo's adapter over the platforms' APIs, except GD-1 (a), Google's hosted server, whose W4 of 2 is D-1's anchor for a hosted service the custodian does not run, applied as in D-2. At W4 below 0.05883 it leads GD-1.
- **For the new option.** GD-1 (d) rests on one page [D-UP]; if a reviewer reads the 409 as undocumented for `files.create` without upload, its W2 falls to 4 and (d) ties (c) at 4.00, still ahead of (a).
- **Reopen.** SL-1 on his answer to section 5. GH-1 (b) if the custodian grants admin access to the reading hookup, or R1 weighs above 0.458. GD-1 (a) if Google publishes a release stage and lets the custodian bound the server. S9 if a platform documents a key or a precondition for every write (criterion 1 back to 5 for A, B and C).

## 8. Sources

Read on Fri 01 Jan 2027 for this unit:

- [S-PM] https://docs.slack.dev/reference/methods/chat.postMessage; [S-UP] https://docs.slack.dev/reference/methods/chat.update; [S-EV] https://docs.slack.dev/apis/events-api/; [S-CH] https://docs.slack.dev/reference/methods/conversations.history.
- [G-BP] https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api; [G-FD] https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries; [G-RD] https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/redelivering-webhooks.
- [D-FU] https://developers.google.com/workspace/drive/api/reference/rest/v3/files/update (read by U3, `platforms.md` [DAPI]); [D-FR] https://developers.google.com/workspace/drive/api/reference/rest/v3/files; [D-MU] https://developers.google.com/workspace/drive/api/reference/mcp/tools_list/update_file; [D-UP] https://developers.google.com/workspace/drive/api/guides/manage-uploads, "Use a pre-generated ID to upload files"; [D-GI] https://developers.google.com/workspace/drive/api/reference/rest/v3/files/generateIds; [D-SF] https://developers.google.com/workspace/drive/api/guides/search-files; [D-PU] https://developers.google.com/workspace/drive/api/guides/push.
- Carried from D-3 as read there the same day: [G-CT] https://docs.github.com/en/rest/repos/contents; GitHub's events API limits and the changes feed (`platforms.md`, [GAPI], [DAPI]).
- byoo: `platforms.md`, `layers.md` (at `WP34-U2`), `README.md` (D-1); `notes/mission-3/design/trade-studies/actuator.md`; `notes/mission-2/architecture/contracts/bindings.md` (C-B1.2, C-B1.14 to C-B1.16, the Interface); `adapter.md` (C-B5.26 to C-B5.28, C-B5.30); `notes/mission-3/research/reuse/recommendation.md`, section 1 (P-3); `notes/mission-3/research/hookups.md`, the actuator entry.
