#!/usr/bin/env bash
# Weapon upgrades that put another model into a squad (plugin/Wargear.cs), bought by a player's order. One unattended run through
# box_away.sh, slot 1 is human.
#   tools/wargear_test.sh <pack id> <out dir> <unit id>:<upgrade>[,<upgrade>...] ... [key=value...]
# Each squad is spawned, reaches veterancy level 1 (some leaders' weapons may need it) and gets its upgrades one after the other;
# "ability=<id>" in the list uses that ability on the nearest enemy instead. At the end enemies come and the squads fight.
# Read: grep -aE "player order|conditions|members|  member|wargear|picture" <out>/factions/factions.log; <out>/factions/orders.tsv.
# "NO PACK MODEL" in a member line = the game's own model is seen. Pictures: <out>/factions/squad_*.png (close), fight_*.png (the model
# that was put in), order_*.png (the screen).
# Then: tools/pack_check.py <pack repo> --wargear <out>/factions/wargear_<id>.tsv
# The old behaviour, everything greyed out: add StockWargear=true.
# env PACKS: the pack repo to test; box_away.sh's other settings.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,14p' "$0"; exit 2; }
ID=$1 OUT=$2; shift 2
PACKS=${PACKS:-$(for d in ../dow4-*/pack/pack.json; do grep -q "\"id\": *\"$ID\"" "$d" && [ -d "$(dirname "$d")/../.git" ] && realpath "$(dirname "$d")/.." && break; done)}
export PACKS
if grep -q '"donor": *"SpaceMarine"' "$PACKS/pack/pack.json"; then   # a Space Marine pack can only sit on slot 1 of a map where slot 1 is theirs
  MAP=HiveCity_HighStratum_mp_2p_01; X=45; Y=165; DY=-14 FOE=2; export SLOT=1
else MAP=HiveCity_Manufactorum_Custom_OrkTest_6P; X=104; Y=-291; DY=-14 FOE=4; fi
N=500 ORDERS= UNITS= AT= I=0
WAITS=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || WAITS=$((WAITS + $2)); }
o grant 7000 3000
while [ $# -gt 0 ] && [[ $1 != *=* || $1 == *:* ]]; do
  u=${1%%:*}; y=$((Y + I * DY)); I=$((I + 1)); s=${u#unit_"$ID"_}; k=0
  UNITS="$UNITS${UNITS:+,}$u"; AT="$AT${AT:+|}$X;$y"
  o look $X $y; o wait 60; o unit "$u"; o veteran "$u"; o wait 30; o conditions "$u"; o members "$u" "squad_${s}_0"; o select "$u"; o wait 40; o shot "${s}_0"
  for g in $(tr , ' ' <<< "${1#*:}"); do
    k=$((k + 1))
    case "$g" in
      ability=*) o foes unit_ork_shootaboy_shoota_default $((X - 22)) $y $FOE; o wait 60; o ability "$u" "${g#ability=}" enemy; o wait 60 ;;
      *) o upgrade "$u" "$g"; o wait 330 ;;       # the work takes 15 s, 240 ticks
    esac
    o members "$u" "squad_${s}_$k"; o select "$u"; o wait 40; o shot "${s}_$k"
  done
  shift
done
# the fight: enemies walk into the first squad, close pictures of the models that were put in ("_wg_" in their id)
u=${UNITS%%,*}
o look $X $Y; for x in 14 20 26; do o foes unit_ork_choppaboy_choppa_default $((X - x)) $((Y - 4)) $FOE; done; o wait 16
for i in $(seq 8); do for v in $(tr , ' ' <<< "$UNITS"); do o members "$v" "fight_${v#unit_"$ID"_}_$i" _wg_; done; o shot "fight_$i"; o wait 12; done
o members "$u" fight_all; o wait 100
PICTURE="1920x1080 medium" SPEED=${SPEED:-2} FOLLOW=0 SECS=${SECS:-$(((N + WAITS) / 16 + 45))} MAXREAL=${MAXREAL:-900} SHOT=60 \
  EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {\"2\": 0}}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" SpawnAt=20 "SpawnUnits=$UNITS" "UnitPositions=$AT" "$@"
