"""WP5b R-10: a malformed declaration is refused when the registry is loaded, with the reason, the place and
what was required. One broken fixture per reason."""

from pathlib import Path

import pytest

from byoo.domain import DeclarationError, load_domain, load_registry, parse_declarations

DATA = Path(__file__).resolve().parent / "data"
SHELF = "https://example.org/shelf#"
TIERS = ("advisory", "strict")


@pytest.fixture(scope="module")
def shelf():
    from rdflib import Namespace

    return load_domain(DATA / "shelf.ttl", Namespace(SHELF))


def good(**over):
    rule = {
        "kind": "field-presence",
        "tier": "strict",
        "sense": "hard",
        "types": ["book"],
        "fields": ["title"],
    }
    rule.update(over)
    return {k: v for k, v in rule.items() if v is not None}


def refusal(shelf, rule, exceptions=None):
    decl = {"rules": {"R-1": rule}}
    if exceptions is not None:
        decl["exceptions"] = exceptions
    with pytest.raises(DeclarationError) as e:
        load_registry(decl, shelf, tiers=TIERS)
    return e.value


def only(err):
    assert len(err.refusals) == 1, err.refusals
    return err.refusals[0]


def test_a_good_declaration_loads(shelf):
    reg = load_registry({"rules": {"R-1": good()}}, shelf, tiers=TIERS)
    assert list(reg.rules) == ["R-1"]


def test_an_undeclared_type_is_refused(shelf):
    r = only(refusal(shelf, good(types=["magazine"], fields=None)))
    assert "R-1" in r.place and "types" in r.place
    assert "magazine" in r.reason
    assert "declared record type" in r.required


def test_an_undeclared_field_is_refused(shelf):
    r = only(refusal(shelf, good(fields=["isbn"])))
    assert "R-1" in r.place and "fields" in r.place
    assert "isbn" in r.reason and "book" in r.reason
    assert "field declared by" in r.required


def test_a_field_not_declared_by_every_named_type_is_refused(shelf):
    r = only(refusal(shelf, good(types=["book", "reader"], fields=["genre"])))
    assert "reader" in r.reason


def test_fields_without_a_type_are_refused(shelf):
    r = only(refusal(shelf, good(types=None)))
    assert "fields" in r.place and "no type" in r.reason


def test_an_undeclared_edge_type_is_refused(shelf):
    r = only(refusal(shelf, good(kind="edge-ends", types=None, fields=None, edge_types=["owns"])))
    assert "edge_types" in r.place and "owns" in r.reason


def test_a_kind_outside_dc10_with_no_recorded_exception_is_refused(shelf):
    r = only(refusal(shelf, good(kind="spell-check")))
    assert "R-1" in r.place and "kind" in r.place
    assert "spell-check" in r.reason
    assert "DC-10" in r.required and "recorded exception" in r.required


def test_a_kind_recorded_as_an_exception_is_accepted(shelf):
    decl = {"rules": {"R-1": good(kind="spell-check")}, "exceptions": {"spell-check": "text only"}}
    assert load_registry(decl, shelf, tiers=TIERS).rules["R-1"].kind == "spell-check"


def test_an_exception_with_no_reason_is_refused(shelf):
    r = only(refusal(shelf, good(kind="spell-check"), exceptions={"spell-check": " "}))
    assert "exceptions" in r.place and "reason" in r.required


def test_written_form_is_a_recorded_exception_of_the_base(shelf):
    reg = load_registry({"rules": {"R-1": good(kind="written-form")}}, shelf, tiers=TIERS)
    assert reg.rules["R-1"].kind == "written-form"


def test_no_tier_is_refused(shelf):
    r = only(refusal(shelf, good(tier=None)))
    assert "tier" in r.place and "no tier" in r.reason and "tier" in r.required


def test_a_tier_the_pairing_does_not_declare_is_refused(shelf):
    r = only(refusal(shelf, good(tier="fatal")))
    assert "fatal" in r.reason and "advisory" in r.required


def test_no_sense_is_refused(shelf):
    r = only(refusal(shelf, good(sense=None)))
    assert "sense" in r.place and "no sense" in r.reason and "hard" in r.required


def test_a_sense_other_than_hard_or_soft_is_refused(shelf):
    r = only(refusal(shelf, good(sense="firm")))
    assert "firm" in r.reason


def test_an_unknown_key_is_refused(shelf):
    r = only(refusal(shelf, good(tire="strict")))
    assert "tire" in r.reason


def test_a_status_behaviour_is_refused_as_an_unknown_key(shelf):
    """The registry holds no behaviour along the status axis: a pairing declares it as a coupling constraint."""
    bad = good(
        status={"form": "threshold", "from": "late", "tier_from": "strict", "sense_from": "hard"}
    )
    r = only(refusal(shelf, bad))
    assert "status" in r.reason and "not a key" in r.reason


def places(err):
    return {x.place.rsplit(",", 1)[-1].strip() for x in err.refusals}


def test_the_status_options_of_the_ini_form_are_refused(shelf):
    """`status_form` and its options are no longer read: the INI text passes them on and the loader refuses each."""
    decl = parse_declarations(
        "[LIB-X]\nkind = field-presence\ntier = strict\nsense = hard\ntypes = book\nfields = title\n"
        "status_form = threshold\nstatus_from = late\n"
    )
    err = refusal(shelf, decl["rules"]["LIB-X"])
    assert places(err) == {"key `status_form`", "key `status_from`"}


def test_all_reasons_are_reported_together(shelf):
    err = refusal(shelf, good(kind=None, tier=None, sense=None))
    assert len(err.refusals) == 3
    text = str(err)
    assert text.count("R-1") >= 3 and "required" in text


def test_an_empty_declaration_is_refused(shelf):
    with pytest.raises(DeclarationError):
        load_registry({}, shelf, tiers=TIERS)
