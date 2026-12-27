"""S4: case-safe partition names, collision check, LRU of open descriptors, held-open versus reopen cost."""

import hashlib
import json
import os
import re
import statistics
import tempfile
import time
from collections import OrderedDict

d = tempfile.mkdtemp()
# 1. a case-insensitive volume merges Alpha and alpha unless names are lowercase
os.mkdir(os.path.join(d, "case=Alpha"))
try:
    os.mkdir(os.path.join(d, "case=alpha"))
    print("volume is case-sensitive")
except FileExistsError:
    print("volume is case-insensitive: Alpha and alpha are one directory")


def slug(case: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", case.lower()).strip("-")[:40]
    return f"{s}~{hashlib.sha256(case.encode()).hexdigest()[:16]}"


a, b = slug("Alpha"), slug("alpha")
print(a, b, "distinct:", a != b, "lowercase:", a == a.lower() and b == b.lower())
print("long case name length:", len(slug("x" * 5000)), "(<= 255)")
print("non-ASCII:", slug("caf\u00e9/../etc"))


# 2. LRU of open descriptors, cap 8, 200 cases: reopen on demand
class Lru:
    def __init__(self, cap):
        self.cap, self.fds, self.opens = cap, OrderedDict(), 0

    def fd(self, path):
        if path in self.fds:
            self.fds.move_to_end(path)
            return self.fds[path]
        if len(self.fds) >= self.cap:
            os.close(self.fds.popitem(last=False)[1])
        self.opens += 1
        fd = self.fds[path] = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        return fd


lru = Lru(8)
for r in range(3):
    for c in range(200):
        os.write(lru.fd(os.path.join(d, f"{c}.jsonl")), b'{"k":1}\n')
print(
    "open descriptors never above",
    len(lru.fds),
    "opens",
    lru.opens,
    "(cap 8; 600 appends over 200 files)",
)

# 3. fsync cost: descriptor held open versus open+close each append; directory fsync for a new file
line = (json.dumps({"id": "x", "n": 1}) + "\n").encode()


def timed(fn, n=300):
    t = []
    for _ in range(n):
        s = time.perf_counter()
        fn()
        t.append(time.perf_counter() - s)
    return round(statistics.median(t) * 1e6)


p = os.path.join(d, "held.jsonl")
fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
print("held open, write+fsync   median us", timed(lambda: (os.write(fd, line), os.fsync(fd))))


def reopen():
    f = os.open(p, os.O_WRONLY | os.O_APPEND)
    os.write(f, line)
    os.fsync(f)
    os.close(f)


print("reopen each, write+fsync median us", timed(reopen))
n = [0]


def newfile():
    n[0] += 1
    q = os.path.join(d, f"new{n[0]}.jsonl")
    f = os.open(q, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    os.write(f, line)
    os.fsync(f)
    os.close(f)
    dfd = os.open(d, os.O_RDONLY)
    os.fsync(dfd)
    os.close(dfd)


print("new file + dir fsync     median us", timed(newfile, 100))


# 4. a short write is possible in principle: the loop that handles it
def write_all(fd, data):
    v = memoryview(data)
    while v:
        v = v[os.write(fd, v) :]


write_all(fd, line)
print("write_all ok")
# 5. repair validates the last line parses
q = os.path.join(d, "t.jsonl")
with open(q, "wb") as fh:
    fh.write(b'{"a":1}\n{"a":2}\n{"a":3}')  # complete JSON but no newline
with open(q, "rb") as fh:
    data = fh.read()
cut = data.rfind(b"\n") + 1
tail = data[cut:]
try:
    json.loads(tail)
    print("last line parses but has no newline: keep it, add the newline")
    os.write(os.open(q, os.O_WRONLY | os.O_APPEND), b"\n")
except ValueError:
    os.truncate(q, cut)
with open(q) as fh:
    print(fh.read().splitlines())
