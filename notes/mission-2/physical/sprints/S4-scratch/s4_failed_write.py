"""S4: a failed write on a held descriptor glues the next line onto a fragment; a SQLite insert does not."""

import json
import os
import resource
import signal
import sqlite3
import tempfile
from pathlib import Path

signal.signal(signal.SIGXFSZ, signal.SIG_IGN)  # report EFBIG as an error, not a signal
d = tempfile.mkdtemp()
p = os.path.join(d, "a.jsonl")
fd = os.open(p, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
line = lambda i: (json.dumps({"id": i, "pad": "x" * 30}) + "\n").encode()
os.write(fd, line(1))
size = os.path.getsize(p)
resource.setrlimit(resource.RLIMIT_FSIZE, (size + 20, resource.RLIM_INFINITY))
try:
    n = os.write(fd, line(2))
    print("write 2 returned", n, "of", len(line(2)), "(short write: a fragment landed)")
except OSError as e:
    print("write 2 raised", type(e).__name__)
resource.setrlimit(resource.RLIMIT_FSIZE, (resource.RLIM_INFINITY, resource.RLIM_INFINITY))


def lines_of(path):
    good = bad = 0
    for raw in Path(path).read_bytes().splitlines():
        try:
            json.loads(raw)
            good += 1
        except ValueError:
            bad += 1
    return good, bad


# without the rule: the held descriptor appends on and glues line 3 onto the fragment
fd2 = os.dup(fd)
os.write(fd2, line(3))
print("held descriptor kept after the failure: (good, unparseable) =", lines_of(p))
os.truncate(p, size)  # restore the state just after the failure
os.lseek(fd, 0, os.SEEK_END)
os.write(fd, line(2)[:20])  # the fragment again
os.close(fd)
os.close(fd2)
# the rule: on any OSError close and evict; the next append reopens, repairs the tail, then writes
data = Path(p).read_bytes()
if not data.endswith(b"\n"):
    os.truncate(p, data.rfind(b"\n") + 1)
fd = os.open(p, os.O_WRONLY | os.O_APPEND)
os.write(fd, line(3))
os.close(fd)
print("evict, reopen, repair, then append: (good, unparseable) =", lines_of(p))
# SQLite: the insert is whole or absent, so no fragment can exist
c = sqlite3.connect(os.path.join(d, "a.db"), isolation_level=None)
c.execute("create table log(seq integer primary key, body text)")
try:
    c.execute("insert into log(body) values(?)", ("caf\udce9",))  # lone surrogate: not encodable
except UnicodeEncodeError as e:
    print("lone surrogate refused before any write:", type(e).__name__)
print("rows after the refused insert:", c.execute("select count(*) from log").fetchone()[0])
