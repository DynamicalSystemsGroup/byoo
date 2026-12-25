Passed: 5759
Skipped: 26
Total: 5785
Environment-skips: 7
Failed: 0

# Baseline: scat-tools at ae1ba7d, under byoo's tooling

The regression oracle of mission R-4. `scripts/check.sh --full` fails on any failure or error, if passed plus skipped differs from `Total:` (a lower total means a test was lost; a higher one means this record needs a new run), or if skipped differs from the platform's exact count: `Skipped:` on macOS, `Skipped:` plus `Environment-skips:` on Linux (any other platform fails). `Passed:` and `Failed:` are the record of the macOS run; the passed count alone is not judged, because it differs by platform.

| | |
|---|---|
| Date | Sun 20 Dec 2026, 08:37 to 08:45 New York |
| byoo commit | `26c3a2820673ad8cf73d0298d6766c894dcf3319` (branch WP4-U1; the commit before this file was added) |
| Source | `DynamicalSystemsGroup/scat-tools` `dev` at `ae1ba7defb2afe9e5aba1fcb3bcc5cda911e86a4` |
| Command | `PYTEST_ADDOPTS=-rs ./scripts/check.sh --full` (runs, among other steps, `cd packages/scat-tools && uv run --frozen --package scat-tools pytest -q -p no:cacheprovider`; `PYTEST_ADDOPTS=-rs` only adds the skip reasons to the summary) |
| Result | exit 0; 5741 passed, 26 skipped, 0 failed, 0 errors |
| Wall time | pytest 439.59 s (0:07:19); the whole `--full` run 7:23.64 (`time`: 213.81 s user, 62.77 s system) |
| Machine | macOS (Darwin 25.5.0, arm64), Python 3.12.12, pytest 9.2.0, uv 0.9.18 |
| Resolution | the root `uv.lock` (the member resolves there, not in its own lock) |
| Failing or erroring tests | none |

An earlier run of the same suite at the same tree, before the baseline file existed (the run that checked the step fails when the baseline line is missing), gave the same count: 5741 passed, 26 skipped in 438.04 s.

## Skips and their reasons

26 skipped (from the `-rs` summary below): the image test needs `SCAT_IMAGE_TEST=1` and a running docker (1); the menu-bar applet Stop path cannot run hermetically (1); an empty parameter set in `test_wp55_draw_sentences.py:101` (1); tests that skip by design for the old shape or disallowed modes (13 + 2 + 3 + 2 + 3 = 23). None is caused by byoo's tooling.

## Environment-dependent skips (CI, ubuntu-latest)

The first CI run on `dev` (GitHub Actions run 50637455363, 2026-12-20, `gh run view 50637455363 --log`) gave 5734 passed, 33 skipped: the same total of 5767 as the macOS run above, with 7 more skips. The CI log has no `-rs` reasons, so the seven are identified from the skip conditions in the source: six tests marked `needs_mac` in `tests/deploy/test_app_build.py:95` (skip unless `sys.platform == "darwin"` and `osacompile`, `plutil`, `codesign` exist) and `test_applescript_compiles_and_app_builds` in `tests/deploy/test_launcher.py:436` (skips without `osacompile`): 6 + 1 = 7. They need macOS tools, so they cannot be run on `ubuntu-latest` by installing something; they run only on a Mac (this baseline's run). `Environment-skips: 7` allows exactly these. Any other number of skips, or a different total, fails.

Known limit: the check pins the number of skips per platform (exactly 26 on macOS, exactly 33 on Linux, decision F-1), so a test cannot start skipping unnoticed. It does not tell which tests skip: a test that stops skipping while another starts leaves the count unchanged. Closing that needs per-test skip records (`-rs` output compared to a list), which is not done.

## Resolved versions that differ from the member's own lock (for information)

19 of the 70 packages in `packages/scat-tools/uv.lock` resolve differently in the root `uv.lock` (no test failed because of it): babel 2.18.0 to 2.19.0, backrefs 8.3.1 to 8.3.3, cryptography 50.0.2 to 51.0.1, fonttools 4.68.0 to 4.69.1, httpx 0.28.1 to 0.29.0, idna 3.20 to 3.22, markdown 3.11.3 to 3.11.4, mkdocs-material 9.8.2 to 9.8.3, platformdirs 4.14.8 to 4.16.0, pydantic-settings 2.16.3 to 2.16.4, pymdown-extensions 13.1.2 to 14.0.1, pyparsing 3.3.3 to 3.3.4, python-multipart 0.0.34 to 0.0.37, pyyaml 6.0.4 to 6.0.5, ruff 0.17.6 to 0.17.8, sse-starlette 3.7.1 to 4.0.1, starlette 1.10.0 to 1.11.2, urllib3 2.8.0 to 2.8.1, uvicorn 0.54.0 to 0.58.0. pydantic, rdflib, matplotlib and mcp resolve as in the member's lock.

## Output

The dot-progress rows of pytest (83 lines of `.` and `s` with a percentage) are omitted; everything else is as printed.

```
Sun Dec 20 08:37:34 EST 2026
==> tests
   Building byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP4-U1
      Built byoo @ file:///Users/z/Documents/GitHub/byoo-wt/WP4-U1
Uninstalled 1 package in 0.60ms
Installed 1 package in 1ms
============================= test session starts ==============================
platform darwin -- Python 3.12.12, pytest-9.2.0, pluggy-1.7.0
rootdir: /Users/z/Documents/GitHub/byoo-wt/WP4-U1
configfile: pyproject.toml
testpaths: tests
plugins: anyio-4.16.0
collected 1 item

tests/test_smoke.py .                                                    [100%]

============================== 1 passed in 0.01s ===============================
==> lint
All checks passed!
==> format
39 files already formatted
==> lock
Resolved 71 packages in 5ms
==> attribution
==> scat-tools tests (packages/scat-tools, full suite)
   Building scat-tools @ file:///Users/z/Documents/GitHub/byoo-wt/WP4-U1/packages/scat-tools
      Built scat-tools @ file:///Users/z/Documents/GitHub/byoo-wt/WP4-U1/packages/scat-tools
Uninstalled 1 package in 1ms
Installed 1 package in 2ms

R-5 on a generated vault of 500 pages (best of 3, whole call)
  page             102.5 ms   limit 1000 ms
  neighborhood     125.0 ms   limit 2000 ms
  vault            149.9 ms   limit 5000 ms
  problems in the neighborhood of concern-000 : 0
rule ids in the catalogue: 31
rule ids with a seeded-defect test: 31
  SCAT-FM-PARSE                        5 test(s)
  SCAT-FM-REQUIRED                    10 test(s)
  SCAT-FM-TYPE                         9 test(s)
  SCAT-FM-STATUS                       5 test(s)
  SCAT-FM-CLAIMTYPE                   19 test(s)
  SCAT-FM-KIND                         6 test(s)
  SCAT-FM-SHAPE                        7 test(s)
  SCAT-NAME                           10 test(s)
  SCAT-FIELD                          17 test(s)
  SCAT-ATTR-DISALLOWED                15 test(s)
  SCAT-ATTR-LINK                      27 test(s)
  SCAT-ATTR                           10 test(s)
  SCAT-LINK-DANGLING-BODY             30 test(s)
  SCAT-LINKPAGE                       13 test(s)
  SCAT-BROADER                         8 test(s)
  SCAT-CAP                            12 test(s)
  SCAT-MODE-CONFIG                    13 test(s)
  SCAT-CAP-CONFIG                     14 test(s)
  SCAT-OLD-SHAPE                       6 test(s)
  SCAT-NOEDGES                        14 test(s)
  SCAT-UNCODED                        13 test(s)
  SCAT-TABLE-HEADER                   36 test(s)
  SCAT-TABLE-ROW                      21 test(s)
  SCAT-TABLE-TYPE                     21 test(s)
  SCAT-TABLE-LAYERS                   18 test(s)
  SCAT-END-NOLINK                     27 test(s)
  SCAT-END-NOPAGE                     18 test(s)
  SCAT-END-NOTNODE                    12 test(s)
  SCAT-LINK-NOTINTABLE                30 test(s)
  SCAT-STATEMENT                      31 test(s)
  SCAT-NARRATIVE-PARTS                 5 test(s)
without a test: []
harness: 31 of 31 rule ids validated; 697 problems validated; fix commands: 19 run, 4 parsed; closing guards: 31 rules, 697 problems, 943 options with edits, 12 named kind deviations
=============================== warnings summary ===============================
tests/contracts/test_wp47_consistency.py: 3 warnings
tests/mcp_server/test_mcp_actants.py: 40 warnings
tests/mcp_server/test_mcp_draw.py: 92 warnings
tests/mcp_server/test_mcp_evidence.py: 7 warnings
tests/mcp_server/test_mcp_gate.py: 8 warnings
tests/mcp_server/test_mcp_node_page_body.py: 40 warnings
tests/mcp_server/test_mcp_review.py: 10 warnings
tests/mcp_server/test_mcp_synthesise_views.py: 8 warnings
tests/mcp_server/test_mcp_tools.py: 84 warnings
tests/test_wp23_attribution_view.py: 5 warnings
tests/views/test_layered_parity.py: 7 warnings
  /Users/z/.local/share/uv/python/cpython-3.12.12-macos-aarch64-none/lib/python3.12/contextlib.py:105: DeprecationWarning: Use `streamable_http_client` instead.
    self.gen = func(*args, **kwds)

-- Docs: https://docs.pytest.org/en/stable/how-to/capture-warnings.html
=========================== short test summary info ============================
SKIPPED [1] tests/deploy/test_image.py:69: set SCAT_IMAGE_TEST=1 (and SCAT_IMAGE) with a running docker to test the built image
SKIPPED [1] tests/deploy/test_review_defects.py:258: The applet's Stop path cannot run hermetically: it needs a window server and puts a status item in the real menu bar (no existing test starts the applet; test_menubar.py drives the launcher only). Its text is checked above.
SKIPPED [1] tests/docs/test_wp55_draw_sentences.py:101: got empty parameter set for (key)
SKIPPED [13] tests/test_stakeholder_guard.py:88: names the old shape on purpose
SKIPPED [2] tests/views/test_evidence_attribution.py:161: a required-mode narrative that names no one is an error, and a view refuses on it
SKIPPED [3] tests/views/test_evidence_attribution.py:174: a disallowed-mode narrative cannot name a contributor
SKIPPED [2] tests/views/test_review_attribution.py:76: a required-mode narrative that names no one is an error
SKIPPED [3] tests/views/test_review_attribution.py:87: a disallowed-mode narrative cannot name a contributor
5741 passed, 26 skipped, 304 warnings in 439.59s (0:07:19)
scat-tools passed count 5741 equals the baseline
==> scat-tools lint (member configuration)
All checks passed!
==> scat-tools format (member configuration)
260 files already formatted
check passed
PYTEST_ADDOPTS=-rs ./scripts/check.sh --full  213.81s user 62.77s system 62% cpu 7:23.64 total
EXIT 0
Sun Dec 20 08:44:57 EST 2026
```

## Sun 20 Dec 2026, WP5a-U2: +4 guard cases for new files

WP5a-U2 adds four files under `packages/scat-tools/src/scat_tools/process/`: `__init__.py`, `instance.py`, `port.py` and `readers.py`. `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains four passing cases (one per file). `Passed:` goes from 5741 to 5745 and `Total:` from 5767 to 5771 (5745 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. No existing test was lost, changed or turned into a skip. This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12). The record above stays as the run at `ae1ba7d`.

## Sun 20 Dec 2026, WP5a-U3: +1 guard case for a new file

WP5a-U3 adds one file under `packages/scat-tools/src/scat_tools/process/`: `status.py`. `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains one passing case (606 collected on dev, 607 on this branch). `Passed:` goes from 5745 to 5746 and `Total:` from 5771 to 5772 (5746 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. No existing test was lost, changed or turned into a skip. This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12).

## Sun 20 Dec 2026, WP5c-U4: +1 guard case for a new file

WP5c-U4 adds one file of a suffix the guard scans under `packages/scat-tools/src/scat_tools/`: `coupling.py` (`coupling.ini` has the suffix `.ini`, which the guard does not scan, and adds none). `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains one passing case. `Passed:` goes from 5746 to 5747 and `Total:` from 5772 to 5773 (5747 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. No existing test was lost or turned into a skip; the changed tests are listed in the unit's report. This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12).

## Sun 20 Dec 2026, WP5c-U10: +1 guard case for a new file

WP5c-U10 adds one file under `packages/scat-tools/src/scat_tools/`: `pairing.py` (SCAT's pairing bundle). `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains one passing case (609 collected on this branch, 608 without the file; the whole member suite collects 5774 with the file and 5773 without). `Passed:` goes from 5747 to 5748 and `Total:` from 5773 to 5774 (5748 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. No existing test was lost, changed or turned into a skip. This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12).

## Mon 21 Dec 2026, WP5d-U7: +1 guard case for a new file

WP5d-U7 adds one file of a suffix the guard scans under `packages/scat-tools/src/scat_tools/`: `records.py` (SCAT's adapter to the records base). `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains one passing case, `tests/test_stakeholder_guard.py[src/scat_tools/records.py]` (5774 collected before the file, on dev with WP5c-U10's `pairing.py`, 5775 after; the guard also scans the file for the old words, and passes). `Passed:` goes from 5748 to 5749 and `Total:` from 5774 to 5775 (5749 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. No existing test was lost, changed or turned into a skip; no SCAT test was edited (the new tests are at the repository root, `tests/scat_records/`). This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12).

## Mon 21 Dec 2026, WP5d-U8: +8 cases (5749 to 5757 passed, 5775 to 5783 total)

WP5d-U8 adds eight cases to the SCAT suite and removes none. `Passed:` goes from 5749 to 5757 and `Total:` from 5775 to 5783 (5757 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. The added cases:

1. `tests/checks/test_records_rule.py::test__scat_records__a_hand_edit_of_status_is_one_warning_and_a_vault_with_no_store_none`, the seeded test of the new rule (one file per rule: `tests/checks/test_coverage.py::test__every_rule_has_a_seeded_test` requires a `test__scat_records__...` test for each rule of the catalogue, and the catalogue now lists `SCAT-RECORDS`).
2. `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer[src/scat_tools/checks/records.py]`, the guard case for the new source file `checks/records.py` (SCAT's reconciliation check, the rule `SCAT-RECORDS`; the section it adds to `checks/rules.ini` has the suffix `.ini`, which the guard does not scan, and adds none). This is the ACE's rule in `work-packages/WP5a-decisions.md` (Sun 20 Dec 2026, 14:12).
3. The same test with `[tests/checks/test_records_rule.py]`, the guard case for the new test file (the guard runs over test files too; the earlier note of this unit missed it).
4. `tests/independent/test_seeded_defects.py::test_seeded_defect[RECORDS-a-status-edited-by-hand@draft]`
5. `tests/independent/test_all_fixes_apply.py::test_every_fix_of_every_seed_applies_and_clears[RECORDS-a-status-edited-by-hand@draft]`
6. `tests/independent/test_all_fixes_apply.py::test_no_fix_adds_an_error_but_a_named_exposure[RECORDS-a-status-edited-by-hand@draft]`
7. `tests/independent/test_who_decides.py::test_every_message_says_who_decides[RECORDS-a-status-edited-by-hand@draft]`
8. `tests/independent/test_who_decides.py::test_the_commands_a_fix_names_are_offered_by_the_code_stage[RECORDS-a-status-edited-by-hand@draft]`

Cases 4 to 8 are the five cases of one added seed, `RECORDS-a-status-edited-by-hand` (at `draft` only: the rule does not follow status), which the catalogue test `test_every_rule_of_the_catalogue_has_a_seed_that_expects_it` requires.

Correction of the earlier note of this section, which read 5749 to 5751 (5775 to 5777) and counted +2, the guard case and the seeded test: the true figure at that head was +3, because the guard also runs over the new test file (5752 passed, 26 skipped, 5778 total). The five seed cases then made the eight.

No existing test was lost or turned into a skip. Existing tests changed, each only in a rule count or an id list (31 to 32): `tests/domain/test_registry.py`, `tests/assembly/test_scat_pairing.py`, `packages/scat-tools/tests/checks/test_coverage.py` and `test_scopes.py`, and in the six-failure fix `tests/machine/test_closing_guards.py`, `tests/machine/test_harness_coverage.py` and `tests/scripts/test_rules_without_tests.py`. The new tests of the check are at the repository root, `tests/scat_records/`, and are not in this baseline (among them the test of the quoted vault path in a command).

## Wed 23 Dec 2026, WP6f-U24b and WP8-W-A4: +2 guard cases (5757 to 5759 passed, 5783 to 5785 total)

Two files are added under `packages/scat-tools/src/scat_tools/`: `bundle.py` (WP6f-U24b: SCAT as an installable bundle, found by name) and `README.md` (WP8-W-A4: the readme the package's `readme` field names, kept out of the wheel by one `exclude` line). `tests/test_stakeholder_guard.py::test_the_old_word_does_not_name_the_s_layer` is parametrized over every file in `src/scat_tools`, so it gains two passing cases: `...[src/scat_tools/bundle.py]` and `...[src/scat_tools/README.md]`. No case is removed or changed. `Passed:` goes from 5757 to 5759 and `Total:` from 5783 to 5785 (5759 passed, 26 skipped). `Skipped:` and `Environment-skips:` are unchanged. Recorded by the ACE's ruling of 23 Dec 2026 (WP6f-decisions, the g36 row).
