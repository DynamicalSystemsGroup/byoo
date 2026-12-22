# The operating surface: readiness record

What is ready to put the surface's hosted service on a provider, what is not yet, and the chief engineer's
steps to go live, each marked as his act. Nothing recorded here was done live: no account was created, no
provider was chosen, no image was pushed, nothing was exposed and nothing was spent (R-21). The hosting
category is decided (one long-running OCI container with a persistent volume, behind a reverse proxy that
terminates TLS) and so is the identity category (the MCP authorisation flow with an OpenID Connect provider
behind it); the providers are his choice when he goes live (G8; the rulings of 21:30 and 22:15).

The definitions are in `deploy/` (see `deploy/README.md`). Evidence is a test in the fast tier unless said
otherwise.

## Ready

| What | Evidence |
|---|---|
| The service image is defined: Python 3.12 on a tag-pinned base, `git`, the workspace from `uv.lock`, a non-root user, the store on one persistent volume, one port, a health check, the MCP entry point | `test_D7_the_container_runs_as_a_non_root_user`, `test_D7_the_base_images_are_pinned_by_tag`, `test_D7_the_store_volume_is_the_persistent_path_the_operator_keeps_the_store_under`, `test_D7_the_image_holds_no_operator_module_and_no_tests` |
| The container's configuration is the code's own: the service's command uses only the entry point's options, and the definitions set no variable the code does not read | `test_D7_the_service_command_uses_only_the_entry_point_s_options`, `test_D7_the_container_and_compose_set_only_variables_the_surface_reads` |
| The health check fetches an endpoint the service serves (the protected resource metadata, RFC 9728) | `test_D7_the_health_check_targets_an_endpoint_the_service_serves` |
| The proxy terminates TLS for placeholder names only, with no wildcard and no response buffering; the hosted example obtains a real certificate, the disposable one uses a local authority | `test_R21_the_proxy_terminates_tls_for_placeholder_hosts_only` |
| The disposable environment publishes on 127.0.0.1 only; its scripts fetch, build and push nothing and call no cloud tool; no deploy file holds a secret | `test_R21_compose_publishes_ports_on_the_local_host_only`, `test_R21_the_disposable_scripts_stay_on_the_local_machine`, `test_R21_no_deploy_file_holds_a_secret` |
| The disposable environment's operator references serve the synthetic pairing over the git store, every identity a marked test identity recorded as `synthetic:` | `test_D7_the_disposable_operator_serves_the_pairing_with_marked_test_identities`, `test_D7_the_disposable_resource_agrees_across_compose_the_proxy_and_the_up_script` |
| The hosted form: streamable HTTP, a token per identity, the transport's 401 for no token or a token for another resource, the layer's refusal for an unbound identity or another's client | `test_R11_hosted_each_token_is_bound_to_its_own_role_and_lands_as_itself`, `test_R11_hosted_no_token_or_a_token_for_another_resource_is_the_transport_s_401`, `test_R11_hosted_another_s_client_or_an_unbound_subject_is_refused_by_the_layer` |
| One scenario run in the local form (command line) and the hosted form (MCP over HTTP, git store) gives equal results and refusals, ignoring time and identity values; a client in another process reads the same; no hosted test reads the store through the file system | `test_R18_one_scenario_in_both_forms_gives_equal_results_and_refusals`, `test_R18_a_client_in_another_process_reads_what_the_in_process_client_reads`, `test_R18_no_hosted_test_reads_the_store_through_the_file_system` |
| Concurrent writers over the git store are kept apart by `STATE_CHANGED` | `test_R10_two_writers_from_one_version_the_second_is_refused_then_trials_again_and_lands`, `test_R10_two_processes_race_the_version_ref_and_exactly_one_lands_each_round` |
| A marked claim binds only a test identity, and test identities are marked in the trajectory | `test_R11_a_marked_claim_binds_only_a_test_identity`, `test_R11_test_identities_are_marked_in_the_trajectory` |
| The entry point binds the local host unless told otherwise | `test_F14_every_entry_point_binds_the_local_host_by_default` |
| The compose environment comes up on 127.0.0.1 and goes away | `test_D7_the_disposable_environment_comes_up_on_the_local_host_and_goes_away`, with `--full` only. **Not run yet**: on the machine where this was written the container runtime was not running, and building the image fetches over the network |

## Not yet

Needs found in the code while writing the deployment. None was fixed here: the code is outside these files.

| | Need | Where it shows | What it blocks |
|---|---|---|---|
| N-1 | *Not met; addressed by U13 (pending).* **No hosted token hook.** The service takes a `--token-hook module:attribute`, and the code holds only the hook's interface (`mcp.identity.TokenHook`) and the tests' fixed-table hooks. Nothing verifies an OpenID Connect provider's token: signature against the provider's published keys, issuer, audience equal to the resource URL, expiry, the client (`azp` or `client_id`), and the test marker never set. The design places that verification in the surface (design 8.1). `pyjwt` with its crypto extra is already in the lock, as a dependency of `mcp` | `byoo_surface/mcp/__main__.py`, `mcp/identity.py` | going live |
| N-2 | **The entry point is configured by options or environment, and the code is right.** Design 12.1 says the image "is configured by environment only". The code takes the issuer and resource as options, and the data directory, pairings and binding through the operator's `--surface` module; no secret goes in an option, since the token hook and the binding are code and files the operator supplies. `deploy/` follows the code. The design's sentence is being amended elsewhere (design 12.1 is not edited here) | `mcp/__main__.py` (`parser`) | nothing |
| N-3 | *Not met; addressed by U13 (pending).* **No hosted operator module.** The store's root on the volume, the installed pairings and the binding reach the service only through an operator's `--surface module:attribute` callable. The command line's local mode reads them from its settings (`BYOO_SURFACE_STORE`, `BYOO_SURFACE_INSTALLED`, `BYOO_SURFACE_BINDINGS`); the MCP entry point does not. The disposable environment has its own module (`deploy/disposable/operator/byoo_disposable.py`); a hosted one is still to be written | `mcp/__main__.py`, `cli/local.py` | going live |
| N-4 | *Not met; addressed by U13 (pending).* **No readiness endpoint.** The health check fetches the protected resource metadata, which says the process answers HTTP; it does not touch the store, the volume or `git`. A readiness endpoint that reads the instance's version would make the health check say the service can work | `mcp/sdk.py` (`http_app` routes) | a health check that sees a full disk or a missing volume |
| N-5 | *Not met; addressed by U13 (pending).* **No check of Host or Origin. Severity: LOW** (defence in depth: bearer tokens are required, and a rebinding page cannot add one). The SDK's transport security settings (its protection against DNS rebinding: allowed hosts and origins) are not configured in `http_app`. Behind the proxy, with bearer tokens required, the exposure is small, but the service should name the hosts it answers for | `mcp/sdk.py` | defence in depth. When it is met, the health check's `127.0.0.1:8000` Host must be on the allowed list, or the health check fails |
| N-6 | **No installed pairing ships as code.** The only installed pairings are the tests' (the synthetic `crates`, and the SCAT and ANT fixtures in `tests/surface/entries_kit.py`). A hosted service needs the entries the registry offers, installed as `module:attribute` references | `tests/surface/surface_kit.py` | a hosted service with a real pairing |
| N-7 | **No test OpenID Connect provider in the disposable environment.** Design 12.2 has a test provider in a process of its own, issuing marked tokens. The disposable environment uses a test token hook over throwaway values instead, as the hosted tests do; whether a local test provider speaks the MCP profile was not checked (TS-F3) | `deploy/disposable/operator/byoo_disposable.py` | testing the sign-in flow end to end before going live |
| N-8 | **One instance per service.** The entry point serves one `--instance`; each instance is its own container (and its own resource URL) unless the entry point grows a service of several instances | `mcp/__main__.py`, `mcp/server.py`  Two containers must never share one volume: git's lock files assume a local file system, so a network share (NFS) under two writers is not supported | more than one instance on one name; scaling out |
| N-9 | *Not met; addressed by U13 (pending).* **The hosted-form test marker is not registered.** R-18 names a marker for the hosted form; registering one needs `pyproject.toml` or a `conftest.py`, outside this record's files | `pyproject.toml` | selecting the hosted tests by marker |
| N-10 | **Base images pinned by tag, not digest.** The digest is read from the registry, which is a network fetch; it is pinned when the image is built for a hosted service (step 8) | `deploy/Containerfile` | a reproducible hosted build |

Notes for running it, found in the review (no code is changed by them):

- **No SBOM or licence statement for the image.** The image carries the repository's `LICENSE` and `NOTICE` and the installed wheels; scat-tools' sources ship in it, and `packages/scat-tools` holds no licence file of its own. Before a hosted image is published, an SBOM and a licence statement of what it ships are the operator's to produce (the reviewer's finding W-A).
- **SIGTERM.** Uvicorn runs as PID 1 (the entry point is exec-form) and shuts down cleanly on SIGTERM. A landing interrupted at any point leaves the git store consistent: the new commit becomes the state only by the one conditional ref update, so an interrupted landing leaves at most unreachable objects.
- **Log level.** `run_http` starts uvicorn with `log_level="warning"`, so access logs are off at that log level; for step 14 the operator watches the proxy's access log (Caddy logs requests when its `log` directive is set) and the health check, or the service gains a log-level setting.
- **File descriptors.** Each request may run `git` subprocesses, each holding open file descriptors; the container's default open-file limit is enough at a small team's scale, and the provider's limit (`ulimits` / `nofile`) is set at 4096 or more if many clients call at once.
- **One writer per volume** (N-8): never two containers on one volume, and not on NFS.

The service trusts no forwarded header: the proxy passes the bearer header as it came, and the service's
identity comes only from the verified token. Uvicorn's own proxy-header trust is left at its default, so the
client address in the service's log is the proxy's.

## The chief engineer's steps

Each step is his act: he holds the accounts and pays. None was done in WP6f.

1. **His act.** Choose the provider, of the decided category: a host that runs one long-running OCI container with a persistent volume, such as a virtual machine he runs (Hetzner Cloud, DigitalOcean) or a platform-as-a-service with a volume and an always-on service (Render, Fly.io, Railway). A managed container service without a persistent disk does not hold the git store (TS-F1).
2. **His act.** Create the provider account, and the identity provider's account if he picks a hosted one.
3. **His act.** Choose the DNS name and point it at the host; put it in `deploy/proxy/Caddyfile` in place of `surface.example.invalid`, with his contact address in place of `operator@example.invalid`. The proxy obtains and renews the certificate itself once the name resolves and ports 80 and 443 reach it.
4. **His act.** Choose and register the OpenID Connect provider (hosted, such as Auth0, or self-hosted beside the service, such as Keycloak or ZITADEL): register the surface as a resource whose audience is its resource URL (`https://<his name>/mcp`), note the issuer URL, create one client per person's MCP client and one client-credentials identity per agent, and make sure the provider never sets the test marker claim (`byoo-surface/test-identity`).
5. **His act.** Commission and accept the hosted token hook and the hosted operator module (N-1, N-3), which are not in the code yet: the hook verifies the provider's tokens; the module names the store's place on the volume (`/var/lib/byoo-surface/store`), the installed pairings and the binding.
6. **His act.** Write the binding: for each instance, which subject of which issuer is which actor in which role, through which clients, and who may make admissions (start, return, migrate are a person's by default). No entry is a test identity.
7. **His act.** Create the secrets (the agents' client credentials, any signing keys of a self-hosted provider) in the provider's secret store; none goes into the image, an option, a deploy file or git.
8. **His act.** Build and push the image. A runbook, **not run**; `registry.example.invalid` and the version are placeholders:

       docker build -f deploy/Containerfile -t registry.example.invalid/byoo-surface:<version> .
       docker image inspect --format '{{index .RepoDigests 0}}' python:3.12.8-slim-bookworm
       docker push registry.example.invalid/byoo-surface:<version>

   Pin each base image by the digest the second command shows before the hosted build (N-10).
9. **His act.** Set the configuration: the volume mounted at `/var/lib/byoo-surface`, the operator module importable, and the entry point's options `--surface`, `--instance`, `--entry`, `--http`, `--resource https://<his name>/mcp`, `--issuer <provider's issuer>`, `--token-hook`, `--host 0.0.0.0`, `--port 8000` (the hosted counterpart of `deploy/compose.yaml`'s command); publish only the proxy's ports 80 and 443.
10. **His act.** Open ports 80 and 443 on the host to the internet, so that the proxy can answer the certificate authority's HTTP-01 or TLS-ALPN-01 challenge (or configure the DNS-01 challenge in the Caddyfile instead, which needs no open port); the service itself still answers only with a valid token.
11. **His act.** First deploy: start the service with its volume and the proxy with `deploy/proxy/Caddyfile` (the proxy obtains the certificate now); check the health check passes; call `surface.whoami` with a person's token and an agent's token, and start the first instance. Then announce the resource URL to the collective: that is the public exposure.
12. **His act.** Back up the volume on a schedule. Options: a `git push --mirror` of each instance's repository (`/var/lib/byoo-surface/store/<instance>.git`, every ref, the side data under `refs/byoo/` included) to a remote he names; a `git bundle create <file> --all` of each repository copied off the host; or the provider's volume snapshot. The repository is the whole state: its version ref, history, snapshots (tags), kept trials and records.
13. **His act.** Run a restore drill: restore a backup into an empty volume (`git clone --mirror <bundle or remote> <instance>.git` under the store root, or the snapshot), start the service on it, and check that `surface.state` gives the version and digest it gave before.
14. **His act.** Monitor: the container's health and restarts, free space on the volume, the certificate's renewal, the service's and proxy's logs, and the backups' success.
15. **His act.** Accept the cost. At a small team's scale (prices published on 2026-12-21, joint view): one small machine from about USD 4 (DigitalOcean) to EUR 5.49 (Hetzner) a month plus his upkeep; a platform with a volume from USD 2.19 (Fly.io, likely too small; not measured) or USD 5 (Railway Hobby) or USD 7 (Render) a month plus disk at USD 0.15 to 0.25 per GB-month; a managed container service with the network share the git store needs about USD 175 a month. Identity: Auth0 free to 25,000 monthly users and 1,000 machine tokens a month, or a self-hosted Keycloak at no fee beside the service.
16. **His act.** Know the lock-in, and what changes if the provider changes: the image, the compose definition and the proxy example move unchanged to any host of the category; the volume's data moves by a backup and restore (step 12, 13); a platform's small configuration file is rewritten; the DNS name is re-pointed. Changing the identity provider is a new issuer: the binding's entries are rewritten for the new subjects and users re-enrol.
17. **His act.** Watch the revisit triggers (TS-F1): the burden of a machine proves higher than a managed service's, or the instance must run on more than one machine (then a managed container or a platform with a network store); a platform he already pays for offers a persistent volume and an always-on service (then the platform route without the patching); the collective's data must stay on hardware he holds (then self-hosting).

## Cross-check

- **R-21.** No account, deployment, public exposure or charge: the disposable environment runs on the developer's machine, published on 127.0.0.1 only, with a throwaway volume and throwaway bearer values; its scripts fetch, build and push nothing (`test_R21_the_disposable_scripts_stay_on_the_local_machine`). The one networked step, building the image, is the developer's, named in `deploy/README.md`. Every step left to the chief engineer is listed above.
- **G8.** This record says what is ready and what he must do to put the service on a provider; each step is marked as his act, and the needs that stand between the code and going live are listed under "Not yet" (N-1 and N-3 above all).
