#!/usr/bin/env bash
# Runs one recipe in headless Blender, then photographs old and new side by side in the asset viewer.
#   tools/remake/build.sh <recipe.py> [fast|final] [view,view...]      recipe: <repo>/out/remake/<model>.py
# SLOTS builds run at a time (default 5) for all callers together; the others wait. Log: <recipe>.log
set -uo pipefail
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
rec="$(realpath "$1")"; export Q="${2:-fast}"; views="${3:-}"
bl="${BLENDER:-$here/../blender_away.py}"
log="${rec%.py}.log"; lock="$HOME/.cache/dow4-remake"; mkdir -p "$lock"
i=0
while :; do
    exec 9>"$lock/slot$((i % ${SLOTS:-5}))"
    flock -n 9 && break
    i=$((i + 1)); [ $((i % ${SLOTS:-5})) = 0 ] && sleep 1
done
# cpu 4 (and its twin 16) of this machine is faulty: a job on it resets the box
systemd-run --user --scope --quiet -p MemoryMax=7G taskset -c 0-3,5-15,17-23 env -i HOME="$HOME" PATH=/usr/bin:/bin \
    XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" Q="$Q" THREADS="${THREADS:-5}" ${PX:+PX="$PX"} ${DOW4_WS:+DOW4_WS="$DOW4_WS"} PYTHONPATH="$here:$(dirname "$rec")" PYTHONDONTWRITEBYTECODE=1 \
    timeout "${LIMIT:-1500}" "$bl" -b --python-use-system-env --python-exit-code 3 --python "$rec" >"$log" 2>&1 9>&-
rc=$?
grep -E "^(OLD|NEW|GATE|COLOUR|RIG|WROTE)|Error|error:|Traceback|File \"|^    " "$log" | grep -vE "Warning|addon_utils" | tail -n 40
[ $rc = 0 ] || { echo "BUILD FAILED ($rc), see $log"; exit $rc; }
race="$(basename "$(dirname "$(dirname "$(dirname "$rec")")")")"; race="${race#dow4-}"
exec 9>&-
[ "$views" != none ] || exit 0
"$here/shots.sh" "$race" "$(basename "${rec%.py}")" ${views:+"$views"}
