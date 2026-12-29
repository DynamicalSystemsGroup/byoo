# D-11: Placement guide

| | |
|---|---|
| **Status** | WP14d, deliverable D-11 (`work-packages/WP14d-scope-of-work.md`). Accepted by the chief engineer through A-14 on 27 Dec 2026 at 16:27 (`work-packages/WP14d-decisions.md`) |
| **What it is** | For each common rule: whether the game can express it and, if so, which slot, part (domain, process, role, ledger, metric) or coupling (C-K1 to C-K6) carries it, with the declarations that say it |
| **Serves** | G1; R-18 (LR-44) |
| **Traces to** | the chief engineer's statements of 19:43 (verification and validation, and separation of concerns, live in the rules, coupled with roles) and 19:45 (common rules are placed in a part or a cross term); `notes/mission-2/functional/spec.md` 2.1, 2.2 and 2.5; CON-11 of `notes/mission-2/functional/conceptual.md` |
| **Adds** | No block, wire or type. Each common rule is declarations and slot content only; the code below is the source of `spec/logical/examples/placement.py`, checked by `tests/logical/test_logical_placement.py` |

**How to read it.** byoo stays abstract: it holds no common rule of its own, and everything a game cares about sits in one of the parts or in a cross term (19:43, 19:45). A common rule here is natural to declare and none is required: a game that declares none of them runs, with its parts null (spec 2.1). Each common rule is a game function of `logical.examples.placement`, built by filling the named slots alone (R-3's check passes on its source), bound over an emulated world (test support, not a part of byoo) and run through the board, so what each common rule does is shown and not only declared. The code blocks below are that source, and the test asserts the equality.

The slots a game fills are GameDeclaration's: **actions** (with their affordances, guards, writes and rules), **grants** (the role part, C-K1), **named conditions** and their reads (the process reading the domain, C-K2), **metrics** with acceptable ranges and the C-K4 condition read (the metric part, C-K3 and C-K4), **log rules** (the ledger part, C-K5 and C-K6) and **event kinds**. Time is not a slot: a clock is a sensor, bound through observation, and a condition reads it as it reads any variable.

## Table

| Common rule | Expressible | Game function | Parts | Couplings | Slot, and why |
|---|---|---|---|---|---|
| Who verifies and who validates (19:43) | yes | `verification` | process, domain, role | C-K1, C-K2 | Verification is a guard (a named condition over the domain); validation is an action granted to a role; the game chooses which role |
| Separation of concerns (19:43) | yes | `concerns` | process, role | C-K1 | Each role is granted the one action of its own stage |
| Four eyes, between roles | yes | `four_eyes` | process, role | C-K1 | No role is granted both the preparing and the approving action |
| Deadlines and check-ups | yes | `deadline` | process, domain | C-K2 | Guards over a clock read and a recorded instant; the clock is a sensor |
| Corroborating a surprise | yes | `corroboration` | process, domain | C-K2 | Conditions over two sensors' readings, and affordances by stage |
| Budgets | yes | `budget` | process, domain, metric | C-K2, C-K3, C-K4 | A metric on a consumed resource, its acceptable range the cap, and a guard that reads the measurement |
| Quality targets | yes | `quality` | process, domain, metric | C-K2, C-K3, C-K4 | A metric on a defect measure, its acceptable range the target, a gate on the measurement and a rule on the action |
| Audit trails | yes | `audit_trail` | process, domain, ledger | C-K2, C-K5 | Log rules name the kinds that persist; the envelope carries actor and time |
| Quarantine with re-entry | yes | `quarantine` | process, domain, role | C-K1, C-K2 | A stage that affords one action, release, granted to a reviewer role and guarded by a condition on the cause |
| Four eyes between persons: person-level separation of duty | no | `-` | - | - | Permission reads the actor's roles and never the actor (CON-11): a condition reads the case, the positions, the observation and the last measurement, and none holds the actor, so no declaration can say "not the same person"; see the last section |

## 1. Who verifies and who validates

**Slot.** The process part and the role part, coupled by C-K1; the guard reads the domain by C-K2 (19:43). Machines verify: the check is a named condition over observed records, and the action it guards is granted to an agent role. Humans validate: validation is an action granted to a role, which is a game's choice. One function takes that choice as its argument, so the two games differ in a single grant (`verification("human")`, `verification("agent")`). The test runs both: with the human choice only a person can validate and a machine cannot; with the agent choice the reverse. In both a person cannot verify, and the machine's check refuses an empty body whoever asks.

<!-- code: verification -->
```python
def consistent(x: ex.Belief) -> bool | None:
    """The machine's check: the case's body is held and not empty."""
    r = x.observation.get((x.case, "body"))
    return None if r is None else bool(r.value)


def verification(validator: str) -> GameDeclaration:
    """Machines verify with a guard; who validates is one grant, to the role ``validator``."""
    return GameDeclaration(
        "verification and validation",
        (
            Action("verify", at=("prepared",), wr=frozenset(), guards=(("MUST", "consistent"),)),
            Action("validate", at=("verified",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"verify": "verified", "validate": "validated"}[a]),
        conditions=(Condition("consistent", consistent, frozenset({"body"})),),
        roles=Roles(
            {"people": {"human"}, "bots": {"agent"}},
            frozenset({("agent", "verify", "*"), (validator, "validate", "*")}),
        ),
    )
```


## 2. Separation of concerns

**Slot.** The rules give each stage its action, and the role part grants each role one of them, bound to its stage (19:43; C-K1 reads names and stages). Different roles then hold different stages: the writer cannot review, the editor cannot publish, and the process does not afford an action at the wrong stage in any case. No condition is needed.

<!-- code: concerns -->
```python
def concerns() -> GameDeclaration:
    """Separation of concerns: each role holds the one action of its own stage."""
    return GameDeclaration(
        "separation of concerns",
        (
            Action("draft", at=("drafting",), wr=frozenset()),
            Action("review", at=("reviewing",), wr=frozenset()),
            Action("publish", at=("publishing",), wr=frozenset()),
        ),
        lambda a, at, p: Pos(
            {"draft": "reviewing", "review": "publishing", "publish": "published"}[a]
        ),
        roles=Roles(
            {"writers": {"writer"}, "editors": {"editor"}, "printers": {"printer"}},
            frozenset(
                {
                    ("writer", "draft", "drafting"),
                    ("editor", "review", "reviewing"),
                    ("printer", "publish", "publishing"),
                }
            ),
        ),
    )
```


## 3. Four eyes, between roles

**Slot.** The role part: the role that holds the preparing action is not granted the approving one, so one role cannot do both to a case. The test checks the grants are disjoint and that the preparing role is refused approval. This is the common rule as far as the game can say it. What it cannot say is that the *person* who prepared is not the person who approves (section 11).

<!-- code: four_eyes -->
```python
def four_eyes() -> GameDeclaration:
    """Four eyes between roles: no role holds both prepare and approve."""
    return GameDeclaration(
        "four eyes",
        (
            Action("prepare", at=("new",), wr=frozenset()),
            Action("approve", at=("prepared",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"prepare": "prepared", "approve": "approved"}[a]),
        roles=Roles(
            {"preparers": {"preparer"}, "approvers": {"approver"}},
            frozenset({("preparer", "prepare", "*"), ("approver", "approve", "*")}),
        ),
    )
```


## 4. Deadlines and check-ups

**Slot.** A condition over a clock read, which is a sensor, so time enters through the world model and the rules and byoo holds no clock (19:26 to 19:31). The deadline is a guard: completing is refused when the clock reads later than the case's due instant (MUST NOT overdue), and escalating is afforded exactly then (MUST overdue). A check-up is a guard on the instant of the last one: it is allowed when a day or more has passed, and its actuation writes the instant it read as the new last check-up, so a second is refused until the next day. The declared variables are `clock`, `due` and `last_check`; the deployment binds `clock` to a clock sensor over whatever supplies time (the emulated world's, in the test).

*Binding note.* The test binds the clock as a sensor (`logical.binding.clock_sensor`), over a source it moves; the test's emulated world holds no `clock` variable. The actuator leaves a clock variable out of its stale test: a clock is no record of the world, which changes by outside change, and a clock read changes by being read.

*A clock-guarded permissible decision is outside the staleness proposition.* Since the actuator leaves clock-claimed variables out of its stale test, a permissible decision whose guard reads a clock is outside Proposition 3 of `notes/mission-2/functional/spec.md` (actuations conditional on every token the checks read): the time of the check is not the time of use at actuation. A guard monotone in time is safe in one direction only. `MUST check_up_due` is safe, for once due it stays due. `MUST NOT past_deadline` is unsafe: the tank's `open_valve` permissible decision formed at 119 s (deadline 120 s) is actuated at 129 s as `no write`, while a serial check at 129 s refuses it. Inside the atomic executable resolution the two agree; interleaved checks and actuations, which the physical level has, can disagree. The remedies are listed for the physical level (boundaries.md, P-1): re-check clock-reading guards at actuation, or declare a staleness bound on clock reads.

<!-- code: deadline -->
```python
def overdue(x: ex.Belief) -> bool | None:
    """The clock reads later than the case's due instant."""
    c, d = (x.observation.get((x.case, k)) for k in ("clock", "due"))
    return (
        None
        if c is None or d is None
        else datetime.fromisoformat(c.value) > datetime.fromisoformat(d.value)
    )


def checkup_due(x: ex.Belief) -> bool | None:
    """A day or more has passed since the last check-up."""
    c, k = (x.observation.get((x.case, v)) for v in ("clock", "last_check"))
    gap = (
        None
        if c is None or k is None
        else datetime.fromisoformat(c.value) - datetime.fromisoformat(k.value)
    )
    return None if gap is None else gap >= timedelta(days=1)


def deadline() -> GameDeclaration:
    """A deadline and a check-up, each a guard over a clock read; the clock is a sensor, not a declaration."""
    return GameDeclaration(
        "deadline and check-ups",
        (
            Action("complete", at=("open",), wr=frozenset(), guards=(("MUST NOT", "overdue"),)),
            Action("escalate", at=("open",), wr=frozenset(), guards=(("MUST", "overdue"),)),
            Action(
                "check up",
                at=("open",),
                wr=frozenset({"last_check"}),
                guards=(("MUST", "checkup_due"),),
            ),
        ),
        lambda a, at, p: Pos({"complete": "done", "escalate": "escalated", "check up": "open"}[a]),
        {"open": {"last_check"}},
        (
            Condition("overdue", overdue, frozenset({"clock", "due"})),
            Condition("checkup_due", checkup_due, frozenset({"clock", "last_check"})),
        ),
    )
```


## 5. Corroborating a surprise

**Slot.** The pattern of `logical.examples.sensing`, compact: a reading that differs from the accepted value by more than the plausible change is surprising; accepting it is refused (MUST NOT surprising) and flagging is afforded (MUST surprising), which moves the case to a stage where only confirming is afforded, and confirming needs a second sensor's reading within an acceptable range of the first (MUST corroborated). All of it is conditions, guards and affordances (C-K2). The readings come from separate sensors bound apart, so one can be faulted alone.

<!-- code: corroboration -->
```python
def surprising(x: ex.Belief) -> bool | None:
    """The reading differs from the accepted value by more than 5."""
    a, k = (x.observation.get((x.case, v)) for v in ("reading_a", "accepted"))
    return None if a is None or k is None else abs(a.value - k.value) > 5


def corroborated(x: ex.Belief) -> bool | None:
    """A second sensor's reading lies within 1 of the first's."""
    a, b = (x.observation.get((x.case, v)) for v in ("reading_a", "reading_b"))
    return None if a is None or b is None else abs(a.value - b.value) <= 1


def corroboration() -> GameDeclaration:
    """A surprise is flagged, and accepted only once a second sensor corroborates it."""
    return GameDeclaration(
        "corroborating a surprise",
        (
            Action(
                "accept",
                frozenset({"accepted"}),
                ("monitoring",),
                declares("accepted"),
                guards=(("MUST NOT", "surprising"),),
            ),
            Action("flag", at=("monitoring",), wr=frozenset(), guards=(("MUST", "surprising"),)),
            Action(
                "confirm",
                frozenset({"accepted"}),
                ("corroborating",),
                declares("accepted"),
                guards=(("MUST", "corroborated"),),
            ),
        ),
        lambda a, at, p: Pos(
            {"accept": "monitoring", "flag": "corroborating", "confirm": "monitoring"}[a]
        ),
        {"monitoring": {"accepted"}, "corroborating": {"accepted"}},
        (
            Condition("surprising", surprising, frozenset({"reading_a", "accepted"})),
            Condition("corroborated", corroborated, frozenset({"reading_a", "reading_b"})),
        ),
    )
```


## 6. Budgets

**Slot.** The metric part and C-K3, with C-K4's condition read. A budget is a metric on a consumed resource whose acceptable range is the cap; the measurement `a_y` evaluates it, and a guard that reads the last measurement (`y=True`) refuses the spending action when the measured metric lies above the acceptable range, or cannot be determined before a measurement. The gate reads the last measurement, not the world, so exhaustion is seen when it is next measured; that is C-K4's stated behaviour. The oracle that computes the measure is the deployment's bound oracle, not a declaration.

<!-- code: budget -->
```python
def within_budget(x: ex.Belief) -> bool | None:
    """The last measurement of ``spent`` lies within the cap; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= CAP


def budget() -> GameDeclaration:
    """A budget is a metric on a consumed resource, its acceptable range the cap, and a guard that reads the measurement."""
    return GameDeclaration(
        "budget",
        (
            Action(
                "spend",
                frozenset({"spent"}),
                ("open",),
                declares("spent"),
                guards=(("MUST", "within_budget"),),
            ),
        ),
        lambda a, at, p: Pos("open"),
        {"open": {"spent"}},
        (Condition("within_budget", within_budget, y=True),),
        metric=Metrics((Metric("spent", ("spent",), as_real, eps=CAP),)),
    )
```


## 7. Quality targets

**Slot.** The same slots as a budget with different variables: a metric on a defect measure whose acceptable range is the target, and a gate on the measurement that holds the shipping action until the last measurement lies within it. A quality target also takes a rule (C-K4): rework carries an elementwise improvement rule, so rework that would raise the defects is refused on the estimate before it is actuated.

<!-- code: quality -->
```python
def meets_target(x: ex.Belief) -> bool | None:
    """The last measurement of ``defects`` lies within the target; cannot be determined before one."""
    return None if x.measured is None else x.measured[0][0] <= TARGET


def quality() -> GameDeclaration:
    """A quality target is a metric with its acceptable range, a gate on it, and a rule that rework does not worsen it."""
    return GameDeclaration(
        "quality target",
        (
            Action(
                "rework",
                frozenset({"defects"}),
                ("open",),
                declares("defects"),
                rule=Rule("elementwise"),
            ),
            Action("ship", at=("open",), wr=frozenset(), guards=(("MUST", "meets_target"),)),
        ),
        lambda a, at, p: Pos({"rework": "open", "ship": "shipped"}[a]),
        {"open": {"defects"}},
        (Condition("meets_target", meets_target, y=True),),
        metric=Metrics((Metric("defects", ("defects",), as_real, eps=TARGET),)),
    )
```


## 8. Audit trails

**Slot.** The ledger part. Log rules name the kinds that persist, and nothing else does: the trail is exactly what the rules name (C-P4.1). Here the decisions, the refusals and the stage entries persist, and the position before a stage entry is recorded through C-K5 (`sigma=True`). The actuation event and the game's `noted` kind are raised and never named, so they are not persisted. Each entry's envelope names the actor and roles, and the custodian's clock sensor stamps its time (LR-43). Verbose persistence is the custodian's choice and is independent of the log rules.

<!-- code: audit_trail -->
```python
def audit_trail() -> GameDeclaration:
    """An audit trail: log rules name the kinds that persist; 'actuation' and 'noted' are raised and not named."""
    return GameDeclaration(
        "audit trail",
        (
            Action("file", frozenset({"note"}), ("new",), declares("note")),
            Action("close", at=("filed",), wr=frozenset()),
        ),
        lambda a, at, p: Pos({"file": "filed", "close": "closed"}[a]),
        {"new": {"note"}},
        ledger=(
            LogRule("decision", "audit", ("move",)),
            LogRule("refusal", "audit", ("move",)),
            LogRule("stage entered", "audit", ("stage",), sigma=True),
        ),
        events=(
            EventKind("stage entered", stage=True, fields=("stage",)),
            EventKind("noted", variable="note", fields=("note",)),
        ),
    )
```


## 9. Quarantine with re-entry

**Slot.** The process part's stages and affordances, with the role part's grants (19:45). A case is moved into a `quarantined` stage by one role's action, which records the cause. From that stage the process affords one action, `release`, which leads back to `active`; it is granted to a reviewer role and guarded by a condition that the recorded cause is gone. Work and quarantine are not afforded there, and the stage's write scope is empty. The separation is by role only: the role that holds `quarantine` is not granted `release`, but a person who holds claims of both roles can do both (section 11 states the person-level limit). Nothing requires the cause to be non-empty: `quarantine` carries no guard, so an empty cause quarantines the case and `cleared` reads it as already cleared. That is the game's choice: a condition reads the recorded cause and never the move's parameter (section 11), so a guard on `quarantine` could not test the cause it is about to write; a game that wants a cause required would guard a later action on the recorded cause.

<!-- code: quarantine -->
```python
def cleared(x: ex.Belief) -> bool | None:
    """The case's recorded cause of quarantine is gone."""
    r = x.observation.get((x.case, "cause"))
    return None if r is None else not r.value


def quarantine() -> GameDeclaration:
    """Quarantine: from 'quarantined' only release leads back, a reviewer's, and only once the cause is cleared."""
    return GameDeclaration(
        "quarantine with re-entry",
        (
            Action("work", frozenset({"output"}), ("active",), declares("output")),
            Action("quarantine", frozenset({"cause"}), ("active",), declares("cause")),
            Action(
                "release",
                at=("quarantined",),
                wr=frozenset(),
                guards=(("MUST", "cleared"),),
            ),
        ),
        lambda a, at, p: Pos(
            {"work": "active", "quarantine": "quarantined", "release": "active"}[a]
        ),
        {"active": {"output", "cause"}, "quarantined": set()},
        (Condition("cleared", cleared, frozenset({"cause"})),),
        roles=Roles(
            {"workers": {"worker"}, "monitors": {"monitor"}, "reviewers": {"reviewer"}},
            frozenset(
                {
                    ("worker", "work", "*"),
                    ("monitor", "quarantine", "*"),
                    ("reviewer", "release", "*"),
                }
            ),
        ),
    )
```


## 10. Where a common rule of a kind not listed goes

Ask which part it constrains: what is true of the domain (a condition), what is afforded where (a stage and affordance), who may act (a grant), how good (a metric with an acceptable range), what is kept (a log rule). A common rule between two parts is a cross term: a condition that reads a variable (C-K2), a grant that names a stage (C-K1), a gate on a measurement (C-K4), a log rule that reads the position or the observation (C-K5, C-K6).

## 11. What cannot be expressed: person-level separation of duty

**Four eyes between persons**, that the person who prepared a case may not approve it, cannot be expressed. Permission is by role, and attribution is to the specific actor (CON-11, in `notes/mission-2/functional/conceptual.md`): the role check reads the actor's roles, the name and the stage, never the actor, and a condition reads the move's case, the positions, the observation and the last measurement, none of which holds the actor. A parameter that names the preparer would be unverified, and a condition never reads a move's parameters. So a game can keep the roles that prepare and approve apart and no more: one person who holds claims of both populations holds both roles and may prepare and approve a case. The test shows it.

The common rule is expressible outside the game. The log attributes every actuation to its actor, so a reviewer of the trail or a participant outside the game can see a case prepared and approved by one person (the audit trail, section 8). Where it must be enforced, the enforcement lies outside the game and outside byoo's specification, which says nothing of how an authority assigns claims; a deployment that needs it must arrange, at its identity fitting (the custodian's, boundaries.md section 5), that no person holds claims of both populations. This guide gives that no source and does not specify it.
