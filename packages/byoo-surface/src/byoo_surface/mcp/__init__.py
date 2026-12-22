"""The MCP adapter: the operations layer's catalogue offered as MCP tools, and each call run by the layer.

`tools` renders the catalogue and the layer's outcomes as plain data; `identity` says where a call's identity
comes from (a verified token hosted, the local actor over stdio); `server` holds the service and its two
answers; `sdk` is the one module that uses the MCP SDK; `__main__` starts a service from the operator's
references.
"""
