# PD-9: The image is a distroless final stage built from a slim Python builder, one process per deployment

**Call.** The image definition byoo provides (a container file under `deploy/`, local build only; the MCP adapter provides the definition, the custodian builds and hosts it, `logical.md` OB5 and scope D-4) has two stages.
- Builder: `python:3.13-slim-trixie` with `uv` copied from `ghcr.io/astral-sh/uv:0.14.0` (MIT or Apache-2.0), then `uv sync --frozen --no-default-groups --no-editable --compile-bytecode` with `--package` for the MCP adapter and the game's package (the spike used the first mission's list: `--package byoo-surface --package byoo --package byoo-agentic --package byoo-ant --package byoo-glossary --package byoo-registry --package scat-tools`; a bare sync installs only the root project and leaves out `mcp`, `uvicorn`, `starlette` and `byoo_surface`), and `--extra rdf` or `--extra mongo` where the game needs one. `--no-default-groups` is required: the default groups `dev` and `spec` would add `gds-framework`, `gds-viz`, `pydantic`, `pyyaml` and others (a reviewer's `uv` plan counted 15 packages for dev plus spec, 8 for spec alone). The `python` links of the venv are then repointed to `/usr/bin/python3`, and the two volume directories are created and chowned to the final uid.
- Final: `gcr.io/distroless/python3-debian13:nonroot` (Apache-2.0, uid 65532, Python 3.13, no shell), the venv and the directories copied in (`--chown`), exec-form entrypoint (open item, deployment.md gap 17: the entrypoint runs under the init named below, the default, or Python is PID 1 and an oracle job's orphaned children are not reaped; the first mission's exec-form Python `HEALTHCHECK` carries over, needs no shell and is what compose's `service_healthy` reads).
- Run: one process per deployment, one image per game (two deployments are two containers); `--read-only`, a `tmpfs` for `/tmp`, `cap_drop: ALL`, `no-new-privileges`, and, by default, an init so an oracle job's children are reaped (gap 17 above; `--init` and `init: true` are Docker's; `deploy/compose.yaml` has none today). Two volume mount points, `/var/lib/byoo/state` (SQLite `held.db`, PD-5) and `/var/lib/byoo/log` (JSON Lines, PD-4), both existing and owned by uid 65532 in the image (`jobs.db` sits beside `held.db` under `state`; only named volumes inherit that ownership, a host-owned bind mount is not writable by uid 65532); without that a fresh volume fails with `unable to open database file` (spike). The health check is the server's own `/healthz`, HTTP only; a stdio deployment has none.
- The definition carries tags; digests are recorded by the person who builds. Basis: sprint S9, winner `distroless` 4.25 against 4.05 and 3.45 (a margin of 0.20; a tie at 4.05 if its `maintained` were 3, broken by the lower attack surface), built and run in a spike on arm64 only: with the MCP adapter package set 142 MB against 213 MB for the slim final (33 percent smaller); the first mission's image was 366 MB.

**Why.** The spike showed the locked venv builds on Python 3.13 (the lock admits it; `requires-python >=3.12`), the link repoint is one loop, the image runs read-only, non-root and capability-dropped and writes both volumes, and `uv_build>=0.9.18,<0.10` built under uv 0.14.0. The result is a third smaller and has no shell or package manager. The first mission's 366 MB image carried 139 MB of `git` and `uv` that the two-stage layout removes; the stores need no `git` (PD-4, PD-5).

**Losing options.**
- `slim_multistage` (4.05): official, plain build, but shell and `apt` remain and the final image is 213 MB; the fallback.
- `uv_derived` (3.45): `uv` and the build tree stay in the final image (RS5 finding 12); the base alone is 63.2 MB compressed.

**What reopens it.**
- The repoint proves fragile across a Debian point release, or a dependency lacks a cp313 wheel: fall back to `slim_multistage`.
- Distroless's Python lacks a security fix the official image has (check the Debian security tracker; Debian backports, so versions differ without that meaning a gap).
- The image is run on another architecture or runtime (only arm64 under Docker was run), or a 3.13 smoke job is not added to CI (the repository is on 3.12 and CI has no 3.13 job: untested by CI until a named job is added).
- The MCP adapter keeps its git store (`byoo_surface/stores/git.py`): distroless cannot carry `git`, so the fallback `slim_multistage` with `git` applies. Re-run the spike on the MCP adapter image when the definition is rewritten.
- The weights move: slim leads if `buildable` carries more than 37.5 of 100.

**Traces.**
logical: OB5 (the image definition is the MCP adapter's)
handed-on: trade-studies/mcp-image.md P1
handed-on: RS5 "Options for D-2 and D-4"
handed-on: WP15 scope D-4
handed-on: WP15 scope, "Agent's defaults", the image's base

**Test-design cases that change** (routed to test-design): UT-18 (`tests/physical/test_phys_unit_image_definition.py`: "uid 10001" becomes uid 65532, and the definition's two stages, exec entrypoint, no git or uv in the final stage stand) and SC-6 (`test_phys_scenario_image.py`: "runs read-only as uid 10001" becomes uid 65532, with named volumes at the two paths and an init). Both are `planned`.

**Phase-4 unit.** The image definition and `tests/surface/test_deploy.py` are replaced together (the test asserts `git` installed at lines 1163 to 1167 and `--no-dev` in every sync at 1167 and 2306, which this call fails); the uid (10001 to 65532), the volume layout (`/var/lib/byoo-surface` to the two paths) and the environment variable change with them.

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none; the image is built by hand or by the example-case runner (mission R-2). Build-time only: the `uv` binary in the builder.

**Code estimate.** 0 core lines. The definition is a container file of about 40 lines under `deploy/`, not counted (the count reads `.py` lines under `src/byoo`); no import exists for it.

```yaml
decision: PD-9
status: proposed
core_runtime_deps_added: []
thin_code_lines: 0
extra_lines: 0
serves: ["OB5", "mcp-image.md P1", "RS5 \"Options for D-2 and D-4\"", "WP15 scope D-4", "the image's base"]
```
