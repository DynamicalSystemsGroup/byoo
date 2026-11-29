"""SCAT-LINK-DANGLING-BODY, SCAT-CAP and SCAT-CAP-CONFIG. Test names carry the rule id."""

import pytest
from helpers import (
    ACCOUNT,
    DESK,
    DESK_ROWS,
    choose,
    doc,
    msg,
    narrative,
    report_of,
    row,
    rules_of,
    seeded,
    stub,
)

C = "concern/safe-handling.md"
LINE = 8  # the first body line of a page made by `doc` with a body that starts with a blank line
TYPES = ("stakeholder", "concern", "affordance", "technology", "narrative")
ARTICLE = {
    "affordance": "an affordance",
    "concern": "a concern",
    "stakeholder": "a stakeholder",
    "narrative": "a narrative",
    "technology": "a technology",
}


def body(text):
    return {C: doc("concern", "Safe handling", body=f"\n{text}\n")}


def dangling(target, reason, *fix, file=C, line=LINE, link=None):
    return msg(
        f"error [SCAT-LINK-DANGLING-BODY] {file}:{line} link [[{target}]]: does not reach a page ({reason})",
        *fix,
    )


def stubs(name, keys=TYPES):
    return [f"run {stub(name, k)} to create {ARTICLE[k]} page" for k in keys]


def drop(literal, shown, line=LINE):
    return f"on line {line} replace `{literal}` with `{shown}` to keep the words and drop the link"


# SCAT-LINK-DANGLING-BODY


def test__scat_link_dangling_body__a_name_no_row_end_names_offers_the_five_types(make_vault):
    seeded(
        make_vault,
        body("See [[ghost]]."),
        dangling(
            "ghost", "no page is named ghost", *choose(*stubs("ghost"), drop("[[ghost]]", "ghost"))
        ),
    )


@pytest.mark.parametrize("status", ["stub", "draft", "done"])
def test__scat_link_dangling_body__links_are_checked_at_every_status(make_vault, status):
    page = doc("concern", "Safe handling", status=status, body="\nSee [[ghost]].\n")
    r = report_of(make_vault, {C: page})
    assert rules_of(r) == ["SCAT-LINK-DANGLING-BODY"] and r.problems[0].severity == "error"
    assert not r.ok


def test__scat_link_dangling_body__a_name_a_row_end_names_offers_the_layer_that_row_fixes(
    make_vault,
):
    rows = (*DESK_ROWS, row("holds", "borrowers", "ghost"))
    files = {**body("See [[ghost]]."), DESK: narrative(rows=rows)}
    r = report_of(make_vault, files)
    assert [(p.rule, p.file) for p in r.problems] == [
        ("SCAT-LINK-DANGLING-BODY", C),
        ("SCAT-END-NOPAGE", DESK),
    ]
    assert r.problems[0].render() == dangling(
        "ghost",
        "no page is named ghost",
        *choose(*stubs("ghost", ["concern"]), drop("[[ghost]]", "ghost")),
    )


def test__scat_link_dangling_body__a_name_two_row_ends_name_in_two_layers_offers_both(make_vault):
    rows = (
        *DESK_ROWS,
        row("holds", "borrowers", "ghost"),
        row("is provided by", "ghost", "booking-app"),
    )
    r = report_of(make_vault, {**body("See [[ghost]]."), DESK: narrative(rows=rows)})
    assert r.problems[0].render() == dangling(
        "ghost",
        "no page is named ghost",
        *choose(*stubs("ghost", ["affordance", "concern"]), drop("[[ghost]]", "ghost")),
    )


def test__scat_link_dangling_body__near_match_comes_first(make_vault):
    seeded(
        make_vault,
        body("See [[safe-handlin]]."),
        dangling(
            "safe-handlin",
            "no page is named safe-handlin",
            *choose(
                f"on line {LINE} replace `[[safe-handlin]]` with `[[safe-handling]]`",
                *stubs("safe-handlin"),
                drop("[[safe-handlin]]", "safe-handlin"),
            ),
        ),
    )


def test__scat_link_dangling_body__wrong_case_is_variant_c_and_replaces_with_the_derived_name(
    make_vault,
):
    seeded(
        make_vault,
        body("See [[Safe-Handling]]."),
        dangling(
            "Safe-Handling",
            "Safe-Handling is not a legal page name: it contains `S`, outside a-z, 0-9 and -",
            *choose(
                f"on line {LINE} replace `[[Safe-Handling]]` with `[[safe-handling]]`",
                drop("[[Safe-Handling]]", "Safe-Handling"),
            ),
        ),
    )


def test__scat_link_dangling_body__illegal_name_with_no_page_replaces_then_stubs(make_vault):
    seeded(
        make_vault,
        body("See [[Safety briefing]]."),
        dangling(
            "Safety briefing",
            "Safety briefing is not a legal page name: it contains `S`, outside a-z, 0-9 and -",
            *choose(
                *[
                    f"on line {LINE} replace `[[Safety briefing]]` with `[[safety-briefing]]`, then "
                    f"{s}"
                    for s in stubs("safety-briefing")
                ],
                drop("[[Safety briefing]]", "Safety briefing"),
            ),
        ),
    )


def test__scat_link_dangling_body__a_derived_name_that_is_a_page_is_a_plain_replacement(make_vault):
    seeded(
        make_vault,
        body("See [[Careful keeping]]."),
        dangling(
            "Careful keeping",
            "Careful keeping is not a legal page name: it contains `C`, outside a-z, 0-9 and -",
            *choose(
                f"on line {LINE} replace `[[Careful keeping]]` with `[[careful-keeping]]`",
                drop("[[Careful keeping]]", "Careful keeping"),
            ),
        ),
    )


def test__scat_link_dangling_body__non_latin_name_needs_a_hand_choice(make_vault):
    seeded(
        make_vault,
        body("See [[Привет]]."),
        dangling(
            "Привет",
            "Привет is not a legal page name: it contains `П`, outside a-z, 0-9 and -",
            "Fix: " + drop("[[Привет]]", "Привет"),
            "choose a legal page name by hand (page contracts section 2), then write the link with it",
        ),
    )


def test__scat_link_dangling_body__file_without_type_is_variant_b(make_vault):
    files = {**body("See [[notes]]."), "notes.md": "no type\n"}
    seeded(
        make_vault,
        files,
        dangling(
            "notes",
            "notes.md exists but has no `type`, so it is not a page",
            *choose(
                *[
                    "put these lines in a block between two `---` lines at the very top of notes.md: "
                    f'`type: {k}`, `status: stub`, `title: "Notes"`'
                    for k in TYPES
                ],
                drop("[[notes]]", "notes"),
            ),
        ),
    )


def test__scat_link_dangling_body__file_with_frontmatter_but_no_type_lists_the_missing_keys(
    make_vault,
):
    files = {**body("See [[notes]]."), "notes.md": "---\ntitle: Notes\n---\n"}
    r = report_of(make_vault, files)
    (p,) = r.problems
    assert (
        "add these lines to the frontmatter of notes.md: `type: concern`, `status: stub`" in p.fix
    )
    assert '`title: "Notes"`' not in p.fix  # the key it has stays


def test__scat_link_dangling_body__stakeholder_at_the_cap_still_offers_the_stakeholder_option(
    make_vault,
):
    files = {**body("See [[ghost]]."), "stakeholder/third.md": doc("stakeholder", "Third")}
    r = report_of(make_vault, files)
    (p,) = [x for x in r.problems if x.rule == "SCAT-LINK-DANGLING-BODY"]
    assert [o.text for o in p.fix_data.options] == [*stubs("ghost"), drop("[[ghost]]", "ghost")]
    assert "cap" not in p.fix  # a cap withholds nothing


def test__scat_link_dangling_body__stakeholder_under_the_cap_offers_the_stakeholder_option(
    make_vault,
):
    (p,) = report_of(make_vault, body("See [[ghost]].")).problems
    assert any("--type stakeholder" in o.text for o in p.fix_data.options)


def test__scat_link_dangling_body__a_link_in_a_note_cell_is_a_body_link(make_vault):
    rows = (*DESK_ROWS, row("holds", "staff", "quick-checkout", "See [[ghost]]"))
    r = report_of(make_vault, {DESK: narrative(rows=rows)})
    assert [(p.rule, p.file, p.line) for p in r.problems] == [("SCAT-LINK-DANGLING-BODY", DESK, 19)]


def test__scat_link_dangling_body__a_row_end_is_graded_by_the_end_rule_and_not_this_one(make_vault):
    rows = (*DESK_ROWS, row("holds", "staff", "ghost"))
    assert rules_of(report_of(make_vault, {DESK: narrative(rows=rows)})) == ["SCAT-END-NOPAGE"]


def test__scat_link_dangling_body__links_in_a_table_with_a_malformed_header_are_body_links(
    make_vault,
):
    page = narrative(status="draft").replace(
        "| from | type | to | note |", "| from | kind | to | note |"
    )
    page = page.replace("[[safe-handling]] | |", "[[ghost]] | |")
    r = report_of(make_vault, {DESK: page})
    assert rules_of(r) == ["SCAT-TABLE-HEADER", "SCAT-LINK-DANGLING-BODY"]


@pytest.mark.parametrize(
    "text",
    [
        "[[photo.png]]",
        "[[v1.2-notes]]",
        "[[#Heading]]",
        "[[folder/file]]",
        "`[[ghost]]`",
        "[[^blk]]",
        "[ghost](ghost)",
    ],
)
def test__scat_link_dangling_body__names_that_are_not_page_links_give_none(make_vault, text):
    seeded(make_vault, body(f"See {text}."))


def test__scat_link_dangling_body__a_link_in_a_fenced_code_block_gives_none(make_vault):
    seeded(make_vault, body("```\n[[ghost]]\n```"))


def test__scat_link_dangling_body__block_reference_names_the_page_before_the_caret(make_vault):
    r = report_of(make_vault, body("See [[ghost^abc123]]."))
    assert [p.where for p in r.problems] == ["link [[ghost]]"]
    assert r.problems[0].fix_data.options[-1].edits[0].find == "[[ghost^abc123]]"


def test__scat_link_dangling_body__an_alias_is_kept_by_a_replacement_and_a_drop_keeps_the_alias_words(
    make_vault,
):
    r = report_of(make_vault, body("See [[safe-handlin|the briefing]]."))
    (p,) = r.problems
    first, *_, last = p.fix_data.options
    assert first.edits[0].find == "[[safe-handlin|the briefing]]"
    assert first.edits[0].replace == "[[safe-handling|the briefing]]"
    assert last.edits[0].replace == "the briefing"
    assert (first.edits[0].line, first.edits[0].column) == (LINE, 5)


def test__scat_link_dangling_body__same_link_twice_on_a_line_is_one_message_with_a_count(
    make_vault,
):
    r = report_of(make_vault, body("See [[ghost]] and [[ghost]]."))
    assert len(r.problems) == 1 and r.problems[0].repeat == 2
    assert "(x2)" in r.problems[0].render().split("\n")[0]


# SCAT-CAP and SCAT-CAP-CONFIG

UPPER = (
    ". A cap is an upper bound and a planning figure, not a target: fewer nodes is better, and "
    "nobody adds nodes to reach a cap"
)
CAP_HEAD = (
    "warning [SCAT-CAP] scat.toml field `caps.{layer}`: the vault holds {n} {layer} pages, over the "
    "cap of {cap}: {names}" + UPPER
)
CAP_FIX = choose(
    "cluster {k} stakeholder(s) into the others, by shared standpoint: move their standpoints into another "
    "stakeholder's `description`, change every link to them to point at that stakeholder, and delete those pages",
    "or, only if the plan allows more stakeholders, write `stakeholder = {n}` under `[caps]` in scat.toml "
    "(the cap protects against identifying individuals, a cap is a planning figure, and the organiser "
    "revisits it with the plan)",
)
CAP_FIX_OTHER = choose(
    "synthesise {k} {layer} page(s) into the others, by what they share: move what they say into another "
    "{layer} page's `description`, change every link to them to point at that page, and delete those pages",
    "or, only if the plan allows more {layer} pages, write `{layer} = {n}` under `[caps]` in scat.toml "
    "(a cap is a planning figure, and the organiser revisits it with the plan)",
)


def cap_message(n, cap, names, layer="stakeholder"):
    fixes = CAP_FIX if layer == "stakeholder" else CAP_FIX_OTHER
    fix = [line.format(k=n - cap, n=n, layer=layer) for line in fixes]
    return msg(CAP_HEAD.format(n=n, cap=cap, names=names, layer=layer), *fix)


STAKEHOLDERS = {
    f"stakeholder/g-{n}.md": doc("stakeholder", f"Stakeholder {n}") for n in ("one", "two")
}  # with the two: 4


def caps(**entries):
    body_ = "".join(f"{k} = {v}\n" for k, v in entries.items())
    return {"scat.toml": f"attribution = 'disallowed'\n\n[caps]\n{body_}"}


def test__scat_cap__four_stakeholders_over_a_cap_of_three(make_vault):
    seeded(make_vault, STAKEHOLDERS, cap_message(4, 3, "borrowers, g-one, g-two, staff"))


def test__scat_cap__a_stub_stakeholder_still_counts(make_vault):
    files = {
        "stakeholder/third.md": doc("stakeholder", "Third", status="stub", description=None),
        **STAKEHOLDERS,
    }
    files.pop("stakeholder/g-two.md")
    seeded(make_vault, files, cap_message(4, 3, "borrowers, g-one, staff, third"))


def test__scat_cap__at_the_cap_gives_none(make_vault):
    seeded(make_vault, {"stakeholder/third.md": doc("stakeholder", "Third")})


def test__scat_cap__a_concern_over_its_cap_is_one_warning(make_vault):
    seeded(
        make_vault,
        caps(stakeholder=3, concern=2),
        cap_message(3, 2, "careful-keeping, quick-checkout, safe-handling", "concern"),
    )


@pytest.mark.parametrize(
    ("layer", "extra"),
    [
        ("stakeholder", {"stakeholder/third.md": doc("stakeholder", "Third")}),
        ("concern", {"concern/extra.md": doc("concern", "Extra")}),
        ("affordance", {"affordance/extra.md": doc("affordance", "Extra")}),
        ("technology", {"technology/extra.md": doc("technology", "Extra")}),
    ],
)
def test__scat_cap__every_layer_has_a_cap_and_a_warning_at_every_status(make_vault, layer, extra):
    for status in ("stub", "draft", "done"):
        files = {
            **caps(**{layer: 1}),
            **extra,
            f"{layer}/extra-two.md": doc(layer, "Two", status=status),
        }
        r = report_of(make_vault, files)
        mine = [p for p in r.problems if p.rule == "SCAT-CAP"]
        assert [(p.severity, p.where) for p in mine] == [("warning", f"field `caps.{layer}`")]
        assert "over the cap of 1" in mine[0].what and "planning figure" in mine[0].what
        assert [p.severity for p in r.problems] == ["warning"] * len(r.problems)
        assert r.ok  # a cap never blocks


def test__scat_cap__two_layers_over_their_caps_are_two_warnings(make_vault):
    r = report_of(make_vault, caps(stakeholder=1, concern=1))
    assert [(p.rule, p.where) for p in r.problems] == [
        ("SCAT-CAP", "field `caps.concern`"),
        ("SCAT-CAP", "field `caps.stakeholder`"),
    ]


def test__scat_cap__a_layer_with_no_cap_gets_no_warning(make_vault):
    r = report_of(make_vault, caps(stakeholder=3))
    assert rules_of(r) == []  # concerns, affordances and technologies have no cap here


def test__scat_cap__runs_at_page_scope_for_a_node_page_and_not_for_a_narrative(make_vault):
    from scat_tools.checks import check_page

    v = vault_with(make_vault, STAKEHOLDERS)
    assert rules_of(check_page(v, "stakeholder/staff.md")) == ["SCAT-CAP"]
    assert rules_of(check_page(v, "concern/safe-handling.md")) == ["SCAT-CAP"]
    assert rules_of(check_page(v, DESK)) == []


def vault_with(make_vault, files):
    from helpers import vault

    return vault(make_vault, files)


CONFIG_HEAD = "error [SCAT-CAP-CONFIG] scat.toml field `caps.{layer}`: {what}"


def config_fix(verb, pages=2, layer="stakeholder"):
    least = f", so choose at least {pages}" if pages >= 1 else ""
    where = "" if verb.startswith("create") else " in `[caps]` in scat.toml"
    return (
        f"Fix: {verb} `{layer} = <number you choose>` (author){where}; choose a whole "
        f"number of 1 or more (the vault has {pages} {layer} pages now{least})"
    )


def toml_repair_fix(pages=2, layer="stakeholder"):
    least = f", so choose at least {pages}" if pages >= 1 else ""
    return (
        "Fix: repair scat.toml by hand where the parser stopped (line and column are in the message) so that "
        "it is valid TOML; then run the check again, which names any cap that is still unusable; a cap is "
        f"`{layer} = <number you choose>` under `[caps]`, and choose a whole number of 1 or more (the vault "
        f"has {pages} {layer} pages now{least})"
    )


def test__scat_cap_config__file_missing(make_vault):
    seeded(
        make_vault,
        {},
        msg(
            CONFIG_HEAD.format(layer="stakeholder", what="the file is missing"),
            config_fix("create scat.toml with a `[caps]` table holding the line"),
        ),
        remove=("scat.toml",),
    )


def test__scat_cap_config__invalid_toml(make_vault):
    r = report_of(make_vault, {"scat.toml": "[caps]\nstakeholder = \n"})
    (p,) = r.problems
    assert p.rule == "SCAT-CAP-CONFIG" and p.what.startswith("the file is not valid TOML: ")
    assert p.fix == toml_repair_fix()


def test__scat_cap_config__a_cap_is_optional_so_a_missing_key_or_table_is_no_problem(make_vault):
    for text in ("attribution = 'disallowed'\nother = 1\n", "attribution = 'disallowed'\n[caps]\n"):
        seeded(make_vault, {"scat.toml": text})
    seeded(make_vault, caps(concern=5))  # only some of the four layers has an entry


@pytest.mark.parametrize("written", ['"three"', "0", "2.5", "3.0", "-1", "true"])
def test__scat_cap_config__bad_value_is_replaced(make_vault, written):
    seeded(
        make_vault,
        {"scat.toml": f"attribution = 'disallowed'\n\n[caps]\nstakeholder = {written}\n"},
        msg(
            CONFIG_HEAD.format(
                layer="stakeholder",
                what=f"the value `{written}` is not a TOML integer of 1 or more",
            ),
            config_fix(f"replace the line `stakeholder = {written}` under `[caps]` with"),
        ),
    )


@pytest.mark.parametrize(("layer", "pages"), [("concern", 3), ("affordance", 2), ("technology", 1)])
def test__scat_cap_config__an_unusable_entry_of_any_layer_is_reported_for_that_layer(
    make_vault, layer, pages
):
    seeded(
        make_vault,
        caps(stakeholder=3, **{layer: "0"}),
        msg(
            CONFIG_HEAD.format(
                layer=layer, what="the value `0` is not a TOML integer of 1 or more"
            ),
            config_fix(f"replace the line `{layer} = 0` under `[caps]` with", pages, layer),
        ),
    )


def test__scat_cap_config__caps_that_is_not_a_table_is_one_message(make_vault):
    r = report_of(make_vault, {"scat.toml": "attribution = 'disallowed'\ncaps = 3\n"})
    (p,) = r.problems
    assert (p.rule, p.where, p.what) == (
        "SCAT-CAP-CONFIG",
        "field `caps.stakeholder`",
        "the value `3` is not a TOML integer of 1 or more",
    )


def test__scat_cap_config__no_stakeholders_drops_the_at_least_clause(make_vault):
    r = report_of(
        make_vault,
        {"scat.toml": "attribution = 'disallowed'\n\n[caps]\nstakeholder = 0\n"},
        remove=[p for p in base_files() if p.startswith("stakeholder/")]
        + [DESK, "narrative/kiosk-pitch.md"],
    )
    (p,) = r.problems
    assert p.fix.endswith("(the vault has 0 stakeholder pages now)")


def base_files():
    from helpers import base

    return base()


def test__scat_link_dangling_body__two_links_on_one_line_are_listed_in_position_order(make_vault):
    r = report_of(make_vault, body("[[zeta]] then [[alpha]]."))
    assert [p.where for p in r.problems] == ["link [[zeta]]", "link [[alpha]]"]


# A name in plain text is not a link and nothing suggests one; a `link_suggestions` line in `scat.toml` is no error


def test__a_name_in_plain_text_gets_no_message_and_a_link_suggestions_line_is_no_error(make_vault):
    files = {DESK: narrative(account=ACCOUNT + "\nThe volunteers gave a Briefing first.\n")}
    for line in ("", "link_suggestions = true\n", "link_suggestions = 'yes'\n"):
        text = {
            "scat.toml": "attribution = 'disallowed'\n" + line + "\n[caps]\nstakeholder = 3\n",
            **files,
        }
        assert rules_of(report_of(make_vault, text)) == []
