"""A sketch: one stream of signals and requests turned into one canonical sequence under two declarations.

Standard library only, imported by nothing, deterministic. Run it from the repository's root with
``uv run --frozen python notes/mission-3/research/sequencing/spike/sketch.py``.

The machinery (the pending pool, batches, admission against the held state, the canonical sequence) reads only
the declaration it is given. Every choice of ordering, batch sizing and lateness is in the two declarations at
the end, which stand for what a game would give through the ledger slot. The haul rule stands for the game's
rules slot; the machinery calls it and knows nothing of it.
"""

from __future__ import annotations

from dataclasses import dataclass, field

SIGNALS = ("reading", "answer", "receipt")  # what reaches the core from its subsystems
REQUEST = "request"  # a player's request: the controlled input, not a signal


@dataclass
class Item:
    """One arrival: its arrival instant (the base's clock), its source instant, its source, kind and content."""

    arrived: int
    instant: int
    source: str
    kind: str
    body: dict = field(default_factory=dict)


def reading(arrived, instant, sensor, variable, value):
    return Item(arrived, instant, sensor, "reading", {"variable": variable, "value": value})


def answer(arrived, instant, oracle, variable, value):
    return Item(arrived, instant, oracle, "answer", {"variable": variable, "value": value})


def receipt(arrived, instant, actuator, key, said):
    return Item(arrived, instant, actuator, "receipt", {"key": key, "said": said})


def request(arrived, instant, actor, seq, identity, haul):
    return Item(arrived, instant, actor, REQUEST, {"seq": seq, "identity": identity, "haul": haul})


# The fixture: listed in arrival order; the source instants are not in that order.
STREAM = [
    reading(1, 1, "gauge-a", "stock", 100),
    request(2, 2, "ana", 1, "h1", 4),
    answer(3, 1, "quota-oracle", "quota", 10),  # arrives after a request it predates
    receipt(4, 3, "register", ("ana", "h0"), "done"),  # for an actuation sent before the stream
    request(5, 4, "ben", 2, "b2", 1),  # ben's second request, ahead of his first
    reading(6, 5, "gauge-b", "stock", 97),
    request(7, 4, "ben", 1, "h1", 4),  # ana's identity, sent by another actor: a new move
    request(8, 6, "ana", 1, "h1", 4),  # ana's retry of her own move: a repeat
    request(9, 7, "cy", 1, "c1", 1),
    reading(10, 3, "gauge-a", "stock", 99),  # the late item: read at 3, arrives at 10
    receipt(11, 8, "register", ("ana", "h1"), "done"),
    answer(12, 9, "quota-oracle", "quota", 12),
    request(13, 11, "cy", 2, "c2", 2),
    reading(14, 12, "gauge-b", "stock", 94),
    request(15, 13, "ben", 4, "b4", 1),  # ben's third request never comes
]


@dataclass
class Held:
    """The held state: facts with their source instant, the catch admitted, queued moves, spent identities (keyed
    by actor and identity) and each actor's next sequence number."""

    facts: dict = field(default_factory=dict)
    caught: int = 0
    queue: dict = field(default_factory=dict)
    spent: dict = field(default_factory=dict)
    next_seq: dict = field(default_factory=dict)


def opening():
    """The held state before the stream: ana's haul h0 of 2 was admitted and its actuation awaits a receipt."""
    return Held(caught=2, queue={("ana", "h0"): 2}, spent={("ana", "h0"): "before the stream"})


def haul_rule(held, body):
    """The game's rule for a haul (its rules slot, not the ledger slot): the catch stays within the quota."""
    if "stock" not in held.facts or "quota" not in held.facts:
        return "cannot be determined", "no reading of stock or no answer for quota yet"
    quota = held.facts["quota"][0]
    if held.caught + body["haul"] > quota:
        return "not admissible", f"catch {held.caught} + haul {body['haul']} exceeds quota {quota}"
    return "admitted", ""


# What the machinery can order by; a declaration picks from these and from nothing else.
KEYS = {
    "arrival": lambda item, decl: item.arrived,
    "instant": lambda item, decl: item.instant,
    "kind": lambda item, decl: (*decl["kind_priority"], REQUEST).index(item.kind),
}
FIELDS = {"name", "order", "kind_priority", "batch", "late", "per_actor_sequence"}


def check(decl):
    """Refuse a declaration that names what the machinery does not read."""
    if unknown := set(decl) - FIELDS:
        raise ValueError(f"the machinery does not read {sorted(unknown)}")
    if not set(decl["order"]) <= set(KEYS):
        raise ValueError(f"the machinery orders only by {list(KEYS)}")
    if "kind" in decl["order"] and sorted(decl.get("kind_priority", ())) != sorted(SIGNALS):
        raise ValueError("ordering by kind needs a priority over every signal kind")
    close, late = decl["batch"].get("close"), decl.get("late")
    if close not in ("count", "instant"):
        raise ValueError(f"a batch closes by count or by instant, not {close!r}")
    if late not in ("refuse", "admit") and (close == "instant" or late is not None):
        raise ValueError(f"a late item is refused or admitted, not {late!r}")


@dataclass
class Run:
    """One run of the machinery under one declaration."""

    decl: dict
    rule: object
    held: Held
    events: list = field(default_factory=list)  # (position, batch, slot, item, what)
    refused: list = field(default_factory=list)  # (position or None, item, reason)
    # requests waiting for their actor's earlier request
    waiting: list = field(default_factory=list)
    batch: int = 0
    slot: int = 0

    def key(self, item):
        return tuple(KEYS[k](item, self.decl) for k in self.decl["order"])

    def fix(self, item, what, reason=None):
        """Fix ``item`` at the next position of the canonical sequence."""
        self.slot += 1
        n = len(self.events) + 1
        self.events.append((n, self.batch, self.slot, item, what))
        if reason:
            self.refused.append((n, item, reason))

    def close(self, items):
        """Close one batch: every signal clears before any request, each part in the declared order."""
        self.slot = 0
        signals = sorted((i for i in items if i.kind in SIGNALS), key=self.key)
        requests = sorted(self.waiting + [i for i in items if i.kind == REQUEST], key=self.key)
        self.waiting = []
        for item in signals:
            self.apply(item)
        for item in requests:
            self.offer(item)
        self.batch += 1

    def apply(self, item):
        b, held = item.body, self.held
        if item.kind == "receipt":
            if held.queue.pop(b["key"], None) is None:
                return self.fix(item, f"receipt for {b['key']}", "names no queued move")
            return self.fix(item, f"receipt {b['said']} for {b['key']}: applied")
        old = held.facts.get(b["variable"])
        held.facts[b["variable"]] = (b["value"], item.instant)
        note = f"  (replaced one read at {old[1]})" if old and old[1] > item.instant else ""
        self.fix(item, f"{b['variable']} = {b['value']}{note}")

    def offer(self, item):
        """Decide a request, unless the declaration makes it wait for its actor's earlier request."""
        actor, seq, ordered = item.source, item.body["seq"], self.decl.get("per_actor_sequence")
        expected = self.held.next_seq.get(actor, 1)
        if ordered and seq > expected:
            return self.waiting.append(item)
        self.decide(item)
        if ordered and seq == expected:
            self.held.next_seq[actor] = seq + 1
            for w in [w for w in self.waiting if w.source == actor and w.body["seq"] == seq + 1]:
                self.waiting.remove(w)
                self.offer(w)

    def decide(self, item):
        b, held = item.body, self.held
        key = (item.source, b["identity"])  # an identity is scoped by its actor
        if key in held.spent:
            first, state = held.spent[key], "queued" if key in held.queue else "applied"
            reason = f"repeat: the first move's state, {state} ({first})"
            return self.fix(item, f"repeat of {key}", reason)
        verdict, reason = self.rule(held, b)
        if verdict != "admitted":
            return self.fix(item, f"{verdict} {key} haul {b['haul']}", f"{verdict}: {reason}")
        held.caught += b["haul"]
        held.queue[key] = b["haul"]
        held.spent[key] = f"position {len(self.events) + 1}"
        quota, read_at = held.facts["quota"]
        what = f"admitted {key} haul {b['haul']}: queued, catch {held.caught}"
        self.fix(item, f"{what}, quota {quota}@{read_at}")


def sequence(stream, decl, rule, held):
    """Run ``stream`` through the machinery under ``decl``, in arrival order, and return the run."""
    check(decl)
    run, pool, batch = Run(decl, rule, held), [], decl["batch"]

    def window(item):
        return item.instant // batch["every"]

    def shut(w):  # the arrival instant after which a source-instant batch takes no more items
        return (w + 1) * batch["every"] + batch["grace"]

    for item in stream:
        if batch["close"] == "instant":
            while pool and shut(w := min(map(window, pool))) < item.arrived:
                run.close([i for i in pool if window(i) == w])
                pool = [i for i in pool if window(i) != w]
            if shut(window(item)) < item.arrived and decl["late"] == "refuse":
                late = f"late: its batch took arrivals up to {shut(window(item))}"
                run.refused.append((None, item, late))
                continue
            # under "admit", a late item joins the pool and closes, alone, at the next arrival
        pool.append(item)
        if batch["close"] == "count" and len(pool) == batch["size"]:
            run.close(pool)
            pool = []
    while pool:  # the end of the stream closes what is open; a live base needs a tick of its clock
        w = min(map(window, pool)) if batch["close"] == "instant" else None
        run.close([i for i in pool if w is None or window(i) == w])
        pool = [i for i in pool if w is not None and window(i) != w]
    return run


def report(run):
    def at(item):
        return f"{item.instant:>2} @{item.arrived:>2}  {item.source:<12}"

    print(f"== {run.decl['name']}")
    print("canonical sequence (position, batch.slot, source instant @ arrival instant):")
    for n, batch, slot, item, what in run.events:
        print(f"  {n:>2}  {batch}.{slot}  {at(item)} {what}")
    print("refused or held:")
    for n, item, reason in run.refused:
        print(f"  {f'position {n}' if n else 'no position':<11}  {at(item)} {reason}")
    for item in run.waiting:
        need = run.held.next_seq.get(item.source, 1)
        print(f"  {'held':<11}  {at(item)} waits for its request {need}")
    print()


# The two declarations, as a game would give them through the ledger slot.
FIRST_ARRIVAL = {
    "name": "A: first arrival, batches of four",
    "order": ("arrival",),
    "batch": {"close": "count", "size": 4},
}
PER_ACTOR = {
    "name": "B: per-actor order, batches closed every 5 instants with a grace of 2, priority by kind",
    "order": ("kind", "instant", "arrival"),
    "kind_priority": ("receipt", "reading", "answer"),
    "batch": {"close": "instant", "every": 5, "grace": 2},
    "late": "refuse",
    "per_actor_sequence": True,
}

if __name__ == "__main__":
    for declaration in (FIRST_ARRIVAL, PER_ACTOR):
        report(sequence(STREAM, declaration, haul_rule, opening()))
