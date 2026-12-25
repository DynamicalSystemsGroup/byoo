"""The command line over the operations layer: the catalogue rendered as commands (R-5, R-6; F-12, F-14).

`main` builds the commands from the catalogue and runs each through the layer (local mode) or a hosted
service (remote mode); `local` reads the local settings, the operator's binding file and the store opener;
`remote` is the interface to a hosted service's client. Nothing here imports `mcp`.
"""
