"""WP6 R-8: the when-and-why attributes of ANT's light process, stated provisionally (mission amendment 1).

The entry answers amendment 1's four questions as plain data, a flat mapping keyed by the questions, and each
answer cites the declarations of `ant_entry.process` that make it true. The schema and the assembly refusal
are WP6b's (mission R-13): nothing here refuses anything.
"""

from __future__ import annotations

from pathlib import Path

from ant_entry import attributes, process

REPO = Path(__file__).resolve().parents[2]

QUESTIONS = (
    "who acts, agents or people",
    "what a decision must carry to be admitted",
    "how deep review goes",
    "what is signed and by whom",
)


def _resolves(cite: tuple[str, ...]) -> bool:
    """Whether a cited declaration exists in the process entry."""
    o = process.ONTOLOGY
    kind, *names = cite
    actions = {a.name: a for a in o.actions}
    if kind == "role":
        (name,) = names
        return name in {r.name for r in o.roles}
    if kind == "action":
        (name,) = names
        return name in actions
    if kind == "attachment":
        action, name = names
        return action in actions and name in {x.name for x in actions[action].attachments}
    if kind == "tier":
        (name,) = names
        return name in {t.name for t in process.TIERS.tiers}
    if kind == "waiver rule":
        (name,) = names
        return name in {r.tier for r in process.TIERS.waiver_rules}  # a WaiverRule since WP6b-A6b
    if kind == "permission":
        role, action = names
        return any(p.role == role and p.action == action for p in o.permissions)
    if kind == "admissibility":
        (name,) = names
        return any(e.action == name for e in o.admissibility)
    raise AssertionError(f"unknown kind of citation {kind!r}")


def test_the_four_questions_are_the_keys_in_amendment_1s_words():
    assert tuple(attributes.ATTRIBUTES) == QUESTIONS
    text = (REPO / "work-packages" / "MISSION-amendment-1.md").read_text()
    amendment = " ".join(text.split())  # the record wraps its lines: compare words, not line breaks
    for q in QUESTIONS:
        assert q in amendment, q


def test_each_answer_is_stated_and_cites_declarations_that_exist():
    for q, a in attributes.ATTRIBUTES.items():
        assert set(a) == {"answer", "cites"}, q
        assert isinstance(a["answer"], str) and a["answer"].strip(), q
        assert a["cites"], f"{q}: no declaration cited"
        for cite in a["cites"]:
            assert _resolves(cite), f"{q}: {cite} is not declared in ant_entry.process"


def test_the_attributes_are_provisional_and_plain_data():
    assert attributes.PROVISIONAL is True
    for a in attributes.ATTRIBUTES.values():
        assert all(isinstance(c, tuple) and all(isinstance(x, str) for x in c) for c in a["cites"])


def test_the_answers_agree_with_the_declarations_they_cite():
    """A few facts each answer rests on, read from the entry rather than from the answer's words."""
    kinds = {r.name: r.kind.value for r in process.ONTOLOGY.roles}
    who = attributes.ATTRIBUTES["who acts, agents or people"]
    assert {c[1] for c in who["cites"] if c[0] == "role"} == set(kinds)
    signed = attributes.ATTRIBUTES["what is signed and by whom"]
    sigs = {
        ("attachment", a.name, x.name)
        for a in process.ONTOLOGY.actions
        for x in a.attachments
        if x.attests
    }
    assert sigs <= set(signed["cites"])
