"""BYOO: abstract base for ontology-governed models."""

from importlib.metadata import version

from byoo import process, records

__version__ = version("byoo")

__all__ = ["__version__", "domain", "process", "records"]
