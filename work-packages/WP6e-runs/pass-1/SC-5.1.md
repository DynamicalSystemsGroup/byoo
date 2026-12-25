# Run record: SC-5.1, pass 1

The run record of `docs/user-testing/protocol.md` section 6, from `../TEMPLATE.md`. Bound on Fri 25 Dec 2026,
04:15 (New York): E-1, E-2, E-4 and E-9's start check are filled; the rest is filled after the run.
`tests/usertest/test_binding_rest.py` checks this binding against its sources.

## The binding (before the run)

- **Start state.** No declarations and no instance. The base's code is hashed at the start
  (`scripts/usertest/seeds.py SC-5.1`, every file of `src/byoo/`) and again at the end.
- **The maker's environment** (protocol 9, scenarios section 6): the documents, and an environment in which the
  maker assembles what they write against the base's public API, byoo installed as a wheel in it; the base is
  read only to the maker. Assembly is a library call there, and E-1 records it so after the run.
- **The instance** the maker sets is hosted (the ACE, 25 Dec 04:21): the evaluator brings up the disposable form
  with `deploy/disposable/up.sh --entry-folder DIR` on the maker's folder (never with `--entries`). It mounts DIR
  read only and serves instance `maker-1`, bound by the `maker-1` rows of the binding file. To be hosted, the
  maker's declarations take a registry entry's own form: a `pyproject.toml` with exactly one row under
  `[project.entry-points."byoo_surface.entries"]`, `name = "module:attribute"`, the module beside it or under
  `src/`, and the entry-point name equal to the bundle's own name. The maker's client is the agent's own MCP
  tools against `maker-1`, with `ana`'s bearer.
- **What `up.sh --entry-folder` refuses** (exit 2, before anything starts; its own words):
  - `--entry-folder needs a value`;
  - `--entry-folder needs a folder, not an empty name`;
  - `give --entries or --entry-folder, not both`;
  - `--entry-folder: reading DIR's pyproject.toml needs Python 3.11 or later (python3, python3.12 or python3.11 on the PATH, or uv)`;
  - a DIR that `is not an entry the surface can load`, for: `no such folder`; `no pyproject.toml in it`;
    `its pyproject.toml is not valid TOML`; `no entry declared under [project.entry-points.` with the group's name;
    `more than one entry declared under` the group; `the entry` given not as `name = "module:attribute"`;
    `no module` of that name in DIR or its `src/` folder; `its module` not parsing; `its module` defining no
    such attribute (read from its source, never imported).

  The entry-point name equal to the bundle's own name is a requirement `deploy/README.md` states, and it is
  not checked by `up.sh`: a mismatch is met, if at all, only when the service loads the entry.
- **Pairing.** The maker's new domain with the registry process the maker chooses by its when-and-why
  attributes; the planned one is the light process, the fallback the heavy process. E-1 records the one chosen.

| condition | met | how it was checked |
|---|---|---|
| no "tests only if" condition | met | `scenarios.md` 8.5 lists none for SC-5.1 |
| the three-swaps wish | after the run | the evaluator records, from the contracts, whether it can be said in their forms |

| actor | identity | composed by `scripts/usertest/brief.py` | sha256 of the brief |
|---|---|---|---|
| M1 | ana | `SC-5.1 --brief user --kind person --persona P5`, E-2's documents for M1 | 1e06da009625f41e8b79e8930a473e6c05bbf9774815bf81c90f52ca04c4726c |

**Open for the run.** `ana` is bound on `maker-1` only in `deploy/disposable/operator/bindings-usertest.json`,
under the harness flag `BYOO_DISPOSABLE_USERTEST=1`, as a test identity, in the light process's person role
(`ethnographer`), the planned pairing. No other committed binding file names `maker-1`. A maker who chooses the
heavy fallback needs that row's role changed to the heavy person role before the form is brought up.

## E-1 Identity of the run (filled before the run)

- Run: persona P5, scenario SC-5.1 (versions: `personas.md` 12960ca65fc6, `scenarios.md` 2038cbec4329), pass 1, date: after the run
- Pairing: process chosen by the maker (planned: ANT light process 0.1.0+d71b34e; fallback: SCAT lifecycle 0.2.0), at start / at end after the run; domain the maker's own, written in the run
- Surface: the base's public API and documents (to write and assemble); the operating surface (MCP) to set and run
- Form: the maker's environment as provided; the instance hosted, `up.sh --entry-folder DIR`, instance `maker-1` (to be confirmed as recorded by the instance)
- Real or synthetic run: synthetic

| id | kind | role | class | client |
|---|---|---|---|---|
| ana | person | ethnographer | synthetic person | M1, the maker, in the light process's person role on `maker-1`: the assembly environment, and MCP tools against `maker-1` with ana's bearer (ana-client) |

## E-2 What the user read (filled before the run)

Documents given, nothing else: each named at the path the run harness gives it in the actor's `$SANDBOX_CLIENT`
(under `documents/`, at its path from the folder that actor's given documents share), with its version and its
path in the repository; a registry entry is served, not given as a file. The documents opened are added after
the run.

| document | version | given to | from |
|---|---|---|---|
| `documents/guide/author.md` | 7144a4d8f6f7 | M1 | `docs/guide/author.md` |
| `documents/contracts/process-contract.md` | 3ed31ff1877d | M1 | `docs/contracts/process-contract.md` |
| `documents/contracts/domain-contract.md` | ad44fca64a6a | M1 | `docs/contracts/domain-contract.md` |
| `documents/contracts/coupling-constraints.md` | 546b2edf2d7d | M1 | `docs/contracts/coupling-constraints.md` |
| `documents/contracts/assembly-checks.md` | 551e1502f8f6 | M1 | `docs/contracts/assembly-checks.md` |
| the registry entries of `agentic`, as the surface serves them | byoo-agentic 0.1.0 | M1 | the registry |
| the registry entries of `agentic-glossary`, as the surface serves them | byoo-registry 0.1.0 | M1 | the registry |
| the registry entries of `ant`, as the surface serves them | byoo-ant 0.1.0 | M1 | the registry |
| the registry entries of `glossary`, as the surface serves them | byoo-glossary 0.1.0 | M1 | the registry |
| the registry entries of `heavy-glossary`, as the surface serves them | byoo-registry 0.1.0 | M1 | the registry |
| the registry entries of `scat`, as the surface serves them | scat-tools 0.2.0 | M1 | the registry |
| `documents/guide/user.md` | a9ae08648e85 | M1 | `docs/guide/user.md` |
| `documents/reference/README.md` | 29d089ed1449 | M1 | `docs/reference/README.md` |
| `documents/reference/generic.md` | dd813d0aadd6 | M1 | `docs/reference/generic.md` |

## E-3 The operation log

Not recorded yet: the evaluator fills it after the run.

## E-4 Hashes (filled before the run)

State start: no instance; trajectory start: none; base code start `30c8386980b0aedbb11de29c4601daa196c2b6ff64b712e0f68250455db0fdd1`; base code end after the run.

## E-5 The exported product

Not recorded yet: after the run.

## E-6 Findings

Not recorded yet: after the run; class and disposition at triage.

## E-7 Verdict per success test

Not recorded yet: after the run.

## E-8 The measures

Not recorded yet: after the run.

## E-9 No private content

No private content used: the data are synthetic (the seed-swap catalogue the maker invents from the brief). Data source: the scenario's brief.

## E-10 Recorded statements

Not recorded yet: after the run.
