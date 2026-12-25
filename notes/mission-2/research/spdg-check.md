# Scientific Python Development Guide check (WP11 D-2)

Checks the core (`pyproject.toml`, `src/byoo`) against mission R-15 and the guide's layout, packaging, style, docs and docstring-lint practice. Findings carry evidence; a gap is flagged **GAP**, never fixed here. Measured at `1025e796` (dev), ruff 0.17.8, 25 Dec 2026. Guide pages: [packaging](https://learn.scientific-python.org/development/guides/packaging-simple/), [style](https://learn.scientific-python.org/development/guides/style/), [docs](https://learn.scientific-python.org/development/guides/docs/).

## 1. Mission R-15 criterion by criterion

| # | Criterion | Finding | Evidence | Gap |
|---|---|---|---|---|
| 1 | src layout | Met. Package at `src/byoo/` (67 `.py` files, about 15,000 lines); tests in `tests/`; `docs/` beside `src/`; README and LICENSE present. Each workspace package also uses `packages/<name>/src/<module>/`. | `ls src/byoo`; `find src/byoo -name '*.py' \| wc -l` gives 67; guide: packaging page, "Package structure" | no |
| 2 | Metadata in `pyproject.toml` | Partly. Present: name, version `0.1.0` (static), description, requires-python `>=3.12`, readme, SPDX licence plus `license-files`, dependencies, `[dependency-groups] dev`, PEP 621 backend `uv_build` (a listed backend). Absent: `authors`, `classifiers` (including `Typing :: Typed`), `[project.urls]` (Homepage, Bug Tracker, Changelog), `keywords`, `[project.scripts]` on the core, a `docs` dependency group. Version is static, not backend-derived. | `cat pyproject.toml` (the `[project]` table has no `authors`, `classifiers` or `urls` keys; `grep -n "classifiers\|urls\|authors" pyproject.toml` prints nothing); guide: packaging page, "pyproject.toml: project table" (its classifiers and URLs guidance sit inside that section) | **GAP-1** |
| 3 | Public API apart from private modules | Weak. Top-level `byoo.__all__` lists `__version__`, `domain`, `process`, `records`, lazy via `__getattr__`. Seven subpackages (`assembly`, `coupling`, `domain`, `process`, `records`, `step`, `tiers`) define `__all__` in `__init__.py`. But no module or file is underscore-private: `ls src/byoo \| grep '^_'` prints only `__init__.py`; 217 top-level `_`-prefixed defs exist inside public-named modules. So the public surface is the `__all__` lists and convention, not a private-module boundary; `byoo.shown`, `byoo.bounded`, `byoo.kinds_of`, `byoo.shown_registry` are public by name. No `py.typed`. | `grep -c __all__ src/byoo/<sub>/__init__.py` gives 1 for each of the seven; `ls src/byoo/py.typed` fails; `grep -rn "^def _\|^class _" src/byoo \| wc -l` gives 217 | **GAP-2** (decide and declare the public set; mark the rest private by `_` prefix or by an explicit list; add `py.typed` if typed) |
| 4 | NumPy-style docstrings on every public module, class, function, method | Not met. Module and package docstrings exist (D100, D104: 0 findings) but 200 public items lack docstrings, and existing docstrings are prose, not NumPy-sectioned: there are no `Parameters`, `Returns` or `Raises` sections and no `-----` underlines anywhere in `src/byoo` (`grep -rn "^\s*Parameters$" src/byoo \| wc -l` gives 0; `grep -rn "^\s*-\{4,\}$" src/byoo \| wc -l` gives 0). The lint does not see this, because numpy convention does not require sections to exist. | Section 2 counts | **GAP-3** (docstrings), **GAP-4** (sections), **GAP-9** (layout) |
| 5 | Local documentation build with an API reference generated from docstrings | Not met. No `mkdocs.yml`, no `conf.py`, no docs dependency group, no docs step in CI. `docs/` holds Markdown guides (`docs/guide/`), design records and `docs/reference/`, which is not an API reference: `docs/reference/generate.py` renders the surface's `describe` output (operations of each installed pairing), with `--check` for staleness; it never reads docstrings. | `ls mkdocs.yml` fails (absent); `grep -n docs .github/workflows/ci.yml` prints nothing; `head docs/reference/generate.py` | **GAP-5** |

R-15's verification column asks for "a docstring lint over the public API; a strict documentation build in CI". Neither exists today: ruff has no `select` (default rule set only; `[tool.ruff]` sets `line-length`, `target-version`, `extend-exclude`), and CI runs shards, `scripts/check.sh --checks`, and SCAT's job only.

## 2. Docstring lint counts

Command (read-only), full pydocstyle under the numpy convention:

`uv run --frozen ruff check --select D --config "lint.pydocstyle.convention='numpy'" src/byoo --statistics`

```
212 D401 non-imperative-docstring-summary
205 D205 incorrect-blank-line-after-docstring-summary
202 D209 missing-newline-after-last-docstring-paragraph   [fixable]
103 D102 undocumented-public-method
 36 D105 undocumented-magic-method
 17 D101 undocumented-public-class
  7 D103 undocumented-public-function
  6 D400 docstring-summary-without-period
  2 D301 escape-sequence-in-docstring
  1 D403 docstring-starts-with-lowercase-letter   [fixable]
Found 791 errors.   (203 fixable)
```

Missing-docstring rules alone (`--select D100,D101,D102,D103,D104,D105,D106,D107`): D102 103, D107 37 (public `__init__`; numpy convention ignores D107, so it is outside the 791), D105 36, D101 17, D103 7, total 200. D100 and D104 (module and package) are 0. Top-level `def`/`class` definitions without a leading underscore: 291 (`grep -rn "^def [a-z]\|^class [A-Z]" src/byoo \| wc -l`), counted for scale, not a denominator for the 200 (methods are not in it).

Worst files by missing docstrings: `records/kinds.py` 17, `step/state.py` 11, `records/history.py` 11, `records/port.py` 10, `process/port.py` 10, `domain/loader.py` 9, `assembly/__init__.py` 8. Ruff treats a name as public unless it or its module starts with an underscore, and no module here does, so the 791 includes items in modules outside the `__all__` lists; the public gap may be smaller once the public set is declared (GAP-2).

Style findings (D205, D209, D401) are layout of existing prose docstrings: a multi-line summary with no blank line after the first line, and the closing quotes on the last text line. Both are one house habit, repeated over about 200 docstrings. Mass changes belong in one mechanical unit (203 are autofixable).

## 3. The guide's other practice

| Topic | Finding | Evidence | Gap |
|---|---|---|---|
| Build backend | `uv_build`, a PEP 621 backend the guide lists; hatchling is the guide's first choice and the four lighter workspace packages use it. | `[build-system]`; `packages/*/pyproject.toml` | no (note the mix) |
| Ruff (style page) | Config minimal: no `lint.select`/`extend-select`, so only the default rules run; guide suggests extend-select groups (B, UP, RUF, PT, PTH, and others) and `show-fixes`. The guide itself does not recommend ruff's `D` rules ("Too many doc requests" in its ALL example); R-15 deliberately goes further. | `[tool.ruff]` in `pyproject.toml`; style page | **GAP-6** (select the chosen rules, with `D` scoped to the public API per R-15) |
| Pre-commit | None: no `.pre-commit-config.yaml`; `scripts/check.sh` plays that role and CI runs it. | `ls -a`; `scripts/check.sh` | no (the repo's own gate; record the choice) |
| Type checking | None: no mypy/pyright config and no `py.typed`, though code is annotated. | `grep -n mypy pyproject.toml` prints nothing | **GAP-7** (observation: no type checker is configured) |
| Pytest config | Present (`testpaths`, `pythonpath`, `filterwarnings`); guide's `minversion`, `addopts = ["-ra", "--strict-markers", "--strict-config"]`, `xfail_strict`, `log_level` are absent. | `[tool.pytest.ini_options]` | **GAP-8** (minor) |
| Task runner | No `noxfile.py`; `scripts/check.sh` and `uv run` replace it. | `ls` | no (record the choice) |
| Docs tooling | Guide's current options: Sphinx with MyST, ProperDocs (a maintained MkDocs fork, drop-in), Zensical. House style (mission doc default; `scat-tools/mkdocs.yml` as precedent: Material theme, `strict: true`) is MkDocs plus Material plus mkdocstrings. The guide now names ProperDocs as the maintained MkDocs-compatible tool because MkDocs's future is uncertain; mkdocstrings works with it. Guide docs group: `properdocs`, `mkdocs-material`, `mkdocstrings-python`. | docs guide page (tools, API generation and docs dependency group parts); `packages/scat-tools/mkdocs.yml` | **GAP-5** (the mission default stands; noted: the guide now names ProperDocs as a maintained MkDocs-compatible fork; no decision requested) |
| Docs content | Guide recommends Diataxis (tutorials, how-to, reference, explanation); existing `docs/guide/` is partly such; mission default is the same. | docs page; `ls docs/guide` | folded into GAP-5 |
| Read the Docs | Not applicable: publishing the site is a non-goal (mission #32); a local build is the requirement. | MISSION-2.md non-goals | no |
| Tests location, README, LICENSE | `tests/`, `README.md` (54 lines), `LICENSE`, `NOTICE` present. | `ls` | no |
| CI | Linux CI on `dev`; jobs: shards, checks, scat. No docs-build or docstring-lint job. | `.github/workflows/ci.yml` | folded into GAP-3, GAP-5, GAP-9 |

## 4. Workspace packages under `packages/`

Each has its own `pyproject.toml` and `src/<module>/` (src layout met), with README, LICENSE and NOTICE. Not audited beyond that.

| Package | Distribution name | Note |
|---|---|---|
| `agentic-entry` | `byoo-agentic` | hatchling; registry entry for the agentic process |
| `ant-entry` | `byoo-ant` | registry entry for ANT |
| `byoo-registry` | `byoo-registry` | hatchling; registry of entries and pairings |
| `byoo-surface` | `byoo-surface` | operating surface (CLI, MCP, layer, stores) |
| `glossary-entry` | `byoo-glossary` | hatchling; glossary knowledge complex entry |
| `scat-tools` | `scat-tools` | SCAT's history at `ae1ba7d`; excluded from ruff (`extend-exclude`) and has its own `mkdocs.yml` (`strict: true`, Material). Noted, not audited. |

Whether R-15 covers these packages is a scope question for D-2's reader; the lint above covers `src/byoo` only. Packages share the metadata gaps of GAP-1 until checked (not measured here).

## 5. Gaps, in the order of the phase-4 work each implies

1. **GAP-2: declare the public API.** Decide which modules are public; mark the rest private (underscore prefix or an explicit list) and add `py.typed` if typed. Do this first: every later count depends on it.
2. **GAP-3: write the 200 missing docstrings** (D101 17, D102 103, D103 7, D105 36, D107 37, public set only) after the refactor settles the code; documenting code that is about to change is rework.
3. **GAP-4: NumPy sections** (`Parameters`, `Returns`, `Raises`) on the public API; ruff cannot demand them, so a review or a lint plugin does, and mkdocstrings renders them.
4. **GAP-9: the mechanical docstring layout fixes** (D205, D209, D401, D400, D301, D403; 203 autofixable) in one unit, last, once text is final.
5. **GAP-6: ruff config:** `lint.select` with `D` and the numpy convention scoped to the public API, plus the chosen guide groups; wire into `scripts/check.sh --checks`.
6. **GAP-5: the documentation build:** a `docs` dependency group, `mkdocs.yml` (strict, Material, mkdocstrings Python handler reading NumPy docstrings), API reference pages, reorganise `docs/` per Diataxis; a strict build step in CI.
7. **GAP-1: `pyproject.toml` metadata:** authors, classifiers (including `Typing :: Typed`), `[project.urls]`, keywords; decide static or backend-derived version; align or record the `uv_build`/hatchling mix.
8. **GAP-7: type checking:** no checker is configured and no `py.typed` ships; an observation, no ask.
9. **GAP-8: pytest strictness** (`--strict-markers`, `--strict-config`, `xfail_strict`, `minversion`); minor.

Notes: whether R-15 reaches the workspace packages under `packages/` is not settled by the mission text, and the lint above covers `src/byoo` only; the core has no type checker (GAP-7).
