"""F-14 hosted: the operator's entry point, configured by environment, failing closed.

- Every option of `python -m byoo_surface.mcp` has an environment variable; the option wins over the variable,
  the variable over the default; the design's environment reference names every variable with its default.
- The hosted form starts from the environment alone (installed pairings, the git store's root, the binding
  file, the resource, the issuer), and a missing or unsafe setting stops it with one line and status 2.
- The built-in verifier is the default token hook; an operator's hook may replace it. A claim marked as a test
  identity is refused unless test identities are allowed, which needs the setting and a resource on a name
  reserved for tests, and is announced with a warning line.
- The line written at start holds no token or credential.
- Only the allowed hosts and origins are answered (the SDK's DNS-rebinding protection): another Host is 421,
  another Origin 403, before any token is read; unset, the resource URL's own host and origin.
- R-18: the hosted-form test marker `hosted` is registered.
"""

from __future__ import annotations

# ---- the hosted-form marker -------------------------------------------------------------------------


def test_R18_the_hosted_form_marker_is_registered(pytestconfig):
    names = [m.split(":")[0].strip() for m in pytestconfig.getini("markers")]
    assert "hosted" in names
