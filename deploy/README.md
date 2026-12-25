# deploy/: the surface's deployable service and its disposable environment

The surface's hosted form is one OCI container (the MCP adapter over streamable HTTP, the git store on one
persistent volume) behind a reverse proxy that terminates TLS: the hosting category decided for the surface.
The provider is not chosen here. Nothing in this folder creates an account, deploys to a provider, exposes a
service publicly or spends money; the steps that do are the operator's who goes live, listed in
`docs/surface/readiness.md`.

## The files

| File | What it is |
|---|---|
| `Containerfile` | The service image: Python 3.12 (base image pinned by tag), the `git` program, the packages the service imports (the surface and the base) and every entry's package (each workspace package that declares a `byoo_surface.entries` entry point), synced by name (no extras; not the whole workspace), installed from `uv.lock` with no development tools, a user of its own (uid 10001, not root), the persistent volume `/var/lib/byoo-surface` (the git store's repositories), port 8000, the hosted form's defaults as environment (`BYOO_SURFACE_HTTP=1`, `BYOO_SURFACE_HOST=0.0.0.0`, `BYOO_SURFACE_PORT=8000`, `BYOO_SURFACE_STORE=/var/lib/byoo-surface/store`), a health check on the readiness route `/healthz` at the port and bind address the environment sets (empty body, 200 when the store answers, 503 when not; answered whatever the Host header), and the entry point `python -m byoo_surface.mcp` with no command: it is configured by environment alone. It holds no operator module and no test code. |
| `Containerfile.dockerignore` | The build context's rules for the `Containerfile` (the context is the repository root; BuildKit reads this file beside the Containerfile, under its name): everything left out but the root project and lock, the licence files, each package's project file and sources and, named one by one, the data files a wheel takes in from outside its sources (its `force-include`); no tests, no `.git`, no caches. |
| `compose.yaml` | The disposable environment: the service and its proxy on the developer's machine. The proxy is published on `127.0.0.1:8443` only; the service is reached only through it. The store is a throwaway named volume. The service is configured by environment alone, over the image's defaults: the installed pairing, the binding file, the instance, the resource URL `https://surface.test:8443/mcp`, the tests' issuer, the test token hook, and `BYOO_SURFACE_TEST_IDENTITIES=1`, which only this file sets (the service takes it only on a resource whose host is reserved for tests, and starts with a warning line). |
| `hosted.env` | The hosted service's environment, a provider-neutral example with placeholders only (names under `.invalid`, no secret): the installed pairings, the binding file, the instance and its first pairing, the resource URL and the issuer. The image sets the rest. The operator replaces every value: as it stands, the service refuses to start, and its one line names the variable and the host of the first placeholder left (`BYOO_SURFACE_RESOURCE`, then `BYOO_SURFACE_ISSUER`); every host the service refuses at start is listed below ("What stops the service at start"). |
| `proxy/Caddyfile` | The hosted proxy, a provider-neutral example: TLS terminated by Caddy with a certificate it obtains itself, no response buffering, the Host header passed on as it came (Caddy's default, never overridden), the service behind it. The DNS name and contact address are placeholders under `.invalid`. |
| `disposable/Caddyfile` | The disposable environment's proxy: TLS from Caddy's own local authority (`tls internal`), no ACME, nothing fetched, the name `surface.test`, the Host header passed on as it came (`surface.test:8443`, the resource URL's own, which the service answers). |
| `disposable/operator/byoo_disposable.py` | The operator's references for the disposable environment, mounted read-only into the container's working directory: `CRATES` (the tests' synthetic pairing, named by `BYOO_SURFACE_INSTALLED`) and `hook` (the test token hook over the sha256 digests of this run's bearer values, compared in constant time, named by `BYOO_SURFACE_TOKEN_HOOK`, every claim marked as a test identity, so every act is recorded under a `synthetic:` actor). The entry point's own operator builds the surface from them, the git store on the volume and the binding file. Not for a hosted service. |
| `disposable/compose.entries.yaml` | The entries form of the disposable environment, put over `compose.yaml` by `up.sh --entries`: the service serves the entries it is given by name (`BYOO_SURFACE_INSTALLED`: `ant`, `scat`, `agentic-glossary`, `heavy-glossary`, `glossary` and `agentic`) in place of the synthetic pairing, with `BYOO_SURFACE_ENTRY` and `BYOO_SURFACE_INSTANCE` set by the script and `operator/bindings-entries.json` as its binding file. |
| `disposable/compose.maker.yaml` | The maker's form, put over `compose.yaml` and `disposable/compose.entries.yaml` by `up.sh --entry-folder DIR`: the folder `DIR` mounted read-only at `/opt/byoo-surface/maker`, and `PYTHONPATH` set to it (or to its `src/` folder) so that the entry's module imports there. |
| `disposable/operator/bindings-entries.json` | The entries form's binding file: the same three test identities bound on `ant-1` (`ana` and `bo` as `ethnographer`, `bot` as `scribe`), on `scat-1` (`ana` as `coder`, `bo` as `organiser`, `bot` as `assistant`), on `agentic-glossary-1` (`ana` and `bo` as `chief-engineer`, `bot` as `ace`) and on `heavy-glossary-1` (`ana` as `coder`, `bo` as `organiser`, `bot` as `assistant`), each through its own client and each a test identity. |
| `disposable/operator/bindings-usertest.json` | The user-test runs' own identities (WP6e's run records bind them): `cy` and `dex` on `agentic-glossary-1` and `heavy-glossary-1`, `eli` on `agentic-glossary-1`, and `ana` on `maker-1`, each through its own client and each a test identity. Read only under `BYOO_DISPOSABLE_USERTEST=1` (see step 2). |
| `disposable/compose.walker.yaml` | The run's binding form, put over the others by `up.sh` when the runtime folder holds a walker or the user-test flag is set: the service reads `disposable/run/bindings.json`, which `up.sh` writes for the run (the form's committed rows, the user-test rows under the flag, and the walker's one row). |
| `disposable/walker.sh` | Adds one real person, the walker, for a walk under their own identity: `walker.sh NAME ROLE INSTANCE` writes the person's row and the sha256 of a throwaway bearer value to `disposable/run/walker.json` (ignored by git) and prints the value once; the value itself is never written to disk (see step 2). |
| `disposable/operator/bindings.json` | The disposable environment's binding file (`BYOO_SURFACE_BINDINGS`): the tests' three identities (two persons and one agent) bound on `crates-1` in their roles, each through its own client and each a test identity. |
| `disposable/up.sh` | Brings the disposable environment up, always under the project name `byoo-surface-disposable` (as the other two scripts do, so an exported project name never points them at another project): makes throwaway bearer values for `ana`, `bo` and `bot` and prints them, writing only their sha256 digests where the service reads them (`disposable/run/bearers.json`, ignored by git) and the values for the test harness in `disposable/harness/bearers.json` (mode 0600, in a folder of mode 0700, ignored by git and outside every folder the containers mount), then starts both containers and waits for the service's health check. `--entries ant,scat` starts the entries form instead, and `--entry-folder DIR` the maker's form (see step 2). `--help` prints its usage. It never fetches or builds anything. |
| `disposable/down.sh` | Stops the disposable environment and keeps the store's volume. |
| `disposable/reset.sh` | Throws the disposable environment away: stops it, deletes its volumes and this run's bearer values. |
| `.gitignore` | Keeps `disposable/run/` (one run's bearer digests) and `disposable/harness/` (the harness's copy of its bearer values) out of git. |
| `README.md` | This file. |

## Running the disposable environment

It needs a container runtime with `docker compose` on the developer's machine, and `python3` for the bearer
values. No account and no charge.

The compose file bind-mounts folders of the checkout (the operator module, the tests' kits, the bearer digests and
the Caddyfiles), so the checkout must be under a path the container runtime shares with its VM: Colima shares the
home directory and `/tmp/colima` by default, and Docker Desktop shares the paths of its file-sharing list. Under
any other path (`/private/tmp`, for one) the mounts are empty folders inside the container: the service stops at
start in one line saying its working directory is empty and that the runtime probably does not share the folder, and
the proxy cannot read its Caddyfile. Either is this cause: move the checkout under a shared path. `up.sh` does not
test this itself (the only test would be a container that mounts the folder); the refusal is the service's own.

1. Build the image once, from the repository root, and pull the proxy image once. These are the steps that reach
   the internet (the build fetches the base images, the `git` package and the locked Python packages; the pull
   fetches the pinned proxy image), so the person who runs them does so knowingly. `up.sh` never pulls or
   builds (`--pull never`), and the build covers the service only, so the proxy image must already be on the
   machine before the first `up.sh`:

       docker compose --file deploy/compose.yaml build
       docker pull caddy:2.8.4-alpine

2. `deploy/disposable/up.sh`: prints one bearer value per identity and waits until the service is healthy. `up.sh` returns only when the published address accepts a connection (a runtime that runs in a VM opens it a moment after the containers are healthy), no later than 30 seconds after the containers are healthy; if it does not, it prints one line naming the address and exits non-zero. `BYOO_UP_ADDRESS` (default `127.0.0.1:8443`) and `BYOO_UP_WAIT_SECONDS` (default 30) set the address and the bound; they exist for the tests.

   To try the ANT and SCAT entries instead of the synthetic pairing, run `deploy/disposable/up.sh --entries ant,scat` (rebuild the image once first: it now installs every entry's package (each workspace package that declares a `byoo_surface.entries` entry point), synced by name). The service then serves both by name; the instance `ant-1` runs the first name given (`--entries scat,ant` runs `scat-1`), and `ana`, `bo` and `bot` are bound in the roles of each entry (`operator/bindings-entries.json`). A call of `describe` with `entry` set to `ant` or `scat` answers for either. The form also lists the pairings `agentic-glossary` and `heavy-glossary` (bound on `agentic-glossary-1` and `heavy-glossary-1`) and the one-sided entries `glossary` and `agentic`, which are read by name and run no instance. The default run is unchanged.

   To host an entry of your own, run `deploy/disposable/up.sh --entry-folder DIR`, where `DIR` holds the entry in a registry entry's own form: a `pyproject.toml` that declares one entry in the entry-point group `byoo_surface.entries` (`name = "module:attribute"`, the name being the bundle's own), and the module beside it or under `src/`. The service serves that one entry, and no other, as the instance `maker-1`. `operator/bindings-entries.json` has no row for `maker-1`, so without more no one is bound there (`up.sh` says so in its last lines); with `BYOO_DISPOSABLE_USERTEST=1`, `ana` is bound on it as `ethnographer` from `operator/bindings-usertest.json`, and a walker from `walker.sh` may be bound on it too. `DIR` is mounted read-only, and its module may import only what the image installs. Before anything starts, `up.sh` refuses a `DIR` that is not such an entry, in one line naming what is missing (the folder, its `pyproject.toml` or valid TOML in it, the declared entry, its module, or the attribute the entry names, looked for in the module's source without importing it); an empty `DIR` is refused too, and so is a `DIR` that is, holds or lies inside `disposable/harness/` (symlinks resolved), which no container may see; it cannot be given with `--entries`. Reading `DIR`'s `pyproject.toml` needs Python 3.11 or later: `python3` if it is one, else `python3.12` or `python3.11` on the `PATH`, else uv's. Like the checkout, `DIR` must be under a path the container runtime shares.
   For a walk by a real person under their own identity (protocol section 3: never a `synthetic:` actor), run `deploy/disposable/walker.sh NAME ROLE INSTANCE` before `up.sh`. It writes the person's row and the sha256 of a throwaway bearer value to `disposable/run/walker.json`, never to a committed file, and prints the value once, which is never written to disk. `up.sh`, finding it, writes the run's binding file `disposable/run/bindings.json` (the form's committed rows, each a test identity, and the person's one row, which is not) and lays `disposable/compose.walker.yaml` over the form. The person's acts are then recorded under their own actor. The service refuses to start if the binding file holds two or more rows that are not test identities, or one in a committed file, and names them; with one, it writes a line at start naming that actor. Every other identity stays marked. `walker.sh` refuses a test identity's name; run again, it replaces the person; delete `walker.json` to end it (`reset.sh` keeps it).

   The user-test runs set `BYOO_DISPOSABLE_USERTEST=1` for `up.sh`: the test identities of `operator/bindings-usertest.json` then join the run's binding file, `up.sh` prints a bearer value for each of them too, and the hook names them, each marked as a test identity. Unset, the form is the one shipped; any value but `1` is refused before anything starts.
3. Call it as an MCP client at `https://surface.test:8443/mcp`, with the name `surface.test` resolving to
   `127.0.0.1` on your machine and the proxy's local root certificate trusted for this session only (copy it
   out with `docker compose --project-name byoo-surface-disposable --file deploy/compose.yaml cp proxy:/data/caddy/pki/authorities/local/root.crt .`).
   Each call carries `Authorization: Bearer <value>` with one identity's value; the command line's remote mode
   reads it from `BYOO_SURFACE_TOKEN`. The first call starts the instance (`surface.start`, by `ana` or `bo`).
4. `deploy/disposable/down.sh` to stop, keeping the instance; `deploy/disposable/reset.sh` to throw it all away.

## Allowed hosts behind the proxy

The service answers only the Host header values it is allowed (the SDK's protection against DNS rebinding: another
Host gets 421, another Origin 403) and, unset, allows only the resource URL's own host and port. The proxies
pass the Host header on as the client sent it, so:

- **Disposable**: the client sends `surface.test:8443`, the resource URL's own; nothing to set.
- **Hosted**: leave `BYOO_SURFACE_ALLOWED_HOSTS` and `BYOO_SURFACE_ALLOWED_ORIGINS` unset when the resource URL's
  host is the proxy's site name, on the default port (`https://<his name>/mcp` behind a Caddyfile site `<his name>`).
  Otherwise (another name, a port, a platform's own router), set the two apart, each to what its header carries:
  `BYOO_SURFACE_ALLOWED_HOSTS` to the Host values the proxy forwards (a name and port, no scheme), and
  `BYOO_SURFACE_ALLOWED_ORIGINS` to the origins clients send in their Origin header (a scheme, a name and a port,
  no path): the origin the clients reach, which is not the forwarded Host. For a service reached at
  `https://surface.example.invalid:8443/mcp`, say:

      BYOO_SURFACE_ALLOWED_HOSTS=surface.example.invalid:8443
      BYOO_SURFACE_ALLOWED_ORIGINS=https://surface.example.invalid:8443

  Each lists every value answered, comma-separated; a wildcard stops the service.

The health check is not affected: the readiness route `/healthz` is answered whatever the Host header.

## What stops the service at start

In every hosted service, that is with test identities off, a resource, issuer or key set URL (`BYOO_SURFACE_RESOURCE`, `BYOO_SURFACE_ISSUER`, `BYOO_SURFACE_JWKS_URL`) whose host is a placeholder (a name under `.invalid`, `.example`, `.test` or `*.localhost`, or `example.com`, `example.net` or `example.org` and their subdomains, RFC 2606), or which has an empty host, a port out of range, port 0, an empty port (a colon with no number), a host with a percent sign (an IPv6 zone id or an escaped character), a backslash, a host the service's URL parser refuses (pydantic's; for a non-ASCII host, a non-ASCII host that is not a valid internationalised name under IDNA2008, a joiner taken only where IDNA2008 allows it), a host that parser reads as neither a name nor an address (or that the standard library's parser reads differently) or a character that cannot be printed, is refused at startup: the service stops before it serves, with one line naming the variable and the host, and exit status 2. Any setting holding a control character, a lone surrogate, a line or paragraph separator or a bidirectional control is refused the same way, by name. So is a bind address (`BYOO_SURFACE_HOST`) that is neither an IP address nor a host name in labels of letters, digits, hyphens and underscores (an internationalised name in its IDNA form), so a compose service name such as `a_b` is taken. As the program starts and before its start line, the bind address and port are bound once exactly as the HTTP server binds them: a bind address that does not resolve, is not an address of this machine, or is one the server's sockets cannot take (an IPv4-mapped IPv6 address such as `::ffff:127.0.0.1`) is refused naming `BYOO_SURFACE_HOST`, and a port already taken or not the service's to take naming `BYOO_SURFACE_PORT`. A bind host name has each label 1 to 63 characters, at most 253 in all, no label empty or beginning or ending with a hyphen, a non-ASCII name taken in its IDNA form. An allowed host is `name` or `name:port` and an allowed origin `scheme://name[:port]` (http or https); an empty entry, an entry given twice, a path, a space or a user name stops the service too. Separately, an Origin holding a path, a query, a fragment, a user or an empty port is refused (403) whatever it names; hosts and origins are compared without case, and the scheme's default port is the same as none. Every line written at start stays under 1 KiB of UTF-8, however long or however spelt the value it shows. A resource, issuer or key set URL on the local machine (`localhost`, a 127.0.0.0/8 address or `::1`, however it is spelt (`127.1` included); also the IPv4-mapped form (`[::ffff:7f00:1]`, as the URL parser reads `[::ffff:127.0.0.1]`)) while the service binds a wider address, as the container does (`BYOO_SURFACE_HOST=0.0.0.0`), starts with one warning line, which ends "a loopback issuer is unreachable from inside a container; container deployments need a real issuer host". Container deployments use a real issuer host. `BYOO_SURFACE_LOG_DETAIL` takes `fixed` (the default) or `full`; any other value is refused at start naming the variable. `full` is refused at start unless both the resource and the bind address (`BYOO_SURFACE_HOST`) are on the local machine (loopback), and is announced by a `WARNING:` line at start. With `fixed` the service's own loggers write fixed messages and every other logger is written as its event name and exception class names, never a value a request carried. A hosted service leaves it unset.

Also refused at start, each in one line naming the setting: a resource, issuer or key set URL that is not https (http is taken on the local machine only); a space in a URL; a resource or issuer URL with a user name, password, query or fragment (it is published to every client), and a key set URL with a user name or password; a missing resource or issuer, a missing store root, a missing binding file; no instance, and neither a surface nor installed pairings; `BYOO_SURFACE_ACTOR` set (the hosted form reads each call's identity from its token); a key set URL together with a token hook (give one or the other); test identities on without the hosted form, and test identities on a resource whose host is not reserved for tests; a switch that is neither 1, true, yes or on, nor 0, false, no or off; a port that is not a whole number from 0 to 65535; a key grace that is not a whole number of seconds, a key grace over 86400 seconds, and a number setting with more than 16 characters; a module that cannot be found while the working directory is empty (a folder the container runtime does not share with its VM), in one line naming that likely cause; a command line that is not understood.

The surface's tests do not need any of this: they start the same hosted app in-process on a local port
(`tests/surface/test_mcp_paths.py`, `tests/surface/test_forms.py`, `tests/surface/test_deploy.py`). One smoke
test brings this compose environment up and down; it runs with `scripts/check.sh --full` only, and only when a
container runtime is running and the image is built.

## What is not done here

- No provider is chosen, no account is created, no image is pushed to a registry, nothing is exposed.
- The installed pairings a hosted service serves and its binding file are the operator's (`hosted.env` names
  them with placeholders); the token verification is the surface's built-in verifier of the identity provider's
  signed tokens, configured by `BYOO_SURFACE_ISSUER` and `BYOO_SURFACE_RESOURCE`. The disposable hook is not it.
- The base images are pinned by tag, not by digest: the digest is read from the registry when the image is
  built for a hosted service.
- Backups, restore, monitoring and the cost are the operator's who goes live (`docs/surface/readiness.md`).
