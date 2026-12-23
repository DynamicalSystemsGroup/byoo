# byoo

An abstract base for ontology-governed models. Give it a **process ontology** (how a model may change, when and by whom) and a **domain ontology** (what a model may contain) and it becomes a concrete tool: running the process creates and maintains a model instance. The base holds the mechanism and no policy.

It needs Python 3.12 or later; its dependencies (`rdflib`, `pyshacl`) install with it.

    pip install byoo

To operate a pairing from the command line or over MCP, add [`byoo-surface`](https://pypi.org/project/byoo-surface/); the ANT pairing is in [`byoo-ant`](https://pypi.org/project/byoo-ant/) and the SCAT tools in [`scat-tools`](https://pypi.org/project/scat-tools/).

To use it, start at the guide, `docs/guide/README.md` in the repository.

Documentation and source: <https://github.com/DynamicalSystemsGroup/byoo>

Licence: Apache-2.0.
