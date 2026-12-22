"""Store adapters: implementations of the layer's store protocol (`byoo_surface.layer.store`).

`git` holds each instance in a bare git repository: the version is the commit id of one version ref, moved
only by a conditional ref update, so of two writers from one version exactly one lands. `outside` finds a
change made to the stored content outside the surface and lets it enter the trajectory only through the
layer's admission routine (MX-8).
"""
