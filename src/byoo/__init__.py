"""byoo: the base for games whose parts are declared, assembled, recorded and resolved.

The layout's parts:

- the core: the modules directly under ``byoo`` (the declaration, assembly, the ledger and logs, the hookup and
  identity interfaces, resolution, the listing, held state and its in-memory store, and the engine slot's
  interface and base filling). It imports only the standard library and its own modules;
- ``byoo.adapters``: adapters that make an outside system serve as hookups, outside the core;
- ``byoo.stores``: stores behind the held-state interface other than the in-memory one, outside the core;
- ``byoo.engines``: the engine slot's sequencing filling, outside the core (reserved);
- the MCP and command-line adapter, outside the core, placed by its own package.

``import byoo`` loads the core alone; ``tests/physical/test_phys_unit_import_graph.py`` holds these rules.
"""

from importlib.metadata import version

__version__ = version("byoo")
