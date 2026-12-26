#!/usr/bin/env bash
# Puts the built pack models on the private LAN asset server, to look at in its viewer. Private: this is other
# people's art, never point it at a public host.
#
#   tools/publish_viewer.sh [race ...]        default: every sibling pack with built models
#
# Pack "dow4-factions" on the server: <race>/<model>.glb (the model the game draws: out/surface) and
# <race>-battlesector/<model>.glb (the local stand-ins, when built). The target is HOST (ssh name) and DEST (folder on
# it), from the environment or from ~/.config/dow4-viewer.env.
set -euo pipefail
conf="$HOME/.config/dow4-viewer.env"
h="${HOST:-}" d="${DEST:-}"
[ -f "$conf" ] && . "$conf"
HOST="${h:-${HOST:-}}" DEST="${d:-${DEST:-}}"
[ -n "$HOST" ] && [ -n "$DEST" ] || { echo "set HOST and DEST (environment or $conf)" >&2; exit 2; }
ws="$(cd "$(dirname "$(realpath "$0")")/../.." && pwd)"
stage="$(mktemp -d "$ws/.viewer-stage.XXXX")"
trap 'rm -rf "$stage"' EXIT
if [ $# -eq 0 ]; then
    for d in "$ws"/dow4-*/out/surface; do r="${d#"$ws"/dow4-}"; set -- "$@" "${r%%/*}"; done
fi
for r in "$@"; do
    out="$ws/dow4-$r/out"
    [ -d "$out/surface" ] || { echo "$r: no out/surface, skipped"; continue; }
    mkdir -p "$stage/$r"
    cp -l "$out"/surface/*.glb "$stage/$r/"
    n=0
    # only what the plugin would load: a model with a built override
    for t in "$out"/override/models/*.tyrm; do
        [ -e "$t" ] || continue
        m="$(basename "$t" .tyrm)"
        [ -f "$out/battlesector/$m.glb" ] || { echo "$r: override $m has no GLB"; continue; }
        mkdir -p "$stage/$r-battlesector"
        cp -l "$out/battlesector/$m.glb" "$stage/$r-battlesector/"
        n=$((n + 1))
    done
    echo "$r: $(ls "$stage/$r" | wc -l) models, $n battlesector"
done
ssh -n "$HOST" "mkdir -p '$DEST'"
for d in "$stage"/*/; do
    r="$(basename "$d")"
    rsync -rt --delete --chmod=D755,F644 "$d" "$HOST:$DEST/$r/"
done
# the server only reindexes by itself when raw/ changes
ssh -n "$HOST" "docker exec asset-cooker env COOKED_DIR=/cooked RAW_DIR=/raw OUTPUT=/cooked/index.json URL_PREFIX_COOKED=assets /usr/local/bin/updateIndex.sh"
