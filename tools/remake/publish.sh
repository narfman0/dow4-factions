#!/usr/bin/env bash
# Puts finished remakes next to the current models on the private asset server: publish.sh <race>...
#   -> <race>-remake/ there; old and new: /viewer/compare.html?a=dow4-factions/<race>&b=dow4-factions/<race>-remake
# Only final builds without a failed gate go up. Private like tools/publish_viewer.sh: never a public host.
set -euo pipefail
. "$HOME/.config/dow4-viewer.env"
ws="${DOW4_WS:-$HOME/workspace}"
for r in "$@"; do
    st="$(mktemp -d "$ws/.remake-stage.XXXX")"
    for j in "$ws/dow4-$r"/out/remake/bld_*/report.json; do
        d="$(dirname "$j")"; m="$(basename "$d")"
        /usr/bin/python3 -c 'import json,sys; j=json.load(open(sys.argv[1])); sys.exit(not j["final"] or bool(j["failed"]))' "$j" || { echo "$r/$m: not final or a gate failed, left out"; continue; }
        cp -l "$d/$m.glb" "$st/"
    done
    n=$(ls "$st" | wc -l)
    ssh -n "$HOST" "mkdir -p '$DEST/$r-remake'"
    rsync -rt --delete --chmod=D755,F644 "$st/" "$HOST:$DEST/$r-remake/"
    rm -rf "$st"
    echo "$r: $n remakes on the viewer"
done
