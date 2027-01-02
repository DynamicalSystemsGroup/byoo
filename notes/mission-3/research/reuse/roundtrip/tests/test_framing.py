"""The length-prefixed framing of CometBFT's ABCI connection, over an in-memory stream (D-3)."""

import asyncio

import pytest
from bindings import framing
from tendermint.abci import types_pb2 as abci


def _stream(data):
    reader = asyncio.StreamReader()
    reader.feed_data(data)
    reader.feed_eof()
    return reader


def _read_all(data, kind):
    async def go():
        reader, out = _stream(data), []
        while (message := await framing.read_message(reader, kind)) is not None:
            out.append(message)
        return out

    return asyncio.run(go())


def test_a_message_is_prefixed_by_its_length_as_an_unsigned_varint():
    request = abci.Request(echo=abci.RequestEcho(message="hi"))
    body = request.SerializeToString()
    assert framing.encode(request) == bytes([len(body)]) + body
    assert framing.uvarint(300) == b"\xac\x02"
    assert framing.uvarint(0) == b"\x00"


def test_requests_and_responses_round_trip_in_order():
    sent = [
        abci.Request(info=abci.RequestInfo(version="0.38.17")),
        abci.Request(check_tx=abci.RequestCheckTx(tx=b"x" * 500)),
        abci.Request(flush=abci.RequestFlush()),
    ]
    assert _read_all(b"".join(framing.encode(m) for m in sent), abci.Request) == sent
    answers = [abci.Response(commit=abci.ResponseCommit(retain_height=7))]
    assert _read_all(framing.encode(answers[0]), abci.Response) == answers


def test_an_empty_stream_reads_as_the_end():
    assert _read_all(b"", abci.Request) == []


def test_a_truncated_message_is_an_error():
    data = framing.encode(abci.Request(echo=abci.RequestEcho(message="hello")))
    with pytest.raises(asyncio.IncompleteReadError):
        _read_all(data[:-1], abci.Request)


def test_an_overlong_length_is_an_error():
    with pytest.raises(ValueError):
        _read_all(b"\xff" * 11, abci.Request)


def test_a_length_above_the_tag_s_limit_is_refused_before_the_body():
    assert framing.MAX_MESSAGE == 2**31 - 1  # math.MaxInt32, abci/types/messages.go at v0.38.17
    with pytest.raises(ValueError):
        _read_all(framing.uvarint(10**12) + b"abc", abci.Request)
