#!/usr/bin/env bash
# film.sh <test pack (test_pack.py)> <out dir> <new unit> <old unit> [key=value ...]: one match, old squad and new squad do the same things: stand, walk, shoot, fight hand to hand, fall.
#   each scene from close by and, recorded off the screen, from the game's own camera. Then tools/stage_film.py <out dir> <film.mp4>.
#   art/infantry/film.sh ~/.cache/dow4-build/own-art/dow4-csm <main checkout>/out/runs/ownart1-film unit_csm_intercessor_boltrifle_default unit_csm_intercessor_stalker_boltrifle
set -euo pipefail
cd "$(dirname "$0")/../.."; PACK=$(realpath "$1") OUT=$2 NEW=$3 OLD=$4; shift 4; ID=$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["id"])' "$PACK/pack/pack.json"); export PACKS=$PACK
FOE=${FOE:-unit_spm_intercessor_boltrifle_default} N=100 W=0 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
o look 45 205; o spawn $OLD 52 206; o spawn $NEW 36 206; o wait 90; o lookat $NEW; o wait 10; o shot 1_stand; o screen 1 stand-game 4; o film stand 5 44,206 30 14 340 4; o wait 110
o film walk-old 7 $OLD 24 11 330 4; o screen 2 walk-game 7; o move $OLD 30 182; o move $NEW 14 182; o wait 60; o shot 2_walk; o wait 70; o film walk-new 7 $NEW 24 11 330 4; o move $NEW 30 206; o move $OLD 46 206; o wait 150
for u in old:$OLD:46 new:$NEW:30; do IFS=: read -r n id x <<< "$u"; o lookat $id; o foes $FOE $((x - 16)) 178; o wait 4; o film shoot-$n 7 $id 26 12 320 4; o screen 3 shoot-$n-game 6; o attackmove $id $((x - 4)) 200; o wait 60; o shot 3_shoot_$n; o wait 60; done
for u in old:$OLD:46 new:$NEW:30; do IFS=: read -r n id x <<< "$u"; o foes ${CLOSE:-unit_spm_asintercessor_chainswd_default} $((x - 8)) 196; o wait 4; o lookat $id; o film melee-$n 9 $id 24 12 330 4; o screen 4 melee-$n-game 8; o wait 80; o shot 4_melee_$n; o wait 80; done
for u in old:$OLD new:$NEW; do IFS=: read -r n id <<< "$u"; o spawn $id 60 222; o wait 50; o film fall-$n 9 60,222 26 16 340 3; o fell $id; o wait 150; done
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 150))} MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1
export EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
[ -z "${DRY:-}" ] || { echo "$ID, $W ticks, ${SECS} s"; echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:"$ID" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$ORDERS" "$@"
