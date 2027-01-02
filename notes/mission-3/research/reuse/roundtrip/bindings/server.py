"""An ABCI++ server on CometBFT's TCP connection, for the node's ``proxy_app`` address (WP33, D-3).

CometBFT opens four connections to the application (consensus, mempool, query, state sync) and sends
requests on each in order, waiting for each response (the tag's ``spec/abci/abci++_client_server.md``).
Each connection is served here in turn on one event loop, in its own thread, so the application's
methods never run at the same time. As the tag's own TCP server in ``abci/server/`` does, a
request of no kind, or an error of the application, is answered with a ``ResponseException`` and the
connection is closed, which halts the node; a request that cannot be read closes the connection with no
answer. ``running`` raises the first such error on exit.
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


def _exception(error):
    return abci.Response(exception=abci.ResponseException(error=error))


async def _read(reader, errors):
    """The next request, or None at the stream's end or on an error reading it, which is kept."""
    try:
        return await framing.read_message(reader, abci.Request)
    except Exception as err:  # noqa: BLE001 - the tag's server closes the connection on any read error
        errors.append(err)
        return None


async def _serve(app, reader, writer, errors):
    try:
        while (request := await _read(reader, errors)) is not None:
            kind = request.WhichOneof("value")
            if kind is None:
                response = _exception("unknown request from client: no kind")
            else:
                try:
                    response = app.answer(kind, getattr(request, kind))
                except Exception as err:  # noqa: BLE001 - any error is answered, as the tag's server does
                    errors.append(err)
                    response = _exception(f"{type(err).__name__}: {err}")
            writer.write(framing.encode(response))
            await writer.drain()
            if response.HasField("exception"):
                break
    finally:
        writer.close()


@contextlib.contextmanager
def running(app, port, host="127.0.0.1"):
    """Serve ``app`` on ``host:port`` in a background thread while the block runs; stop it after.

    Raises
    ------
    Exception
        The first error an application method raised, once the server has stopped.
    """
    loop, errors = asyncio.new_event_loop(), []
    server = loop.run_until_complete(
        asyncio.start_server(lambda r, w: _serve(app, r, w, errors), host, port)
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
        if errors:
            raise errors[0]
