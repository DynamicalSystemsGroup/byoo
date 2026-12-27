# PD-9: The image is a two-stage build on the official slim Python, one process per instance

**Call.** The image definition byoo provides (under `deploy/`, local build only; publishing is the custodian's) has two stages. Builder: `python:3.12-slim-trixie` with `uv` copied from `ghcr.io/astral-sh/uv:<pinned version>` (0.14.0 at 27 Dec 2026; MIT or Apache-2.0), running `uv sync --frozen --no-dev --no-editable --compile-bytecode`. Final: the same slim base, the venv copied in, no `uv`, no `git`, uid 10001, exec-form entrypoint (the server is PID 1), a health check on the server's own route. Both base images are pinned by digest when built. One process per instance (one image per class; two instances are two containers). Run read-only with a `tmpfs` for `/tmp`, `cap_drop: ALL`, `no-new-privileges`; each instance's held state and log store are on their own volume, the image holds code only. Basis: sprint S9 (`sprints/S9-image-base.md`), winner `slim_multistage` 4.20 against 3.60 and 3.45.

**Why.** It is the first mission's measured path (same interpreter path in both stages, so the locked venv runs unmodified) with the two measured wastes removed: of the 366 MB first-mission image, `git` was 94.7 MB and `uv` 44.3 MB (139 MB, 38 percent), and the store no longer needs git once the default log store is local files (`logical.md` OB3). Official images are maintained; the definition is a few lines.

**Losing options.**
- `distroless` (3.45): the smallest surface, but Python 3.13 under `/usr/bin` means the venv's interpreter link breaks across stages and needs a spike (unmeasured); no shell for health checks or inspection.
- `uv_derived` (3.60): one stage, but `uv` and the build tree stay in the final image (RS5 finding 12).

**What reopens it.**
- A spike shows the distroless build is as plain (`buildable` 5): the totals tie at 4.20 and the lower attack surface decides, so distroless then wins.
- The attack surface is weighted above 45.5 of 100 (a hosted, multi-tenant custodian).
- S4 chooses a git-backed store: the final stage adds `git` (about 95 MB) back.
- The slim variant of the uv derived image is read and found smaller than assumed (a gap in S9).

**Traces.**
logical: boundaries.md section 5 (custodian: image)
handed-on: WP13-P1
handed-on: RS5-opt-D4
handed-on: WP15-default-image-base

**Dependency effect.** Core runtime: none. Extras: none. Test groups: none; the image is built by hand or by the example-case runner (mission R-2: "each example's image built and run locally"). Build-time only: the `uv` binary in the builder.

**Code estimate.** 0 lines of core code. The definition is a container file of about 40 lines under `deploy/`, which the line count does not include (`.py` lines under `src/byoo`); no import exists for it.

```yaml
decision: PD-9
status: proposed
core_runtime_deps_added: []
thin_code_lines: 0
serves: [WP13-P1, RS5-opt-D4, WP15-default-image-base, boundaries-5-custodian-image]
```
