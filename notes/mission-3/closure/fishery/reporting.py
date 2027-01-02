"""A Slack hookup on an emulated platform, and a report raised, triaged and escalated through it
(WP36-E3b; D-2): the hookup's sensor and actuator through the actuator worker.

Phase 3 proof, not the base (R-18 as 02:21 reads it).

It builds on E1b's application (``applied.py``) and the harness of WP33 and WP35, imported and not
edited. The platform is emulated (default 3): no live workspace, no credential.

- :class:`Slack`, an emulated workspace whose client answers the two Web API calls the hookup uses, in
  the shape Slack's public reference gives them (``chat.postMessage`` with ``metadata``, and
  ``conversations.history`` paged by ``cursor``, with ``include_all_metadata``; the pages WP34 read,
  ``notes/mission-3/research/hookup-layer/gaps.md``, section 8), each token held to its scopes;
- :class:`Hookup`, byoo's side, as WP34 recommends (wrap the client; SL-1 (a), add-only posts carrying
  byoo's key in ``metadata``; readings caught up from history): a reading side that holds
  ``channels:history`` only and an acting side that holds ``chat:write`` only, bound to the one channel
  the custodian names. :class:`Hooked` keeps the facts it holds on the platform, so a kit sensor reads
  them and the kit actuator writes them (C-B1);
- the report case (WP36-T2's picks: G-1 B, G-2 A, G-3 B): ``report``, granted to every role, starts a
  case at *raised* naming the fishery case it concerns; ``triage``, the warden's, records a severity
  and moves it to *triaged*; ``escalate``, the warden's at *triaged*, writes a notice that the worker
  posts through the hookup, its receipt settling the move. Each step is a ledger entry in the case's
  chain, and each assessment is recorded, for :func:`lasting`, a test-side stand-in for phase 5's
  continuous analysis.

``python reporting.py`` plays the report sequence through the node and prints its lines.
"""

import dataclasses
import functools
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import applied as ap
import declaration as d
from functional import base as ex
from functional.base import Pos
from logical.declarations import A_Y, SIGMA, Action, EventKind, LogRule, Roles
from support.world import EmulatedWorld

CHANNEL, READER, WRITER = "C-WARDENS", "xoxb-reading", "xoxb-acting"
"""The channel the hookup's binding names (the recipient's own), and its two tokens (emulated)."""
SCOPES = {READER: {"channels:history"}, WRITER: {"chat:write"}}
KEYED = "byoo_actuation"
"""The ``event_type`` of byoo's posts: their ``event_payload`` carries the actuation's key."""
CARRIED = ("player", "asked", "arrival", "source", "key")
"""C-B1.15's fields of an actuation (``worker_app.FIELDS`` less the tokens), carried by its post."""


class CannotSay(TimeoutError):
    """A read that failed or whose reply had no form: cannot be determined, re-read (C-B1.4, C-B1.10),
    typed apart from no record (none). A ``TimeoutError``, so the proposer's bound re-reads it
    (``c8.Bounded``, three tries) and ``spec/`` counts it among what cannot say (``ex.CANNOT_SAY``)."""


class Slack:
    """An emulated Slack workspace: channels of messages, and the scopes the custodian's app grants each
    token. Its clients' method names and replies follow the python-slack-sdk's ``WebClient``, except
    that a refusal is returned where ``WebClient`` raises ``SlackApiError`` carrying it."""

    def __init__(self, channels, scopes):
        self.channels, self.scopes, self.clock = {c: [] for c in channels}, scopes, 1767225600

    def client(self, token):
        return SimpleClient(self, token)

    def edit(self, channel, ts, text):
        """A person's edit of a post in Slack's client: new text, and ``edited`` with its instant."""
        self.clock += 1
        m = next(m for m in self.channels[channel] if m["ts"] == ts)
        m |= {"text": text, "edited": {"user": "U-PERSON", "ts": f"{self.clock}.000200"}}


@dataclasses.dataclass
class SimpleClient:
    """A client holding one token; every reply is ``{"ok": ...}``, a refusal naming its error."""

    slack: Slack
    token: str

    def _refused(self, scope, channel):
        if scope not in self.slack.scopes.get(self.token, ()):
            return {"ok": False, "error": "missing_scope", "needed": scope}
        return (
            None if channel in self.slack.channels else {"ok": False, "error": "channel_not_found"}
        )

    def chat_postMessage(self, *, channel, text, metadata=None):
        if no := self._refused("chat:write", channel):
            return no
        self.slack.clock += 1
        message = {"type": "message", "ts": f"{self.slack.clock}.000100", "text": text}
        self.slack.channels[channel].append(message | ({"metadata": metadata} if metadata else {}))
        return {"ok": True, "channel": channel, "ts": message["ts"], "message": message}

    def conversations_history(self, *, channel, cursor=None, limit=100, include_all_metadata=False):
        if no := self._refused("channels:history", channel):
            return no
        start, found = int(cursor or 0), self.slack.channels[channel][::-1]  # newest first
        page = [
            m if include_all_metadata else {k: v for k, v in m.items() if k != "metadata"}
            for m in found[start : start + limit]
        ]
        more = start + limit < len(found)
        next_cursor = str(start + limit) if more else ""
        return {
            "ok": True,
            "messages": page,
            "has_more": more,
            "response_metadata": {"next_cursor": next_cursor},
        }


def formed(m):
    """Whether a keyed post has byoo's form: a payload naming a case and a fact, a text and a ts, each text;
    one of no form gives no reading, never a crash (the 09:55 rule)."""
    p = m["metadata"].get("event_payload")
    fields = (p.get("case"), p.get("fact")) if isinstance(p, dict) else (None,)
    return all(isinstance(v, str) for v in (*fields, m.get("text"), m.get("ts")))


def revision(m):
    """A post's token: its ``ts``, with its ``edited.ts`` once edited, so an edit moves it (C-B1.1)."""
    e = m.get("edited")
    return f"{m['ts']}/{e.get('ts')}" if isinstance(e, dict) else m["ts"]


class Hookup:
    """byoo's Slack hookup: each fact it holds is byoo's latest post for the case, its token the post's
    revision; reads and writes go through two clients with a scope each (P-3, C-B1.9)."""

    facts = frozenset({"notice"})

    def __init__(self, slack, channel=CHANNEL, reader=READER, writer=WRITER):
        self.reading, self.acting = slack.client(reader), slack.client(writer)
        self.channel, self.asking, self.replies = channel, None, []

    def ours(self):
        """byoo's posts of its form, oldest first: the channel's history, page by page, with its metadata."""
        got, cursor, seen = [], None, set()
        while cursor not in seen:  # a cursor given twice would read forever
            seen.add(cursor)
            page = self.reading.conversations_history(
                channel=self.channel, cursor=cursor, limit=50, include_all_metadata=True
            )
            if not page["ok"]:
                raise ConnectionError(page["error"])
            keyed = [(m, m.get("metadata")) for m in page["messages"]]
            got += [m for m, md in keyed if isinstance(md, dict) and md.get("event_type") == KEYED]
            if not (cursor := page["response_metadata"]["next_cursor"]):
                return [
                    m["metadata"]["event_payload"] | {"text": m["text"], "revision": revision(m)}
                    for m in got[::-1]
                    if formed(m)
                ]
        raise ConnectionError(f"the cursor {cursor!r} given twice")

    def read(self):
        """byoo's posts; a refusal, a page of no form or a cursor given twice cannot say (C-B1.4)."""
        try:
            return self.ours()
        except (ConnectionError, KeyError, TypeError, AttributeError) as err:
            raise CannotSay(f"Slack's history: {err!r}") from err

    def record(self, key):
        posts = [p for p in self.read() if (p["case"], p["fact"]) == key]
        return (posts[-1]["text"], posts[-1]["revision"]) if posts else None

    def held(self):
        return tuple(dict.fromkeys((p["case"], p["fact"]) for p in self.read()))

    def write(self, key, value):
        """A new post carrying the actuation's fields (C-B1.15); one whose key is already posted for
        the same case and player is not posted again (SL-1 (a), C-B5.26). A platform refusal raises."""
        asked = {f: self.asking[f] for f in CARRIED} if self.asking else {}
        same = (key[0], asked.get("player"), asked.get("key"))
        if asked and any((p["case"], p.get("player"), p.get("key")) == same for p in self.read()):
            return
        metadata = {"event_type": KEYED, "event_payload": {"case": key[0], "fact": key[1], **asked}}
        reply = self.acting.chat_postMessage(channel=self.channel, text=value, metadata=metadata)
        if not isinstance(reply, dict) or reply.get("ok") is not True:
            raise ConnectionError(reply.get("error") if isinstance(reply, dict) else "no form")
        self.replies.append((reply["channel"], reply["ts"]))


class Hooked(EmulatedWorld):
    """The fishery's emulated world, the facts a hookup holds kept on its platform."""

    def __init__(self, hookup, state, **kwargs):
        self.hookup = hookup
        super().__init__(state, **kwargs)

    def record(self, key):
        return self.hookup.record(key) if key[1] in self.hookup.facts else super().record(key)

    def put(self, key, value):
        return (
            self.hookup.write(key, value)
            if key[1] in self.hookup.facts
            else super().put(key, value)
        )

    def held(self):
        return (*super().held(), *self.hookup.held())

    def snapshot(self):
        """The records held, one that cannot say marked unknown (C-P2.6) and one gone since left out,
        so the actuator's read of the whole world never fails on a record outside the write; a listing
        that cannot say still fails it, leaving the move queued."""
        out = {}
        for k in self.held():
            try:
                got = self.record(k)
            except TimeoutError as err:  # CannotSay, or a client's timeout
                got = (ex.UnknownFact(f"cannot say, re-read: {err}"), 0)
            out |= {} if got is None else {k: got}
        return out


REPORTS = ("r1",)
GAUGES = {
    **d.GAUGES,
    "register": ({"concerns": "concerns", "severity": "severity"}, "report register"),
    "slack": ({"notice": "notice"}, "conversations.history"),
}
"""E1a's gauges, a register of the reports, and the hookup's reading side."""
STAGES = {"report": "raised", "triage": "triaged", "escalate": "escalated"}
GRANTS = {("*", "report", None), ("warden", "triage", "raised"), ("warden", "escalate", "triaged")}


def tau(action, at, p):
    """The report case's stages; the fishery's as E1a declares them."""
    return Pos(STAGES[action]) if action in STAGES else d.tau(action, at, p)


def escalated(state, params, time):
    """The escalation's move update: the notice the recipient is sent, from the triaged case."""
    return {"notice": f"severity {state['severity']}: a report on the {state['concerns']}"}


def with_reports(decl):
    """E1a's declaration with the report case: its three actions, stages, scopes, grants and update."""
    u, shown = decl.updates, {"rule": d.SHOWN}
    acts = (
        Action(
            "report",
            frozenset({"concerns"}),
            (None,),
            lambda p: {"concerns": p["concerns"]},
            valid=lambda p: p.get("concerns") in d.CASES,
            **shown,
        ),
        Action(
            "triage",
            frozenset({"severity"}),
            ("raised",),
            lambda p: {"severity": p["severity"]},
            valid=lambda p: type(p.get("severity")) is int and p["severity"] in (1, 2, 3),
            **shown,
        ),
        Action(
            "escalate",
            at=("triaged",),
            wr=frozenset({"notice"}),
            update="escalate",
            rel=frozenset({SIGMA, "concerns", "severity", "notice"}),
            **shown,
        ),
    )  # escalate's rel names its update's reads, or no sensor reads them (E3b-G1)
    updates = dataclasses.replace(
        u,
        moves={**u.moves, "escalate": escalated},
        writes={**u.writes, "escalate": frozenset({"notice"})},
        reads={**u.reads, "escalate": frozenset({"concerns", "severity"})},
    )
    scope = {"raised": {"concerns", "severity"}, "triaged": {"notice"}, "escalated": set()}
    return dataclasses.replace(
        decl,
        actions=(*decl.actions, *acts),
        tau=tau,
        scope={**decl.scope, **scope},
        roles=Roles(decl.roles.mu, decl.roles.grants | GRANTS),
        updates=updates,
    )


def fishery_only(measure):
    """A measure over the fishery's cases alone: the metrics are declared over them, not the reports."""

    @functools.wraps(measure)
    def over(cases):
        return measure({c: v for c, v in cases.items() if c in d.CASES})

    return over


class Run(ap.Run):
    """E1b's run with the report case, its register, the Slack hookup and its ledger rules; with
    ``ruled``, the report's entry filed as reported (WP36-T2's proposed C-B3.2 reading, his to rule)."""

    GAUGES = GAUGES
    EVENTS = (
        *ap.EVENTS,
        EventKind("reported", action="report", fields=("concerns", "position")),
        EventKind("triaged", action="triage", fields=("severity", "position")),
        EventKind("escalated", action="escalate", fields=("position",)),
    )
    LEDGER = (
        *ap.LEDGER,
        *(LogRule(k, "ledger", ("position",)) for k in ("reported", "triaged", "escalated")),
        LogRule("measurement", "ledger", ("y",)),
    )
    CASES = (*d.CASES, *REPORTS)
    MEASURES = tuple(map(fishery_only, d.MEASURES))

    def __init__(self, rules=None, shaped=None, fills=(), ruled=False):
        self.slack, self.ruled = Slack([CHANNEL], SCOPES), ruled
        self.hookup = Hookup(self.slack)
        super().__init__(rules, lambda decl: with_reports(shaped(decl) if shaped else decl), fills)

    def made(self):
        return Hooked(self.hookup, d.RECORDS, dynamics=ap.regrowth)

    def pipeline(self, i):
        entries = []
        for e, payload, _ in i["payloads"]:
            said = "reported" if self.ruled and e.kind == "reported" else None
            z = ex.entry(e, payload, provenance=said, predecessor=self.heads.get(e.case))
            entries.append(z)
            self.heads[e.case] = z.env.hash
        self.ledger.extend(entries)
        return {"entries": tuple(entries)}


class Worker(ap.c8.GameWorker):
    """The game's actuator worker, giving the hookup the fields of the actuation it acts on."""

    def act(self, fields):
        self.world.hookup.asking = fields
        try:
            return super().act(fields)
        except TimeoutError:  # CannotSay, or a client's timeout: no receipt, the move left queued, its status unknown (C-B1.14, C-B5.16)
            return None
        finally:
            self.world.hookup.asking = None


def lasting(entries, metric="depletion"):
    """A test-side reader over the recorded assessments (a stand-in for phase 5's continuous analysis,
    WP36-T2's G-1 B): how many in a row, to the last, have ``metric`` outside its range."""
    ms = d.extended().metric.metrics
    k = [m.name for m in ms].index(metric)
    count = 0
    for z in (z for z in entries if z.env.kind == "measurement"):
        count = count + 1 if z.payload["y"][0][k] > ms[k].eps else 0
    return count


GAME = dataclasses.replace(ap.GAME, name="extended fishery, reports", run=Run)
APPLIED = dataclasses.replace(GAME, run=lambda: Run((d.RULES, d.ENTRIES)))
SEQUENCE = [
    ("open_season", {}),
    (A_Y, {"credential": "tok-scientist", "case": None}),
    ("survey", {"credential": "tok-scientist", "outside": {"stock": 12.0}}),
    (A_Y, {"credential": "tok-scientist", "case": None}),
    (A_Y, {"credential": "tok-scientist", "case": None}),
    ("report", {"credential": "tok-scientist", "case": "r1", "params": {"concerns": "bay"}}),
    ("triage", {"credential": "tok-skipper-1", "case": "r1", "params": {"severity": 2}}),
    ("escalate", {"case": "r1"}),
    ("triage", {"case": "r1", "params": {"severity": 2}}),
    ("escalate", {"case": "r1"}),
]


def proved(steps=SEQUENCE):
    """``applied.proved``'s run on this game, with this worker: ``(base, rows, lines, same, apps,
    source)``, ``source`` the run whose world the worker acts on and whose Slack the hookup posts to."""
    plan, source, made = (
        [t for _, t in ap.actors.calls(APPLIED, steps, ap.CREDENTIAL)],
        APPLIED.run(),
        [],
    )

    def make():  # the replay's system of record fails any read
        made.append(ap.c8.Worked(APPLIED, ap.c8.Unread() if made else source.world))
        return made[-1]

    def play(app, home):
        w = Worker(APPLIED, source, home.rpc)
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
    print("sequence report, option (g), the application's rule check, the Slack hookup")
    print(*ap.c8.lines_of(labels, base, rows, set()), sep="\n")
    print(f"\n{len(base)} calls, {len(where)} differ", *lines[1:], sep="\n")
    chain = [z for z in first.run.ledger if z.env.case == "r1"]
    print(
        f"  sensor reads: first run {first.reads}, replay {again.reads}",
        "  r1's chain: "
        + ", ".join(f"{z.env.kind} ({z.env.provenance})" for z in chain)
        + f"; check_chain ok: {ex.check_chain(chain).ok}",
        f"  assessments out of range in a row, to the last: {lasting(first.run.ledger)}",
        f"  posts in {CHANNEL}: {len(source.slack.channels[CHANNEL])}",
        sep="\n",
    )
    for m in source.slack.channels[CHANNEL]:
        print(f"    {m['ts']} {m['text']!r} {json.dumps(m['metadata']['event_payload'])}")
    return 0 if not where and same and ex.check_chain(chain).ok else 1


if __name__ == "__main__":
    sys.exit(main())
