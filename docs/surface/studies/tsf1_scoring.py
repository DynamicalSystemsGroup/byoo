"""Scoring script of the TS-F1 study (hosting platform, by category): tsf1-hosting-platform.md.

Run from the repository root: uv run python docs/surface/studies/tsf1_scoring.py [--check | --write]
No argument prints the blocks. tradelib.py is WP2's, imported unedited from docs/trade-studies/
(WP6f default 2). Standard library only.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "trade-studies"))

import tradelib

STUDY = tradelib.make_study(
    criteria=[
        ("H1", "Serves streamable HTTP for the requests and streams the surface needs", 0.14),
        ("H2", "Holds or reaches a persistent shared store", 0.14),
        ("H3", "Integrates the identity category TS-F3 recommends", 0.08),
        ("H4", "Same artefact locally and hosted, with a disposable counterpart", 0.14),
        ("H5", "Operating burden and cost at a small team's scale", 0.18),
        ("H6", "Lock-in and reversibility", 0.12),
        ("H7", "Stability of the category's providers", 0.12),
        ("H8", "Data location and access control", 0.08),
    ],
    alternatives=[
        ("A", "Managed container service"),
        ("B", "Serverless or function platform"),
        ("C", "Virtual machine the operator runs"),
        ("D", "Platform-as-a-service"),
        ("E", "Self-hosting on the operator's own server"),
    ],
    scores={
        "A": [
            (
                4,
                "one container process serves POST and SSE; requests up to 60 min (Cloud Run); 2025-era session ids need affinity, which is best effort, so one instance",
            ),
            (
                3,
                "the container filesystem is in memory and lost on stop; the store must be a network service or an NFS mount",
            ),
            (4, "the app verifies any provider's tokens; a platform identity is also offered"),
            (5, "the same OCI image runs under a local container runtime with no account"),
            (
                4,
                "no server to patch, scale to zero, a free monthly allowance; the store is a second service to run and pay for (an NFS share for a git store from about USD 164 a month)",
            ),
            (
                4,
                "the image is portable; the service definition and any managed store are the provider's",
            ),
            (5, "large providers, generally available, with a stated free tier and pricing"),
            (
                4,
                "region chosen per service; access by the provider's IAM plus the surface's binding",
            ),
        ],
        "B": [
            (
                2,
                "invocations are capped (30 min on Lambda; 10 ms CPU per request on Workers Free); no process holds a 2025-era session or a listen stream",
            ),
            (
                2,
                "no state between invocations: every call reloads the instance from an external store",
            ),
            (3, "tokens verified in the handler or by the platform's authoriser"),
            (
                2,
                "the code needs the platform's handler shape, and the local counterpart is the provider's emulator, not the hosted artefact",
            ),
            (
                4,
                "near zero cost at a small team's load and no server; limits and cold loads to debug",
            ),
            (2, "the handler shape and the event model are the provider's"),
            (5, "large providers with stated quotas and pricing"),
            (4, "region chosen per function; access by the provider's IAM plus the binding"),
        ],
        "C": [
            (
                5,
                "one long-running process behind a reverse proxy; no platform cap on a request or a stream; sessions held in process",
            ),
            (
                5,
                "a local disk or volume holds any store category beside the service, git files included",
            ),
            (4, "any provider, or one self-hosted on the same machine"),
            (5, "the same image and compose file run locally with no account"),
            (
                2,
                "a fixed small fee (from EUR 5.49 or USD 4 a month) but the operator patches the OS, renews TLS, backs up and watches it",
            ),
            (5, "commodity Linux: the image, compose file and store move to any host"),
            (4, "long-established commodity providers; no user-base figure was fetched"),
            (
                4,
                "location chosen per server (Hetzner lists DE, FI, US, SG); access control is the operator's",
            ),
        ],
        "D": [
            (
                4,
                "a long-running container process; free tiers sleep when idle (Railway Free after 5 to 10 min), paid ones stay up",
            ),
            (
                4,
                "an attached volume (USD 0.15 to 0.25 per GB-month) or a managed Postgres beside the service; a volume ties to one instance",
            ),
            (4, "the app verifies any provider's tokens"),
            (5, "deploys the same Dockerfile; the image runs locally with no account"),
            (
                4,
                "push to deploy with TLS managed; from USD 2.19 to 7 a month per service plus disk, and workspace fees on some",
            ),
            (
                4,
                "the image is portable; a small platform config file and any managed database are not",
            ),
            (
                3,
                "smaller companies than A's and B's providers (Render, Fly.io, Railway), in operation with published prices; no user-base figures fetched",
            ),
            (
                3,
                "regions per provider; access control in the app; the provider's staff and terms apply",
            ),
        ],
        "E": [
            (5, "one long-running process as for C"),
            (5, "the operator's disks hold any store as for C"),
            (4, "any provider, or one self-hosted beside it"),
            (5, "the same image and compose file as for C"),
            (
                1,
                "no provider fee, but hardware, network, public exposure, uptime, TLS and backups are all the operator's time",
            ),
            (5, "nothing provider-specific to undo"),
            (
                3,
                "the parts are stable (a container runtime, Caddy Apache-2.0); the assembled system is ours to keep",
            ),
            (5, "the data stays on the operator's own hardware"),
        ],
    },
)

if __name__ == "__main__":
    sys.exit(
        tradelib.run_cli(
            STUDY, "tsf1-hosting-platform.md", uncertain=("C", "H5", [1, 2, 3]), draws=50000
        )
    )
