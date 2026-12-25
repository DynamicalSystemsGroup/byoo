"""WP5c U0 (R-7, R-8, R-10): capture SCAT's findings, by status, on the unchanged check code. The golden for U4 to U6.

Runs in SCAT's environment (it imports `scat_tools`). One command writes (or, with --check, compares) the goldens:

    uv run --frozen --package scat-tools python tests/coupling/capture_findings.py            # write
    uv run --frozen --package scat-tools python tests/coupling/capture_findings.py --check    # compare, exit 1 on a difference

Input: the corpus of WP5b's differential test (`tests/domain/data/scat_corpus.json.gz`: every call of the checks
that SCAT's suite makes, with the vault as its files stood). Output, in `tests/coupling/golden/`:

- `recorded.json.gz`: each recorded call replayed exactly as recorded (pages, scope, focus, page judged as done);
  the findings of each call. This holds the as-done judgement (R-8) at the statuses the suite itself wrote.
- `status-<s>.json.gz` for s in stub, draft, done, invalid: for every distinct vault of the corpus, every page that
  carries a `status:` line in its front matter has that value replaced by s, and the whole vault is checked.
  `invalid` is the word `bogus` (the by-status gate: a missing or invalid status is not judged). Pages with no
  `status:` line are left as they are (they stand for the missing status).
- `manifest.json`: the sha-256 of the corpus and of each golden, the counts, and which rule ids and which fix texts
  occur at which status (the F10 coverage of R-10).

A finding is everything SCAT reports: rule id, severity (the tier), file, line, column, field, where, what,
repeat, the fix (as data) and the rendered text, so the message and fix are compared byte for byte. The output is
deterministic: strings are tabled in first-seen order, JSON keys are sorted, gzip carries no timestamp.
"""

import gzip
import hashlib
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from scat_tools.checks import run as checks_run
from scat_tools.vault import read_vault

if __name__ == "__main__":  # run as a program: pytest's `pythonpath` does not reach it
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "support"))

from pool_support import map_in_workers

ROOT = Path(__file__).resolve().parents[2]
CORPUS = ROOT / "tests/domain/data/scat_corpus.json.gz"
GOLDEN = ROOT / "tests/coupling/golden"
STATUSES = {"stub": "stub", "draft": "draft", "done": "done", "invalid": "bogus"}
FIELDS = (
    "rule",
    "severity",
    "file",
    "line",
    "column",
    "field",
    "where",
    "what",
    "repeat",
    "fix",
    "text",
)
STATUS_LINE = re.compile(r"^status:.*$", re.MULTILINE)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def vault_key(call) -> str:
    return hashlib.sha1(json.dumps(call["files"], sort_keys=True).encode()).hexdigest()


def write_vault(root: Path, files: dict, blobs: dict, status: str | None) -> None:
    for rel, h in files.items():
        text = blobs[h]
        if status is not None and rel.endswith(".md") and text.startswith("---"):
            end = text.find("\n---", 3)
            head = text[: max(0, end)]
            if end > 0 and STATUS_LINE.search(head):
                text = STATUS_LINE.sub(f"status: {status}", head, count=1) + text[end:]
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode("utf-8", "surrogateescape"))


def findings(report) -> list[list]:
    out = []
    for p in report.problems:
        d = p.to_dict()
        d["fix"] = json.dumps(d["fix"], sort_keys=True, ensure_ascii=False)
        out.append([d[k] for k in FIELDS])
    return out


_STATE: dict = {}


def _status_job(vkey: str) -> dict:
    files, blobs = _STATE["vaults"][vkey], _STATE["blobs"]
    got = {}
    with tempfile.TemporaryDirectory(prefix="capture-") as tmp:
        for name, value in STATUSES.items():
            root = Path(tmp) / name
            write_vault(root, files, blobs, value)
            vault = read_vault(root)
            got[name] = findings(checks_run.check_vault(vault))
    return got


def _recorded_job(vkey_calls: tuple) -> list:
    vkey, calls = vkey_calls
    files, blobs = _STATE["vaults"][vkey], _STATE["blobs"]
    out = []
    with tempfile.TemporaryDirectory(prefix="capture-") as tmp:
        root = Path(tmp) / "v"
        write_vault(root, files, blobs, None)
        vault = read_vault(root)
        by_path = {p.path: p for p in vault.pages}
        for n, call in calls:
            pages = [by_path[p] for p in call["pages"]]
            focus = by_path[call["focus"]] if call["focus"] else None
            as_done = by_path[call["as_done"]] if call["as_done"] else None
            rep = checks_run._run(vault, pages, call["whole"], focus, as_done, call["vault_rules"])
            out.append((n, findings(rep)))
    return out


def dump(name: str, header: dict, rows: list) -> bytes:
    """Strings are tabled in first-seen order; a finding is a list of indexes (numbers stay numbers)."""
    table: dict[str, int] = {}

    def enc(v):
        if isinstance(v, str):
            return table.setdefault(v, len(table))
        return v

    body = [[[enc(x) if isinstance(x, str) else x for x in f] for f in r] for r in rows]
    doc = {"name": name, **header, "fields": list(FIELDS), "strings": list(table), "rows": body}
    raw = json.dumps(doc, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode="wb", mtime=0, compresslevel=9) as z:
        z.write(raw)
    return buf.getvalue()


def worker_cap() -> int:
    """The cap on test worker processes: BYOO_TEST_WORKERS, a positive integer; default 4, at most 64."""
    text = os.environ.get("BYOO_TEST_WORKERS", "")
    try:
        n = int(text)
    except (
        ValueError
    ):  # not an integer, or digits beyond int()'s length limit: a huge number clamps
        text = text.strip()
        return 64 if text.isascii() and text.isdigit() and text.strip("0") else 4
    return min(n, 64) if n > 0 else 4


def capture() -> dict[str, bytes]:
    raw = CORPUS.read_bytes()
    corpus = json.loads(gzip.decompress(raw))
    blobs, calls = corpus["blobs"], corpus["calls"]
    vaults, order = {}, []
    for call in calls:
        k = vault_key(call)
        if k not in vaults:
            vaults[k] = call["files"]
            order.append(k)
    _STATE.update(vaults=vaults, blobs=blobs)
    per_vault: dict[str, list] = {k: [] for k in order}
    for n, call in enumerate(calls):
        per_vault[vault_key(call)].append((n, call))
    jobs = [(k, per_vault[k]) for k in order]
    parts = map_in_workers(_recorded_job, jobs, workers=worker_cap(), recycle=1, chunksize=4)
    recorded = dict(x for part in parts for x in part)
    status = map_in_workers(_status_job, order, workers=worker_cap(), recycle=1, chunksize=4)
    files: dict[str, bytes] = {}
    header = {"corpus_sha256": sha(raw), "calls": len(calls), "vaults": len(order)}
    files["recorded.json.gz"] = dump("recorded", header, [recorded[n] for n in range(len(calls))])
    for s in STATUSES:
        files[f"status-{s}.json.gz"] = dump(
            f"status-{s}", {**header, "calls": None}, [got[s] for got in status]
        )
    cover: dict[str, dict] = {}
    for fname, data in files.items():
        doc = json.loads(gzip.decompress(data))
        strings, label = doc["strings"], fname.split(".")[0]
        rules, fixes = {}, {}
        for row in doc["rows"]:
            for f in row:
                rules[strings[f[0]]] = rules.get(strings[f[0]], 0) + 1
                fixes.setdefault(strings[f[0]], set()).add(strings[f[9]])
        cover[label] = {
            "findings": sum(rules.values()),
            "by_rule": dict(sorted(rules.items())),
            "distinct_fix_texts_by_rule": {r: len(v) for r, v in sorted(fixes.items())},
        }
    manifest = {
        "command": "uv run --frozen --package scat-tools python tests/coupling/capture_findings.py",
        "corpus": "tests/domain/data/scat_corpus.json.gz",
        "corpus_sha256": sha(raw),
        "calls": len(calls),
        "vaults": len(order),
        "statuses": STATUSES,
        "files": {k: sha(v) for k, v in sorted(files.items())},
        "coverage": cover,
    }
    files["manifest.json"] = (json.dumps(manifest, indent=1, sort_keys=True) + "\n").encode()
    return files


def main(argv: list[str]) -> int:
    check = "--check" in argv
    files = capture()
    GOLDEN.mkdir(parents=True, exist_ok=True)
    bad = []
    for name, data in sorted(files.items()):
        path = GOLDEN / name
        if check:
            if not path.is_file() or path.read_bytes() != data:
                bad.append(name)
        else:
            path.write_bytes(data)
        print(f"{'checked' if check else 'wrote'} {name} {len(data)} bytes {sha(data)[:12]}")
    for name in bad:
        print(f"DIFFERS {name}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
