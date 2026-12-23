"""The rules the parts of the base share when a call is handed a value by hand.

The rule that reads a value of a str kind: the plain characters it holds, and no method of it runs.

A name, a status or a record id a call is handed may be a `str`, a subclass of `str` or a member of a str
enumeration (`class Tint(str, Enum)`). Its kind is read by `type` alone and its characters by `str.__str__`, so a
method the value overrides (`__eq__`, `__hash__`, `__str__`, `__repr__`) is never run. Every part of the base that
reads such a value reads it by this rule: the process side's status, the coupling part's names and the registry's
keys.

The rule that reads what a collaborator has (`has`): the method a call would find, asked of the class and of the
instance's own attributes and never run; and `is_empty`, the falsy builtin values that stand for "none given".

The rule that joins many reasons into one text (`bounded_lines`): never longer than the text bound, the reasons that
do not fit cut with their count.
"""

from __future__ import annotations

from collections.abc import Sequence

from byoo.shown import TEXT_BOUND


def str_kind_text(value: object) -> str | None:
    """The plain characters of `value` when it is of a str kind, else None."""
    if issubclass(type(value), str):
        return str.__str__(value)  # type: ignore[arg-type]
    return None


def has(value: object, method: str) -> bool:
    """Whether a call `value.<method>(...)` would find a callable, read without running anything of `value`.

    Three things are asked, in this order, and none runs a method of the value: the class (`getattr` of the type
    finds a function, a callable class attribute), the instance's own `__dict__` (a collaborator whose method is
    an attribute of the instance, as a `SimpleNamespace` holds it), and, only when the class declares a
    `__getattr__` of its own (an object that answers attributes by itself: a proxy, a mock), that `__getattr__`
    is asked as a call would ask it. A value whose class declares none (an int, a list, any object of no such
    kind) is judged by the first two alone, so a method of it never runs."""
    if callable(getattr(type(value), method, None)):
        return True
    try:
        own = object.__getattribute__(value, "__dict__")
    except AttributeError:
        own = None
    if issubclass(type(own), dict) and callable(dict.get(own, method)):
        return True
    if callable(getattr(type(value), "__getattr__", None)):
        try:
            return callable(getattr(value, method))
        except AttributeError:
            return False
    return False


_EMPTY_KINDS = (bool, int, float, str, bytes, bytearray, list, tuple, dict, set, frozenset)


def is_empty(value: object) -> bool:
    """Whether `value` is none or an empty or zero value of a builtin kind (0, "", [], (), {}, set()), by its exact
    type: such a value is falsy by no method of a class of the author's, so asking it runs nothing."""
    return value is None or (type(value) in _EMPTY_KINDS and not value)


def bounded_lines(parts: Sequence[object], what: str, sep: str = "\n") -> str:
    """`parts` shown one by one as `str` shows each, joined by `sep`, and no longer than `TEXT_BOUND`: the parts
    that do not fit are cut with their count, as `... (N more <what>)` (the last line), and a first part of itself
    longer than the bound is cut to what fits. Only the parts that are shown are read."""
    budget = TEXT_BOUND - 40  # room for the last line, whatever the count
    shown: list[str] = []
    used = 0
    for k, part in enumerate(parts):
        text = str(part)
        if used + len(text) + len(sep) > budget and (shown or len(text) > budget):
            if not shown:
                shown.append(text[:budget])
                k += 1
            if len(parts) > k:
                shown.append(f"... ({len(parts) - k} more {what})")
            break
        shown.append(text)
        used += len(text) + len(sep)
    return sep.join(shown)


_KEPT: dict[tuple, type] = {}


def kept_as(error: BaseException, text: str, *also: type) -> BaseException:
    """An error that every `except` of the class of `error` still catches, and that is also of each class in `also`,
    whose text is `text` (a bounded one): the library's own error (an OS error with its `errno`, `strerror` and
    `filename`, a parser error with its fields) kept as the class it is, and its text, which may hold the whole
    line or file it refused, cut. The attributes of `error` other than its message are copied."""
    base = type(error)
    key = (base, also)
    cls = _KEPT.get(key)
    if cls is None:
        bases = (*(a for a in also if not issubclass(base, a)), base)
        cls = _KEPT[key] = type(
            base.__name__,
            bases,
            {
                "__module__": base.__module__,
                "__str__": lambda self: self.args[0] if self.args else "",
            },
        )
    out = base.__new__(
        cls
    )  # the base's own `__new__`: an OS error's layout is not a plain exception's
    if issubclass(
        base, OSError
    ):  # the fields an OS error carries are slots, not attributes of its `__dict__`
        for field in ("errno", "strerror", "filename", "filename2"):
            setattr(out, field, getattr(error, field))
    for name, value in {**vars(error), "message": text}.items():
        if name == "args" or (name == "message" and not hasattr(error, "message")):
            continue
        try:
            setattr(out, name, value if name != "message" else text)
        except (
            AttributeError
        ):  # a read-only field of the library's class (a property) keeps what it computes
            continue
    out.args = (text,)
    return out
