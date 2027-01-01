# WP34-U2: trace of the layer trade

The unit writes D-2, `notes/mission-3/research/hookup-layer/layers.md` (G2, G4; R-3 to R-5, R-8), under `work-packages/briefs/wp34-common.txt` and `work-packages/briefs/wp34-u2-brief.txt`, following D-1 (`README.md`) unchanged. Worked in the worktree `WP34-U2`, on branch `WP34-U2` from dev at `ddc894320` (D-1 merged), on Fri 01 Jan 2027; times taken from `TZ=America/New_York date`: evidence read by 02:27, the trade run at 02:30, the checks at 02:33.

**No private or confidential source was opened, and nothing was run.** The confidential KOI-net specification and the private repository that holds it were not opened; the koi-net README's link to a specification was not followed, nor the link to the `koi` collection repository. No DSG repository beyond the public ones listed below was opened, and none was read through an authenticated client: the GitHub API was called without a token. No private read bears on any cell. No candidate's code, and no code from any clone, was run; no reference clone was touched; no credential or live workspace was used. The only code run was a throwaway scoring script on the standard library, kept outside the repository and not committed, as `notes/mission-3/design/trade-studies/sensor.md` keeps its own.

## What was read in the repository

`AGENTS.md`; the two briefs; `work-packages/WP34-scope-of-work.md` whole; `work-packages/WP34-decisions.md` (both rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 01:53 (both rows), 01:54, 01:56, and the standing rule of 02:22 as the common brief quotes it; `notes/mission-3/research/hookup-layer/README.md` (D-1) whole; `work-packages/WP34-U1-trace.md`; `notes/mission-2/architecture/contracts/bindings.md`, C-B1's interface and clauses and C-B2.6; `notes/mission-3/research/reuse/recommendation.md`, section 1 (P-3, P-4, P-6); `notes/mission-3/research/hookups.md`, the sensor and actuator entries; `notes/mission-3/research/reuse/roundtrip/prior-art.md` (headings and pattern); `notes/mission-3/design/trade-studies/sensor.md` (criteria, cells, Robustness, Recommendation, as the house form); `docs/vocabulary/glossary.md`, section 8; `scripts/vocabulary-prose-terms.txt`.

## Public sources, each read on Fri 01 Jan 2027

| Source | Reason | Result |
|---|---|---|
| https://api.github.com/orgs/DynamicalSystemsGroup/repos (no token) | the public KOI-net list | 81 public repositories; 17 named for KOI, among them koi-net, the template, the coordinator, the Slack, GitHub and HackMD sensor nodes, the Slack bridge, the GitHub and HackMD processors, the Obsidian manager |
| https://github.com/DynamicalSystemsGroup/koi-net: README, tree, `pyproject.toml`, `src/koi_net/protocol/{node,edge,event,envelope,knowledge_object}.py`, `api/models.py`, `components/{effector,event_buffer,poller}.py`, three knowledge handlers, `config/koi_net_config.py`; latest commit | criteria 1 to 6 for A | section 1, A; commit `7a4d631b` of 2026-08-06 |
| https://pypi.org/pypi/koi-net/json; PyPI for the Slack sensor, GitHub sensor, Slack bridge and coordinator nodes | maturity | releases in Q1 to Q3 2026, last 2.1.2 of 2026-08-06; Slack sensor 0.1.0 only; GitHub sensor not on PyPI |
| GitHub API: koi-net commits since 2026-01-01 and since 2026-09-01; repository stars and forks | maturity | 127 and 0; 21 stars, 3 forks, 2 open issues |
| https://github.com/DynamicalSystemsGroup/rid-lib, `src/rid_lib/ext/manifest.py` | the manifest's fields | RID, timestamp at generation, SHA-256 of the contents |
| the Slack sensor node: README, `config.py`, `slack_event_handler.py`, `backfiller.py`, `last_processed_ts_handler.py` | criteria 1 to 3 for A | tokens, no scopes named; `conversations.join` on `not_in_channel`; a watermark on backfill |
| the Slack bridge node: `handlers.py`, `config.py`, README | R-4, a public node that acts | `chat_postMessage` per incoming note, no precondition or key |
| the GitHub sensor node: README, `config.py`, `github_client.py`, `ingestion.py` | criterion 3 for A | polls repository metadata and README, compares `updated_at` |
| the node template (README, `custom_handler.py`), the coordinator (README, `handshake_handler.py`), the Obsidian manager's tree, the GitHub and HackMD processors' handlers and the HackMD sensor's client (searched for write calls) | criteria 2 and 6 for A; R-4 | template and local RID types; no platform write found in the processors |
| https://modelcontextprotocol.io/specification/2026-07-28 and its Tools, Authorization and Subscriptions pages; https://modelcontextprotocol.io/extensions/tasks/overview (the old `basic/utilities/subscriptions` page returned 404) | criteria 1 to 6 for B | section 1, B |
| https://github.com/github/github-mcp-server (read in two parts) | B at GitHub | toolsets, `--read-only`, per-tool challenge scopes; lockdown not an authorization boundary |
| https://docs.slack.dev/ai/slack-mcp-server/; https://developers.google.com/workspace/drive/api/guides/configure-mcp-server; the Drive MCP `update_file` reference | B at Slack and Drive | vendor-hosted; admin controls; Drive's `etag` precondition |
| https://docs.slack.dev/apis/events-api/; https://docs.slack.dev/reference/scopes | C at Slack | three retries then hourly with Delayed Events; no replay; granular scopes, `channels:join` |
| https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries; `/en/rest/repos/contents`; `/en/apps/creating-github-apps/registering-a-github-app/choosing-permissions-for-a-github-app` | C at GitHub | no automatic redelivery, listable and redeliverable; `sha` required to update; permissions read or write, minimum advised |
| https://developers.google.com/workspace/drive/api/guides/manage-changes; `/reference/rest/v3/files/update`; `/guides/api-specific-auth` | C at Drive | page-token feed; no documented precondition on update; `drive.file` narrowest |
| a web search for an If-Match precondition on Drive v3 `files.update` | whether Drive REST writes can be conditional | no official statement found; it pointed to the MCP `update_file` page, then read |
| GitHub API releases for activepieces, python-slack-sdk, google-api-python-client, PyGithub, github-mcp-server | maturity | per quarter as section 1 gives |
| https://camel.apache.org/components/next/slack-component.html, `google-drive-component.html`, https://camel.apache.org/releases/, https://camel.apache.org/community/user-stories/ | D | section 1, D |
| https://www.activepieces.com/docs/build-pieces/piece-reference/triggers/polling-trigger; `/building-pieces/piece-definition`; a web search on its pieces framework | D | five-minute polls with dedupe; `npm run cli pieces create` |
| https://nifi.apache.org/components/ for `ConsumeSlack`, `PublishSlack` (read twice, for its properties), `ListGoogleDrive`, `PutGoogleDrive` | the fix round: NiFi read as D's third framework (`WP34-decisions.md`, 02:34) | section 1, D; NiFi above Camel on criteria 3 and 4; no settable rate on `PublishSlack`, so criterion 2 stays 3 |
| GitHub API for apache/nifi (bundles, Drive processors, Slack bundle tree, tags), https://nifi.apache.org/download/; StackStorm/st2, StackStorm-Exchange's Slack and GitHub packs; kestra-io/kestra and plugin-googleworkspace | R-4, beyond D-1's list | section 6 |

## Calls made, with their reasons

1. **D's cells rest on Camel** where the two kept frameworks differ, because a cell mixing frameworks would describe a layer nobody runs; Camel is the stronger on maturity, and Activepieces reached no higher cell on the pages read.
2. **PyGithub for C at GitHub**, as the most used of the third-party libraries GitHub's docs list (D-1 left the choice to D-2); its licence, LGPL-3.0, is OSI-approved.
3. **C and E share criteria 1 to 6**, as D-1 defines build (only the client code's owner differs); E's maturity is 3, own client code over mature APIs.
4. **KOI-net's signed source** is noted but rewarded only within criterion 3's source label, since C-B1.9 leaves any proof of a source to the custodian and D-1 has no criterion for it (R-2: no criterion added).
5. **NiFi** passes D-1's framework rule and is missing from D-1's list. It is not scored here (that would change D-1's candidate set without a recorded decision, R-2); `layers.md` gives the margin D would need, and it is reported to the PM.
6. **The gap at C-B1.2** (Slack and Drive REST writes have no precondition) is named with three alternatives in `layers.md` section 7 and reported to the PM for D-3, D-4 and his review, as the standing rule of 02:22 asks; it bears on a contract's meaning, so it is his.
7. **Past trades.** No evidence here bears on the thirteen studies or WP32's engine enough to reopen one; the actuator entry of `hookups.md` already takes the conditional write from RFC 9110 and Kubernetes, and the platform limits found here belong to the gap above.
8. **The fix round (02:36).** NiFi joins D's set by the recorded call of 02:34; D takes the best framework's cell, cell by cell, and the trade is shown at both sets (D 3.00, then 3.32; C first at both). The first reading gave NiFi 4 on criterion 2 for a rate bound; its property list shows no settable rate, so it stays 3. The lean of criteria 3, 5 and 6 toward C and E is stated with its sensitivity, not corrected. Camel's 2026 core releases counted again: 25.
9. **Words.** "Rules" for KOI-net's node rules, "MCP" for the other; file paths that hold a section 8 word are names, not prose; "score" only for the trade's numbers.

## Checks

```
$ uv run --frozen ruff format --check notes/mission-3/research/hookup-layer
2 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer
vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.39s
```
