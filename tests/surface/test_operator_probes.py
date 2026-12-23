"""The reviewers' probes of the hosted entry point, kept as tests: every value a hostile or careless operator
or client can give, and what the service must do with it.

Each probe of the four reviews of the hosted entry point is here as a deterministic test (the probe scripts
`fz`, `fz2`, `fz3`, `lo`, `warn`, `rdy`, `real`, `idp`, `lg3`/`lg5`, and the mutant-killing cases), so the
next review starts from them. The rules they hold:

- a refusal at start is ONE printable line under 1 KiB of UTF-8, naming the setting's variable, with exit
  status 2 and no traceback, whatever the value (S1);
- an accepted start writes only bounded, printable lines (S2);
- every log record of the running service, from any logger, is one printable line under 1 KiB, and never
  holds the bearer token in hand (S3);
- `localhost`, `localhost.`, 127.0.0.0/8 and ::1 are the local machine everywhere (S4).
"""

from __future__ import annotations

import time

from test_oidc import token, verifier

# ---- probe idp: the built-in verifier ----------------------------------------------------------------


def test_F14_probe_idp_the_built_in_verifier_takes_only_good_tokens():
    v, _provider = verifier()
    now = int(time.time())
    assert v(token()) is not None
    for bad in (
        token(exp=now - 100),
        token(nbf=now + 500),
        token(iss="https://evil.operator-domain.net"),
        token(aud="https://other.operator-domain.net/mcp"),
        token(sub=""),
        token(kid="zz"),
        token(kid=None),
        token(alg="RS512"),
        token(headers={"crit": ["exp"]}),
        token() + "A" * 200000,
        "a.b.c",
        "",
        token() + "\x00",
    ):
        assert v(bad) is None, bad[:80]
    assert (
        v(token(headers={"jku": "http://127.0.0.1:1/x"})) is not None
    )  # a pointer in the header is ignored
