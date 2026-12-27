# Release runbook: publishing byoo 0.1.0

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

For the chief engineer. Every step marked **the chief engineer's act: not run** publishes or needs his account,
and has not been done: nothing has been uploaded, tagged or released. The steps without that mark are local and
change nothing outside this machine. What is ready, and what was checked, is in [readiness.md](readiness.md).

You need: `git`, `uv`, the `gh` command signed in to GitHub, and an account on PyPI with an API token. Keep the
token in your shell only; never write it in a file or the repository.

## Notes before you start

- **The release set** is four distributions: `byoo`, `byoo-surface`, `byoo-ant` (imports as `ant_entry`) and
  `scat-tools`. The first three are 0.1.0; scat-tools keeps its own number, `0.2.0`, a final
  number so that a plain `pip install scat-tools` finds it. The chief engineer confirms the number at publication.
- **byoo-surface ships with byoo as a separate distribution**, not inside it: it needs `byoo>=0.1.0,<0.2`, installs
  the `byoo` command, and is uploaded right after `byoo`. Pairings are separate again: a user installs
  `byoo-ant` or `scat-tools` beside it. The hosted service's container image is not part of this release; it is built
  from the same commit by whoever goes live (`docs/surface/readiness.md`).
- **scat-tools' licence.** The Apache-2.0 licence and notice are inside the scat-tools distribution. The upstream
  repository, `DynamicalSystemsGroup/scat-tools`, has no licence file of its own. That is a note, not a blocker; see
  the reminder at the end.

## Steps

1. **Fix the commit.** On `main`, with a clean tree, at the commit you mean to release:

       git switch main && git pull && git status --short && git rev-parse HEAD

   `git status --short` should print nothing; the last line is the commit hash. Write it down.

2. **Check.** `scripts/check.sh --full` (over six minutes) must end with every step passing.

3. **Build.** Outside the repository, so the tree stays clean:

       uv build --all-packages --out-dir ../byoo-release-0.1.0
       ls ../byoo-release-0.1.0

   Eight files appear: `byoo-0.1.0`, `byoo_ant-0.1.0`, `byoo_surface-0.1.0` and `scat_tools-0.2.0`, each as a
   `.tar.gz` and a `-py3-none-any.whl`.

4. **Try the wheels on a clean environment.**

       uv venv --python 3.12 ../byoo-try
       uv pip install --python ../byoo-try/bin/python ../byoo-release-0.1.0/*.whl
       ../byoo-try/bin/byoo --help
       ../byoo-try/bin/scat --help

   Both commands print their usage. Delete `../byoo-try` afterwards.

5. **Upload, in dependency order. The chief engineer's act: not run.** `byoo` first, since the others require it. Set the token for
   this shell only, then upload one distribution at a time:

       export UV_PUBLISH_TOKEN=<his PyPI token>
       uv publish ../byoo-release-0.1.0/byoo-0.1.0*
       uv publish ../byoo-release-0.1.0/byoo_surface-0.1.0*
       uv publish ../byoo-release-0.1.0/byoo_ant-0.1.0*
       uv publish ../byoo-release-0.1.0/scat_tools-0.2.0*   # last, and only if you accept the note above

   If an upload stops part-way, run the rest again with `--check-url https://pypi.org/simple/` added to each
   `uv publish`: it skips files already there. PyPI never accepts the same file name twice.

6. **Check the published packages. The chief engineer's act: not run.** In a new environment, install from the index and run the
   same two `--help` commands as step 4:

       uv venv --python 3.12 ../byoo-fresh
       uv pip install --python ../byoo-fresh/bin/python byoo-surface byoo-ant scat-tools
       ../byoo-fresh/bin/byoo --help

7. **Tag. The chief engineer's act: not run.** The tag marks the commit from step 1:

       git tag -a v0.1.0 -m "byoo 0.1.0" <the hash from step 1>
       git push origin v0.1.0

8. **Release notes. The chief engineer's act: not run.** Create the GitHub release from the tag, with notes that name the four
   distributions and versions, give the install line (`pip install byoo-surface byoo-ant scat-tools`; scat-tools 0.2.0 is a final number), state the licences (Apache-2.0; ANT's entry also CC0-1.0 and CC-BY-4.0 for ant-rdf's data, credit
   `d71b34e`), and link `docs/release/readiness.md`:

       gh release create v0.1.0 --title "byoo 0.1.0" --notes-file <his notes file>

## If something is wrong afterwards

- A published version cannot be replaced or reused. On PyPI, open the project, then Manage, then the release, and
  choose Yank: installers then skip it unless it is asked for by number. Fix forward with `0.1.1` (change the version
  in each `pyproject.toml` and the matching requirement bounds, and run the steps again).
- A wrong tag that nobody has used: `git push origin :refs/tags/v0.1.0` and `git tag -d v0.1.0`, then tag again.
  A release others may have pulled is better left and followed by `0.1.1`.

## Reminder: scat-tools' licence (his decision)

You chose Apache-2.0, copyright DSG, on 20 Dec, and the root `NOTICE` says it covers `packages/scat-tools/`. The
scat-tools distribution carries that licence and notice. The upstream repository itself has no licence file. Before
anything containing SCAT's code is published, decide: (a) confirm Apache-2.0 for scat-tools by adding the licence to
the upstream repository, or (b) keep scat-tools out of what is published (skip its upload in step 5). What depends on
it: the scat-tools distribution, SCAT's process and domain entries (the heavy process lives in it), and the heavy
getting-started path from PyPI. `byoo`, `byoo-surface` and `byoo-ant` do not depend on it.
