"""The server's answer to a request it cannot serve, as v0.38.17's own server gives it (D-3).

The tag's own TCP server, in ``abci/server/``, answers an unknown request, or an application's error,
with a ``ResponseException`` and closes the connection, which halts the node. A request it cannot read
it answers with nothing: it closes the connection with the error ("error reading message").
"""

import asyncio
import time

import pytest
from bindings import framing, server
from node import configure
from tendermint.abci import types_pb2 as abci


class Failing(server.Application):
    def check_tx(self, request):
        raise RuntimeError("the application failed")


def _exchange(port, data):
    async def go():
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(data)
        await writer.drain()
        answer = await framing.read_message(reader, abci.Response)
        closed = await reader.read(1) == b""
        writer.close()
        return answer, closed

    return asyncio.run(asyncio.wait_for(go(), 5))


def test_a_request_of_no_kind_gets_an_exception_and_the_connection_closes():
    (port,) = configure.free_numbers(1)
    with server.running(server.Application(), port):
        answer, closed = _exchange(port, framing.uvarint(0))
    assert answer.WhichOneof("value") == "exception"
    assert closed


def test_a_failing_method_fails_fast_and_running_raises_its_error():
    (port,) = configure.free_numbers(1)
    request = abci.Request(check_tx=abci.RequestCheckTx(tx=b"x"))
    start = time.monotonic()
    with (
        pytest.raises(RuntimeError, match="the application failed"),
        server.running(Failing(), port),
    ):
        answer, closed = _exchange(port, framing.encode(request))
    assert "the application failed" in answer.exception.error
    assert closed
    assert time.monotonic() - start < 5


def test_a_request_that_cannot_be_read_closes_the_connection_and_running_raises_its_error():
    (port,) = configure.free_numbers(1)

    async def go():
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        writer.write(framing.uvarint(framing.MAX_MESSAGE + 1) + b"abc")
        await writer.drain()
        closed = await reader.read(1) == b""
        writer.close()
        return closed

    with pytest.raises(ValueError, match="above"), server.running(server.Application(), port):
        assert asyncio.run(asyncio.wait_for(go(), 5))
