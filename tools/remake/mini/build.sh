#!/usr/bin/env bash
# A remake in the display-miniature look: near-black coat, thin cold edges, dark panel lines, aged gold borders, light grime.
#   tools/remake/mini/build.sh <race>/<model> [fast|final] [mini|both|grime]      recipe: tools/remake/recipes/<race>/<model>.py
# mini = the clean paint, both = with the light grime on it (the owner's choice of 2027-01-01, default), grime = the recipe's own colours and full grime.
# Writes ${OWN_ART:-~/workspace/dow4-own-art}/<race>/<model>/build/: <model>.glb, .blend, the four pictures, report.json, and three photos. A final build
# also makes the finished model one folder up: dark tones lifted for the game's light (../lift.py), with its .blend and report.json. ../testpack.py takes it there.
# env: LIFT     how far (default .8, 1 = not at all), chosen in a match: docs/own-art-plan.md
#      SCHEME   black | red (SCHEMES in minipaint.py)      LIMIT  triangles (34000)      PX  texture size      PHOTOS=0  no photos
# A final build takes 5 to 12 minutes. It goes to srv when that is free (tools/blender_away.py), else here, in the line of tools/blender_away.py.
set -euo pipefail
here=$(cd "$(dirname "$(realpath "$0")")" && pwd); kit=$(dirname "$here"); race=${1%/*} model=${1#*/}; export Q=${2:-fast} LOOK=${3:-both}
rec=$kit/recipes/$race/$model.py; [ -f "$rec" ] || { echo "no recipe $rec" >&2; exit 2; }
out=${OWN_ART:-$HOME/workspace/dow4-own-art}/$race/$model/build; mkdir -p "$out"; log=$out/build.log
bl=${BLENDER:-$kit/../blender_away.py}
run() { env -i HOME="$HOME" PATH=/usr/bin:/bin XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" ${BLENDER_HOST:+BLENDER_HOST="$BLENDER_HOST"} ${DOW4_WS:+DOW4_WS="$DOW4_WS"} Q="$Q" LOOK="$LOOK" RECIPE="$rec" OUTROOT="$(dirname "$out")" \
  SCHEME="${SCHEME:-black}" LIMIT="${LIMIT:-34000}" THREADS="${THREADS:-8}" PX="${PX:-$([ "$Q" = final ] && echo 2048 || echo 1280)}" PYTHONPATH="$kit:$here:$(dirname "$rec")" PYTHONDONTWRITEBYTECODE=1 "$bl" "$@"; }
run -b --python-use-system-env --python-exit-code 3 --python "$here/run.py" >"$log" 2>&1 || { grep -v Warning "$log" | tail -n 25; echo "BUILD FAILED, see $log"; exit 1; }
grep -E "^(away|NEW [0-9]|NEW WARN|NEW look|GATE|COLOUR|WROTE)" "$log" | cut -c1-260
[ "${PHOTOS:-1}" = 0 ] || run -b --factory-startup -P "$here/look.py" -- "$out" "$model=$out/$model.glb" 2>&1 | grep -E "Error|line " || true
ls "$out"/*_tex.png 2>/dev/null || true
[ "$Q" = final ] || exit 0
up=$(dirname "$out"); /usr/bin/python3 "$kit/lift.py" "$out/$model.glb" "$up/$model.glb" "${LIFT:-.8}"; cp "$out/$model.blend" "$out/report.json" "$up/"; echo "FINISHED $up/$model.glb, dark tones lifted ${LIFT:-.8}"
