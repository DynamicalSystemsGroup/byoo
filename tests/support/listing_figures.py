"""The listing figures, generated from the role-bearing examples' declarations.

Six files in ``notes/mission-2/logical/figures/``, never edited by hand:

``listing-<example>.mmd``
    The listing of each role-bearing example (letters, eligibility, traceability, game, sensing, tuning),
    derived by :mod:`support.listings` from the game's declarations: per role, the actions at each position by kind
    and the listed variables.

The specification's figures (``stage-view``, ``loop``, ``gds-spec``) are :mod:`logical.figures`'; each generator's
``--check`` leaves the other's files alone. It runs as a module from the repository root::

    PYTHONPATH=spec:tests uv run --frozen python -m support.listing_figures          # write them
    PYTHONPATH=spec:tests uv run --frozen python -m support.listing_figures --check  # compare them

Everything is emitted in declaration order, so the text depends only on the examples.
"""

from __future__ import annotations

import argparse
import sys
from collections.abc import Callable, Sequence
from functools import partial
from pathlib import Path

from logical.examples import eligibility, game, letters, sensing, traceability, tuning
from logical.figures import TARGET

from support import listings

LISTING_EXAMPLES = {
    "letters": letters.letters,
    "eligibility": eligibility.eligibility,
    "traceability": traceability.trace,
    "game": game.work_queue,
    "sensing": sensing.watch,
    "tuning": tuning.tuning,
}
"""The role-bearing examples, by the name their figure carries (``minimal`` declares no roles)."""


def listing_figure(example: str) -> str:
    """Return the listing of a role-bearing example as Mermaid, derived by :mod:`support.listings`.

    Returns
    -------
    str
        A box per role, a node per position the role holds an action at, with the actions by kind and the listed variables.
    """
    return listings.listing_diagram(LISTING_EXAMPLES[example](), f"Listings: {example}")


FIGURES: dict[str, Callable[[], str]] = {
    f"listing-{n}.mmd": partial(listing_figure, n) for n in LISTING_EXAMPLES
}
"""Each figure's file name and the function that renders it."""


def render() -> dict[str, str]:
    """Render every listing figure.

    Returns
    -------
    dict of str to str
        Each file name with its text.
    """
    return {name: make() for name, make in FIGURES.items()}


def main(argv: Sequence[str] | None = None, target: Path = TARGET) -> int:
    """Write the listing figures, or with ``--check`` compare them with the files on disk.

    Parameters
    ----------
    argv : sequence of str, optional
        The command line's arguments; ``sys.argv[1:]`` when omitted.
    target : Path
        The folder of the figures.

    Returns
    -------
    int
        0 on success; 1 when, with ``--check``, any listing figure is missing or differs, or a file named
        ``listing-*.mmd`` that no figure here draws is in the folder. Other files are not this check's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="compare with the files on disk")
    args = parser.parse_args(argv)
    shown = render()
    if args.check:
        stale = [n for n, t in shown.items() if not (target / n).exists()
                 or (target / n).read_text(encoding="utf-8") != t]  # fmt: skip
        extra = sorted(p.name for p in target.glob("listing-*.mmd") if p.name not in shown)
        for name in stale:
            print(f"{name} is stale: run without --check", file=sys.stderr)
        for name in extra:
            print(f"{name} is not a figure: remove it", file=sys.stderr)
        return 1 if stale or extra else 0
    target.mkdir(parents=True, exist_ok=True)
    for name, text in shown.items():
        (target / name).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
