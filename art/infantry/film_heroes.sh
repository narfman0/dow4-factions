#!/usr/bin/env bash
# film_heroes.sh <pack> <out dir> "<unit>[:gun] ..." [key=value ...]: one match on pale snow for commanders and other figures that fight alone. First all side by side: they stand and run.
#   Then one after the other, 40 m from the rest: shoots at Orks (only with :gun), fights Orks hand to hand, falls. Every scene by a camera of its own; the first two also off the screen.
#   Then tools/stage_film.py <out dir> <film.mp4>. CHOSEN=<unit>: the commander the slot starts with (the
#   pack's first one); he is there already and is not spawned a second time. DRY=1 prints the orders. film.sh is for an old and a new squad, film_two.sh for two squads of a new faction.
set -euo pipefail
cd "$(dirname "$0")/../.."; PACK=$(realpath "$1") OUT=$2; read -ra U <<< "$3"; shift 3; ID=$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["id"])' "$PACK/pack/pack.json"); export PACKS=$PACK
SHOOT=unit_ork_shootaboy_shoota_default CHOP=unit_ork_choppaboy_choppa_default N=100 W=0 ORDERS= M=${#U[@]}
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
at() { awk -v k="$1" -v r="${2:-0}" -v s="${3:- }" 'BEGIN { printf "%.1f%s%.1f", -138 + (r - k) * .7071, s, 262 + (k + r) * .7071 }'; }      # a strip towards the game's camera: metres along it, to the right
row() { i=0; for u in "${U[@]}"; do [ "$1:${u%%:*}" = "spawn:${CHOSEN:-}" ] || o "$1" "${u%%:*}" $(at "$2" $((i * ${GAP:-4} - (M - 1) * ${GAP:-4} / 2))) ${3:-}; i=$((i + 1)); done; }
o look $(at 44); row spawn 34; o wait 60; row move 44; row arrive 44 4; o wait 50; o zoom 0.25; o shot 1_stand; o screen 1 stand-game 5; o film stand 6 $(at 44 0 ,) 24 7 225 1.4; o wait 140
row move 18; row arrive 18 4; o look $(at 38); o wait 20; o film run 6 $(at 36 0 ,) 27 9 240 1; o screen 2 run-game 6; o wait 20; row move 46; o wait 110; row arrive 46 4; row move 0; row arrive 0 4
for u in "${U[@]}"; do IFS=: read -r id gun <<< "$u"; n=${id#unit_*_}; n=${n//_/-}
  o look $(at 46); o film run-$n 5 $id 15 5 300 1.2; o wait 10; o move $id $(at 46); o arrive $id $(at 46) 4; o film stand-$n 4 $id 10 3 215 1.5; o wait 90
  if [ -n "$gun" ]; then o foes $SHOOT $(at 66) 3; o film shoot-$n 7 $id 10 4 190 1.3; o wait 125; o shot shoot_$n; o fell "3:$SHOOT"; o wait 10; fi
  [ -z "$gun" ] || o style $id melee; for k in -3 3; do o foes $CHOP $(at 54 $k) 3; done; o film melee-$n 10 $id 13 6 225 1.3; o wait 170; o shot melee_$n; o fell "3:$CHOP"; o wait 10; o move $id $(at 46); o arrive $id $(at 46) 3; o wait 30
  o film fall-$n 8 $(at 46 0 ,) 12 6 225 .6; o wait 24; o fell $id; o wait 130; done
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 260))} MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1
export EXTRA='{"scenario": "Iceland_FrozenTombs_mp_4p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
[ -z "${DRY:-}" ] || { echo "$ID, $W ticks, ${SECS} s"; echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:"$ID" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$ORDERS" "$@"
