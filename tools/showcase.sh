#!/usr/bin/env bash
# One short game run that shows a whole pack: slot 1 picks the pack in the lobby, and a few seconds into the battle
# its commanders, one unit per pack model and its buildings are spawned around slot 1's base and photographed one by
# one by the plugin (config Showcase=<pack id>). Results in <out dir>: factions/photo_NN_<pack>_<model>_<state>.png,
# factions/factions.log ("showcase ..." lines say what was spawned, drawn and photographed), AutoPlay's screenshots.
# The game only draws what its camera sees, so after the pictures of what is in view the plugin takes the game's
# camera to every spawned unit and building that has no picture yet ("showcase tour: ..." lines; ShowcaseTour=false
# turns it off): units first, each entry once before any a second time, to where its model stands now, with the
# aim checked and corrected. For each one still without a picture it says why ("showcase <pack> no picture: ..."
# lines, ending in what became of its puppets: drawn as which model, appeared but no model mapped, or never appeared).
# A model is photographed as soon as it is ready (PhotoEvery only caps the pace), from its front; one that will not
# stand still is taken moving after 4 s (file ..._Move.png) and once more when it stands (..._Idle.png).
# Each "photo ..." line ends with the model's yaw, the camera's heading off its front and the clip it plays.
# Slot 1 is played by the game's skirmish AI, which walks the spawned units off; ShowcaseNoAI=true (not yet tried
# in the game) takes the AI off that slot.
# Pictures are taken without depth of field or motion blur (PhotoNoBlur=false gives the camera as it was).
#
#   tools/showcase.sh <pack id> <out dir> [key=value config lines for [Test]...]
#
# env: ONLY=units|buildings   one kind only (more room: every building twin fits, units stand further apart)
#      SECS      seconds of play (default 160)
#      ENEMIES   0 = no enemies; default: a few Ork units for slot 4 walk in at ENEMY_AT seconds (default 125), after
#                the pictures, so kills, death clips and voices get exercised
#      SHOT      seconds between AutoPlay's own screenshots (default 30)
#      and everything tools/testrun.sh reads (PACKS, OVERRIDE, DOW4_HOST, KEEP, WAIT, EXTRA)
# The run replaces and then removes the plugin on the game host, like tools/testrun.sh. Positions are clear spots
# around slot 1's start on HiveCity_Manufactorum_Custom_OrkTest_6P (tools/showcase_spots.py made them; the starting
# turrets, both neighbouring headquarters and the resource points are kept free). Buildings that have a pack model
# take the first spots; what does not fit is named in factions.log.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || { sed -n '2,22p' "$0"; exit 2; }
ID=$1; OUT=$2; shift 2
MAP=HiveCity_Manufactorum_Custom_OrkTest_6P
ONLY=${ONLY:-}
case "$ONLY" in
  buildings)
    B='150;-308|118;-328|190;-328|138;-280|198;-296|106;-356|98;-296|86;-324|114;-260|222;-320|206;-260|70;-284|234;-292|242;-344|122;-228|254;-316|50;-352|202;-228|170;-208|254;-372|234;-236|138;-200|66;-228|282;-328'
    U='' ;;
  units)
    B=''
    U='150;-308|130;-316|134;-296|154;-288|186;-324|114;-332|138;-276|194;-304|110;-352|206;-320|94;-324|98;-296|122;-264|206;-288|90;-344|82;-308|218;-304|94;-276|78;-288|126;-244|102;-256|230;-320|70;-324|206;-260|78;-360|170;-240|234;-292|238;-340|198;-240|106;-236' ;;
  '')
    B='150;-308|118;-328|190;-328|138;-280|198;-296|106;-356|98;-296|86;-324|114;-260|222;-320|206;-260|70;-284|242;-344|122;-228|254;-316'
    U='130;-312|162;-292|126;-296|158;-276|90;-344|94;-276|78;-304|130;-248|86;-360|166;-240|94;-260|66;-320|62;-304|102;-244|198;-240|58;-360|166;-220|214;-240|46;-348|206;-228|250;-364|150;-208|134;-208|230;-240|262;-336|174;-208' ;;
  *) echo "ONLY must be units or buildings" >&2; exit 2 ;;
esac
ARGS=("LobbySlots=1:$ID" "Showcase=$ID" SpawnAt=6 PhotoFirst=12 PhotoEvery=1.5 PhotoMax=120)
[ -n "$ONLY" ] && ARGS+=("ShowcaseOnly=$ONLY")
[ -n "$B" ] && ARGS+=("StructPositions=$B")
[ -n "$U" ] && ARGS+=("UnitPositions=$U")
if [ "${ENEMIES:-1}" != 0 ] && [ "$ONLY" != buildings ]; then
  E=unit_ork_shootaboy_shoota_default,unit_ork_shootaboy_shoota_default,unit_ork_choppaboy_choppa_default,unit_ork_choppaboy_choppa_default,unit_ork_gretchin_blasta_default,unit_ork_deffdread_bigshoota_default
  ARGS+=("EnemyUnits=$E" EnemySlot=4 "EnemyAt=${ENEMY_AT:-125}" "EnemyPos=236;-300")
fi
mkdir -p "$OUT"
set +e
EXTRA=${EXTRA:-'{"mode": "lobby"}'} SHOT=${SHOT:-30} bash "$ROOT/tools/testrun.sh" "$MAP" "${SECS:-160}" "$OUT" "${ARGS[@]}" "$@" > "$OUT/showcase.log" 2>&1
rc=$?
set -e
echo "run exit $rc (log $OUT/showcase.log)"
grep -h ' showcase \| height \|donor effects: .*removed\|override \|photo camera' "$OUT/factions/factions.log" 2>/dev/null | cut -c1-600 || true
echo "photos: $(ls "$OUT/factions" 2>/dev/null | grep -c '^photo_')"
ls "$OUT/factions" 2>/dev/null | grep '^photo_' | sed 's/^photo_[0-9]*_//; s/\.png$//' | tr '\n' ' '; echo
exit $rc
