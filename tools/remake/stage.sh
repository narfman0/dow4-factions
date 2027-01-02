#!/usr/bin/env bash
# A recipe with stage clips (staged.py): built, then drawn going up, at work and open, without the game.
#   tools/remake/stage.sh <recipe.py> [fast|final] [heading of the camera] [build|work|all]     -> <model>/stages.jpg beside the model
# env DOW4_WS: the folder with the pack repos when it is not ~/workspace (worktrees of your own). NOBUILD=1: only the pictures.
set -euo pipefail
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"; rec="$(realpath "$1")"; m="$(basename "${rec%.py}")"; d="$(dirname "$rec")/$m"
[ -n "${NOBUILD:-}" ] || "$here/build.sh" "$rec" "${2:-fast}" none
t="$d/.stages"; rm -rf "$t"; mkdir -p "$t"
/usr/bin/python3 "$here/../blender_away.py" -b --python-exit-code 3 --python "$here/stages.py" -- "$d/$m.glb" "$t" "${3:-25}" "${4:-all}" >"$d/stages.log" 2>&1 || { tail -5 "$d/stages.log"; exit 1; }
cd "$t"; magick montage -label '%t' ./*.png -tile 6x -geometry 480x+3+3 -background '#222' -fill white "$d/stages.jpg"; rm -rf "$t"; echo "$d/stages.jpg"
