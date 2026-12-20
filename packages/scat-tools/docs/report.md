# Hand over and report

Stage: report. Done by: organiser, participant liaison, event coordinator, facilitator, analyst and coder.

!!! tip "Your next step"
    Find your role below and do its part.

## Organiser

Releases the material at the level and under the licence chosen (choices 6 and 7), keeps the promises of choices 6 to 9 ([Data, rights and consent](data-and-consent.md)), and accepts the report: reads it against choices 4, 6 and 7, then tells the analyst it is accepted, or what to change.

## Participant liaison

Sends each participant what they are owed, and when, as choice 9 set it.

## Event coordinator and facilitator

If a findings session was promised, they arrange and run it. Participants are shown the findings and the views, never the raw notes, and their response is heard; it is not a capture session.

## Analyst

Writes the report from the findings of [Analysis](analysis.md), as a document or a page, and hands it to the organiser.

### Build the report from an outline

The report can be built from the vault, so that every number and picture in it comes from the coded data. Three things
are kept apart:

- **The outline**, a YAML file, says which plots are shown for which part of the data and at which tier.
- **The readings** are the short texts under the plots, one plain file each in `readings/` beside the outline. The
  analyst writes them. The tool never writes one and never calls a model.
- **`built/`**, beside the outline, is made by the tool and can be deleted and made again.

```text
uv run python -m scat_tools.report make views/report/report.yaml
uv run python -m scat_tools.report fill views/report/report.yaml all.network < reading.md
uv run python -m scat_tools.report check views/report/report.yaml
```

`make` writes a notebook with every plot drawn, the report's pages as a MyST site in `built/site` (serve it with
`myst start` from that folder), and two folders. `built/data` holds each plot's picture and the rows behind it as CSV
and JSON, named by the plot. `built/prompts` holds, for each reading, the facts its plot shows and how that kind of
plot is read; it is working material for whoever writes the reading, and git ignores it. `fill` stores a reading.
The outline's `after:` is text put at the end of every section's page, under the plots (a section can give its
own); `{id}` and `{title}` in it stand for the section's.
The outline's `built:` names another folder for everything `make` writes, from the outline's folder (`built: ../out`);
without it the folder is `built`, beside the outline.

`check` lists readings that use a number or an item name their plot does not have. The outline's form, with an
example, is at the top of `scat_tools/report.py` (`uv run python -c "import scat_tools.report as r; print(r.__doc__)"`).

## Coder

The coder hands over a clean model.

### Reaching a clean whole-vault check

"Clean" means **zero errors**. A check with nothing to report prints `no problems`.

1. Run `uv run scat check`. Read the errors first.
2. Fix each the way its `Fix:` line says. Check the page, then its neighbourhood, then the whole vault.
3. Run `uv run scat check` again. When it ends `0 errors` or prints `no problems`, you are clean.

A page left at `stub` or `draft` does not stop a clean check, because an unfinished page is never faulted for being unfinished. Each warning is a to-do.

### Index pages

`uv run scat index` writes the index pages (Obsidian Bases, `index/<type>.base`) that are missing and never rewrites one. The template ships them, so on a fresh copy every line says `unchanged`.

### Commit and push

Your vault is a git repository, and it is private. Save the work in small commits, one page or one merge at a time, each
after the check ends with no errors, then push:

```text
git status
git add .
git commit -m "Code the notes from my first session"
git push
```

`git status` shows what the commit will hold. `git add .` stages every change git does not ignore, including a drawing such as `fingerprint.png`. For one page at a time, name it instead (`git add concern/unsafe-equipment.md`), or list a file in `.gitignore`. If `git status` says there is nothing to commit, go on to `git push`, or to the lock below.

### Lock a version

To state that the model is finished, tag the commit you pushed, then push the tag:

```text
git tag v1
git push origin v1
```

The tag name is yours to choose, and any name that is not already a tag will do. The tag names that commit for good; later commits do not move it. Run the whole-vault check first, so the version you lock is clean.

#### See which commit a tag pins

```text
$ git rev-parse v1^{commit}
31da04dc8bf6416a2328384572727a044a58fbf1
$ git ls-remote --tags origin v1 'v1^{}'
31da04dc8bf6416a2328384572727a044a58fbf1	refs/tags/v1
```

```text
$ git ls-remote --tags origin v1 'v1^{}'
<hash of the tag itself>	refs/tags/v1
<hash of the commit>	refs/tags/v1^{}     <- compare this one
```

A tag made with `git tag` prints one line. A tag made in GitHub Desktop (an annotated tag) prints two, as in the second block: the tag
itself, then the commit on the line that ends `v1^{}`. The last line is the one to compare. It matches the hash `git
rev-parse v1^{commit}` printed when the tag you pushed is the tag you locked. `git show --stat v1` shows that commit's message and files.

## Where next

- [Analysis](analysis.md)
- [Roles](roles.md)
- [Home](index.md)
