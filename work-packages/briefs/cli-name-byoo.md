# Unit CLI-NAME: the command is `byoo`

The chief engineer's decision, 25 Dec 2026 (`WP7-decisions.md`): "Rename to byoo". The command a user types is `byoo`, not `byoo-surface`. It is queued to start when he lifts the freeze, and it must land before the PyPI release (#31), since nothing is published yet and a published command name is costly to change.

## What changes

- `packages/byoo-surface/pyproject.toml`: `[project.scripts]` becomes `byoo = "byoo_surface.cli.main:main"`. No `byoo-surface` alias, because nothing has been published.
- Every place a user sees or types the command: the CLI's usage and help text (`cli/main.py`), messages that name the command, the guides and reference (`docs/guide/`, `docs/reference/`, `docs/surface/`, `README.md`), `deploy/` (the Containerfile entrypoint, compose files, scripts, `deploy/README.md`), `scripts/`, CI, and the tests that run the command.
- `docs/release/runbook.md` and `readiness.md`: the `--help` checks name `byoo`.

## What does not change

- The distribution name `byoo-surface` and the import name `byoo_surface`. `pip install byoo-surface` installs the `byoo` command; the core `byoo` distribution still installs no command.
- Protocol identifiers: the `urn:x-byoo-surface:` URNs, the MCP server's advertised name, the test-identity claim, the operation meta key, image and container names. These are names on the wire or on disk, not the command.
- History: the work-package records and the decision rows keep the name they used then.

## Checks

- Red first: a test that installs the built wheel into a fresh environment and finds `byoo --help` answers, and that no `byoo-surface` command is installed.
- `grep -rn "byoo-surface " docs deploy scripts tests packages README.md` shows only distribution names (`pip install byoo-surface`, package paths) and the identifiers above. List the leftovers in the review.
- `uv lock --check` passes. The full sharded gate and Linux CI run as usual, and every test file that runs the command is in G3's importer set.
- Its size is mechanical (about 95 files). If the diff goes past ~600 changed lines that aren't plain renames, split it into the code and its tests, then docs and deploy.
