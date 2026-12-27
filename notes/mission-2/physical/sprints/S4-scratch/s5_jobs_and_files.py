"""S5: first creation, permissions, busy_timeout, data_version after own writes, ticket expiry and purge."""

import os
import secrets
import sqlite3
import stat
import tempfile
import time

d = tempfile.mkdtemp()
db = os.path.join(d, "held.db")
# 1. owner-only: pre-create the main file 0600; -wal and -shm follow it
os.close(os.open(db, os.O_WRONLY | os.O_CREAT, 0o600))
c = sqlite3.connect(db, isolation_level=None, timeout=0.2)
c.execute("pragma journal_mode=wal")
c.execute("pragma synchronous=FULL")
c.execute("create table held(key text primary key, value text not null, ver integer not null)")
c.execute("insert into held values('n','0',0)")
c.execute("update held set value='1',ver=ver+1 where key='n'")
print(
    {
        f: oct(stat.S_IMODE(os.stat(db + s).st_mode))
        for f, s in (("main", ""), ("wal", "-wal"), ("shm", "-shm"))
    }
)
print("synchronous", c.execute("pragma synchronous").fetchone()[0], "(2 = FULL)")
# 2. first creation: UPDATE ... WHERE ver on a missing key gives rowcount 0; insert-if-absent decides the race
print(
    "update missing key rowcount",
    c.execute("update held set value='x',ver=ver+1 where key='sigma:c1' and ver=0").rowcount,
)
ins = lambda cn: cn.execute("insert or ignore into held values('sigma:c1','open',0)").rowcount
b = sqlite3.connect(db, isolation_level=None, timeout=0.2)
print(
    "first insert", ins(c), "| second creator's insert", ins(b), "(0: lost the race, must reread)"
)
# 3. data_version: own commits do not move it; refresh the cached value after a write
v0 = c.execute("pragma data_version").fetchone()[0]
c.execute("update held set value='2',ver=ver+1 where key='n'")
v1 = c.execute("pragma data_version").fetchone()[0]
b.execute("update held set value='3',ver=ver+1 where key='n'")
v2 = c.execute("pragma data_version").fetchone()[0]
print("data_version own commit", v0, "->", v1, "| other connection's commit ->", v2)
# 4. a locked database is a distinct error to map to cannot-be-determined
c.execute("begin immediate")
try:
    b.execute("begin immediate")
except sqlite3.OperationalError as e:
    print("error:", type(e).__name__, e)
c.execute("rollback")
# 5. tickets: expiry in the lookup, a case-less job, a guard for a non-string ticket, purge keeps the table flat
c.execute(
    "create table jobs(ticket text primary key, case_id text, actor text, handle text, expires real not null)"
)
now = time.time()


def mk(exp, case="c1"):
    t = secrets.token_urlsafe(16)
    c.execute("insert into jobs values(?,?,?,?,?)", (t, case, None, "h", exp))
    return t


def get(t, case="c1", actor="alice"):
    if not isinstance(t, str):  # the guard of Jobs.ask: no query for a non-string ticket
        return None
    return c.execute(
        "select handle from jobs where ticket=? and case_id is ? and (actor is null or actor=?) and expires>?",
        (t, case, actor, now),
    ).fetchone()


live, dead, nocase = mk(now + 60), mk(now - 1), mk(now + 60, None)
print(
    "live",
    get(live),
    "| expired",
    get(dead),
    "| case-less job, asked case-less",
    get(nocase, None),
    "| asked from c1",
    get(nocase),
)
print("non-string tickets answer none:", get(5), get(None), get(["x"]))
print(
    "purge removed",
    c.execute("delete from jobs where expires<=?", (now,)).rowcount,
    "rows; left",
    c.execute("select count(*) from jobs").fetchone()[0],
)
