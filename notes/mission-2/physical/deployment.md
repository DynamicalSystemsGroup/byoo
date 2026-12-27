# Deployment: processes, stores, adapters, image and the four boundaries (WP15 D-4)

Written 27 Dec 2026 from the physical decision records, which are all `proposed`; this record decides nothing. It says what they settle and cites each claim by PD id or by `boundaries.md` row (section numbers are that file's). Where no record decides, the text says **carried** and names the package that must. A figure that may move (line counts, scores) is cited by record, not repeated.

## 1. What runs

One instance is one process in one container; one image serves one class; two instances are two containers (PD-9). The process serves the class over MCP and holds its own stores. The command line is a separate in-process adapter that imports no `mcp` (PD-1). Nothing else is hosted by byoo: no database server, no broker, no session store (PD-1: stateless HTTP; PD-4 and PD-5: files and embedded SQLite).

```text
 operators (agents)                      command (outer loop)             custodian (keeper)
   |  MCP over HTTP (bearer)  or stdio     | versioned declarations          | builds image, hosts it,
   |  CLI (in-process)                     |  = class package in the image   | supplies the verifier (PD-7)
   v                                       v   (no request path, C-1)        v
 +------------------------------ container: one byoo process (uid 65532) --------------------------+
 | surface: Starlette app + mcp 2.x seam (PD-1)   | CLI adapter (PD-1)                              |
 | core: identify (PD-7) -> observe -> decide -> land -> persist                                    |
 | stores: log JSONL (PD-4) /var/lib/byoo/log ; held.db, jobs.db (PD-5) /var/lib/byoo/state         |
 | adapters (PD-6): rdf, sqlite, sysml, mongo, lazily imported                                      |
 +--------------------------------------------------------------------------------------------------+
        | world adapters: HTTP/TCP/file out                     ^ authority: verifier -> issuer (JWKS)
        v                                                       |
   world: systems (RDF doc, SQLite file, SysML v2 API, MongoDB)   custodian's authority (PD-7)
```

## 2. Component, process, package, extra

| Component | Process | Package (distribution) | Extra | Cited |
|---|---|---|---|---|
| Core engine, role check, identify contract, stand-in file | the instance process | `byoo` (core) | none | PD-7, PD-8 |
| MCP seam, envelope, catalogue, verifier hook, Starlette app | the instance process | the surface package (named `byoo-surface` in PD-1; see gap 1) | none | PD-1, PD-7 |
| MCP SDK `mcp>=2.4.1,<3` and its tree (starlette, uvicorn among it) | the instance process | the surface package only; the core imports none | none | PD-1 |
| Command line | the instance process, or a second one (gap 3) | carried (package and entry point not named) | none | PD-1 |
| Log store (JSON Lines) | the instance process | `byoo` core, `byoo/stores/` | none | PD-4 |
| Held-state and job stores, shared SQLite helper | the instance process | `byoo` core, `byoo/stores/` | none | PD-5 |
| RDF adapter, RDF representation (loader, conformance runner, Turtle view) | the instance process | `byoo`, `byoo.adapters.rdf` and RDF modules | `rdf` (rdflib, pyshacl) | PD-6, PD-8 |
| SQLite world adapter | the instance process | `byoo`, `byoo.adapters.sqlite` | none (stdlib) | PD-6 |
| SysML v2 adapter | the instance process | `byoo`, `byoo.adapters.sysml` | none (stdlib `urllib.request`) | PD-6 |
| MongoDB adapter | the instance process | `byoo`, `byoo.adapters.mongo` | `mongo` (pymongo, dnspython) | PD-6 |
| Verifier (OIDC) | not shipped; the adopter supplies it to the transport | later, perhaps an `auth` extra (a proposal, not a call) | none now | PD-7 |
| Hosted processor | carried: runs where the class's `Jobs` hooks run, in the instance process | the class's package | none | PD-5 |
| Image definition | build time only | a container file under `deploy/` | `--extra rdf` or `--extra mongo` per class | PD-9 |

## 3. The MCP server process and its transports

- **Transports** are stdio and stateless Streamable HTTP; no other (PD-1). The catalogue is the same for every connection, role-filtered per call, `ttlMs` and `cacheScope: private` on every `tools/list` (PD-1).
- **HTTP.** The surface builds its own Starlette app (PD-7, R-J): a `BearerAuthBackend` subclass turns a typed `AuthorityUnreachable` into `AuthenticationError`, and `on_error` answers 503 for an unreachable authority and 401 for a credential not verified. The settings are `AuthSettings.resource_server_url` with `validate_token_resource=True`; the verifier must set `AccessToken.expires_at` and `AccessToken.resource` (PD-7). The bearer token is passed unchanged to identify, which answers from the verification the middleware made, by digest (PD-7). Bind address and port: **carried: to phase 4** (PD-9 names none; the first mission's `deploy/Containerfile` used 8000, which no PD adopts).
- **stdio.** Identify runs in the core and the envelope carries the typed outcome; a failed identify gives an empty `tools/list` (PD-1). The credential comes from the environment (PD-7); how a container receives it is **carried: to phase 4**.
- **Credentials at rest.** None kept: the adapter copies out issuer, subject and groups and drops the token (PD-7, K-3). The stand-in file of verified claim sets is keyed by credential digest, read only (PD-7). The actor is `Who.subject` = `<iss>#<sub>` (PD-7, R-I).
- **Health.** `/healthz`, HTTP only; a stdio instance has none (PD-9). No PD says how the unauthenticated route sits beside the bearer middleware (gap 7).
- **Concurrency.** One step at a time, a per-instance step lock whose kind PD-1 carries to PD-5 and PD-5 leaves to PD-1 (gap 8). One process per instance (PD-9), not replicated (PD-4: one owning process per root; PD-5: WAL is local only).
- **Rate limiting** is in the surface, not the core (PD-1).

## 4. The command line

PD-1 settles only that the command line is a separate in-process adapter over the same interface, importing no `mcp`. Its package, entry point, and whether it opens the stores itself or calls a running server are **carried: to phase 4** (gap 3). On the command line identify runs in the core and the envelope carries the typed outcome (PD-1, PD-7). Mission R-2 requires it to run each example from the image (`MISSION-2.md`).

## 5. The stores

| Store | File | Volume | Single writer | Cited |
|---|---|---|---|---|
| `verbose_store`, each of `logging_stores` | `<root>/<store>/date=<UTC date>/case=<slug>~<hash>/entries.jsonl`; `<root>/<store>/retention.jsonl` | `/var/lib/byoo/log` | one owning process per root; `O_APPEND` line writes, `fsync` | PD-4 |
| `held_state` | `held.db` (`held(key, value, ver)`, keys `sigma:<case>`, `y`, `n`) | `/var/lib/byoo/state` | one process; every step writes `n`, which serialises steps | PD-5 |
| `processor_jobs` | `jobs.db` beside `held.db` | `/var/lib/byoo/state` | the server process, where the `Jobs` hooks run | PD-5 |
| `authority_state` | the stand-in file, read only | not named (gap 9) | none: never written | PD-7 |
| `world_state` | the system owner's | outside byoo | not byoo's: no column, trigger or log table added | PD-6 (F-I3) |

- **Ownership and permissions.** Both volume directories exist in the image, owned by uid 65532; only a named volume inherits that, and a host bind mount owned by another uid is not writable, so a fresh volume fails with `unable to open database file` (PD-9). The SQLite files are pre-created `0600` (PD-5).
- **Local disk.** WAL is local only (PD-5), so the state volume must be a local filesystem, not a network one. The log's slugs are safe on a case-insensitive volume (PD-4).
- **Order and recovery.** A step appends its entries first, then commits held state; each entry carries `n`; on open, a log ahead of the held `n` is a divergence and the next step answers `cannot_be_determined` until the custodian reconciles it (PD-5, PD-4 `last_n()`). Reconciliation is the custodian's act, with no tool named (gap 10).
- **Retention** is per store, in days, deleting whole `date=` directories at open and on the first append after the date changes; no timer thread (PD-4). Jobs expire after `job_ttl`, 24 hours by default, stamped from the bound clock sensor (PD-5).
- **Cheap swap.** SQLite per date for the log is PD-4's named alternative, the chief engineer's call.

## 6. The adapters and their extras

Modules `byoo.adapters.{rdf,sqlite,sysml,mongo}` in the one `byoo` distribution, imported lazily; extras `rdf` and `mongo`; SQLite and SysML v2 need none (PD-6). `byoo[rdf]` brings rdflib and pyshacl, the second needed by the conformance runner and not the adapter (PD-6, PD-8); the core's runtime dependencies are none beyond the standard library (PD-8).

| Adapter | Reaches | Token | Failure answer | Cited |
|---|---|---|---|---|
| RDF | a document, file or SPARQL endpoint | digest of the subject's description; write compares the document digest, then replaces it | `Refused` stale; `Unreachable` cannot be determined | PD-6 |
| SQLite | one database file on one host | version column, else a row digest; `mode=ro` reader and one writer connection | `rowcount 0` is `Refused` | PD-6, PD-5 |
| SysML v2 | an OMG Systems Modeling API over HTTP | branch head commit id; elements by digest | 409 or 412 `Refused`; 401 or 403 a refusal of authority; 5xx or network `Unreachable` | PD-6 |
| MongoDB | a server or replica set | `version` field, else a digest | `matched_count 0` is `Refused`; change stream only on a replica set | PD-6 |

Credentials for a world system are the caller's, passed in; byoo stores none (PD-6, SysML). Where and how a container receives them is **carried: to phase 4**.

## 7. The image

- **Definition** (PD-9): a container file under `deploy/`, two stages, local build only. Builder `python:3.13-slim-trixie` with `uv` from `ghcr.io/astral-sh/uv:0.14.0`; final `gcr.io/distroless/python3-debian13:nonroot`, uid 65532, no shell, exec-form entrypoint, Python as PID 1.
- **Build command** (PD-9): `uv sync --frozen --no-default-groups --no-editable --compile-bytecode`, with `--package` for the surface and the class's packages and `--extra rdf` or `--extra mongo` where the class needs one. `--no-default-groups` is required. The venv's `python` links are repointed to `/usr/bin/python3`. The `docker build` or compose line is **carried: to phase 4**; digests are recorded by whoever builds (PD-9).
- **Run** (PD-9): `--read-only`, `tmpfs` on `/tmp`, `cap_drop: ALL`, `no-new-privileges`, an init so a processor job's children are reaped. Volumes `/var/lib/byoo/state` and `/var/lib/byoo/log`, owned by 65532.
- **Health check:** exec-form Python against `/healthz`, HTTP only (PD-9).

## 8. The four boundaries, physically

### Operators

Lives behind the MCP surface (HTTP or stdio) and the command line (PD-1; `boundaries.md` section 2). Over HTTP the network edge is the bearer token and the surface's Starlette app; over stdio, the process's parent. **In:** a credential and a draft. **Out:** one envelope (outcome, result, entries, listing, processed), with no credential in any field (PD-1; O-1). **Fails how:** a token not verified is 401; an unreachable authority is 503, the typed outcome in the body and the diagnostic log and not the trail (PD-1, PD-7, R-J). A missing token is a bare 401 outside the trail: a gap against C-B5.2 and C-P4.1, carried to D-8 as a proposed revision (PD-1, PD-7). On stdio and the command line the envelope carries `cannot_be_determined` for an unreachable authority (PD-7). A store's declined append leaves the outcome `permitted`, with the cannot-be-determined in `entries` (PD-1; `boundaries.md` section 7, row 6).

### World

Lives behind the adapters, inside the instance process, reaching the systems over whatever each client uses: file, SQLite, HTTP or MongoDB wire (PD-6; `boundaries.md` section 3). Network placement and any remote-store policy: **carried: to phase 4** (mission OD-2 allows remote stores; no PD fixes a network). **In:** reads by handle with a token; writes only on a permit, with the expected token. **Out:** the world's answer, never an operator's request (O-3). **Fails how:** `Refused(current_token)` becomes the outcome `stale`; `Unreachable` becomes `cannot_be_determined`; a changed reading with no signal answers "cannot say, re-read" (PD-6). The SysML write has a race between its head check and its post, declared in the write's scope (PD-6).

### Command

Has no process of its own. **In:** the mandate as versioned declarations, which are the class's package, installed in the image (`boundaries.md` sections 4 and 5; PD-1: an in-process fill receives the frozen `ClassDecl`). Redeclaring is a new version, hence a new image; no wire joins command to `request`, `land` or `advance` (C-1). **Out:** read-only views, served only as read actions over MCP and the command line (WP15 scope D-4; mission non-goal: no other surface). **Fails how:** a view is a read action, so it fails as any operator request does. No PD says whether a reporting pipeline may mount the log volume read-only; the scope's wording allows only read actions, so none is assumed (gap 11).

### Custodian

Lives behind the image and the volumes: authority, storage, processor host, clock sensor, image (`boundaries.md` section 5; scope D-4). **Authority:** the transport's verifier, supplied by the adopter; byoo ships none, and the stand-in file serves tests and local use as an assertion, not an authentication (PD-7). **Storage:** section 5. **Processor host:** `jobs.db` and the `Jobs` hooks, in the instance process; byoo stores no job result (PD-5; K-4). **Clock sensor:** stamps the log and any class may bind it; its physical source is **carried: to phase 4** (no PD; PD-4 and PD-5 use it). **Image:** PD-9. **Fails how:** an unreachable authority is 503 or `cannot_be_determined`; a locked database is `cannot_be_determined`; a held-state divergence is `cannot_be_determined` until reconciled (PD-1, PD-5). Publishing, fingerprinting and refusing an undeclared policy version (K-5) is custodian-owned and physical, and no PD realises it (gap 12).

## 9. Gaps and contradictions found among the records

1. **Package name.** `MISSION-2.md` ("No `byoo-surface`": the package, command, image and MCP server carry byoo's names) against PD-1 ("installed as `byoo-surface`") and PD-9 (`--package byoo-surface`).
2. **MCP line against the workspace lock.** PD-1 moves the surface to `mcp>=2.4.1,<3`; the `scat-tools` `mcp` extra pins `<2` under one lock, and PD-9's `--package scat-tools` meets it.
3. **The command line against single ownership.** PD-4 and PD-5 allow one owning process per store root; PD-1 makes the command line a separate adapter and PD-9 runs one process per instance. A command line run beside a live server would be a second writer. No record says which.
4. **Ports and environment.** PD-9 names no port and no environment variables; the first mission's set is not adopted.
5. **Container file against the PD-9 definition.** The existing `deploy/Containerfile` uses uid 10001, `/var/lib/byoo-surface`, git, `--no-dev` and Python 3.12; PD-9 changes all of them (it says so) and routes the change to phase 4.
6. **Python 3.13 in the image, 3.12 in CI** (PD-9 flags it).
7. **`/healthz` and authentication.** PD-9 relies on an unauthenticated `/healthz`; PD-1 and PD-7 describe the Starlette app and bearer middleware without that route.
8. **Step lock.** PD-1 says the kind is PD-5's carry; PD-5 says the kind is PD-1's.
9. **`authority_state` location.** PD-7 names the stand-in file, not where it sits; PD-9's volumes are two, and the stand-in is neither.
10. **Reconciliation.** PD-5 requires the custodian to reconcile a divergence, with no tool or procedure in any record.
11. **Command's read path.** `boundaries.md` section 4 says views are read by reporting pipelines "of the readers of S_chi, S, held and the systems"; scope D-4 allows only read actions. The log volume's read-only mount is undecided.
12. **No PD realises K-5** (policy versions published, fingerprinted, refused if undeclared) or the physical clock source.
13. **Extra mounts.** The RDF adapter writes a document by temp file and `os.replace`, and a SQLite world file is the system owner's; with `--read-only` and `/tmp` on tmpfs, both need their own mounts, and PD-9 has only two volumes. The temp file must share the document's filesystem.
14. **Credentials for world systems and the stdio credential** have no secret-delivery decision (PD-6, PD-7).
15. **The `rdf` extra's weight.** PD-6 notes `byoo[rdf]` pulls pyshacl for an adapter that does not need it; PD-8 takes that cost.

## 10. Machine-readable inventory

```yaml
deployment:
  processes:
    - id: instance_process
      pd: [PD-1, PD-7, PD-9]
      transports: [stdio, http]
      user: 65532
      replicas: 1
      packages: [byoo, byoo-surface]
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
      transports: []
      packages: [carried]
      extras: []
      dependencies: []
    - id: image_build
      pd: [PD-9]
      packages: [byoo, byoo-surface]
      extras: [rdf, mongo]
      dependencies:
        - {name: "uv", pd: PD-9}
  volumes:
    - {id: state_volume, path: /var/lib/byoo/state, pd: [PD-5, PD-9], files: [held.db, jobs.db], owner_uid: 65532, mode: "0600 files"}
    - {id: log_volume, path: /var/lib/byoo/log, pd: [PD-4, PD-9], files: [entries.jsonl, retention.jsonl], owner_uid: 65532}
  ports:
    - {id: mcp_http, pd: PD-1, number: carried}
    - {id: healthz, pd: PD-9, number: carried, path: /healthz}
  extras:
    - {id: rdf, pd: [PD-6, PD-8], brings: [rdflib, pyshacl]}
    - {id: mongo, pd: [PD-6], brings: [pymongo, dnspython]}
  boundaries:
    - {id: operators, pd: [PD-1, PD-7], hosted_by: [instance_process, cli_adapter], fails: {http_unverified: 401, http_authority_unreachable: 503}}
    - {id: world, pd: [PD-6], hosted_by: [instance_process], fails: {refused: stale, unreachable: cannot_be_determined}}
    - {id: command, pd: [PD-1], hosted_by: [instance_process, cli_adapter], fails: {}}
    - {id: custodian, pd: [PD-4, PD-5, PD-7, PD-9], hosted_by: [instance_process, state_volume, log_volume, image_build], fails: {divergence: cannot_be_determined}}
```
