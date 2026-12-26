"""The rules the parts of the base share when a call is handed a value by hand.

The rule that reads a value of a str kind (`str_kind_text`): the plain characters it holds, and no method of it
runs. A name, a status or a record id a call is handed may be a `str`, a subclass of `str` or a member of a str
enumeration (`class Tint(str, Enum)`). Its kind is read by `type` alone and its characters by `str.__str__`, so a
method the value overrides (`__eq__`, `__hash__`, `__str__`, `__repr__`) is never run.

The rule that asks whether a kind is one of a few (`kind_among`): by identity, never by membership or `==`, which
ask the type's own `__eq__` (its metaclass's to define, so a class could say it is a tuple or an int).

The rule that reads what is "none given" (`is_empty`): none, or an empty or zero value of a builtin kind.

The rule that joins many reasons into one text (`bounded_lines`): never longer than the text bound, the reasons that
do not fit named by their count.

The rule that turns a raise into a bounded reason (`raised_by`, `kept_as`): where a call raised on a wrong value of
its own accord, the raise becomes one bounded line of an exception that every old `except` still catches. A
collaborator is called as it was always called and is judged by nothing but what it raises: what the code of a
collaborator raises is its author's and passes by (`raised_by` tells the two apart).
"""

from __future__ import annotations

from collections.abc import Sequence

from byoo.shown import TEXT_BOUND


def str_kind_text(value: object) -> str | None:
    """The plain characters of `value` when it is of a str kind, else None. No method of `value` runs."""
    if issubclass(type(value), str):
        return str.__str__(value)  # type: ignore[arg-type]
    return None


def kind_among(t: type, kinds: tuple[type, ...]) -> bool:
    """Whether `t` is one of `kinds` exactly, compared by identity: no `__eq__` or `__hash__` of a metaclass runs."""
    return any(t is k for k in kinds)


_EMPTY_KINDS = (bool, int, float, str, bytes, bytearray, list, tuple, dict, set, frozenset)


def is_empty(value: object) -> bool:
    """Whether `value` is none or an empty or zero value of a builtin kind (0, "", [], (), {}, set()), by its exact
    type: such a value is falsy by no method of a class of the author's, so asking it runs nothing."""
    return value is None or (kind_among(type(value), _EMPTY_KINDS) and not value)


def bounded_lines(parts: Sequence[object], what: str, sep: str = "\n") -> str:
    """`parts` shown one by one as `str` shows each, joined by `sep`, and no longer than `TEXT_BOUND`: the parts
    that do not fit are named by their count in a last line, `... (N more <what>)`, and a first part of itself longer
    than the bound is cut to what fits. Only the parts that are shown are read."""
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


def raised_by(error: BaseException, frames: int = 1) -> bool:
    """Whether `error` was raised by an operation of the code that caught it, and not by Python code it called.

    `frames` is how many frames of the caller's own code lie between the `try` and the operation (1: the operation
    is in the function that holds the `try`; 2: it is in a function that function called). An exception raised by an
    operation of the interpreter (an attribute that is missing, a value that is no callable, an unhashable key, a
    name that is not in a tuple) has its traceback end in the frame of the code that did the operation. One raised
    by a method a collaborator wrote has a deeper frame: that raise is the collaborator's own."""
    tb = error.__traceback__
    for _ in range(frames):
        if tb is None:
            return False
        tb = tb.tb_next
    return tb is None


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
