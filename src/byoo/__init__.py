"""BYOO: abstract base for ontology-governed models."""

from importlib import import_module
from importlib.metadata import version

__version__ = version("byoo")

__all__ = ["__version__", "domain", "process", "records"]

_HALVES = ("domain", "process", "records")


def __getattr__(name: str):
    """Reach a half as `byoo.process` does, importing it on first use: `import byoo` imports none of them, so
    that one half (the domain's, say) can be imported without the others."""
    if any(str.__eq__(half, name) is True for half in _HALVES):
        return import_module("byoo." + str.__str__(name))
    # a text is matched without a method of the name; the formatter is imported here, so `import byoo` stays light
    from byoo.shown import shown_repr

    raise AttributeError(f"module 'byoo' has no attribute {shown_repr(name)}")
