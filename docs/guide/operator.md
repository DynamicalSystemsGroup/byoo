# Operator's guide

> **Superseded.** This page describes byoo 0.1.0, the first mission's surface; `MISSION-2.md` replaces it (deliverable D-8). Here *operator* means the person who runs the service, whom Mission 2 calls the custodian.

For the person who runs the hosted service: one container that serves one instance of one pairing to a collective
of people and agents, with its store on one volume, behind a proxy that holds the TLS certificate. Where a step
needs an account, a provider or a payment, it is yours and is marked **your step, not run here**.

## What you need

- A container runtime with `docker compose`, and `python3`, to try the disposable form on your machine. It needs no
  account and costs nothing.
- For the real service: a host that runs one long-running container with a persistent volume, a DNS name, an
  OpenID Connect identity provider, and a pairing to serve. The service image carries the `git` program it needs.
- The files named below are in the repository's `deploy/` folder. The readiness record (`docs/surface/readiness.md` in the repository)
  says what is ready and lists your steps in full; `deploy/README.md` describes each file.

## Trying it for yourself

There is no mode of the hosted service without an identity provider. Every call is checked against a token: the
built-in verifier reads the tokens of an OpenID Connect provider, and the only other check is a token hook, a
module of your own named by `BYOO_SURFACE_TOKEN_HOOK`. The hook that ships is the disposable form's, which makes
test identities and is for that form only. So to try the service on your own machine, use the disposable form below:
it is the docker compose path of `deploy/README.md`, with its own throwaway identities. No token is made up for a
hosted service.

To try the ANT and SCAT entries in the disposable environment, run `deploy/disposable/up.sh --entries ant,scat` (after rebuilding the image once, which now installs both entries' packages): the service serves both by name, the instance `ant-1` runs the first name given, and `ana`, `bo` and `bot` are bound in the roles of each entry.

## Start the disposable form

Build the image once and pull the proxy image once (these two steps reach the internet), then bring it up:

    docker compose --file deploy/compose.yaml build
    docker pull caddy:2.8.4-alpine
    deploy/disposable/up.sh

`up.sh` prints one throwaway bearer value for each of three test identities (`ana`, `bo` and `bot`), starts the
service and its proxy, waits until the service is healthy, and ends with a line that begins `up: https://surface.test:8443/mcp`.
The proxy is published on `127.0.0.1:8443` only. The instance is `crates-1`, a synthetic pairing named `crates`.

Call it as an MCP client at `https://surface.test:8443/mcp`, with the name `surface.test` resolving to `127.0.0.1`
and the proxy's local root certificate trusted for the session (`deploy/README.md` shows how to copy it out). Each
call carries `Authorization: Bearer <value>`. The first call is `surface.start`, by `ana` or `bo`. The command
line does the same in its remote mode, with the value in `BYOO_SURFACE_TOKEN`:

    byoo --service https://surface.test:8443/mcp whoami

Stop it and keep the store with `deploy/disposable/down.sh`; throw everything away with `deploy/disposable/reset.sh`.
Test identities exist in this form only.

## Configure

The service is configured by environment alone. Each setting has an option on the command line of the same meaning;
the environment variable is the one to use in a container.

| Setting | Default | If it is missing or wrong |
|---|---|---|
| `BYOO_SURFACE_HTTP` | unset (off) | Off serves one local client, not a hosted service. The image sets it on. |
| `BYOO_SURFACE_HOST` | `127.0.0.1` | The address the service binds. The image sets `0.0.0.0`. An address that does not resolve or is not this machine's stops the service, naming this setting. |
| `BYOO_SURFACE_PORT` | `8000` | A port that is not a whole number from 0 to 65535, or is already taken, stops the service, naming this setting. |
| `BYOO_SURFACE_STORE` | unset | The store's root directory; required. The image sets `/var/lib/byoo-surface/store`, on the volume. |
| `BYOO_SURFACE_INSTALLED` | unset | The pairings the service may serve, `module:attribute` references, comma-separated. With none (and no `BYOO_SURFACE_OPERATOR`) the service stops. A module that cannot be imported stops it, naming it. |
| `BYOO_SURFACE_EXPORT` | unset | The folder the data product is kept in, rebuilt after every landing. Unset: the folder next to the store root, named after it with `-products` added (the image's is `/var/lib/byoo-surface/store-products`, on the volume). |
| `BYOO_SURFACE_BINDINGS` | unset | The binding file (see below); required. A missing or unreadable file stops the service. |
| `BYOO_SURFACE_INSTANCE` | unset | The instance served; required. One service serves one instance. |
| `BYOO_SURFACE_ENTRY` | unset | The installed pairing the instance is first started under. Needed until the instance has started; a different one afterwards is refused. |
| `BYOO_SURFACE_RESOURCE` | unset | The service's own URL, `https://<your name>/mcp`: the audience every token must name. Required. A placeholder host (`.invalid`, `.example`, `.test`, `example.com`), a URL that is not https, or one with a user name, query or fragment stops the service. |
| `BYOO_SURFACE_ISSUER` | unset | The identity provider's issuer URL, exactly as its tokens state it; required and held to the same rules as the resource. |
| `BYOO_SURFACE_JWKS_URL` | unset | The provider's key set URL. Unset, it is read from the issuer's discovery document. Not allowed together with `BYOO_SURFACE_TOKEN_HOOK`. |
| `BYOO_SURFACE_KEY_GRACE_SECONDS` | `900` | How long past the key set's 600 second life the service keeps accepting tokens while the provider cannot be reached. A whole number from 0 to 86400: above 86400 stops the service; above 3600 it starts with a warning. 0 refuses every token as soon as the keys lapse. |
| `BYOO_SURFACE_ALLOWED_HOSTS` | unset | The Host values answered, comma-separated. Unset, only the resource URL's own host. Another Host is answered 421. A wildcard stops the service. |
| `BYOO_SURFACE_ALLOWED_ORIGINS` | unset | The Origin values answered. Unset, only the resource URL's own origin. Another Origin is answered 403. A wildcard stops the service. |
| `BYOO_SURFACE_LOG_DETAIL` | `fixed` | `fixed` or `full`. Leave it unset: `full` is refused unless the resource and the bind address are on the local machine. |
| `BYOO_SURFACE_TEST_IDENTITIES` | unset | Never set it on a hosted service. It is accepted only on a resource whose host is reserved for tests. |
| `BYOO_SURFACE_TOKEN_HOOK` | unset | An operator's own token check in place of the built-in verifier. The disposable form uses one; a hosted service does not. |
| `BYOO_SURFACE_ACTOR` | unset | For one local client only. Setting it on a hosted service stops it: the identity comes from each call's token. |
| `BYOO_SURFACE_OPERATOR` | unset | Advanced: your own `module:attribute` that builds the whole surface. When given, the store, installed pairings and binding file are not read. |

When the service stops at start it writes one line naming the setting and exits; nothing is served. When it starts,
the first line begins `byoo-surface: instance` and names the instance, the resource, the issuer and the hosts
answered. Read it against what you set. `deploy/hosted.env` is the example environment, with placeholders only: as it
stands the service refuses to start on it.

The proxy passes the Host header on as it came, so unset allowed hosts work when the resource URL's host is the
proxy's site name on the default port. Otherwise set the two allowed lists (`deploy/README.md` has an example).

## Identities and roles

Every call carries a token. The service verifies it (signature, issuer, audience equal to the resource URL,
expiry) and then looks the identity up in the binding file, which you write and mount read-only. It is JSON,
`{"bindings": [...]}`, and it is given to the service by `BYOO_SURFACE_BINDINGS` (the command line's local mode
takes `--bindings`). For one operator, the whole file is:

    {"bindings": [
      {"instance": "instance-1", "subject": "me", "actor": "Me", "role": "keeper",
       "clients": ["my-client"],
       "capabilities": ["start", "snapshot", "return", "migrate", "admit-outside"]}
    ]}

The `capabilities` line is your grant for the acts that belong to no process (explained below), and it must list
`admit-outside` for the command in "When the store was changed outside the surface" to work. Each entry has
`instance`, `subject`, `actor` and `role`; `capabilities`, `test`, `clients` and `issuer` are optional (`issuer`
defaults to the service's own). With several people and an agent:

    {"bindings": [
      {"instance": "instance-1", "subject": "ana", "actor": "Ana", "role": "keeper",
       "clients": ["ana-client"]},
      {"instance": "instance-1", "subject": "bot", "actor": "Bot", "role": "robot",
       "clients": ["bot-client"]}
    ]}

An entry says which subject of the issuer is which actor, in which role of the pairing's process, and through
which clients. `role` is a role the pairing declares; what the role may do is the pairing's to decide, and the
service never softens a refusal. With no entry for the identity, or with a client the entry does not list, the call
is refused as `surface:unbound`; so is every call when the file has no entries. A call with no token, or a token
for another resource, gets the transport's 401.

Four acts belong to no process: starting an instance, `surface.snapshot`, `surface.return` and `surface.migrate`.
By default any bound identity may take a snapshot, and only an identity in a person role may start, return or
migrate; the rest is refused as `surface:not-granted`. An entry may carry `"capabilities"`, a list that replaces
the defaults, for example `["start", "snapshot", "return", "migrate"]`. Test identities (`"test": true`) are for
the disposable form: every act of one is recorded under `synthetic:` before its actor's name.

## Collective use

Several people and agents write to one instance, each as their own bound actor and role. Every act makes a new
version of the state, and a trial (`mode` `trial`) is made against the version it saw.

**Two writers from the same version.** Ana and Bo each trial an action from one version. Ana lands hers; the state
moves. When Bo lands his trial, the base refuses it: the refusal's `kind` is `state-changed` (the base's
`STATE_CHANGED`), and beside it the answer carries `since`, the acts landed since his trial. Nothing of Bo's was
written. He reads what changed, makes a new trial and lands that. Any act moves the version, a waiver or a signature
included, so a trial made before one is also refused.

Two other answers are not refusals of the base:

- `surface:busy`: the version kept moving under one landing and the service gave up after three tries. Nothing was
  written; call again.
- `surface:version-moved`: a start, snapshot, return or migration found the state moved from the version its caller
  looked at. Look again, then repeat the act on the current state.

**Changes made to the store from outside.** Do not edit the repository on the volume. If anyone does, every read
and write on the instance is answered `surface:outside-change` (see the section "When the store was changed outside
the surface" below).

**Snapshots.** `surface.snapshot` names a version; `surface.snapshots` lists them; `surface.snapshot-read` shows
one; `surface.return` makes a new version with the snapshot's state and keeps every record and trajectory entry.

**Migrating.** After a hosted `surface.migrate` the instance runs under the revision's name. The revision must be
among `BYOO_SURFACE_INSTALLED`, and the service must be restarted with `BYOO_SURFACE_ENTRY` unset or set to the new
name: restarting with the old one stops the service with `instance X runs under Y, not Z`. The local command line
then needs the revision among its `--installed` too.

## When the store was changed outside the surface

The service compares the version with the last version it wrote itself, the record files with their names, and the
snapshot tags with the snapshots taken. If anything differs, because someone committed to the repository or moved
a tag, every read and write on the instance is answered `surface:outside-change`, naming the commits and their
claimed authors, and nothing is written on top of it. Users see that answer from every operation until you resolve
it. There are two ways out, each recorded as one act with your actor, role and justification, and the outside
commits stay in git's history:

- admit the state as it now is, when it is admissible (it is judged as a model entering the base);
- return to the last version the surface wrote.

The hosted service offers no operation for either yet (it is listed as future work), so you run the local command
on the machine that holds the store, against the same store folder the service uses, with the service stopped or
idle. `--installed` takes the same `module:attribute` references as `BYOO_SURFACE_INSTALLED`, `--bindings` the same
binding file, and `--actor` the `subject` of your entry in it:

    byoo --installed MODULE:ATTRIBUTE --store DIR --instance NAME --bindings FILE --actor me admit-outside --justification "the scales were read again"
    byoo --installed MODULE:ATTRIBUTE --store DIR --instance NAME --bindings FILE --actor me return --outside --justification "back to what was landed"

Both need a grant. `admit-outside` has no default grant, and `return` is a person's by default, but a
`capabilities` list in an entry replaces the defaults: so your entry in the binding file must list both, as the
example above does (`"capabilities": ["admit-outside", "return"]` at least). Without them the answer is
`surface:not-granted` and nothing is written. The local form's default binding (when no `--bindings` is given) grants them,
and binds whoever the local actor is in every person role of the pairing, so with none one person holds every role
and separation of duties needs a binding file; the log records the role each act was made in, and a local actor's
name is not checked. A binding file you write, and so a hosted service's, never grants what it does not list.
The other way out is to restore a backup made before the change (next section).

## Back up and restore the store

The store is a directory of bare git repositories on the volume, one per instance, named for the instance with a
hyphen and twelve hexadecimal digits before `.git`. The repository is the whole state: the version, history,
snapshots, kept trials and records. Make a backup from the host (or in the container) with

    git -C STORE/INSTANCE_REPOSITORY bundle create BACKUP_FILE --all

and restore it into an empty store, with the service stopped, with

    git clone --mirror BACKUP_FILE STORE/INSTANCE_REPOSITORY

then start the service and read `surface.state`: it gives the version and digest the instance had when the bundle
was made. `git push --mirror` to a remote of your own is the other way to copy a repository. Two containers must
never share one volume, and a network share is not supported.

## Health and readiness

- `GET /healthz`: an empty 200 when the store answers, 503 when it does not (the store's root is gone, or the
  instance has vanished). It takes no token and is answered whatever the Host header. The container's health check
  fetches it.
- `/mcp`: the service itself. With no token, or a token for another resource, it answers 401 with a
  `WWW-Authenticate` header naming the protected resource.

From a machine off the host, `https://<your name>/healthz` should answer 200 and `https://<your name>/mcp` with no
token should answer 401.

## What you supply yourself

Each of these is **your step, not run here**: the provider and its account, the DNS name and the contact address in
`deploy/proxy/Caddyfile`, the identity provider and its registration (the service is a resource whose audience is
the resource URL; one client for each person's MCP client and one client-credentials identity for each agent; the
provider never sets the test marker), the installed pairings, the binding file, the image build and push, opening
ports 80 and 443, the first deploy, the backup schedule and a restore drill, monitoring, and the cost. The
readiness record (`docs/surface/readiness.md` in the repository) numbers them and says how to check each.

## How an author's entry reaches a hosted service

A hosted service serves only the pairings you have installed. It has no operation for adding one. An author
assembles and checks an entry with the base's own interface, then gives you a `module:attribute` reference to the
installed pairing. You make that module importable in the container, from a folder you mount as the working
directory (as the disposable form does) or from an image of your own built on the service's, and add the reference
to `BYOO_SURFACE_INSTALLED`. Restart the service; a pairing the service refuses to offer is listed with its reasons
by `surface.entries`. This is **your step, not run here**. The operations a pairing then offers are in the
[reference](../reference/README.md).
