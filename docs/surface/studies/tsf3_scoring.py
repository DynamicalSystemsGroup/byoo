"""Scoring script of the TS-F3 study (identity provider and binding, by category):
tsf3-identity-provider-and-binding.md.

Run from the repository root: uv run python docs/surface/studies/tsf3_scoring.py [--check | --write]
No argument prints the blocks. tradelib.py is WP2's, imported unedited from docs/trade-studies/
(WP6f default 2). Standard library only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("I1", "Binds identity to role at the surface, never inside the base", 0.12),
        ("I2", "One identity cannot act as another", 0.16),
        ("I3", "Persons and agents, an agent in its own machine role beside a person", 0.12),
        ("I4", "A marked test identity with no real account, and none created by WP6f", 0.14),
        ("I5", "Works with the MCP transport's authorisation", 0.12),
        ("I6", "One identity in one role on every path", 0.10),
        ("I7", "Stability", 0.08),
        ("I8", "Reversibility and provider neutrality", 0.08),
        ("I9", "Operating burden and cost for the chief engineer", 0.08),
    ],
    alternatives=[
        ("P", "External OpenID Connect provider, used directly"),
        ("Q", "MCP authorisation flow with a provider behind it"),
        ("R", "The hosting platform's own identity"),
        ("S", "Signed tokens issued by the operator"),
        ("T", "Local form: the operating-system user or a flag"),
    ],
    scores={
        "P": [
            (
                5,
                "the surface reads the subject of a verified token and looks the role up in the operator's binding; the base reads only the binding (PH-13)",
            ),
            (
                4,
                "signature, issuer and expiry are checked; the audience check is the surface's to add, so a token for another application is refused only if it does",
            ),
            (
                4,
                "persons by the authorisation-code or device flow, agents as their own clients by client credentials; a person's token handed to an agent is refused by checking the client",
            ),
            (
                5,
                "a provider started in the disposable environment (Keycloak, or a mock OIDC server, MIT) issues test identities with a synthetic marker claim; no account",
            ),
            (
                3,
                "MCP clients expect the discovery flow (RFC 9728); used directly, a token must be obtained outside the client and configured as a header",
            ),
            (5, "the same bearer token on the command line, the MCP adapter and the library call"),
            (
                5,
                "Keycloak 26.8.4 on 2026-12-21, Apache-2.0, 38,491 stars; hosted providers in wide use",
            ),
            (
                4,
                "standard OIDC: another provider is a new issuer and key set, with subjects remapped in the binding",
            ),
            (
                3,
                "a hosted provider is free at a small team's size (Auth0 Free: 25,000 users, 1,000 machine tokens) but is an account and a dependency; a self-hosted one is a service and a database to run",
            ),
        ],
        "Q": [
            (
                5,
                "as for P: subject from the verified token, role from the operator's binding at the surface",
            ),
            (
                5,
                "the specification requires audience-bound tokens (RFC 8707) and the server to refuse a token not issued for it, and the issuer is checked (RFC 9207)",
            ),
            (
                4,
                "persons by the authorisation code with PKCE, agents as client-credentials clients on their own identity, as the specification allows; the person signs through their own client",
            ),
            (
                4,
                "a provider started in the disposable environment issues marked test identities with no account, but must speak the MCP profile, which Keycloak marks experimental for 2026-07-28",
            ),
            (
                5,
                "it is the transport's own authorisation: discovery, registration and token use as specified",
            ),
            (
                4,
                "the MCP client runs the flow; the command line needs the same flow or a device grant, and the library call takes the token",
            ),
            (
                4,
                "a 2026 specification that changed twice in a year; providers' MCP support partly experimental; the SDK's default verifier has open issues on audience checks",
            ),
            (
                4,
                "any conforming authorisation server; changing it is a metadata and binding change",
            ),
            (
                3,
                "as for P, and the provider must support the MCP profile, which narrows the choice",
            ),
        ],
        "R": [
            (
                4,
                "the platform asserts the identity in a signed header; the role binding stays at the surface, but the platform's IAM roles invite a second binding",
            ),
            (
                4,
                "the platform's signed assertion must be verified by the surface, or a spoofed header passes",
            ),
            (
                3,
                "service accounts and programmatic access differ per platform; machine tokens are charged on some (Cognito, no free tier)",
            ),
            (
                1,
                "no local counterpart: a test identity means faking the platform's header, which is not the hosted path, or a real account",
            ),
            (2, "not the MCP discovery flow; general MCP clients cannot sign in through it"),
            (3, "the command line must obtain the platform's token with the platform's tool"),
            (5, "large providers' services in operation"),
            (
                1,
                "ties the surface's code to one platform, against the ACE's provider-neutral ruling",
            ),
            (
                4,
                "little to run where the service is already on that platform (Cloudflare Access free to 50 users)",
            ),
        ],
        "S": [
            (
                5,
                "the surface verifies the operator's signature and binds the subject to a role at the surface",
            ),
            (
                3,
                "as strong as the operator's key custody and the handing out of tokens; no sign-in proves the holder, and revocation is ours to build",
            ),
            (
                4,
                "the operator issues one token per person and per agent, the agent's in a machine role",
            ),
            (
                5,
                "a test issuer in the disposable environment mints tokens marked synthetic; no account",
            ),
            (
                2,
                "a static bearer header that only some clients let one set; not the specification's discovery flow",
            ),
            (5, "the same token on every path"),
            (
                3,
                "the JWT library is stable (PyJWT 2.15.1, MIT, seven releases in 2026); the issuer, rotation and revocation are ours",
            ),
            (
                4,
                "the verification is standard JWT, so moving to P or Q later is a change of issuer",
            ),
            (
                4,
                "no service to run; the operator mints and rotates tokens by hand, which grows with the collective",
            ),
        ],
        "T": [
            (
                4,
                "the actor comes from a flag, the environment, git or the OS user, and the role from the binding, at the surface",
            ),
            (1, "any caller can type any name: nothing stops one identity acting as another"),
            (2, "a person and an agent under one OS user are told apart only by what they type"),
            (4, "a flag value can be marked test with no account, but the marker is a convention"),
            (
                2,
                "for a local stdio server the specification says to take credentials from the environment; nothing for HTTP",
            ),
            (4, "the same flag on every local path; no hosted path"),
            (4, "already in byoo's records command and tested"),
            (5, "nothing to undo"),
            (5, "nothing to run"),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(
        tradelib.run_cli(
            STUDY,
            "tsf3-identity-provider-and-binding.md",
            uncertain=("Q", "I4", [3, 4, 5]),
            draws=50000,
        )
    )
