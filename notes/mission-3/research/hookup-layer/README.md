# The hookup layer: the method

WP34's deliverable D-1 (`work-packages/WP34-scope-of-work.md`; G1; R-1 to R-3, R-8, R-11), written by unit U1 under `work-packages/briefs/wp34-common.txt` and `wp34-u1-brief.txt`. It is committed and reviewed before any candidate is scored (R-2), so it scores nothing and gives no candidate a rank or a leaning. The trace is `work-packages/WP34-U1-trace.md`. Words are the glossary's (`docs/vocabulary/glossary.md`).

## 1. Purpose

A game reaches the outside platforms through hookups: sensors that take readings, and actuators that act and return receipts, each served by an adapter bound into a slot as a plugin (C-B1). The custodian owns and secures the hookups, and may bound them more tightly than byoo does (P-3). This package trades the technologies that could carry that layer in two stages: first each candidate as a whole layer (D-2, `layers.md`), then each candidate applied to Slack, GitHub and Google Drive, its components classed by their powers (D-3, `platforms.md`).

## 2. The five candidates

Each is named with the public sources D-2 and D-3 start from. Every page below was read on Fri 01 Jan 2027, for identification only; release figures are what the page or the public GitHub API showed that day. No candidate is judged here.

**A. KOI-net.** A Python framework for building nodes of a knowledge network, with the rules its nodes follow between them; read from its public implementation only.
- Implementation: https://github.com/DynamicalSystemsGroup/koi-net (MIT; pushed 2026-08-06) and its package https://pypi.org/project/koi-net/ (2.1.2, 2026-08-06).
- Node template: https://github.com/DynamicalSystemsGroup/koi-net-node-template (no licence shown by the API; pushed 2026-05-15).
- Coordinator: https://github.com/DynamicalSystemsGroup/koi-net-coordinator-node (MIT; pushed 2026-05-15).
- Public platform nodes: Slack, https://github.com/DynamicalSystemsGroup/koi-net-slack-sensor-node; GitHub, https://github.com/DynamicalSystemsGroup/koi-net-github-sensor-node; HackMD, https://github.com/DynamicalSystemsGroup/koi-net-hackmd-sensor-node (HackMD read only as evidence of the pattern). Each MIT, pushed 2026-05-15.
- The organisation's public list, https://github.com/orgs/DynamicalSystemsGroup/repositories, holds further public KOI-net nodes (among them a Slack bridge node and GitHub and HackMD processor nodes); D-2 and D-3 read them and say whether any public node acts on a platform (R-4).
- Google Drive: no public node. KOI-net is scored there from public material only (the framework and its public nodes' pattern), and the file says so (R-4). The confidential specification is not opened.

**B. MCP.** Servers that expose a platform's reads and writes as MCP tools and resources.
- The specification, version 2026-07-28: https://modelcontextprotocol.io/specification/2026-07-28.
- Where servers are listed: the MCP Registry, https://registry.modelcontextprotocol.io/, which the reference repository https://github.com/modelcontextprotocol/servers names as the place to find published servers; that repository keeps its former Slack, GitHub and Google Drive servers archived at https://github.com/modelcontextprotocol/servers-archived.
- The platforms' own servers: Slack's hosted server, https://docs.slack.dev/ai/slack-mcp-server/; GitHub's, https://github.com/github/github-mcp-server (MIT; v2.4.2, 2026-12-22); Google Drive's remote server, https://developers.google.com/workspace/drive/api/guides/configure-mcp-server. Other servers for the three platforms are found through the registry in D-3.

**C. The platforms' SDKs and APIs behind byoo's adapter slot.** byoo's adapters, bound as plugins (C-B1), written against each platform's official client library, or its most used one where none is official, with the platform's own change feed or events.
- Slack: the Web API, https://docs.slack.dev/apis/web-api/, and the Events API, https://docs.slack.dev/apis/events-api/; client https://github.com/slackapi/python-slack-sdk (MIT; v3.53.0, 2026-12-18).
- GitHub: the REST API, https://docs.github.com/en/rest; the GraphQL API, https://docs.github.com/en/graphql; webhooks, https://docs.github.com/en/webhooks. GitHub lists no official Python library (https://docs.github.com/en/rest/using-the-rest-api/libraries-for-the-rest-api); PyGithub, https://github.com/PyGithub/PyGithub (LGPL-3.0; v2.11.0, 2026-12-04), is among the third-party libraries it lists, and D-2 names which it reads and why.
- Google Drive: the API, https://developers.google.com/workspace/drive/api/guides/about-sdk; its changes feed, https://developers.google.com/workspace/drive/api/guides/manage-changes; push notifications, https://developers.google.com/workspace/drive/api/guides/push; client https://github.com/googleapis/google-api-python-client (Apache-2.0; v2.204.1, 2026-12-10).

**D. Integration or connector frameworks.** Chosen by a stated rule, applied to the frameworks considered. A framework is kept where:
1. the framework and its connectors for these platforms are under a licence the Open Source Initiative approves (maturity, licence);
2. it made a release in the last twelve months (maturity, maintenance);
3. its own repository maintains connectors for at least two of the three platforms (adding a platform; the trade is applied to all three);
4. those connectors offer both sides, reading (a trigger or a source) and writing (an action or a sink), since a hookup may be a sensor or an actuator (C-B1).

| Framework | Source | Kept? | Why |
|---|---|---|---|
| Apache Camel | https://github.com/apache/camel; https://camel.apache.org/releases/; components https://camel.apache.org/components/next/slack-component.html, https://camel.apache.org/components/next/github2-component.html, https://camel.apache.org/components/next/google-drive-component.html | **Kept** | Apache-2.0; 4.24.0 of 2026-12-02; Slack, GitHub and Google Drive components in its own repository (`components/camel-slack`, `camel-github2`, `camel-google/camel-google-drive`); each component page gives it as a consumer and a producer |
| Activepieces | https://github.com/activepieces/activepieces; its pieces under `packages/pieces/community/` (`slack`, `github`, `google-drive`) | **Kept** | MIT outside its enterprise directories, which hold no piece; 0.95.0 of 2026-12-14; Slack, GitHub and Google Drive pieces in its own repository, each with triggers and actions |
| n8n | https://github.com/n8n-io/n8n | Not kept | Sustainable Use License (rule 1) |
| Airbyte | https://github.com/airbytehq/airbyte | Not kept | Elastic License 2.0 at the repository's root (rule 1) |
| Nango | https://github.com/NangoHQ/nango | Not kept | Elastic License 2.0 (rule 1) |
| Pipedream | https://github.com/PipedreamHQ/pipedream | Not kept | Pipedream Source Available License (rule 1) |
| Node-RED | https://github.com/node-red/node-red | Not kept | Apache-2.0 and 5.0.12 of 2026-12-18, but its repository's core nodes (common, function, network, parsers, sequence, storage) hold none for the three platforms, which come from contributions outside it (rule 3) |
| Meltano | https://github.com/meltano/meltano | Not kept | MIT and v4.5.0 of 2026-12-24, but its README sends users to the Meltano Hub, https://hub.meltano.com/, for its plugins and Singer taps and targets, which are kept outside its repository (rule 3) |

**E. Build.** byoo's own thin adapters, bound as plugins (C-B1), calling each platform's HTTP APIs (the pages under C) directly, with no client library or framework. Build differs from C only in that byoo owns the client code.

## 3. The criteria

Each criterion traces to a clause of C-B1 or C-B2 (`notes/mission-2/architecture/contracts/bindings.md`) or C-B5 (`adapter.md`), to P-3, P-4 or P-6 (`notes/mission-3/research/reuse/recommendation.md`, section 1), to adding a platform, or to maturity (R-1). None traces to who built a candidate. Criteria 1 and 2 are the 01:56 row's first judgment (how a hookup is declared, secured and bounded by the custodian); 3, 4 and 5 its second (how readings and receipts reach byoo as signals); 6 its third (how a new platform is added); 7 is maturity.

Scale 1 (poor) to 5 (good). A 2 or a 4 lies between the anchors beside it. Each cell in D-2 cites the page or file it rests on.

| Id | Criterion | Trace |
|---|---|---|
| 1 | **Declared powers, least scope.** Each hookup declares what it affords (read, write, observation) and the platform permission scopes it requests, acts only through them, and can be held to the least scope its uses need | C-B1 Interface (affordances declared at assembly), C-B1.6, C-B1.9; C-B5.12; R-11 |
| 2 | **The custodian's hookups and bounds.** The custodian provisions each hookup, holds its credential, bounds it more tightly than byoo does, and revokes or replaces it, with the game unchanged; a game may only shorten a bound | P-3; C-B1.9; C-B2.6; glossary *hookup* |
| 3 | **Readings and observation.** A reading carries the record's token, its source label, a declared procedure and the time the source took it; observation resumes from a cursor or says it cannot; an unasked change arrives as a reading | C-B1.1, C-B1.3, C-B1.4, C-B1.5, C-B1.13, C-B1.16; C-B5.28 |
| 4 | **The conditional write and its receipt.** A write carries the tokens its check read and is refused on a mismatch; the actuation carries its key and what was asked; a receipt (done, mismatch, declined) names the key, may come late or not at all, and is never invented; a repeat acts once | C-B1.2, C-B1.7, C-B1.14, C-B1.15; C-B5.14, C-B5.26, C-B5.27 |
| 5 | **Signals held apart.** Each reading and receipt reaches byoo as its own signal, unmerged, so a fusion the world model declares can combine them; what returns for a move comes under its key, for byoo to hold under the move's identity; an unreachable platform answers cannot be determined | P-4; P-6; C-B5.34, C-B5.36; C-P1.9; C-B1.10 |
| 6 | **Adding a platform.** A fourth platform is a new plugin of a documented form, with no change to byoo's core, the game or the other hookups | adding a platform; C-B1.11; C-P1.7; glossary *plugin* |
| 7 | **Maturity.** Maintenance, licence and users of the layer and of its components for the three platforms | maturity (maintenance, licence, users); default 4 of the scope |

**Anchors**, in evidence a reviewer can check:

| Id | 1 | 3 | 5 |
|---|---|---|---|
| 1 | No declaration of what a hookup may do; it can make any call its credential allows; its scopes are not documented | Scopes documented, but fixed per component or broader than its uses (a read-only use needs a write scope); affordances read from code, not from a declaration | A readable manifest or declaration per hookup of what it reads, writes and observes, and the scopes it requests; scopes set per hookup to the least its declared uses need; an undeclared call is refused by the layer |
| 2 | The credential or the bounds sit inside the game, or in a hosted service the custodian does not run; a hookup cannot be bounded or replaced short of removing it | The custodian holds and can revoke the credential, but a tighter bound (scope, rate, wait, targets) needs a code change in the component or is the platform's setting alone | Documented means for the custodian to provision, bound (scope, rate, wait, targets), revoke and replace each hookup without changing the game; a game's longer bound is refused |
| 3 | Values arrive without source or time; no change feed or cursor, so byoo would poll and compare | Source and time present, but the token or the procedure is added by byoo's adapter; a change feed exists but may miss changes without saying so, or cannot resume from a cursor | Token, source, procedure and the source's time on every reading; a cursor-based feed that returns every change since the cursor or says it cannot; unasked changes arrive in the same form |
| 4 | Writes are sent with no response passed back; a repeat acts twice | Writes are unconditional at the platform, with a token check just before writing (a window remains); the platform's response is passed back, but without the actuation's key, and a late one is not carried | Writes conditional on the tokens read and refused on a mismatch with the current token; the key and what was asked passed unchanged; receipts done, mismatch or declined name the key; a late receipt is delivered and a missing one reads as cannot be determined; a repeat under one key acts once |
| 5 | The layer fuses, overwrites or drops readings or what returns; an outage surfaces as an error or a guess | Signals arrive separately, but the layer batches, deduplicates or keeps the latest of some; the key is carried on some calls only | Every reading and receipt arrives alone, with its own source and instant; what returns carries the move's key; an unreachable platform reads as cannot be determined |
| 6 | A new platform needs a change to the layer's own code or to byoo's core, or comes only from the candidate's vendor | A new component plus a change to shared code or configuration; a template exists, but the interface it meets is not published or not stable | A published interface and a template or guide for a new component; adding one changes nothing in the layer, byoo's core, the game or other hookups |
| 7 | No licence, or source-available only; no release in the last year, or archived; no users named | An open-source licence with some parts under another, or components kept by third parties; a release in the last year, irregular; few or no users named | An OSI-approved licence over the layer and its components for the three platforms; a release in each quarter of the last year; users named on public pages |

Build's cells read the platforms' APIs as the limit of what its own code can reach, and its maturity cell reads those APIs and counts its code as new, as the design record's trade studies score own code (`notes/mission-3/design/trade-studies/sensor.md`, criterion 7).

## 4. The weights

Set from the traces alone, before any candidate's evidence was read in depth (the trace records the order). They sum to 1.

| Id | Weight | Reason |
|---|---|---|
| 1 | 0.14 | R-11 and C-B1.9 make declared powers the basis of every class in D-3, but the custodian, not the layer, holds the last word (criterion 2) |
| 2 | 0.16 | P-3 is a problem-level ruling, and the 01:56 row names the custodian's hookups as the layer's purpose |
| 3 | 0.16 | Six C-B1 clauses and C-B5.28 rest on the reading's form and the resumable observation, the sensor's whole contract |
| 4 | 0.16 | Seven clauses rest on the conditional write and its receipt, the actuator's whole contract |
| 5 | 0.10 | P-4 and P-6 are problem-level rulings, but they bind byoo's side more than the layer's; the layer need only not merge, drop or guess |
| 6 | 0.14 | The 01:56 row's third judgment, and the trade's reason to judge layers rather than one platform at a time |
| 7 | 0.14 | Maintenance, licence and users decide whether a layer can be adopted at all under adopt over invent (31 Dec 2026, 19:33) |

The three judgments weigh 0.30 (criteria 1 and 2), 0.42 (3 to 5) and 0.14 (6), and maturity 0.14.

## 5. The method

Totals are weighted means (maximum 5). Throwaway script, not kept. Method: standard-library `random.Random`, seed 4. Random weights: a fresh `random.Random(4)`, 20,000 draws, each `[r.expovariate(1.0) for each criterion in table order]` normalised. Cell shifts: a fresh `random.Random(4)`, 20,000 draws, for each candidate in the order A to E and each criterion in table order `r.choice((-1, 0, 1))` added and clipped to 1 to 5, at the base weights. In both draw sets a tie among leaders shares the draw equally; totals are rounded to 9 decimals; shares are to one decimal place, rounded half up from the exact counts. Sweeps run each weight from 0 to 1 in steps of 0.00001, the others rescaled in proportion. D-2 gives the counts beside the shares, so a reviewer reruns them and compares (R-8).

## 6. The no-bias rules

- No criterion, weight or cell rests on DSG having built a candidate, and none rests on a private read (R-1, R-3, R-4).
- D-2 states KOI-net's total, its rank and its flip point: the one-at-a-time weight change that moves it into the lead, or out of it.
- Any change after D-2 (a criterion added, a weight or a cell moved, in D-3 or D-4) is shown rescored both ways, at the set before and the set after, with KOI-net's rank under each.
- Every review of D-2 to D-4 is told to look for a lean either way: towards KOI-net or against it, and likewise for every other candidate, build included.

## 7. The powers table's form

D-3 gives one row per platform component (R-11), each cell cited to the component's code, manifest or documentation. The class is read from the powers, not the component's label: read makes it a sensor, write or execute an actuator, both makes it both.

| Component | Label | API calls (cited) | Permission scopes (cited) | byoo's class | Each write power: how byoo sees what it did | Each write power: least scope |
|---|---|---|---|---|---|---|
| *repository or server, and platform* | *what it calls itself: sensor, bridge, server, connector* | *each call, with file and line or page* | *each scope, with the manifest or page* | *sensor, actuator or both* | *a receipt (C-B5.27), or a reading that observes it (C-B1.14, C-B1.16)* | *the narrowest scope that does that write* |

A sensor-labelled component that holds a write scope is a finding under P-3, listed in D-3 and carried to D-4's findings. A component that needs a credential or a live workspace to judge is judged from its documentation and code only, and the row says so (default 5).

## 8. Sources

- byoo: `work-packages/WP34-scope-of-work.md`; `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 01:53 (both rows), 01:54, 01:56; `work-packages/WP34-decisions.md`; `notes/mission-2/architecture/contracts/bindings.md` (C-B1 0.7, C-B2 0.7); `notes/mission-2/architecture/contracts/adapter.md` (C-B5); `notes/mission-3/research/reuse/recommendation.md`, section 1; `notes/mission-3/research/hookups.md`, the sensor and actuator entries; `notes/mission-3/research/reuse/roundtrip/prior-art.md`; `notes/mission-3/design/trade-studies/sensor.md`, its Robustness paragraph; `docs/vocabulary/glossary.md`.
- Public pages, each read on Fri 01 Jan 2027: every link in section 2.

D-2 and D-3 follow this file unchanged, unless a change is recorded in `work-packages/WP34-decisions.md` with its reason and the trade rescored both ways (R-2).
