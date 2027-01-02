"""The GitHub and Google Drive hookups on emulated platforms, through the actuator worker (WP36-E3c;
D-2), in E3b's pattern (``reporting.py``): a ``Hooked`` world keeps the hookups' facts on their
platforms, the kit's ``Sensor`` and ``Actuator`` go through the worker, and a replay under (g) never
reads a platform. Phase 3 proof, not the base (R-18 as 02:21 reads it). The platforms are emulated
(N1), each answering the few documented REST calls its hookup uses, each token held to its grant.

- :class:`Repository` (GH-2 (a)): each case's quota is a file, ``quota/<case>``; its token the count of
  commits to it; a write commits on the blob ``sha`` seen at the count the decision read, so a commit
  since that read is refused (409).
- :class:`Folder` (GD-1 (d), GD-2's feed): each case's catch is a new file, a landing return; the fact
  is the latest, its token the count; a write uploads by a pre-generated ID kept per actuation. The
  fields go in public ``properties``: ``appProperties`` are private to the client that set them.
"""

import base64
import dataclasses
import functools
import hashlib
import json
import math
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
import declaration as d
import reporting as r
from logical.declarations import A_Y, Action, EventKind, LogRule, Roles

REPO, GH_READER, GH_WRITER = "fishery-office/season", "github_pat_reading", "github_pat_acting"
GRANTS_GH = {GH_READER: (REPO, "read"), GH_WRITER: (REPO, "write")}
"""Each fine-grained token: the one repository it names and its Contents permission (emulated)."""
FOLDER, GD_READER, GD_WRITER = "F-RETURNS", "ya29.reading", "ya29.acting"
SCOPES_GD = {GD_READER: "drive.readonly", GD_WRITER: "drive.file"}
CARRIED = r.CARRIED


def b64(text):
    return base64.b64encode(text.encode()).decode()


def blob(text):
    """Git's blob ``sha`` of a file's content, as the contents API names it."""
    data = text.encode()
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def refusing(write):
    """A write whose reply has no form raises ``ConnectionError``, as a refusal does, never an error
    that ends the worker's thread unrecorded (the 09:55 rule)."""

    @functools.wraps(write)
    def wrapped(self, key, value):
        try:
            return write(self, key, value)
        except (KeyError, TypeError, IndexError, AttributeError, ValueError) as err:
            raise ConnectionError(f"a reply of no form: {err!r}") from err

    return wrapped


class GitHub:
    """An emulated GitHub: repositories of files, each change a commit; ``seed`` is a person's commit."""

    def __init__(self):
        self.repos = {}

    def seed(self, repo, path, content, message="the custodian's commit"):
        got = self.repos.setdefault(repo, {"files": {}, "commits": []})
        sha = hashlib.sha1(f"{len(got['commits'])}{path}{content}".encode()).hexdigest()
        got["files"][path] = content
        got["commits"].append({"sha": sha, "path": path, "content": content, "message": message})
        return sha

    def client(self, token):
        return GitHubClient(self, token)


@dataclasses.dataclass
class GitHubClient:
    """A client holding one token: ``get`` and ``put`` on REST paths, each reply ``(status, body)``."""

    hub: GitHub
    token: str

    def _repo(self, path, write):
        parts = path.strip("/").split("/")  # repos, owner, name, then contents or commits
        name, (named, grant) = "/".join(parts[1:3]), GRANTS_GH[self.token]
        if name != named or name not in self.hub.repos:
            return None, (404, {"message": "Not Found"})
        if write and grant != "write":
            return None, (403, {"message": "Resource not accessible by personal access token"})
        return (self.hub.repos[name], parts[3], "/".join(parts[4:])), None

    def get(self, path, params):
        got, no = self._repo(path, write=False)
        if no:
            return no
        repo, what, rest = got
        if what == "commits":  # newest first, paged by page and per_page
            found = [c for c in repo["commits"] if c["path"] == params.get("path")][::-1]
            n, page = params.get("per_page", 30), params.get("page", 1)
            return 200, [
                {"sha": c["sha"], "commit": {"message": c["message"]}}
                for c in found[(page - 1) * n : page * n]
            ]
        if (content := repo["files"].get(rest)) is not None:
            return 200, {"type": "file", "sha": blob(content), "content": b64(content)}
        inside = [p for p in repo["files"] if p.startswith(rest + "/")]
        listed = [{"type": "file", "name": p.rsplit("/", 1)[1], "path": p} for p in inside]
        return (200, listed) if listed else (404, {"message": "Not Found"})

    def put(self, path, body):
        got, no = self._repo(path, write=True)
        if no:
            return no
        repo, _, rest = got
        if (now := repo["files"].get(rest)) is not None and body.get("sha") != blob(now):
            return 409, {"message": f"{rest} does not match {body.get('sha')}"}
        content = base64.b64decode(body["content"]).decode()
        sha = self.hub.seed(GRANTS_GH[self.token][0], rest, content, body["message"])
        reply = {"content": {"sha": blob(content)}, "commit": {"sha": sha}}
        return (200 if now is not None else 201), reply


class Repository:
    """byoo's GitHub hookup: a reading side and an acting side, one permission each (P-3, C-B1.9)."""

    facts = frozenset({"quota"})

    def __init__(self, hub, repo=REPO, reader=GH_READER, writer=GH_WRITER):
        self.reading, self.acting = hub.client(reader), hub.client(writer)
        self.repo, self.asking, self.replies, self.shas = repo, None, [], {}

    def _get(self, path, params=None):
        status, body = self.reading.get(f"/repos/{self.repo}/{path}", params or {})
        if status == 404:
            return None
        if status != 200 or body is None:  # a refusal, or a reply of no form
            raise ConnectionError(f"{status} {body!r}")
        return body

    def record(self, key):
        """The quota, its token the commits counted before the content is read (a commit between
        leaves it stale); no file is no record, and a refusal or a reply of no form cannot say."""
        path, count, page, ask, last = f"{key[1]}/{key[0]}", 0, 1, {"per_page": 100}, None
        try:
            while type(got := self._get("commits", ask | {"path": path, "page": page})) is list:
                if got == last or not all(isinstance(c, dict) for c in got):  # or count forever
                    raise ValueError(f"commits page {page} given twice or of no form")
                count, page, last = count + len(got), page + 1, got
                if len(got) < 100:  # the last page
                    break
            if (got := self._get(f"contents/{path}")) is None:
                return None
            value = float(base64.b64decode(got["content"]).decode())
            if not (count and math.isfinite(value)):
                raise ValueError(f"{count} commits, the value {value}")
            self.shas.setdefault(path, {}).setdefault(count, got["sha"])
            return value, count
        except (ConnectionError, ValueError, TypeError, KeyError, AttributeError) as err:
            raise r.CannotSay(f"GitHub's {path}: {err!r}") from err

    def held(self):
        try:
            return tuple((e["name"], "quota") for e in self._get("contents/quota") or ())
        except (ConnectionError, TypeError, KeyError) as err:
            raise r.CannotSay(f"GitHub's quota/: {err!r}") from err

    @refusing
    def write(self, key, value):
        """A commit on the blob ``sha`` seen at the count the decision read, from the actuation's
        ``tokens``, an actuation's never sent without one (it cannot say), and the latest read's for a
        write not through the worker (``spec/``'s base), never byoo's own write's (E3c-G1, (c)): 409
        if the file changed since or no read saw it, done if the newest commit is this actuation's;
        any other refusal raises: no receipt."""
        path = f"{key[1]}/{key[0]}"
        asked = {f: self.asking[f] for f in CARRIED} if self.asking else {}
        message = f"byoo: the {key[1]} of {key[0]}" + (f"\n\n{json.dumps(asked)}" if asked else "")
        body, seen = {"message": message, "content": b64(str(value))}, self.shas.get(path, {})
        told = {(c, k): t for c, k, t in json.loads((self.asking or {}).get("tokens") or "[]")}
        if asked and told.get(key) is None:  # no fallback to the latest read's (the ACE's call)
            raise r.CannotSay(f"no decision token for {path}: not sent")
        sha = seen.get(told.get(key, max(seen, default=None)))
        status, reply = self.acting.put(f"/repos/{self.repo}/contents/{path}", body | {"sha": sha})
        if status == 409 and asked:  # a resend: done once if this actuation's commit is the newest
            last = self.acting.get(f"/repos/{self.repo}/commits", {"path": path, "per_page": 1})[1]
            if type(last) is list and last and last[0]["commit"]["message"] == message:
                return
        if status not in (200, 201):
            raise ConnectionError(f"{status} {reply}")
        self.shas.pop(path, None)
        self.replies.append((reply["commit"]["sha"], reply["content"]["sha"]))


class Drive:
    """An emulated Google Drive: files with properties and media, and the changes feed."""

    size = 100  # changes a page

    def __init__(self):
        self.files, self.changes, self.generated = {}, [], set()

    def create(self, meta, media, app=None):
        f = {**meta, "media": media, "app": app}
        self.files[f["id"]] = f
        shown = {k: f[k] for k in ("id", "name", "parents", "properties")}
        self.changes.append({"fileId": f["id"], "removed": False, "file": shown})
        return shown

    def seed(self, name, media, properties, parent=FOLDER):
        meta = {"id": f"seed-{len(self.files)}", "name": name, "parents": [parent]}
        return self.create(meta | {"properties": properties}, media)

    def client(self, token):
        return DriveClient(self, token)


@dataclasses.dataclass
class DriveClient:
    """A client holding one OAuth token: ``get`` and ``post`` on REST paths, ``(status, body)``."""

    drive: Drive
    token: str

    def _sees(self, f):  # drive.file reaches only the files this client created
        return SCOPES_GD[self.token] == "drive.readonly" or f["app"] == self.token

    def get(self, path, params):
        changes = self.drive.changes
        if path == "/drive/v3/changes/startPageToken":
            return 200, {"startPageToken": str(len(changes) + 1)}
        if path == "/drive/v3/changes":
            start, n = int(params["pageToken"]), self.drive.size
            got = changes[start - 1 : start - 1 + n]
            page = [c for c in got if self._sees(self.drive.files[c["fileId"]])]
            if start + n <= len(changes):
                return 200, {"changes": page, "nextPageToken": str(start + n)}
            return 200, {"changes": page, "newStartPageToken": str(len(changes) + 1)}
        if path == "/drive/v3/files/generateIds":
            ids = [f"gen-{len(self.drive.generated) + k}" for k in range(params.get("count", 10))]
            self.drive.generated |= set(ids)
            return 200, {"kind": "drive#generatedIds", "space": "drive", "ids": ids}
        f = self.drive.files.get(path.rsplit("/", 1)[1])
        if f is None or not self._sees(f):
            return 404, {"error": {"message": "File not found"}}
        return 200, f["media"] if params.get("alt") == "media" else {"id": f["id"]}

    def post(self, path, body, params=None):
        if path != "/upload/drive/v3/files" or SCOPES_GD[self.token] != "drive.file":
            return 403, {"error": {"message": "Request had insufficient authentication scopes."}}
        meta = body["metadata"]
        if meta["id"] in self.drive.files:
            return 409, {"error": {"message": "A file already exists with the provided ID."}}
        if any(len(f"{k}{v}".encode()) > 124 for k, v in meta.get("properties", {}).items()):
            return 400, {"error": {"message": "A property's key and value exceed 124 bytes."}}
        if meta["id"] not in self.drive.generated:
            return 400, {"error": {"message": "The provided file ID is not usable."}}
        return 200, self.drive.create(meta, body["media"], app=self.token)


class Folder:
    """byoo's Drive hookup: a reading side on the changes feed and an acting side that only creates."""

    facts = frozenset({"catch"})

    def __init__(self, drive, folder=FOLDER, reader=GD_READER, writer=GD_WRITER):
        self.reading, self.acting, self.folder = drive.client(reader), drive.client(writer), folder
        start = self._ok(self.reading.get("/drive/v3/changes/startPageToken", {}))
        self.page = start["startPageToken"]
        self.index, self.ids, self.asking, self.replies = {}, {}, None, []

    @staticmethod
    def _ok(got):
        if got[0] != 200:
            raise ConnectionError(f"{got[0]} {got[1]}")
        return got[1]

    def caught_up(self):
        """The changes since the saved page token, each return indexed by its case and fact; the
        page token saved, pages followed by ``nextPageToken`` to the one naming a start token."""
        token, seen = self.page, set()
        while token:
            if token in seen:  # a page token given twice would read forever
                raise ConnectionError(f"the page token {token!r} given twice")
            seen.add(token)
            page = self._ok(self.reading.get("/drive/v3/changes", {"pageToken": token}))
            for c in page["changes"]:
                f = c.get("file") or {}
                p, at = f.get("properties") or {}, f.get("parents")
                named = all(type(p.get(k)) is str for k in ("case", "fact"))
                if named and type(at) is list and self.folder in at and not c.get("removed"):
                    got = self.index.setdefault((p["case"], p["fact"]), [])
                    got += [] if c["fileId"] in got else [c["fileId"]]
            token = page.get("nextPageToken")  # else the last page, naming a start token
            step = token or page["newStartPageToken"]
            if type(step) is not str or not step:  # a token of no form would end the feed
                raise ConnectionError(f"a page token of no form: {step!r}")
            self.page = self.page if token else step

    def record(self, key):
        try:  # no return is no record; a refusal or a reply of no form cannot say (C-B1.10)
            if (got := self._record(key)) is None or math.isfinite(got[0]):
                return got
            raise ValueError(f"the catch {got[0]}")
        except (ConnectionError, ValueError, TypeError, KeyError, AttributeError) as err:
            raise r.CannotSay(f"Drive's {key}: {err!r}") from err

    def _record(self, key):
        self.caught_up()
        if not (ids := self.index.get(key)):
            return None
        media = self._ok(self.reading.get(f"/drive/v3/files/{ids[-1]}", {"alt": "media"}))
        return float(media if type(media) is str else "no text"), len(ids)

    def held(self):
        try:
            self.caught_up()
        except (ConnectionError, TypeError, KeyError, AttributeError) as err:
            raise r.CannotSay(f"Drive's changes: {err!r}") from err
        return tuple(self.index)

    @refusing
    def write(self, key, value):
        """A new file by a pre-generated ID, one per actuation, named by case, player and key (a bare
        key repeats across players, ``spec/``'s ``key_of``): a repeat's 409, confirmed by a get, is the
        earlier upload done; any other refusal raises: no receipt."""
        asked = {f: self.asking[f] for f in CARRIED} if self.asking else {}
        same = (key[0], asked.get("player"), asked.get("key"))
        if (fid := self.ids.get(same)) is None:
            params = {"count": 1, "space": "drive", "type": "files"}
            fid = self._ok(self.acting.get("/drive/v3/files/generateIds", params))["ids"][0]
            self.ids |= {same: fid} if asked else {}
        props = {"case": key[0], "fact": key[1], **asked}
        meta = {"id": fid, "name": f"{key[1]}-{key[0]}", "parents": [self.folder]}
        meta["properties"] = props
        status, reply = self.acting.post(
            "/upload/drive/v3/files", {"metadata": meta, "media": str(value)}
        )
        if status == 409 and self.acting.get(f"/drive/v3/files/{fid}", {})[0] == 200:
            return
        self.replies.append(self._ok((status, reply))["id"])


class Hookups:
    """Several hookups as one, each fact routed to the hookup that holds it; ``asking`` set on each."""

    def __init__(self, github, drive):
        self.github, self.drive, self.each = github, drive, (github, drive)
        self.of = {f: x for x in self.each for f in x.facts}
        self.facts = frozenset(self.of)

    def record(self, key):
        return self.of[key[1]].record(key)

    def write(self, key, value):
        return self.of[key[1]].write(key, value)

    def held(self):
        return tuple(k for x in self.each for k in x.held())

    @property
    def asking(self):
        return self.github.asking

    @asking.setter
    def asking(self, fields):
        for x in self.each:
            x.asking = fields


GAUGES = {
    **{n: g for n, g in d.GAUGES.items() if n != "tally"},
    "returns": ({"catch": "catch"}, "changes.list"),
    "quotas": ({"quota": "quota"}, "repository contents"),
}
"""E1a's gauges, the tally split in two: the catch from Drive's returns, the quota from GitHub."""


def with_quota(decl):
    """E1a's declaration with ``set_quota``, the warden's at *open*, and the quota in *open*'s scope."""
    act = Action(
        "set_quota",
        frozenset({"quota"}),
        ("open",),
        lambda p: {"quota": p["quota"]},
        valid=lambda p: type(q := p.get("quota")) in (int, float) and q > 0,
        rule=d.SHOWN,
    )
    return dataclasses.replace(
        decl,
        actions=(*decl.actions, act),
        scope={**decl.scope, "open": decl.scope["open"] | {"quota"}},
        roles=Roles(decl.roles.mu, decl.roles.grants | {("warden", "set_quota", "open")}),
    )


class Run(ap.Run):
    """E1b's run with the quota on GitHub and the catch on Drive, each platform seeded as the season
    opens (the custodian's commit, a nil return per case), and the quota's ledger rule."""

    GAUGES = GAUGES
    EVENTS = (*ap.EVENTS, EventKind("quota_set", action="set_quota", fields=("quota", "position")))
    LEDGER = (*ap.LEDGER, LogRule("quota_set", "ledger", ("quota", "position")))

    def __init__(self, rules=None, shaped=None, fills=()):
        self.github, self.drive = GitHub(), Drive()
        self.hookups = Hookups(Repository(self.github), Folder(self.drive))
        for c in d.CASES:
            self.github.seed(REPO, f"quota/{c}", str(d.START[c]["quota"]))
            self.drive.seed(f"catch-{c}", str(d.START[c]["catch"]), {"case": c, "fact": "catch"})
        super().__init__(rules, lambda decl: with_quota(shaped(decl) if shaped else decl), fills)

    def made(self):
        kept = {k: v for k, v in d.RECORDS.items() if k[1] not in self.hookups.facts}
        return r.Hooked(self.hookups, kept, dynamics=ap.regrowth)


GAME = dataclasses.replace(ap.GAME, name="extended fishery, hookups", run=Run)
APPLIED = dataclasses.replace(GAME, run=lambda: Run((d.RULES, d.ENTRIES)))
SEQUENCE = [
    ("open_season", {}),
    ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 4.0}}),
    ("set_quota", {"params": {"quota": 5.0}}),
    ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 2.0}}),
    ("set_quota", {"credential": "tok-skipper-1", "params": {"quota": 50.0}}),
    ("harvest", {"credential": "tok-skipper-1", "params": {"haul": 1.0}}),
    (A_Y, {"credential": "tok-scientist", "case": None}),
]


def proved(steps=SEQUENCE):
    """``reporting.proved`` on this game: ``(base, rows, lines, same, apps, source)``."""
    plan = [t for _, t in ap.actors.calls(APPLIED, steps, ap.CREDENTIAL)]
    source, made = APPLIED.run(), []

    def make():  # the replay's system of record fails any read
        made.append(ap.c8.Worked(APPLIED, ap.c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        w = r.Worker(APPLIED, source, home.rpc)
        thread = threading.Thread(target=w.run, name="actuator-worker", daemon=True)
        thread.start()
        try:
            if not w.ready.wait(30) or w.errors:
                raise RuntimeError(f"the worker did not subscribe: {w.errors}")
            return ap.c8.on_node(w, home.rpc, plan)
        finally:
            w.stopping.set()
            thread.join(10)

    rows, lines, same = ap.c8.rg.c6.replayed(make, play)
    return ap.actors.on_base(GAME, steps, ap.CREDENTIAL), rows, lines, same, made, source


def main():
    base, rows, lines, same, (first, again), source = proved()
    where = ap.c8.compare_worker.differs(base, rows)
    labels = [label[:27] for label, _ in ap.actors.calls(GAME, SEQUENCE, ap.CREDENTIAL)]
    print("sequence hookups, option (g), the application's rule check, GitHub and Drive")
    print(*ap.c8.lines_of(labels, base, rows, set()), sep="\n")
    print(f"\n{len(base)} calls, {len(where)} differ", *lines[1:], sep="\n")
    print(f"  sensor reads: first run {first.reads}, replay {again.reads}")
    print(f"  commits in {REPO}:")
    for c in source.github.repos[REPO]["commits"]:
        print(f"    {c['sha'][:12]} {c['path']} {c['content']!r} {c['message'].splitlines()[-1]}")
    print(f"  returns in {FOLDER}:")
    for f in source.drive.files.values():
        print(f"    {f['id']} {f['name']} {f['media']!r} {json.dumps(f['properties'])}")
    return 0 if not where and same else 1


if __name__ == "__main__":
    sys.exit(main())
