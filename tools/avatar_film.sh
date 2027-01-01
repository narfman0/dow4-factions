#!/usr/bin/env bash
# Avatars 5 (docs/avatars-plan.md, step 7): films of the finished avatar and his building, in a test copy of the pack (avatar_pack.py --belfry).
#   tools/avatar_film.sh <pack repo whose out/ has the art (tools/avatar_art.py)> <out dir> [key=value...]      any pack on the Space Marine rules with one altar in units.json
#   WHAT=all (default)  built, squads go in, the water rises, the bell, he comes, walks, fights, Death Knell, falls; a second belfry is destroyed
#   WHAT=fall           only the belfry, destroyed
#   WHAT=avatar         he alone, set down: stands, walks, fights, Death Knell, falls; then one each in the army colours of SCHEMES
#   WHAT=whole          the way out of the belfry, then he walks, fights, Death Knell, falls; a second belfry is destroyed; he beside his primarch; one each in the army colours of SCHEMES; RING="<scheme> ...": the building in those too
#   WHAT=altar          the building alone, from the side BHEAD names, BPITCH degrees from above: built, filled, the bell, he comes; also from the game's own camera; a second one is destroyed, one each in the army colours of RING
#   WHAT=blows          he alone, set down: fights towards the camera, goes a few steps back out of it, falls; then one each in the army colours of SCHEMES, if given
#   WHAT=passage        he walks through the two narrowest passages of Labyrinth of Steel (16 m and 15 m): films from close by and pictures of the game's camera
#   WHAT=fog            his plague fog (effects.json "aura"): stands, walks, fights, each from the game's own camera and from close by, then he falls
#   WHAT=signs          what hangs on his rules, from close by and from the game's camera: he falls (once for each of TABLES="<name> ...", effects_<name>.json of the pack) until the ground is clean again,
#                       his button on enemies around him, and a part-filled building at the first sight of it: after it was filled off the screen, and after loading a save (ALTAR=0: without the building)
#   WHAT=look           both only stand there, from several sides: a short run to judge size, light and colours
# Then: tools/stage_film.py <out dir> puts the films together. Read: grep -aE "stages|film|altar|player order" <out>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,16p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
# the pack's own ids: avatar, building, his button, its primarch
read -r ID A T C AB MO < <(/usr/bin/python3 - "$REPO/pack" <<'PY'
import json, re, sys
load = lambda f: json.loads(re.sub(r'^\s*//.*$', '', open(f'{sys.argv[1]}/{f}.json', encoding='utf-8').read(), flags=re.M))
pack, units, models = load('pack'), load('units'), load('mapping')['models']
altar, a = next(iter(units['altars'].items())); hero = next((h['id'] for h in pack.get('heroes', []) if h.get('primarch')), '-')
print(pack['id'], a['unit'], altar, altar.replace('bdg_', 'con_', 1), next(iter(models['avatar'].get('cast', {'-': 0}))), hero)
PY
)
COPY=${ALTAR_COPY:-$HOME/.cache/dow4-build/avatar-$(basename "$OUT")/dow4-$ID}
/usr/bin/python3 tools/avatar_pack.py --belfry "$REPO" "$COPY"
export PACKS=$COPY
P3=bdg_${ID}_production3 FOE=${FOE:-unit_spm_intercessor_boltrifle_default}
POX=unit_${ID}_infiltrat_boltcarbine_default PM=unit_${ID}_intercessor_boltrifle_default BL=unit_${ID}_terminator_stormbolter_default
X=63.2 Y=228.2 HEAD=${HEAD:-340} BHEAD=${BHEAD:-${HEAD:-340}} BPITCH=${BPITCH:-17}      # a building place beside the headquarters; where the camera stands, degrees (BHEAD: for the building; 135 is the side of the game's camera)
N=100 W=0 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
long() { local n=$1; while [ "$n" -gt 0 ]; do o wait $((n > 700 ? 700 : n)); n=$((n - 700)); done; }     # an order is given up after 800 ticks
SCENARIO=HiveCity_HighStratum_mp_2p_01
colours() { local x=52 c; for c in ${SCHEMES:-worldeaters blacklegion thousandsons}; do o colours $c; o wait 4; o spawn $A $x 204; o wait 60; x=$((x - 16)); done; o wait 40; o film schemes 6 36,204 46 20 $((HEAD + 10)) 5; o wait 110; o shot 4_schemes; o film schemes-behind 5 36,204 46 26 $((HEAD + 190)) 5; o wait 100; }
fight() { local p; for p in "0 178" "-3 170" "4 168" "-6 184"; do o foes $FOE $p; done; o wait 6; o film fight 22 $A 32 14 ${FIGHT:-$HEAD} 5; o wait 60; o attackmove $A 0 175; o wait 80; o foes $FOE -6 172; o foes $FOE 6 180; o lookat $A; o wait 10; o attackmove $A -6 174; o wait 60; o foes $FOE -10 168; o foes $FOE 2 184; o shot 3_game_camera; o attackmove $A -8 172; o wait 150; }
WHAT=${WHAT:-all}
case "$WHAT" in
passage)
  SCENARIO=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01
  o look -110 -108; o spawn $A -128 -108; o wait 60; o film passage 24 $A 36 22 78 5; o wait 20; o track $A 60; o move $A -40 -108; o wait 130; o lookat $A; o wait 10; o shot 1_passage_16m; o wait 60; o lookat $A; o wait 10; o shot 2_passage_16m; o arrive $A -40 -108 8
  o fell $A; o wait 200; o look 230 -64; o spawn $A 215 -64; o wait 60; o film passage-2 24 $A 36 22 78 5; o wait 20; o track $A 60; o move $A 295 -64; o wait 120; o lookat $A; o wait 10; o shot 3_passage_15m; o wait 50; o lookat $A; o wait 10; o shot 4_passage_15m; o arrive $A 295 -64 8; o wait 60 ;;
blows)
  o look 30 190; o spawn $A 40 204; o wait 60; for p in "22 182" "16 180" "26 176" "12 184"; do o foes $FOE $p; done; o wait 6; o film fight 26 $A 32 14 0 5; o wait 20; o attackmove $A 20 180; o wait 110; o foes $FOE 18 172; o foes $FOE 8 176; o wait 20; o attackmove $A 14 174; o wait 110; o foes $FOE 10 164; o attackmove $A 10 168; o wait 180
  # killed in the middle of a paired kill he stays on his feet (seen in tripo-whole2), so he leaves the fight first
  o move $A 30 196; o wait 120; o film falls 14 $A 34 20 ${FALLS:-50} 4; o wait 40; o fell $A; o wait 240
  [ -z "${SCHEMES:-}" ] || { o look 45 205; colours; } ;;
fog)
  o look 30 190; o spawn $A 44 206; o wait 90; o lookat $A; o wait 10; o screen 1 stands 5; o film stands-close 7 $A 32 12 20 5; o wait 130
  o look 34 194; o wait 10; o screen 2 walks 8; o film walks-close 9 $A 36 15 60 5; o wait 30; o move $A 20 180; o arrive $A 20 180 5; o wait 40
  o look 8 166; o wait 10; for p in "8 166" "0 172" "12 160" "4 160"; do o foes $FOE $p; done; o wait 6; o screen 3 fights 13; o film fights-close 14 $A 32 14 0 5; o wait 20; o attackmove $A 10 170; o wait 110; o foes $FOE -2 164; o foes $FOE 6 156; o wait 130
  o move $A 22 184; o wait 110; o lookat $A; o wait 10; o screen 4 falls 9; o film falls-close 10 $A 34 20 ${FALLS:-50} 4; o wait 50; o fell $A; o wait 190 ;;
all|whole|altar)
  o grant 9000 1500; o look 55 215; o raise ${P3}_s2 -31.8 227.2; o wait 20
  o build $C $X $Y 180; o wait 10; o film built 64 $X,$Y 34 $BPITCH $BHEAD 6; long 1060; o shot 0_stands      # turned: its front to the film camera, which has walls behind it on this side
  o spawn $BL 48 227; o wait 16; o film goes-in 12 $X,$Y 36 $((BPITCH + 1)) $BHEAD 4; o wait 110; o board $BL $T; o wait 200; o shot 0_half
  o spawn $PM 48 227; o wait 16; o film goes-in-2 12 $X,$Y 36 $((BPITCH + 1)) $BHEAD 4; o wait 110; o board $PM $T; o wait 200; o shot 0_most; o spawn $POX 44 216; o wait 16; o board $POX $T; o wait 160; o select $T; o wait 30; o shot 1_belfry_panel
  o spawn $POX 44 216; o wait 16; o film bell 50 $X,$Y 36 $((BPITCH + 1)) $BHEAD 6; o wait 110; o board $POX $T; o wait 300; o shot 0_full; [ "$WHAT" != altar ] || { o screen 1 bell-game 12; }; o wait 470
  if [ "$WHAT" != altar ]; then
  o select $A; o wait 20; o shot 2_avatar_panel; o film walk 13 $A 32 12 $((HEAD + 20)) 5; o wait 70; o move $A 20 180; o wait 210; o wait 200
  knell() { local p; for p in "$@"; do o foes $FOE $p; done; o wait 8; o film knell 10 $A 32 14 $KH 5; o wait 70; o ability $A $AB self; o wait 130; }
  if [ "$WHAT" = whole ]; then KH=0 FIGHT=305; knell "8 164" "15 160" "2 168"; fight; else KH=$HEAD; fight; knell "-8 190" "8 172" "-10 176"; fi      # whole: both from the front, so that the belly and its bell show
  o film falls 14 $A 34 20 $((HEAD + 65)) 4; o wait 50; o fell $A; o wait 220
  else o move $A 20 180; o wait 220; o fell $A; o wait 60; fi
  o look 55 215; if [ "$WHAT" = all ]; then o raise $T $X $Y; o wait 160; o shot 5_belfry; o raze $T; o wait 200; fi
  o raise $T $X $Y 1 180; o wait 60; [ "$WHAT" != altar ] || o screen 2 destroyed-game 12; o film destroyed 14 $X,$Y 36 $((BPITCH + 1)) $BHEAD 6; o wait 60; o raze $T; o wait 40; o shot 4_destroyed; o wait 230
  if [ "$WHAT" != all ]; then for c in ${RING:-}; do o colours $c; o wait 4; o raise $T $X $Y 1 180; o wait 90; o shot 7_building_$c; o film building-$c 3 $X,$Y 36 $((BPITCH + 1)) $BHEAD 6; o wait 60; o raze $T; o wait 160; done
    [ -z "${RING:-}" ] || { o colours "$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))[0]["id"])' "$REPO/pack/schemes.json")"; o wait 4; }; fi
  if [ "$WHAT" = whole ]; then o look 45 205; [ "$MO" = - ] || { o spawn $A 52 204; o spawn $MO 36 204; o wait 120; o film beside-primarch 7 44,204 40 16 $((HEAD + 10)) 5; o wait 60; o shot 6_beside_primarch; o wait 70; o fell $A; o wait 30; }; colours; fi ;;
avatar)
  o look 45 205; o spawn $A 40 204; o wait 60; o select $A; o wait 20; o shot 2_avatar_panel; o film stand 9 $A 30 12 $((HEAD + 10)) 5; o wait 150; o film walk 13 $A 32 12 $((HEAD + 20)) 5; o wait 70; o move $A 20 180; o wait 210; o shot 1_game_camera; o wait 100
  fight
  for p in "-8 190" "8 172" "-10 176"; do o foes $FOE $p; done; o wait 8; o film knell 10 $A 32 14 $HEAD 5; o wait 70; o ability $A $AB self; o wait 130
  o film falls 14 $A 34 20 $((HEAD + 65)) 4; o wait 50; o fell $A; o wait 240; o look 45 205
  colours ;;
look)      # he comes last: a living avatar uses the belfry up
  o grant 9000 1500; o look 55 210; o raise ${P3}_s2 -31.8 227.2; o wait 10; o raise $T $X $Y; o spawn $MO 26 200; o spawn $PM 30 190; o wait 300; o shot 1_game
  for h in 0 90 180 270; do o film tower-$h 2 $X,$Y 40 18 $h 6; o wait 40; done
  o spawn $A 40 200; o wait 30; for h in 0 90 180 270; do o film avatar-$h 2 $A 34 12 $h 5; o wait 40; done; o shot 2_game ;;
signs)
  n=1; for c in ${TABLES:-effects}; do
    [ "$c" = effects ] || o own table $c; o look 24 190; o spawn $A 30 196; o wait 60; o lookat $A; o wait 10; o screen $n falls-game-$c ${BLIGHT:-14}; o film falls-$c 12 $A 34 20 ${FALLS:-50} 4; o wait 40; o turns fall-$c 5 60; o fell $A; n=$((n + 1))
    o wait 420; o screen $n clears-$c 9; n=$((n + 1)); o wait 260; done
  o spawn $A 30 196; o wait 60; o lookat $A; o wait 10; for p in "22 182" "16 192" "34 180" "42 190"; do o foes $FOE $p; done; o wait 6; o screen $n ability-game 12; o film ability 12 $A 36 16 ${KH:-0} 4; o wait 50; o ability $A $AB self; o wait 190; n=$((n + 1))
  o fell $A; o wait 300; o look 24 190; o spawn $A 30 196; o wait 60; o lookat $A; o wait 10; o measured; o turns fall-plain 5 60; o fell $A; o wait 300      # as the player sees it, no film beside it
  if [ "${ALTAR:-1}" = 1 ]; then      # ALTAR=0: him only
  o look -20 60; o wait 20; o raise ${P3}_s2 -31.8 227.2; o wait 20; o raise $T $X $Y 1 180; for p in $BL $PM $POX; do o spawn $p 48 227; o wait 16; o board $p $T; done; o wait 260; o turns first-sight 4 40; o look 60 222; o wait 80; o film building 3 $X,$Y 36 $((BPITCH + 1)) $BHEAD 6; o wait 60
  o look -20 60; o wait 20; o save; o wait 80; o load; o wait 110; o turns first-sight-loaded 4 40; o look 60 222; o wait 80
  o save; o wait 80; o load; o wait 16; o turns loaded-in-view 7 110; o wait 160; fi ;;
fall)
  o look 55 215; o raise ${P3}_s2 -31.8 227.2; o wait 10; o raise $T $X $Y; o wait 60; o film stands 2 $X,$Y 34 17 $BHEAD 6; o wait 34; o film destroyed 16 $X,$Y 34 17 $BHEAD 6; o wait 24; o raze $T; o wait 260 ;;
*) echo "all, whole, altar, avatar, blows, passage, fog, signs, look or fall, not '$WHAT'" >&2; exit 2 ;;
esac
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 200))} MAXREAL=${MAXREAL:-1200} SHOT=60 SLOT=1
export EXTRA='{"scenario": "'$SCENARIO'", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
exec tools/box_away.sh $ID "$OUT" LobbySlots=1:$ID HumanPlayer=true OrderLog=true AbilityLog=true Census=true "PlayerOrders=$ORDERS" "$@"
