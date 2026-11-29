# scat-tools

## Preview the documentation on your computer

You need `git` and [`uv`](https://docs.astral.sh/uv/). The current version is on the `dev` branch.

```bash
git clone https://github.com/DynamicalSystemsGroup/scat-tools.git
cd scat-tools
git switch dev
uv sync --group docs
uv run mkdocs serve
```

Then open <http://127.0.0.1:8000/scat-tools/> in a browser. Stop the server with `Ctrl+C`.

## About

Conformance tools, fixed TBox and documentation for SCAT knowledge-graph vaults: elicited scenarios and
architectures, decompiled into stakeholders, concerns, affordances and technologies, and related through layered
bipartite graphs. The vault to clone is [`scat-template`](https://github.com/DynamicalSystemsGroup/scat-template).

The documentation, in the six stages of a project, is at <https://dynamicalsystemsgroup.github.io/scat-tools/>. See `MISSION.md` for the purpose.
