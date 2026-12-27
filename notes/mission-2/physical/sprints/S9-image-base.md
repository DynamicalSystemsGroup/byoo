# S9: What is the container image's base and shape?

Checked 27 Dec 2026, about 02:10 (`TZ=America/New_York date`). Nothing built or pulled: byoo provides the image definition, a person builds it locally, and publishing is the custodian's (mission R-2, outward acts). The shape is easy to change (a text file), but the base fixes the build path an author's class takes, so a short sprint.

## Question and why it is hard to undo

Which base image, and which stage layout, does the definition use, so that one process serves one instance, non-root and read-only, with its stores on volumes? Moderately hard to undo: authors of classes outside the repository (mission R-14) copy the definition, and the venv's interpreter path ties the build stage to the final stage.

## Handed-on items closed

- `RS5-opt-D4`: RS5 "Options for D-2 and D-4": one-stage or two-stage image, digest or tag pins, base image and uv version.
- `WP13-P1`: `mcp-image.md` P1, one image per class, one process per instance (kept; this sprint chooses the base it sits on).
- `WP15-default: the image's base` (`work-packages/WP15-scope-of-work.md`, "Agent's defaults").

## Research reused

- `RS5-mcp-images.md` findings 10 (one process per instance; two instances are two containers), 11 (the image practice, measured by reading `deploy/Containerfile`), 12 (uv and Docker guidance: two stages, pin uv, `--compile-bytecode`, digest pins, explicit uid, exec-form entry; "ships `uv` and the build's tree in its final image"), 13 (local build, no registry); RS5 "Image size and build time were not measured".
- `notes/mission-2/architecture/trade-studies/mcp-image.md`: packaging P1 (4.55). Not re-scored; only the base is new. The stores: the default log store is local append-only files (`logical.md` OB3), so `git` is no longer a dependency of the image unless a git store is chosen (S4's sprint).

## Measurements (new; RS5 had none)

The first mission's image, already built on this machine (`docker images`, `docker history byoo-surface:disposable`, read only, arm64):

```text
total 366MB
 97.1MB debian bookworm base          43.8MB python 3.12.8 build     9.17MB apt for python
 94.7MB apt-get install git           44.3MB COPY uv (stays in final image)
 74.4MB uv sync (all workspace packages incl. rdflib, pyshacl)
  2.9MB sources                       user 10001:10001, VOLUME, EXPOSE 8000, exec-form ENTRYPOINT
```

So of 366 MB, `git` (94.7) and `uv` (44.3) are 139 MB (38 percent) that a second stage and a file store remove, leaving about 227 MB before S8's move (S8 removes about 14 MB of installed libraries from the core's tree). Registry sizes (Docker Hub API, compressed, 27 Dec 2026): `python:3.12-slim-trixie` 43.3 MB (amd64, updated 23 Dec 2026), `python:3.12-slim-bookworm` 45.3 MB; `ghcr.io/astral-sh/uv:0.14.0` 19.9 MB (uv's binaries only), `alpine` 23.8 MB, `python3.13-dhi` 42.7 MB, `python3.13-trixie` 439.5 MB. Distroless python3: size not read (a third-party guide says about 50 MB; unverified); its Python is 3.13 (`python3/README.md`: "Python 3.13 and its dependencies"), entrypoint `python`, no shell, `nonroot`/`debug` tags, Apache-2.0, last push 19 Dec 2026 (GitHub API). byoo's `requires-python` is `>=3.12`.

## Candidates

| Id | Candidate | Concretely |
|---|---|---|
| `slim_multistage` | Official slim Python, two stages | Builder: `python:3.12-slim-trixie` (pinned by digest at build), `uv` copied from `ghcr.io/astral-sh/uv:<pinned>` (MIT or Apache-2.0), `uv sync --frozen --no-dev --no-editable --compile-bytecode`. Final: the same slim base, `COPY --from=builder /app/.venv`, uid 10001, exec-form entrypoint. No `uv`, no `git`. Python licence PSF; image definitions MIT. https://hub.docker.com/_/python, https://docs.astral.sh/uv/guides/integration/docker/. |
| `distroless` | Distroless Python, final stage only | Final: `gcr.io/distroless/python3-debian13:nonroot` (Apache-2.0), no shell, no package manager. Builder must use Debian 13's own `/usr/bin/python3` (3.13) so the venv's interpreter link resolves in the final image; or install with `--target` and set `PYTHONPATH`. https://github.com/GoogleContainerTools/distroless. |
| `uv_derived` | uv's derived Python image, one stage | `ghcr.io/astral-sh/uv:python3.12-slim-trixie`-style tag (listed on uv's guide as `python3.x-slim-trixie`): Python and uv in one image, `uv sync` in place; nothing copied between stages. |

## Criteria

| Criterion | Source | Weight |
|---|---|---|
| `attack_surface`: shell, package manager, build tools in the final image; non-root and read-only workable | RS5 f11, f12; the floor (no governance, no surface beyond MCP) | 25 |
| `buildable`: the locked environment builds and runs with no workaround, on a Python at or above 3.12 | mission R-2 ("each example's image built and run locally"); R-14 | 25 |
| `maintained`: tags patched and current; reuse over build | minimal-dependency rule; `architecture-practice.md` | 20 |
| `size`: final image against the 227 MB estimate | R-12 ("simpler, measured") | 15 |
| `debuggable`: an operator can look inside; the health check runs | RS5 f11 (`HEALTHCHECK` runs Python) | 15 |

## Scores

| | slim_multistage | distroless | uv_derived |
|---|---|---|---|
| attack_surface | 3: shell and `apt` remain, but no uv, git or build tree; non-root, read-only, capabilities dropped as RS5 f11 | 5: no shell, no package manager | 2: uv, build tree and toolchain stay in the final image (RS5 f12) |
| buildable | 5: the first mission's path (same interpreter path in both stages) | 2: Python 3.13 system interpreter; venv relocation or `--target` needs a spike (not measured) | 5: one stage, no copy |
| maintained | 5: official image, rebuilt 23 Dec 2026 | 4: Google, pushed 19 Dec 2026; Python follows Debian's package | 4: Astral rebuilds it with each uv release (17 Dec 2026) |
| size | 4: 43.3 MB base, estimate 227 MB with both packages and no git | 4: comparable (about 50 MB, unverified) | 3: uv and tree kept; the slim variant's size not read (gap; the non-slim is 439.5 MB) |
| debuggable | 4: shell present for `docker exec` | 2: needs the `:debug` tag; health check must be Python | 4: shell present |

## Shape (applies to every candidate; no choice involved)

One process per instance (`mcp-image.md` P1; RS5 f10): two instances are two containers from one image. Run non-root (uid 10001), `read_only: true` with a `tmpfs` for `/tmp`, `cap_drop: [ALL]`, `no-new-privileges` (already in `deploy/compose.yaml`). Each instance's held state and log store are on its own volume; the image holds code only. Configuration by environment, exec-form entrypoint (the server is PID 1), health check calling the server's own `/healthz`. The image definition lives under `deploy/`; the class's package is installed from the lock, not mounted. The image carries no `git` unless S4 chooses a git store.

## Robustness

```text
S9 totals: {'slim_multistage': 4.2, 'distroless': 3.45, 'uv_derived': 3.6}
weighted maximum: slim_multistage | yaml winner: slim_multistage | match: True | tie: False
single-weight sweep (others rescaled in proportion; step 0.01; first weight at which another candidate leads):
  attack_surface (base 25): another leads from 45.46 (distroless)
  buildable (base 25): none in 0..100
  maintained (base 20): none in 0..100
  size (base 15): none in 0..100
  debuggable (base 15): none in 0..100
single-cell +-1 changes that unseat the winner: none
```

Not tied. The call flips only if the attack surface carries more than 45.5 of the 100 points, or if a spike showed `distroless`'s build to be as plain as the slim one (`buildable` 2 to 5 gives distroless 4.20, a tie with `slim_multistage`'s 4.20; the tie would then be broken by the lower attack surface, which is the reopen condition in PD-9).

## Recommendation

`slim_multistage`: two stages on the official slim Python, uv in the builder only, no git, non-root and read-only, one process per instance, digest-pinned at build. Distroless stays the next step if a spike shows its build is plain (the hardening gain is real), recorded as what reopens the call. Local build only; publishing belongs to the custodian.

```yaml
sprint: S9
weights: {attack_surface: 25, buildable: 25, maintained: 20, size: 15, debuggable: 15}
candidates:
  slim_multistage: {attack_surface: 3, buildable: 5, maintained: 5, size: 4, debuggable: 4}
  distroless: {attack_surface: 5, buildable: 2, maintained: 4, size: 4, debuggable: 2}
  uv_derived: {attack_surface: 2, buildable: 5, maintained: 4, size: 3, debuggable: 4}
winner: slim_multistage
```
