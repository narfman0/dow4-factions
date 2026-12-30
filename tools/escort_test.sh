#!/usr/bin/env bash
# A commander who is a vehicle with an escort (units.json "spacing", plugin/Escort.cs): does the escort stand beside him,
# and does he still get through narrow places? A player's scripted orders for slot 1, one unattended run through box_away.sh.
#   tools/escort_test.sh <pack repo with built out/> <out dir> [key=value...]
#   WHAT=stops: short walks in all directions, 4 s of rest after each, alone and then in a squad he has joined
#   WHAT=joins: six commanders each join a squad 30 m away, from six sides (three put into it at once, three by his own ability, which makes
#     the squad join him), then six short walks; compare with StockEscort=true. Read it with tools/escort_rests.py <out>/factions/factions.log
#   WHAT=dies: only the end: the escort of two is shot beside him, then he falls
#   WHAT=gaps: only the narrow places, for a comparison with a copy of the pack without "spacing"
# He stands, walks, goes through seven gaps about 6 m wide, buys each weapon and the larger escort,
# a second one joins a squad, then he fights until the escort and he himself are down.
# Read: grep -aE "spacing|track|player order|member" <out>/factions/factions.log. Pictures: <out>/factions/*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,13p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
export PACKS=$REPO
C=unit_tau_commander S=unit_tau_skivanguard_radium_default F=unit_ork_shootaboy_shoota_default
X=104 Y=-300
N=100 ORDERS= W=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
go() { o move $C "$1" "$2"; o arrive $C "$1" "$2" "${3:-5}"; W=$((W + 160)); }
if [ "${WHAT:-all}" = joins ]; then
  S0=(74,-300 125,-248 126,-246 187,-307 145,-328 100,-316) C0=(104,-300 140,-274 98,-255 159,-291 172,-321 74,-292)
  o look 104 -300
  for i in 0 1 2 3 4 5; do o spawn $S ${S0[i]/,/ }; o wait 8; o spawn $C ${C0[i]/,/ }; o wait 8; done
  o wait 64; o track "$C*" 900
  for i in 0 1 2; do o attach $C#$((i + 1)) $S#$((i + 2)); done     # squad #1 is the one the battle starts with
  for i in 3 4 5; do o ability $C#$((i + 1)) abi_tau_skimarshaluniq_attach_character $S#$((i + 2)); done
  o wait 320; o list
  shots() { for i in 0 1 2 3 4 5; do o lookat $C#$((i + 1)); o wait 24; o members $C#$((i + 1)) $1_$((i + 1)); o shot $1_$((i + 1)); o wait 4; done; }
  shots 20_joined
  k=0; for d in "7 0" "0 7" "-7 -7" "9 3" "-9 5" "0 -8"; do
    for i in 0 1 2 3 4 5; do x=${S0[i]%,*} y=${S0[i]#*,}; S0[i]=$((x + ${d% *})),$((y + ${d#* })); [ $i -lt 3 ] && o move $S#$((i + 2)) ${S0[i]/,/ } || o move $C#$((i + 1)) ${S0[i]/,/ }; done; o wait 170
    k=$((k + 1)); [ $k = 3 ] && shots 21_walked; done
  shots 22_end
else
o look $X $Y; o spawn $C $X $Y; o wait 60; o track $C 900; o grant 3000 2000; go $X $Y; o wait 64
fi
if [ "${WHAT:-all}" = all ]; then
  o members $C 01_stands; o select $C; o wait 10; o shot 01_stands
  o move $C $((X - 6)) $((Y + 45)); o look $((X - 3)) $((Y + 22)); o wait 40; o members $C 02_walks; o wait 24; o members $C 02_walks_b; o arrive $C $((X - 6)) $((Y + 45)) 5
fi
if [ "${WHAT:-all}" = stops ]; then
  hops() { for d in "8 0" "0 8" "-8 0" "0 -8" "6 6" "-12 0" "6 -6" "0 12" "-5 0" "5 -12" "4 0" "0 4" "-4 -4" "15 5" "-15 -5"; do
    set -- $1 $d; X=$((X + $2)) Y=$((Y + $3)); o move $1 $X $Y; o wait 110; done; }
  hops $C; o members $C 10_after_stops
  o spawn $S $((X + 8)) $Y; o wait 40; o attach $C $S#2; o wait 160; o members $C 11_joined; o list
  hops $S#2; o members $C 12_joined_after_stops
fi
if [ "${WHAT:-all}" = dies ]; then
  o move $C $((X + 12)) $Y; o wait 120; o look $((X + 12)) $Y; o members $C 13_before
  o hurt $C 0.3; for i in 1 2 3; do o wait 14; o photo 13_dies_$i fire_warrior_carbine; o shot 13_dies_$i; done; o wait 100
  o fell $C; o wait 30; o photo 13_he_falls commander
fi
if [ "${WHAT:-all}" = all ] || [ "$WHAT" = gaps ]; then
go 140 -276; go 125 -244; go 159 -291; go 172 -321; go 160 -318; go 190 -310; go 193 -337; go 161 -334; go 170 -329; go 179 -323; go 191 -291
go -17 -237; go -49 -221; go -47 -228; go -59 -260
go $X $Y
fi
if [ "${WHAT:-all}" = all ]; then
  o look $X $Y; o wait 64; o members $C 03_back
  for w in plasmacaliver arcrifle tasergoad default; do o upgrade $C upg_tau_skimarshaluniq_weapon_$w; o wait 330; o members $C 04_$w; done
  o spawn $S $((X - 30)) $Y; o spawn $C $((X - 30)) $((Y + 8)); o wait 60; o attach $C#2 $S#2; o look $((X - 30)) $Y; o wait 160; o members $C#2 05_joined
  o look $X $Y; o veteran $C; o veteran $C; o veteran $C; o upgrade $C upg_tau_skimarshaluniq_modelincrease; o wait 420; o members $C 06_four
  for i in 1 2 3; do o foes $F $((X + 26)) $((Y - 12 + 6 * i)) 4; done
  o attackmove $C $((X + 14)) $Y; o look $((X + 8)) $Y
  for i in 1 2 3 4; do o wait 48; o members $C 07_fights_$i; o shot 07_fights_$i; done
  o list; o hurt $C 0.45; for i in 1 2 3 4 5 6; do o wait 24; o photo 08_escort_$i fire_warrior_carbine; o members $C; done
  o ability $C abi_tau_skimarshaluniq_hero_reinforcement self; o wait 200; o members $C 08_reinforced
  o fell $C; o wait 8; o photo 09_falls commander; o wait 30; o photo 09_down commander; o shot 09_down
fi
PICTURE="1920x1080 medium" SPEED=${SPEED:-5} FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 90))} MAXREAL=${MAXREAL:-900} SHOT=120 SLOT=1 \
  EXTRA='{"scenario": "HiveCity_Manufactorum_Custom_AdmTest_6P", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0}}' \
  exec tools/box_away.sh tau "$OUT" HumanPlayer=true "PlayerOrders=$ORDERS" "$@"
