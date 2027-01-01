"""One ABCI message on CometBFT's TCP connection: its length as an unsigned varint, then its bytes.

The framing is v0.38.17's ``abci/types/messages.go`` (``WriteMessage`` and ``ReadMessage``, through
``libs/protoio``'s ``PutUvarint`` and ``ReadUvarint``), as the tag's ``spec/abci/abci++_client_server.md``
describes it. It does not apply to the gRPC transport.
"""

MAX_PREFIX = 10  # an unsigned 64-bit varint takes at most ten bytes


def uvarint(n):
    """Return ``n`` as an unsigned varint: seven bits a byte, least significant first."""
    out = bytearray()
    while n >= 0x80:
        out.append(n & 0x7F | 0x80)
        n >>= 7
    out.append(n)
    return bytes(out)


def encode(message):
    """Return one message with its length prefix, ready to write."""
    body = message.SerializeToString()
    return uvarint(len(body)) + body


async def read_message(reader, kind):
    """Read one length-prefixed message of class ``kind`` from an ``asyncio.StreamReader``.

    Returns None at the end of the stream before a message starts.

    Raises
    ------
    asyncio.IncompleteReadError
        If the stream ends inside a message.
    ValueError
        If the length prefix is longer than ten bytes.
    """
    length, shift = 0, 0
    for i in range(MAX_PREFIX):
        byte = await reader.read(1) if i == 0 else await reader.readexactly(1)
        if not byte:
            return None
        length |= (byte[0] & 0x7F) << shift
        if byte[0] < 0x80:
            return kind.FromString(await reader.readexactly(length))
        shift += 7
    raise ValueError("a length prefix longer than ten bytes")
