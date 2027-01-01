#!/usr/bin/env bash
# Saved games with packs in them (plugin/Saves.cs): one unattended run through box_away.sh, slot 1 with a scripted player.
#
#   tools/save_test.sh <match> <out dir> [key=value...]
#       <match> dke: Dark Eldar (Ork rules) in slot 1, computer players tau 2 (Mechanicus) and sob 3 (Space Marines), on OrkTest
#               gua: Imperial Guard (Mechanicus) in slot 1, computer players dke 2 (Ork) and eld 3 (Space Marines), on AdmTest
#               sob: Sisters (Space Marines) in slot 1 against a computer player tyr 2 (Ork), two-player map
#               tyr: Tyranids (Ork) in slot 1, on OrkTest; zoomed in before the save, after the load and at the end, for models with a denser mesh (plugin/Levels.cs)
#       Plays 2.5 min, says what every slot has and what slot 1 may do, saves, loads, says it again, and plays on for 3.5 min.
#       The save is in <out>/factions/<match>.bytes.   SavedPacks=false: the plugin as it was before 2026-12-30
#   LOAD="a.bytes b.bytes ..." tools/save_test.sh load <out dir> [key=value...]
#       A fresh start of the game: the first save is loaded from the main menu (picture of the list: factions/saves_<n>.png, one per row), the others out of
#       the battle before them, each with 2.5 min of play. LIST=1: all in the list, only the first is loaded. RESTART=1 (matches too): then "restart" as in the game's menu.
#   env: AFTER  ticks played after a load (default 3400, with LOAD 2400)    PACKS_FROM  folder of the pack repos (default: beside this one)
# Read: tools/save_compare.py <out dir>
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,18p' "$0"; exit 2; }
M=$1 OUT=$(realpath -m "$2"); shift 2
FROM=$(realpath "${PACKS_FROM:-$PWD/..}")
declare -A REPO=([dke]=dow4-dark-eldar [tau]=dow4-tau [sob]=dow4-sisters [gua]=dow4-guard [eld]=dow4-eldar [tyr]=dow4-tyranids)
N=100 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
long() { local n=$1; while [ $n -gt 0 ]; do o wait $((n > 700 ? 700 : n)); n=$((n - 700)); done; }      # an order is given up after 800 ticks
packs() { local r=; for p in "$@"; do r="$r${r:+ }$(realpath "$FROM/${REPO[$p]}")"; done; PACKS=$r; }
again() { [ "${RESTART:-0}" != 1 ] || { o restart x; o wait 300; o slots x; o heroes x; o shot restart; long 2400; o slots x; }; }
state() { o slots x; o list x; o conditions "$U"; o heroes x; o stratagems 1; }      # everything a load could lose
near() { [ "$M" != tyr ] || { o look $X $Y; o levels size; o zoom 0.3; o wait 60; o levels size; o shot "$1_near"; o zoom home; o wait 30; o levels size; }; }
pictures() { near "$1"; o look $X $Y; o wait 24; o select "$B"; o wait 24; o shot "$1_building"; o select "$U"; o wait 24; o shot "$1_unit"; o select none; }
DIFF='"1": 0, "2": 4, "3": 4, "4": 1, "5": 1, "6": 1'
case "$M" in
  dke) packs dke tau sob; MAP=HiveCity_Manufactorum_Custom_OrkTest_6P LOBBY=1:dke,2:tau,3:sob X=104 Y=-290 PX=166 PY=-330
       U=unit_dke_shootaboy_shoota_default G=upg_dke_shootaboy_bigshoota B=bdg_dke_production1_s1 A="abi_dke_combat_drugs self" AU=unit_dke_choppaboy_choppa_default AG=upg_dke_combat_drugs ;;
  gua) packs gua dke eld; MAP=HiveCity_Manufactorum_Custom_AdmTest_6P LOBBY=1:gua,2:dke,3:eld X=104 Y=-290 PX=166 PY=-330
       U=unit_gua_skivanguard_radium_default G= B=bdg_gua_production1_s1 A= AU= AG= ;;
  sob) packs sob tyr; MAP=HiveCity_HighStratum_mp_2p_01 LOBBY=1:sob,2:tyr X=45 Y=165 PX=60 PY=180 DIFF='"1": 0, "2": 3'
       U=unit_sob_intercessor_boltrifle_default G=upg_sob_intercessorsgt_pwrflame B=bdg_sob_production1_s1 A="abi_sob_steadfast_faith self" AU=$U AG= ;;
  tyr) packs tyr; export OVERRIDE=1; MAP=HiveCity_Manufactorum_Custom_OrkTest_6P LOBBY=1:tyr X=104 Y=-290 PX=166 PY=-330
       U=unit_tyr_hormagaunt G= B=bdg_tyr_production1_s1 A="abi_tyr_leaping_assault 116 -290" AU=$U AG=upg_tyr_leaping_assault ;;
  load) [ -n "${LOAD:-}" ] || { echo "LOAD: which saves?" >&2; exit 2; } ;;
  *) echo "no match '$M'" >&2; exit 2 ;;
esac
export PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SHOT=60 MAXREAL=${MAXREAL:-900} SECS=${SECS:-1500}
if [ "$M" = load ]; then
  packs dke tau sob gua eld tyr
  # copies of the packs' tables with the saves beside them; the art stays where it is
  T=$(mktemp -d "${TMPDIR:-/tmp}/save_test.XXXXXX"); trap 'rm -rf "$T"' EXIT; NEW=
  for p in $PACKS; do d=$T/$(basename "$p"); mkdir -p "$d"; cp -rL "$p/pack" "$d/pack"; ln -s "$p/out" "$d/out"; NEW="$NEW${NEW:+ }$d"; done
  first=${NEW%% *}; n=0; names=()
  for f in $LOAD; do n=$((n + 1)); s=save; [ $n = 1 ] || s=save$n; cp "$f" "$first/pack/$s.bytes"; names+=("$s"); echo "$s = $f"; done
  export PACKS=$NEW N=1
  [ "${LIST:-0}" != 1 ] || names=(save)
  for s in "${names[@]}"; do
    [ "$s" = save ] || { o load "$s"; o wait 30; }
    o wait 60; o slots x; o heroes x; o shot "${s}_start"; o grant 3000 1500 20 10; long "${AFTER:-2400}"; o slots x; o shot "${s}_end"
  done
  again
  export EXTRA='{"scenario": "", "untilFinished": false}'
  tools/box_away.sh dke "$OUT" LobbySlots= HumanPlayer=true LoadSave=true DonorWatch=true StratagemLog=true "PlayerOrders=$ORDERS" "$@"; exit
fi
o look $X $Y; o grant 6000 3000 20 10; o raise "$B" $PX $PY; o wait 40
o spawn "$U" $X $Y; [ -z "$AU" ] || [ "$AU" = "$U" ] || o spawn "$AU" $((X + 8)) $Y
long 2200; o produce "$U"; o wait 40; pictures 1_before; o produce "$U"; o wait 20; state
o save x; o wait 80; o keep "$M"; o load x; o wait 40; state; o wait 500; pictures 2_after
o wait 40; o grant 3000 1500 20 10; o produce "$U"
[ -z "$G" ] || o upgrade "$U" "$G"
[ -z "$AG" ] || { o veteran "$AU"; o wait 60; o upgrade "$AU" "$AG"; o wait 400; }
[ -z "$A" ] || o ability "$AU" $A
o tips panel; long "${AFTER:-3400}"; o slots x; o heroes x; pictures 3_end
again
export PACKS EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {$DIFF}}" SLOT=1
tools/box_away.sh "$M" "$OUT" "LobbySlots=$LOBBY" HumanPlayer=true DonorWatch=true StratagemLog=true "PlayerOrders=$ORDERS" "$@"
