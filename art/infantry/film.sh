#!/usr/bin/env bash
# film.sh <test pack (test_pack.py)> <out dir> <new unit> <old unit> [key=value ...]: one match on pale snow, old squad and new squad next to each other do the same things at the same
#   time: stand, run, shoot at Orks, fight them hand to hand, fall. Each scene by a camera of its own and, recorded off the screen, by the game's; in both the old squad is on the left.
#   Make the test pack with LONG=unit_spm_intercessor, else the squads are through with the Orks before the film is. Then tools/stage_film.py <out dir> <film.mp4>.
#   art/infantry/film.sh ~/.cache/dow4-build/own-art/dow4-csm <main checkout>/out/runs/ownart1-film unit_csm_intercessor_boltrifle_default unit_csm_intercessor_stalker_boltrifle
#   DRY=1 prints the orders; "fell" takes every unit of that id, one after the other. Black armour cannot be judged on HiveCity_HighStratum (night) or in the Deep Desert (night, high grass).
set -euo pipefail
cd "$(dirname "$0")/../.."; PACK=$(realpath "$1") OUT=$2 NEW=$3 OLD=$4; shift 4; ID=$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["id"])' "$PACK/pack/pack.json"); export PACKS=$PACK
SHOOT=unit_ork_shootaboy_shoota_default CHOP=unit_ork_choppaboy_choppa_default N=100 W=0 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
# the stage is a strip that runs towards the game's camera: at <metres along it> [metres to the right]
at() { awk -v k="$1" -v r="${2:-0}" -v s="${3:- }" 'BEGIN { printf "%.1f%s%.1f", -138 + (r - k) * .7071, s, 262 + (k + r) * .7071 }'; }
both() { o "$1" $OLD $(at "$2" -5.5); o "$1" $NEW $(at "$2" 5.5); }
come() { both move "$1"; o arrive $OLD $(at "$1" -5.5) 4; o arrive $NEW $(at "$1" 5.5) 4; o wait "${2:-30}"; }
view() { o film "$1" "$2" $(at "$3" 0 ,) "$4" "$5" "$6" "${7:-1.3}"; }      # name seconds place distance height heading; heading 225 looks as the game's camera does
T=bdg_${ID}_turretsmall_base_s1; o raze $T#2; o raze $T
o look $(at 6); both spawn 0; o wait 60; come 7 40; o shot 1_stand; o screen 1 stand-far 3; o wait 64; o zoom 0.25; o wait 20; o screen 2 stand-game 4; view stand 5 7 18 7 225; o wait 100
o look $(at 21); view run 6 20 25 10 245 1; o screen 3 run-game 6; o wait 14; come 34 30
o look $(at 36); for r in -9 0 9; do o foes $SHOOT $(at 57 $r) 3; done; view shoot 7 35 20 8 200; o screen 4 shoot-game 7; o wait 125
for u in old:$OLD new:$NEW; do o film shoot-${u%%:*} 5 ${u#*:} 11 5 205 1.3; o wait 88; done; o shot 4_shoot; o fell "3:$SHOOT"; o wait 10; come 34 10
for u in $OLD $NEW; do o style $u melee; done; for r in -6 6; do o foes $CHOP $(at 43 $r) 3; done; view melee 9 36 20 9 200; o screen 5 melee-game 9; o wait 155
for u in old:$OLD new:$NEW; do o film melee-${u%%:*} 8 ${u#*:} 13 6 225 1.3; o wait 136; done; o shot 5_melee; o fell "3:$CHOP"; o wait 10; for u in $OLD $NEW; do o style $u ranged; done
come 14 10; come 21 40; o look $(at 21); o wait 20; view fall 10 21 19 9 225 .5; o screen 6 fall-game 9; o wait 20; o fell $OLD; o fell $NEW; o wait 180
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 200))} MAXREAL=${MAXREAL:-840} SHOT=60 SLOT=1
export EXTRA='{"scenario": "Iceland_FrozenTombs_mp_4p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
[ -z "${DRY:-}" ] || { echo "$ID, $W ticks, ${SECS} s"; echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:"$ID" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$ORDERS" "$@"
