"""S5: the version tokens a resolution read are kept by the store; an out-of-step writer makes the advance refuse."""

import os
import sqlite3
import tempfile

d = tempfile.mkdtemp()
db = os.path.join(d, "h.db")
w = sqlite3.connect(db, isolation_level=None)
w.execute("pragma journal_mode=wal")
w.execute("create table held(key text primary key, value text not null, ver integer not null)")
w.executemany("insert into held values(?,?,0)", [("sigma:c1", "open"), ("y", "[]"), ("n", "5")])


class Held:
    """One resolution: read keys once (the store keeps key -> ver), then commit the changes against those versions."""

    def __init__(self, path):
        self.c = sqlite3.connect(path, isolation_level=None)
        self.seen = {}

    def read(self, keys):
        rows = self.c.execute(
            f"select key,value,ver from held where key in ({','.join('?' * len(keys))})", keys
        ).fetchall()
        self.seen = {k: v for k, _, v in rows}
        return {k: val for k, val, _ in rows}

    def commit(self, changes):
        self.c.execute("begin immediate")
        for k, val in changes.items():
            if k in self.seen:
                ok = self.c.execute(
                    "update held set value=?,ver=ver+1 where key=? and ver=?",
                    (val, k, self.seen[k]),
                ).rowcount
            else:
                ok = self.c.execute("insert or ignore into held values(?,?,0)", (k, val)).rowcount
            if not ok:
                self.c.execute("rollback")
                return f"refused: {k} stale"
        self.c.execute("commit")
        return "committed"


h = Held(db)
print("read", h.read(["sigma:c1", "y", "n"]), "tokens", h.seen)
print("no interference:", h.commit({"n": "6", "sigma:c1": "closed"}))
h.read(["sigma:c1", "y", "n"])
w.execute("update held set value='9',ver=ver+1 where key='n'")  # an out-of-step writer
print("out-of-step writer in between:", h.commit({"n": "7", "sigma:c1": "open"}))
print("state after the refusal:", w.execute("select key,value from held order by key").fetchall())
