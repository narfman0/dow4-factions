#!/usr/bin/env bash
# film.sh <test pack> <out dir> [key=value ...]: one match on pale snow, today's Defiler (left) and the new one (right) do the same at the same time: stand, run, shoot, fight hand to hand, fall; the new one
#   alone: the turret follows a target beside and behind it, the flamer, the unit panel, two other legions' colours. Then tools/stage_film.py <out dir> <film.mp4>. DRY=1 prints the orders. Stage as in art/infantry/film.sh.
#   test pack: test_pack.sh beside this
set -euo pipefail
cd "$(dirname "$0")/../../.."; export PACKS=$(realpath "$1") OUT=$2; shift 2
NEW=unit_csm_invictor_twinautocannon OLD=unit_csm_invictor_twinautocannon_tls FLAME=unit_csm_invictor_incendium_default SHOOT=unit_ork_shootaboy_shoota_default CHOP=unit_ork_choppaboy_choppa_default DREAD=unit_ork_deffdread_bigshoota_default N=100 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
at() { awk -v k="$1" -v r="${2:-0}" -v s="${3:- }" 'BEGIN { printf "%.1f%s%.1f", -138 + (r - k) * .7071, s, 262 + (k + r) * .7071 }'; }
both() { o "$1" $OLD $(at "$2" -7); o "$1" $NEW $(at "$2" 7); }
come() { both move "$1"; o arrive $OLD $(at "$1" -7) 5; o arrive $NEW $(at "$1" 7) 5; o wait "${2:-30}"; }
view() { o film "$1" "$2" $(at "$3" "${8:-0}" ,) "$4" "$5" "$6" "${7:-2.2}"; }          # name seconds place distance height heading aim [right]; heading 225 looks as the game's camera does
T=bdg_csm_turretsmall_base_s1; o raze $T#2; o raze $T
o look $(at 6); both spawn 0; o wait 60; come 7 50; o zoom 0.45; o wait 30; o shot 1_stand; o screen 5 stand-game 4; view stand 6 7 27 10 225; o wait 120; view back 5 7 27 11 45; o wait 105
o look $(at 24); view run 5 30 33 12 250; o screen 1 run-game 6; o wait 14; come 40 40
o look $(at 42); for r in -8 8; do o foes $DREAD $(at 72 $r) 4; done; view shoot 8 42 27 10 200; o screen 2 shoot-game 8; o wait 150; o film shoot-old 5 $OLD 16 6 200 2.5; o wait 95; o film shoot-new 6 $NEW 16 6 200 2.5; o wait 110; o shot 2_shoot; o fell 3:$DREAD; o wait 20
for u in $OLD $NEW; do o style $u melee; done; for r in -9 -4 4 9; do o foes $CHOP $(at 54 $r) 3; done; view melee 10 46 29 12 205; o screen 3 melee-game 10; o wait 175
o film melee-old 7 $OLD 17 7 205 2; o wait 125; o film melee-a 10 $NEW 17 7 205 2; o film melee-b 10 $NEW 17 7 25 2; o film melee-c 10 $NEW 17 7 295 2; o wait 175; o shot 3_melee; o fell 3:$CHOP; o wait 20; for u in $OLD $NEW; do o style $u ranged; done
# it walks away from its enemies: does the turret go on firing at them, over its rear?
o foes $DREAD $(at 64 4) 4; o foes $DREAD $(at 64 12) 4; o wait 45; o film turret 9 $NEW 20 11 290 2.5; o wait 10; o move $NEW $(at 6 7); o wait 150; o fell 3:$DREAD; o wait 20
come 22 10; o look $(at 22); o wait 30; view fall 9 22 24 10 225 1.5; o film fall-new 9 $(at 22 7 ,) 15 7 205 1.8; o screen 4 fall-game 9; o wait 20; o fell $OLD; o fell $NEW; o wait 170
o look $(at 6); o spawn $FLAME $(at 6); o wait 70; o select $FLAME; o lookat $FLAME; o wait 15; o shot 5_panel; o select none
o foes $SHOOT $(at 20 -4) 3; o foes $SHOOT $(at 20 4) 3; o film flame 9 $FLAME 17 7 200 2; o wait 170; o fell 3:$SHOOT; o fell $FLAME; o wait 60
o colours worldeaters; o wait 10; o look $(at 36); o spawn $NEW $(at 36 -7); o wait 30; o colours thousandsons; o wait 10; o spawn $NEW $(at 36 7); o wait 70; view legions 6 36 25 10 225; o wait 115; o shot 6_legions
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1 DIRECT=${DIRECT:-1}
export EXTRA='{"scenario": "Iceland_FrozenTombs_mp_4p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
[ -z "${DRY:-}" ] || { echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh csm "$OUT" LobbySlots=1:csm HumanPlayer=true OrderLog=true Census=true MuzzleCheck=true "PlayerOrders=$ORDERS" "$@"
