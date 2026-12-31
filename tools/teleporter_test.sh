#!/usr/bin/env bash
# A building whose squads come back by teleport (plugin/Teleporter.cs, units.json "teleporters"): a player's scripted orders, slot 1, one short run.
#   tools/teleporter_test.sh <pack repo with built out/> <out dir> [key=value ...]          StockRelay=true: the donor's Thunderhawk, to compare
# A squad goes in by the order of a right click and is set down 170 m away; then the reserve is filled and the same is done again; last a commander.
# Read: grep -aE "teleporter|player order" <out>/factions/factions.log; the time from "redeploy" to "arrive" is what a player waits. Pictures: <out>/factions/order_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,6p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2
ID=${ID:-cus} B=${B:-bdg_cus_redeployment_s1} G=${G:-unit_cus_intercessor_boltrifle_default} S=${S:-unit_cus_bladeguard_default} F=${F:-unit_cus_infiltrat_boltcarbine_default} H=${H:-unit_cus_shield_captain}
X=${X:--10} Y=${Y:-172} TX=${TX:-138} TY=${TY:-90}      # building beside the base; the place to go to: 170 m away, seen by a squad that stands there
N=300 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
o look $X $Y; o raise $B $X $Y; o spawn $G $((X + 14)) $((Y - 8)); o spawn $S $((X + 14)) $((Y + 8)); o spawn $F $TX $((TY + 8)); o wait 80; o shot 01_before; o list
o enter $G $B; o wait 40; o shot 02_goes_in; o wait 120; o select $B; o wait 20; o shot 03_inside
o look $TX $TY; o redeploy $G $TX $TY; o wait 24; o shot 04_marker; o arrive $G $TX $TY 9; o shot 05_there; o wait 12; o shot 06_there; o wait 30; o select $G; o wait 10; o shot 07_selected; o list
for i in 1 2 3 4 5 6 7 8; do o spawn $F $((X - 12)) $((Y - 16 + 4 * i)); done; o wait 40; o store $F*; o wait 20; o shot 08_reserve_full
o look $X $Y; o enter $S $B; o wait 170; o select $B; o wait 20; o shot 09_inside_reserve_full; o look $TX $TY; o redeploy $S $((TX + 4)) $((TY - 12)); o arrive $S $((TX + 4)) $((TY - 12)) 9; o shot 10_there; o wait 30; o shot 11_there; o list
o spawn $H $((X + 14)) $Y; o wait 40; o enter $H $B; o wait 170; o redeploy $H $((TX - 8)) $((TY - 4)); o arrive $H $((TX - 8)) $((TY - 4)) 9; o wait 10; o shot 12_commander; o wait 30; o list
export PACKS SLOT=1 FOLLOW=0 SHOT=60 PICTURE=${PICTURE:-1920x1080 medium} EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "mode": "lobby", "untilFinished": false, "difficulty": {"2": 0}}'
exec tools/box_away.sh $ID "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" Census=true "$@"
