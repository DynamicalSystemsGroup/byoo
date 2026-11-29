# Hand over and report

Stage: report. Done by: coder and analyst.

!!! tip "Your next step"
    In your vault folder, run `uv run scat check` and read what it says.

The coder hands over a clean model; the analyst writes the report from the findings and hands it to the organiser.

## Reaching a clean whole-vault check

"Clean" means **zero errors**. A check with nothing to report prints `no problems`.

1. Run `uv run scat check`. Read the errors first.
2. Fix each the way its `Fix:` line says. Check the page, then its neighbourhood, then the whole vault.
3. Run `uv run scat check` again. When it ends `0 errors` or prints `no problems`, you are clean.

A page left at `stub` or `draft` does not stop a clean check, because an unfinished page is never faulted for being unfinished. Each warning is a to-do.

## Index pages

`uv run scat index` writes the index pages (Obsidian Bases, `index/<type>.base`) that are missing and never rewrites one. The template ships them, so on a fresh copy every line says `unchanged`.

## Commit and push

Your vault is a git repository, and it is private. Save the work as a commit, then push it:

```text
git status
git add .
git commit -m "Code the notes from my first session"
git push
```

`git status` shows what the commit will hold. `git add .` stages every change git does not ignore, including a drawing such as `fingerprint.png`; to leave a file out, name the files you want or list it in `.gitignore`. Commit when the whole-vault check ends with zero errors. If `git status` says there is nothing to commit, go on to `git push`, or to the lock below.

## Lock a version

To state that the model is finished, tag the commit you pushed, then push the tag:

```text
git tag v1
git push origin v1
```

The tag name is yours to choose, and any name that is not already a tag will do. The tag names that commit for good; later commits do not move it. Run the whole-vault check first, so the version you lock is clean.

### See which commit a tag pins

```text
$ git rev-parse v1^{commit}
31da04dc8bf6416a2328384572727a044a58fbf1
$ git ls-remote --tags origin v1
31da04dc8bf6416a2328384572727a044a58fbf1	refs/tags/v1
```

The two hashes match when the tag you pushed is the tag you locked. `git show --stat v1` shows that commit's message and files.

## Report

The analyst writes the report from the findings of [Analysis](analysis.md) and hands it to the organiser, who is accountable for it.

## Where next

- [Analysis](analysis.md)
- [Roles](roles.md)
- [Home](index.md)
