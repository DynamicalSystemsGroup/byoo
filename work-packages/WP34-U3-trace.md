# WP34-U3: trace of the platforms

The unit writes D-3, `notes/mission-3/research/hookup-layer/platforms.md` (G3, G4; R-4, R-5, R-7, R-11), under `work-packages/briefs/wp34-common.txt` (with its standing rule of MISSION-3-decisions, Fri 01 Jan 2027, 02:22) and `work-packages/briefs/wp34-u3-brief.txt`. Worked in the worktree `WP34-U3`, on branch `WP34-U3` from dev at `ddc894320` (D-1 merged), on Fri 01 Jan 2027 from 02:22 to 02:33 (`TZ=America/New_York date`).

**No private or confidential source was opened, and nothing was run.** The confidential KOI-net specification and the private repository that holds it were not opened; DSG's repository named as a collection of KOI resources was not opened, and no README's pointer to a specification was followed. No private repository was read: the Google Drive section rests on public material only. No code from a candidate or a clone was run; the one reference clone read (the public GitHub sensor node) was read by `git --git-dir show`, `log`, `ls-tree` and `remote -v` only, with no command run inside it. No live workspace was touched and no credential or token was used: GitHub files and metadata came from unauthenticated public pages and the public API, the MCP Registry from its public search.

## What was read in the repository

`AGENTS.md`; the two briefs; `work-packages/WP34-scope-of-work.md` whole; `work-packages/WP34-decisions.md` (all rows); `work-packages/MISSION-3-decisions.md`, Fri 01 Jan 2027, 01:53 (both rows), 01:54, 01:56, 02:21 and 02:22; `notes/mission-3/research/hookup-layer/README.md` whole (D-1); `work-packages/WP34-U1-trace.md` (the trace's form); `notes/mission-3/research/hookups.md`, the sensor and actuator entries; `notes/mission-2/architecture/contracts/bindings.md`, C-B1.1, C-B1.9, C-B1.13, C-B1.14, C-B1.16; `adapter.md`, C-B5.12 and C-B5.27; `notes/mission-3/research/reuse/recommendation.md`, section 1 (P-3, P-4, P-6); `notes/mission-3/design/trade-studies/sensor.md` and `actuator.md`, their alternatives and criteria (for the standing rule's part 2); `docs/vocabulary/glossary.md`, section 8; `scripts/vocabulary-prose-terms.txt` and the head of `scripts/check_vocabulary.py`. `layers.md` was not read or written.

## Public sources, each read on Fri 01 Jan 2027

| Source | Reason | Result |
|---|---|---|
| https://api.github.com/orgs/DynamicalSystemsGroup/repos (both pages) | the public KOI-net nodes | sensor nodes for Slack, GitHub, HackMD; a Slack bridge node; GitHub and HackMD processors; no Drive node; no node labelled an actuator |
| https://api.github.com/search/repositories for `koi-net`, `koi slack`, `koi github sensor`, `koi drive`, `koi gdrive`, `koi-net node`, `koi actuator` | KOI-net nodes beyond DSG's (R-4) | public KOI-net nodes by others (none for Slack, GitHub or Drive); no actuator-labelled node; no Drive node |
| https://github.com/DynamicalSystemsGroup/koi-net-slack-sensor-node at `b88e12a0bb`: tree, `README.md`, `pyproject.toml`, every file under `src/` | S-A1 | calls and lines as the row gives; `conversations.join` in `backfiller.py` |
| https://github.com/DynamicalSystemsGroup/koi-net-slack-bridge-node at `789cc82294`: tree, `README.md`, `pyproject.toml`, every file under `src/` | S-A2 | `chat.postMessage` in `handlers.py`; README is the template's |
| https://github.com/DynamicalSystemsGroup/koi-net-github-sensor-node at `9d3191dd6e` (public head compared by the API; files by `git --git-dir show` of the local clone) | G-A1 | two `GET` calls; `updated_at` polling |
| https://github.com/DynamicalSystemsGroup/koi-net-github-processor-node at `e6d9f51b41`: tree, `README.md`, `requirements.txt`, every module grepped | G-A2 | no GitHub call; an unused token setting |
| https://docs.slack.dev/ai/slack-mcp-server/ | S-B1 | tools, user scopes, hosted endpoint; no change feed; no read-only mode |
| https://github.com/modelcontextprotocol/servers-archived at `9be4674d1d`: `src/slack`, `src/github`, `src/gdrive` READMEs and `index.ts` | S-B2, G-B2, D-B2 | as the rows give |
| https://github.com/github/github-mcp-server at `abadc771cd`: `README.md`, `docs/server-configuration.md`; its latest release (API) | G-B1 | v2.4.2, 2026-12-22; toolsets, read-only, lockdown, scope filtering, per-tool scopes |
| https://registry.modelcontextprotocol.io/v0/servers?search= `slack`, `google-drive`, `gdrive`, `github`, `github-mcp` (all pages) | other MCP servers (R-4) | 35 distinct Slack names, 12 Drive names, none by Slack or Google; GitHub's server listed; rerun at 02:35 for the appendix, which names all 47 from their registry entries, no entry's repository opened |
| Slack method pages for `conversations.join`, `chat.postMessage`, and (scopes) `conversations.history`, `.replies`, `.list`, `.info`, `users.info`, `users.profile.get`, `team.info`, `chat.update`; the Events API page; `message.channels`; message metadata; the app manifest reference | S-A1 to S-E | scopes per method; retries and the two-hour cutoff; metadata on posts and in history and events |
| https://camel.apache.org/components/next/slack-component.html, `github2-component.html`, `google-drive-component.html` | S-D1, G-D1, D-D1 | as the rows give |
| Activepieces at `8fc319b517`: `slack` (`package.json`, `src/index.ts`, `src/lib/auth.ts`, `triggers/new-message-in-channel.ts`, `common/utils.ts`), `github` (`package.json`, tree, `src/lib/auth.ts`, `trigger/register-trigger.ts`), `google-drive` (`package.json`, tree, `src/lib/auth.ts`, `triggers/new-or-updated-file.ts`, `common/drive-poll.ts`); latest release and last Slack-piece commit (API) | S-D2, G-D2, D-D2 | fixed grants; webhook-installing triggers; `drive` scope; time-based polling |
| GitHub docs: REST contents; fine-grained permissions; best practices; repository webhooks; events; webhook payloads; failed deliveries | G-B1 to G-E, GH-1, GH-2 | `sha` precondition and 409; permissions per endpoint; ETags; no automatic redelivery; events API limits |
| https://developers.google.com/workspace/drive/api/guides/configure-mcp-server; MCP tool reference `update_file`, `upload_file_revision`; a web search for that reference | D-B1, GD-1 | 18 tools; `drive.readonly`, `drive.file`; `etag` precondition; File and Revision returned |
| Drive API: scopes guide; changes guide and `changes` reference; push guide; `files.update` reference; File resource reference; a web search on v3 preconditions | D-C, D-E, GD-1, GD-2 | no documented v3 precondition; `version` field; channel lifetimes; change fields |

## Calls made, with their reasons

1. **The call words.** Adopt, wrap and build are defined at the file's head so every call reads the same way; using a client library behind byoo's adapter is *wrap*, own HTTP client is *build*.
2. **Rows.** One row per named component of each candidate (R-11). The processor node has a row though it makes no platform call, because it carries a GitHub token setting. KOI-net has no Drive row: no public component exists, and a row drawn from a private read is ruled out (R-4, R-6).
3. **Third-party MCP servers not rowed.** The registry's 35 Slack and 12 Drive names are counted and their query given; none is a candidate's named component, and picking one would rest on no D-1 criterion.
4. **The bridge node is an actuator.** It is a public KOI-net node that acts on a platform, so R-4's search for a public KOI-net actuator node finds one by powers, though none by label.
5. **Gaps with alternatives (the standing rule, part 1).** Six platform gaps (SL-1, SL-2, GH-1, GH-2, GD-1, GD-2) are each named in `platforms.md` with their alternatives and a preferred default; none is deferred. Component gaps are findings, handled by the calls. A scored trade of each gap in the design record's form was not made here, to keep the unit inside its size; it is reported to the PM.
6. **The calls rest on the tables and findings alone**, not on any layer's numbers (the brief). They part by side where the rows part (default 6).
7. **Past trades (the standing rule, part 2).** S9 (the actuator) criteria 1 and 2 are touched by SL-1, GH-2 and GD-1: two of three platforms document no conditional write for most writes and none offers an idempotency key, so C-B1.2 and C-B5.26 are met at the platform only by restricting the actuation's form (append-only posts, contents writes, new files) or through Drive's MCP server. Reported to the PM for reopening; whether a post to a new record meets C-B1.2 is a question of the contract's meaning, his (R-15). S8 (the sensor): no cell touched found.

## Checks

```
$ uv run --frozen ruff format --check notes/mission-3/research/hookup-layer
2 files already formatted
$ uv run --frozen python scripts/check_vocabulary.py --terms scripts/vocabulary-prose-terms.txt --base notes/mission-3/research/hookup-layer
vocabulary: no listed word in notes/mission-3/research/hookup-layer (13 terms, 0 allowed hits)
$ uv run --frozen pytest tests/scripts/test_no_local_paths.py -q
2 passed in 0.41s
```
