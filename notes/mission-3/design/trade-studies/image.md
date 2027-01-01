# Trade study S13: the image definition and its build

| | |
|---|---|
| **Status** | WP28 study S13, a record of deliverable D-1 (`work-packages/WP28-scope-of-work.md`). A recommendation for the ACE's call; nothing is built and no dependency is added. |
| **Level** | Physical, for the image's definition and build only. |
| **Read at** | Contracts and `spec/` as on `dev` at `66fd988e0`: `C-B5 (Version 0.7)`, re-read at Version 0.18 in the last note below. Mission 2's `mcp-image.md` is an input (default 3). |
| **Re-read** | After S11 settles the log destination (R-7). Until then the log's place in the image is open (see Recommendation). |

## Question

What does a game's image definition hold, how is it built, and what do the template game and test support supply, so that C-B5.23 ("one image per game and one process per deployment", the definition builds locally) and mission R-11 and R-13 hold with nothing added to the base's core?

- **Serves.** `C-B5 (Version 0.18)`, the clause C-B5.23 (one image per game; two rigs of one game side by side with separate state, cases and logs; a game outside the repository runs without a change to the core; the definition builds locally) and the interface's line "one image per game and one process per deployment"; C-B5.19 (the core imports no SDK); mission G7, R-2, R-11, R-12, R-13; the glossary's *verification* and *deployment*: the image is how an adopted version reaches the custodian's facilities.
- **What Mission 2 settled.** `mcp-image.md` chose packaging P1, one image per class (now per game) and one process per instance, and left the base image, uv version, stages and digest pins to D-4. This study answers those physical points; the packaging shape stands, since no ruling or corrected clause touched it (default 3). Its scores are not carried: its alternatives were shapes, and these are definitions.
- **Not decided here.** The adapter's SDK line (S12); the log destination and the call's line (S11, which comes later); the template game's CI job and the rig in test (phase 5, D-13); whether a custodian signs or publishes (the custodian's act).

## Sources

Read for this study on 2026-12-30 unless a row says otherwise. Public pages and repository files only; no private source opened.

| Source | Licence | Last release or change | Read |
|---|---|---|---|
| [R] `notes/mission-3/research/gaps.md`, "the image definition" (the six tests, the candidates, Takes and Departs) | the repository's | the record as on `dev` | 2026-12-30 |
| [F] the first mission's `f2d8fcec:deploy/Containerfile` and `f2d8fcec:deploy/Containerfile.dockerignore`, read through git | byoo's (Apache-2.0) | the first mission | 2026-12-30 |
| [M2] `notes/mission-2/architecture/trade-studies/mcp-image.md` and `notes/mission-2/research/RS5-mcp-images.md` findings 10 to 13 | byoo's | the record as on `dev` | 2026-12-30 |
| [U] uv: using uv in Docker, https://docs.astral.sh/uv/guides/integration/docker/ | MIT OR Apache-2.0 (the uv repository's licence files, read 2026-12-29 and carried) | the page shows a footer date of 2026-12-17; uv 0.14.0 on 2026-12-17 (release feed, carried from 2026-12-29) | 2026-12-30 |
| [DL] Distroless images, https://github.com/GoogleContainerTools/distroless | Apache-2.0 (carried: LICENSE file read 2026-12-29; today's page names no licence) | the page names the `python3-debian13` image with `nonroot` and `debug` tags and states no Python version; latest commit 2026-12-19 (carried from 2026-12-29) | 2026-12-30 |
| [BK] BuildKit, https://github.com/moby/buildkit/releases | Apache-2.0 (licence read 2026-12-30 on the repository page) | v0.35.2 on 2026-12-10, v0.35.1 on 2026-11-19 | 2026-12-30 |
| [DF] Dockerfile reference, https://docs.docker.com/reference/dockerfile/ and [BP] Docker: building best practices, https://docs.docker.com/build/building/best-practices/ | Apache-2.0 (the docs repository's LICENSE) | BuildKit's Dockerfile frontend 1.29.0 on 2026-11-11; the pages show no date | 2026-12-29 (carried from the research record) |
| [CF] Containerfile(5), https://github.com/containers/common/blob/main/docs/Containerfile.5.md; Buildah, https://github.com/containers/buildah | Apache-2.0 | Buildah v1.46.1 on 2026-11-11; the page shows no date | 2026-12-29 (carried) |
| [OR] OCI Runtime Specification, https://github.com/opencontainers/runtime-spec/blob/main/config.md; [OI] OCI Image Specification, https://github.com/opencontainers/image-spec | Apache-2.0 | runtime v1.3.0 on 2025-11-04; image v1.1.1 on 2025-03-03 | 2026-12-29 (carried) |
| [SY] Syft, https://github.com/anchore/syft; SPDX https://spdx.github.io/spdx-spec/v3.0.1/; CycloneDX (ECMA-424) | Apache-2.0 (Syft, licence read 2026-12-30); Community-Spec-1.0; Ecma 2nd edition | Syft v1.58.0 on 2026-12-16, v1.57.2 on 2026-11-16 (release page, read 2026-12-30); the two formats' dates carried | Syft 2026-12-30; SPDX and CycloneDX 2026-12-29 (carried) |
| [P] `pyproject.toml::dependencies` (empty: the base has no runtime dependency) | Apache-2.0 | `66fd988e0` | 2026-12-30 |

A carried date is the research record's reading; the facts used from those rows are the ones the record states, and none is re-derived here. Cosign was read in the record and is not an alternative: it assumes a registry or an identity for its usual flow, and the image is never published ([R], Departs).

**Re-read after WP27's acceptance (`47c866fd7`).** Commit read: `66fd988e0` (the "Read at" row). `git diff 66fd988e0 47c866fd7 --stat` over the cited files: `adapter.md` 14 lines (C-B5.15's wording and the Interface's action sentence, the Version, Rests on, Refusals; C-B5.19 and C-B5.23 untouched); `pyproject.toml` and `uv.lock` unchanged. Moves nothing: *status* for *outcome* (U10) is in a clause the study does not cite; no other WP27 ruling bears on the image's definition. C-B5 was read at Version 0.7 and is now 0.8, not rewritten. **S11's settlement of the log's destination** (the process's standard error, one line and `\n` a write, taken by the image's runtime; ASCII key=value, bound 480) differs in one point from what this study assumed: it left "the log destination, a volume path set by environment" to S11. The destination is not a volume, so the image needs no path variable and no writable place for the log, and "it holds no log" stands as written. The one writable volume the definition declares serves whatever else writes (the ledger's store files, a core row still in `component_map.py`), and nothing in S11 widens it, so the closing line of the losing options ("reopen with S11, if the log destination makes the volume wider than one path") does not fire. The line's byte form and bound are the custodian's collector's concern, never the image's, so nothing in the definition depends on them; the exec-form entry point already leaves standard error to the runtime. No cell moves (I4's "only declared volumes written" and I5's "no state held" hold as scored), the totals, sweeps and draws stand, and the recommendation stands. The finding marked "left: the log destination" is resolved by S11; the rest of that sentence (the reference definition's path and the digests) is still left.

**Re-read against the contracts at the head (`df47fcbdb`, WP28-U18c).** `git diff 47c866fd7 df47fcbdb -- notes/mission-2/architecture/contracts/` on the cited clauses: C-B5 is at 0.18 (read at 0.7). C-B5.19 and C-B5.23, the two clauses the study serves, are word for word as read (`git diff` shows them unchanged), and the Interface line "one image per game and one process per deployment" is as read. C-B5.10 and C-B5.16, cited only in the Physical choices line, changed (C-B5.10 applies each of the action's rules; C-B5.16's working state now also holds the chains' heads, the spent identities and their answers, the kept coupling answers and the pool), and both still end as they did, "phase 3's" and "how it is held is phase 3's"; `grep -nE "phase 3's|physical choice"` over `adapter.md` still returns five hits (C-B5.10, C-B5.16, open points 6 and 14, and the note to open point 2 on the estimate and the role check), none concerning the image. C-B5.16's larger working state does not move I5 ("no state held: two rigs side by side stay apart"), which is about the image's two containers keeping separate state, as C-B5.23 asks; where the working state is held is S9's physical choice and, if it is a file, the one volume the definition already declares. **No cell moves; the totals, sweeps and draws stand as printed and the recommendation (A, the two-stage Containerfile) stands.**
**The engine's adoption and this study.** WP32's trade adopts CometBFT with ABCI++ as the engine's sequencing machinery (`notes/mission-3/research/reuse/recommendation.md`), and the design packet proposes its place, L-8: the CometBFT node in the image beside the game, the ABCI++ bindings own code behind the engine's interface, outside the thin core (`notes/mission-3/design/whole-design-review.md`, L-3 and L-8). That place is not yet set by a record; the ACE called WP32 accepted at Thu 31 Dec 2026, 20:39 (`work-packages/WP32-decisions.md`), and the adoption waits on the chief engineer's A1 and the round trip. This study is **not rescored against it**: a node beside the game changes what "one process per deployment" (C-B5.23, unchanged) means and bears on I5, I6 and I8 (the image's entry, the writable volume, the build's tools), and the re-read is due after the round trip, with S5, S9 and S12 (index, paragraph under the Studies table).

**Re-read after the round trip (head `071d8b516`).** Read as in S5's note, with `roundtrip/README.md` (How to run), `findings.md` (F-1, F-12) and `matrix-c7.md`'s header. No tool was run. The place of the node is L-8, proposed and set by no record; the cells below are read on it (the node in this image beside the game), and a node in a second image would void the moves. Cell by cell, the same for every option that builds the image (A to D), and for E where a bullet says so:
- **I2 (inputs as the lock holds them, no development tools), moves.** The node is an input outside the game's lock. The round trip fetches v0.38.17's release binary and checks it against the release's checksum; no stable release since 3 Feb 2025 publishes a binary (F-1), so any newer pin means a Go toolchain in the builder stage or the project's container image. The grpcio, protobuf and websockets pins join the lock. A 5 to 4, B 4 to 3, C 3 to 2, D 5 to 4; E stays 3: its cell already counts inputs the host holds outside the lock (the interpreter and operating system), and the node is one more.
- **I5 (entry by environment, a health check, one exec-form entry point), moves.** The round trip runs the node as its own process, started and stopped by its own PID (`matrix-c7.md`, Runs), beside one Python process that serves the application and runs the worker as a thread (`notes/mission-3/research/reuse/roundtrip/bindings/server.py`, `running`; `worker.md`), so one exec-form entry point needs an init or a second container, and the health check is no longer the environment's Python alone. A 5 to 4, B 5 to 4, C 3 to 2, D 5 to 4. What C-B5.23's "one process per deployment" means on this is a reading of a contract, which L-3 records he called no concern (19:30) but which stays his to set (R-15); it is named here and not made.
- **I6 (nothing in the core, no new dependency of the base), moves.** The node is a Go binary and the bindings are byoo's own code; both stay outside the core (L-8), so the core and `pyproject.toml`'s base hold, but the image gains a dependency it did not have. A 5 to 4, B 5 to 4, C 4 to 3, D 3 to 2, E 5 to 4.
- **I7 (upkeep), moves.** The supported line's security patches are the project's to follow: v0.38.17 is nine behind v0.38.27, whose notes mark security fixes (F-1), and the bindings are byoo's to keep. A 3 to 2, B 3 to 2, C 2 to 1, D 2 to 1; E stays 5, the cost moving to each host.
- **I1, I3, I4, I8, no move.** The definition is still one file built locally; the node binary is one more listed content; I4 holds if the node's home, the rig's file (WP35-C7c) and any store for records with no index (F-6 (a)) sit under the one declared volume, a build condition for phase 5 and not run here; the worker is a process beside the node, not a hookup's need.

**Rescored, the Scores table below kept.** Moved rows only (A, B, C, D, E): I2 4, 3, 2, 4, 3; I5 4, 4, 2, 4, 3; I6 4, 4, 3, 2, 4; I7 2, 2, 1, 1, 5. Totals A 3.95 (was 4.40), B 3.55 (4.00), C 3.10 (3.55), D 3.60 (4.05), E 2.50 (2.60): no flip, and A still leads D by 0.35. Sweeps at seed 4: I3 above 33.33, D leads, and I4 above 54.05, C leads, as before; I7's flip moves from above 52.63 to above 39.33, E leading. Random weights: A 86.4%, C 0.9%, D 8.3%, E 4.4%, B 0.0% (from A 90.0%, E 0.8%). Cell shifts: A 69.2%, B 11.7%, C 0.2%, D 18.9% (from 70.3, 12.9, 0.3, 16.5). The scratch script runs the checks' own `draws` and `breakpoints` on a copy of the table. **The recommendation (A) stands**, the same fall for each option. Named, not made: the node as a new binary, and whether its route is a release pinned at v0.38.17, a build from source or the project's images, is his allowance (A1's note; F-1), and the reading of C-B5.23 above is his (R-15).

## Alternatives

Each is a definition and a build for one game's image. All are own code (a definition byoo writes) except where an outside tool is added or the image is dropped. The file format is the Dockerfile's, which Buildah and Podman read as a Containerfile ([CF]); so the builder (BuildKit through Docker, or Buildah) is not what is compared: any builder that reads the format builds it, and the invocation is the template game's CI job (phase 5).

| ID | Option | Concretely | Traces to |
|---|---|---|---|
| A | **Own two-stage Containerfile**, bases pinned by digest | A builder stage runs `uv sync --frozen --no-dev --no-editable` into a virtual environment from the game's lock; the final stage, a slim Debian-based Python image, copies only that environment, runs as a numeric user that is not root, declares the one writable place as a volume, takes its configuration from the environment, and starts the adapter by exec form | [U], [BP], [CF], [R] Takes |
| B | **Own one-stage Containerfile**, the first mission's shape | One stage on a Python slim base pinned by tag; uv and the build's tree stay in the final image; the same user, volume and entry point | [F], [R] Departs |
| C | **A with a distroless final stage** | As A, but the final stage is the distroless `python3` image (`nonroot`): no shell and no package manager | [DL] |
| D | **A plus a bill of materials**: Syft run on each built image | A, then the build writes an SPDX or CycloneDX list of the image's contents beside it | [SY], [R] test 4 |
| E | **No image**: a locked `uv sync` (or `uv tool install`) on the custodian's host | The game's lock is the only definition; the process runs under the host's interpreter and user | [U] (uv itself), [R] |

Common to A to D: the image holds the base (which has no runtime dependency, [P]), the game's declarations and code, the adapter and its tree (S12's choice, behind the one seam of C-B5.19), and what the game's hookups need; it holds no log, no state and no secret. The template game and test support supply the game's copy of the definition (its package name and entry command, and any program its hookups need), the deny-all build-context list, the CI job that builds the image and serves an example (R-11), the two-rig test (R-13) and the digest of each build; the base supplies the reference definition.

Not studied, and why: a Nix-built image or a builder that needs no Containerfile (no research candidate names one, so none traces; see Losing options); signing (above).

## Criteria and weights

| ID | Criterion | Traces to | Weight |
|---|---|---|---|
| I1 | One declarative definition, built locally, publishing nothing | C-B5.23; mission R-11; [R] test 1 | 15 |
| I2 | Inputs as the game's lock holds them, no development tools | mission R-11; [R] test 2; verification | 15 |
| I3 | Contents listable and the image named by a content digest, so "as adopted" is checkable | glossary *verification*; [R] test 4 | 10 |
| I4 | Hardening: not root, read-only root possible, only declared volumes written | [R] test 3; [OR] | 15 |
| I5 | Entry configured by environment, a health check, no state held: two rigs side by side stay apart | C-B5.23; mission R-13; [R] test 5 | 10 |
| I6 | Nothing in the core; no new dependency of the base; builds with the tools a custodian has | C-B5.19; mission G7, R-12; [R] test 6 | 10 |
| I7 | Upkeep: what byoo must keep current | mission G8, R-12 | 10 |
| I8 | A game outside the repository and hookups with needs of their own (a program, a native library) | C-B5.23; mission R-13; [F] (git) | 15 |

## Scores

Scale 1 (poor) to 5 (good). Totals are weighted means (maximum 5).

| | A Two-stage | B One-stage | C Distroless | D A plus list | E No image |
|---|---|---|---|---|---|
| I1 | 5: one file, built by any builder that reads the format and published nowhere ([CF], [BK]); C-B5.23 asks exactly this | 5: as A | 5: as A | 4: as A, and Syft is a second tool run on the built image; it reads an image or directory and writes a list, and publishes nothing ([R] Takes, test 4) | 1: no definition exists, against C-B5.23's "the image definition builds locally" |
| I2 | 5: syncs frozen, no development group, non-editable, then copies the environment alone ([U]) | 4: the same flags, but uv and the build's tree ship in the final image ([R] Departs) | 3: the environment is copied to an interpreter the builder did not install; a mismatch of Python minor version or path breaks it, and no source read states the pairing (doubt scored) | 5: as A | 3: locked as the lock says, but on the host's interpreter and operating system, with no isolation from what else is installed ([U] says nothing of host installs) |
| I3 | 4: a content-digest names the build ([OI]; [R] test 4); the lock is copied into the image at a fixed path, so the game's packages are listed by reading it; the base's own packages need a layer read | 3: as A, and the extra uv and tree add contents to list; the first mission pinned by tag ([R] Departs) | 4: as A, with few operating-system packages to list | 5: a standard list of everything in the image ([SY], SPDX and CycloneDX) on top of the digest | 1: no digest and no image to list |
| I4 | 4: user set by number, one volume, a read-only root is a runtime flag the image supports if only the volume is written ([OR] `root.readonly`); the base keeps a shell and apt | 3: as A, with uv and the build's tree kept in the final image, a larger surface | 5: no shell, no package manager, a `nonroot` tag ([DL]) | 4: as A; Syft adds a list and changes nothing the image runs as ([R] test 3 is met by A's file alone) | 1: runs as the host's user; nothing drops capabilities or makes the root read-only |
| I5 | 5: ENV defaults, exec-form entry point, a HEALTHCHECK in exec form running the environment's Python ([F]); two containers are two rigs (RS5 f10, [M2]) | 5: as A | 3: the health check needs an interpreter in a shell-free image; the page states no Python guidance, so it is scored as unconfirmed ([R] Departs) | 5: as A | 3: two processes are kept apart by addresses and folders chosen by hand, not by the image |
| I6 | 5: nothing enters the core or the base's dependencies ([P]); Docker, Podman and Buildah all read the file ([CF]) | 5: as A | 4: as A, plus a base from another publisher's registry that the build must fetch | 3: as A, plus a tool (Syft, Apache-2.0) the custodian must have; none in the core | 5: nothing but uv |
| I7 | 3: the base digests, the uv version and the Python version move and are repinned by hand; uv is at 0.14.0 on 2026-12-17 against the first mission's 0.9.18 ([R] Departs) | 3: as A, and tag pins drift unseen ([F]'s own comment) | 2: as A, and the Python minor version must follow the distroless image's, which the page does not state | 2: as A, and Syft ships roughly monthly (v1.58.0, v1.57.2) with two list formats and a 3.1 candidate of one ([SY]) | 5: byoo keeps no file; the cost moves to each host |
| I8 | 4: a game edits its copy of the definition to add a program in the builder or final stage; the first mission added git this way ([F]) | 4: as A | 2: a program a hookup runs (git in the first mission) must be copied with its libraries from the builder; the page offers no package manager ([DL]) | 4: as A | 3: a host has what it has; a game outside the repository installs itself, but nothing says what it needs, so each custodian finds out |
| **Total** | **4.40** | **4.00** | **3.55** | **4.05** | **2.60** |

## Robustness

**Method (rerunnable from this text).** The totals, sweeps and draws are computed from the Scores table and the weights. Single-weight sweep: each criterion's weight runs from 0 to its top while the others keep their base proportions; the flip point is where another option first passes the leader strictly inside that range. Draws, one generator: the standard library's `random.Random(seed)`, seed 4, a fresh generator before each distribution. Random weights: for each of 20,000 draws, one `expovariate(1.0)` for each criterion in table order, normalised. Cell shifts: for each of 20,000 draws, for each option in table order and each criterion in table order, `choice((-1, 0, 1))` added to the score and clipped to 1 to 5, at base weights. A tie among leaders shares the draw equally. Shares are rounded half up from the counts (count / 200); none sits on a half.

A leads at 4.40, 0.35 ahead of D (4.05) and 0.40 ahead of B (4.00).

| Criterion (base) | Flip point of the leader (A) |
|---|---|
| I1 (15) | none in 0 to 100 |
| I2 (15) | none in 0 to 100 |
| I3 (10) | above 33.3, D leads |
| I4 (15) | above 54.05, C leads |
| I5 (10) | none in 0 to 100 |
| I6 (10) | none in 0 to 100 |
| I7 (10) | above 52.63, E leads |
| I8 (15) | none in 0 to 100 |

- **Random weights** (20,000 draws, seed 4): A 90.0%, B 0.0%, C 0.9%, D 8.3%, E 0.8%. Counts: A 18,004, C 180, D 1,658, E 158.
- **Cell shifts** (20,000 draws, seed 4): A 70.3%, B 12.9%, C 0.3%, D 16.5%, E 0.0%. B takes 2,574 draws and D about 3,302 (ties share).
- **Reading.** D is the one real rival, and it differs from A in one cost: the bill of materials added to the build. It leads only if verification weighs more than three times its base weight (I3 above 33.3). B trails because its cells equal A's or sit one below on I2, I3, I4. E and C lead under extreme single weights only (I7 above 52.63; I4 above 54.05).
- **Flip named.** If the custodian wants a standard list of contents with each image (I3 above 33.3), choose D; D's cost (I6 two points and I7 one point below A's reading) is a tool the custodian runs, never one the image or core holds.

## Recommendation

**A: byoo's own two-stage Containerfile, built locally by any builder that reads the format, in the adapter or image build.** Own code: a short file that uses uv's published pattern ([U]) and the Dockerfile format ([DF], [CF]); no tool enters the base, the core or any dependency, so `pyproject.toml` and `uv.lock` are unchanged. A lighter route does not exist: a host install (E) is lighter and fails C-B5.23's clause that the image builds, and the first mission's one stage (B) is lighter in lines and leaves uv and the build's tree in what runs. The outside tool that came closest is Syft in D; the choice flips to D if I3 passes 33.3 (the custodian wants a bill of materials with every image) or if a custodian's check needs SPDX or CycloneDX, and the cost of the flip is a tool at the custodian's, not in the image.

**What the image holds.** The base (no runtime dependency), the game's declarations and code and its lock's packages (locked, no development group, non-editable, bytecode compiled), the adapter and its tree through S12's seam, the game's own hookup needs (added to its copy), the lock file copied to a fixed path (listing the game's packages with no tool), a numeric non-root user, one volume for the one writable place, defaults in environment variables, a health check in exec form, an exec-form entry point. Bases are pinned by digest, and uv by version and digest ([BP], [U]); the first mission's tag pins and its shipped uv are the two points taken back ([R] Departs).

**What the template game and test support supply.** The game's copy of the definition; the deny-all build-context list ([F]); the CI job that builds the image, serves an example and records the digest (R-11); the test that starts two rigs from one image and shows they share nothing (C-B5.23's test, R-13); a check that the read-only flag and the dropped capabilities hold at run time ([OR]). The base supplies the reference definition only. A custodian who wants a bill of materials runs Syft on the image (custodian's tooling).

**Physical choices.** `grep -nE "phase 3's|physical choice"` over `adapter.md` returns five hits: the estimate against the role check (C-B5.10, S4), the case position's form (C-B5.16 and open points 6 and 14, S9) and the estimate across a listing (S4). None concerns the image or the build, so this study answers none of them and none is left on its account. The image's own physical points (base, uv version, stages, pins, user) are answered above and were `mcp-image.md`'s "not decided here". Left: the reference definition's path in byoo's tree and the exact digests (a build-time fact, refreshed on release); **the log destination**, a volume path set by environment, is S11's and this study is re-read after S11 (R-7).

### Physical choices answered, no finding

The reference image installs the game's lock as locked (`uv sync --frozen --no-dev --no-editable`; uv's Docker guide sets `UV_NO_DEV=1`, and the flag is the same setting) and is named by the content digest of its build, which the CI job this study supplies records (R-11 asks only for the build and serve in CI). No contract clause requires either of every game's image: C-B5.23 asks that the definition builds locally and that two rigs of one game stay apart, and `adapter.md`, `bindings.md` and `MISSION-3.md` R-11 and R-13 name no image lock and no image digest. A game's own copy of the definition may therefore differ. It would be a finding only if a clause on reproducibility or verification of the image were added to C-B5.

## Losing options and what would reopen them

- **B (one stage, the first mission's shape):** reopen if the two-stage file proves to cost the template game more than it saves, for instance if a hookup's program cannot be copied cleanly between stages (B ties A only if its I2, I3 and I4 cells rise to A's, which needs a reason the sources do not give).
- **C (distroless):** reopen when a source states a Python-specific pairing and a health check for the distroless `python3` image, and the game's hookups need no program in the final image (I2 and I5 up to 4 give C 3.80, still behind A).
- **D (bill of materials in the build):** reopen if a custodian asks for SPDX or CycloneDX with each image (I3 above 33.3), or if verification needs a signed statement; a signature then needs an identity or a local key, which a never-published image does not provide in cosign's usual flow ([R] Departs).
- **E (no image):** reopen only if C-B5.23 drops its image clause; it fails mission R-11 as written.
- **Nix-built images and builders with no Containerfile:** not studied, because no research candidate names them; reopen if a custodian's facilities forbid the container tools above or require bit-identical builds, neither of which the sources read here state.
- **Hardening the base (a smaller final stage than slim, a read-only root enforced by the file):** reopen with S11, if the log destination makes the volume wider than one path.
