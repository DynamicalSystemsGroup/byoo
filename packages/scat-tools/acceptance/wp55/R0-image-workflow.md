# WP55-R0: review of the Image workflow fix (commit daf942b)

Reviewer: fresh Sonnet reviewer, did not write the change. Verdict: PASS.

Cause: the autouse fixture `short_fix_heads` in `tests/conftest.py` (added with the WP49 fix heads) imports the package
for every test. `tests/deploy/test_image.py` runs in the Image workflow with only pytest installed. The workflow's path
filter did not list `tests/conftest.py`, so the break stayed hidden until a push touched `src/scat_tools/mcp_server/`
(61806bc). The last green run predates the fixture.

Checks run by the reviewer, outputs seen:

| Check | Result |
|---|---|
| Diff inside the blast zone (3 files, 43 added lines), no AI attribution, no machine path or name | yes |
| Clean venv, stdlib and pytest only, `SCAT_IMAGE_TEST` unset | `1 skipped` |
| Same venv, image built, `SCAT_IMAGE_TEST=1` (the folder shared with the container runtime) | `1 passed in 1.42s` |
| New guard test with the fix; with the conftest line removed in a scratch copy | `1 passed`; `ModuleNotFoundError: No module named 'scat_tools'` at `tests/conftest.py:49` |
| ruff check, ruff format --check, uv lock --check | clean |
| `uv run pytest tests/deploy -q` | 109 passed, 2 skipped |
| Deploy tests compare fix heads? | no match for the head text in `tests/deploy` |

`release-image.yml` runs on `v*` tags only and neither installs the package nor runs the test: no such fault.

Non-blocking: the path filter does not list `tests/deploy/conftest.py`; the guard asserts the literal `1 passed`.
