"""WP5b D-6 (R-13): the places in SCAT's domain files that read a status, pinned as regression tests of today's behaviour.

The readers are listed in `docs/domain-rules.md`, section "Status readers", each with the test below that holds it.
Nothing here asserts what the behaviour should become: part (c) of the carve-out moves these reads, and these tests
say what must stay the same. The values were recorded from SCAT at the commit this file lands in.

SCAT's checks run through its own API (`check_page`, `check_page_at_done`, `Ctx`) in the scat-tools environment, by
`status_probe.py` (the root environment does not install scat_tools); the probe builds its vaults from SCAT's
fixture helpers and prints JSON. `SCAT_SRC=<dir>` (the `src` of another copy of scat-tools) runs the probe against
that copy: that is how the tests are shown to fail when a reader is changed.
"""

import configparser
import json
import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCAT = ROOT / "packages" / "scat-tools"
PROBE = Path(__file__).with_name("status_probe.py")

PINNED = {
    "as_done": {
        "done": {
            "as_is": [
                ["SCAT-FIELD", "error", "narrative/desk-day.md", "field `description`"],
                ["SCAT-END-NOPAGE", "error", "narrative/desk-day.md", "row 1 cell `to`"],
            ],
            "at_done": [
                ["SCAT-FIELD", "error", "narrative/desk-day.md", "field `description`"],
                ["SCAT-END-NOPAGE", "error", "narrative/desk-day.md", "row 1 cell `to`"],
            ],
        },
        "draft": {
            "as_is": [
                ["SCAT-FIELD", "warning", "narrative/desk-day.md", "field `description`"],
                ["SCAT-END-NOPAGE", "warning", "narrative/desk-day.md", "row 1 cell `to`"],
            ],
            "at_done": [
                ["SCAT-FIELD", "error", "narrative/desk-day.md", "field `description`"],
                ["SCAT-END-NOPAGE", "error", "narrative/desk-day.md", "row 1 cell `to`"],
            ],
        },
        "stub": {
            "as_is": [["SCAT-END-NOPAGE", "warning", "narrative/desk-day.md", "row 1 cell `to`"]],
            "at_done": [
                ["SCAT-FIELD", "error", "narrative/desk-day.md", "field `description`"],
                ["SCAT-END-NOPAGE", "error", "narrative/desk-day.md", "row 1 cell `to`"],
            ],
        },
    },
    "attribution_required": {
        "done": [
            [
                "SCAT-ATTR",
                "error",
                "narrative/desk-day.md",
                "field `attributed_to`",
                "missing on a page with status: done (the vault's attribution mode is `required`)",
            ]
        ],
        "draft": [
            [
                "SCAT-ATTR",
                "warning",
                "narrative/desk-day.md",
                "field `attributed_to`",
                "missing (required once the page is done: the vault's attribution mode is `required`)",
            ]
        ],
        "stub": [
            [
                "SCAT-ATTR",
                "warning",
                "narrative/desk-day.md",
                "field `attributed_to`",
                "missing (required once the page is done: the vault's attribution mode is `required`)",
            ]
        ],
    },
    "carries_status": {
        "affordance": True,
        "concern": True,
        "contributor": True,
        "index": False,
        "link": False,
        "narrative": True,
        "stakeholder": True,
        "technology": True,
    },
    "undeclared_threshold": {"refused": "KeyError", "field": "description"},
    "description_by_status": {
        "concern/bogus": [
            [
                "SCAT-FM-STATUS",
                "error",
                "concern/safe-handling.md",
                "field `status`",
                "`bogus` is not a status",
            ]
        ],
        "concern/done": [
            [
                "SCAT-FIELD",
                "error",
                "concern/safe-handling.md",
                "field `description`",
                "missing on a page with status: done",
            ]
        ],
        "concern/draft": [
            [
                "SCAT-FIELD",
                "warning",
                "concern/safe-handling.md",
                "field `description`",
                "missing (required once the page is done)",
            ]
        ],
        "concern/stub": [],
        "narrative/done": [
            [
                "SCAT-FIELD",
                "error",
                "narrative/desk-day.md",
                "field `description`",
                "missing on a page with status: done",
            ]
        ],
        "narrative/draft": [
            [
                "SCAT-FIELD",
                "warning",
                "narrative/desk-day.md",
                "field `description`",
                "missing (required once the page is done)",
            ]
        ],
        "narrative/stub": [],
    },
    "end_rule_by_status": {
        "bogus": [["SCAT-FM-STATUS", "error", "narrative/desk-day.md", "field `status`"]],
        "done": [["SCAT-END-NOPAGE", "error", "narrative/desk-day.md", "row 1 cell `to`"]],
        "draft": [["SCAT-END-NOPAGE", "warning", "narrative/desk-day.md", "row 1 cell `to`"]],
        "stub": [["SCAT-END-NOPAGE", "warning", "narrative/desk-day.md", "row 1 cell `to`"]],
    },
    "fm_required_by_status": {
        "no-status": [["SCAT-FM-REQUIRED", "error", "concern/safe-handling.md", "field `status`"]],
        "no-title/done": [
            ["SCAT-FM-REQUIRED", "error", "concern/safe-handling.md", "field `title`"]
        ],
        "no-title/draft": [
            ["SCAT-FM-REQUIRED", "error", "concern/safe-handling.md", "field `title`"]
        ],
        "no-title/stub": [
            ["SCAT-FM-REQUIRED", "error", "concern/safe-handling.md", "field `title`"]
        ],
    },
    "linkpage_wording": {"done": [True], "draft": [False], "stub": [False]},
    "noedges_only_from_done": {
        "done": [["SCAT-NOEDGES", "warning", "narrative/desk-day.md", "table"]],
        "draft": [],
        "stub": [],
    },
    "notintable_wording": {
        "done": {
            "problems": [
                ["SCAT-LINK-NOTINTABLE", "error", "narrative/desk-day.md", "link [[staff]]"]
            ],
            "through_draft": [True],
        },
        "draft": {
            "problems": [
                ["SCAT-LINK-NOTINTABLE", "warning", "narrative/desk-day.md", "link [[staff]]"]
            ],
            "through_draft": [False],
        },
        "stub": {
            "problems": [
                ["SCAT-LINK-NOTINTABLE", "warning", "narrative/desk-day.md", "link [[staff]]"]
            ],
            "through_draft": [False],
        },
    },
    "required_from": {
        "affordance": {"description": "done", "status": "stub", "title": "stub", "type": "stub"},
        "concern": {"description": "done", "status": "stub", "title": "stub", "type": "stub"},
        "contributor": {"status": "stub", "title": "stub", "type": "stub"},
        "link": {"narrative": "stub", "node": "stub", "type": "stub"},
        "narrative": {"description": "done", "status": "stub", "title": "stub", "type": "stub"},
        "stakeholder": {"description": "done", "status": "stub", "title": "stub", "type": "stub"},
        "technology": {"description": "done", "status": "stub", "title": "stub", "type": "stub"},
    },
    "severity_function": {
        "by_status": {
            "None": None,
            "bogus": None,
            "done": "SCAT-END-NOPAGE",
            "draft": "SCAT-END-NOPAGE",
            "stub": "SCAT-END-NOPAGE",
        },
        "fixed": {
            "SCAT-CAP": ["warning"],
            "SCAT-FM-REQUIRED": ["error"],
            "SCAT-NOEDGES": ["warning"],
        },
        "graded": {
            "None": ["warning"],
            "bogus": ["warning"],
            "done": ["error"],
            "draft": ["warning"],
            "stub": ["warning"],
        },
        "marker": "by status",
        "rules": [
            "SCAT-ATTR",
            "SCAT-END-NOLINK",
            "SCAT-END-NOPAGE",
            "SCAT-END-NOTNODE",
            "SCAT-FIELD",
            "SCAT-LINK-NOTINTABLE",
            "SCAT-STATEMENT",
            "SCAT-TABLE-HEADER",
            "SCAT-TABLE-LAYERS",
            "SCAT-TABLE-ROW",
            "SCAT-TABLE-TYPE",
        ],
        "status_of": {
            "None": None,
            "bogus": None,
            "done": "done",
            "draft": "draft",
            "stub": "stub",
        },
        "status_of_as_done": {
            "None": "done",
            "bogus": "done",
            "done": "done",
            "draft": "done",
            "stub": "done",
        },
        "unknown_file": "warning",
    },
    "status_value_set": {
        "Done": [
            [
                "SCAT-FM-STATUS",
                "error",
                "concern/safe-handling.md",
                "field `status`",
                "`Done` is not a status",
            ]
        ],
        "bogus": [
            [
                "SCAT-FM-STATUS",
                "error",
                "concern/safe-handling.md",
                "field `status`",
                "`bogus` is not a status",
            ]
        ],
        "drfat": [
            [
                "SCAT-FM-STATUS",
                "error",
                "concern/safe-handling.md",
                "field `status`",
                "`drfat` is not a status",
            ]
        ],
        "statuses": ["stub", "draft", "done"],
    },
    "tbox_view_reads": {
        "from_done": 5,
        "from_stub": 21,
        "order": ["`stub` → `draft` → `done`"],
        "thresholds": ["from `done`", "from `stub`"],
    },
}


@pytest.fixture(scope="module")
def probe(tmp_path_factory):
    env = dict(os.environ)
    if "SCAT_SRC" in env:
        env["PYTHONPATH"] = env["SCAT_SRC"]
    scratch = tmp_path_factory.mktemp("status-probe")
    cmd = ["uv", "run", "--frozen", "--package", "scat-tools", "python", str(PROBE)]
    cmd += ["--scratch", str(scratch)]
    done = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stderr
    return json.loads(done.stdout)


def coupling_sections() -> dict[str, dict[str, str]]:
    """The sections of SCAT's `coupling.ini`, as written."""
    cp = configparser.ConfigParser(interpolation=None, delimiters=("=",), comment_prefixes=("#",))
    cp.optionxform = str
    cp.read_string((SCAT / "src/scat_tools/coupling.ini").read_text(encoding="utf-8"))
    return {s: dict(cp[s]) for s in cp.sections()}


def declared_thresholds() -> dict[str, str]:
    """The threshold of each field as `coupling.ini` declares it (it was `scat:requiredFrom` in scat.ttl)."""
    return {
        s["field"]: s["from"]
        for s in coupling_sections().values()
        if s.get("kind") == "threshold" and "field" in s
    }


# ---- fields required from a status: the declared threshold (CC-3)


def test_required_from_table(probe):
    """SR tbox.py `required_from`, coupling.ini thresholds: each required field's threshold, by page type."""
    assert probe["required_from"] == PINNED["required_from"]
    assert declared_thresholds() == {
        "type": "stub",
        "status": "stub",
        "title": "stub",
        "description": "done",
        "narrative": "stub",
        "node": "stub",
        # the four optional fields carry the status the TBox gave a field with no threshold, now declared
        "claim_type": "done",
        "kind": "done",
        "attributed_to": "done",
        "broader": "done",
    }


def test_five_fields_required_from_the_least_status_are_degenerate(probe):
    """type, status, title, narrative, node are required from `stub`, the least status: in force at every status."""
    least = {
        f for fields in probe["required_from"].values() for f, s in fields.items() if s == "stub"
    }
    assert least == {"type", "status", "title", "narrative", "node"}
    assert len(least) == 5


def test_one_field_is_required_from_above_the_least_status(probe):
    above = {
        f for fields in probe["required_from"].values() for f, s in fields.items() if s != "stub"
    }
    assert above == {"description"}
    assert {t for t, fields in probe["required_from"].items() if "description" in fields} == {
        "affordance",
        "concern",
        "narrative",
        "stakeholder",
        "technology",
    }


def test_an_undeclared_threshold_has_no_default(probe):
    """A field with no declared threshold is refused, not required from the top status (tbox.py `_field`)."""
    assert probe["undeclared_threshold"] == PINNED["undeclared_threshold"]


def test_fm_required_fires_at_every_status(probe):
    """SCAT-FM-REQUIRED (frontmatter.py: fields required from `stub`): a missing title is an error at each status;
    a missing status is an error whatever the status would have been."""
    assert probe["fm_required_by_status"] == PINNED["fm_required_by_status"]


# ---- `description`: required from the top status, silent at the least (CC-3, CC-8)


def test_description_required_from_the_top_status(probe):
    """SCAT-FIELD (completeness.py): missing `description` is an error at `done`, a warning at `draft`, with the
    wording of each."""
    got = probe["description_by_status"]
    assert got == PINNED["description_by_status"]
    for kind in ("concern", "narrative"):
        assert got[f"{kind}/done"][0][1] == "error"
        assert got[f"{kind}/draft"][0][1] == "warning"


def test_a_bad_status_is_not_judged_for_description(probe):
    """completeness.py: a page whose status is missing or invalid (`status_of` is None) is not judged by SCAT-FIELD;
    only the status error is reported."""
    assert [p[0] for p in probe["description_by_status"]["concern/bogus"]] == ["SCAT-FM-STATUS"]


def test_description_silent_at_the_least_status(probe):
    """A `stub` is silent about a field it has not reached (completeness.py: the `stub` continue)."""
    assert probe["description_by_status"]["concern/stub"] == []
    assert probe["description_by_status"]["narrative/stub"] == []


# ---- judge a page as it would stand at `done` (CC-5)


def test_as_done_substitution(probe):
    """`check_page_at_done` reads the status as `done` whatever the page says (ctx.py `status_of`, `as_done`)."""
    got = probe["as_done"]
    assert got == PINNED["as_done"]
    for s in ("stub", "draft", "done"):
        assert {p[1] for p in got[s]["at_done"]} == {"error"}
    assert got["done"]["at_done"] == got["done"]["as_is"]


# ---- by-status grading (CC-4)


def test_by_status_rules_are_the_eleven(probe):
    sev = probe["severity_function"]
    assert sev["marker"] == "by status"
    assert sev["rules"] == PINNED["severity_function"]["rules"]
    assert len(sev["rules"]) == 11


def test_by_status_grading(probe):
    """`Ctx.severity`: a warning until the page is `done`, an error at `done`; a page with a missing or invalid
    status, or an unknown file, gets a warning; a rule not marked by status keeps its fixed severity."""
    sev = probe["severity_function"]
    assert sev["graded"] == {
        "stub": ["warning"],
        "draft": ["warning"],
        "done": ["error"],
        "bogus": ["warning"],
        "None": ["warning"],
    }
    assert sev["unknown_file"] == "warning"
    assert sev["fixed"] == {
        "SCAT-CAP": ["warning"],
        "SCAT-FM-REQUIRED": ["error"],
        "SCAT-NOEDGES": ["warning"],
    }


def test_by_status_grading_through_a_check(probe):
    """The same grading seen in a report: SCAT-END-NOPAGE at each status."""
    assert probe["end_rule_by_status"] == PINNED["end_rule_by_status"]


def test_by_status_gate_skips_a_bad_status(probe):
    """`Ctx.by_status`: a page whose status is missing or invalid is not judged by a by-status rule (only the
    status error is reported); `status_of` answers None for it."""
    sev = probe["severity_function"]
    assert sev["by_status"] == {
        "stub": "SCAT-END-NOPAGE",
        "draft": "SCAT-END-NOPAGE",
        "done": "SCAT-END-NOPAGE",
        "bogus": None,
        "None": None,
    }
    assert sev["status_of"] == {
        "stub": "stub",
        "draft": "draft",
        "done": "done",
        "bogus": None,
        "None": None,
    }
    assert probe["end_rule_by_status"]["bogus"] == [
        ["SCAT-FM-STATUS", "error", "narrative/desk-day.md", "field `status`"]
    ]


def test_status_of_as_done(probe):
    """With `as_done` set to the page, `status_of` is `done` for any status, even a missing or invalid one."""
    assert set(probe["severity_function"]["status_of_as_done"].values()) == {"done"}


def test_declared_by_status_behaviour(probe):
    """coupling.ini declares, on rules, twelve laws, each from `done`: eleven ladders (the rules graded by status,
    SCAT-FIELD among them) and one threshold, the rule that exists only from `done` (SCAT-NOEDGES)."""
    secs = coupling_sections()
    ladders = sorted(s["constraint"] for s in secs.values() if s.get("kind") == "ladder")
    assert ladders == probe["severity_function"]["rules"]
    assert all(
        s["rungs"].split(",")[-1].strip().startswith("done:") for s in secs.values() if "rungs" in s
    )
    only_from = [
        (s["constraint"], s["from"])
        for s in secs.values()
        if s.get("kind") == "threshold"
        and not s["constraint"].startswith("field:")
        and s["constraint"] not in ladders
    ]
    assert only_from == [("SCAT-NOEDGES", "done")]


# ---- the rule that applies only from the top status (CC-3)


def test_noedges_applies_only_from_done(probe):
    got = probe["noedges_only_from_done"]
    assert got == PINNED["noedges_only_from_done"]
    assert got["stub"] == [] and got["draft"] == []
    assert [p[:2] for p in got["done"]] == [["SCAT-NOEDGES", "warning"]]


# ---- wording and fix steps that follow status (PC-14, the `done` refusal)


def test_wording_follows_status(probe):
    """The message and the fix of a by-status rule name `done` differently below it: SCAT-FIELD and SCAT-ATTR
    (the tail and the choice of fix), the fix steps of SCAT-LINK-NOTINTABLE (`around_lock`) and SCAT-LINKPAGE."""
    assert probe["attribution_required"] == PINNED["attribution_required"]
    assert probe["notintable_wording"] == PINNED["notintable_wording"]
    assert probe["linkpage_wording"] == PINNED["linkpage_wording"]


# ---- reads of the status vocabulary and of which types carry a status (X_P placement)


def test_status_value_set(probe):
    """SCAT-FM-STATUS judges the status field against `TBOX.statuses`, in order stub, draft, done."""
    assert probe["status_value_set"] == PINNED["status_value_set"]


def test_tbox_view_prints_the_thresholds_and_the_order(probe):
    assert probe["tbox_view_reads"] == PINNED["tbox_view_reads"]


def test_carries_status(probe):
    """Which page types carry a status (`NO_STATUS_TYPES`, `carries_status`): all but index and link."""
    assert probe["carries_status"] == PINNED["carries_status"]
