import os
import sqlite3
import tempfile

d = tempfile.mkdtemp()
db = os.path.join(d, "h.db")
w = sqlite3.connect(db, isolation_level=None)
w.execute("pragma journal_mode=wal")
w.execute("pragma user_version=1")
w.execute("create table held(key text primary key, value text, ver integer)")
w.executemany("insert into held values(?,?,0)", [("sigma:c1", "open"), ("n", "5")])
r = sqlite3.connect(db, isolation_level=None)
print("user_version", r.execute("pragma user_version").fetchone()[0])
r.execute("begin")  # read transaction: snapshot
a = r.execute("select value from held where key='sigma:c1'").fetchone()[0]
w.execute("update held set value='closed', ver=ver+1 where key='sigma:c1'")
w.execute("update held set value='6', ver=ver+1 where key='n'")
b = r.execute("select value from held where key='n'").fetchone()[0]
print(
    "one read txn, writer committed between the two selects: sigma", a, "n", b, "(both pre-commit)"
)
r.execute("commit")
print(
    "batched IN read after:",
    r.execute(
        "select key,value,ver from held where key in ('sigma:c1','n') order by key"
    ).fetchall(),
)
