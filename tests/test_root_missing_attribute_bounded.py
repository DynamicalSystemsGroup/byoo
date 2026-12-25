"""The root module's missing-attribute refusal shows the requested name by the name rule (`byoo.shown`): a str
subclass runs none of its methods, a long name is cut, and the text is one printable line of at most 4000
characters; an ordinary missing name keeps the text the module has always given, and a half is still reached.

Every case goes through a real entry point: `getattr(byoo, name)` (what an attribute read or `from byoo import x`
does), and a direct call of the module's `__getattr__` for the cases where the interpreter itself would hash the
name before the module sees it."""

import random
import string
import subprocess
import sys

import pytest

import byoo
from byoo.shown import NAME_SHOWN

BOUND = 4000
PREFIX = "module 'byoo' has no attribute "

# What the module's text was for ordinary names before this unit (produced by running that code).
ORDINARY = [
    ("x", "module 'byoo' has no attribute 'x'"),
    ("missing", "module 'byoo' has no attribute 'missing'"),
    ("Domain", "module 'byoo' has no attribute 'Domain'"),
    ("__path__x", "module 'byoo' has no attribute '__path__x'"),
    ("_private", "module 'byoo' has no attribute '_private'"),
    ("a b", "module 'byoo' has no attribute 'a b'"),
    ("it's", "module 'byoo' has no attribute \"it's\""),
    ('say "hi"', "module 'byoo' has no attribute 'say \"hi\"'"),
    ("tab\there", "module 'byoo' has no attribute 'tab\\there'"),
    ("ünïcode", "module 'byoo' has no attribute 'ünïcode'"),
    ("日本語", "module 'byoo' has no attribute '日本語'"),
    ("foo.bar", "module 'byoo' has no attribute 'foo.bar'"),
    ("", "module 'byoo' has no attribute ''"),
    (
        "GQeJUYgghk_JPrGbT_vcPtGce2F87H3GIcOs",
        "module 'byoo' has no attribute 'GQeJUYgghk_JPrGbT_vcPtGce2F87H3GIcOs'",
    ),
    ("WeTUlqRBt9GbgPV3FeODab", "module 'byoo' has no attribute 'WeTUlqRBt9GbgPV3FeODab'"),
    (
        "nKwPAZsVOqgVdb4L9Utf3HWKh8KMiR",
        "module 'byoo' has no attribute 'nKwPAZsVOqgVdb4L9Utf3HWKh8KMiR'",
    ),
    (
        "zEYJpyXyzksqNYEPk0BuJ_aRqB3od",
        "module 'byoo' has no attribute 'zEYJpyXyzksqNYEPk0BuJ_aRqB3od'",
    ),
    (
        "jTeScUKjFk_4pkGQS_3uuzaCHB8F7",
        "module 'byoo' has no attribute 'jTeScUKjFk_4pkGQS_3uuzaCHB8F7'",
    ),
    (
        "k8eMFQkA5G2iHoaJOCVGV7hMROqStlIkOacX",
        "module 'byoo' has no attribute 'k8eMFQkA5G2iHoaJOCVGV7hMROqStlIkOacX'",
    ),
    ("C37u", "module 'byoo' has no attribute 'C37u'"),
    ("TiT3r", "module 'byoo' has no attribute 'TiT3r'"),
    ("qbsbQp", "module 'byoo' has no attribute 'qbsbQp'"),
    ("n1cX4Dywc_TARPa_xzLJg", "module 'byoo' has no attribute 'n1cX4Dywc_TARPa_xzLJg'"),
    (
        "tVioSlk9jmvMLvSDXyjOlwJkq9TiTg_t_BAiDngs",
        "module 'byoo' has no attribute 'tVioSlk9jmvMLvSDXyjOlwJkq9TiTg_t_BAiDngs'",
    ),
    ("ffIr1opJztKmKSOO", "module 'byoo' has no attribute 'ffIr1opJztKmKSOO'"),
    ("px5Jnr8t", "module 'byoo' has no attribute 'px5Jnr8t'"),
    ("fSC", "module 'byoo' has no attribute 'fSC'"),
    ("bN", "module 'byoo' has no attribute 'bN'"),
    ("qWcBnCQ0dXmA1ev8qvShNZ", "module 'byoo' has no attribute 'qWcBnCQ0dXmA1ev8qvShNZ'"),
    ("MiWqR", "module 'byoo' has no attribute 'MiWqR'"),
    ("M7XtV", "module 'byoo' has no attribute 'M7XtV'"),
    ("kh", "module 'byoo' has no attribute 'kh'"),
    ("G", "module 'byoo' has no attribute 'G'"),
    ("olBfeqfJR80gR6B4t5H", "module 'byoo' has no attribute 'olBfeqfJR80gR6B4t5H'"),
    (
        "kkDnJ_u2o3xCgrpxWNeikaoMp4otcmEu",
        "module 'byoo' has no attribute 'kkDnJ_u2o3xCgrpxWNeikaoMp4otcmEu'",
    ),
    ("wjkytg3u56z", "module 'byoo' has no attribute 'wjkytg3u56z'"),
    ("eqtUduPJBXsSJZdVH6aFadY", "module 'byoo' has no attribute 'eqtUduPJBXsSJZdVH6aFadY'"),
    (
        "mBcZoqObCjYA3pRe3iVzYlseqk6k4aK",
        "module 'byoo' has no attribute 'mBcZoqObCjYA3pRe3iVzYlseqk6k4aK'",
    ),
    (
        "Tv93ES1eSbGk4esMP_MppYKqHy76XWppuSn",
        "module 'byoo' has no attribute 'Tv93ES1eSbGk4esMP_MppYKqHy76XWppuSn'",
    ),
    ("jp4sT1G9aPYZXN_ZDfSaq", "module 'byoo' has no attribute 'jp4sT1G9aPYZXN_ZDfSaq'"),
    (
        "bGKLsTjYC0K1Onk5Jjxhvgzcb3JxMo_",
        "module 'byoo' has no attribute 'bGKLsTjYC0K1Onk5Jjxhvgzcb3JxMo_'",
    ),
    (
        "hS5hmap835W9GxQUN6AkVy6tSXiCavm2f2",
        "module 'byoo' has no attribute 'hS5hmap835W9GxQUN6AkVy6tSXiCavm2f2'",
    ),
    (
        "ZKO7L5I6FZaAk3IzBFlnmGORF31eX",
        "module 'byoo' has no attribute 'ZKO7L5I6FZaAk3IzBFlnmGORF31eX'",
    ),
]


class Counting(str):
    """A str subclass that counts every method of the name the base might run."""

    calls: list[str]

    def __new__(cls, text: str = "weird"):
        self = super().__new__(cls, text)
        self.calls = []
        return self

    def __repr__(self):
        self.calls.append("repr")
        return "REPR-RAN"

    def __str__(self):
        self.calls.append("str")
        return "STR-RAN"

    def __format__(self, spec):
        self.calls.append("format")
        return "FORMAT-RAN"

    def __eq__(self, other):
        self.calls.append("eq")
        return False

    def __ne__(self, other):
        self.calls.append("ne")
        return True

    def __hash__(self):
        self.calls.append("hash")
        return str.__hash__(self)

    def __len__(self):
        self.calls.append("len")
        return 3

    def __iter__(self):
        self.calls.append("iter")
        return iter("xyz")

    def __getitem__(self, key):
        self.calls.append("getitem")
        return "x"


class Raising(str):
    """A str subclass whose text methods raise: the refusal must not be the one that raises."""

    def __repr__(self):
        raise RuntimeError("repr ran")

    def __str__(self):
        raise RuntimeError("str ran")

    def __format__(self, spec):
        raise RuntimeError("format ran")


def outcome(call):
    try:
        call()
    except BaseException as caught:  # noqa: BLE001 (the test judges what was raised)
        return caught
    return None


def refusal(call) -> str:
    caught = outcome(call)
    assert isinstance(caught, AttributeError), repr(type(caught))
    assert len(caught.args) == 1 and type(caught.args[0]) is str
    return caught.args[0]


def by_getattr(name):
    return lambda: getattr(byoo, name)


def by_module_function(name):
    return lambda: byoo.__getattr__(name)


def assert_bounded_line(text: str) -> None:
    assert text.startswith(PREFIX), text[:80]
    assert len(text) <= BOUND, len(text)
    assert text.isprintable(), "the text is not one printable line"


# ---- ordinary names: byte for byte the text of before ------------------------------------------------------


@pytest.mark.parametrize(("name", "expected"), ORDINARY, ids=[repr(n)[:30] for n, _ in ORDINARY])
def test_an_ordinary_missing_name_keeps_the_text(name, expected):
    assert refusal(by_getattr(name)) == expected
    assert refusal(by_module_function(name)) == expected


def test_a_seeded_set_of_ordinary_names_keeps_the_text_of_repr():
    rng = random.Random(7)
    alphabet = string.ascii_letters + string.digits + "_"
    for _ in range(200):
        name = rng.choice(string.ascii_letters) + "".join(
            rng.choice(alphabet) for _ in range(rng.randint(0, 60))
        )
        if name in ("domain", "process", "records"):
            continue
        assert refusal(by_getattr(name)) == f"{PREFIX}{name!r}"


def test_the_halves_and_the_version_are_still_reached():
    from byoo import domain, process, records

    assert byoo.domain is domain and byoo.process is process and byoo.records is records
    assert type(byoo.__version__) is str
    assert set(byoo.__all__) == {"__version__", "domain", "process", "records"}
    assert all(type(n) is str for n in dir(byoo)) and "domain" in byoo.__all__


def test_from_import_of_a_missing_name_is_an_import_error():
    namespace: dict[str, object] = {}
    caught = outcome(lambda: exec("from byoo import not_there_at_all", namespace))  # noqa: S102
    assert isinstance(caught, ImportError)
    assert outcome(lambda: exec("from byoo import domain, process", namespace)) is None  # noqa: S102


# ---- hostile names -----------------------------------------------------------------------------------------


def test_a_str_subclass_runs_none_of_its_methods_in_the_text():
    name = Counting()
    text = refusal(by_module_function(name))
    assert name.calls == [], name.calls
    assert_bounded_line(text)
    assert "REPR-RAN" not in text and "STR-RAN" not in text


def test_a_str_subclass_read_with_getattr_runs_no_text_method():
    name = Counting()
    text = refusal(by_getattr(name))
    # the interpreter hashes (and may compare) the name itself before the module sees it: not the base's
    ran = [c for c in name.calls if c not in ("hash", "eq", "ne")]
    assert ran == [], ran
    assert_bounded_line(text)
    assert "REPR-RAN" not in text


def test_a_str_subclass_whose_text_methods_raise_gets_the_refusal():
    text = refusal(by_getattr(Raising("weird")))
    assert_bounded_line(text)


def test_a_long_str_subclass_is_cut_and_runs_nothing():
    name = Counting("n" * 4001)
    text = refusal(by_module_function(name))
    assert name.calls == [], name.calls
    assert_bounded_line(text)


def test_a_str_subclass_that_equals_a_half_is_matched_without_running_its_methods():
    name = Counting("domain")
    found: list[object] = []
    caught = outcome(lambda: found.append(byoo.__getattr__(name)))
    assert caught is None, repr(caught)
    assert found == [byoo.domain]
    assert name.calls == [], name.calls


@pytest.mark.parametrize("length", [NAME_SHOWN + 1, 4001, 4100, 100_000])
def test_a_long_plain_name_is_cut(length):
    text = refusal(by_getattr("n" * length))
    assert_bounded_line(text)
    assert str(length) in text  # the length of what was cut


MILLION = {
    "control characters": "\x01\x02\x1b\x7f\x85" * 200_000,
    "NUL": "\x00" * 1_000_000,
    "lone surrogates": "\ud800\udfff" * 500_000,
    "right to left": "\u202e\u200f\u2067" * 333_334,
    "mixed": ("a\x00\u202e\ud800\n\t\u2028b" * 125_000),
}


@pytest.mark.parametrize("kind", sorted(MILLION))
def test_a_million_character_name_is_cut_to_one_printable_line(kind):
    name = MILLION[kind]
    text = refusal(by_getattr(name))
    assert_bounded_line(text)


@pytest.mark.parametrize("value", [None, 7, 1.5, b"bytes", ("a",)])
def test_a_name_that_is_not_text_is_refused_as_a_line(value):
    text = refusal(by_module_function(value))
    assert_bounded_line(text)


def test_importing_the_root_stays_light_and_cycle_free():
    code = (
        "import sys, byoo\n"
        "assert not [m for m in sys.modules if m.startswith('byoo.') and m != 'byoo.shown'], sorted(sys.modules)\n"
        "try:\n"
        "    byoo.nothing_here\n"
        "except AttributeError as e:\n"
        "    assert str(e) == \"module 'byoo' has no attribute 'nothing_here'\", str(e)\n"
        "else:\n"
        "    raise SystemExit('no refusal')\n"
    )
    done = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=10, check=False
    )
    assert done.returncode == 0, done.stderr
