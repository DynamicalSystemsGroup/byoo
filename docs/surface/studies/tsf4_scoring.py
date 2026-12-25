"""Scoring script of the TS-F4 study (the MCP server framework), WP6f D-1: tsf4-mcp-server-framework.md.

The form is WP2's (docs/trade-studies/README.md): tradelib.py is imported from docs/trade-studies, unedited
(WP6f default 2). The tables sit in the study between the marks `scores`, `result` and `robustness`.

Run: uv run python docs/surface/studies/tsf4_scoring.py [--check | --write]
No argument prints every block. Standard library only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))
import tradelib

STUDY_FILE = "tsf4-mcp-server-framework.md"

STUDY = tradelib.make_study(
    criteria=[
        ("C1", "Tools derived at run time from declarations", 0.22),
        ("C2", "Streamable HTTP and a local transport", 0.14),
        ("C3", "Authorisation hooks for TS-F3", 0.16),
        ("C4", "Maintenance, licence and release cadence", 0.14),
        ("C5", "Fit with SCAT's mcp_server and the one lock", 0.12),
        ("C6", "Dependency weight", 0.08),
        ("C7", "Reversibility", 0.07),
        ("C8", "Cost to operate hosted", 0.07),
    ],
    alternatives=[
        ("A", "Official SDK 1.x as locked"),
        ("B", "Official SDK 2.x"),
        ("C", "FastMCP 3.4 over SDK 1.x"),
        ("D", "Build on the protocol"),
        ("E", "Server in another language"),
    ],
    scores={
        "A": [
            (
                4,
                "the low-level server lists and calls tools from handlers, so a tool set built from declarations at run time fits; SCAT itself only shows static decorators, so derivation is unshown here",
            ),
            (
                4,
                "stdio and streamable HTTP, both run by SCAT today; serves the 2025-era revisions, and 2026-07-28 clients fall back to it, with sessions needing sticky routing across replicas",
            ),
            (
                4,
                "a token verifier hook and resource-server settings, and the accepted token readable in a handler; the audience check is left to the verifier (issues 1435, 1445)",
            ),
            (
                3,
                "MIT, 25,214 stars and about 395 million downloads a month for the package, but 1.x is the maintenance line: critical and security fixes only, last release 1.30.0 on 2026-09-07",
            ),
            (
                5,
                "exactly SCAT's pattern and lock: mcp 1.30.0 in uv.lock, the FastMCP class, streamable_http_app, the key gate",
            ),
            (5, "already in the lock: no new package"),
            (
                4,
                "a thin adapter over the layer (IF-4); the move to 2.x is a documented migration of renames and transport settings",
            ),
            (
                3,
                "one Python process beside the store; sticky routing if more than one replica; a migration to 2.x is owed later",
            ),
        ],
        "B": [
            (
                4,
                "as A: the low-level server takes its list and call handlers as constructor arguments, and the high-level server adds tools; derivation unshown here",
            ),
            (
                5,
                "stdio, streamable HTTP and SSE; one endpoint serves the 2026-07-28 revision and the 2025 era, and 2026 requests carry no session, so any replica answers",
            ),
            (
                4,
                "token_verifier and auth on the server, with an audience setting (validate_token_resource); the resource-server half only, as A",
            ),
            (
                5,
                "the current stable line: 2.0.0 on 2026-07-28, 2.4.0 on 2026-12-18, MIT, the protocol's own SDK",
            ),
            (
                1,
                "SCAT pins mcp<2 in its extra and dev group, and its server imports mcp.server.fastmcp, which 2.x removes; under one workspace lock taking 2.x breaks SCAT's regression oracle (R-1) unless SCAT migrates, outside WP6f",
            ),
            (4, "replaces 1.30.0 in the lock and adds mcp-types, httpx2 and opentelemetry-api"),
            (4, "a thin adapter, as A"),
            (
                4,
                "one Python process; 2026 requests run behind a plain round-robin balancer with no sticky routing",
            ),
        ],
        "C": [
            (
                4,
                "add_tool, tool providers and enable or disable at run time; a tool with an explicit input schema was not confirmed on the pages read",
            ),
            (4, "rides SDK 1.x's transports, as A"),
            (
                5,
                "a JWT verifier against an identity provider's keys with issuer and audience, a remote provider with discovery metadata, an OAuth proxy, and several combined",
            ),
            (
                3,
                "Apache-2.0, 29,078 stars, about 149 million downloads a month, 3.4.16 on 2026-12-15; but three majors in 2026 (2.14, 3.4, 4.2) and no stated support term for 3.x",
            ),
            (
                3,
                "FastMCP needs mcp>=1.24,<2, inside SCAT's pin of mcp>=1.2,<2, so both resolve together; close to the SDK's FastMCP class, but a different API from SCAT's server",
            ),
            (
                2,
                "21 server dependencies beside the SDK (cyclopts, openapi-pydantic, websockets, watchfiles and others)",
            ),
            (
                3,
                "the adapter comes to lean on the framework's providers and auth classes, so leaving costs more than leaving the SDK",
            ),
            (3, "as A, plus a fast-moving dependency to keep current"),
        ],
        "D": [
            (5, "full control: the tool list is built directly from the declarations"),
            (
                2,
                "streamable HTTP, sessions for 2025-era clients, the 2026-07-28 changes and stdio framing are ours to write and keep in step with the revisions",
            ),
            (
                2,
                "protected resource metadata (RFC 9728), bearer validation, the audience check and the 401 and 403 challenges are ours to write",
            ),
            (2, "nothing released; ours to maintain against each protocol revision"),
            (2, "leaves SCAT's pattern; the surface and SCAT then speak MCP through two codes"),
            (4, "starlette, uvicorn and pyjwt are already in the lock"),
            (3, "our protocol code is thrown away on leaving, but the adapter stays thin"),
            (2, "security fixes to our own protocol and token handling fall on the operator"),
        ],
        "E": [
            (
                3,
                "the declarations are Python objects of the base, so the layer must first export them in a wire form the other language reads",
            ),
            (
                4,
                "the official TypeScript and Rust SDKs list stdio and streamable HTTP; not run in this study",
            ),
            (
                4,
                "the TypeScript SDK has a token verifier interface; the identity must then cross a second boundary to the layer",
            ),
            (
                4,
                "TypeScript SDK 1.32.3 on npm, MIT, 13,960 stars; Rust rmcp 3.16.0 on 2026-12-17, Apache-2.0; both active on 2026-12-22",
            ),
            (
                1,
                "not Python: SCAT's pattern cannot be carried, and the service becomes two processes",
            ),
            (
                1,
                "a second runtime (Node or a Rust toolchain) and a wire boundary to the Python layer",
            ),
            (2, "a second codebase and a wire format between it and the layer"),
            (2, "two runtimes to patch and run in one service"),
        ],
    },
)

UNCERTAIN = ("B", "C5", [1, 2, 3, 4])


def main(argv):
    return tradelib.run_cli(
        STUDY, Path(__file__).resolve().parent / STUDY_FILE, uncertain=UNCERTAIN, argv=argv
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
