import json
import os
import signal
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time

d = tempfile.mkdtemp()
med = lambda xs: round(statistics.median(xs) * 1e6)
state = {"sigma": {"c1": "open"}, "y": {"c1": {"v": 1}}, "n": 0}
# A. JSON snapshot: temp + fsync + os.replace
p = os.path.join(d, "held.json")
t = []
for i in range(300):
    state["n"] = i
    s = time.perf_counter()
    tmp = p + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    os.write(fd, json.dumps(state).encode())
    os.fsync(fd)
    os.close(fd)
    os.replace(tmp, p)
    t.append(time.perf_counter() - s)
print("json snapshot replace+fsync median us", med(t))
# B. SQLite held_state with version column, conditional write, 0600 perms
db = os.path.join(d, "held.db")
c = sqlite3.connect(db, isolation_level=None)
c.execute("pragma journal_mode=wal")
c.execute(
    "create table held(case_id text primary key, sigma text, y text, n integer, ver integer not null default 0)"
)
c.execute("insert into held values('c1','open','{}',0,0)")
t = []
for i in range(1000):
    s = time.perf_counter()
    r = c.execute(
        "update held set n=?, ver=ver+1 where case_id='c1' and ver=?", (i + 1, i)
    ).rowcount
    t.append(time.perf_counter() - s)
    assert r == 1
print(
    "sqlite conditional update median us",
    med(t),
    "stale rowcount",
    c.execute("update held set n=9, ver=ver+1 where case_id='c1' and ver=0").rowcount,
)
print("mode", c.execute("pragma journal_mode").fetchone(), "perm", oct(os.stat(db).st_mode & 0o777))
# C. kill -9 mid-transaction leaves committed state only
code = f"""
import sqlite3,time
c=sqlite3.connect({db!r},isolation_level=None); c.execute('begin immediate')
c.execute("update held set n=-1 where case_id='c1'"); print('inside',flush=True); time.sleep(30)
"""
q = subprocess.Popen([sys.executable, "-c", code], stdout=subprocess.PIPE)
q.stdout.readline()
os.kill(q.pid, signal.SIGKILL)
q.wait()
print(
    "after kill -9 mid-txn (an uncommitted transaction rolled back; says nothing of commit durability): n =",
    c.execute("select n from held").fetchone()[0],
    "(not -1)",
)
# D. two writers: second gets locked, not corruption
a = sqlite3.connect(db, isolation_level=None, timeout=0.2)
b = sqlite3.connect(db, isolation_level=None, timeout=0.2)
a.execute("begin immediate")
try:
    b.execute("begin immediate")
except sqlite3.OperationalError as e:
    print("second writer:", e)
a.execute("rollback")
# E. data_version
print("data_version", a.execute("pragma data_version").fetchone()[0])
b.execute("update held set n=n+1")
print("after other commit", a.execute("pragma data_version").fetchone()[0])
# F. tickets table: unguessable, bound to case+actor
import secrets

c.execute("create table jobs(ticket text primary key, case_id text, actor text, state text)")
tk = secrets.token_urlsafe(16)
c.execute("insert into jobs values(?,?,?,?)", (tk, "c1", "alice", "running"))
get = lambda tk_, case, actor: c.execute(
    "select state from jobs where ticket=? and case_id is ? and actor is ?", (tk_, case, actor)
).fetchone()
print(
    "right case+actor:",
    get(tk, "c1", "alice"),
    "| other case:",
    get(tk, "c2", "alice"),
    "| other actor:",
    get(tk, "c1", "bob"),
    "| guessed:",
    get("job-0", "c1", "alice"),
)
