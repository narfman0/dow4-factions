#!/usr/bin/env bash
# film_two.sh <pack> <out dir> <shooting unit> <melee unit> [key=value ...]: one match, two squads show what they do: stand, walk, shoot, fight hand to hand, fall; close by and, recorded
#   off the screen, from the game's own camera. MAP=, AT="x y": another map and the middle of an open place of 60 x 60 m there (default: a hall at night).
#   Then tools/stage_film.py <out dir> <film.mp4>. film.sh is the same for an old and a new model of one squad.
set -euo pipefail
cd "$(dirname "$0")/../.."; PACK=$(realpath "$1") OUT=$2 G=$3 M=$4; shift 4; ID=$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["id"])' "$PACK/pack/pack.json"); export PACKS=$PACK
FOE=${FOE:-unit_spm_intercessor_boltrifle_default} CLOSE=${CLOSE:-unit_spm_asintercessor_chainswd_default} N=100 W=0 ORDERS= MAP=${MAP:-HiveCity_HighStratum_mp_2p_01}; read -r DX DY <<< "${AT:-44 206}"; DX=$((DX - 44)) DY=$((DY - 206))
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
o look $((DX + 45)) $((DY + 205)); o spawn $G $((DX + 52)) $((DY + 206)); o spawn $M $((DX + 36)) $((DY + 206)); o wait 90; o lookat $M; o wait 10; o shot 1_stand; o screen 1 stand-game 4; o film stand 5 $((DX + 44)),$((DY + 206)) 24 14 340 4; o wait 110
o film stand-guns 4 $G 9 10 335 2; o wait 90; o film stand-claws 4 $M 9 10 335 2; o wait 90
o film walk-guns 7 $G 20 11 330 4; o screen 2 walk-game 7; o move $G $((DX + 30)) $((DY + 182)); o move $M $((DX + 14)) $((DY + 182)); o wait 60; o shot 2_walk; o wait 70; o film walk-claws 7 $M 20 11 330 4; o move $M $((DX + 30)) $((DY + 206)); o move $G $((DX + 46)) $((DY + 206)); o wait 150
o lookat $G; o foes $FOE $((DX + 30)) $((DY + 178)); o wait 4; o film shoot-guns 7 $G 22 12 320 4; o screen 3 shoot-game 6; o attackmove $G $((DX + 42)) $((DY + 200)); o wait 60; o shot 3_shoot; o wait 60
o lookat $M; o foes $FOE $((DX + 12)) $((DY + 184)); o wait 4; o film charge-claws 9 $M 22 12 325 4; o screen 4 charge-game 8; o attackmove $M $((DX + 16)) $((DY + 188)); o wait 80; o shot 4_charge; o wait 80
for u in claws:$M:30 guns:$G:46; do IFS=: read -r n id x <<< "$u"; o spawn $id $((DX + x)) $((DY + 206)); o wait 60; o foes $CLOSE $((DX + x - 8)) $((DY + 196)); o wait 4; o lookat $id; o film melee-$n 9 $id 20 12 330 4; o screen 5 melee-$n-game 8; o wait 80; o shot 5_melee_$n; o wait 80; done
for u in guns:$G claws:$M; do IFS=: read -r n id <<< "$u"; o spawn $id $((DX + 60)) $((DY + 222)); o wait 50; o film fall-$n 9 $((DX + 60)),$((DY + 222)) 22 16 340 3; o fell $id; o wait 150; done
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 150))} MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1
export EXTRA='{"scenario": "'$MAP'", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
[ -z "${DRY:-}" ] || { echo "$ID, $W ticks, ${SECS} s"; echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:"$ID" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$ORDERS" "$@"
