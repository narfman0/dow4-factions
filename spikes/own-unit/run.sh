#!/usr/bin/env bash
# The unit written by hand (kabalite.json) in a match: bought, moved, fights, falls. docs/native-faction.md "One unit from a file".
#   spikes/own-unit/run.sh <out dir> [key=value ...]     OWN=0 = the copy of the donor's squad as the pack has it today, the same orders
# Slot 1 obeys orders.txt, slot 4 is the computer player with the same pack and the same unit.
#   DRIFT=1 = the donor's squad, its model, weapons, veterancy and price are changed first, the way a balance mod does it
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$H/../.." && pwd)
OUT=$1; shift
[ "${OWN:-1}" = 0 ] || set -- OwnUnit=kabalite "$@"
[ "${DRIFT:-0}" = 0 ] || set -- DonorDrift=true DonorDriftAlso=unit_ork_shootaboy_shoota_default "$@"
ORDERS=$(tr '\n' '|' < "$H/orders.txt"); ORDERS=${ORDERS%|}
DIRECT=1 PICTURE=${PICTURE:-"1920x1080 low"} ALLIES=${ALLIES:-0} ENEMIES=${ENEMIES:-4} FOLLOW=0 "$ROOT/tools/box_away.sh" dke "$OUT" \
  LobbySlots=1:dke,4:dke HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" "DataDetail=unit_dke_shootaboy_shoota_default,md_dke_own,wpn_dke_own,vet_dke_own,md_dke_shootaboy_shoota_default,wpn_dke_shootaboy_shoota_default" "$@"
[ "${OWN:-1}" = 0 ] || grep -aq "own data: unit_dke_shootaboy_shoota_default made from" "$OUT/factions/factions.log" || { echo "VOID: played without the unit"; exit 1; }
