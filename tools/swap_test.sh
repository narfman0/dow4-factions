#!/usr/bin/env bash
# Upgrades that replace a vehicle or a whole unit: does the old one lie dead beside the new one? One unattended run through box_away.sh,
# slot 1 is human (plugin/Wargear.cs OnRemove, docs/weapon-upgrades.md).
#   tools/swap_test.sh <pack repo with built out/> <out dir> <unit id>:<upgrade>[,<upgrade>...] ... [key=value...]
# Which units have such upgrades: tools/swap_upgrades.py <pack repo>. Each is spawned, buys them one after the other, then is killed.
# Pictures in <out>/factions: <nr>_<unit>_0 before, _1 half a second after the first upgrade, _1b 3 s later, order_* the whole screen, _dead.
# Then: tools/swap_upgrades.py --log <out>/factions/factions.log     The old fault, for comparison: add SwapBodies=true.
# env JOIN=<squad id>: the first unit, a commander, joins such a squad before his upgrades
#     PANEL=1: the unit is selected for the pictures of the whole screen, so that they show its name, card and what it can buy
#     OLD=1: for a build older than this script (no order "swapped"): waits the upgrade's time instead. Before dbdda07 the order "upgrade"
#     cannot change a commander's weapon: PlayerOrders.cs of such a build needs its line with ReplaceUpgrade
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,13p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
export PACKS=$REPO SLOT=1
ID=$(/usr/bin/python3 -c 'import json,re,sys; print(json.loads(re.sub(r"^\s*//.*$","",open(sys.argv[1]).read(),flags=re.M))["id"])' "$REPO/pack/pack.json")
# the pack sits on slot 1, so the map has to be one where slot 1 is its donor's
case "$(grep -o '"donor": *"[A-Za-z]*"' "$REPO/pack/pack.json")" in
  *SpaceMarine*) MAP=HiveCity_HighStratum_mp_2p_01 X=45 Y=165 ;;
  *Ork*) MAP=HiveCity_Manufactorum_Custom_OrkTest_6P X=104 Y=-291 ;;
  *) MAP=HiveCity_Manufactorum_Custom_AdmTest_6P X=104 Y=-300 ;;
esac
N=500 W=0 I=0 ORDERS= UNITS= AT=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
pic() { if [ "${OLD:-0}" = 0 ]; then o members "$1" "$2"; elif [ -n "$3" ]; then o photo "$2" "$3"; fi; }   # older "members" knew no vehicles
while [ $# -gt 0 ] && [[ $1 == unit_*:* ]]; do
  u=${1%%:*}; y=$((Y - I * 16)); I=$((I + 1)); n=${I}_${u#unit_"$ID"_}; k=0
  UNITS="$UNITS${UNITS:+,}$u"; AT="$AT${AT:+|}$X;$y"
  o look $X $y; o grant 1500 800; o wait 60
  if [ $I = 1 ] && [ -n "${JOIN:-}" ]; then o spawn "$JOIN" $((X + 8)) $y; o wait 30; o attach "$u" "$JOIN"; o wait 120; fi
  pic "$u" "${n}_0" ""
  [ -z "${PANEL:-}" ] || { o select "$u"; o wait 20; o shot "${n}_0"; }
  for g in $(tr , ' ' <<< "${1#*:}"); do
    k=$((k + 1)); b=$(tools/swap_upgrades.py --becomes "$REPO" "$u" "$g"); read -r kind then secs model <<< "$b"
    o upgrade "$u" "$g"; W=$((W + secs * 16))
    if [ "${OLD:-0}" = 0 ]; then o swapped "$then"; elif [ "$kind" = unit ]; then o members "$then"; else o wait $((secs * 16 + 8)); fi
    u=$then
    [ -z "${PANEL:-}" ] || o select "$u"
    o wait 8; pic "$u" "${n}_$k" "$model"; o wait 40; pic "$u" "${n}_${k}b" "$model"; o shot "${n}_$k"; o wait 8
  done
  o fell "$u"; o wait 24; o photo "${n}_dead" "$model"; o shot "${n}_dead"; o wait 30
  shift
done
PICTURE="1920x1080 medium" SPEED=${SPEED:-5} FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 60))} MAXREAL=${MAXREAL:-900} SHOT=120 \
  EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {\"1\": 0, \"2\": 0, \"3\": 0, \"4\": 0, \"5\": 0, \"6\": 0}}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true "PlayerOrders=$ORDERS" SpawnAt=20 "SpawnUnits=$UNITS" "UnitPositions=$AT" "$@"
