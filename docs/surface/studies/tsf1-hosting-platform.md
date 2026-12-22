# TS-F1: the hosting platform (by category)

Question: TS-F1
Script: tsf1_scoring.py
Decision: pending

## Question and scope

On what kind of platform should the operating surface run when it is hosted (WP6f G6, D-7; amendment 3, "Revision: hosted and collective")? The service is one operations layer with an MCP adapter serving streamable HTTP, a command line, and a shared store (TS-F2), reached by people and agents who hold only a client and an identity (F-14, UC-4).

**What is decided here, and by whom.** The ACE's ruling of Mon 21 Dec 2026, 21:30 (`work-packages/WP6f-decisions.md`): for hosting, the ACE decides only the **category** (for example a managed container service), so the code stays provider-neutral. The **provider** is the chief engineer's choice when he puts the service live, because he holds the accounts and pays. This study therefore scores categories and recommends one category. Providers are named only as representatives, for the cost and stability evidence; the provider-by-provider table of what each would cost him to operate is in the joint view (`joint-hosted-choices.md`, "What each provider would cost the chief engineer to operate").

**The disposable test environment.** The ACE's ruling (3) of 21:30: "disposable" means no account and no charge, on the developer's machine or in the existing CI (WP6f default 11, R-21). Each category is scored with its local counterpart in that environment (criterion H4): what runs there and whether it is the same artefact as the hosted one.

Out of scope: the store (TS-F2), the identity category (TS-F3), the MCP framework (TS-F4). Their effect on this study is in "Assumptions about the other studies" and in the joint view. Nothing here creates an account, deploys, or spends (R-21). All evidence is desk research on public pages, with access dates.

## Desk research

**What the transport asks of a host.** The scope's criterion says "streamable HTTP with long-lived sessions" (amendment 3). The MCP specification changed under it. Its current revision, 2026-07-28, removed protocol-level sessions and the GET stream endpoint: each JSON-RPC request is its own POST, answered by one JSON object or an SSE stream scoped to that request; only `subscriptions/listen` holds a stream open, and SSE streams are not resumable (MCP specification, Streamable HTTP, revision 2026-07-28). The earlier revisions 2025-03-26 to 2025-11-25 used an `Mcp-Session-Id` session and resumable streams, which a server held in memory. SCAT's server is built on FastMCP from the `mcp` library locked at 1.30.0 (`uv.lock`), released 2026-09-07 (PyPI); the library's 2.x line, latest v2.4.1 on 2026-12-21, decodes 2026-07-28 bodies (GitHub release notes). So a host must serve (i) requests that may stream progress for as long as a trial takes, (ii) a long-lived listen stream, and (iii) for 2025-era clients, a session that lands on the same process. (iii) is met by any host that runs one process, and only with affinity by a host that runs several. Which MCP revision the surface serves is TS-F4's; this study scores hosts against all three, and the finding goes to the ACE (see "Recommendation to the ACE").

**What the store asks of a host.** R-10 needs two writers kept apart by `STATE_CHANGED` over one shared state version (candidate need 2). Either one process serialises writes against a store on its own disk, or the store is a network service that gives the version transactionally. A host with no persistent disk can only do the second.

**The categories and their representatives.**

1. **Managed container service** (Google Cloud Run; AWS's ECS Express Mode, which AWS names as the successor of App Runner). Cloud Run: request timeout 1 s to 3600 s, default 300 s (request-timeout page); the container filesystem is in memory and does not persist when the instance stops, and NFS mounts are the supported persistent file system (container contract); session affinity is "best effort" by a cookie and breaks when an instance stops or is saturated (session-affinity page); free tier 180,000 vCPU-seconds, 360,000 GiB-seconds and 2 million requests a month under request-based billing, then USD 0.000024 per vCPU-second active and USD 0.40 per million requests in Tier 1 regions; minimum instances are charged at an idle rate (pricing page). The NFS share a git store would need costs, on Filestore Basic HDD, USD 0.16 per GiB-month plus an instance fee below 1 TiB, about USD 49 a month at 100 GiB; but Basic HDD below 1 TiB is offered only to GKE through its CSI driver, so for Cloud Run the floor is 1 TiB, about USD 164 a month (Filestore pricing page). AWS App Runner closed to new customers on 2026-04-30 with no new features planned (AWS availability-change page), which is the reason it is not a representative.
2. **Serverless or function platform** (AWS Lambda; Cloudflare Workers). Lambda: function timeout 1,800 s (30 min), streamed responses up to 200 MB with bandwidth capped at 2 MBps after the first 6 MB, and Lambda "is designed for short-lived compute tasks that do not retain or rely upon state between invocations" (Lambda quotas page). Workers: 10 ms CPU per HTTP request and 100,000 requests a day on Free, up to 5 min CPU on Paid, 128 MB per isolate (Workers limits page); Python runs on Workers with a set of packages (Python Workers page; the status of the full dependency set of the base, rdflib and pydantic among them, was not checked).
3. **Virtual machine the operator runs** (Hetzner Cloud; DigitalOcean Droplets). Hetzner: from EUR 5.49 a month (Regular Performance, shared vCPU), locations in Germany, Finland, the USA and Singapore (Hetzner Cloud page). DigitalOcean: from USD 4.00 a month (1 vCPU, 512 MiB, 10 GiB SSD, 500 GiB transfer) (Droplet pricing page).
4. **Platform-as-a-service** (Render; Fly.io; Railway; Heroku as a caution). Render: a free web service, USD 7 a month for 0.5 CPU and 512 MB, persistent disk USD 0.25 per GB-month, Postgres from USD 6, workspace plans Hobby USD 0, Pro USD 25 a month (Render pricing). Fly.io: shared-cpu-1x 256 MB USD 2.19 a month billed by the second while running, volumes USD 0.15 per GB-month, Managed Postgres from USD 4, a Free plan with USD 1 credit and USD 5 of usage a month once a card is added (Fly.io pricing). Railway: Free USD 0 with USD 5 a month of usage, services that sleep after 5 to 10 min without outbound traffic, Hobby USD 5, Pro USD 20 per workspace, volumes about USD 0.15 per GB-month (Railway pricing). Heroku announced a move to a "sustaining engineering" model on 2026-02-06 (Heroku blog, and the press that reported it); it is kept as evidence on stability, not as a representative.
5. **Self-hosting on the operator's own server**: the same container image behind a reverse proxy such as Caddy (Apache-2.0, last push 2026-12-21, 80,321 stars; GitHub API), with the operator's own hardware, network and backups.

**The local counterpart of each, in the disposable environment.** A, C, D and E deploy an OCI container image, and the same image runs under a local container runtime with no account; tests that need a runtime skip with a reason where none is present (WP6f default 11). B needs the platform's handler shape (an event function, or a platform adapter) and its local counterpart is the provider's emulator, so the hosted artefact is not the one tested locally.

Stability records (access date 2026-12-21, from the pages under Sources). The unit of choice is a category, so each row is a representative provider. WP2's thresholds (a release within 12 months, maintained, a licence or terms that allow our use, a user base beyond us) are read for a managed service as: generally available, a published price and terms, and in operation. A user-base figure was not found on the public pages for every provider, and the cells say so.

| Alternative | Released | Maintained | Licensed | User base | Accessed | Install |
|---|---|---|---|---|---|---|
| A (Google Cloud Run) | generally available; documented timeout 3600 s, NFS volumes, best-effort affinity | pricing page current; free tier stated | commercial terms; the deployed image is ours (any OSI licence) | Google Cloud customer base; no figure fetched | 2026-12-21 | n/a |
| A (AWS ECS Express Mode) | named by AWS as App Runner's successor | App Runner closed to new customers 2026-04-30, no new features | commercial terms | AWS customer base; no figure fetched | 2026-12-21 | n/a |
| B (AWS Lambda) | generally available; 30 min timeout; streaming 200 MB | quotas page current | commercial terms | AWS customer base; no figure fetched | 2026-12-21 | n/a |
| B (Cloudflare Workers) | generally available; Python Workers documented, package set limited | limits page current | commercial terms | Cloudflare customer base; no figure fetched | 2026-12-21 | n/a |
| C (Hetzner Cloud) | in operation; plans from EUR 5.49 a month | price list current | commercial terms; any OS and software we choose | no figure fetched | 2026-12-21 | n/a |
| C (DigitalOcean Droplets) | in operation; from USD 4.00 a month | price list current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| D (Render) | in operation; plans by CPU and RAM | price list current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| D (Fly.io) | in operation; Machines billed per second | price list current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| D (Railway) | in operation; Free, Hobby, Pro | price list current | commercial terms | no figure fetched | 2026-12-21 | n/a |
| D (Heroku, caution) | in operation | "sustaining engineering" since 2026-02-06 | commercial terms | no figure fetched | 2026-12-21 | n/a |

Marks against the thresholds: **App Runner and Heroku fail "maintained"** in the sense of new development (no new features), which is why neither represents its category. **No row gives a user-base figure**; the managed services pass by being large commercial services in operation, which is weaker evidence than a dependents count. E is a build: its parts are a container runtime and a reverse proxy (Caddy's record is above, under the desk research), and the system is ours.

## Alternatives

| ID | Alternative | Version or commit | Kind |
|---|---|---|---|
| A | Managed container service: the surface's OCI image run by the provider, which scales instances and terminates TLS; the store a network service beside it | category; representatives Google Cloud Run, AWS ECS Express Mode (as of 2026-12-21) | reuse as is |
| B | Serverless or function platform: each request an invocation of a function, no process between calls; the store external | category; representatives AWS Lambda, Cloudflare Workers | reuse as is |
| C | Virtual machine the operator runs: one long-running container (the same image) with a reverse proxy, the store on the machine's disk or a volume | category; representatives Hetzner Cloud, DigitalOcean Droplets | reuse as is |
| D | Platform-as-a-service: the image (or Dockerfile) deployed by push, a long-running process with TLS managed, an attached volume or managed database | category; representatives Render, Fly.io, Railway | reuse as is |
| E | Self-hosting on the operator's own server: the same image and reverse proxy on hardware he runs, exposed to the collective by him | category; parts: a container runtime, Caddy | build |

Each category is scored with its disposable counterpart (H4). The scope's five categories are all kept; none is eliminated by a gate. A Kubernetes cluster (managed or not) was considered and not scored: for one service and a small team it is a managed container service with more to operate, and it adds no case A and C do not cover.

## Criteria and weights

Gates: none. Every category is scored. The marks of the stability record (App Runner, Heroku) are carried into H7 through the choice of representatives.

The weights are the analyst's proposals, each with its reason, and are the ACE's to change. The scope's eight criteria are kept; none is added. H1 is read against the current MCP revision as well as the 2025 one (desk research), and H4 includes the local counterpart in the disposable environment, as the scope asks.

| ID | Criterion | Weight | Kind | Cites | Reason |
|---|---|---|---|---|---|
| H1 | Serves streamable HTTP for the requests and streams the surface needs | 0.14 | other | amendment 3; F-14; R-18 | the hosted form is first-class; a host that cuts a trial or a listen stream breaks it |
| H2 | Holds or reaches a persistent shared store | 0.14 | other | amendment 3; R-10; candidate need 2; TS-F2 | concurrent writers need one shared state version; equal to H1 |
| H3 | Integrates the identity category TS-F3 recommends | 0.08 | other | F-13; R-11; TS-F3 | needed, but every category can verify a token in the app, so it discriminates little |
| H4 | Same artefact locally and hosted, with a disposable counterpart | 0.14 | other | UC-4 (ii); R-18; R-21; WP6f default 11 | hosted tests must run with no account, and the forms must be equal |
| H5 | Operating burden and cost at a small team's scale | 0.18 | reuse | amendment 3 ("lower friction"); ACE ruling 21:30 | the chief engineer operates and pays; the highest weight |
| H6 | Lock-in and reversibility | 0.12 | reversibility | ACE ruling 21:30 (provider-neutral code); notes/architecture-practice.md | the provider is chosen later and may change |
| H7 | Stability of the category's providers | 0.12 | reuse | mission R-12; R-20 | a host that stops developing is a migration later |
| H8 | Data location and access control | 0.08 | other | amendment 3 (collective data products) | collective products need a known location and access; most categories allow it |

## Scores and reasons

Scores are 1 to 5, higher better, and the reasons are the analyst's. Cells score a category through its representatives; nothing was deployed. A's H5 is scored for the category with a store a managed service uses directly; under a git store its NFS share (from about USD 164 a month) would put the honest cell at 2 or 3 (A 3.76 or 3.94), which changes no rank under that store, where C already leads, and is carried in the joint view as the costly pair of TS-F1 A with TS-F2 A or B. H5 for C is the most uncertain cell (how much the chief engineer minds patching and backing up one small machine), and it is varied in the robustness section.

<!-- scores:begin -->
| Criterion | Weight | A Managed container service | B Serverless or function platform | C Virtual machine the operator runs | D Platform-as-a-service | E Self-hosting on the operator's own server |
|---|---|---|---|---|---|---|
| H1 Serves streamable HTTP for the requests and streams the surface needs | 0.140 | 4: one container process serves POST and SSE; requests up to 60 min (Cloud Run); 2025-era session ids need affinity, which is best effort, so one instance | 2: invocations are capped (30 min on Lambda; 10 ms CPU per request on Workers Free); no process holds a 2025-era session or a listen stream | 5: one long-running process behind a reverse proxy; no platform cap on a request or a stream; sessions held in process | 4: a long-running container process; free tiers sleep when idle (Railway Free after 5 to 10 min), paid ones stay up | 5: one long-running process as for C |
| H2 Holds or reaches a persistent shared store | 0.140 | 3: the container filesystem is in memory and lost on stop; the store must be a network service or an NFS mount | 2: no state between invocations: every call reloads the instance from an external store | 5: a local disk or volume holds any store category beside the service, git files included | 4: an attached volume (USD 0.15 to 0.25 per GB-month) or a managed Postgres beside the service; a volume ties to one instance | 5: the operator's disks hold any store as for C |
| H3 Integrates the identity category TS-F3 recommends | 0.080 | 4: the app verifies any provider's tokens; a platform identity is also offered | 3: tokens verified in the handler or by the platform's authoriser | 4: any provider, or one self-hosted on the same machine | 4: the app verifies any provider's tokens | 4: any provider, or one self-hosted beside it |
| H4 Same artefact locally and hosted, with a disposable counterpart | 0.140 | 5: the same OCI image runs under a local container runtime with no account | 2: the code needs the platform's handler shape, and the local counterpart is the provider's emulator, not the hosted artefact | 5: the same image and compose file run locally with no account | 5: deploys the same Dockerfile; the image runs locally with no account | 5: the same image and compose file as for C |
| H5 Operating burden and cost at a small team's scale | 0.180 | 4: no server to patch, scale to zero, a free monthly allowance; the store is a second service to run and pay for (an NFS share for a git store from about USD 164 a month) | 4: near zero cost at a small team's load and no server; limits and cold loads to debug | 2: a fixed small fee (from EUR 5.49 or USD 4 a month) but the operator patches the OS, renews TLS, backs up and watches it | 4: push to deploy with TLS managed; from USD 2.19 to 7 a month per service plus disk, and workspace fees on some | 1: no provider fee, but hardware, network, public exposure, uptime, TLS and backups are all the operator's time |
| H6 Lock-in and reversibility | 0.120 | 4: the image is portable; the service definition and any managed store are the provider's | 2: the handler shape and the event model are the provider's | 5: commodity Linux: the image, compose file and store move to any host | 4: the image is portable; a small platform config file and any managed database are not | 5: nothing provider-specific to undo |
| H7 Stability of the category's providers | 0.120 | 5: large providers, generally available, with a stated free tier and pricing | 5: large providers with stated quotas and pricing | 4: long-established commodity providers; no user-base figure was fetched | 3: smaller companies than A's and B's providers (Render, Fly.io, Railway), in operation with published prices; no user-base figures fetched | 3: the parts are stable (a container runtime, Caddy Apache-2.0); the assembled system is ours to keep |
| H8 Data location and access control | 0.080 | 4: region chosen per service; access by the provider's IAM plus the surface's binding | 4: region chosen per function; access by the provider's IAM plus the binding | 4: location chosen per server (Hetzner lists DE, FI, US, SG); access control is the operator's | 3: regions per provider; access control in the app; the provider's staff and terms apply | 5: the data stays on the operator's own hardware |
<!-- scores:end -->

## Result

<!-- result:begin -->
| Alternative | Weighted score | Rank |
|---|---|---|
| A Managed container service | 4.12 | 2 |
| B Serverless or function platform | 2.96 | 5 |
| **C Virtual machine the operator runs** | **4.18** | 1 |
| D Platform-as-a-service | 3.94 | 4 |
| E Self-hosting on the operator's own server | 3.96 | 3 |
<!-- result:end -->

## Robustness

<!-- robustness:begin -->
Winner at the base weights: C Virtual machine the operator runs.

One weight at a time (the weight of one criterion from 0.00 to 0.80 in steps of 0.001, the others rescaled in proportion); the winner from each weight on:

- H1 Serves streamable HTTP for the requests and streams the surface needs: 0.00 A; 0.09 C
- H2 Holds or reaches a persistent shared store: 0.00 A; 0.11 C
- H3 Integrates the identity category TS-F3 recommends: 0.00 C
- H4 Same artefact locally and hosted, with a disposable counterpart: 0.00 C
- H5 Operating burden and cost at a small team's scale: 0.00 C; 0.20 A
- H6 Lock-in and reversibility: 0.00 A; 0.06 C
- H7 Stability of the category's providers: 0.00 C; 0.17 A
- H8 Data location and access control: 0.00 C; 0.25 E

Random weights (Dirichlet(1), 50000 draws, seed 0): A 33.2%; B 0.0%; C 41.5%; D 2.1%; E 23.2%.
Random score error (plus or minus 1 per cell, base weights, 50000 draws, seed 1): A 40.7%; B 0.0%; C 31.9%; D 20.2%; E 7.1%.
Both perturbed (50000 draws, seed 2): A 31.0%; B 0.9%; C 32.8%; D 14.0%; E 21.3%.

Most uncertain cell (C Virtual machine the operator runs on H5 Operating burden and cost at a small team's scale), varied over 1 to 3:

| Score | A Managed container service | B Serverless or function platform | C Virtual machine the operator runs | D Platform-as-a-service | E Self-hosting on the operator's own server | Winner |
|---|---|---|---|---|---|---|
| 1 | 4.12 | 2.96 | 4.00 | 3.94 | 3.96 | A |
| 2 | 4.12 | 2.96 | 4.18 | 3.94 | 3.96 | C |
| 3 | 4.12 | 2.96 | 4.36 | 3.94 | 3.96 | C |
<!-- robustness:end -->

Robustness verdict: not robust; C and A are a near tie and the order between them turns on two things outside this study. C leads at the base weights (4.18 against A's 4.12) and wins 41.5% of random-weight draws, but A wins more of the random score errors (40.7% against 31.9%) and they are level with both perturbed (32.8% against 31.0%). The lead flips to A if the weight of H5 (burden) passes 0.20, of H7 (stability) passes 0.17, if H2 (store) falls below 0.11 or H1 below 0.09, or if C's burden cell is 1 instead of 2. The two things are the chief engineer's own tolerance for keeping one machine patched and backed up (H5), and the store TS-F2 recommends (H2): a store on local disk (git files, an embedded store) favours C; a store that is itself a network service raises A's H2 to 4 and makes A lead on this study alone (4.26 against 4.18); the joint view adds that A leads jointly only under a store a managed service uses directly (SQL, an object store, Flexo MMS), not under one that runs as a second container (an RDF server, Dolt). B is last under every perturbation and E leads only when data location weighs over 0.25. D is the low-burden form of C, behind on stability and data location.

## Assumptions about the other studies

- **TS-F2 (shared store).** Written in parallel by WP6f-U0; its study at `8d054b39` (branch WP6f-U0) recommends a git store with a shared version ref, which needs one writer with a persistent disk, the case that favours C (see the joint view). Under a store on the service's own disk (plain files in git, an embedded RDF store, SQLite), C, D and E hold it beside the process and serialise writes in one process; A and B cannot, and need it moved to a network store. Under a store that is a network service (a SQL server, an RDF server, Flexo MMS, an object store), every category reaches it, A's H2 rises to 4, and A leads. The joint view states both cases.
- **TS-F3 (identity).** The leading category (TS-F3: the MCP authorisation flow with a provider behind it) is verified in the application from a bearer token, so every category integrates it (H3 4); only B's handler shape adds work. If TS-F3 chose the hosting platform's own identity, H3 would favour A and B (IAP or an authoriser) and H6 would fall for every managed category; the joint view states it.
- **TS-F4 (MCP framework).** If the surface serves only the 2026-07-28 revision (no sessions), H1 equalises A with C (no affinity needed), and B rises on H1 to 3. If it also serves 2025-era clients through the locked library's sessions, one process (or affinity) is needed, which is what the H1 cells score.

## Recommendation to the ACE

This is a recommendation, not a decision: the ACE decides the category and records it in `work-packages/WP6f-decisions.md`; the provider is the chief engineer's choice when he goes live (ACE ruling, 21:30).

The recommendation is the category **C, a virtual machine the operator runs**, holding the surface as **one long-running OCI container** with the store on its disk or volume, behind a reverse proxy that terminates TLS; with **A, a managed container service, as the equal alternative** that the ACE should take instead if TS-F2 is decided as a store a managed service uses directly (SQL, an object store), or if the chief engineer does not want to patch and back up a machine. The lead is 0.06 and not robust. What both categories share, and what the code must hold to stay provider-neutral, is the same in either case: one OCI image, configured by environment, that serves streamable HTTP on one port and reaches the store through TS-F2's adapter, with no provider SDK in the surface. With that, moving between C, A and D is a redeployment of the same image, which is why the category choice is cheap to reverse now and why the provider choice can wait for the chief engineer.

| Alternative | Outcome | Why | Revisit trigger |
|---|---|---|---|
| A | not recommended | 0.06 behind C (4.12 against 4.18) and level under perturbation; no server to patch, but its filesystem is lost on stop, so the store must be a network service, and 2025-era sessions need one instance or best-effort affinity | TS-F2's decision is a store a managed service uses directly, such as SQL or an object store (A then leads, 4.26 alone, by 0.08 jointly), or the chief engineer states he will not patch and back up a machine (C's H5 to 1, A leads) |
| B | not recommended | last under every perturbation (2.96); capped invocations, no state between calls and a handler shape of the provider's, so the hosted artefact is not the one tested locally | the surface serves only the 2026-07-28 revision with no listen stream, the store is a network service, and a provider runs the unmodified image as a function |
| C | recommended | highest at the base weights (4.18) but a near tie with A; holds any store beside one process, no cap on requests or streams, the same image locally, commodity and reversible; costs the operator's time on patching, TLS and backups | the chief engineer's burden on a machine proves higher than a managed service's (A), or the instance must run on more than one machine (then A or D with a network store) |
| D | not recommended | 3.94; the low-burden form of C (push to deploy, volumes, TLS managed), behind on provider stability and data location, and free tiers sleep | a PaaS provider the chief engineer already pays for offers a persistent volume and a paid always-on service, which makes D C without the patching |
| E | not recommended | 3.96; best on data location and lock-in, worst on burden: the hardware, network, public exposure and uptime are his | the collective's data must stay on hardware the chief engineer holds, or data location weighs over 0.25 |

Consequence for other studies and the mission: the surface ships as one OCI image (D-7, `deploy/`) whose disposable counterpart is that image under a local container runtime, which is the reading of WP6f default 11. **Finding for the ACE:** the scope's H1 wording, "long-lived sessions", predates the MCP revision 2026-07-28, which has no sessions; whether the surface serves that revision, the 2025 one, or both is TS-F4's, and H1's cells hold for either. No mission change is needed.

## Checks on this study

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output | `uv run python docs/surface/studies/tsf1_scoring.py --check` | pass |
| WP2's form (headings, tables, sources, recommendation table); WP2's checker is not extended to `docs/surface/` (WP6f default 2) | the reviewer's read against `docs/trade-studies/README.md` and `notes/architecture-practice.md` | see the unit's report |
| No account, deployment or charge | the reviewer's read: the study rests on public pages only | none made |

## Sources

- [general] https://modelcontextprotocol.io/specification/2026-07-28/basic/transports/streamable-http accessed 2026-12-21 - revision 2026-07-28 removed protocol-level sessions and the GET stream; request-scoped SSE; listen streams; no resumption
- [general] https://modelcontextprotocol.io/specification/latest/basic/transports accessed 2026-12-21 - earlier revisions used an initialize handshake and connection-scoped sessions
- [general] https://pypi.org/pypi/mcp/json accessed 2026-12-21 - mcp 1.30.0 uploaded 2026-09-07, MIT; 2026 release dates
- [general] https://api.github.com/repos/modelcontextprotocol/python-sdk/releases/latest accessed 2026-12-21 - v2.4.1 on 2026-12-21; decodes 2026-07-28 bodies
- [general] uv.lock and packages/scat-tools/src/scat_tools/mcp_server/server.py on dev at aefb4d19 accessed 2026-12-21 - mcp 1.30.0 locked; FastMCP streamable HTTP app
- [A] https://docs.cloud.google.com/run/docs/configuring/request-timeout accessed 2026-12-21 - timeout 1 to 3600 s, default 300 s
- [A] https://docs.cloud.google.com/run/docs/container-contract accessed 2026-12-21 - in-memory ephemeral filesystem; NFS volume mounts
- [A] https://docs.cloud.google.com/run/docs/configuring/session-affinity accessed 2026-12-21 - best-effort affinity by cookie
- [A] https://cloud.google.com/run/pricing accessed 2026-12-21 - free tier and Tier 1 prices; idle minimum instances
- [A] https://cloud.google.com/filestore/pricing accessed 2026-12-21 - Basic HDD USD 0.16 per GiB-month, instance fee below 1 TiB, about USD 49 at 100 GiB; below 1 TiB only for GKE via the CSI driver
- [A] https://docs.aws.amazon.com/apprunner/latest/dg/what-is-apprunner.html accessed 2026-12-21 - App Runner closed to new customers from 2026-04-30; ECS Express Mode recommended (found by search; AWS docs and Wikipedia agree)
- [B] https://docs.aws.amazon.com/lambda/latest/dg/gettingstarted-limits.html accessed 2026-12-21 - 1,800 s timeout; streamed responses 200 MB, 2 MBps after 6 MB; short-lived stateless design
- [B] https://developers.cloudflare.com/workers/platform/limits/ accessed 2026-12-21 - 10 ms CPU and 100,000 requests a day on Free; 128 MB per isolate
- [B] https://developers.cloudflare.com/workers/languages/python/ accessed 2026-12-21 - Python Workers and their package set
- [C] https://www.hetzner.com/cloud/ accessed 2026-12-21 - from EUR 5.49 a month; locations
- [C] https://www.digitalocean.com/pricing/droplets accessed 2026-12-21 - from USD 4.00 a month
- [D] https://render.com/pricing accessed 2026-12-21 - instance prices, disk USD 0.25 per GB-month, Postgres, workspace plans
- [D] https://docs.fly.io/about/pricing accessed 2026-12-21 - USD 2.19 shared-cpu-1x, volumes USD 0.15 per GB-month, Free plan credit
- [D] https://railway.com/pricing accessed 2026-12-21 - plans, sleep on Free, volume price
- [D] https://www.heroku.com/blog/an-update-on-heroku/ accessed 2026-12-21 - move to a sustaining engineering model (dated 2026-02-06 by the press reports found with it)
- [E] https://api.github.com/repos/caddyserver/caddy accessed 2026-12-21 - Apache-2.0, last push 2026-12-21, 80,321 stars
- [general] work-packages/WP6f-scope-of-work.md and work-packages/WP6f-decisions.md on dev at aefb4d19 accessed 2026-12-21 - the criteria, R-10, R-18, R-21, default 11, and the ACE's rulings
