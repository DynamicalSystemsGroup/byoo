"""WP5c-U5 (R-8, R-9, R-24; PC-19, CC-5): the as-done judgement is the base's evaluation under a hypothetical status.

`check_page_at_done` (and with it the done guard of `set-status`) judges "the page as it would stand at the top
status". Before U5 that was hand-written: `Ctx.as_done` held the substituted page and `Ctx.status_of` answered
`done` for it. Now the context holds a hypothetical status, (record, top status of the declared set), and
SCAT's pairing hands it to the base's evaluator (`coupling.EVALUATOR`, `byoo.coupling.evaluate_as_if`), which
grades the findings as if the record had that status, for the call only.

The tests do not look at the text of the refusal (SCAT's own suite does, unchanged: `tests/checks/test_done_check.py`,
`tests/ops/test_ops_done.py`, `test_wp8_u1_set_status_check`, and the oracle's `-k as_done` clause). They put a spy
in the place of the evaluator and show that the done check asks it, and that the refusal follows what it answers.

It runs in the root environment with the workspace installed (`uv run --frozen --all-packages pytest`).
"""

import inspect

import pytest
from scat_tools import coupling
from scat_tools.checks import check_page, check_page_at_done
from scat_tools.checks.ctx import Ctx
from scat_tools.vault import read_vault

from byoo.coupling import HypotheticalRefused

PAGE = "concern/safe-handling.md"
OTHER = "concern/quick-checkout.md"


def page_text(title: str, status: str, description: str | None) -> str:
    lines = ["---", "type: concern", f"status: {status}", f'title: "{title}"']
    if description is not None:
        lines.append(f'description: "{description}"')
    return "\n".join([*lines, "---", ""])


@pytest.fixture
def vault(tmp_path):
    """Two `draft` pages with no description: the field `description` is required from the top status."""
    for rel, title in ((PAGE, "Safe handling"), (OTHER, "Quick checkout")):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page_text(title, "draft", None), encoding="utf-8")
    return read_vault(tmp_path)


class Spy:
    """Stands in for the evaluator: records each `as_if` it is handed, optionally rewrites it, and delegates."""

    def __init__(self, real, rewrite=None):
        self.real, self.rewrite, self.as_ifs = real, rewrite, []

    def evaluate(self, findings, status_of=None, *, as_if=None):
        self.as_ifs.append(as_if)
        if as_if is not None and self.rewrite is not None:
            as_if = (as_if[0], self.rewrite)
        return self.real.evaluate(findings, status_of, as_if=as_if)

    def __getattr__(self, name):
        return getattr(self.real, name)


@pytest.fixture
def spy(monkeypatch):
    def install(rewrite=None):
        s = Spy(coupling.EVALUATOR, rewrite)
        monkeypatch.setattr(coupling, "EVALUATOR", s)
        return s

    return install


def test_the_done_check_asks_the_evaluator_for_the_hypothetical_status(vault, spy):
    """Elements: PC-19, CC-5."""
    s = spy()
    report = check_page_at_done(vault, PAGE)
    top = coupling.STATUSES.names[-1]
    assert (PAGE, top) in s.as_ifs
    assert {a for a in s.as_ifs if a is not None} == {
        (PAGE, top)
    }  # the one record, at the one status
    assert [(p.rule, p.severity) for p in report.errors] == [("SCAT-FIELD", "error")]


def test_the_plain_check_hands_the_evaluator_no_hypothetical_status(vault, spy):
    s = spy()
    report = check_page(vault, PAGE)
    assert [a for a in s.as_ifs if a is not None] == []
    assert [(p.rule, p.severity) for p in report.problems if p.rule == "SCAT-FIELD"] == [
        ("SCAT-FIELD", "warning")
    ]


def test_the_refusal_follows_the_status_the_evaluator_substitutes(vault, spy):
    """Red on the hand-written reader: there the status `done` was fixed in the context, and the evaluator was
    asked only for the tier at it.

    Elements: PC-19, CC-5.
    """
    spy(rewrite=coupling.STATUSES.names[1])  # the evaluator is made to judge at `draft` instead
    assert check_page_at_done(vault, PAGE).errors == ()
    assert check_page_at_done(vault, PAGE).ok


def test_a_hypothetical_status_outside_the_set_is_the_bases_refusal(vault, spy):
    spy(rewrite="not-a-status")
    with pytest.raises(HypotheticalRefused) as info:
        check_page_at_done(vault, PAGE)
    assert "not-a-status" in info.value.reason.found


def test_the_status_read_answers_the_top_status_for_the_one_page_and_nothing_is_written(vault):
    before = {p.path: (vault.root / p.path).read_bytes() for p in vault.pages}
    page, other = vault.by_name["safe-handling"][0], vault.by_name["quick-checkout"][0]
    ctx = Ctx(vault, as_done=page)  # the argument callers pass is kept
    assert ctx.status_of(page) == coupling.STATUSES.names[-1]
    assert ctx.status_of(other) == "draft"
    assert Ctx(vault).status_of(page) == "draft"
    assert before == {p.path: (vault.root / p.path).read_bytes() for p in vault.pages}


def test_the_context_holds_no_substituted_page_and_status_of_no_literal():
    """R-8, R-9: no `Ctx.as_done` page and no identity test or literal in `status_of`."""
    assert (
        "as_done" in inspect.signature(Ctx).parameters
    )  # callers keep the name (SR-14, SR-51, SR-52)
    source = inspect.getsource(Ctx.status_of)
    assert "as_done" not in source and '"done"' not in source and "is self" not in source
    assert "self.as_done" not in inspect.getsource(Ctx)


# ---- the two checks that read the status to ask the evaluator take the hypothetical status from it (R-8, R-9)
#
# `completeness.py` (SCAT-FIELD) and `noedges.py` (SCAT-NOEDGES) used to read the page's status through `status_of`
# and ask `coupling.tier_at` for the tier at it, so the status the evaluator was handed as hypothetical never
# reached them. They now ask the context (`by_status`, `severity`), which hands the evaluator the hypothetical
# status. A spy that makes the evaluator judge at `draft` instead of the top status shows the difference.

NARRATIVE = "narrative/n.md"
NARRATIVE_TEXT = (
    "---\ntype: narrative\nstatus: draft\ntitle: N\ndescription: d\n---\n\nThe desk was busy.\n\n"
    "## Edges told\n\nNothing is recorded yet for [[a]].\n\n"
    "| from | type | to | note |\n|---|---|---|---|\n"
)


@pytest.fixture
def narrative_vault(tmp_path):
    for rel, text in {
        "stakeholder/a.md": "---\ntype: stakeholder\nstatus: done\ntitle: A\ndescription: d\n---\n",
        NARRATIVE: NARRATIVE_TEXT,
    }.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return read_vault(tmp_path)


def rules_of(report, rule):
    return [p for p in report.problems if p.rule == rule]


def test_noedges_is_judged_at_the_status_the_evaluator_substitutes(narrative_vault, spy):
    """SCAT-NOEDGES exists only from the top status: judged as at the top it is there; if the evaluator is made to
    judge at `draft` it is silent, though the context holds the page as hypothetically `done`."""
    assert rules_of(check_page(narrative_vault, NARRATIVE), "SCAT-NOEDGES") == []
    assert len(rules_of(check_page_at_done(narrative_vault, NARRATIVE), "SCAT-NOEDGES")) == 1
    spy(rewrite=coupling.STATUSES.names[1])
    assert rules_of(check_page_at_done(narrative_vault, NARRATIVE), "SCAT-NOEDGES") == []


def test_the_wording_follows_the_status_the_evaluator_substitutes(vault, spy):
    """SCAT-FIELD at the top status words the finding as of a `done` page; judged at `draft` by the evaluator, it
    takes the wording of the rung that tier belongs to."""
    (top,) = rules_of(check_page_at_done(vault, PAGE), "SCAT-FIELD")
    assert (top.severity, top.what) == ("error", "missing on a page with status: done")
    spy(rewrite=coupling.STATUSES.names[1])
    (below,) = rules_of(check_page_at_done(vault, PAGE), "SCAT-FIELD")
    assert (below.severity, below.what) == ("warning", "missing (required once the page is done)")
