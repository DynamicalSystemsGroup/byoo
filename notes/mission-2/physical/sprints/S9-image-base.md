# S9: What is the container image's base and shape?

Checked 27 Dec 2026 (record time from `TZ=America/New_York date`: first written 01:58, revised after review at 02:11). Nothing published: byoo provides the image definition, a person builds it locally, and publishing is the custodian's. The shape is easy to change (a text file), but the base fixes the build path an author's class takes, so a short sprint.

## Question and why it is hard to undo

Which base image and stage layout does the definition use, so that one process serves one instance, non-root and read-only, its stores on volumes? Moderately hard to undo: authors of classes outside the repository (mission R-14) copy the definition, and the venv's interpreter link ties the build stage to the final stage.

## Handed-on items closed

- `RS5-mcp-images.md`, "What byoo takes ... Options for D-2 and D-4": one or two stages, digest or tag pins, base image and uv version.
- `notes/mission-2/architecture/trade-studies/mcp-image.md` packaging P1 (one image per class, one process per instance): kept; this sprint chooses the base under it.
- The scope's default "The image's base" (`work-packages/WP15-scope-of-work.md`, "Agent's defaults") and its deliverable D-4 (the custodian hosts the image). Whose item the image is: `logical.md` OB5 puts the image definition in the surface; the scope's D-4 lists the image among the custodian's. Reconciled here: the surface provides the definition, the custodian builds and hosts it. Flagged for D-8.

## Research reused

- `RS5-mcp-images.md` findings 10, 11, 12 (uv and Docker guidance: two stages, pin uv, `--compile-bytecode`, digest pins, explicit uid, exec-form entry; "ships `uv` and the build's tree in its final image"), 13 (local build); RS5 measured no sizes.
- `mcp-image.md` P1 (4.55), not re-scored. The default log store is local files (`logical.md` OB3; PD-4) and held state is SQLite (PD-5), so the image needs no `git` unless a git store is chosen.

## Measurements

**The first mission's image** (`docker images`, `docker history byoo-surface:disposable`, arm64, read only): 366 MB in all: bookworm base 97.1, python 3.12.8 build 43.8 and 9.17, `apt-get install git` 94.7, `COPY uv` 44.3, `uv sync` of all workspace packages 74.4, sources 2.9. `git` and `uv` are 139 MB (38 percent).

**New spike** (this sprint; Containerfile and context under the scratchpad, `docker build` on local Colima, arm64 only; nothing published). The first spike installed only the root project (rdflib and pyshacl, no surface); round two repeats it with the first mission's package set: `uv sync --frozen --no-default-groups --no-editable --compile-bytecode --package byoo-surface --package byoo --package byoo-agentic --package byoo-ant --package byoo-glossary --package byoo-registry --package scat-tools` (uv 0.14.0, builder `python:3.13-slim-trixie`). Summary of the runs (`docker images`, `docker run`):

```text
root project only (first spike):  slim final 168 MB, distroless 96.6 MB
with the surface package set:     slim final 213 MB (python 3.13.18), distroless 142 MB (python 3.13.5): 33 percent smaller
                                  distroless runs: import byoo, byoo_surface.mcp, mcp, uvicorn, starlette: ok
                                  distroless under --init --read-only --cap-drop ALL --security-opt no-new-privileges
                                  --tmpfs /tmp, two named volumes: "wrote 65532" (SQLite held.db and a JSONL file)
                                  without volume directories prepared in the image: sqlite3.OperationalError: unable to open database file
first mission's image:            366 MB
```

What the distroless build needed: Python 3.13 (the lock installs on cp313; `requires-python >=3.12` admits it; the repository's `.python-version` is 3.12 and CI has no 3.13 job, so 3.13 is untested by CI), and after `uv sync` in the builder the venv's `python` links repointed to `/usr/bin/python3` (one `ln -sf` loop). The build also ran `uv_build` under uv 0.14.0 against the project's `uv_build>=0.9.18,<0.10`: it built (uv fetches the pinned backend), so that mismatch needs no change.

**Registry sizes** (compressed, amd64 unless noted; Docker Hub API 27 Dec 2026; disk sizes above are uncompressed and are not comparable): `python:3.12-slim-trixie` 43.3 MB (23 Dec); `python:3.13.12-slim-trixie` 42.9 MB; `astral/uv` tags (not python or alpine images): `0.14.0` 19.9 MB (binaries only), `python3.12-trixie-slim` 63.2 MB (17 Dec; the tag is `ghcr.io/astral-sh/uv:python3.12-trixie-slim`, which uv's guide lists as `python3.x-slim-trixie`), `python3.13-trixie` 439.5 MB. Distroless python3-debian13:nonroot: a reviewer read 22.6 MB from the gcr.io manifest (not verified by me; the local result above is 96.6 MB for the whole image). Distroless: Python 3.13, entrypoint `python`, no shell, Apache-2.0, pushed 19 Dec 2026 (GitHub API). Official `python:3.13-trixie` is 414.5 MB (reviewer, same API).

## Candidates

| Id | Candidate | Concretely |
|---|---|---|
| `slim_multistage` | Official slim Python, two stages | Builder `python:3.12-slim-trixie`, `uv` copied in from `ghcr.io/astral-sh/uv:0.14.0` (MIT or Apache-2.0); final the same slim base with the venv copied in, uid 10001. No `uv`, no `git`. https://hub.docker.com/_/python |
| `distroless` | Distroless final, slim builder | Builder `python:3.13-slim-trixie` with uv; final `gcr.io/distroless/python3-debian13:nonroot` (uid 65532, Apache-2.0); venv copied, `python` links repointed to `/usr/bin/python3`; the volume directories made and owned in the builder and copied with `--chown`. The recipe is the distroless python3 README's (build on python:3.13-slim-trixie, link the interpreter; its `examples/python3-requirements`). https://github.com/GoogleContainerTools/distroless |
| `uv_derived` | uv's derived Python image, one stage | `ghcr.io/astral-sh/uv:python3.12-trixie-slim`: Python and uv in one image, `uv sync` in place. |

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| `attack_surface`: shell, package manager, build tools in the final image; non-root and read-only workable | RS5 f11, f12; the floor | 25 |
| `buildable`: the locked environment builds and runs, on a Python at or above 3.12, with how much workaround | mission R-2 ("each example's image built and run locally"); R-14 | 25 |
| `maintained`: tags patched and current; reuse over build | the minimal-dependency rule; `architecture-practice.md` | 20 |
| `size`: the final image's bytes (5 smallest, 4 within 1.25x, 3 within 1.6x, 2 within 2.2x) (a measure of the image, not of R-12, which counts lines and dependencies) | `architecture-practice.md` (measured) | 15 |
| `debuggable`: an operator can look inside. The health check is an exec-form Python command in all three, which needs no shell; `debuggable` is only whether an operator can open a shell | RS5 f11 | 15 |

## Scores

| | slim_multistage | distroless | uv_derived |
|---|---|---|---|
| attack_surface | 3: shell and `apt` remain; no uv, git or build tree; non-root, read-only, capabilities dropped | 5: no shell, no package manager | 2: uv, build tree and toolchain remain (RS5 f12) |
| buildable | 5: one interpreter path in both stages; no workaround | 4: built and ran in the spike; one link repoint, Python 3.13 under `/usr/bin`, volumes prepared in the builder | 5: one stage |
| maintained | 5: official image, patch release 3.13.18 | 4: Google, pushed 19 Dec; Python follows Debian's package, which backports fixes (check the Debian security tracker, not the version number) | 4: Astral rebuilds with each uv release (17 Dec) |
| size | 3: 213 MB final with the surface package set (1.5 times distroless) | 5: 142 MB final, the smallest | 2: about 20 MB over the python slim base (63.2 against 43.3 MB compressed), so about 1.6 times distroless; not built |
| debuggable | 4: shell for `docker exec` | 3: `:debug` tag for a shell; health check by Python | 4: shell |

## Shape (applies to every candidate)

- One process per instance (`mcp-image.md` P1; RS5 f10): two instances are two containers from one image. Python is PID 1 in exec form; it does not reap children, so run with an init wherever processor jobs may spawn processes (`docker run --init` and compose `init: true` are Docker's; another runtime needs its own equivalent). `deploy/compose.yaml` has none today.
- Non-root (distroless `nonroot` is uid 65532), `read_only: true` with a `tmpfs` for `/tmp`, `cap_drop: ALL`, `no-new-privileges` (as `deploy/compose.yaml` today); tested in the spike.
- Volumes: two mount points, `/var/lib/byoo/state` (SQLite `held.db` and `jobs.db`, PD-5) and `/var/lib/byoo/log` (JSON Lines, PD-4), created and owned by the final uid in the image; without that a fresh volume gives `unable to open database file` (spike). Only named volumes inherit that ownership; a bind mount owned by the host user is not writable by uid 65532 and must be chowned or mapped (`--user`). The image holds code only; one instance, one pair of volumes.
- Health check: the first mission's exec-form Python `HEALTHCHECK` on `/healthz` carries over and needs no shell (compose `depends_on: service_healthy` relies on it); it exists over HTTP only, a stdio instance has none.
- Configuration by environment; the class's package installed from the lock, not mounted.
- The definition carries tags; digests are recorded by whoever builds (the build log) and may be passed as build arguments.

## The surface's git store and the tests

The surface still has a git store (`packages/byoo-surface/src/byoo_surface/stores/git.py`; `deploy/Containerfile` installs `git`; `BYOO_SURFACE_STORE` points at `/var/lib/byoo-surface`) and `tests/surface/test_deploy.py` (lines 1163 to 1167) asserts git is installed and (lines 1167 and 2306) that every `uv sync` carries `--no-dev`, which `--no-default-groups` would fail. Distroless has no package manager, so it cannot carry `git`. The call therefore assumes the surface's stores are PD-4's and PD-5's; the image definition, `test_deploy.py`, the uid (10001 to 65532), the volume layout and the environment variable change together in one phase-4 unit. If the surface keeps the git store, the fallback is `slim_multistage` with `git` added.

## Robustness

Output of the recompute snippet (`/private/tmp/claude-501/s/347766081206/scratchpad/score.py`, run on this file):

```text
S9 totals: {'slim_multistage': 4.05, 'distroless': 4.25, 'uv_derived': 3.45}
weighted maximum: distroless | yaml winner: distroless | match: True | tie: False
single-weight sweep (others rescaled in proportion; step 0.01; first weight at which another candidate leads):
  attack_surface (base 25): another leads from 0.0 (slim_multistage)
  buildable (base 25): another leads from 37.51 (slim_multistage)
  maintained (base 20): another leads from 33.34 (slim_multistage)
  size (base 15): another leads from 0.0 (slim_multistage)
  debuggable (base 15): another leads from 29.17 (slim_multistage)
single-cell +-1 changes that unseat the winner: [('slim_multistage', 'attack_surface', 1, 'slim_multistage'), ('distroless', 'attack_surface', -1, 'slim_multistage'), ('distroless', 'buildable', -1, 'slim_multistage')]
```

The call is sensitive: distroless leads by 0.20, and a single point decides it; four single-cell changes reach slim, one of them a tie: distroless `maintained` 4 to 3 makes both 4.05, broken by the lower attack surface, which is distroless's. It loses `slim_multistage` the lead if `buildable` for distroless is 3, if its `attack_surface` is 4, or if slim's `attack_surface` is 4; by weight, slim leads when `buildable` carries more than 37.51, `maintained` more than 33.34, or `debuggable` more than 29.17 of the 100 points (`attack_surface` and `size` favour distroless at every weight above 0). The sprint's earlier lead for `slim_multistage` (4.20 against 3.45) rested on an unmeasured build and a guessed size; the spike replaced both.

## Recommendation

`distroless`: the smaller and plainer-surface image, now shown to build from the locked venv with one link repoint, to run read-only, non-root and capability-dropped, and to write its volumes. `slim_multistage` stays the fallback if the spike's repoint proves fragile across a Debian point release (reopen condition in PD-9). Local build only; publishing is the custodian's.

```yaml
sprint: S9
weights: {attack_surface: 25, buildable: 25, maintained: 20, size: 15, debuggable: 15}
candidates:
  slim_multistage: {attack_surface: 3, buildable: 5, maintained: 5, size: 3, debuggable: 4}
  distroless: {attack_surface: 5, buildable: 4, maintained: 4, size: 5, debuggable: 3}
  uv_derived: {attack_surface: 2, buildable: 5, maintained: 4, size: 2, debuggable: 4}
winner: distroless
```
