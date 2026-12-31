#!/usr/bin/env bash
# All models of the packs onto the private LAN asset server, after any model work: see tools/publish_viewer.py.
exec /usr/bin/python3 "$(dirname "$(realpath "$0")")/publish_viewer.py" "$@"
