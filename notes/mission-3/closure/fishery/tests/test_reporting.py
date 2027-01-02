"""WP36-E3b: the Slack hookup on an emulated platform, and a report raised, triaged and escalated
through it; each test names its clause or trade.

One run of the cached CometBFT v0.38.17 on 127.0.0.1, the node started and stopped by its own PID
(WP33's ``compare.started``): the report sequence through the actuator worker under (g), then a
replay of the stored blocks. Two tests need no node: the hookup's scopes and resend, and the report's
provenance were he to rule it in.
"""

import json
import threading
from types import SimpleNamespace

import pytest
import reporting as r
from functional import base as ex

ap = r.ap
REPORT, SKIPPER, EARLY, TRIAGE, ESCALATE = range(5, 10)


@pytest.fixture(scope="module")
def played():
    base, rows, lines, same, (first, again), source = r.proved()
    return base, rows, lines, same, first, again, source


def test_c_b1_the_slack_hookup_posts_through_the_worker_and_its_sensor_reads_the_post(played):
    """Slack hookup (default 3, the platform emulated): the escalation is queued at its reply, the
    worker posts it through the hookup's acting side once, carrying C-B1.15's fields, and its receipt
    settles the move a block later; the reading side finds the post by byoo's key (SL-1 (a)); a replay
    reads no sensor and rebuilds results, ledger and app hash (C-B1.4)."""
    _, rows, lines, same, first, again, source = played
    reply, settled, at, receipt = rows[ESCALATE]
    assert reply[2] == "queued" and settled[:3] == ["admitted", [], "applied"] and at < receipt
    (post,) = source.slack.channels[r.CHANNEL]
    assert post["text"] == "severity 2: a report on the bay"
    said = post["metadata"]["event_payload"]
    assert said["player"] == f"{ap.ISSUER}#warden" and said["arrival"] == said["source"]
    assert json.loads(said["asked"]) == {
        "action": "escalate",
        "case": "r1",
        "params": {},
        "identity": None,
    }
    assert said["key"] == str(int(said["key"])) and source.hookup.replies == [
        (r.CHANNEL, post["ts"])
    ]
    assert source.hookup.record(("r1", "notice")) == (post["text"], post["ts"])
    assert same and again.reads == 0 and first.reads > 0
    assert "results, ledger, app hash: same, same, same" in lines[-1]


def test_t2_a_report_raised_triaged_and_escalated_through_the_node(played):
    """Reporting, triage and escalation (WP36-T2, G-2 A and G-3 B): the assessor reports an exit, a
    skipper's triage and an escalation before triage are refused, the warden triages and escalates;
    the node agrees with ``spec/`` line by line. The case's entries link in one chain (C-B3.8), the
    report's entry reads observed (his ruling on T2's section 6 item 2 pending), and a test-side reader
    counts the assessments out of range in a row (G-1 B's stand-in)."""
    base, rows, _, _, first, _, _ = played
    node = [s for _, s, _, _ in rows]
    assert not ap.c8.compare_worker.differs(base, rows)
    assert node[3][4] == node[4][4] == "overcatch=0 depletion=8 out"
    assert node[REPORT][:3] == node[TRIAGE][:3] == ["admitted", [], "applied"]
    assert node[SKIPPER][1] == [[["not permissible to the role"], ["triage"]]]
    assert node[EARLY][1] == [  # at raised: no grant, not afforded, and outside the stage's scope
        [["not permissible to the role"], ["escalate"]],
        [["not afforded", "not admissible"], ["escalate", "notice"]],
    ]
    chain = [z for z in first.run.ledger if z.env.case == "r1"]
    kinds = ["reported", "refusal", "refusal", "triaged", "escalated"]
    assert [z.env.kind for z in chain] == kinds and ex.check_chain(chain).ok
    assert chain[0].env.provenance == "observed" and chain[0].payload["position"].stage == "raised"
    assert chain[0].env.actor.subject == f"{ap.ISSUER}#scientist"
    assert chain[-1].env.actor.subject == f"{ap.ISSUER}#warden"
    assert r.lasting(first.run.ledger) == 2
    assert r.lasting(first.run.ledger[:1]) == 0


def test_p_3_the_hookup_s_sides_hold_one_scope_each_and_a_resend_posts_nothing():
    """C-B1.9 and P-3: the reading side cannot post and the acting side cannot read; a channel the
    binding does not name is refused; an actuation's key already posted is not posted again (SL-1 (a),
    C-B5.26); a refusal by the platform raises, and no post is recorded as made."""
    slack = r.Slack([r.CHANNEL], r.SCOPES)
    reading, acting = slack.client(r.READER), slack.client(r.WRITER)
    assert reading.chat_postMessage(channel=r.CHANNEL, text="x")["error"] == "missing_scope"
    assert acting.conversations_history(channel=r.CHANNEL)["error"] == "missing_scope"
    assert acting.chat_postMessage(channel="C-OTHER", text="x")["error"] == "channel_not_found"
    hookup = r.Hookup(slack)
    hookup.asking = dict.fromkeys(r.CARRIED, "7")
    hookup.write(("r1", "notice"), "first")
    hookup.write(("r1", "notice"), "again")
    assert [m["text"] for m in slack.channels[r.CHANNEL]] == ["first"]
    assert hookup.record(("r1", "notice"))[0] == "first" and hookup.held() == (("r1", "notice"),)
    hookup.asking = dict(hookup.asking, player="other")  # the same key, another player: a new move
    hookup.write(("r1", "notice"), "another's")
    assert [m["text"] for m in slack.channels[r.CHANNEL]] == ["first", "another's"]
    hookup.write(("r2", "notice"), "another case's")  # the same key and player, another case
    assert [m["text"] for m in slack.channels[r.CHANNEL]][-1] == "another case's"
    with pytest.raises(ConnectionError, match="channel_not_found"):
        (lost := r.Hookup(slack, "C-OTHER")).write(("r1", "notice"), "lost")
    assert lost.replies == []


def test_c_b3_2_ruled_in_the_report_s_entry_would_read_reported():
    """WP36-T2's proposed reading of C-B3.2 (the packet's H18), his to rule: with it, the closure's
    caller of ``spec/``'s ``entry`` files a report as reported; without it, observed."""
    e = ex.Event("reported", "r1", 0, None, None, {"position": "raised"})
    got = [r.Run(ruled=w).pipeline({"payloads": [(e, e.payload, ("ledger",))]}) for w in (0, 1)]
    assert [x["entries"][0].env.provenance for x in got] == ["observed", "reported"]


def test_triage_s_severity_is_an_int_one_to_three():
    """A severity of True or 2.0 is no severity: the draft is malformed, in process."""
    for odd in (True, 2.0):
        steps = [*r.SEQUENCE[:6], ("triage", {"case": "r1", "params": {"severity": odd}})]
        got = ap.actors.on_base(r.GAME, steps, ap.CREDENTIAL)
        assert got[-1][1] == [[["malformed draft"], ["triage"]]]


def test_the_09_55_rule_a_keyed_post_of_no_form_gives_no_reading():
    """A post under byoo's event type whose payload has no case, a case or fact of no text, or no
    payload, or whose text is not text: no reading and no crash; a well-formed post still reads."""
    slack = r.Slack([r.CHANNEL], r.SCOPES)
    acting, hookup = slack.client(r.WRITER), r.Hookup(slack)
    odd = [{"fact": "notice"}, {"case": ["r1"], "fact": "notice"}, {"case": "r1", "fact": 1}, "x"]
    for payload in odd:
        metadata = {"event_type": r.KEYED, "event_payload": payload}
        acting.chat_postMessage(channel=r.CHANNEL, text="odd", metadata=metadata)
    slack.channels[r.CHANNEL][-1]["text"] = None
    acting.chat_postMessage(channel=r.CHANNEL, text="odd", metadata="x")  # metadata of no form
    assert hookup.record(("r1", "notice")) is None and hookup.held() == ()
    hookup.write(("r1", "notice"), "fine")
    assert hookup.record(("r1", "notice")) == ("fine", slack.channels[r.CHANNEL][-1]["ts"])


def test_the_09_55_rule_a_refusal_or_a_page_of_no_form_cannot_say():
    """The reading side: a refusal, a reply or page of no form, or a cursor given twice cannot say,
    typed apart from no record, never a crash or an endless read (C-B1.4, C-B1.10); so does the
    resend's search, and a post's reply of no form is a refusal."""
    hookup, key = r.Hookup(r.Slack([r.CHANNEL], r.SCOPES)), ("r1", "notice")
    assert hookup.record(key) is None and hookup.held() == ()  # no post: no record
    hookup.write(key, "kept")
    loop = {"ok": True, "messages": [], "response_metadata": {"next_cursor": "7"}}
    odd = (
        {"ok": False, "error": "ratelimited"},
        {"ok": True},
        "<html>",
        {"ok": True, "messages": [3]},
        loop,
    )
    for reply in odd:
        hookup.reading.conversations_history = lambda reply=reply, **_: reply
        for read in (lambda: hookup.record(key), hookup.held):
            with pytest.raises(r.CannotSay):
                read()
    hookup.asking = dict.fromkeys(r.CARRIED, "7")
    with pytest.raises(r.CannotSay):
        hookup.write(key, "again")
    hookup.asking, hookup.acting.chat_postMessage = None, lambda **_: "<html>"
    with pytest.raises(ConnectionError):
        hookup.write(key, "again")


@pytest.mark.parametrize("failed", [ConnectionError("ratelimited"), TimeoutError("timed out")])
def test_c_b1_10_a_read_that_cannot_say_at_the_worker_leaves_the_move_queued(monkeypatch, failed):
    """Through the node, history refused or timed out at the escalation's actuation: no receipt, the
    move left queued (C-B1.14, C-B5.16), nothing posted, and the run ended."""
    ours = r.Hookup.ours

    def refused(hookup):
        if "escalate" in str(hookup.asking):
            raise failed
        return ours(hookup)

    monkeypatch.setattr(r.Hookup, "ours", refused)
    _, rows, _, same, _, source = r.proved()
    reply, settled, _, receipt = rows[-1]
    assert reply[2] == settled[2] == "queued" and receipt is None
    assert source.slack.channels[r.CHANNEL] == [] and same


def test_c_p2_6_the_world_s_snapshot_marks_a_record_that_cannot_say_and_leaves_out_one_gone():
    """The hooked world's snapshot, the actuator's read of the whole world: a held record that cannot
    say is marked unknown (C-P2.6), one gone since it was listed is left out, never a crash."""
    said, gone, kept = ("r1", "notice"), ("r2", "notice"), ("r3", "notice")
    reads = {said: r.CannotSay("ratelimited"), gone: None, kept: ("kept", "1.0")}

    def record(key):
        if isinstance(got := reads[key], Exception):
            raise got
        return got

    hookup = SimpleNamespace(facts={"notice"}, held=lambda: tuple(reads), record=record)
    snap = r.Hooked(hookup, {("bay", "stock"): 20.0}).snapshot()
    assert (
        snap[("bay", "stock")] == (20.0, 1) and snap[kept] == ("kept", "1.0") and gone not in snap
    )
    assert isinstance(snap[said][0], ex.UnknownFact) and "ratelimited" in snap[said][0].reason


def test_c_b1_1_a_person_s_edit_of_the_post_moves_the_token_and_is_reported():
    """C-B1.1 (WP36-T6's review): the token is the post's revision, so a person's edit of the post the
    record reads moves it, a reporting sensor reports it, and a stale test over a read of that token
    refuses; the count of posts moved for none of these."""
    slack, key = r.Slack([r.CHANNEL], r.SCOPES), ("r1", "notice")
    hookup = r.Hookup(slack)
    hookup.write(key, "first")
    world = r.Hooked(hookup, {})
    sensor = ap.Sensor("slack", world, {"notice": "notice"}, reports="noticed", procedure="history")
    before = hookup.record(key)
    assert sensor.news(1) == [] and before[0] == "first"
    slack.edit(r.CHANNEL, slack.channels[r.CHANNEL][0]["ts"], "edited by a person")
    assert hookup.record(key)[0] == "edited by a person" and hookup.record(key)[1] != before[1]
    assert sensor.news(2) == [key]
    actuator = SimpleNamespace(world=world, _key=lambda *k: k, clocks=())
    assert ap.Actuator._stale(
        actuator, {"tokens": {key: before[1]}}, SimpleNamespace(y=None, sigma={})
    )


def test_c_b1_1_through_the_node_a_person_s_edit_between_two_reads_reaches_the_readings(
    monkeypatch,
):
    """C-B1.1 through the node: after the escalation posts, two more escalations are refused at
    *escalated*, each reading the notice; a person's edit between them moves its token, so the last
    call reads the notice again and the proposer keeps the edited post with its revision; the replay
    rebuilds the run reading no sensor."""
    plain, reads = r.Hookup.record, []

    def record(hookup, key):
        if key == ("r1", "notice") and threading.current_thread().name.startswith("abci"):
            reads.append(key)
            if len(reads) == 4:  # between the two refused escalations' reads
                posts = hookup.reading.slack.channels[r.CHANNEL]
                hookup.reading.slack.edit(r.CHANNEL, posts[-1]["ts"], "edited by a person")
        return plain(hookup, key)

    monkeypatch.setattr(r.Hookup, "record", record)
    base, rows, _, same, (first, _), source = r.proved(
        [*r.SEQUENCE, *[("escalate", {"case": "r1"})] * 2]
    )
    post = source.slack.channels[r.CHANNEL][-1]
    assert first.kept[("r1", "notice")] == (
        "edited by a person",
        r.revision(post),
    ) and "/" in r.revision(post)
    assert (
        first.looked[-1][0] == [("r1", "notice")]
        and same
        and not ap.c8.compare_worker.differs(base, rows)
    )
