"""TQ1-U1a: `pool_support` never forks a worker while another thread of the caller runs (ACE, 24 Dec 2026, 17:35).

Python 3.12 warns "This process (pid=...) is multi-threaded, use of fork() may lead to deadlocks in the child"
when a process with live threads forks: a child forked while another thread holds a lock can deadlock, so a pool
that forks replacement workers from its own handler thread is a random hang. The helper must start every worker
from the caller's thread, with no thread of its own running, also when it replaces a worker that retired after
`recycle` tasks.

The map runs in a child interpreter under `-W error::DeprecationWarning`, killed on a time limit. That alone
cannot see this warning: CPython drops an error raised by it (the fork has already happened, so `os.fork()` clears
the error and returns), so a second filter, which takes precedence, shows that one warning (`always`) on stderr,
and the test asserts its text is absent.
"""

import json
import os
import subprocess
import sys

from test_pool_support import PRE, SUPPORT, reap

HANG = 10  # seconds: a child past this hung (the rule for hang tests: a subprocess with timeout=10)
WORKERS = 2
RECYCLE = 1  # a worker retires after one task
REPLACED = 2  # replacements the map must make at the least
ITEMS = RECYCLE * (WORKERS + REPLACED)  # one item a task: WORKERS first workers, then REPLACED more
WARNING = "multi-threaded, use of fork()"  # the text of CPython's warning
SHOWN = "always:This process:DeprecationWarning"  # the filter that shows it (a later -W takes precedence)

BODY = f"""
def fn(i):
    with open(os.path.join(D, "pids"), "a") as f:
        f.write(f"{{os.getpid()}}\\n")
    return os.getpid()
pids = ps.map_in_workers(fn, list(range({ITEMS})), workers={WORKERS}, recycle={RECYCLE})
print(json.dumps({{"pids": len(set(pids)), "threads": threading.active_count()}}))
"""


def text_of(out) -> str:
    return out.decode(errors="replace") if isinstance(out, bytes) else (out or "")


def test_a_map_with_recycling_forks_no_worker_while_threads_run(tmp_path):
    # the child imports the helper from its folder: put it on the child's path, over any path it inherits
    inherited = os.environ.get("PYTHONPATH")
    path = os.pathsep.join([str(SUPPORT), inherited] if inherited else [str(SUPPORT)])
    env = {
        **os.environ,
        "BYOO_TEST_WORKERS": str(WORKERS),
        "T_DIR": str(tmp_path),
        "PYTHONPATH": path,
    }
    command = [sys.executable, "-W", "error::DeprecationWarning", "-W", SHOWN, "-c", PRE + BODY]
    try:
        done = subprocess.run(
            command, check=False, capture_output=True, text=True, timeout=HANG, env=env
        )
        hung, code, stdout, output = False, done.returncode, done.stdout, done.stdout + done.stderr
    except subprocess.TimeoutExpired as late:
        reap(tmp_path)
        stdout = text_of(late.stdout)
        hung, code, output = True, None, stdout + text_of(late.stderr)
    assert not hung, f"the map hung for {HANG} s under -W error::DeprecationWarning:\n{output}"
    assert code == 0, output
    assert WARNING not in output, output
    out = json.loads(stdout.strip().splitlines()[-1])
    assert out["pids"] >= WORKERS + REPLACED, (
        f"{ITEMS} items at {RECYCLE} task a worker: at least {WORKERS + REPLACED} workers, got {out}"
    )
    assert out["threads"] == 1, f"the helper left a thread running: {out}"
