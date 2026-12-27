# Release readiness: what is ready, and what is not

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

Checked on 23 Dec 2026 at `820bb896` (the `dev` commit this record was cut from). Nothing is published: no upload,
tag, release, account, token or deploy has been made. The steps that publish are in [runbook.md](runbook.md), each
the chief engineer's act and not run.

## The release set

Four distributions, each built from its own folder of the workspace. All four are Apache-2.0 and carry a `LICENSE`
and a `NOTICE`; each built file (sdist and wheel) holds them.

| Distribution | Version | Licence | Licence files it carries | Requires (runtime) |
|---|---|---|---|---|
| `byoo` | 0.1.0 | Apache-2.0 | `LICENSE`, `NOTICE` (the root one) | `pyshacl>=0.40.2,<0.41`, `rdflib>=7.6,<8` |
| `byoo-surface` | 0.1.0 | Apache-2.0 | `LICENSE`, `NOTICE` (its own: no scat-tools line) | `byoo>=0.1.0,<0.2`, `anyio`, `httpx`, `mcp>=1.30,<2`, `pydantic`, `pyjwt[crypto]`, `rdflib`, `starlette`, `uvicorn` (each bounded) |
| `byoo-ant` | 0.1.0 | Apache-2.0 AND CC0-1.0 AND CC-BY-4.0 | `LICENSE`, `NOTICE`, and ant-rdf's four notices (ontology CC0, case records CC-BY with credit, ant-rdf at `d71b34e`) | `byoo>=0.1.0,<0.2`, `rdflib>=7.6,<8` |
| `scat-tools` | 0.2.0 | Apache-2.0 | `LICENSE`, `NOTICE` (the root one, which names scat-tools) | `byoo>=0.1.0,<0.2`, `pydantic`, `PyYAML`, `rdflib`; extras `draw` (matplotlib) and `mcp` (mcp, pydantic-core, uvicorn) |

`byoo-ant` is the distribution name; it imports as `ant_entry`. `scat-tools` keeps its own project's version
line, `0.2.0`: a final number, because `pip` skips pre-releases and a plain install of a package that needs
scat-tools would not resolve with a `dev` number. The chief engineer confirms the number at publication (runbook). The four names were free on PyPI when checked (a
plain lookup returned "not found" for each on 23 Dec 2026); another party could still take one before the first upload.

## What was checked, and the result

Run singly on this commit (`uv run --frozen --all-packages pytest -q -p no:cacheprovider <file>`):

| What it checks | File | Result |
|---|---|---|
| Every direct import of every distribution is declared; every requirement and build requirement is bounded below and above and admits the locked version; the lock agrees with the metadata | `tests/release/test_declared_imports.py` | 36 passed |
| Each distribution states its licence and lists its licence files; the built wheel and sdist carry them | `tests/release/test_licences.py` | 22 passed |
| Each sdist holds only sources, metadata, README and licences, and a wheel built from it equals the one built from the tree | `tests/release/test_sdist_contents.py` | 12 passed |

Also run by hand, with nothing uploaded: `uv build --all-packages` builds all eight files (an sdist and a wheel per
distribution); the four wheels install together into a new virtual environment; the `byoo` and `scat`
commands answer `--help`; the four distributions import and report their versions.

## What is not done, and why

- **The clean-install test** (`tests/release/test_build_install.py`, slow, run by `scripts/check.sh --full`) was not
  run for this record: the machine's load was over 15 and a gate was running. The by-hand install above covers the
  same ground less strictly. It is run at the merge gate.
- **No entry beyond ANT's is in the release set.** The set is the root project and every folder under `packages/`; an entry added there
  is walked by the same tests and joins the set without a change to them. None other exists at this commit.
- **No long description.** None of the four projects sets a `readme` field, so a PyPI page will show the summary
  line only. Not needed for the upload to work.
- **The upstream `scat-tools` repository has no licence file of its own** (see the runbook note). Adding one there
  is the chief engineer's act in his repository; it does not block this release.
- **The hosted service's container image is not part of this release** and is not built here. It is the operator's
  act, described in `docs/surface/readiness.md`.
- **Nothing is uploaded.** Publishing needs an account and a token on the index, which are his.
