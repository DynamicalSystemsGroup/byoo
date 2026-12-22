# deploy/: the surface's deployable service and its disposable environment

The surface's hosted form is one OCI container (the MCP adapter over streamable HTTP, the git store on one
persistent volume) behind a reverse proxy that terminates TLS: the hosting category decided for the surface.
The provider is not chosen here. Nothing in this folder creates an account, deploys to a provider, exposes a
service publicly or spends money; the steps that do are the operator's who goes live, listed in
`docs/surface/readiness.md`.

## The files

| File | What it is |
|---|---|
| `Containerfile` | The service image: Python 3.12 (base image pinned by tag), the `git` program, the workspace installed from `uv.lock` with no development tools, a user of its own (uid 10001, not root), the persistent volume `/var/lib/byoo-surface` (the git store's repositories), port 8000, a health check on the protected resource metadata the service publishes, and the entry point `python -m byoo_surface.mcp`. It holds no operator module and no test code. |
| `Containerfile.dockerignore` | The build context's rules for the `Containerfile` (the context is the repository root; BuildKit reads this file beside the Containerfile, under its name): everything left out but the root project and lock, the licence files, each package's project file and sources and the data files a wheel takes in from outside its sources; no tests, no `.git`, no caches. |
| `compose.yaml` | The disposable environment: the service and its proxy on the developer's machine. The proxy is published on `127.0.0.1:8443` only; the service is reached only through it. The store is a throwaway named volume. The service is configured by the entry point's own options, given as its command. |
| `proxy/Caddyfile` | The hosted proxy, a provider-neutral example: TLS terminated by Caddy with a certificate it obtains itself, no response buffering, the service behind it. The DNS name and contact address are placeholders under `.invalid`. |
| `disposable/Caddyfile` | The disposable environment's proxy: TLS from Caddy's own local authority (`tls internal`), no ACME, nothing fetched, the name `surface.test`. |
| `disposable/operator/byoo_disposable.py` | The operator's references for the disposable environment, mounted read-only into the container: `surface` (the tests' synthetic pairing, the git store on the volume, the tests' three identities bound as test identities) and `hook` (the test token hook over this run's bearer values, every claim marked as a test identity, so every act is recorded under a `synthetic:` actor). Not for a hosted service. |
| `disposable/up.sh` | Brings the disposable environment up, always under the project name `byoo-surface-disposable` (as the other two scripts do, so an exported project name never points them at another project): makes throwaway bearer values for `ana`, `bo` and `bot` in `disposable/run/` (ignored by git) and prints them, then starts both containers and waits for the service's health check. It never fetches or builds anything. |
| `disposable/down.sh` | Stops the disposable environment and keeps the store's volume. |
| `disposable/reset.sh` | Throws the disposable environment away: stops it, deletes its volumes and this run's bearer values. |
| `.gitignore` | Keeps `disposable/run/` (one run's bearer values) out of git. |
| `README.md` | This file. |

## Running the disposable environment

It needs a container runtime with `docker compose` on the developer's machine, and `python3` for the bearer
values. No account and no charge.

1. Build the image once, from the repository root. This is the one step that reaches the internet (it fetches the
   base images, the `git` package and the locked Python packages), so the person who builds runs it knowingly:

       docker compose --file deploy/compose.yaml build

2. `deploy/disposable/up.sh`: prints one bearer value per identity and waits until the service is healthy.
3. Call it as an MCP client at `https://surface.test:8443/mcp`, with the name `surface.test` resolving to
   `127.0.0.1` on your machine and the proxy's local root certificate trusted for this session only (copy it
   out with `docker compose --project-name byoo-surface-disposable --file deploy/compose.yaml cp proxy:/data/caddy/pki/authorities/local/root.crt .`).
   Each call carries `Authorization: Bearer <value>` with one identity's value; the command line's remote mode
   reads it from `BYOO_SURFACE_TOKEN`. The first call starts the instance (`surface.start`, by `ana` or `bo`).
4. `deploy/disposable/down.sh` to stop, keeping the instance; `deploy/disposable/reset.sh` to throw it all away.

The surface's tests do not need any of this: they start the same hosted app in-process on a local port
(`tests/surface/test_mcp_paths.py`, `tests/surface/test_forms.py`, `tests/surface/test_deploy.py`). One smoke
test brings this compose environment up and down; it runs with `scripts/check.sh --full` only, and only when a
container runtime is running and the image is built.

## What is not done here

- No provider is chosen, no account is created, no image is pushed to a registry, nothing is exposed.
- The hosted token hook is not written: the service needs one that verifies the identity provider's signed
  tokens (signature against the provider's keys, issuer, audience equal to the resource URL, expiry, client).
  The disposable hook is not it.
- The hosted operator module (the installed pairings, the binding, the store's place on the volume) is the
  operator's to write; the entry point is configured by its options, not by environment variables.
- The base images are pinned by tag, not by digest: the digest is read from the registry when the image is
  built for a hosted service.
- Backups, restore, monitoring and the cost are the operator's who goes live (`docs/surface/readiness.md`).
