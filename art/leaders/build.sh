#!/usr/bin/env bash
# art/leaders/build.sh <leader> <step> [args]      output: $LEADERS_OUT/<leader>  (default ~/.cache/dow4-build/leaders/<leader>)
#   sculpt [views]   coarse sculpt and pictures of it, no bake: the loop for shapes and colours
#   fast [clips]     coarse sculpt, 1024 bake, clips on it, checks, clip sheet
#   anim [clips]     only the clips again, on the last fast body
#   final            full sculpt, 4096 bake (TEX=; the packer keeps the size), clips, GLB, all sheets
#   rebake           bake, clips and GLB again from the full sculpt that is there
#   look <blend> views...    pictures of hero_fast, hero, body_fast or body
#   FILM=12          only every 12th frame of the clips is drawn, for a quick sheet
#   AWAY=1           Blender jobs that draw nothing (sculpt, bake) go to a free machine (tools/blender_away.py), with the parts of monster-forge they need
set -euo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; n=$1; st=$2; shift 2
export LEADER_OUT="${LEADERS_OUT:-$HOME/.cache/dow4-build/leaders}/$n"; mkdir -p "$LEADER_OUT/r" "$LEADER_OUT/film" "$LEADER_OUT/sheets" "$HOME/.cache/mf-tmp"
B="$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender"
if [ -n "${AWAY:-}" ]; then
  FAR="$H/../../tools/blender_away.py"; MF="${MONSTER_FORGE:-$H/../../../monster-forge}"; export MONSTER_FORGE="$HOME/.cache/dow4-build/leaders/.monster-forge"; mkdir -p "$MONSTER_FORGE"/{tools,data}
  rsync -a --delete --exclude __pycache__ "$MF/tools/build" "$MONSTER_FORGE/tools/"; rsync -a "$MF/data/registry" "$MONSTER_FORGE/data/"
fi
TRIS=${TRIS:-50000}; TEX=${TEX:-4096}
# cores: number 4 of this machine is faulty; one heavy job per leader at a time
bl() { local log=$1 b=$B; shift; case $1 in */make.py|*/bake.py) b=${FAR:-$B};; esac; env -i HOME="$HOME" PATH=/usr/bin:/bin TMPDIR="$HOME/.cache/mf-tmp" LEADER_OUT="$LEADER_OUT" ${MONSTER_FORGE:+MONSTER_FORGE="$MONSTER_FORGE"} choom -n 600 -- nice -n 10 taskset -c 0-3,5-15,17-23 "$b" -b -t "${THREADS:-7}" --factory-startup --python-exit-code 1 -P "$@" > "$LEADER_OUT/$log" 2>&1 || { grep -vE '^(Fra:|\s*$)' "$LEADER_OUT/$log" | tail -25; exit 1; }; grep -E '^PART|^EXPORT DONE|EXPORT hi' "$LEADER_OUT/$log" | cut -c1-600 || true; }
mem() { [ -z "${AWAY:-}" ] || return 0; while [ "$(awk '/MemAvailable/{print int($2/1048576)}' /proc/meminfo)" -lt "$1" ]; do sleep 15; done; }
look() { local b=$1; shift; rm -f "$LEADER_OUT/r/${b}_"*; bl look.log "$H/look.py" -- "$n" "$b" "$LEADER_OUT/r/$b" "${PX:-700}" "$@"; local o="$LEADER_OUT/sheets/$b-$(date +%H%M%S).jpg"; /usr/bin/python3 "$H/sheet.py" rest "$o" 600 $(ls -tr "$LEADER_OUT/r/${b}_"*.png); echo "SHEET $o"; }
clips() { local f=$1 c="${2:-$(grep -oE '^CLIPS\["[a-z_0-9]+' "$H/$n/clips.py" | cut -d\" -f2 | paste -sd,)}"; shift; bl anim.log "$H/$n/anim.py" -- $f --film=${FILM:-2} --only="$c" ${ANIM:-}; local o="$LEADER_OUT/sheets/clips-$(date +%H%M%S).jpg"; /usr/bin/python3 "$H/sheet.py" clips "$o" "$LEADER_OUT/film" ${c//,/ }; echo "SHEET $o"; }
exec 9> "$LEADER_OUT/.lock"; flock 9
case $st in
  sculpt) mem 4; bl make.log "$H/make.py" -- "$n" fast; look hero_fast ${@:-front q left back};;
  fast) mem 5; bl make.log "$H/make.py" -- "$n" fast; bl bake.log "$H/bake.py" -- "$n" "$TRIS" 1024 fast; clips --fast "${1:-}";;
  anim) clips --fast "${1:-}";;
  final) mem 8; bl make.log "$H/make.py" -- "$n"; exec 8> "$LEADER_OUT/../.bakelock"; flock 8; mem 9; bl bake.log "$H/bake.py" -- "$n" "$TRIS" "$TEX"; exec 8>&-; look hero front q left back; look body front q left right back qb game top; ANIM="--glb ${ANIM:-}" clips ""; ls -la "$LEADER_OUT/$n.glb";;
  rebake) exec 8> "$LEADER_OUT/../.bakelock"; flock 8; mem 9; bl bake.log "$H/bake.py" -- "$n" "$TRIS" "$TEX"; exec 8>&-; ANIM="--glb ${ANIM:-}" clips ""; ls -la "$LEADER_OUT/$n.glb";;
  look) look "$@";;
  *) sed -n 2,11p "$0"; exit 2;;
esac
