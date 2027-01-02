"""WP36-E3c: the GitHub and Google Drive hookups on emulated platforms, through the actuator worker;
each test names its clause or trade.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, the node started and stopped by its own PID
(WP33's ``compare.started``): the quota sequence through the worker under (g), then a replay of the
stored blocks. The last test needs no node: each hookup's scopes, GitHub's stale ``sha`` and Drive's
repeated upload.
"""

import json

import declaration as d
import hookups as h
import pytest

ap = h.ap
OPEN, HAUL, SET, OVER, SKIPPER, AGAIN, ASSESS = range(7)
TOLD = dict.fromkeys(h.CARRIED, "7") | {"tokens": json.dumps([["bay", "quota", 1]])}


@pytest.fixture(scope="module")
def played():
    base, rows, lines, same, (first, again), source = h.proved()
    return base, rows, lines, same, first, again, source


def names(line):
    return [n for _, ns in line[1] for n in ns]


def test_c_b1_the_github_hookup_commits_the_quota_through_the_worker_and_its_sensor_reads_it(
    played,
):
    """GitHub hookup (N1, the platform emulated; GH-2 (a), GH-1 (a)'s reads): the warden's new quota is
    queued at its reply, the worker commits it through the acting side with the blob ``sha`` read, the
    commit message carrying C-B1.15's fields, and the receipt settles the move a block later; the
    reading side's quota then refuses a haul past it (the under-quota guard), a skipper's quota is
    refused, and a replay reads no sensor (C-B1.4)."""
    base, rows, lines, same, first, again, source = played
    node = [s for _, s, _, _ in rows]
    assert not ap.c8.compare_worker.differs(base, rows)
    reply, settled, at, receipt = rows[SET]
    assert reply[2] == "queued" and settled[:3] == ["admitted", [], "applied"] and at < receipt
    assert names(node[OVER]) == ["under_quota"] and names(node[SKIPPER]) == ["set_quota"]
    repo = source.github.repos[h.REPO]
    commits = [c for c in repo["commits"] if c["path"] == "quota/bay"]
    assert [c["content"] for c in commits] == ["10.0", "5.0"]
    said = json.loads(commits[-1]["message"].split("\n\n", 1)[1])
    assert said["player"] == f"{ap.ISSUER}#warden" and json.loads(said["asked"])["params"] == {
        "quota": 5.0
    }
    assert source.hookups.github.replies == [(commits[-1]["sha"], h.blob("5.0"))]
    assert source.hookups.github.record(("bay", "quota")) == (5.0, 2)
    assert same and again.reads == 0 and first.reads > 0
    assert "results, ledger, app hash: same, same, same" in lines[-1]
    quota_set = [z for z in first.run.ledger if z.env.kind == "quota_set"]
    assert [z.env.actor.subject for z in quota_set] == [f"{ap.ISSUER}#warden"]


def test_c_b1_the_drive_hookup_files_each_catch_through_the_worker_and_its_sensor_reads_it(played):
    """Google Drive hookup (N1, the platform emulated; GD-1 (d), GD-2's changes feed): each admitted
    haul's catch is a new file, uploaded by the worker through the acting side with a pre-generated
    ID, its properties carrying C-B1.15's fields, its receipt settling the move; the reading side
    catches up from its saved page token, so the guard and the assessment read the latest catch."""
    _, rows, _, _, _, _, source = played
    node = [s for _, s, _, _ in rows]
    for k in (HAUL, AGAIN):
        reply, settled, at, receipt = rows[k]
        assert reply[2] == "queued" and settled[2] == "applied" and at < receipt
    assert node[ASSESS][4] == "overcatch=0 depletion=0"
    files = [f for f in source.drive.files.values() if f["properties"].get("case") == "bay"]
    assert [f["media"] for f in files] == ["0.0", "4.0", "5.0"]
    said = files[-1]["properties"]
    assert said["player"] == f"{ap.ISSUER}#skipper-1" and said["arrival"] == said["source"]
    assert source.hookups.drive.replies == [f["id"] for f in files[1:]]
    assert source.hookups.drive.record(("bay", "catch")) == (5.0, 3)


def test_p_3_each_hookup_holds_its_scopes_a_stale_sha_is_refused_and_a_resend_files_nothing():
    """C-B1.9 and P-3: each reading side cannot write, and Drive's acting side reaches only its own files;
    a repository the binding does not name is not found; a commit made since the hookup read the
    file is refused with 409 and nothing is written (C-B1.2 at the platform); an upload repeated
    under one actuation's case, player and key returns 409 and makes no second file (C-B5.26),
    while another player's move of the same bare key files its own; a quota's type is checked
    strictly, so True and text are malformed."""
    hub = h.GitHub()
    hub.seed(h.REPO, "quota/bay", "10.0")
    reading, acting = hub.client(h.GH_READER), hub.client(h.GH_WRITER)
    put = {"message": "x", "content": h.b64("1.0"), "sha": h.blob("10.0")}
    assert reading.put(f"/repos/{h.REPO}/contents/quota/bay", put)[0] == 403
    assert acting.put("/repos/other/repo/contents/quota/bay", put)[0] == 404
    github = h.Repository(hub)
    assert github.record(("bay", "quota")) == (10.0, 1)
    hub.seed(h.REPO, "quota/bay", "8.0")  # a person's commit since the read
    with pytest.raises(ConnectionError, match="409"):
        github.write(("bay", "quota"), 5.0)
    assert github.replies == [] and github.record(("bay", "quota")) == (8.0, 2)
    store = h.Drive()
    drive = h.Folder(store)
    assert store.client(h.GD_READER).post("/upload/drive/v3/files", {})[0] == 403
    seeded = store.seed("catch-bay", "0.0", {"case": "cove", "fact": "catch"}, parent="F-OTHER")
    assert store.client(h.GD_WRITER).get(f"/drive/v3/files/{seeded['id']}", {})[0] == 404
    drive.asking = dict.fromkeys(h.CARRIED, "7")
    drive.write(("bay", "catch"), 3.0)
    drive.write(("bay", "catch"), 3.0)
    assert len(store.files) == 2 and len(drive.replies) == 1
    drive.asking = {**drive.asking, "player": "another"}  # the same bare key, another player's move
    drive.write(("bay", "catch"), 4.0)
    assert len(store.files) == 3 and drive.record(("bay", "catch")) == (4.0, 2)
    drive.asking = None
    decl = h.with_quota(d.extended()).action("set_quota")
    assert [decl.valid({"quota": q}) for q in (5, 5.0, True, "5", 0, -1.0)] == [1, 1, 0, 0, 0, 0]
    assert drive.held() == (("bay", "catch"),)


def test_the_09_55_rule_a_github_reply_of_no_form_cannot_say_and_a_read_never_pairs_stale():
    """A quota of no number or not finite, a refusal, commits or a listing of no form: each cannot
    say (C-B1.10), typed apart from no file, no record, and still held; a commit between the count and the content leaves the
    token behind, so the stale test refuses the write."""
    hub, quota = h.GitHub(), ("bay", "quota")
    hub.seed(h.REPO, "quota/bay", "ten")
    hub.seed(h.REPO, "quota/cove", "inf")
    github = h.Repository(hub)
    assert github.record(("shoal", "quota")) is None
    for key in (quota, ("cove", "quota")):
        with pytest.raises(h.r.CannotSay):
            github.record(key)
    assert h.Hookups(github, h.Folder(h.Drive())).held() == (quota, ("cove", "quota"))  # no filter
    odds = ((500, "<html>"), (200, {"message": "no list"}), (200, [{"no": "name"}]), (200, None))
    for odd in odds:
        github.reading.get = lambda path, params, odd=odd: odd
        for read in (lambda: github.record(quota), github.held):
            with pytest.raises(h.r.CannotSay):
                read()
    plain, seed = hub.client(h.GH_READER).get, lambda: hub.seed(h.REPO, "quota/bay", "8.0")
    github.reading.get = lambda p, q: plain(p, q) if "commits" in p else (seed(), plain(p, q))[1]
    assert github.record(quota) == (8.0, 1) and len(hub.repos[h.REPO]["commits"]) == 3


def test_the_09_55_rule_a_person_s_commit_of_no_number_does_not_end_the_run(monkeypatch):
    """Through the node, a person's commit of "ten" to ``quota/cove``: the reading cannot say, so the
    estimate over the cove's quota cannot be determined (E5c). The opening, under the inform-only rule
    alone, warns and is applied; the haul, under its directional rules, is refused cannot be determined
    naming overcatch. The run does not end."""
    made, typo = h.Run.__init__, lambda run: run.github.seed(h.REPO, "quota/cove", "ten")
    monkeypatch.setattr(h.Run, "__init__", lambda run, *a: (made(run, *a), a and typo(run))[0])
    _, rows, _, same, _, _ = h.proved(h.SEQUENCE[:2])
    warned = ["admitted with a warning", [], "applied"]
    unknown = ["refused", [[["cannot be determined"], ["overcatch"]]], None]
    assert [s[:3] for _, s, _, _ in rows] == [warned, unknown] and same


def test_c_b1_10_a_write_with_no_decision_token_is_never_sent(monkeypatch):
    """After ``Bounded``'s tries a decision may hold no token for the quota: the write is never sent,
    with no fallback to the latest read's ``sha`` (the ACE's call; E3c-G1 (c)), so through the node
    nothing reaches the repository and the move is left queued with no receipt (C-B5.16)."""
    write = h.Repository.write

    def planted(github, key, value):
        github.asking = github.asking and {**github.asking, "tokens": json.dumps([[*key, None]])}
        return write(github, key, value)

    monkeypatch.setattr(h.Repository, "write", planted)
    _, rows, _, same, _, source = h.proved(h.SEQUENCE[:3])
    assert rows[SET][1][2] == "queued" and rows[SET][3] is None and same
    assert [c["content"] for c in source.github.repos[h.REPO]["commits"]] == ["10.0", "20.0", "5.0"]


def test_c_b1_10_a_record_that_cannot_say_at_the_write_is_never_written(monkeypatch):
    """Through the node, the bay's quota unreadable (500) at ``set_quota``'s actuation: the world's
    reading marks it unknown and the write is never sent, so nothing is committed and the move is
    left queued with no receipt, never created over a read that gave up (C-B1.10)."""
    get = h.Repository._get

    def failing(github, path, params=None):
        if path.endswith("quota/bay") and "set_quota" in str(github.asking):
            raise ConnectionError("500 Server Error")
        return get(github, path, params)

    monkeypatch.setattr(h.Repository, "_get", failing)
    _, rows, _, same, _, source = h.proved(h.SEQUENCE[:3])
    assert rows[SET][1][2] == "queued" and rows[SET][3] is None and same
    assert [c["content"] for c in source.github.repos[h.REPO]["commits"]] == ["10.0", "20.0", "5.0"]


def test_c_b1_10_a_drive_read_that_cannot_say_at_the_stale_test_leaves_the_move_queued(monkeypatch):
    """Through the node, the changes feed refused (500) at a haul's actuation: the world's listing and
    the stale test cannot read the catch, so no receipt and the haul is left queued (C-B1.14, C-B5.16),
    never settled stale from a failed read (C-B1.10); nothing is filed."""
    caught = h.Folder.caught_up

    def failing(folder):
        if "harvest" in str(folder.asking):
            raise ConnectionError("500 <html>")
        return caught(folder)

    monkeypatch.setattr(h.Folder, "caught_up", failing)
    _, rows, _, same, _, source = h.proved(h.SEQUENCE[:2])
    reply, settled, _, receipt = rows[HAUL]
    assert reply[2] == settled[2] == "queued" and receipt is None
    assert [f["media"] for f in source.drive.files.values()] == ["0.0"] * 3 and same


def test_the_09_55_rule_a_drive_reply_of_no_form_cannot_say_and_the_feed_is_read_page_by_page():
    """Returns not byoo's (no case, a list case, no parents) are no record; a return of no number, a
    reply of no form, or a last page naming no start token cannot say (C-B1.10)."""
    store, catch = h.Drive(), ("bay", "catch")
    drive = h.Folder(store)
    store.seed("odd", "0.0", {"fact": "catch"})
    store.seed("odd", "0.0", {"case": ["bay"], "fact": "catch"})
    store.create({"id": "x", "name": "odd", "parents": None, "properties": {"case": "bay"}}, "1.0")
    assert drive.record(catch) is None and drive.held() == ()
    store.seed("four", "four", {"case": "bay", "fact": "catch"})
    with pytest.raises(h.r.CannotSay):
        drive.record(catch)
    plain = drive.reading.get
    ended = [{"changes": [], "newStartPageToken": t} for t in (None, "", 7)]
    for odd in ((500, "<html>"), (403, {"error": "other"}), *((200, e) for e in ended)):
        drive.reading.get = lambda path, params, odd=odd: odd
        for read in (lambda: drive.record(catch), drive.held):
            with pytest.raises(h.r.CannotSay):
                read()
    drive.reading.get = lambda p, q: (200, True) if q == {"alt": "media"} else plain(p, q)
    with pytest.raises(h.r.CannotSay):  # media not text: no number
        drive.record(catch)
    fresh, store.size = h.Folder(store), 1
    for v in ("5.0", "6.0"):
        store.seed(v, v, {"case": "cove", "fact": "catch"})
    assert fresh.record(("cove", "catch")) == (6.0, 2) and fresh.page == str(len(store.changes) + 1)


def test_e3c_g1_a_resend_commits_once_and_a_write_no_read_saw_is_refused():
    """E3c-G1, traded as (a): a write's ``sha`` is one a read saw, never byoo's own write's, so a resend
    is refused (409), read as done when the newest commit is this actuation's (GH-2 (a), C-B5.26);
    a file no read saw is refused (409); Drive refuses a property past 124 bytes (400)."""
    hub, quota = h.GitHub(), ("bay", "quota")
    hub.seed(h.REPO, "quota/bay", "10.0")
    github = h.Repository(hub)
    github.asking = TOLD
    with pytest.raises(ConnectionError, match="409"):
        github.write(quota, 5.0)
    github.record(quota)
    github.write(quota, 5.0)
    github.write(quota, 5.0)
    assert [c["content"] for c in hub.repos[h.REPO]["commits"]] == ["10.0", "5.0"]
    drive = h.Folder(h.Drive())
    drive.asking = dict.fromkeys(h.CARRIED, "7") | {"asked": "x" * 120}
    with pytest.raises(ConnectionError, match="400"):
        drive.write(("bay", "catch"), 1.0)


def test_the_09_55_rule_a_page_given_twice_ends_the_read():
    """A commits page repeated, a page token given again, and parents not a list (a text naming the
    folder): no record, never an endless read or a return from outside the folder."""
    hub, quota = h.GitHub(), ("bay", "quota")
    hub.seed(h.REPO, "quota/bay", "10.0")
    github, full = h.Repository(hub), [{"sha": "s", "commit": {"message": "m"}}] * 100
    plain = github.reading.get
    github.reading.get = lambda p, q: (200, full) if "commits" in p else plain(p, q)
    with pytest.raises(h.r.CannotSay):
        github.record(quota)
    drive, again = h.Folder(store := h.Drive()), {"changes": [], "nextPageToken": "1"}
    store.seed("text", "1.0", {"case": "bay", "fact": "catch"}, parent=None)
    store.files["seed-0"]["parents"] = store.changes[0]["file"]["parents"] = h.FOLDER
    assert drive.record(("bay", "catch")) is None and drive.held() == ()
    drive.reading.get = lambda p, q: (200, again)
    for read in (lambda: drive.record(("bay", "catch")), drive.held):
        with pytest.raises(h.r.CannotSay):
            read()


def test_the_09_55_rule_a_write_side_reply_of_no_form_is_a_refusal(monkeypatch):
    """The acting side: a reply of no form raises ``ConnectionError``, as a refusal does, never a
    ``TypeError``, so through the node the worker records it and the run ends with it named."""
    hub, quota = h.GitHub(), ("bay", "quota")
    hub.seed(h.REPO, "quota/bay", "10.0")
    github = h.Repository(hub)
    github.record(quota)
    github.asking = TOLD
    for put, get in (((200, "<html>"), None), ((409, "<html>"), (200, [None])), ((500, []), None)):
        github.acting.put, github.acting.get = (lambda p, b, r=put: r), (lambda p, q, r=get: r)
        with pytest.raises(ConnectionError):
            github.write(quota, 5.0)
    drive = h.Folder(h.Drive())
    drive.acting.get = lambda p, q: (200, {"ids": None})
    with pytest.raises(ConnectionError):
        drive.write(("bay", "catch"), 1.0)
    monkeypatch.setattr(
        h.DriveClient, "post", lambda self, path, body, params=None: (200, "<html>")
    )
    with pytest.raises(RuntimeError, match="ConnectionError"):
        h.proved(h.SEQUENCE[:2])


def test_e3c_g1_the_precondition_is_the_sha_at_the_decision_s_token(monkeypatch):
    """E3c-G1, traded (c): the ``sha`` seen at the count the decision read, so a commit after the stale
    test, between a read's count and content, or inside the write's own read is refused (409), through
    the node too; a resend after a read commits once (C-B5.26)."""
    quota = ("bay", "quota")

    def racing(hub, github):  # a person's commit between the next read's count and its content
        plain, due = github.reading.get, [1]
        github.reading.get = lambda p, q: (
            "contents/" in p and due and due.pop() and hub.seed(h.REPO, "quota/bay", "9.0"),
            plain(p, q),
        )[1]

    after = lambda hub, g: (hub.seed(h.REPO, "quota/bay", "8.0"), g.record(quota))
    for between in (after, lambda hub, g: (racing(hub, g), g.record(quota)), racing, None):
        (hub := h.GitHub()).seed(h.REPO, "quota/bay", "10.0")
        (github := h.Repository(hub)).record(quota)  # the decision's read, at count 1
        github.asking = TOLD
        world = h.r.Hooked(h.Hookups(github, h.Folder(h.Drive())), {})
        if between is None:  # a resend after a read
            for _ in "twice":
                world.write("bay", {"quota": 5.0})
            assert [c["content"] for c in hub.repos[h.REPO]["commits"]] == ["10.0", "5.0"]
            continue
        between(hub, github)
        with pytest.raises(ConnectionError, match="409"):
            world.write("bay", {"quota": 5.0})
    stale = ap.Actuator._stale

    def late(self, reads, held):  # a person's commit just after set_quota's stale test
        hook, out = getattr(self.world, "hookup", None), stale(self, reads, held)
        if hook and not out and "set_quota" in str(hook.github.asking):
            hook.github.reading.hub.seed(h.REPO, "quota/bay", "7.0")
        return out

    monkeypatch.setattr(ap.Actuator, "_stale", late)
    with pytest.raises(RuntimeError, match="409"):
        h.proved(h.SEQUENCE[:3])
