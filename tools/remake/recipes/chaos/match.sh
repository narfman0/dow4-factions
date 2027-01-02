#!/usr/bin/env bash
# The game runs of the remade Chaos vehicles, old beside new, unattended through box_away.sh.
#   match.sh dark    the darkest map: today's Predator and three strengths of the lift (1, .8, .65) in a row, every other pair, the unit panels, other army colours
#   match.sh day     a desert by day: all of them stand, drive, fight, two fall
#   match.sh close   the same desert: old beside new, two other legions' colours, Vindicator and Rhino firing from near (GUNS=1: only those two and three Land Raiders)
# The camera's heading: 0 = it stands on the map's +y side, 90 on the +x side. On the desert map slots 1 and 2 are allies, 3 and 4 the enemy.
# PACKS = a copy made by tools/remake/testpack.py with --old --cards (default ~/workspace/dow4-own-art/_test/all/dow4-chaos). "dark" also needs the units unit_csm_predg1 and
# unit_csm_predg65 in it: models pred_g1 and pred_g65 = the Predator with lift 1 and .65 (../../lift.py, then glb2tyrm.py --height 2.894), lines like the Predator's.
# It starts only when a place is free and nobody who could take it waits (NOW=1: get in line at once). TAKE=<suffix> for a second take, DRY=1 prints the call.
# Result: ~/workspace/dow4-factions/out/runs/oa2-<dark|day|close>; film: tools/stage_film.py <run> <out.mp4>
set -uo pipefail
cd "$(dirname "$(readlink -f "$0")")/../../../.."; export PACKS=${PACKS:-$HOME/workspace/dow4-own-art/_test/all/dow4-chaos}
W=${1:-}; OUT=~/workspace/dow4-factions/out/runs/oa2-$W${TAKE:-}; N=100; O=; o() { O="$O${O:+|}$N $*"; N=$((N+1)); }
P=unit_csm_gladiator_reaper_default V=unit_csm_gladiator_valiant R=unit_csm_rhino L=unit_csm_repulsorexec_plasmainci_default D=unit_csm_dreadnoughtrdm_onsgatling_default X=unit_csm_dreadnoughtrdm_plasmainci
MEN=unit_csm_intercessor_boltrifle_default
case $W in
dark)
  MAP=HiveCity_HighStratum_mp_2p_01; DIFF='{"1": 0, "2": 0}'
  o look -36 158; o spawn unit_csm_oldpredator -60 160; o spawn unit_csm_predg1 -44 160; o spawn $P -28 160; o spawn unit_csm_predg65 -12 160; o spawn $MEN -36 148; o wait 60; o shot game
  for h in 0 90 180 270; do o film row$h 3 -36,160 46 24 $h 2; o wait 45; done
  for u in unit_csm_oldpredator unit_csm_predg1 $P unit_csm_predg65; do o film near-${u##*_csm_} 3 $u 15 8 30 2.5; o wait 45; done
  o look 20 165; o spawn unit_csm_oldvindicator 10 158; o spawn $V 24 158; o spawn unit_csm_oldrhino 40 158; o spawn $R 54 158
  o spawn unit_csm_oldlandraider -60 182; o spawn $L -42 182; o spawn unit_csm_olddreadnought -24 180; o spawn $D -14 180; o spawn unit_csm_olddreadnoughtplasma -2 180; o spawn $X 8 180; o wait 60
  o film pair-vr 4 32,158 44 20 0 2; o wait 60; o film pair-ld 4 -28,181 46 20 0 2; o wait 60
  for u in $P $V $R $L $D $X; do o select $u; o lookat $u; o wait 10; o shot panel-${u##*_csm_}; done; o select none
  o colours emperorschildren; o wait 10; o spawn $P -60 142; o spawn $R -46 142; o wait 60; o colours ironwarriors; o wait 10; o spawn $P -30 142; o spawn $L -12 142; o wait 60; o look -36 142; o film schemes 4 -36,142 44 22 0 2; o wait 60 ;;
day)
  MAP=DesertWasteland_DeepDesert_mp_4P_01; DIFF='{"1": 0, "2": 0, "3": 0, "4": 0}'
  o look -125 50; o spawn $R -165 62; o spawn $P -165 44; o spawn $V -150 76; o spawn $L -150 30; o spawn $D -142 54; o spawn $X -142 44; o spawn $MEN -130 50; o wait 60; o shot day
  o film all 5 -150,52 52 24 330 3; o wait 110
  o move $R -105 62; o move $P -105 46; o move $V -112 80; o move $L -112 26; o move $D -118 56; o move $X -118 42; o film drive 7 -132,52 50 22 60 3; o wait 200
  for k in "84 50" "84 34" "88 72"; do o foes unit_ork_deffdread_bigshoota_default -${k% *} ${k#* } 4; done; for k in "80 60" "80 42" "84 24"; do o foes unit_ork_choppaboy_choppa_default -${k% *} ${k#* } 4; done
  o film fight 8 -98,50 50 22 180 3; o wait 130
  for u in $P $V $L $R $D $X; do for h in $P $V $L $R $D $X; do o health $h 1; done; o foes unit_ork_deffdread_bigshoota_default -80 50 4; o film f-${u##*_csm_} 4 $u 18 8 140 3; o wait 70; done; o shot fight
  for u in $P $D; do o film die-${u##*_csm_} 5 $u 18 9 140 2; o wait 15; o fell $u; o wait 110; done ;;
close)
  MAP=DesertWasteland_DeepDesert_mp_4P_01; DIFF='{"1": 0, "2": 0, "3": 0, "4": 0}'
  K='#3'; if [ -n "${GUNS:-}" ]; then K=; else
  # old beside new by day, then two other legions' colours ("colours" is read when a model appears: wait before the next one)
  o look -140 80; o spawn unit_csm_oldpredator -172 88; o spawn $P -160 88; o spawn unit_csm_oldvindicator -146 88; o spawn $V -134 88; o wait 60; o film pair-pv 4 -153,88 52 21 0 2; o wait 90
  o look -96 80; o spawn unit_csm_oldrhino -118 88; o spawn $R -106 88; o spawn unit_csm_oldlandraider -90 88; o spawn $L -74 88; o wait 60; o film pair-rl 4 -96,88 58 23 0 2; o wait 90
  o look -148 36; o spawn unit_csm_olddreadnought -164 30; o spawn $D -155 30; o spawn unit_csm_olddreadnoughtplasma -142 30; o spawn $X -133 30; o wait 60; o film pair-d 4 -148,30 34 14 0 3; o wait 90
  o look -155 64; o colours alphalegion; o wait 10; o spawn $P -176 60; o spawn $R -163 60; o wait 60; o colours worldeaters; o wait 10; o spawn $V -150 60; o spawn $L -136 60; o wait 60
  o film schemes 4 -156,60 52 24 0 2; o wait 90; fi
  # Vindicator and Rhino firing, each alone with its enemies, in the ally's base
  o look 62 112; o colours blacklegion; o wait 10; o spawn $V 72 102; o wait 60
  o foes unit_ork_deffdread_bigshoota_default 32 104 4; o foes unit_ork_deffdread_bigshoota_default 30 98 4; o film v-fires 7 72,102 20 8 200 2.5; o wait 140
  o spawn $R 72 126; o wait 60; o foes unit_ork_deffdread_bigshoota_default 48 124 4; o foes unit_ork_choppaboy_choppa_default 44 130 4; o film r-fires 7 $R$K 17 8 20 2.5; o wait 150
  # GUNS=1: three Land Raiders and two enemies between them, to see them fire and the limits read in ("aim check" lines: arc 50/15 or 15/50; oa2-close-guns2 had no target between the inner stop and 50 degrees)
  if [ -n "${GUNS:-}" ]; then o look -115 40; for k in "-112 26" "-112 50" "-136 38"; do o spawn $L $k; done; o wait 60
  for k in "-84 20" "-84 56"; do o foes unit_ork_deffdread_bigshoota_default $k 4; done; o film l-fires 7 -112,38 40 18 180 2.5; o wait 150; fi ;;
*) sed -n 2,12p "$0"; exit 2 ;;
esac
export PICTURE="1920x1080 medium" FOLLOW=0 MAXREAL=840 SHOT=60 SLOT=1 EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": $DIFF}"
C=(tools/box_away.sh csm "$OUT" LobbySlots=1:csm HumanPlayer=true Census=true MuzzleCheck=true "PlayerOrders=$O")
[ -z "${DRY:-}" ] || { DRY=1 "${C[@]}"; exit; }
n=0; while [ -z "${NOW:-}" ]; do
  S=$(tools/box_away.sh --status); if ! grep -q "^waiting.*(any)" <<<"$S" && grep -q ": free" <<<"$S"; then n=$((n+1)); else n=0; fi; [ $n -ge 2 ] && break; sleep 15
done
echo "$(date +%T) starting"; exec "${C[@]}"
