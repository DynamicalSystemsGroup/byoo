# Joint view of the hosted choices: TS-F1, TS-F2 and TS-F3

Question: TS-F1, TS-F2, TS-F3
Script: joint_scoring.py
Decision: pending

Status: a joint view for the ACE (WP6f D-1; the scope's "Joint view" row). It recommends and records no decision. Prepared 2026-12-21 by WP6f-U1. It reconciles three studies written in parallel: `tsf1-hosting-platform.md` and `tsf3-identity-provider-and-binding.md` (this unit), and `tsf2-shared-store.md` (WP6f-U0, read on its branch `WP6f-U0` at `8d054b39`, not yet merged with this one). TS-F1's and TS-F3's scores are imported by `joint_scoring.py`, not retyped. TS-F2's alternatives enter by id and name only, so the sums below rank TS-F1 and TS-F3 under each store and do not add TS-F2's own scores; TS-F2's recommendation (B, robust in its study) is folded in as a named constant. When the PM merges U0's study beside this one, nothing here needs to change unless TS-F2's alternatives or recommendation change (see "Checks on this joint view").

## What the ACE decides jointly

Three hosted choices are in play: the hosting platform (TS-F1, a category only), the shared store (TS-F2) and the identity provider and binding (TS-F3, a category only). Under the ACE's ruling of 21:30 the ACE decides TS-F2 outright and only the category of TS-F1 and TS-F3; the chief engineer picks the hosting and identity providers when he goes live. The choice that cannot be made one study at a time is **the store with the hosting category**: a store that needs one writer process with a persistent disk (TS-F2's A and B) fits a virtual machine, a platform-as-a-service with a volume or the operator's own server, is costly on a managed container service (whose filesystem is in memory) and impossible on a function platform; a store reached over the network fits a managed container service better. The identity category is separable: TS-F3's recommendation works on every hosting category and with every store.

## The studies' own recommendations

The TS-F2 row is typed from U0's study (`tsf2-shared-store.md` at `8d054b39`), not checked by `--check`; if that study changes, this row must be updated together with `F2`, `F2_NETWORK` and `F2_RECOMMENDED` in `joint_scoring.py`.

| Study | Recommended | Score | Runner-up | Robustness (the study's verdict) |
|---|---|---|---|---|
| TS-F1 hosting platform | C Virtual machine the operator runs | 4.18 | A Managed container service, 4.12 | not robust: a near tie with A, turning on the operator's burden and on the store |
| TS-F2 shared store (WP6f-U0, `8d054b39`) | B Git store with a shared version ref | 4.30 | F Versioned SQL store (Dolt), 3.56 | robust: B wins 92.7% of random weightings; feasibility is left to this view |
| TS-F3 identity provider and binding | Q MCP authorisation flow with a provider behind it | 4.32 | P External OpenID Connect provider, used directly, 4.24 | not robust between Q and P (one family); robust against R, S, T |

## Dependency table

| From | To | What the choice constrains | Why |
|---|---|---|---|
| TS-F2 store | TS-F1 hosting | whether the host must give one writer a persistent disk | TS-F2 A and B serialise writes in one process over files on its disk; C to G are reached over the network (TS-F2, "Assumptions") |
| TS-F1 hosting | TS-F2 store | which stores can be held beside the service at all | a function platform keeps no disk or process between calls; a managed container's filesystem is in memory and lost on stop (Cloud Run container contract) |
| TS-F3 identity | TS-F1 hosting | whether the identity is the platform's | only R ties identity to a platform; P, Q and S verify a token inside the application on any host |
| TS-F1 hosting | TS-F3 identity | whether a self-hosted provider runs beside the service | on a machine the operator runs, a provider can be a second container; on a managed service it is a hosted provider or another deployment |
| TS-F2 store | TS-F3 identity | whether the store holds a second identity system | the store records the actor and role the surface passes; Flexo MMS brings its own JWT authentication (TS-F2, C11) |
| TS-F1, TS-F2, TS-F3 | the disposable environment | whether each has a local counterpart with no account | ACE ruling 21:30 (3); WP6f default 11 |

## Compatibility matrix

Every category of each study against every category of each of the others. A cell is `compatible` (they hold together at no cost the studies did not already score), `costly` (they can, at the extra cost the reason names) or `incompatible` (they cannot both hold, for the reason given). The matrix is the analyst's reading of the studies and their sources. Short names are the studies' own.

### The grid

<!-- grid:begin -->
TS-F1 (rows) by TS-F2 (columns):

| TS-F1 \ TS-F2 | TS-F2 A Records store and files in git, as is | TS-F2 B Git store with a shared version ref | TS-F2 C RDF quad store (Jena Fuseki, TDB2) | TS-F2 D SQL store (PostgreSQL) | TS-F2 E Flexo MMS | TS-F2 F Versioned SQL store (Dolt) | TS-F2 G S3-compatible object store |
|---|---|---|---|---|---|---|---|
| TS-F1 A Managed container service | costly | costly | costly | compatible | costly | costly | compatible |
| TS-F1 B Serverless or function platform | incompatible | incompatible | costly | costly | costly | costly | costly |
| TS-F1 C Virtual machine the operator runs | compatible | compatible | compatible | compatible | costly | compatible | compatible |
| TS-F1 D Platform-as-a-service | compatible | compatible | costly | compatible | costly | costly | compatible |
| TS-F1 E Self-hosting on the operator's own server | compatible | compatible | compatible | compatible | costly | compatible | compatible |

TS-F1 (rows) by TS-F3 (columns):

| TS-F1 \ TS-F3 | TS-F3 P External OpenID Connect provider, used directly | TS-F3 Q MCP authorisation flow with a provider behind it | TS-F3 R The hosting platform's own identity | TS-F3 S Signed tokens issued by the operator | TS-F3 T Local form: the operating-system user or a flag |
|---|---|---|---|---|---|
| TS-F1 A Managed container service | compatible | compatible | compatible | compatible | incompatible |
| TS-F1 B Serverless or function platform | costly | costly | compatible | compatible | incompatible |
| TS-F1 C Virtual machine the operator runs | compatible | compatible | costly | compatible | incompatible |
| TS-F1 D Platform-as-a-service | compatible | compatible | costly | compatible | incompatible |
| TS-F1 E Self-hosting on the operator's own server | compatible | compatible | costly | compatible | incompatible |

TS-F2 (rows) by TS-F3 (columns):

| TS-F2 \ TS-F3 | TS-F3 P External OpenID Connect provider, used directly | TS-F3 Q MCP authorisation flow with a provider behind it | TS-F3 R The hosting platform's own identity | TS-F3 S Signed tokens issued by the operator | TS-F3 T Local form: the operating-system user or a flag |
|---|---|---|---|---|---|
| TS-F2 A Records store and files in git, as is | compatible | compatible | compatible | compatible | compatible |
| TS-F2 B Git store with a shared version ref | compatible | compatible | compatible | compatible | compatible |
| TS-F2 C RDF quad store (Jena Fuseki, TDB2) | compatible | compatible | compatible | compatible | compatible |
| TS-F2 D SQL store (PostgreSQL) | compatible | compatible | compatible | compatible | compatible |
| TS-F2 E Flexo MMS | costly | costly | costly | costly | costly |
| TS-F2 F Versioned SQL store (Dolt) | compatible | compatible | compatible | compatible | compatible |
| TS-F2 G S3-compatible object store | compatible | compatible | compatible | compatible | compatible |

Cells: 95; compatible 63, costly 25, incompatible 7.
<!-- grid:end -->

### Every cell with its reason, and each category in the disposable environment

<!-- reasons:begin -->
| Pair | Row | Column | Level | Reason |
|---|---|---|---|---|
| TS-F1 with TS-F2 | A | A | costly | the filesystem is in memory and lost on stop: the repository needs an NFS mount and one instance |
| TS-F1 with TS-F2 | A | B | costly | one writer with a persistent disk: on a managed container only an NFS mount with the instance count held at one |
| TS-F1 with TS-F2 | A | C | costly | the RDF server with its own disk is a second deployment beside a scale-to-zero service |
| TS-F1 with TS-F2 | A | D | compatible | a managed SQL service is reached over the network |
| TS-F1 with TS-F2 | A | E | costly | Flexo's stack of services runs beside the container as a second deployment |
| TS-F1 with TS-F2 | A | F | costly | a Dolt server with its own disk is a second deployment, or the vendor's hosting |
| TS-F1 with TS-F2 | A | G | compatible | the provider's object store is reached over the network |
| TS-F1 with TS-F2 | B | A | incompatible | no disk and no process between invocations: no working tree persists and nothing serialises writes |
| TS-F1 with TS-F2 | B | B | incompatible | no persistent disk for the one writer the version ref needs (TS-F2's own trigger) |
| TS-F1 with TS-F2 | B | C | costly | every invocation reaches the RDF server and reloads the instance |
| TS-F1 with TS-F2 | B | D | costly | every invocation opens a connection to the SQL store and reloads the instance |
| TS-F1 with TS-F2 | B | E | costly | every invocation reaches Flexo's services and reloads the instance |
| TS-F1 with TS-F2 | B | F | costly | every invocation reaches the Dolt server and reloads the instance |
| TS-F1 with TS-F2 | B | G | costly | every invocation reloads the instance from the object store |
| TS-F1 with TS-F2 | C | A | compatible | the repository sits on the machine's disk beside one process |
| TS-F1 with TS-F2 | C | B | compatible | the one writer and its repository sit on the machine's disk; a push to a remote backs it up |
| TS-F1 with TS-F2 | C | C | compatible | the RDF server runs as a second container on the same machine |
| TS-F1 with TS-F2 | C | D | compatible | a SQL server runs as a second container, or a managed one is reached |
| TS-F1 with TS-F2 | C | E | costly | Flexo's several services on one small machine are memory and upkeep the operator carries |
| TS-F1 with TS-F2 | C | F | compatible | the Dolt server runs as a second container on the same machine |
| TS-F1 with TS-F2 | C | G | compatible | a provider's object store is reached, or an S3-compatible server runs beside it |
| TS-F1 with TS-F2 | D | A | compatible | the repository sits on a volume attached to the one instance |
| TS-F1 with TS-F2 | D | B | compatible | the one writer holds its repository on an attached volume |
| TS-F1 with TS-F2 | D | C | costly | the RDF server is a second service with its own volume |
| TS-F1 with TS-F2 | D | D | compatible | the providers offer managed Postgres beside the service |
| TS-F1 with TS-F2 | D | E | costly | Flexo's services are several more services to deploy and pay for |
| TS-F1 with TS-F2 | D | F | costly | the Dolt server is a second service with its own volume |
| TS-F1 with TS-F2 | D | G | compatible | an object store is reached over the network |
| TS-F1 with TS-F2 | E | A | compatible | the repository sits on the operator's disk as for C |
| TS-F1 with TS-F2 | E | B | compatible | the one writer and its repository on the operator's disk as for C |
| TS-F1 with TS-F2 | E | C | compatible | the RDF server runs beside it as for C |
| TS-F1 with TS-F2 | E | D | compatible | a SQL server runs beside it as for C |
| TS-F1 with TS-F2 | E | E | costly | Flexo's services on the operator's hardware, as for C |
| TS-F1 with TS-F2 | E | F | compatible | the Dolt server runs beside it as for C |
| TS-F1 with TS-F2 | E | G | compatible | an S3-compatible server runs beside it, or a provider's is reached |
| TS-F1 with TS-F3 | A | P | compatible | the app verifies the provider's tokens; a hosted provider needs no service |
| TS-F1 with TS-F3 | A | Q | compatible | the app is the resource server and publishes its metadata; a hosted provider needs no service |
| TS-F1 with TS-F3 | A | R | compatible | the platform's proxy (IAP) asserts the identity to the service |
| TS-F1 with TS-F3 | A | S | compatible | the app verifies the operator's signature |
| TS-F1 with TS-F3 | A | T | incompatible | a hosted instance with a typed name as identity cannot stop one identity acting as another |
| TS-F1 with TS-F3 | B | P | costly | each invocation verifies the token; the provider's keys are fetched on every cold start |
| TS-F1 with TS-F3 | B | Q | costly | the metadata endpoint and token verification run per invocation, keys fetched on cold starts |
| TS-F1 with TS-F3 | B | R | compatible | the platform's authoriser asserts the identity |
| TS-F1 with TS-F3 | B | S | compatible | each invocation verifies the operator's signature with a configured key |
| TS-F1 with TS-F3 | B | T | incompatible | a hosted instance with a typed name as identity, as for A |
| TS-F1 with TS-F3 | C | P | compatible | the app verifies tokens; the provider is hosted, or runs as a second container |
| TS-F1 with TS-F3 | C | Q | compatible | the app is the resource server; the provider is hosted, or runs as a second container |
| TS-F1 with TS-F3 | C | R | costly | a plain machine has no platform identity; a proxy service must be put in front (Cloudflare Access) |
| TS-F1 with TS-F3 | C | S | compatible | the app verifies the operator's signature |
| TS-F1 with TS-F3 | C | T | incompatible | a hosted instance with a typed name as identity, as for A |
| TS-F1 with TS-F3 | D | P | compatible | the app verifies the provider's tokens |
| TS-F1 with TS-F3 | D | Q | compatible | the app is the resource server and publishes its metadata |
| TS-F1 with TS-F3 | D | R | costly | the PaaS gives no identity proxy; one must be put in front |
| TS-F1 with TS-F3 | D | S | compatible | the app verifies the operator's signature |
| TS-F1 with TS-F3 | D | T | incompatible | a hosted instance with a typed name as identity, as for A |
| TS-F1 with TS-F3 | E | P | compatible | the app verifies tokens; the provider is hosted or runs beside it |
| TS-F1 with TS-F3 | E | Q | compatible | the app is the resource server; the provider is hosted or runs beside it |
| TS-F1 with TS-F3 | E | R | costly | an own server has no platform identity; a proxy service must be put in front |
| TS-F1 with TS-F3 | E | S | compatible | the app verifies the operator's signature |
| TS-F1 with TS-F3 | E | T | incompatible | a hosted instance with a typed name as identity, as for A |
| TS-F2 with TS-F3 | A | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | A | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | A | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | A | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | A | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | B | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | B | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | B | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | B | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | B | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | C | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | C | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | C | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | C | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | C | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | D | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | D | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | D | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | D | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | D | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | E | P | costly | Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer |
| TS-F2 with TS-F3 | E | Q | costly | Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer |
| TS-F2 with TS-F3 | E | R | costly | Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer |
| TS-F2 with TS-F3 | E | S | costly | Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer |
| TS-F2 with TS-F3 | E | T | costly | Flexo's own JWT authentication is a second identity system beside TS-F3's (TS-F2's C11); the surface must be its only writer |
| TS-F2 with TS-F3 | F | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | F | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | F | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | F | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | F | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | G | P | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | G | Q | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | G | R | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | G | S | compatible | the store records the actor and role the surface passes through the step and recognises no identity |
| TS-F2 with TS-F3 | G | T | compatible | the store records the actor and role the surface passes through the step and recognises no identity |

| Study | Category | In the disposable environment | Local counterpart |
|---|---|---|---|
| TS-F1 | A | feasible | the same image under a local container runtime |
| TS-F1 | B | costly | the provider's emulator, not the hosted artefact |
| TS-F1 | C | feasible | the same image and compose file under a local container runtime |
| TS-F1 | D | feasible | the same image under a local container runtime |
| TS-F1 | E | feasible | the same image and compose file under a local container runtime |
| TS-F2 | A | feasible | a repository in a temporary directory |
| TS-F2 | B | feasible | a repository in a temporary directory, nothing outside the uv environment |
| TS-F2 | C | feasible | Fuseki in a local container (a JVM) |
| TS-F2 | D | feasible | PostgreSQL in a local container, or SQLite as its local form |
| TS-F2 | E | costly | Flexo's stack of services in local containers, the heaviest set to start in CI |
| TS-F2 | F | feasible | the Dolt server in a local container |
| TS-F2 | G | costly | a local S3-compatible server whose refusal of a stale If-Match is not verified (TS-F2) |
| TS-F3 | P | feasible | a provider or mock OIDC server in a local container, issuing marked test identities |
| TS-F3 | Q | feasible | a provider in a local container speaking the MCP profile (Keycloak marks it experimental) |
| TS-F3 | R | not feasible | no local counterpart: the platform's header must be faked, which is not the hosted path |
| TS-F3 | S | feasible | a test issuer mints tokens marked synthetic |
| TS-F3 | T | feasible | a flag; but it serves only the local form |
<!-- reasons:end -->

## The recommended set under each store

<!-- conditional:begin -->
The recommended TS-F1 C Virtual machine the operator runs and TS-F3 Q MCP authorisation flow with a provider behind it with each TS-F2 alternative, and the best surviving set under that alternative (by TS-F1's plus TS-F3's weighted score, less 0.10 per costly pair; incompatible sets and sets not feasible in the disposable environment removed). TS-F1 is conditioned on the store as its study states.

| TS-F2 alternative | Recommended set: pairs (F1-F2, F1-F3, F2-F3) | Joint | Disposable | Sum | Best surviving set | Its sum (penalised) | Same as recommended? |
|---|---|---|---|---|---|---|---|
| A Records store and files in git, as is | compatible, compatible, compatible | compatible | feasible | 8.50 | TS-F1 C, TS-F3 Q | 8.50 (8.50) | yes |
| B Git store with a shared version ref (TS-F2's recommendation) | compatible, compatible, compatible | compatible | feasible | 8.50 | TS-F1 C, TS-F3 Q | 8.50 (8.50) | yes |
| C RDF quad store (Jena Fuseki, TDB2) | compatible, compatible, compatible | compatible | feasible | 8.50 | TS-F1 C, TS-F3 Q | 8.50 (8.50) | yes |
| D SQL store (PostgreSQL) | compatible, compatible, compatible | compatible | feasible | 8.50 | TS-F1 A, TS-F3 Q | 8.58 (8.58) | no: TS-F1 A, TS-F3 Q |
| E Flexo MMS | costly, compatible, costly | costly | costly | 8.50 | TS-F1 A, TS-F3 Q | 8.58 (8.38) | no: TS-F1 A, TS-F3 Q |
| F Versioned SQL store (Dolt) | compatible, compatible, compatible | compatible | feasible | 8.50 | TS-F1 C, TS-F3 Q | 8.50 (8.50) | yes |
| G S3-compatible object store | compatible, compatible, compatible | compatible | costly | 8.50 | TS-F1 A, TS-F3 Q | 8.58 (8.58) | no: TS-F1 A, TS-F3 Q |
<!-- conditional:end -->

Reading the table: under TS-F2's recommendation B the recommended TS-F1 C and TS-F3 Q are compatible pair by pair and feasible in the disposable environment, and no other surviving set ranks higher. Under a store reached over the network that a managed container service can use directly (D, G) or that is heavy to keep beside one machine (E), TS-F1's own assumption raises the managed container service's store cell, and A with Q leads by 0.08. Under C (an RDF server) and F (Dolt), the store is a second container that a virtual machine holds at no extra cost, so C with Q holds. G is compatible pair by pair but costly in the disposable environment, because TS-F2 found no local S3-compatible server with a verified conditional write. **Sensitivity to the penalty:** the table uses 0.10 per costly pair; below 0.08, stores C and F also flip TS-F1 to A (A with Q at 8.58 less one costly pair, against C with Q at 8.50 with none). Under TS-F2 A and B no penalty flips it, since A with Q sums 8.44 before any penalty.

## What changes if one recommendation changes

<!-- lead-change:begin -->
For each category of TS-F1 and TS-F3 held in place, the best surviving set under each TS-F2 alternative, and how far it falls behind the best under that TS-F2 alternative (penalised sums).

| Study | Held category | under A | under B | under C | under D | under E | under F | under G |
|---|---|---|---|---|---|---|---|---|
| TS-F1 | A Managed container service | TS-F3 Q, behind by 0.16 | TS-F3 Q, behind by 0.16 | TS-F3 Q, behind by 0.02 | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.02 | TS-F3 Q, behind by 0.00 |
| TS-F1 | B Serverless or function platform | none survives | none survives | TS-F3 Q, behind by 1.42 | TS-F3 Q, behind by 1.50 | TS-F3 Q, behind by 1.40 | TS-F3 Q, behind by 1.42 | TS-F3 Q, behind by 1.50 |
| TS-F1 | C Virtual machine the operator runs | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.08 | TS-F3 Q, behind by 0.08 | TS-F3 Q, behind by 0.00 | TS-F3 Q, behind by 0.08 |
| TS-F1 | D Platform-as-a-service | TS-F3 Q, behind by 0.24 | TS-F3 Q, behind by 0.24 | TS-F3 Q, behind by 0.34 | TS-F3 Q, behind by 0.32 | TS-F3 Q, behind by 0.32 | TS-F3 Q, behind by 0.34 | TS-F3 Q, behind by 0.32 |
| TS-F1 | E Self-hosting on the operator's own server | TS-F3 Q, behind by 0.22 | TS-F3 Q, behind by 0.22 | TS-F3 Q, behind by 0.22 | TS-F3 Q, behind by 0.30 | TS-F3 Q, behind by 0.30 | TS-F3 Q, behind by 0.22 | TS-F3 Q, behind by 0.30 |
| TS-F3 | P External OpenID Connect provider, used directly | TS-F1 C, behind by 0.08 | TS-F1 C, behind by 0.08 | TS-F1 C, behind by 0.08 | TS-F1 A, behind by 0.08 | TS-F1 A, behind by 0.08 | TS-F1 C, behind by 0.08 | TS-F1 A, behind by 0.08 |
| TS-F3 | Q MCP authorisation flow with a provider behind it | TS-F1 C, behind by 0.00 | TS-F1 C, behind by 0.00 | TS-F1 C, behind by 0.00 | TS-F1 A, behind by 0.00 | TS-F1 A, behind by 0.00 | TS-F1 C, behind by 0.00 | TS-F1 A, behind by 0.00 |
| TS-F3 | R The hosting platform's own identity | none survives | none survives | none survives | none survives | none survives | none survives | none survives |
| TS-F3 | S Signed tokens issued by the operator | TS-F1 C, behind by 0.44 | TS-F1 C, behind by 0.44 | TS-F1 C, behind by 0.44 | TS-F1 A, behind by 0.44 | TS-F1 A, behind by 0.44 | TS-F1 C, behind by 0.44 | TS-F1 A, behind by 0.44 |
| TS-F3 | T Local form: the operating-system user or a flag | none survives | none survives | none survives | none survives | none survives | none survives | none survives |
<!-- lead-change:end -->

Reading the table:

- **TS-F1.** Holding A (managed container) in place of C costs 0.16 under TS-F2 B (the store's disk becomes an NFS mount with one instance) and nothing under D, E and G. B (function platform) survives under no git store and trails by 1.40 or more elsewhere. D (PaaS) and E (own server) trail by 0.22 to 0.34 everywhere, and keep TS-F3 at Q.
- **TS-F2.** If the ACE chooses a store other than B, the identity choice is unchanged, and the hosting category moves to A under D, E or G, and stays at C under A, C or F.
- **TS-F3.** Holding P in place of Q costs 0.08 and changes nothing else. R and T survive under no store: R has no counterpart in the disposable environment, and T cannot serve a hosted instance. S trails by 0.44 and changes nothing else.

## Jointly within the chief engineer's operating burden

Under the recommended set, what the chief engineer runs once he goes live is: **one small machine** holding the surface's container, the git store's repository on its disk with a scheduled push to a remote as backup (TS-F2's operating table, row B), and a reverse proxy for TLS; and **an identity provider**, either hosted (an account, no service to run) or self-hosted as a second container on the same machine (a service and its database to back up). That is one machine and, at most, one account, with no managed database. The burden that remains his is the machine's upkeep (patches, TLS renewal, backups, watching it), which is TS-F1's most uncertain cell. If he will not carry it, the next set is TS-F1 A with a store reached over the network (TS-F2 D or G): no machine to patch, but a managed database or bucket to pay for, and the git store's review by pull request is lost. If he accepts a platform-as-a-service, TS-F1 D with TS-F2 B keeps the git store on a volume and removes the patching, at 0.24 behind and with smaller providers (TS-F1, H7).

Not measured: the surface's memory footprint (rdflib and pydantic loaded with an instance), which decides whether the smallest plan of a provider is enough. The costs below use the smallest plans as a lower bound and say so.

## What each provider would cost the chief engineer to operate

The ACE's ruling of 21:30 makes the provider his choice and asks this view to say what each would cost him to operate. The rows are the representative providers of the studies, each under its category; none is recommended as the choice. Prices are those published on the providers' pages on 2026-12-21 (sources in the two studies), before tax, at the smallest plan, for one always-on service; the store's own cost is added where the category needs a separate service for TS-F2 B (a git repository on a disk). Nothing was bought, sized or measured.

| Category | Provider (representative) | Monthly cost at a small team's scale | His operating burden | Lock-in | Reversibility |
|---|---|---|---|---|---|
| TS-F1 C virtual machine | Hetzner Cloud | from EUR 5.49 (Regular Performance); the repository on the machine's disk | patches, TLS renewal, backups, monitoring of one machine | none beyond the machine's address | high: the same image and compose file move to any host |
| TS-F1 C virtual machine | DigitalOcean Droplet | from USD 4.00 (512 MiB, which may be too small; not measured) | as for Hetzner | none beyond the machine's address | high, as for Hetzner |
| TS-F1 A managed container | Google Cloud Run | the service itself within the free monthly allowance at a small team's load if scaled to zero, but the git store needs one instance held and an NFS share: one idle minimum instance of 1 vCPU and 0.5 GiB is about USD 10 a month at the idle rates before the free allowance (computed from the pricing page), and Filestore Basic HDD is about USD 164 a month at its 1 TiB floor for Cloud Run (USD 49 at 100 GiB is offered only to GKE); about USD 175 a month in all, the main cost of this route | the provider's console and IAM; the NFS share as a second service; one instance held for the git store | the service definition and the Filestore share | medium: the image moves; the repository is pushed to a remote anyway |
| TS-F1 A managed container | AWS ECS Express Mode | not priced: Express Mode has no charge of its own, and the Fargate, Application Load Balancer and file-share rates it bills were not fetched (AWS's successor to App Runner, which closed to new customers on 2026-04-30) | as for Cloud Run, with AWS's IAM | as for Cloud Run | medium |
| TS-F1 D platform-as-a-service | Render | USD 7 for 0.5 CPU and 512 MB, plus disk USD 0.25 per GB-month; Pro workspace USD 25 if team features are wanted | push to deploy; TLS and the platform managed; the disk tied to one instance | a small config file; the disk's data must be copied out | high for the image; the repository is pushed to a remote anyway |
| TS-F1 D platform-as-a-service | Fly.io | USD 2.19 for shared-cpu-1x 256 MB (likely too small; not measured), volume USD 0.15 per GB-month | as for Render; a card unlocks USD 5 of monthly usage | as for Render | high, as for Render |
| TS-F1 D platform-as-a-service | Railway | Hobby USD 5 a month including USD 5 of usage; volumes about USD 0.15 per GB-month; Free services sleep after 5 to 10 min | as for Render | as for Render | high, as for Render |
| TS-F1 B function platform | AWS Lambda, Cloudflare Workers | near zero at a small team's load, but TS-F2 B cannot run on it | limits, cold loads, the provider's handler shape | the handler shape and event model | low: the code must be reshaped back |
| TS-F1 E own server | the operator's hardware | no provider fee; his electricity, network and time | everything: hardware, network, public exposure, uptime, TLS, backups | none | high |
| TS-F3 Q or P, hosted provider | Auth0 | Free to 25,000 monthly users and 1,000 machine tokens a month; Essentials from USD 35 (B2C, 500 users) | an account, an application registration per surface, role binding kept at the surface | the provider's user directory; subjects remapped on a move | medium: another OIDC provider is a new issuer, with users re-enrolled |
| TS-F3 Q or P, self-hosted provider | Keycloak (Apache-2.0) | no fee; a second container and its database on the same machine | upgrades (26.8.4 on 2026-12-21; frequent releases), backups of its database; MCP profile features experimental behind flags | none (open source) | high: standard OIDC |
| TS-F3 Q or P, self-hosted provider | ZITADEL (AGPL-3.0) | no fee self-hosted; its own hosted plans not priced here | as for Keycloak | none self-hosted; AGPL binds a modified server we expose | high: standard OIDC |
| TS-F3 R platform identity | Google IAP, AWS Cognito, Cloudflare Access | Cognito: 10,000 monthly users free, machine tokens charged per token with no free tier; Cloudflare Access free to 50 users, then USD 7 per user | little if already on that platform | the surface's code tied to one platform (against the ACE's ruling) | low |
| TS-F3 S operator-signed tokens | none (PyJWT) | no fee | minting, handing out, rotating and revoking tokens by hand | none | high: standard JWT, replaced by Q later |

One line (unchanged in rank by the Filestore price, which makes the managed-container route with a git store about USD 175 a month): under the recommended set the floor is one small machine (from about USD 4 to EUR 5.49 a month) plus a free hosted identity tier or a self-hosted provider beside it, with his time on upkeep as the main cost; a managed container with a managed store removes the upkeep and adds standing charges for the store; a PaaS sits between them.

## Joint verdict

<!-- verdict:begin -->
Joint verdict: the recommended set TS-F1 C, TS-F2 B, TS-F3 Q is jointly feasible and compatible (sum of TS-F1 and TS-F3 8.50), in the disposable environment as hosted, and it is the best surviving set under that store. TS-F1 C with TS-F3 Q is compatible as a pair; with the other stores the pair is compatible and feasible under TS-F2 A, TS-F2 B, TS-F2 C, TS-F2 D, TS-F2 F, costly under TS-F2 E, TS-F2 G and incompatible under none. What changes with the store: under TS-F2 D the best set is TS-F1 A with TS-F3 Q; under TS-F2 E the best set is TS-F1 A with TS-F3 Q; under TS-F2 G the best set is TS-F1 A with TS-F3 Q.
<!-- verdict:end -->

What the ACE decides, then: (1) TS-F2 on its own study, knowing that B asks TS-F1 for one writer with a persistent disk; (2) given that, TS-F1's category: C (a virtual machine), or D (a platform-as-a-service with a volume) if the chief engineer prefers less upkeep at some cost in provider stability; A (a managed container) if TS-F2 is decided as D, E or G, or, by TS-F1's own trigger, if the chief engineer will not patch and back up a machine (C's burden cell at 1), knowing that with TS-F2 B that route carries the NFS share's cost (about USD 175 a month above); (3) TS-F3's category (Q) on its own study, since it is compatible with every hosting category and store that survives.

## Findings for the ACE

1. **A managed container service does not give a persistent disk.** TS-F2's assumptions say that a managed container service, a virtual machine, a platform-as-a-service with a volume and self-hosting "all give a persistent disk". For the representative managed container service the container filesystem is in memory and lost when the instance stops, and NFS mounts are the supported persistent file system (Cloud Run container contract, accessed 2026-12-21). This view therefore marks TS-F2 A and B with TS-F1 A as costly, not compatible. It does not change TS-F2's recommendation; it narrows the hosting categories under which that recommendation is cheap.
2. **The scope's "long-lived sessions"** (TS-F1's criterion) predates the MCP revision 2026-07-28, which has no protocol sessions; TS-F4 decides which revision the surface serves (TS-F1, "Recommendation").
3. **The role binding is operator configuration under every identity category**, since the MCP specification carries no role; whether role assignment should be a governed act of the instance is not asked by the scope (TS-F3, findings).
4. **The joint view is conditional on TS-F2's alternatives as of `8d054b39`.** It folds in TS-F2's recommendation B; it does not import TS-F2's scores, because that study was not on this branch.

## Checks on this joint view

| Constraint | Checked by | Result |
|---|---|---|
| Tables equal the script output; the verdict line is generated from the matrix; TS-F1's and TS-F3's results equal the scores imported | `uv run python docs/surface/studies/joint_scoring.py --check` | pass |
| TS-F2's alternatives and recommendation as used here equal U0's study | the PM's read at merge: `F2` and `F2_RECOMMENDED` in `joint_scoring.py` against the Alternatives and Recommendation of `tsf2-shared-store.md` | equal at `8d054b39` |
| No account, deployment or charge | the reviewer's read: public pages only | none made |

## Sources

- `docs/surface/studies/tsf1-hosting-platform.md` and `tsf1_scoring.py`, and `docs/surface/studies/tsf3-identity-provider-and-binding.md` and `tsf3_scoring.py`, on this branch: the scores, assumptions and sources (each provider's price and stability, accessed 2026-12-21) this view reads.
- `git show 8d054b39:docs/surface/studies/tsf2-shared-store.md` (branch WP6f-U0): TS-F2's alternatives A to G, its recommendation B with its robustness, its assumptions about TS-F1 and TS-F3, and its operating table, read 2026-12-21.
- https://cloud.google.com/filestore/pricing accessed 2026-12-21 - Basic HDD price and instance fee; below 1 TiB only for GKE (provider table).
- https://cloud.google.com/run/pricing accessed 2026-12-21 - idle rates of a minimum instance (provider table).
- https://docs.aws.amazon.com/AmazonECS/latest/developerguide/express-service-overview.html accessed 2026-12-21 - no charge for Express Mode itself; Fargate and a load balancer billed (found by search).
- https://docs.cloud.google.com/run/docs/container-contract accessed 2026-12-21 - in-memory filesystem, NFS volume mounts (finding 1).
- `work-packages/WP6f-scope-of-work.md` (the "Joint view" row, R-10, R-18, R-21, default 11) and `work-packages/WP6f-decisions.md` (the rulings of 21:30), on dev at `aefb4d19`.
