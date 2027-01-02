# WP34-U1: trace of the method

The unit writes D-1, `notes/mission-3/research/hookup-layer/README.md` (G1; R-1 to R-3, R-8, R-11), under `work-packages/briefs/wp34-common.txt` and `work-packages/briefs/wp34-u1-brief.txt`. Worked in the worktree `WP34-U1`, on branch `WP34-U1` from dev at `748353224`, on Fri 01 Jan 2027 from 02:03 to 02:10 (`TZ=America/New_York date`).

**No private or confidential source was opened, and nothing was run.** The confidential KOI-net specification and the private repository that holds it were not opened; the koi-net README's pointer to a specification was not followed, and no DSG repository beyond the public ones listed below was opened. No private DSG repository was read. No code from a candidate or a clone was run, no reference clone was read or entered, no live workspace was touched, and no credential or token was used: GitHub metadata came from the unauthenticated public API, package figures from PyPI's public JSON.

## What was read in the repository

`AGENTS.md`; the two briefs; `work-packages/WP34-scope-of-work.md` whole; `work-packages/WP34-decisions.md` (both rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 01:53 (both rows), 01:54, 01:56; `notes/mission-2/architecture/contracts/bindings.md`, C-B1 and C-B2 whole; `notes/mission-2/architecture/contracts/adapter.md`, the C-B5 invariants table; `notes/mission-3/research/reuse/recommendation.md`, section 1 (P-1 to P-6); `notes/mission-3/research/hookups.md`, the sensor and actuator entries; `notes/mission-3/research/reuse/roundtrip/prior-art.md`, its opening and "The pattern the application follows"; `notes/mission-3/design/trade-studies/sensor.md` whole (the house form and its Robustness paragraph); `docs/vocabulary/glossary.md`, sections 1, 4 and 8; `scripts/vocabulary-prose-terms.txt`.

## Public sources, each read on Fri 01 Jan 2027

| Source | Reason | Result |
|---|---|---|
| https://api.github.com/orgs/BlockScience/repos | where KOI-net's repositories live | no KOI-net repository among its 32 public repositories |
| https://api.github.com/search/repositories?q=koi-net+in:name | find KOI-net's public repositories | under DynamicalSystemsGroup |
| https://api.github.com/orgs/DynamicalSystemsGroup/repos | the public KOI-net list, licences and push dates | koi-net, node template, coordinator, Slack, GitHub and HackMD sensor nodes, and further public nodes (Slack bridge, GitHub and HackMD processors, Obsidian manager, debug, graph extension) |
| https://github.com/DynamicalSystemsGroup/koi-net and its node template, coordinator, Slack, GitHub and HackMD sensor node pages | confirm each is public (HTTP 200) and what koi-net says it is | public; koi-net is a framework for building nodes and the rules between them |
| https://pypi.org/pypi/koi-net/json, `mcp`, `slack-sdk`, `PyGithub`, `google-api-python-client` | latest release and date | koi-net 2.1.2 of 2026-08-06; the others as the README gives |
| https://modelcontextprotocol.io/specification/latest | the current MCP specification | version 2026-07-28 |
| https://github.com/modelcontextprotocol/servers | where servers are listed | points to https://registry.modelcontextprotocol.io/; its Slack, GitHub and Google Drive servers archived |
| web searches: Slack's MCP server; Google Drive's MCP server | the platforms' own servers | https://docs.slack.dev/ai/slack-mcp-server/; https://developers.google.com/workspace/drive/api/guides/configure-mcp-server |
| https://api.github.com/repos/ for github/github-mcp-server, slackapi/python-slack-sdk, PyGithub/PyGithub, googleapis/google-api-python-client, and the eight frameworks, with each latest release | licence, push date, latest release | as the README gives |
| https://docs.github.com/en/rest/using-the-rest-api/libraries-for-the-rest-api | whether GitHub has an official Python client | none; PyGithub among the third-party libraries listed |
| the licence files of activepieces, airbyte, n8n, nango and pipedream (via the public API) | rule 1 of the framework selection | Activepieces MIT outside its enterprise directories; Airbyte and Nango ELv2; n8n Sustainable Use License; Pipedream source-available |
| https://camel.apache.org/components/next/index.html, its Slack, GitHub2 and Google Drive component pages, and https://camel.apache.org/releases/ | rules 2 to 4 for Camel | 4.24.0 of 2026-12-02; each component a consumer and a producer; each in `apache/camel`'s `components/` (HTTP 200 on the API) |
| Activepieces' `packages/pieces/community/{slack,github,google-drive}/src/lib` (via the public API) | rules 3 and 4 for Activepieces | each holds actions and triggers |
| Node-RED's `packages/node_modules/@node-red/nodes/core` (via the public API) | rule 3 for Node-RED | core nodes are common, function, network, parsers, sequence, storage: none for the three platforms |
| Meltano's README (raw) | rule 3 for Meltano | plugins and Singer taps and targets are found on the Meltano Hub |
| the Slack, GitHub and Google Drive API pages the README lists (HTTP status) | confirm each link is live | all 200 |

## Calls made, with their reasons

1. **Weights before evidence.** The candidates were identified from metadata only (names, licences, release dates, whether a component exists); the criteria and weights were then set from the clauses' traces, before any candidate's documentation was read for how it reads, writes, scopes or bounds. No candidate's behaviour was read in depth (R-2).
2. **Seven criteria.** Two for the first judgment of the 01:56 row (declared powers; the custodian's bounds), three for the second (readings and observation; the conditional write and its receipt; signals held apart), one for the third (adding a platform), and maturity. Declared powers and the custodian's bounds are split because R-11 reads what a component declares and requests, while P-3 reads what the custodian can do to it.
3. **Weights.** The signals weigh most (0.42) because most clauses rest there; criterion 5 is lighter (0.10) because P-4 and P-6 bind byoo's side more than the layer's; criterion 2 is above criterion 1 because P-3 is a problem-level ruling.
4. **C against E.** The SDKs candidate is byoo's adapters over the official (or most used) client library; build is byoo's adapters over the HTTP APIs with no client library, so the two differ only in who owns the client code. For GitHub, with no official Python client, D-2 names which third-party library it reads and why.
5. **The framework rule.** OSI-approved licence, a release in the last twelve months, connectors for at least two of the three platforms in the project's own repository, and both reading and writing sides. It keeps Apache Camel and Activepieces; n8n, Airbyte, Nango and Pipedream fail the licence rule, and Node-RED and Meltano the repository rule.
6. **Words.** "Rules" for KOI-net's node rules, "MCP" for the other; "what the write did" in place of a section 8 word; "score" only for the trade's numbers.

## Checks

```
$ uv run --frozen ruff format --check notes/mission-3/research/hookup-layer
1 file already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer
vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.37s
```
