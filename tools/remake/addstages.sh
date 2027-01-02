#!/usr/bin/env bash
# A finished recipe with construction, work and door added (addstages.py), then a sheet of all its stages.
#   tools/remake/addstages.sh <pack repo> <model> [draft|fast|final]
# Recipe: <repo>/out/remake/<model>.py; what is added: <repo>/art/buildings/stages.py (env STAGES); result: <repo>/out/remake/<model>/ and stages.jpg in it.
# env HEAD_=<degrees> heading of the sheet's camera, WHAT=build|work|all|no
set -uo pipefail
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
repo="$(realpath "$1")"; m=$2; export Q="${3:-draft}"
rec="$repo/out/remake/$m.py"; [ -e "$rec" ] || rec="$(realpath "${RECIPES:-$repo/out/remake}")/$m.py"
cfg="$(realpath "${STAGES:-$repo/art/buildings/stages.py}")"; log="$repo/out/remake/$m.addstages.log"
ws="$(dirname "$repo")"; cd "$repo"
run() { env -i HOME="$HOME" PATH=/usr/bin:/bin XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" DOW4_WS="$ws" Q="$Q" ${PX:+PX="$PX"} THREADS="${THREADS:-5}" PYTHONPATH="$here:$(dirname "$rec"):$(dirname "$cfg")" \
    PYTHONDONTWRITEBYTECODE=1 timeout "${LIMIT:-3000}" "${BLENDER:-$here/../blender_away.py}" -b --python-use-system-env --python-exit-code 3 "$@"; }
run --python "$here/addstages.py" -- "$rec" "$cfg" >"$log" 2>&1; rc=$?
grep -E "^(OLD|NEW|GATE|COLOUR|RIG|WROTE|TRACE)|Error|error:|Traceback|File \"|^    |Killed" "$log" | grep -vE "addon_utils|part |NEW WARNING" | tail -n 45
[ $rc = 0 ] || { echo "BUILD FAILED ($rc), see $log"; exit $rc; }
[ "${WHAT:-all}" = no ] && exit 0
out="$repo/out/remake/$m/stages"; rm -rf "$out"
run --python "$here/stages.py" -- "$repo/out/remake/$m/$m.glb" "$out" "${HEAD_:-25}" "${WHAT:-all}" >>"$log" 2>&1 || { tail -5 "$log"; exit 1; }
montage "$out"/*.png -tile 4x -geometry 480x+3+3 "$out.jpg" && echo "SHEET $out.jpg"
