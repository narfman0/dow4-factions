#!/usr/bin/env bash
# Avatars 3 (docs/avatars-plan.md, step 4): the Rotting Belfry on the player's own slot, in a copy of the Death Guard pack (avatar_pack.py --belfry).
# One unattended run through box_away.sh each.
#   tools/altar_test.sh <pack repo with built out/> <out dir> [key=value...]      any pack on the Space Marine rules with one altar in units.json
#   WHAT=all    (default) the build menu's conditions; two orders in one tick; what a refused order costs (nothing); the site; squads go in (order, right click, with a commander, wounded, drones
#               that may not); the queue's cancel button; full, the bell, he comes, the belfry is used up; no second one while he lives; after his fall
#               another one is built, fed (a squad with losses under a commander, one set down close by, one that is sent away first) and destroyed
#   WHAT=near   squads set down close to the belfry, on several sides: one order each has to be enough
#   WHAT=bell   the belfry is destroyed while the bell tolls
#   WHAT=save   saved and loaded with the meter half full, then filled
#   WHAT=load   SAVE=<out dir of WHAT=save>/factions/altar.bytes: a fresh start of the game, loaded from the main menu, then filled
#   WHAT=both   the pack as players get it, a person (slot 1) and a Very Hard computer player (slot 3, money and the upgraded Daemon Pit as a gift) in one match:
#               a belfry destroyed half built, one built and filled, his panel, his way through the two narrowest passages of the map; the computer player's own belfry
#   WHAT=model  a new model of the building in one match, as players get the pack: a site destroyed half built, a second one filled to two thirds, saved, loaded, filled up, the bell, he comes;
#               beside it a Very Hard computer player (slot 3, gifts as above) with a building of its own, looked at as a site, while it fills and after loading
#   WHAT=enemy  a computer player's slot (2, also Death Guard) has one: what the player sees of it
# Read: grep -aE "altar|player order|slots at .*: 1 |PAID|site at|unit at" <out>/factions/factions.log; <out>/factions/orders.tsv; pictures <out>/factions/order_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,19p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
read -r ID A T C < <(/usr/bin/python3 - "$REPO/pack" <<'PY'
import json, re, sys
load = lambda f: json.loads(re.sub(r'^\s*//.*$', '', open(f'{sys.argv[1]}/{f}.json', encoding='utf-8').read(), flags=re.M))
altar, a = next(iter(load('units')['altars'].items()))
print(load('pack')['id'], a['unit'], altar, altar.replace('bdg_', 'con_', 1))
PY
)
COPY=${ALTAR_COPY:-$HOME/.cache/dow4-build/altar-pack-$(basename "$OUT")/dow4-$ID}
/usr/bin/python3 tools/avatar_pack.py --belfry "$REPO" "$COPY"
export PACKS=$COPY
P3=bdg_${ID}_production3
POX=unit_${ID}_infiltrat_boltcarbine_default PM=unit_${ID}_intercessor_boltrifle_default BL=unit_${ID}_terminator_stormbolter_default DRONE=unit_${ID}_outrider_standard_default LORD=unit_${ID}_lord
X=63.2 Y=228.2      # a building place beside the headquarters; the Daemon Pit stands on the one at its other side
N=100 W=0 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }   # one after the other
long() { local n=$1; while [ "$n" -gt 0 ]; do o wait $((n > 700 ? 700 : n)); n=$((n - 700)); done; }     # an order is given up after 800 ticks
pit() { o grant 9000 1500; o raise ${P3}_s1 -31.8 227.2; o wait 60; o site $C; o upgrade ${P3}_s1 upg_${ID}_production3_upgrade1; long 800; o site $C; }
tower() { o build $C $X $Y 0; o wait 20; o unit $A; long 1040; o site $C; }
refused() { o slots x; o build $C $X $Y 0; o wait 20; o slots x; }      # the money before and after
give() { o spawn "$1" 40 200; o wait 30; o board "$1" $T; o wait "${2:-160}"; }
LOBBY=1:$ID MAP=HiveCity_HighStratum_mp_2p_01 LEVELS='"1": 0, "2": 0'
case "${WHAT:-all}" in
all)
  o look 40 210; o site con_${ID}_production3_s1; o site $C; o grant 9000 1500; refused; o wait 40; o shot 00_build_menu_grey; o tips 00_grey; pit; o look 55 215
  o wait 40; o shot 01_build_menu; o tips 01_lit
  o slots x; o build $C $X $Y 0; o build $C 52 149.5 210; o wait 24; o slots x; o shot 02_site; o list; o site $C; o wait 500; o shot 03_half_built; long 560; o select $T; o wait 30; o shot 04_stands; o site $C; o unit $A
  o spawn $DRONE 40 190; o spawn $POX 40 200; o wait 40; o board $DRONE $T; o board $POX $T; o wait 60; o shot 05_on_the_way; o wait 120; o select $T; o wait 30; o shot 06_one_in; o unit $A
  o cancel $A; o wait 20; o unit $A
  o spawn $PM 40 200; o spawn $LORD 36 200; o wait 40; o attach $LORD $PM; o wait 20; o rightclick $PM $T; o wait 200; o select $T; o wait 30; o shot 07_with_commander; o unit $LORD
  o spawn $BL 40 200; o wait 40; o hurt $BL 0.5; o wait 40; o board $BL $T; o wait 200; o select $T; o wait 30; o shot 08_wounded; o unit $A
  give $BL; o wait 40; o select $T; o wait 30; o shot 09_bell; o spawn $POX 40 200; o wait 20; o board $POX $T; o wait 420; o look 55 210; o wait 30; o shot 10_he_comes; o wait 30; o shot 11_he_is_here; o site $C; o unit $A; o select $A; o wait 30; o shot 12_avatar
  refused; o wait 40
  o fell $A; o wait 160; o site $C; o unit $A; tower; o select $T; o wait 30
  # men lost and led by the commander who stayed outside; set down 6 m from the outline, where the path ends before the squad is near enough while it walks;
  # sent in, sent away again, sent in
  o spawn $PM 40 200; o wait 40; o hurt $PM 0.2; o wait 40; o attach $LORD $PM; o wait 20; o board $PM $T; o wait 200; o spawn $BL 56 204; o wait 30; o board $BL $T; o wait 100
  o spawn $PM 84 206; o wait 30; o board $PM $T; o wait 10; o move $PM 84 188; o wait 60; o board $PM $T; o wait 200; o unit $A; o shot 13_second; o raze $T; o wait 24; o shot 14_falls; o wait 100; o unit $A; o site $C; o shot 15_gone ;;
near)
  o grant 9000 1500; o look 55 215; o raise ${P3}_s2 -31.8 227.2; o wait 20
  for u in "$BL 56.6 206.2 30 $PM 56.8 206.7 30" "$BL 56 204 30 $PM 40 226 30" "$BL 56 204 160 $PM 56 204 30" "$BL 84 206 30 $PM 62 203 160" "$POX 56 204 30 $PM 46 214 30"; do
    read -ra q <<< "$u"; o raise $T $X $Y; o wait 40
    for ((i = 0; i < ${#q[@]}; i += 4)); do o spawn "${q[i]}" "${q[i+1]}" "${q[i+2]}"; o wait "${q[i+3]}"; o board "${q[i]}" $T; o wait 120; done
    o shot near_$N; o raze $T; o wait 60
  done ;;
bell)
  pit; o look 55 215; tower; for u in $BL $BL $PM; do give $u; done; o unit $A; o wait 60; o select $T; o wait 20; o shot 1_bell; o raze $T; o wait 30; o shot 2_falls; long 700; o unit $A; o site $C ;;
save)
  pit; o look 55 215; tower; give $BL; give $POX; o unit $A; o select $T; o wait 30; o shot 1_before; o save x; o wait 80; o keep altar; o load x; o wait 60; o unit $A; o site $C; o select $T; o wait 30; o shot 2_after
  give $PM; o unit $A; give $BL; o unit $A; o wait 480; o select $A; o wait 30; o unit $A; o shot 3_avatar; o site $C ;;
both)
  LOBBY=1:$ID,3:$ID MAP=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01 LEVELS='"1": 0, "2": 0, "3": 4, "4": 0, "5": 0, "6": 0'
  X=-132.8 Y=184.2 AT="-160 170"
  pay() { o gift 3 1200 200; }
  put() { o spawn "$1" $AT; o wait 30; o "$2" "$1" $T; o wait 200; }
  o raise ${P3}_s2 80.8 168.2 3; pay; o grant 9000 1500; o look -140 172; o raise ${P3}_s2 -184 133.8; o wait 40; o select unit_${ID}_infiltrat_boltcarbine_default; o wait 20; o shot 01_build_menu; o tips 01_menu
  o build $C $X $Y 0; o wait 480; o film site-falls 14 $X,$Y 40 20 200 6; o wait 40; o raze $T; o wait 60; o shot 02_site_falls; o wait 160; o shot 03_site_gone; o unit $A; o site $C; pay
  o build $C $X $Y 0; o wait 20; o unit $A; long 500; o lookat 3:$T; o wait 30; o shot 04_computers_altar; o look -140 172; long 510; o select $T; o wait 30; o shot 04_stands; o film stands 7 $X,$Y 40 20 200 6; o wait 130; pay; put $BL board; put $POX rightclick; o select $T; o wait 30; o shot 05_part_full; pay; put $PM board; put $BL board; o unit $A; o wait 480; pay
  o lookat $A; o select $A; o wait 30; o shot 06_avatar; o tips 06_avatar ActiveAbility; o unit $A; o site $C
  o move $A -128 -108; o track $A 170; long 1400; o arrive $A -128 -108 8; pay; o film passage 26 $A 40 30 180 5; o move $A -40 -108; o wait 160; o lookat $A; o wait 10; o shot 07_passage; o wait 60; o lookat $A; o wait 10; o shot 08_passage; o arrive $A -40 -108 8; pay
  o spawn $A 215 -64; o wait 30; o track $A#2 60; o move $A#2 295 -64; o wait 180; o lookat $A#2; o wait 10; o shot 09_passage; o arrive $A#2 295 -64 8; o slots x
  o look 40 150; o wait 40; o shot 10_computer ;;
model)
  LOBBY=1:$ID,3:$ID MAP=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01 LEVELS='"1": 0, "2": 0, "3": 4, "4": 0, "5": 0, "6": 0'
  X=-132.8 Y=184.2 AT="-160 170"
  pay() { o gift 3 1200 200; }
  put() { o spawn "$1" $AT; o wait 30; o board "$1" $T; o wait 200; }
  theirs() { o lookat 3:$T; o wait 40; o shot "$1"; o select 3:$T; o wait 30; o shot "$1_panel"; o look -140 172; }
  o raise ${P3}_s2 80.8 168.2 3; pay; o grant 9000 1500; o look -140 172; o raise ${P3}_s2 -184 133.8; o wait 40
  o build $C $X $Y 0; o wait 480; o shot 01_half_built; o film site-falls 14 $X,$Y 40 30 140 6; o wait 40; o raze $T; o wait 60; o shot 02_site_falls; o wait 160; o shot 03_site_gone; o unit $A; o site $C; pay; theirs 04_computer_site
  o build $C $X $Y 0; long 1060; o select $T; o wait 30; o shot 05_stands; pay; put $BL; put $POX; o select $T; o wait 30; o shot 06_two_thirds; theirs 07_computer_fills; pay
  o slots x; o wait 20; o save x; o wait 80; o load x; o wait 240; o slots x; o look -140 172; o select $T; o wait 60; o shot 08_loaded; theirs 09_computer_loaded
  put $PM; o shot 10_filled_after_loading; put $BL; o wait 60; o shot 11_bell; o wait 420; o lookat $A; o wait 30; o shot 12_avatar; o unit $A; o site $C
  for n in 13 14 15 16 17; do pay; o look 113.8 114.3; o wait 60; o shot ${n}_computer; o wait 440; done; o slots x ;;
enemy)
  LOBBY=1:$ID,2:$ID
  o look 0 0; o raise ${P3}_s2 14 20 2; o wait 20; o raise $T 14 60 2; o wait 40; o shot 1_enemy; o look 14 60; o wait 40; o shot 2_there; o select 2:$T; o wait 30; o shot 3_panel; o wait 100; o raze 2:$T; o wait 40; o shot 4_gone ;;
load)
  cp "$SAVE" "$COPY/pack/save.bytes"; LOBBY=
  o wait 300; o slots x; o look 55 215; o unit $A; o site $C; o select $T; o wait 30; o wait 700; o shot 1_loaded   # black for some seconds after a load
  give $PM; give $BL; o unit $A; o wait 480; o unit $A; o select $A; o wait 30; o shot 2_avatar; o site $C ;;
*) echo "all, near, bell, save, load, both, model or enemy, not '$WHAT'" >&2; exit 2 ;;
esac
export PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 200))} MAXREAL=${MAXREAL:-1000} SHOT=60 SLOT=1
if [ "${WHAT:-all}" = load ]; then EXTRA='{"scenario": "", "untilFinished": false}'; set -- LoadSave=true "$@"
else EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {$LEVELS}}"; fi
export EXTRA
exec tools/box_away.sh $ID "$OUT" "LobbySlots=$LOBBY" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" "$@"
