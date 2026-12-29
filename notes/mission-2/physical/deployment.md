# Deployment: processes, stores, adapters, image and the four boundaries (WP15 D-4)

Written 27 Dec 2026 from the physical decision records, which are all `proposed`; this record decides nothing. It says what they settle and cites the record behind a claim by PD id or by `boundaries.md` row where it can (section numbers are that file's); a claim with no cite is this record's reading of the PDs it names, and the test pins the ones that carry a number or a name. Where no record decides, the text says **carried** and names the package that must, and where two records disagree, section 9 states the disagreement and does not settle it. A figure that may move (line counts, scores) is cited by record, not repeated.

## 1. What runs

One deployment is one process in one container; one image serves one game; two deployments are two containers (PD-9). The process serves the game over MCP and holds its own stores. The command line is a second entry into the same code, a separate adapter that imports no `mcp` (PD-1); whether it runs inside that process's container or owns stores of its own is not decided (gap 3). Nothing else is hosted by byoo: no database server, no broker, no session store (PD-1: stateless HTTP; PD-4 and PD-5: files and embedded SQLite).

```text
 players (agents)                        command (outer loop)             custodian (keeper)
   |  MCP over HTTP (bearer)  or stdio     | versioned declarations          | builds image, hosts it,
   |  CLI (placement: gap 3)               |  = game package in the image    | supplies the verifier (PD-7)
   v                                       v   (no request path, C-1)        v
 +------------------------------ container: one byoo process (uid 65532) --------------------------+
 | MCP adapter: Starlette + mcp 2.x seam (PD-1)   | CLI adapter (PD-1; where: gap 3)                |
 | core: identify (PD-7) -> observation -> decide -> actuate -> persist                             |
 | stores: log JSONL (PD-4) /var/lib/byoo/log ; held.db, jobs.db (PD-5) /var/lib/byoo/state         |
 | adapters (PD-6): rdf, sqlite, sysml, mongo, lazily imported                                      |
 +--------------------------------------------------------------------------------------------------+
        | world adapters: HTTP/TCP/file out                     ^ authority: verifier -> issuer (JWKS)
        v                                                       |
   world: systems of record (RDF, SQLite, SysML v2, MongoDB)      custodian's authority (PD-7)
```

## 2. Component, process, package, extra

| Component | Process | Package (distribution) | Extra | Cited |
|---|---|---|---|---|
| Core engine, role check, identify contract, stand-in file | the deployment process | `byoo` (core) | none | PD-7, PD-8 |
| MCP seam, envelope, catalogue, verifier hook, Starlette app | the deployment process | the MCP adapter package (named `byoo-surface` in PD-1; see gap 1) | none | PD-1, PD-7 |
| MCP SDK `mcp>=2.4.1,<3` and its tree (starlette, uvicorn among it) | the deployment process | the MCP adapter package only; the core imports none | none | PD-1 |
| Command line | carried: in the deployment process's container, or a process with stores of its own (gap 3) | carried (package and entry point not named) | none | PD-1 |
| Log store (JSON Lines) | the deployment process | `byoo` core, `byoo/stores/` | none | PD-4 |
| Held-state and job stores: the in-memory default (the base) and the SQLite hookup with its shared helper | the deployment process | `byoo`: the default in the base; the SQLite hookup under `byoo/stores/`, outside it | none (stdlib) | PD-5 |
| RDF adapter, RDF representation (loader, conformance runner, Turtle view) | the deployment process | `byoo`, `byoo.adapters.rdf` and RDF modules | `rdf` (rdflib, pyshacl) | PD-6, PD-8 |
| SQLite world adapter | the deployment process | `byoo`, `byoo.adapters.sqlite` | none (stdlib) | PD-6 |
| SysML v2 adapter | the deployment process | `byoo`, `byoo.adapters.sysml` | none (stdlib `urllib.request`) | PD-6 |
| MongoDB adapter | the deployment process | `byoo`, `byoo.adapters.mongo` | `mongo` (pymongo, dnspython) | PD-6 |
| Verifier (OIDC) | not shipped; the adopter supplies it to the transport | later, perhaps an `auth` extra (a proposal, not a call) | none now | PD-7 |
| Hosted oracle | carried: runs where the game's `Jobs` hooks run, in the deployment process | the game's package | none | PD-5 |
| Image definition | build time only | a container file under `deploy/` | `--extra rdf` or `--extra mongo` per game | PD-9 |

## 3. The MCP server process and its transports

- **Transports** are stdio and stateless Streamable HTTP; no other (PD-1). The catalogue is the same for every connection, role-filtered per call, `ttlMs` and `cacheScope: private` on every `tools/list` (PD-1).
- **HTTP.** The MCP adapter builds its own Starlette app (PD-7, R-J): a `BearerAuthBackend` subclass turns a typed `AuthorityUnreachable` into `AuthenticationError`, and `on_error` answers 503 for an unreachable authority and 401 for a credential not verified. The settings are `AuthSettings.resource_server_url` with `validate_token_resource=True`; the verifier must set `AccessToken.expires_at` and `AccessToken.resource` (PD-7). The bearer token is passed unchanged to identify, which answers from the verification the middleware made, by digest (PD-7). Bind address and port: **carried: to phase 4** (PD-9 names none; the first mission's `deploy/Containerfile` used 8000, which no PD adopts).
- **stdio.** Identify runs in the core and the envelope carries the typed outcome; a failed identify gives an empty `tools/list` (PD-1). The credential comes from the environment (PD-7); how a container receives it is **carried: to phase 4**.
- **Credentials at rest.** None kept: the adapter copies out issuer, subject and groups and drops the token (PD-7, K-3). The stand-in file of verified claim sets is keyed by credential digest, read only (PD-7). The actor is `Who.subject` = `<iss>#<sub>` (PD-7, R-I).
- **Health.** `/healthz`, HTTP only; a stdio deployment has none (PD-9). No PD says how the unauthenticated route sits beside the bearer middleware (gap 7).
- **Concurrency.** One resolution at a time, a per-deployment resolution lock whose kind PD-1 names PD-5 as owner of and PD-5 carries to phase 4, default an asyncio lock if the MCP adapter is async (gap 8). One process per deployment (PD-9), not replicated (PD-4: one owning process per root; PD-5: WAL is local only).
- **Rate limiting** is in the MCP adapter, not the core (PD-1).

## 4. The command line

PD-1 settles only that the command line is a separate in-process adapter over the same interface, importing no `mcp`. Its package, entry point, and whether it runs in the deployment process's container or owns stores of its own are **carried: to phase 4** (gap 3); in a distroless image it also has no shell to be started from (gap 18). If it ran beside a live server on the same roots it would be a second writer, which PD-4 and PD-5 do not allow (gap 3). On the command line identify runs in the core and the envelope carries the typed outcome (PD-1, PD-7). Mission R-2 requires it to run each example from the image (`MISSION-2.md`).

## 5. The stores

| Store | File | Volume | Single writer | Cited |
|---|---|---|---|---|
| `verbose_store`, each of `ledger_stores` | `<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`; `<root>/<store>/retention.jsonl` | `/var/lib/byoo/log` | one owning process per root; `O_APPEND` line writes, `fsync` | PD-4 |
| `held_state` | `held.db` (`held(key, value, ver)`, keys `sigma:<case>`, `y`, `n`) | `/var/lib/byoo/state` | one process; every resolution writes `n`, which serialises resolutions | PD-5 |
| `oracle_jobs` | `jobs.db` beside `held.db` | `/var/lib/byoo/state` | the server process, where the `Jobs` hooks run | PD-5 |
| `authority_state` | the stand-in file, read only | not named (gap 9) | none: never written | PD-7 |
| `world_state` | the owner of the system of record | outside byoo | not byoo's: no column, trigger or log table added | PD-6 (F-I3) |

- **Ownership and permissions.** Both volume directories exist in the image, owned by uid 65532; only a named volume inherits that, and a host bind mount owned by another uid is not writable, so a fresh volume fails with `unable to open database file` (PD-9). The SQLite files are pre-created `0600` (PD-5).
- **Local disk.** WAL is local only (PD-5), so the state volume must be a local filesystem, not a network one. The log's slugs are safe on a case-insensitive volume (PD-4).
- **Order and recovery.** A resolution appends its entries first, then commits held state; each entry carries `n`; on open, a log ahead of the held `n` is a divergence and the next resolution answers `cannot_be_determined` until the custodian reconciles it (PD-5, PD-4 `last_n()`). Reconciliation is the custodian's act, with no tool named (gap 10).
- **Retention** is per store, in days, deleting whole `date=` directories at open and on the first append after the date changes; no timer thread (PD-4). Jobs expire after `job_ttl`, 24 hours by default, stamped from the bound clock sensor (PD-5).
- **Cheap swap.** SQLite per date for the log is PD-4's named alternative, the chief engineer's call.

## 6. The adapters and their extras

Modules `byoo.adapters.{rdf,sqlite,sysml,mongo}` in the one `byoo` distribution, imported lazily; extras `rdf` and `mongo`; SQLite and SysML v2 need none (PD-6). `byoo[rdf]` brings rdflib and pyshacl, the second needed by the conformance runner and not the adapter (PD-6, PD-8); the core's runtime dependencies are none beyond the standard library (PD-8). The extra's modules sit under `src/byoo`, so mission R-12's count includes them until the chief engineer rules otherwise; PD-6 and PD-8 give both readings (ruling R-K).

| Adapter | Reaches | Token | Failure answer | Cited |
|---|---|---|---|---|
| RDF | a document, file or SPARQL endpoint | digest of the subject's description; write compares the document digest, then replaces it | `Refused` stale; `Unreachable` cannot be determined | PD-6 |
| SQLite | one database file on one host | version column, else a row digest; `mode=ro` reader and one writer connection | `rowcount 0` is `Refused` | PD-6, PD-5 |
| SysML v2 | an OMG Systems Modeling API over HTTP | branch head commit id; elements by digest | 409 or 412 `Refused`; 401 or 403 a refusal of authority; 5xx or network `Unreachable` | PD-6 |
| MongoDB | a server or replica set | `version` field, else a digest | `matched_count 0` is `Refused`; change stream only on a replica set | PD-6 |

Credentials for a system of record are the caller's, passed in; byoo stores none (PD-6, SysML). Where and how a container receives them is **carried: to phase 4**.

## 7. The image

- **Definition** (PD-9): a container file under `deploy/`, two stages, local build only. Builder `python:3.13-slim-trixie` with `uv` from `ghcr.io/astral-sh/uv:0.14.0`; final `gcr.io/distroless/python3-debian13:nonroot`, uid 65532, no shell, exec-form entrypoint, Python as PID 1 (PD-9 also asks for an init: gap 17).
- **Build command** (PD-9): `uv sync --frozen --no-default-groups --no-editable --compile-bytecode`, with `--package` for the MCP adapter and the game's packages and `--extra rdf` or `--extra mongo` where the game needs one. `--no-default-groups` is required. The venv's `python` links are repointed to `/usr/bin/python3`. The `docker build` or compose line is **carried: to phase 4**; digests are recorded by whoever builds (PD-9).
- **Run** (PD-9): `--read-only`, `tmpfs` on `/tmp`, `cap_drop: ALL`, `no-new-privileges`, an init so an oracle job's children are reaped (gap 17). Volumes `/var/lib/byoo/state` and `/var/lib/byoo/log`, owned by 65532.
- **Health check:** exec-form Python against `/healthz`, HTTP only (PD-9).

### Environment names

The records name roles that an environment variable or a flag must fill, and none names the variable. Phase 4 must fix each, so they sit here together (gap 4).

| Name | Role | Owner PD | Status |
|---|---|---|---|
| stdio credential variable | the credential of a stdio or command-line caller | PD-7, PD-9 | carried: to phase 4 (PD-7 says the environment; PD-9 says the variable changes with the image) |
| HTTP bind address and port | where the Starlette app listens | PD-1, PD-9 | carried: to phase 4 |
| state root | the directory holding `held.db` and `jobs.db` (the path `/var/lib/byoo/state` is PD-9's) | PD-5, PD-9 | carried: to phase 4 |
| log root | the directory holding the log stores (the path `/var/lib/byoo/log` is PD-9's) | PD-4, PD-9 | carried: to phase 4 |
| system-of-record credentials | what an adapter needs to reach its system of record | PD-6 | carried: to phase 4 (gap 14) |

## 8. The four boundaries, physically

### Players

Lives behind the MCP adapter (HTTP or stdio) and the command line, whose placement is open (gap 3) (PD-1; `boundaries.md` section 2). Over HTTP the network edge is the bearer token and the MCP adapter's Starlette app; over stdio, the process's parent. **In:** a credential and a draft. **Out:** one envelope (outcome, result, entries, listing, processed), with no credential in any field (PD-1; O-1). **Fails how:** a token not verified is 401; an unreachable authority is 503, the typed outcome in the body and the diagnostic log and not the trail (PD-1, PD-7, R-J). A missing token is a bare 401 outside the trail: a gap against C-B5.2 and C-P4.1, carried to D-8 as a proposed revision (PD-1, PD-7). On stdio and the command line the envelope carries `cannot_be_determined` for an unreachable authority (PD-7). A store's declined append leaves the outcome `allowed`, with the cannot-be-determined in `entries` (PD-1; `boundaries.md` section 7, row 6).

### World

Lives behind the adapters, inside the deployment process, reaching the systems of record over whatever each client uses: file, SQLite, HTTP or MongoDB wire (PD-6; `boundaries.md` section 3). Network placement and any rule for remote stores: **carried: to phase 4** (mission OD-2 allows remote stores; no PD fixes a network). **In:** reads by handle with a token; writes only on a permissible decision, with the expected token. **Out:** the world's result, never a player's request (O-3). **Fails how:** `Refused(current_token)` becomes the move result `stale`; `Unreachable` becomes `cannot_be_determined`; a changed reading with no signal answers "cannot say, re-read" (PD-6). The SysML write has a race between its head check and its post, declared in the write's scope (PD-6).

### Command

Has no process of its own: it is the game's package, installed in the image, and the inventory hosts it by `image_build`. **In:** the mandate as versioned declarations, which are the game's package, installed in the image (`boundaries.md` sections 4 and 5; PD-1: an in-process fill receives the frozen `GameDeclaration`). Redeclaring is a new version, hence a new image; no wire joins command to `request`, `actuate` or `advance` (C-1). **Out:** read-only views, served only as read actions over MCP and the command line (WP15 scope D-4; mission non-goal: no adapter beyond MCP and the command line). **Fails how:** a view is a read action, so it fails as any player request does. No PD says whether a reporting pipeline may mount the log volume read-only; the scope's wording allows only read actions, so none is assumed (gap 11).

### Custodian

Lives behind the image and the volumes: authority, storage, oracle host, clock sensor, image (`boundaries.md` section 5; scope D-4). **Authority:** the transport's verifier, supplied by the adopter; byoo ships none, and the stand-in file serves tests and local use as an assertion, not an authentication (PD-7). **Storage:** section 5. **Oracle host:** `jobs.db` and the `Jobs` hooks, in the deployment process; byoo stores no job result (PD-5; K-4). **Clock sensor:** stamps the log and any game may bind it; its physical source is **carried: to phase 4** (no PD; PD-4 and PD-5 use it; gap 16). **Image:** PD-9. **Fails how:** an unreachable authority is 503 or `cannot_be_determined`; a locked database is `cannot_be_determined`; a held-state divergence is `cannot_be_determined` until reconciled (PD-1, PD-5). Publishing, fingerprinting and refusing an undeclared rules version (K-5) is custodian-owned and physical, and no PD realises it (gap 12).

## 9. Gaps and contradictions found among the records

1. **Package name.** `MISSION-2.md` ("No `byoo-surface`": the package, command, image and MCP server carry byoo's names) against PD-1 ("installed as `byoo-surface`") and PD-9 (`--package byoo-surface`).
2. **MCP line against the workspace lock.** PD-1 moves the MCP adapter to `mcp>=2.4.1,<3`; the `scat-tools` `mcp` extra pins `<2` under one lock, and PD-9's `--package scat-tools` meets it.
3. **The command line's placement.** PD-4 and PD-5 allow one owning process per store root; PD-1 makes the command line a separate in-process adapter and PD-9 runs one process per deployment. Two readings fit: the command line runs in the deployment process's container (a second process on the same roots, hence a second writer), or it owns stores of its own (separate roots, so it sees no server's state). No record says which; the inventory marks it `placement: carried`.
4. **Ports and environment.** PD-9 names no port and no environment variables; the first mission's set is not adopted. The names to fix are in the table in section 7.
5. **Container file against the PD-9 definition.** The existing `deploy/Containerfile` uses uid 10001, `/var/lib/byoo-surface`, git, `--no-dev` and Python 3.12; PD-9 changes all of them (it says so) and routes the change to phase 4.
6. **Python 3.13 in the image, 3.12 in CI** (PD-9 flags it).
7. **`/healthz` and authentication.** PD-9 relies on an unauthenticated `/healthz`; PD-1 and PD-7 describe the Starlette app and bearer middleware without that route.
8. **Resolution lock's owner.** PD-1 names PD-5 as the owner of the resolution lock's kind; PD-5 disclaims PD-1 and carries the kind to phase 4 (default an asyncio lock if the MCP adapter is async). The records agree it is undecided and disagree on who decides.
9. **`authority_state` location.** PD-7 names the stand-in file, not where it sits; PD-9's volumes are two, and the stand-in is neither.
10. **Reconciliation.** PD-5 requires the custodian to reconcile a divergence, with no tool or procedure in any record.
11. **Command's read path.** `boundaries.md` section 4 says views are read by reporting pipelines "of the readers of S_chi, S, held and the systems"; scope D-4 allows only read actions. The log volume's read-only mount is undecided.
12. **No PD realises K-5** (rules versions published, fingerprinted, refused if undeclared). What is fingerprinted (the game's declarations, an image tag, an image digest?) and where a version is published are questions no record answers; PD-1 names a fingerprint only for an out-of-process fill's data part, and PD-9 says digests are recorded by whoever builds.
13. **Extra mounts.** The RDF adapter writes a document by temp file and `os.replace`, and a SQLite world file belongs to the owner of the system of record; with `--read-only` and `/tmp` on tmpfs, both need their own mounts, and PD-9 has only two volumes. The temp file must share the document's filesystem. PD-6 adds that a `mode=ro` reader on a WAL database needs a writable directory or an existing `-shm` file, else the open fails and the adapter reports `Unreachable`: a read-only mount of a world file's directory would make every read cannot-be-determined.
14. **Credentials for systems of record and the stdio credential** have no secret-delivery decision (PD-6, PD-7).
15. **The `rdf` extra's weight.** PD-6 notes `byoo[rdf]` pulls pyshacl for an adapter that does not need it; PD-8 takes that cost.
16. **Clock source.** The clock sensor stamps the log (PD-4) and the job expiry (PD-5), and any game may bind it; no record says what supplies it in a container (the host clock, a time service, a game's own binding).
17. **PID 1 and the init.** PD-9 says the exec-form entrypoint makes Python PID 1, and also asks for an init so an oracle job's children are reaped. Either the entrypoint runs under the init or Python is PID 1 and orphaned children are not reaped; the record says both.
18. **The command line in a distroless image.** The final stage has no shell and one exec-form entrypoint (PD-9), so no record says how the command line is started in it: a second entrypoint, a second image, or `docker exec` into a running container. The `docker exec` case is a second process on `held.db` and the log (gap 3). Mission R-2 requires the command line to run each example from the image.
19. **Two deployments and the volumes.** Mission R-14 requires two deployments of one game side by side with separate state, cases and logs, and PD-9 says two deployments are two containers. Each needs its own pair of volumes, and deployments must never share a volume: that would be two writers on one root (PD-4, PD-5). No record states the rule, and nothing checks it.
20. **The MCP adapter's git store against the final stage.** PD-9 says an MCP adapter that keeps `byoo_surface/stores/git.py` cannot be built on a distroless final stage (no `git` binary), so the fallback applies; PD-8 says `stores/git.py` imports `byoo.records`, which its move changes. A decision on whether the git store stays is needed before phase 4, and PD-9's reopening says to re-run the spike if it does.
21. **Keys, backup and restore.** No record says where a verifier's keys, a system of record's credentials or the stdio credential are kept (gap 14 is only their delivery), nor how the two volumes are backed up or restored, in what order, or how a restored held state meets a log that is ahead of it (PD-5's divergence result).
22. **Schema upgrades and migrations.** PD-5 uses `user_version` as the held state's schema version and PD-2 names the stored line's `byooschema`; no record says what an image upgrade does to existing volumes whose schema is older, or who runs a migration.
23. **Where the diagnostic log goes.** PD-1 and PD-7 put the typed 401 and 503 outcomes in the body and in a diagnostic log, which no record defines as a store, a stream or a volume; stdout capture is not stated, and under `--read-only` with two volumes it has no named home.
24. **Restart and crash behaviour.** No record gives a restart policy, says what `/healthz` reports (process alive, stores open, authority reachable), or says what a graceful shutdown does beyond PD-4's `fsync` by default and PD-5's `synchronous=FULL`.
25. **Egress network and DNS.** A verifier fetching an issuer's JWKS (PD-7), the SysML v2 and RDF adapters, and MongoDB, including an `+srv` name resolved with dnspython (PD-6), need outbound network and DNS from a container whose network no record describes.

## 10. Machine-readable inventory

```yaml
deployment:
  processes:
    - id: deployment_process
      pd: [PD-1, PD-7, PD-9]
      transports: [stdio, http]
      user: 65532
      replicas: 1
      packages: [byoo, "MCP adapter: <name carried, gap 1>"]
      extras: [rdf, mongo]
      dependencies:
        - {name: "mcp", pd: PD-1}
        - {name: "starlette", pd: PD-1}
        - {name: "uvicorn", pd: PD-1}
        - {name: "rdflib", pd: PD-8}
        - {name: "pyshacl", pd: PD-8}
        - {name: "pymongo", pd: PD-6}
        - {name: "dnspython", pd: PD-6}
        - {name: "sqlite3", pd: PD-5}
    - id: cli_adapter
      pd: [PD-1]
      placement: carried
      transports: []
      packages: [carried]
      extras: []
      dependencies: []
    - id: image_build
      pd: [PD-9]
      packages: [byoo, "MCP adapter: <name carried, gap 1>"]
      extras: [rdf, mongo]
      dependencies:
        - {name: "uv", pd: PD-9}
  volumes:
    - {id: state_volume, path: /var/lib/byoo/state, pd: [PD-5, PD-9], files: [held.db, jobs.db], owner_uid: 65532, mode: "0600 files"}
    - {id: log_volume, path: /var/lib/byoo/log, pd: [PD-4, PD-9], files: [entries.jsonl, retention.jsonl], owner_uid: 65532}
  ports:
    - {id: mcp_http, pd: [PD-1, PD-9], number: carried, healthz_path: /healthz}
  extras:
    - {id: rdf, pd: [PD-6, PD-8], brings: [rdflib, pyshacl]}
    - {id: mongo, pd: [PD-6], brings: [pymongo, dnspython]}
  boundaries:
    - {id: players, pd: [PD-1, PD-7], hosted_by: [deployment_process, cli_adapter], fails: {http_unverified: 401, http_authority_unreachable: 503}}
    - {id: world, pd: [PD-6], hosted_by: [deployment_process], fails: {refused: stale, unreachable: cannot_be_determined}}
    - {id: command, pd: [PD-1], hosted_by: [image_build], fails: {}}
    - {id: custodian, pd: [PD-4, PD-5, PD-7, PD-9], hosted_by: [deployment_process, state_volume, log_volume, image_build], fails: {divergence: cannot_be_determined}}
```
