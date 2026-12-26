#!/usr/bin/env bash
# Moved to scripts/gate-shards.sh beside scripts/shards.py (WP8-CI1-S): this runs the gated tree's own copy.
exec bash "$1/scripts/gate-shards.sh" "$@"
