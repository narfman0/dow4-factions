#!/usr/bin/env bash
# Stratagems of a pack in a player's hands (plugin/Stratagems.cs): slot 1 with a scripted player uses them, one by the mouse, the others by
# the call the game makes when their target is clicked. One unattended run through box_away.sh.
#   tools/stratagem_test.sh <pack id> <out dir> [key=value...]
#   env: PACKS (the pack, default ../dow4-<name> as boxmatch.sh finds it)   PICK, USE: which ones (see below)   BAR: donor stratagems put into
#        the bar in place of the commander's three   SAVE=1: a quick save and load after the first ones, then the rest
#   StratagemIds=false: the plugin as it was before 2026-12-30 (chosen, placed, nothing happens)
# Read: grep -aE "stratagem|pick |player order" <out>/factions/factions.log    Pictures: <out>/factions/{pick,order}_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,10p' "$0"; exit 2; }
ID=$1 OUT=$(realpath -m "$2"); shift 2
N=100 ORDERS= W=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
# X Y: beside slot 1's base; FX FY: open ground away from every turret; FOE: slot of the enemies
P=${P:-strat_$ID}   # P=strat_adm SLOT=2 SQUAD=unit_adm_... : the player has the stock faction, the pack sits in slot 2
case "$ID" in
  gua|tau) MAP=${MAP:-HiveCity_Manufactorum_Custom_AdmTest_6P} X=${X:-104} Y=-290 FX=-32 FY=-198 FOE=4; S=skivanguard_radium_default; PICK=${PICK-buff_shroud attack_radbombard}; USE=${USE-knight_castellan} ;;
  tyr|dke|dae) MAP=${MAP:-HiveCity_Manufactorum_Custom_OrkTest_6P} X=104 Y=-290 FX=-32 FY=-198 FOE=4; S=choppaboy_choppa_default; PICK=${PICK-attack_bombsquig buff_bannerovercharge}; USE=${USE-attack_rokdrop} ;;
  *) MAP=${MAP:-HiveCity_HighStratum_mp_2p_01} X=45 Y=165 FX=0 FY=190 FOE=2; S=intercessor_boltrifle_default; PICK=${PICK-attack_orbitalbeam}; USE=${USE-buff_veterancy} ;;
esac
SQUAD=${SQUAD:-$([ "$ID" = tyr ] && echo unit_tyr_hormagaunt || echo "unit_${ID}_$S")}
foes() { local u i=0; for u in choppaboy_choppa shootaboy_shoota choppaboy_choppa shootaboy_shoota; do o foes unit_ork_${u}_default $((FX - 6 + 4 * i)) $((FY - 3 + 6 * (i % 2))) $FOE; i=$((i + 1)); done; }
o look $X $Y; o stratagems
# the big walker wants a network of strength 9: relays carry it, the other buildings in it give the strength
if [ -n "${NETWORK=$(case "$P" in strat_gua|strat_tau) echo 1 ;; esac)}" ]; then
  for at in "100 -345" "140 -330" "150 -345" "150 -312" "140 -296"; do o raise bdg_${ID}_pylon_s1 $at; done
  for at in "166 -330" "166 -306" "162 -284" "186 -330" "186 -306" "184 -284" "150 -264" "130 -262" "130 -244" "150 -246" "170 -262"; do o raise bdg_${ID}_production1_s1 $at; done
fi
o spawn $SQUAD $X $Y; o spawn $SQUAD $((X + 8)) $Y; o wait 80
use() {   # attacks on enemies in the open, everything else beside the base
  local s=$1 how=$2 x=$X y=$Y
  o grant 1000 1000 70 60
  case $s in attack_*) x=$FX y=$FY; [ $how = pick ] && o spawn $SQUAD $((x + 24)) $((y - 8)); foes; o wait 12 ;; *fortification) x=$((X - 20)) y=$((Y + 22)) ;; knight_*) x=88 y=-292 ;;   # room for it on the AdmTest map; X=126 keeps the squads out of the way
    esac
  o stratagems
  if [ $how = pick ]; then o pick ${P}_$s $x $y $s; else o look $x $y; o wait 8; o stratagem ${P}_$s $x $y; fi
  o wait 40; o buffs $SQUAD*; o shot ${s}_3s; o wait 60; o buffs $SQUAD*; o shot ${s}_6s; o wait 100; o shot ${s}_12s; o wait 420
}
for s in $PICK; do use $s pick; done
if [ "${SAVE:-0}" = 1 ]; then o stratagems; o save; o wait 160; o load; o wait 200; o stratagems; o list; fi
for s in $USE; do use $s order; done
o stratagems; o wait 40
export SLOT=${SLOT:-1} FOLLOW=0 SHOT=60 PICTURE="${PICTURE:-1920x1080 medium}" SECS=${SECS:-$(((N + W) / 16 + 60))} MAXREAL=${MAXREAL:-900}
export EXTRA=${EXTRA:-"{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {\"1\": 0, \"2\": 0, \"3\": 0, \"4\": 0, \"5\": 0, \"6\": 0}}"}
exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true StratagemLog=true "PlayerOrders=$ORDERS" SpawnSlot=1 ${BAR:+"Stratagems=$BAR"} "$@"
