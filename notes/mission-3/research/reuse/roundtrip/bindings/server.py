"""An ABCI++ server on CometBFT's TCP connection, for the node's ``proxy_app`` address (WP33, D-3).

CometBFT opens four connections to the application (consensus, mempool, query, state sync) and sends
requests on each in order, waiting for each response (the tag's ``spec/abci/abci++_client_server.md``).
Each connection is served here in turn on one event loop, in its own thread, so the application's
methods never run at the same time.
"""

import asyncio
import contextlib
import threading

from tendermint.abci import types_pb2 as abci

from . import framing


class Application:
    """Answers each request by the method named for its kind (``check_tx``, ``finalize_block``...).

    A kind with no method gets the empty response of its kind; ``echo`` returns its message.
    """

    def answer(self, kind, request):
        """Return the ``Response`` to one request of ``kind``, the ``Request``'s field name."""
        response = abci.Response()
        method = getattr(self, kind, None)
        if method is None:
            getattr(response, kind).SetInParent()
        else:
            getattr(response, kind).CopyFrom(method(request))
        return response

    def echo(self, request):
        """Return the message CometBFT sent."""
        return abci.ResponseEcho(message=request.message)


async def _serve(app, reader, writer):
    try:
        while (request := await framing.read_message(reader, abci.Request)) is not None:
            kind = request.WhichOneof("value")
            writer.write(framing.encode(app.answer(kind, getattr(request, kind))))
            await writer.drain()
    finally:
        writer.close()


@contextlib.contextmanager
def running(app, port, host="127.0.0.1"):
    """Serve ``app`` on ``host:port`` in a background thread while the block runs; stop it after."""
    loop = asyncio.new_event_loop()
    server = loop.run_until_complete(
        asyncio.start_server(lambda r, w: _serve(app, r, w), host, port)
    )
    thread = threading.Thread(target=loop.run_forever, name="abci-server", daemon=True)
    thread.start()

    async def shut():
        server.close()
        tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
        for task in tasks:
            task.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)

    try:
        yield server
    finally:
        asyncio.run_coroutine_threadsafe(shut(), loop).result(10)
        loop.call_soon_threadsafe(loop.stop)
        thread.join(10)
        loop.close()
