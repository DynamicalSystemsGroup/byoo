---
provider: Copilot
---

# The IDE path

Stage: code. Done by: coder and setup person.

!!! tip "Your next step"
    Read "What this path needs", then check your setup with `uv run scat check`.

The IDE path codes with an assistant in your editor, or in a terminal beside it, working on the files of your vault.
There is no server, so no public link and no key. For the chat path, see [The chat path](chat-path.md).

## What this path needs

Stage: plan. Done by: setup person.

- An IDE or command-line agent that reads a project's instructions file at start.
- The vault folder (the one with `scat.toml`) opened as the project, and `uv` installed
  ([Getting started](getting-started.md)).
- The standards, all in the template: `AGENTS.md` points the agent to the skill (`skills/scat-coding/SKILL.md`), which
  holds the assistant's rules from `contracts/assistant.md`. The agent runs the tool through the `scat` command, with
  `--json` for the machine schema ([CLI reference](reference/cli.md)). MCP ([MCP reference](reference/mcp.md): streamable
  HTTP, bearer key) is optional here, since the agent can run `scat` itself.

## Worked example: Copilot in VS Code

Open the vault folder in VS Code and set Copilot's chat to Agent mode; it reads `AGENTS.md` and asks before it runs each
command. Another agent that reads project instructions, such as Cursor's, works the same way.

## How to check

Stage: code. Done by: coder.

Run `uv run scat check` in the vault. The tool, not the model, decides whether the vault conforms; you own the
interpretation. Nothing stops the assistant writing what only you or the tool should write, such as `status: done`, so
read `git diff` before every commit. Commit in small steps, one page or one merge at a time, after the check has no errors.

## The stage on this path

Stage: code. Done by: coder.

The project is in one stage at a time, recorded in `lifecycle.toml`; a command the stage does not offer is refused.
`uv run scat which-stage` shows it and `uv run scat guide code` prints this stage's guide. The usual sign that the coding is done is that every narrative is `done` and the check has no errors; you
decide, and then move on:

```text
uv run scat set-stage --to synthesise --by "Your Name"
```

If your data policy is strict, settle first what can go to the assistant's provider: see
[Data, rights and consent](data-and-consent.md).
