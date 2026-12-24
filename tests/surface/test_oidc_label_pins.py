"""A URL's host is read as a host name only when each of its labels is at most a DNS label long.

The clause pinned (`byoo_surface.mcp.oidc.LABEL` and `url_host`): every check of a URL's host takes it from
`url_host`, which reads the host as the URL parser does and refuses (None) a host that is not an address or a name of
labels; `LABEL` is one label of a host name, as the URL parser gives it. A label of a domain name holds at most
`DNS_LABEL_OCTETS` octets (RFC 1035, section 2.3.4, "Size limits": "labels 63 octets or less"), so a label of that
length is read and one of a character more is refused.

Each row is a URL whose first label has the length its id says, and the exact outcome of `url_host` on it.
"""

from __future__ import annotations

import pytest
from byoo_surface.mcp.oidc import url_host
from support.pins import pin_table, told

DNS_LABEL_OCTETS = 63
"""The most octets one label of a domain name holds: RFC 1035, section 2.3.4 ("labels 63 octets or less")."""
AT_BOUND = "a" * DNS_LABEL_OCTETS
OVER = "a" * (DNS_LABEL_OCTETS + 1)
HYPHENS = "a" + "-" * (DNS_LABEL_OCTETS - 2) + "a"


def url_of(label: str) -> str:
    return f"https://{label}.example/"


CASES = {
    "a label of 63 letters, the DNS bound: read": (url_of(AT_BOUND), repr(f"{AT_BOUND}.example")),
    "a label of 63 with hyphens inside, the DNS bound: read": (
        url_of(HYPHENS),
        repr(f"{HYPHENS}.example"),
    ),
    "a label of 64 letters, one past the DNS bound: refused": (url_of(OVER), repr(None)),
}


@pytest.mark.parametrize(("fn", "given", "expected"), pin_table(told(url_host), CASES))
def test_a_host_label_is_read_up_to_the_dns_label_length(fn, given, expected):
    assert fn(given) == expected
