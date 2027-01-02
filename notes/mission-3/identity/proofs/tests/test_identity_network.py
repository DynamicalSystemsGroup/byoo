"""R-8: the fixture refuses every connection, so a test that reached for the network would fail."""

import http.client
import urllib.request

import pytest


def test_r8_a_network_connection_is_refused():
    with pytest.raises(RuntimeError, match="R-8"):
        http.client.HTTPConnection("127.0.0.1", 9, timeout=1).connect()
    with pytest.raises(RuntimeError, match="R-8"):
        urllib.request.urlopen("http://example.org/", timeout=1)
