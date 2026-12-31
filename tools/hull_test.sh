#!/usr/bin/env bash
# A transport that units.json "extra" and "offers" put on sale (Rhino, Devilfish), the way a player gets it, in one unattended run through box_away.sh:
# its building raised, build menu and tooltips, bought (money before and after), its panel, then filmed driving and fighting (and each ability by order);
# last it is filled to the last place, turns one squad away, drives off, lets everybody out, is filled again and shot to pieces.
#   tools/hull_test.sh <pack repo with built out/> <out dir> <unit without unit_<id>_> <model> [ability>target ...]     DRY=1 prints the call
#   tools/hull_test.sh ../dow4-chaos ~/x/rhino-csm rhino rhino "smoke_launchers>self"        FILM=0: pictures only, no film frames
#   SAVE=1: with both squads inside the game is saved and loaded, all that follows is played in the loaded game, and another one is bought there (FILM=0 with it)
# For packs on Space Marine and on Mechanicus rules (their squads and building ids stand below).
# Read: grep -aE "price read back|PAID|can be bought|transport|unit film|player order" <out>/factions/factions.log; pictures <out>/factions/order_*.png; film: tools/sale_film.py <out>
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 4 ] || { sed -n '2,10p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2 S=$3 M=$4; shift 4; export PACKS
ID=$(/usr/bin/python3 tools/transport_orders.py id "$PACKS") U=unit_${ID}_$S
MAP=HiveCity_HighStratum_mp_2p_01 SPOT=${SPOT:-"-31.75 228.8"} X=-10 Y=190
if grep -q '"donor": *"AdeptusMechanicus"' "$PACKS/pack/pack.json"; then AT=${AT:-production1_s1} SQ=(skivanguard_radium_default skiranger_galvrifle_default sicarian_blades_default)
else AT=${AT:-production2_s1} SQ=(intercessor_boltrifle_default asintercessor_chainswd_default bladeguard_default); fi
B=bdg_${ID}_$AT N=100 ORDERS="20 list x|60 grant 4000 600"
o() { ORDERS="$ORDERS|$N $*"; N=$((N + 1)); }
a() { echo "unit_${ID}_${SQ[$1]}"; }
o look "$SPOT"; o raise "$B" "$SPOT"; o wait 120; o select "$B"; o wait 40; o shot menu; o tips menu ProductionOptionsGrid; o unit "$U"; o slots x
o produce "$U"; o wait 40; o slots x; o shot queue; o wait 340; o select "$U"; o wait 40; o lookat "$U"; o wait 10; o shot panel; o tips panel Upgrade; o members "$U"; o conditions "$U"; o move "$U" $X $Y
KEYS=(); F="$U=$M"; for x in "$@"; do F="$F|$U=$M=abi_${ID}_$x"; done
if [ "${FILM:-1}" = 1 ]; then KEYS=(SpawnAt=${FILMAT:-75} "SpawnUnits=$(a 2)" "SpawnPos=$X;$Y" "UnitPositions=$((X - 45));$((Y + 30))" "UnitFilm=$F" "UnitFilmFoes=${FOES:-unit_ork_shootaboy_shoota_default,unit_ork_shootaboy_shoota_default}"); N=${LATER:-3000}; else o wait 160; fi
o look $((X - 10)) $Y; o move "$U" $X $Y; for i in 0 1 2; do o spawn "$(a $i)" $((X - 28)) $((Y - 13 + 13 * i)); done; o wait 220
o select "$U"; o wait 24; o shot 20_empty; for i in 0 1 2; do o board "$(a $i)" "$U"; o wait 170; done      # the third finds no room
o select "$U"; o wait 24; o shot 21_full; o tips unload Upgrade; o list
o move "$U" $((X + 26)) $((Y - 8)); o wait 24; o lookat "$U"; o shot 22_drives; o wait 100; o lookat "$U"; o wait 10; o shot 23_there
if [ "${SAVE:-0}" = 1 ]; then o list; o reserve 1; o save x; o wait 80; o keep hull; o load x; o wait 500; o slots x; o list; o reserve 1; o look $((X + 26)) $((Y - 8)); o select "$U"; o wait 30; o shot 23b_loaded; o tips loaded Upgrade; o unit "$U"
  o board "$(a 2)" "$U"; o wait 170; o list; o move "$U" $X $Y; o wait 160; o lookat "$U"; o wait 10; o shot 23c_drives_after_loading; fi      # still full after loading
o ability "$U" "abi_${ID}_unload" self; o wait 60; o select "$U"; o wait 24; o shot 24_out; o list
o board "$(a 0)" "$U"; o board "$(a 1)" "$U"; o wait 220; o list; o fell "$U"; o wait 60; o select "$(a 0)"; o wait 24; o shot 25_thrown_out; o list
[ "${SAVE:-0}" != 1 ] || { o wait 500; o slots x; o produce "$U"; o wait 40; o slots x; o wait 380; o select "$U"; o wait 30; o shot 26_bought_after_loading; o list; }
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SECS=${SECS:-1500} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 \
  EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {\"2\": 0}}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true "PlayerOrders=$ORDERS" SpawnSlot=1 EnemySlot=2 "${KEYS[@]}"
