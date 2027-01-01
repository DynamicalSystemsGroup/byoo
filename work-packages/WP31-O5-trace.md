# WP31-O5 trace

Thu 31 Dec 2026, 23:48. Records unit: local absolute paths out of the committed records, and a check that keeps them out. Calls: the PM's 23:45 row in `WP31-decisions.md`.

## Red run

Before any change, `tests/scripts/test_no_local_paths.py` failed on dev: 506 lines carried a local path (first: `.claude/agents/pm.md:8`, `notes/mission-2/physical/sprints/S6-adapters.md:77`). The new relative-row case in `tests/test_check_refs_sh.py` failed on `scripts/check-refs.sh` (no rows found: a relative path was skipped).

## The rewrite script

Run from the worktree, once, after the hand edit of `work-packages/MISSION-decisions.md` (the 21 Dec 08:30 quote keeps every word; the path became `[…]/glossary-complex`). P is the checkout's parent folder, read at run time; its value is written into no tracked file. Rules run in order, longest prefix first.

~~~python
import os, re, subprocess, sys

root = subprocess.check_output(["git", "rev-parse", "--show-toplevel"], text=True).strip()
common = subprocess.check_output(
    ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], text=True
).strip()
P = os.path.realpath(os.path.join(common, "..", ".."))
files = subprocess.check_output(["git", "ls-files", "-z"], text=True).split("\0")
e = re.escape(P)
rules = [
    (re.compile(e + r"/byoo/"), ""),
    (re.compile(e + r"/([A-Za-z0-9_-]+)"), r"../\1"),
    (re.compile(e + r"(?![A-Za-z0-9_/-])"), ".."),
    (re.compile(r"/private/tmp/claude-[0-9]+/s/[0-9]+/scratchpad"), "<scratchpad>"),
    (re.compile(r"/private/tmp/claude-[0-9]+"), "<session-tmp>"),
    (re.compile(r"/private/var/folders/[^\s`'\")]*?/T/"), "<tmp>/"),
]
n = 0
for rel in files:
    if not rel or rel.endswith("test_no_local_paths.py"):
        continue
    p = os.path.join(root, rel)
    if not os.path.isfile(p):
        continue
    b = open(p, "rb").read()
    if b"\0" in b:
        continue
    try:
        t = b.decode("utf-8")
    except UnicodeDecodeError:
        continue
    u = t
    for rx, rep in rules:
        u = rx.sub(rep, u)
    if u != t:
        open(p, "wb").write(u.encode("utf-8"))
        n += 1
print(n, "files rewritten")
~~~

The script also touched the brief's own description of the rules (one literal in prose); that edit was reverted, so the brief stands as written.

## Result

291 files rewritten; the test found no residue. By hand: \`.claude/agents/pm.md\` line 8 (\`(\`../byoo\`)\` became \`(this repository)\`) and its Units paragraph; \`work-packages/README.md\` Tracking; \`work-packages/MISSION-decisions.md\` line 37. A \`..\` path in a record reads against the checkout's root; a worktree sits one folder deeper, so \`scripts/check-refs.sh\` finds \`../byoo-refs/<name>\` from the checkout, not from a worktree.

A relative column-3 path in `scripts/check-refs.sh` reads against the shared checkout's root (`git rev-parse --git-common-dir`, then `..`), so it resolves the same from the checkout and from a linked worktree; the inside-the-repository check holds against the running tree and the shared root. Test: a linked worktree of a temporary repository with a relative row, red before and green after.
