#!/usr/bin/env bash
# Several buildings in one Blender (addstages_batch.py), then a sheet of stages for each.
#   tools/remake/addstages_batch.sh <draft|fast|final> <log> <pack repo>:<model>[:heading[:build|work|all|no]] ...
set -uo pipefail
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"; export Q=$1; log=$2; shift 2
A=(); S=(); P="$here"
for x in "$@"; do
    IFS=: read -r repo m head sheet <<<"$x"; repo="$(realpath "$repo")"; ws="$(dirname "$repo")"
    A+=("$repo/out/remake/$m.py:$repo/art/buildings/stages.py:${head:-25}:${sheet:-all}"); S+=("$repo/out/remake/$m"); rm -rf "$repo/out/remake/$m/stages"
done
env -i HOME="$HOME" PATH=/usr/bin:/bin XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" DOW4_WS="$ws" Q="$Q" ${PX:+PX="$PX"} THREADS="${THREADS:-5}" PYTHONPATH="$P" PYTHONDONTWRITEBYTECODE=1 \
    timeout "${LIMIT:-7200}" "${BLENDER:-$here/../blender_away.py}" -b --python-use-system-env --python "$here/addstages_batch.py" -- "${A[@]}" >"$log" 2>&1
grep -E "^(JOB|NEW size|GATE|BATCH)|Error|Killed" "$log"
for s in "${S[@]}"; do [ -d "$s/stages" ] && montage "$s/stages"/*.png -tile 4x -geometry 480x+3+3 "$s/stages.jpg"; done
