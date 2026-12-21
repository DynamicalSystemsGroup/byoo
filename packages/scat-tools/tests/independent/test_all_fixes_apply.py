"""Every option of every fix of every seeded defect, applied from its data to a copy of the vault: the edits must
find their text where they say it is (machine interface, 'Fixes'), and the fix must clear its message and create no
other. Options of kind advisory or manual carry no edits and are skipped; author slots are filled."""

import pytest
from indep_kit import FixError, apply_option, check_fix_clears, options_of
from test_seeded_defects import SEEDS

SLOTS = {
    "<node you choose>": "borrowers",
    "<one sentence you write>": "A sentence.",
    "<heading you choose>": "Told edges",
    "<number you choose>": "9",
}


@pytest.mark.parametrize("fn,st,allow", SEEDS)
def test_every_fix_of_every_seed_applies_and_clears(make_base, tmp_factory, fn, st, allow):
    v = make_base(st)
    fn(v, st)
    before = v.check()
    failures = []
    for p in before:
        if p.rule == "SCAT-CAP-CONFIG":
            continue  # the slot is the author's number, and the file is rewritten whole: covered by its own test
        failures += check_fix_clears(v, tmp_factory, p, before, SLOTS, no_other=False)
    assert not failures, "\n".join(failures)


# WP49-R5: a fix adds no error of its own. A fix can only expose what the page already was: the next rule in the
# chain then speaks once, with its own fix. Each exposure is named here with its reason; any other new error fails.
EXPOSES = {
    (
        "SCAT-FM-STATUS",
        "SCAT-FIELD",
    ): "`status: done` judges the page as done: a missing description shows",
    (
        "SCAT-LINK-DANGLING-BODY",
        "SCAT-LINK-NOTINTABLE",
    ): "the link now reaches a node page the table does not end at",
    ("SCAT-TABLE-TYPE", "SCAT-LINK-NOTINTABLE"): "the row held the only end the account links",
    ("SCAT-TABLE-LAYERS", "SCAT-LINK-NOTINTABLE"): "the row held the only end the account links",
    (
        "SCAT-ATTR-LINK",
        "SCAT-ATTR",
    ): "the only entry dropped leaves `required` mode with nobody named",
}


def _error_counts(problems, files):
    out: dict[str, int] = {}
    for p in problems:
        if p.severity == "error" and p.file in files:
            out[p.rule] = out.get(p.rule, 0) + 1
    return out


@pytest.mark.parametrize("fn,st,allow", SEEDS)
def test_no_fix_adds_an_error_but_a_named_exposure(make_base, tmp_factory, fn, st, allow):
    v = make_base(st)
    fn(v, st)
    before = v.check()
    existing = set(v.snapshot())
    slots = {**SLOTS, "<a contributor page you link>": "ada-quill"}
    failures = []
    for p in before:
        if p.rule == "SCAT-CAP-CONFIG":
            continue  # the slot is the author's number and the file is rewritten whole: its own tests cover it
        for n, option in enumerate(options_of(p), start=1):
            if not option.get("edits") and not option.get("command"):
                continue
            copy = v.copy_to(tmp_factory())
            try:
                apply_option(copy, option, slots)
            except FixError as boom:
                if "SCAT-DONE-REFUSED" in str(boom):
                    continue  # the guard of `done` refused: nothing was written
                raise
            was = _error_counts(before, existing)
            now = _error_counts(copy.check(), existing)
            for rule, count in now.items():
                if rule != p.rule and count > was.get(rule, 0) and (p.rule, rule) not in EXPOSES:
                    failures.append(f"{p.rule} option {n}: adds an error of {rule}")
    assert not failures, "\n".join(failures)
