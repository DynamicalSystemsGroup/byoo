# The hookup layer: the platforms

WP34's deliverable D-3 (`work-packages/WP34-scope-of-work.md`; G3, G4; R-4, R-5, R-7, R-11), written by unit U3 under `work-packages/briefs/wp34-common.txt` and `wp34-u3-brief.txt`. For Slack, GitHub and Google Drive, in that order, it names each candidate's concrete component (D-1, `README.md`, section 2), gives its powers table in D-1's form (section 7), lists the findings, and makes a call per platform. It scores no layer: the layer trade is D-2's (`layers.md`), and D-4 reconciles the two. The trace is `work-packages/WP34-U3-trace.md`. Words are the glossary's (`docs/vocabulary/glossary.md`).

**How it was read.** Code and manifests only: nothing was run, no live workspace was touched and no credential was used (R-7). Every component here needs a credential or a workspace to exercise, so each row is judged from its documentation and code alone (default 5). Every page and repository below was read on Fri 01 Jan 2027; a repository is cited at the commit read, a file by its path and line there. No claim rests on a private read (R-4, R-6).

**The words of the calls.** *Adopt*: the component serves as the hookup as it stands. *Wrap*: byoo's thin adapter, bound as a plugin (C-B1), around an existing component (a client library, a server or a node). *Build*: byoo's own adapter on the platform's HTTP API. A call may differ by side (default 6): readings, and actuation with its receipts.

## Sources, by key

Repositories, each at the commit read:

- **[KSS]** KOI-net Slack sensor node, https://github.com/DynamicalSystemsGroup/koi-net-slack-sensor-node at `b88e12a0bb` (2026-05-14); MIT; version 0.1.0 in `pyproject.toml`.
- **[KSB]** KOI-net Slack bridge node, https://github.com/DynamicalSystemsGroup/koi-net-slack-bridge-node at `789cc82294` (2026-05-14); MIT.
- **[KGS]** KOI-net GitHub sensor node, https://github.com/DynamicalSystemsGroup/koi-net-github-sensor-node at `9d3191dd6e` (2026-05-14); MIT. Read from a local clone by `git --git-dir show`, whose head equals the public head.
- **[KGP]** KOI-net GitHub processor node, https://github.com/DynamicalSystemsGroup/koi-net-github-processor-node at `e6d9f51b41` (2026-05-14); MIT.
- **[ARC]** MCP's archived reference servers, https://github.com/modelcontextprotocol/servers-archived at `9be4674d1d` (archived; last pushed 2025-05-28); MIT; `src/slack`, `src/github`, `src/gdrive`.
- **[GHM]** GitHub's MCP server, https://github.com/github/github-mcp-server at `abadc771cd` (v2.4.2, 2026-12-22); MIT; its `README.md` and `docs/server-configuration.md`.
- **[AP]** Activepieces, https://github.com/activepieces/activepieces at `8fc319b517` (2026-12-31; release 0.95.0 of 2026-12-14); pieces under `packages/pieces/community/`: `slack` 0.24.8, `github` 0.12.6, `google-drive` 0.15.0.

Pages:

- **[SMCP]** Slack's MCP server, https://docs.slack.dev/ai/slack-mcp-server/.
- **[SAPI]** Slack's method pages, https://docs.slack.dev/reference/methods/ followed by the method's name (for example `chat.postMessage`); the Events API, https://docs.slack.dev/apis/events-api/; the `message.channels` event, https://docs.slack.dev/reference/events/message.channels; message metadata, https://docs.slack.dev/messaging/message-metadata/; the app manifest, https://docs.slack.dev/reference/app-manifest/.
- **[CAMS]**, **[CAMG]**, **[CAMD]** Apache Camel's Slack, GitHub2 and Google Drive component pages, https://camel.apache.org/components/next/slack-component.html, https://camel.apache.org/components/next/github2-component.html, https://camel.apache.org/components/next/google-drive-component.html (Camel 4.24.0, 2026-12-02, per D-1).
- **[GAPI]** GitHub's REST pages: contents, https://docs.github.com/en/rest/repos/contents; fine-grained permissions, https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens; best practices (conditional requests), https://docs.github.com/en/rest/using-the-rest-api/best-practices-for-using-the-rest-api; repository webhooks and their deliveries, https://docs.github.com/en/rest/repos/webhooks; events, https://docs.github.com/en/rest/activity/events; webhook payloads, https://docs.github.com/en/webhooks/webhook-events-and-payloads; failed deliveries, https://docs.github.com/en/webhooks/using-webhooks/handling-failed-webhook-deliveries.
- **[DMCP]** Google's Drive MCP server, https://developers.google.com/workspace/drive/api/guides/configure-mcp-server, and its tool reference, https://developers.google.com/workspace/drive/api/reference/mcp/tools_list/update_file and `.../upload_file_revision`.
- **[DAPI]** Drive API: scopes, https://developers.google.com/workspace/drive/api/guides/api-specific-auth; changes, https://developers.google.com/workspace/drive/api/guides/manage-changes and https://developers.google.com/workspace/drive/api/reference/rest/v3/changes; push, https://developers.google.com/workspace/drive/api/guides/push; `files.update`, https://developers.google.com/workspace/drive/api/reference/rest/v3/files/update; the File resource, https://developers.google.com/workspace/drive/api/reference/rest/v3/files.
- **[REG]** The MCP Registry's search, `https://registry.modelcontextprotocol.io/v0/servers?search=<term>` (all pages).
- The client libraries, their versions and licences are D-1's (section 2, candidate C): python-slack-sdk v3.53.0, PyGithub v2.11.0 (LGPL-3.0), google-api-python-client v2.204.1.

## 1. Slack

### The components

- **A. KOI-net.** Two public nodes touch Slack. The sensor node [KSS] reads messages; the bridge node [KSB] posts to a channel, so it is a **public KOI-net node that acts on a platform**, an actuator by its powers, though not labelled one (its README is the node template's, with no text of its own). The search for further nodes (the organisation's public list, https://github.com/orgs/DynamicalSystemsGroup/repositories, and GitHub's repository search for `koi-net`, `koi slack` and `koi actuator`) found no other Slack node and no node labelled an actuator.
- **B. MCP.** Slack's own hosted server [SMCP] (the endpoint `https://mcp.slack.com/mcp`; no version or date on the page), and the archived reference server [ARC] `src/slack`. The registry [REG] returns 35 distinct server names for `slack`, none published by Slack; they are third-party and are not given rows (below).
- **C. SDK and API.** byoo's adapter over python-slack-sdk, with the Web API for reads and writes and the Events API for unasked changes [SAPI].
- **D. Frameworks.** Camel's Slack component [CAMS]; Activepieces' Slack piece [AP].
- **E. Build.** byoo's adapter over the same Web API and Events API, with its own HTTP client.

### The powers table

| Component | Label | API calls (cited) | Permission scopes (cited) | byoo's class | Each write power: how byoo sees what it did | Each write power: least scope |
|---|---|---|---|---|---|---|
| **S-A1** [KSS], Slack | sensor node | Events API `message` (`slack_event_handler.py` L24); `conversations.history` (`backfiller.py` L79), `conversations.replies` (L122, `dereference.py` L31), `conversations.list` (`backfiller.py` L63), `team.info` (L52), `conversations.info`, `users.profile.get`, `users.info` (`dereference.py` L40, L48, L51); **`conversations.join`** on a `not_in_channel` error (`backfiller.py` L43) | No manifest in the repository; a bot token and signing secret from the environment (`config.py` L18 to L20). The methods need `channels:history` (and `groups:`, `im:`, `mpim:history`), `channels:read`, `team:read`, `users:read`, `users.profile:read`, and **`channels:join`** for the join [SAPI] | **both**: reads, and one write (the bot makes itself a member of a channel) | No receipt: the join's response is not kept and the read is retried (`backfiller.py` L43 to L44). A reading of `conversations.info` or the member list would observe it | `channels:join`, held only while the custodian permits joins; none if the custodian adds the bot to each allowed channel itself |
| **S-A2** [KSB], Slack | bridge node (template README) | `chat.postMessage` to one configured channel, for each note bundle received (`handlers.py` L27 to L30) | A bot token from the environment (`config.py` L14); `chat:write` [SAPI] | **actuator** | No receipt: the call's return (`ts`, `channel`) is dropped (`handlers.py` L27); no key is sent. A reading of the channel's history would observe the post | `chat:write`, with the bot a member of that channel only |
| **S-B1** Slack's MCP server, Slack | MCP server | Tools to search, read channel history and threads, reactions, pins, canvases, files, lists, users; tools to send and schedule messages, create conversations, add reactions, pin, create canvases, upload files, write lists and to-dos [SMCP] | User-token scopes per tool, among them `search:read.*`, `channels:history`, `chat:write`, `channels:write`, `reactions:write`, `pins:write`, `canvases:write`, `files:write`, `lists:write`, `todos:write` [SMCP]; tools are limited by the scopes the client app requests; no read-only mode is documented | **both** | Return payloads of write tools are not documented [SMCP]; no key. A read tool (channel history) would observe a post | `chat:write` alone for posting; a custodian's client app can request only it |
| **S-B2** [ARC] `src/slack`, Slack | MCP server (archived) | `conversations.list`, `conversations.info`, `conversations.history`, `conversations.replies`, `users.list`, `users.profile.get`; `chat.postMessage` (twice: post and thread reply), `reactions.add` (`index.ts` L238 to L375) | Bot scopes `channels:history`, `channels:read`, `chat:write`, `reactions:write`, `users:read`, fixed in `README.md` L75 to L80 | **both** | The platform's response is returned whole to the MCP client (`index.ts` L427 and the like), so `ts` comes back; no key | `chat:write`, `reactions:write` |
| **S-C** python-slack-sdk, Web API and Events API, Slack | client library | As byoo's adapter declares them: reads `conversations.history` with a cursor and `oldest`, `conversations.replies`, the `message.channels` event; writes `chat.postMessage`, `chat.update` [SAPI] | Declared by the custodian's app in its manifest (`oauth_config.scopes.bot`, `settings.event_subscriptions.bot_events`) [SAPI]: `channels:history` for reads and the event; `chat:write` for writes | **both**, as declared | `chat.postMessage` returns `channel` and `ts`, and `metadata` can carry byoo's key, which comes back on `conversations.history` with `include_all_metadata` and on `message_metadata_posted` events [SAPI]. No conditional write and no documented idempotency key exist at the platform (gap SL-1) | `chat:write` for writes; `channels:history` for reads; `message_metadata:read` for the metadata events |
| **S-D1** Camel Slack component, Slack | component (consumer, producer) | Consumer polls `conversations.history` (default every 10 s); producer `chat.postMessage` with a token, or an incoming webhook without one [CAMS] | Consumer: the four `*:history` and four `*:read` scopes; producer: `channels:history` and `chat:write` [CAMS] | **both** (consumer a sensor, producer an actuator) | None: the producer leaves the body unchanged and keeps nothing of Slack's reply [CAMS] | `chat:write` (the page's `channels:history` is not needed to post) |
| **S-D2** [AP] `slack`, Slack | piece (triggers, actions) | Triggers through Activepieces' app-level Events API webhook (`src/lib/triggers/new-message-in-channel.ts` L48); actions that post, update, delete, schedule, join, create, archive, invite and remove (`src/index.ts` L206 on) | One OAuth grant per connection: 29 bot scopes, among them `chat:write`, `channels:manage`, `channels:join`, `files:write`, `usergroups:write` (`src/lib/auth.ts` L48 to L77), and user scopes with `users.profile:write` and `chat:write` (L15) | **both**; each trigger runs under the same write-scoped grant | `chat.postMessage`'s response is returned to the flow (`src/lib/common/utils.ts` L98); no key | `chat:write` for posting; the grant is fixed, so it cannot be narrowed per hookup (gap SL-3) |
| **S-E** byoo's own adapter on the Web API and Events API, Slack | build | As S-C, over HTTP with byoo's client | As S-C | **both**, as declared | As S-C | As S-C |

Third-party MCP servers in the registry (named in the appendix) are not given rows: none is the platform's or a candidate's named component, and choosing one among 35 would rest on no criterion in D-1. Each would be read as S-B2 is if D-2 or D-4 asks for it.

### Findings

- **P-3, a sensor with a write power: S-A1.** Labelled a sensor, it calls `conversations.join` and needs `channels:join`; with no allowed channels configured it lists every channel (`backfiller.py` L62 to L67) and would join each public one it is not in.
- **P-3, a custodian's bound not applied to every reading: S-A1.** Its channel list filters new messages only (`slack_event_handler.py` L35); edits and deletions pass from any channel (L55 to L83). The README says an empty list means all channels; the code drops all new messages then.
- **An unused credential: S-A1.** `SLACK_APP_TOKEN` is required (`config.py` L20) but used by no code read; the events arrive over the HTTP route (`server.py` L16 to L18).
- **An actuator with no receipt: S-A2, S-D1.** The bridge drops the post's return; Camel's producer keeps nothing.
- **No change feed: S-B1, S-B2.** Reads are on request only [SMCP]; a change made while byoo is not asking is seen only by a later read.
- **A grant broader than any one use: S-D2.** Every trigger holds the connection's write scopes.
- **SL-1, gap at the platform: no conditional write and no documented key.** Slack documents no precondition on `chat.update` and no documented idempotency key on `chat.postMessage` (its error table names `client_msg_id`; no argument by that name is documented) [SAPI]; a repeat may post twice, and an update overwrites whatever is there. This holds for every component (C-B1.2, C-B5.26). byoo keeps its own identity for each move (C-B5.26), so a platform key would matter only in the window between a crash and its retry.
- **SL-2, gap at the platform: best-effort events.** The Events API retries three times, drops by default an event more than two hours late, and calls itself best-effort [SAPI]. A message missed is recovered from `conversations.history` after the last `ts`; a deletion missed is not, since a deleted message is absent from the history (C-B1.16).
- **SL-3, gap in S-D2: the fixed grant.** No per-hookup scope.

**SL-1, the alternatives.** (a) *Append-only actuation with the key in metadata*: the actuator only posts, never updates; each post carries the actuation's key in `metadata`; before a repeat, the adapter reads the channel's recent history with metadata and does not post if the key is there. A repeat acts once except in the window between the read and the post; there is no stale overwrite, since nothing is overwritten. (b) *Check, then write*: read the message's current state just before `chat.update` and write only on a match; a window remains (D-1's anchor 3 for criterion 4). (c) *One actuator per channel*, writes serialised through it, so byoo's own writes never race; others' edits still can. Preferred default: (a), with (c) where updates are required, since (a) needs no platform support and keeps the key visible in readings. This is within C-B1.2 and C-B5.26 as written only if a post is treated as a write to a new record; whether that reading holds is a contract question for his review (R-15).

**SL-2, the alternatives.** (a) Events plus catch-up from `conversations.history` after the last `ts` (what S-A1 does), with a deletion missed while disconnected reading as cannot be determined; (b) Slack's Delayed Events option, hourly retries for 24 hours [SAPI], which narrows but does not close the window; (c) polling only, with no events. Preferred default: (a) with (b) switched on, since it is the only one that says what it cannot know.

### The call for Slack

- **Readings: wrap** python-slack-sdk (S-C): the `message.channels` event with catch-up from `conversations.history` by cursor and `ts`, the scopes declared in the custodian's app manifest, read-only. It is the one reading component here with a change feed, a resumable catch-up, and scopes the custodian sets per app. S-A1 holds a write power and applies its bound to new messages only; S-B1 and S-B2 have no change feed; S-D1 polls; S-D2 holds a write grant.
- **Actuation: wrap** python-slack-sdk (S-C) in a separate hookup with `chat:write` only, under SL-1's alternative (a). S-A2 and S-D1 keep no receipt; S-B1 documents none and acts as a user; S-D2's grant is fixed.

## 2. GitHub

### The components

- **A. KOI-net.** The sensor node [KGS] polls repository metadata. The processor node [KGP] indexes GitHub event bundles received from other nodes and makes no call to GitHub; it is listed because it carries a GitHub token setting. No public KOI-net node acts on GitHub (the same searches as for Slack, and `koi github`).
- **B. MCP.** GitHub's own server [GHM] (v2.4.2), and the archived reference server [ARC] `src/github`, whose README points to [GHM]. The registry [REG] lists [GHM] as `io.github.github/github-mcp-server`.
- **C. SDK and API.** byoo's adapter over PyGithub (GitHub lists no official Python library; D-1), with the REST API and webhooks [GAPI].
- **D. Frameworks.** Camel's GitHub2 component [CAMG]; Activepieces' GitHub piece [AP].
- **E. Build.** byoo's adapter over the REST API and webhooks with its own HTTP client.

### The powers table

| Component | Label | API calls (cited) | Permission scopes (cited) | byoo's class | Each write power: how byoo sees what it did | Each write power: least scope |
|---|---|---|---|---|---|---|
| **G-A1** [KGS], GitHub | sensor node | `GET /repos/{owner}/{repo}` (`src/koi_net_github_sensor_node/github_client.py` L22 to L24) and `GET /repos/{owner}/{repo}/readme` (L40 to L42), every 600 s by default (`config.yaml.example`, `github.poll_interval_seconds`); a change is a later `updated_at` than the one stored (`ingestion.py` L145 to L163) | An optional token (`.env.example`, `GITHUB_API_TOKEN`), with no scope stated; the calls need Metadata read and Contents read [GAPI], or no token for public repositories | **sensor** | none | none |
| **G-A2** [KGP], GitHub | processor node | None to GitHub; it receives bundles from other nodes over KOI-net's routes (`github_processor_node/server.py` L154 to L176) | A `GITHUB_TOKEN` setting (`github_processor_node/config.py` L10), used by no other file read | **neither** (no platform power) | none | none |
| **G-B1** [GHM], GitHub | MCP server | Tools in toolsets (default: `context`, `repos`, `issues`, `pull_requests`, `users`), among them `get_file_contents`, `list_commits`, `issue_read`, and writes `create_or_update_file` (with the file's `sha`), `delete_file`, `issue_write`, `add_issue_comment`, `create_pull_request`, `merge_pull_request`, `delete_repository` (`README.md`, Tools) | Per tool, an OAuth scope challenge: 58 tools `repo`, others `security_events`, `notifications`, `read:org`, `workflow`, `delete_repo`, `admin:org` (`README.md`); classic tokens filter tools by scope at start; `--read-only`, `--toolsets` and `--tools` narrow the offer, read-only taking priority (`README.md`, Tool Configuration; `docs/server-configuration.md`) | **both**; a sensor when run `--read-only` | `create_or_update_file` takes the file's blob `sha`, and GitHub refuses a stale one with 409 and returns the commit and content `sha` [GAPI]; whether the tool passes that reply back is not stated in the README. No key | Fine-grained: Contents write on the one repository; classic: `repo`, which the README also gives as the challenge scope of its read tools (`get_file_contents`, `list_commits`, `issue_read`), so a classic token held for reading also writes |
| **G-B2** [ARC] `src/github`, GitHub | MCP server (archived) | 26 tools, among them `create_or_update_file`, `push_files`, `create_repository`, `create_issue`, `merge_pull_request`, `get_file_contents`, `list_commits` (`README.md` L20 on) | A classic token with `repo`, or `public_repo` for public repositories only (`README.md` L314 to L315) | **both** | As G-B1 for the contents write | As G-B1 |
| **G-C** PyGithub, REST API and webhooks, GitHub | client library | As byoo's adapter declares them: reads `GET` contents, issues, commits with ETag conditional requests (304 costs no rate limit) and webhook deliveries; writes `PUT` contents with `sha`, issue and comment `POST` [GAPI] | Per endpoint, fine-grained (Metadata read; Contents read or write; Issues write; Webhooks write to install a webhook) [GAPI]; a GitHub App or fine-grained token set by the custodian per repository | **both**, as declared | The contents write is conditional (409 on a stale `sha`) and returns the commit `sha`; a webhook `push` delivery carrying that commit observes it, with `X-GitHub-Delivery` naming each delivery [GAPI]. Issue and comment writes are unconditional and keyless (gap GH-2) | Contents write on named repositories; Issues write where issues are written; Webhooks write only for whoever installs the webhook |
| **G-D1** Camel GitHub2 component, GitHub | component (consumer, producer) | Consumer polls commits, events, pull requests, comments, tags (default every 500 ms), "rather than webhooks"; producer `pullRequestComment`, `closePullRequest`, `createIssue`, `pullRequestState`, `pullRequestFiles`, `getCommitFile` [CAMG] | A token of any kind; no scopes listed [CAMG] | **both** | The created comment, issue or status is returned; `closePullRequest` returns the pull request as read before closing [CAMG]; no key | Issues write; Pull requests write for closing; Commit statuses write for a status |
| **G-D2** [AP] `github`, GitHub | piece (triggers, actions) | Triggers install a repository webhook, `POST /repos/{owner}/{repo}/hooks`, and remove it on disable (`src/lib/trigger/register-trigger.ts` L42 to L76); actions create, update, merge, delete and dispatch workflows (`src/lib/actions/`) | OAuth scopes `admin:repo_hook`, `admin:org`, `repo`, `gist` (`src/lib/auth.ts` L14); a GitHub App's installation permissions replace them (L10) | **both**; each trigger holds a write power (it installs a webhook) | Actions return the platform's response; the webhook's creation is held by the flow (`register-trigger.ts` L76); no key | Webhooks write to install; Metadata read to receive; `admin:org` is not needed by a repository trigger |
| **G-E** byoo's own adapter on the REST API and webhooks, GitHub | build | As G-C, over HTTP with byoo's client | As G-C | **both**, as declared | As G-C | As G-C |

### Findings

- **P-3, a sensor with a write power: G-D2.** Its triggers (the sensor side) install and delete repository webhooks, and its fixed OAuth scopes include `admin:org`.
- **P-3, an unbounded scope on a sensor: G-A1.** It reads with whatever token the custodian gives, with no scope stated; a classic `repo` token would also write. The bound is the custodian's alone.
- **An unused credential: G-A2.**
- **Changes merged between polls: G-A1.** It compares `updated_at` every 600 s, emits the latest state only, and cannot say what changed in between (C-B1.16).
- **No change feed: G-B1, G-B2, G-D1.** [GHM] reads on request (its notifications tools poll); Camel polls every 500 ms.
- **G-B1's read-only mode is the server's setting, not the credential's.** Read-only mode skips write tools in the server (`README.md`, Read-Only Mode), while the token keeps what it was granted; of lockdown mode the README says it is not an authorisation boundary (`README.md`, Lockdown Mode). The least bound is a fine-grained token with read permissions.
- **GH-1, gap at the platform: webhooks not redelivered.** GitHub does not redeliver a failed delivery [GAPI]; the events API holds at most 300 events over 30 days, with 30 s to 6 h of latency, and is "not built to serve real-time use cases" [GAPI].
- **GH-2, gap at the platform: writes other than contents are unconditional and keyless.** Issue, comment and merge writes take no precondition and no idempotency key [GAPI] (C-B1.2, C-B5.26).

**GH-1, the alternatives.** (a) *Webhooks, reconciled by conditional reads*: each reading keyed by `X-GitHub-Delivery`; a periodic ETag `GET` of each watched resource (304 is free) finds what a lost delivery missed, and a gap it cannot close reads as cannot be determined. (b) *Webhooks, with failed deliveries listed and redelivered* through `GET .../hooks/{hook_id}/deliveries` and `POST .../deliveries/{delivery_id}/attempts` [GAPI], which needs a webhook-administering credential on the reading side, a write power (a P-3 cost). (c) *Polling only*, with ETags. Preferred default: (a), which needs no write power on the sensor.

**GH-2, the alternatives.** (a) *Contents only*: actuation writes files through the conditional contents `PUT`, so a repeat or a stale write is refused with 409 and reads as mismatch; issues and comments are not actuated. (b) *Key in the body*: an issue or comment carries the actuation's key in a hidden marker, and the adapter searches for it before a repeat; a window remains between search and write. (c) *Accept a repeat*, reported as two actuations. Preferred default: (a) where the game's writes can be files, (b) otherwise; (c) breaks C-B5.26.

### The call for GitHub

- **Readings: wrap** (G-C): byoo's adapter over webhooks and ETag conditional reads (GH-1 (a)), with a fine-grained read-only token or a GitHub App's read permissions set by the custodian. PyGithub serves the reads where a client helps; G-E is the same adapter without it. G-A1 merges changes between polls; G-B1, G-B2 and G-D1 have no change feed; G-D2's triggers hold write powers.
- **Actuation: wrap** (G-C) in a separate hookup, under GH-2 (a), with Contents write on named repositories. G-B1 is the alternative where the custodian wants tool-level bounds (`--tools`, `--read-only`) beside the token's; it reopens if its `create_or_update_file` is shown to pass back the commit `sha`, which its README does not state.

## 3. Google Drive

### The components

- **A. KOI-net.** **No public KOI-net node for Google Drive.** Searched: the organisation's public list, and GitHub's repository search for `koi drive`, `koi gdrive`, `koi-net node` and `koi actuator`. KOI-net is judged here from public material only: its public nodes' pattern is a full node that holds the platform credential in its own environment, reads the platform, and broadcasts bundles of the RID types its profile declares (`config.yaml.example` in [KGS], `node_profile.provides`). A Drive node of that pattern would be a sensor with the credential and scopes its builder chose; no row is given, since no public component exists, and no claim here rests on a private read.
- **B. MCP.** Google's hosted Drive server [DMCP] (endpoint `https://drivemcp.googleapis.com/mcp/v1`; no release stage or date on the page), and the archived reference server [ARC] `src/gdrive`. The registry [REG] returns 12 distinct names for `google-drive`, none published by Google; they are not given rows, as for Slack.
- **C. SDK and API.** byoo's adapter over google-api-python-client, with Drive API v3, its changes feed and push notifications [DAPI].
- **D. Frameworks.** Camel's Google Drive component [CAMD]; Activepieces' Google Drive piece [AP].
- **E. Build.** byoo's adapter over Drive API v3 with its own HTTP client.

### The powers table

| Component | Label | API calls (cited) | Permission scopes (cited) | byoo's class | Each write power: how byoo sees what it did | Each write power: least scope |
|---|---|---|---|---|---|---|
| **D-B1** Google's Drive MCP server, Google Drive | MCP server | Read tools `search_files`, `read_file_content`, `get_file_metadata`, `list_file_revisions`, `list_recent_files` and others; write tools `create_file`, `update_file` (metadata, lock), `upload_file_revision` (content), `copy_file`, `share_file`, `trash_file`, comment tools [DMCP] | `drive.readonly` and `drive.file` as the server's scopes [DMCP]; `update_file` and `upload_file_revision` need one of `drive`, `drive.appdata`, `drive.file` [DMCP]. The credential is the signed-in user's, held by the client app; administrators can apply app-access and audit settings [DMCP] | **both** | `update_file` and `upload_file_revision` take an optional `etag` and fail with FAILED_PRECONDITION if the file changed since; they return the File (with its new `etag`) or a Revision (with `fileEtag`) [DMCP]. No key | `drive.file`: non-sensitive, per file the user opens or shares with the app [DAPI] |
| **D-B2** [ARC] `src/gdrive`, Google Drive | MCP server (archived) | `drive.files.list`, `drive.files.get`, `drive.files.export` (`index.ts` L43 to L157) | `drive.readonly` (`index.ts` L191; `README.md` L32) | **sensor** | none | none |
| **D-C** google-api-python-client, Drive API v3, changes and push, Google Drive | client library | As byoo's adapter declares them: `changes.getStartPageToken` and `changes.list` from a saved page token, each change with its `time`, `fileId`, `removed` and the file's state; `changes.watch` for a signal to read; `files.get`; writes `files.update`, `files.create` [DAPI] | Declared by the custodian's OAuth client: `drive.file` (non-sensitive), or `drive.readonly` and `drive.metadata.readonly` (restricted) for reads beyond the app's files [DAPI] | **both**, as declared | `files.update` documents no precondition; the File returned carries `version` ("a monotonically increasing version number"), `headRevisionId` and `modifiedTime`; a later change in the feed observes the write [DAPI]. No key (gap GD-1) | `drive.file` |
| **D-D1** Camel Google Drive component, Google Drive | component (consumer, producer) | Ten API groups (`drive-files`, `drive-changes`, `drive-permissions` and others), each consumer and producer; the consumer reruns the chosen method every 500 ms and emits its return [CAMD] | A `scopes` option with no default on the page [CAMD] | **both** | The producer returns the Drive API object (a File), or nothing for deletes [CAMD]; no key | `drive.file` |
| **D-D2** [AP] `google-drive`, Google Drive | piece (triggers, actions) | Triggers poll `files.list` by `modifiedTime` from the last fetch, de-duplicated by time (`src/lib/triggers/new-or-updated-file.ts` L85 to L215); actions create, copy, move, share, set public access, trash, delete, empty trash (`src/lib/action/`) | `https://www.googleapis.com/auth/drive` and `email`, fixed (`src/lib/auth.ts` L5) | **both**; each trigger holds the full `drive` scope | Actions return the Drive response; no key | `drive.file` for the app's own files; the piece asks `drive` |
| **D-E** byoo's own adapter on Drive API v3, Google Drive | build | As D-C, over HTTP with byoo's client | As D-C | **both**, as declared | As D-C | As D-C |

### Findings

- **P-3, a sensor with a write scope: D-D2.** Its polling triggers run under the full `drive` scope (restricted: view and manage all files [DAPI]).
- **A time-based trigger in place of the change feed: D-D2, D-D1.** D-D2 reads `modifiedTime` since the last fetch, so deletions and permission changes are not seen; D-D1 reruns a method with no cursor unless `drive-changes` is chosen and its token kept by the route.
- **No change feed: D-B1, D-B2.** No watch or changes tool [DMCP].
- **D-B1 is hosted by Google and acts as a user.** The custodian holds the OAuth client, but the server's bounds are Google's and the administrator's settings [DMCP].
- **GD-1, gap at the platform: no documented conditional write in Drive API v3.** `files.update` documents no precondition, and the v3 File has no `etag` [DAPI]; only D-B1's tools document one.
- **GD-2, gap at the platform: push notifications are signals only and expire.** They carry no data, a `changes` channel lasts at most a week and is not renewed by Google, and no delivery guarantee is given [DAPI]; the changes feed with its saved page token is what resumes.

**GD-1, the alternatives.** (a) *Actuate through D-B1*, passing the `etag` read, so a stale write is refused and reads as mismatch; the Revision's `fileEtag` is the receipt's token. (b) *Check `version`, then write* through Drive API v3; a window remains. (c) *Write new files only* (`files.create`), never updating, with the actuation's key in the file's `appProperties` and a search before a repeat. Preferred default: (a) where the hosted server is acceptable to the custodian, else (c); (b) leaves the window C-B1.2 rules out. U3b added (d), new files with pre-generated IDs (`files.generateIds`), a retry after success refused with 409 and no duplicate, and revised the default to (d) first, (a) for updates of existing files, (c) for new Google Workspace files, never (b) (`gaps.md`, section 3, GD-1).

**GD-2, the alternatives.** (a) Push as a signal to call `changes.list` from the saved token, with the channel renewed before it expires and a scheduled `changes.list` as a floor; (b) `changes.list` on a schedule only. Preferred default: (a); both resume from the token, so neither loses a change the feed holds.

### The call for Google Drive

- **Readings: wrap** google-api-python-client (D-C): the changes feed from a saved page token, push as its signal (GD-2 (a)), under `drive.file` or `drive.readonly` as the custodian grants. It is the one reading component with a cursor-based feed; D-B1 and D-B2 have none, D-D1 has none unless configured, and D-D2 holds the full scope.
- **Actuation: wrap** the client library (D-C) with pre-generated IDs for new files first (GD-1 (d)), and Google's Drive MCP server (D-B1) under `drive.file`, passing the `etag`, for updates of existing files (GD-1 (a)): D-B1 is the only component with a documented conditional update and a returned token, at the cost that it is hosted by Google and acts as the signed-in user; where the custodian does not accept that, Drive's actuation creates only (GD-1 (d), and (c) for new Google Workspace files).
- This call is U3b's revision (`gaps.md`, section 3, GD-1: (d) 4.20, (c) 4.00, (a) 3.90); D-3's first call was D-B1 first, else D-C under (c).

## 4. Every component with a row

Slack: S-A1 [KSS]; S-A2 [KSB]; S-B1 Slack's MCP server; S-B2 [ARC] `src/slack`; S-C python-slack-sdk; S-D1 Camel Slack; S-D2 [AP] `slack`; S-E build.
GitHub: G-A1 [KGS]; G-A2 [KGP]; G-B1 [GHM]; G-B2 [ARC] `src/github`; G-C PyGithub; G-D1 Camel GitHub2; G-D2 [AP] `github`; G-E build.
Google Drive: D-B1 Google's Drive MCP server; D-B2 [ARC] `src/gdrive`; D-C google-api-python-client; D-D1 Camel Google Drive; D-D2 [AP] `google-drive`; D-E build. KOI-net offers no public component for Google Drive, so it has no row there.

## Appendix: the third-party MCP servers in the registry

The MCP Registry's public search [REG], run on Fri 01 Jan 2027 at 02:35 over all pages, for `search=slack` (35 distinct names) and `search=google-drive` (12; `search=gdrive` returned none). None is published by Slack or Google. Each is named by its registry name, with the source its registry entry gives; no entry's repository was opened, so none is named here, and none has a row (section 1, the note under the table). The search matches names, so some entries match on an owner's name alone (for example `io.github.fastslack/kernl`) or name Slack beside other platforms.

Slack:

| Registry name | Source, from the registry entry |
|---|---|
| `ai.smithery/smithery-ai-slack` | a hosted endpoint at `server.smithery.ai` |
| `ai.wakeshift/slackline` | a hosted endpoint at `slackline.wakeshift.ai` |
| `ai.waystation/slack` | a hosted endpoint at `waystation.ai` |
| `app.universalmcp/slack` | a hosted endpoint at `api.universalmcp.app` |
| `cloud.callshop/telegram-slack-discord-message-format-check` | a hosted endpoint at `callshop.cloud` |
| `co.civai.nova/mcp-slack_android` | a hosted endpoint at `nova.civai.co` |
| `co.opensay/slack-mcp` | a hosted endpoint at `mcp.opensay.co` |
| `com.insightfulpipe/slack` | a hosted endpoint at `slack.insightfulmcp.com` |
| `com.mcparmory/slack` | the pypi package `mcparmory-slack` |
| `com.pulsemcp/slack` | the npm package `slack-workspace-mcp-server` |
| `dev.wirecat/slack-cli` | the npm package `@wirecat/slack-cli` |
| `io.github.AlterAIDev/slack-mcp` | the npm package `@alter-ai/slack-mcp` |
| `io.github.CSOAI-ORG/slack-enterprise-mcp` | the pypi package `slack-enterprise-mcp` |
| `io.github.Th3Slack3r/slacking-biz` | a hosted endpoint at `slacking.biz` |
| `io.github.VitruvianSoftware/vitruvian-slack-mcp` | the oci package `ghcr.io/vitruviansoftware/vitruvian-slack-mcp:1.27.0` |
| `io.github.aaronsb/slack-mcp` | the npm package `@aaronsb/slack-mcp` |
| `io.github.adelaidasofia/slack-mcp` | an MCP bundle file attached to a release |
| `io.github.crunchtools/slack` | the pypi package `mcp-slack-crunchtools` |
| `io.github.fastslack/e2e-runner` | the npm package `@matware/e2e-runner` |
| `io.github.fastslack/kernl` | the oci package `ghcr.io/fastslack/kernl:0.6.0` |
| `io.github.jpr5/slack-multi` | a repository link only, no package or endpoint |
| `io.github.jtalk22/slack-mcp-server` | the npm package `@jtalk22/slack-mcp` |
| `io.github.justadityaraj/slack-lists-mcp` | the pypi package `ars-slack-lists-mcp` |
| `io.github.markusvankempen/slack-wxo-mcp-gateway` | the npm package `@markusvankempen/slack-wxo-mcp-gateway` |
| `io.github.mindstone/mcp-server-slack` | the npm package `@mindstone/mcp-server-slack` |
| `io.github.mrfentmen/slack-mcp` | the npm package `@mrfentmen/slack-mcp` |
| `io.github.nileshpatil6/telegram-slack-mcp` | the npm package `telegram-slack-mcp` |
| `io.github.pipeworx-io/slack_connect` | a hosted endpoint at `gateway.pipeworx.io` |
| `io.github.qungtai/slack-mcp` | the pypi package `slack-user-mcp` |
| `io.github.sadri-dridi/slack-channel-ok` | a hosted endpoint at `agent-observatory-sensor.nolimit-observatory.workers.dev` |
| `io.github.sadri-dridi/slack-webhook-shape` | a hosted endpoint at `agent-observatory-sensor.nolimit-observatory.workers.dev` |
| `io.github.shibayu36/slack-explorer-mcp` | the oci package `ghcr.io/shibayu36/slack-explorer-mcp:0.10.0` |
| `io.github.stevenvo/slack-mcp-server` | the pypi package `slack-mcp-server-v2` |
| `xyz.awesome-mcp/slack` | a hosted endpoint at `slack-user.awesome-mcp.xyz` |
| `xyz.awesome-mcp/slack-bot` | a hosted endpoint at `slack.awesome-mcp.xyz` |

Google Drive:

| Registry name | Source, from the registry entry |
|---|---|
| `click.myagents/google-drive` | a hosted endpoint at `google-drive.mcp.myagents.click` |
| `com.mcparmory/google-drive` | the pypi package `mcparmory-google-drive` |
| `com.renzojohnson/google-drive-mcp` | the npm package `@renzo.johnson/google-drive-mcp` |
| `io.github.A1-x-Tech/mcp-google-drive` | the npm package `@a1-x-tech/mcp-google-drive` |
| `io.github.AlterAIDev/google-drive-mcp` | the npm package `@alter-ai/google-drive-mcp` |
| `io.github.domdomegg/google-drive-mcp` | the npm package `google-drive-mcp` |
| `io.github.mmedum/google-drive-mcp` | an MCP bundle file attached to a release |
| `io.github.piotr-agier/google-drive-mcp` | the npm package `@piotr-agier/google-drive-mcp` |
| `io.github.us-all/google-drive` | the npm package `@us-all/google-drive-mcp` |
| `io.github.zayansalman/google-drive-comments-mcp` | the pypi package `google-drive-comments-mcp` |
| `io.github.zayansalman/google-drive-files-mcp` | the pypi package `google-drive-files-mcp` |
| `xyz.awesome-mcp/google-drive` | a hosted endpoint at `google-drive.awesome-mcp.xyz` |
