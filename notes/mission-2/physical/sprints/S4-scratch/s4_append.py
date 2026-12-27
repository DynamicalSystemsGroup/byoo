import fcntl
import json
import os
import secrets
import sqlite3
import statistics
import tempfile
import time

d = tempfile.mkdtemp()
N = 5000
ev = lambda i: {
    "id": f"z-{i:016x}",
    "case": "c1",
    "n": i,
    "time": "2026-12-27T10:00:00-05:00",
    "payload": {"x": i},
}


def med(xs):
    return statistics.median(xs) * 1e6


# 1. JSONL: open/append/close per event, one write per line
p = os.path.join(d, "a.jsonl")
t = []
for i in range(N):
    s = time.perf_counter()
    fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    os.write(fd, (json.dumps(ev(i), separators=(",", ":")) + "\n").encode())
    os.close(fd)
    t.append(time.perf_counter() - s)
print("jsonl no fsync   median us", round(med(t)))
p2 = os.path.join(d, "b.jsonl")
t = []
for i in range(500):
    s = time.perf_counter()
    fd = os.open(p2, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    os.write(fd, (json.dumps(ev(i)) + "\n").encode())
    os.fsync(fd)
    os.close(fd)
    t.append(time.perf_counter() - s)
print("jsonl fsync      median us", round(med(t)))
p3 = os.path.join(d, "c.jsonl")
t = []
for i in range(500):
    s = time.perf_counter()
    fd = os.open(p3, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    os.write(fd, (json.dumps(ev(i)) + "\n").encode())
    fcntl.fcntl(fd, 51)  # F_FULLFSYNC on macOS (macOS only)
    os.close(fd)
    t.append(time.perf_counter() - s)
print("jsonl F_FULLFSYNC median us", round(med(t)))
# 2. SQLite append table
for sync in ("NORMAL", "FULL"):
    c = sqlite3.connect(os.path.join(d, f"s{sync}.db"), isolation_level=None)
    c.execute("pragma journal_mode=wal")
    c.execute(f"pragma synchronous={sync}")
    c.execute(
        "create table log(seq integer primary key autoincrement, case_id text, ts text, id text unique, body text)"
    )
    c.execute("create index ix on log(case_id, ts)")
    t = []
    for i in range(1000 if sync == "FULL" else N):
        e = ev(i)
        s = time.perf_counter()
        c.execute(
            "insert into log(case_id,ts,id,body) values(?,?,?,?)",
            (e["case"], e["time"], e["id"], json.dumps(e)),
        )
        t.append(time.perf_counter() - s)
    print("sqlite WAL sync", sync, "median us", round(med(t)))
# 3. multi-process concurrent O_APPEND, 4 procs x 2000 lines of ~1 KB each: lines intact?
p4 = os.path.join(d, "m.jsonl")
code = """
import os,sys,json
fd=os.open(sys.argv[1],os.O_WRONLY|os.O_APPEND|os.O_CREAT,0o600)
for i in range(2000): os.write(fd,(json.dumps({"w":sys.argv[2],"i":i,"pad":"x"*1000})+"\\n").encode())
"""
import subprocess
import sys

ps = [subprocess.Popen([sys.executable, "-c", code, p4, str(k)]) for k in range(4)]
[q.wait() for q in ps]
bad = 0
n = 0
with open(p4, "rb") as fh:
    for line in fh:
        n += 1
        try:
            json.loads(line)
        except ValueError:
            bad += 1
print("4 procs x 2000 x ~1KB O_APPEND: lines", n, "torn", bad)
# 4. torn tail: crash mid-line; recovery by truncating to last newline
p5 = os.path.join(d, "t.jsonl")
with open(p5, "wb") as fh:
    fh.write(b'{"a":1}\n{"a":2}\n{"a":3')
with open(p5, "rb") as fh:
    data = fh.read()
cut = data.rfind(b"\n") + 1
print("torn tail bytes", len(data) - cut, "-> truncate to", cut)
os.truncate(p5, cut)
with open(p5) as fh:
    print("after:", fh.read().splitlines())
# 5. tail read for last line (flat state)
with open(p, "rb") as f:
    f.seek(-4096, 2)
    last = f.read().splitlines()[-1]
print("last line via 4 KiB tail:", json.loads(last)["n"])
# 6. unguessable tickets
print("token_urlsafe(16):", secrets.token_urlsafe(16), len(secrets.token_urlsafe(16)))
