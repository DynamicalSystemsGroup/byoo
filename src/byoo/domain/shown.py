"""How the domain side shows a value it did not write: every bounded text goes through here.

The clamp rule (recorded in WP6b-1, round 5 of unit A11; the same numbers as the process side's typed
refusals): a text over `TEXT_BOUND` characters is shown as its first `TEXT_SHOWN` and its length; a name (a
type, a field, a rule id, a value) is shown whole up to `NAME_SHOWN` characters, else by its first ones and its
length; a list shows at most `ENTRIES_SHOWN` entries, then how many more. Real texts are far inside the bounds
(the longest real target list holds five names; real names are tens of characters), so they pass unchanged. A
later unit may replace this module and the process side's helper by one base helper.
"""

from __future__ import annotations

from collections.abc import Iterable

TEXT_BOUND = 4000
TEXT_SHOWN = TEXT_BOUND - 100
NAME_SHOWN = 1000
ENTRIES_SHOWN = 1000


def bounded_text(text: str) -> str:
    """`text` itself when it is at most `TEXT_BOUND` characters, else its first ones and its length."""
    n = len(text)
    if n <= TEXT_BOUND:
        return text
    return f"{text[:TEXT_SHOWN]}... (first {TEXT_SHOWN} shown, {n} characters)"


def shown_name(name: object) -> str:
    """A name as a message shows it: whole up to `NAME_SHOWN` characters, else its first ones and its length."""
    text = str(name)
    n = len(text)
    if n <= NAME_SHOWN:
        return text
    return f"{text[:NAME_SHOWN]}... ({n} characters)"


def shown_names(names: Iterable[object], sep: str = " or ") -> str:
    """Names each in backticks, joined by `sep`: at most `ENTRIES_SHOWN`, then `and N more`."""
    shown, rest = [], 0
    for name in names:
        if len(shown) < ENTRIES_SHOWN:
            shown.append(f"`{shown_name(name)}`")
        else:
            rest += 1
    text = sep.join(shown)
    return f"{text} and {rest} more" if rest else text
