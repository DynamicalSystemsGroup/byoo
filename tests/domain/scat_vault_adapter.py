"""WP5e U6a: the adapter from SCAT's `read_vault` to the records graph (stub, written first for the red run)."""

from rdflib import Graph


def load(root, as_done: str | None = None, ns: str = "") -> Graph:
    raise NotImplementedError("the adapter over read_vault is not built yet")
