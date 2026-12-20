"""SCAT's process-ontology instance and its side of the base's state port.

The base's stage engine (`byoo.process`) holds the mechanism. This package holds SCAT's content for it: the
stages and transitions (`instance`), the detect readers (`readers`) and the adapter that lets the engine
read and move the stage in `lifecycle.toml` through the functions that already do (`port`).
"""
