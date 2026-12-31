#!/usr/bin/env bash
# The lobby's faction lists, opened and clicked in the sandbox (plugin/ListTest.cs): is every list wholly on screen, can its last entry be
# clicked, does a click on a pack pick it, with the lobby scrolled up and down. All packs, no match. About 3 minutes.
#
#   [MAP=<scenario>] [PICTURE="3440x1440 low"] tools/lobby_lists.sh <out dir, absolute> ["row:pack,row:pack"] [key=value for [Test] ...]
#
# Result: the "list walk:" lines of factions/factions.log ("done, N lists opened, 0 faults") and the pictures factions/walk_*.png.
# START=<s>: then the match starts with the picked packs and runs that many seconds of game time.
# FactionListAbove=false: lists as in 0.4.5 to 0.5.0, never above their row.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); OUT=${1:?out dir}; PICKS=${2:-8:wea,7:eld,1:tau}; shift; [ $# = 0 ] || shift
MAP=${MAP:-HiveCity_Manufactorum_Custom_Labyrinth_8P}
T=$(mktemp -d "${TMPDIR:-$HOME/.cache}/lists.XXXXXX"); trap 'rm -rf "$T"' EXIT
PACKS=
for d in "$ROOT"/../dow4-*/pack/pack.json; do
  r=$(cd "$(dirname "$d")/.." && pwd); [ ! -f "$r/.git" ] || continue      # a worktree holds unfinished work
  n=$T/$(basename "$r"); mkdir -p "$n/out"; ln -s "$r/pack" "$n/pack"      # pictures only: no models or voices are needed here
  [ ! -d "$r/out/cards" ] || ln -s "$r/out/cards" "$n/out/cards"
  PACKS="$PACKS $n"
done
export PACKS PICTURE="${PICTURE:-3440x1440 low}" FOLLOW=0
EXTRA="{\"scenario\": \"$MAP\", \"fast\": false, \"start\": $([ "${START:-0}" = 0 ] && echo false || echo true), \"holdLobby\": ${HOLD:-85}, \"seconds\": ${START:-5}, \"maxSeconds\": 500, \"shotEvery\": 0, \"difficulty\": {\"1\": 2}}"
export EXTRA
"$ROOT/tools/boxmatch.sh" eld "$OUT" LobbySlots= Census=false "FactionListWalk=$PICKS" "$@" || true
grep -a "list walk\|faction list:" "$OUT/factions/factions.log"
