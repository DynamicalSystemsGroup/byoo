"""The shapes of text producer `discover` can be asked to find, each with a synthetic package: a function of the
shape is found when the shape is asked for and not otherwise, and a function that only looks like it is never found.
"""

import textwrap
from pathlib import Path

import pytest
from shown_drivers import SHAPES, discover

# shape -> (a function of the shape, a function of the same look that builds no text of a hostile value)
CASES = {
    "returns_text": (
        "def f(v):\n    return f'bad {v}'\n",
        "def f(v):\n    return 'bad'\n",
    ),
    "returns_format": (
        "def f(v):\n    return 'bad {}'.format(v)\n",
        "def f(v):\n    return ' '.join(v)\n",
    ),
    "returns_percent": (
        "def f(v):\n    return 'bad %s' % v\n",
        "def f(v):\n    return v % 3\n",
    ),
    "dunder_text": (
        "class C:\n    def __str__(self):\n        return self.name\n",
        "class C:\n    def __len__(self):\n        return 3\n",
    ),
    "lambda_text": (
        "f = lambda v: f'bad {v}'\n",
        "f = lambda v: v + 1\n",
    ),
    "assert_message": (
        "def f(v):\n    assert v, f'bad {v}'\n",
        "def f(v):\n    assert v, 'a literal'\n",
    ),
    "keyword_raise": (
        "def f(v):\n    raise ValueError(msg=v)\n",
        "def f(v):\n    raise ValueError(msg='a literal')\n",
    ),
    "reraise_name": (
        "def f(v):\n    err = make(v)\n    raise err\n",
        "def f(v):\n    raise\n",
    ),
}


def package(tmp_path: Path, body: str) -> Path:
    root = tmp_path / "own"
    root.mkdir()
    (root / "__init__.py").write_text("")
    (root / "m.py").write_text(textwrap.dedent(body))
    return root


def test_every_shape_has_a_case_and_no_case_has_a_shape_discover_does_not_know():
    assert set(CASES) == set(SHAPES)


@pytest.mark.parametrize("shape", sorted(CASES))
def test_a_function_of_a_shape_is_found_when_the_shape_is_asked_for_and_not_otherwise(
    tmp_path, shape
):
    root = package(tmp_path, CASES[shape][0])
    found = discover(root, "own", shapes={shape})
    assert len(found) == 1 and next(iter(found))[0] == "own.m", found
    assert discover(root, "own") == set()
    assert discover(root, "own", shapes=SHAPES - {shape}) == set()


@pytest.mark.parametrize("shape", sorted(CASES))
def test_a_function_that_only_looks_like_the_shape_is_not_found(tmp_path, shape):
    root = package(tmp_path, CASES[shape][1])
    assert discover(root, "own", shapes=SHAPES) == set()


def test_the_default_finds_what_it_found_before_and_names_the_places_of_the_shapes(tmp_path):
    root = package(
        tmp_path,
        """
        class C:
            def __str__(self):
                return f"x {self.v}"

            def other(self, v):
                return f"y {v}"

        def refuses(v):
            raise ValueError(f"bad {v}")
        """,
    )
    assert discover(root, "own") == {("own.m", "refuses")}
    assert discover(root, "own", shapes=SHAPES) == {
        ("own.m", "refuses"),
        ("own.m", "C.__str__"),
        ("own.m", "C.other"),
    }


def test_the_documented_list_of_what_discover_does_not_find_is_true(tmp_path):
    root = package(
        tmp_path,
        """
        import functools, logging, warnings
        from elsewhere import helper

        def through_a_helper(v):
            return helper(v)

        def partial(v):
            return functools.partial(print, v)

        def logs(v):
            logging.warning("bad %s", v)
            warnings.warn(f"bad {v}")
            print(f"bad {v}")
        """,
    )
    assert discover(root, "own", shapes=SHAPES) == set()


def test_a_lambda_is_found_by_the_name_it_is_assigned_to_or_by_its_enclosing_function(tmp_path):
    root = package(
        tmp_path,
        """
        top = lambda v: f"bad {v}"

        class C:
            attribute = lambda self, v: "bad %s" % v

        def inside(items):
            return sorted(items, key=lambda v: "bad {}".format(v))
        """,
    )
    assert discover(root, "own", shapes={"lambda_text"}) == {
        ("own.m", "top"),
        ("own.m", "C.attribute"),
        ("own.m", "inside"),
    }


def test_an_unknown_shape_is_refused_by_name(tmp_path):
    root = package(tmp_path, "def f(v):\n    return v\n")
    with pytest.raises(ValueError, match="unknown shapes .*nonsense"):
        discover(root, "own", shapes={"nonsense"})
