"""S4: ISO strings mis-sort across a DST fall-back; NFC and NFD differ; NULL case; ticket prefixes."""

import secrets
import sqlite3
import unicodedata
from datetime import UTC, datetime

a, b = "2026-11-01T01:30:00-04:00", "2026-11-01T01:10:00-05:00"  # b happens an hour after a
print(
    "string order says a first:",
    min([b, a]) == a,
    "| instant order says a first:",
    datetime.fromisoformat(a) < datetime.fromisoformat(b),
)
norm = lambda t: datetime.fromisoformat(t).astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
print("normalised UTC keys sort by instant:", min([norm(b), norm(a)]) == norm(a))
nfc, nfd = unicodedata.normalize("NFC", "caf\u00e9"), unicodedata.normalize("NFD", "caf\u00e9")
print("NFC equals NFD as strings:", nfc == nfd, "(distinct cases; byoo does not normalise)")
c = sqlite3.connect(":memory:")
c.execute("create table log(case_id text, n integer)")
c.executemany("insert into log values(?,?)", [(None, 1), ("c1", 2)])
print(
    "NULL case via IS ?:",
    c.execute("select n from log where case_id is ?", (None,)).fetchall(),
    "| case c1:",
    c.execute("select n from log where case_id is ?", ("c1",)).fetchall(),
)
starts = sum(secrets.token_urlsafe(16).startswith("-") for _ in range(20000))
print("tickets starting with '-' in 20000:", starts, "(a CLI must pass them after `--`)")
print("directory-name length for the old layout: case= + 57 =", len("case=") + 57)
