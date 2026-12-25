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
# The slot that is shown gets no skirmish AI (ShowcaseNoAI, on by default): its units stay where they are put and
# nothing is built over the spawned buildings. NOAI=0 leaves the AI on, as the runs before batch 4 had it.
# Squad leaders and upgrade weapons (a sergeant, a nob, a terminator's heavy weapon) are pack models of their own:
# each gets a squad that has it and a roster entry, so the camera comes back for it ("leader and upgrade-weapon
# models" line). The camera's line of sight is tested against the scenery and the other models; a picture taken
# although nothing was clear is named in a "view blocked: ..." line. Three seconds after the spawn the game is asked
# which structures exist ("structures have an entity" line).
# Pictures are taken without depth of field or motion blur (PhotoNoBlur=false gives the camera as it was).
#
#   tools/showcase.sh <pack id> <out dir> [key=value config lines for [Test]...]
#
# env: ONLY=units|buildings   one kind only (more room: units stand further apart)
#      NOAI=0    the shown slot keeps its skirmish AI
#      SECS      seconds of play (default 160)
#      ENEMIES   0 = no enemies; default: a few Ork units for slot 4 appear at ENEMY_AT seconds (default 125), after
#                the pictures, in the gap in the yard's east wall (176,-328), so kills, death clips and voices get
#                exercised though the shown units no longer walk out to meet them
#      SHOT      seconds between AutoPlay's own screenshots (default 30)
#      and everything tools/testrun.sh reads (PACKS, OVERRIDE, DOW4_HOST, KEEP, WAIT, EXTRA)
#      DRY=1 prints the config and the testrun command, then stops (nothing is installed, nothing runs)
# The run replaces and then removes the plugin on the game host, like tools/testrun.sh.
# Positions: clear spots on HiveCity_Manufactorum_Custom_OrkTest_6P inside slot 1's own base only, which is the
# walled yard x 64..160, y -360..-272 around its headquarters (152.8,-349.5), the lane north of it (x 88..130) and
# the square that lane ends in (y -232..-176). East of x 164 a wall closes the yard and slot 2's yard begins (its
# headquarters at 208.9,-369.3, turrets at 188.3/227.0,-268.2): the spots the lists had there until batch 4
# (198,-296  206,-260  222,-320  242,-344  254,-316 ...) were in slot 2's base, where its AI builds (pylons at
# 213..220,-333..-338, 242,-293, 256..261,-334 in the s03 runs) and structures spawned for slot 1 got an entity but
# in several runs no puppet. tools/showcase_spots.py made the lists (--within the three rectangles, --avoid slot 1's
# headquarters by 26 and its two turrets by 12): 25 building spots 24 apart (the largest roster has 23 building
# twins), and for the units 32 spots at least 16 from every building spot and 12 apart, or 43 spots 18 apart with
# ONLY=units. What does not fit is named in factions.log.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || { sed -n '2,25p' "$0"; exit 2; }
ID=$1; OUT=$2; shift 2
MAP=HiveCity_Manufactorum_Custom_OrkTest_6P
ONLY=${ONLY:-}
BSPOTS='110;-300|86;-300|110;-324|134;-300|102;-276|126;-276|86;-324|134;-324|70;-280|150;-280|110;-348|110;-252|86;-348|158;-324|90;-236|114;-228|66;-228|94;-212|118;-204|42;-224|70;-204|98;-188|18;-224|18;-200|18;-176'
case "$ONLY" in
  buildings)
    B="$BSPOTS"
    U='' ;;
  units)
    B=''
    U='110;-300|90;-300|110;-320|126;-288|130;-308|98;-280|90;-320|114;-268|130;-328|78;-284|146;-296|110;-340|142;-276|70;-304|94;-260|150;-316|90;-340|70;-324|130;-256|110;-248|126;-352|106;-360|74;-352|90;-240|126;-236|106;-228|70;-232|86;-220|122;-216|50;-232|102;-208|66;-212|82;-200|118;-196|30;-232|98;-188|10;-232|26;-212|114;-176|78;-180|6;-212|26;-192|6;-192' ;;
  '')
    B="$BSPOTS"
    U='98;-312|122;-312|86;-284|86;-272|74;-312|98;-336|122;-336|146;-312|70;-300|150;-300|94;-260|126;-260|70;-324|126;-348|74;-336|126;-248|98;-360|122;-360|70;-352|130;-236|130;-224|130;-192|82;-192|114;-188|126;-180|82;-180|110;-176|2;-232|2;-220|2;-208|2;-196|2;-184' ;;
  *) echo "ONLY must be units or buildings" >&2; exit 2 ;;
esac
ARGS=("LobbySlots=1:$ID" "Showcase=$ID" SpawnAt=6 PhotoFirst=12 PhotoEvery=1.5 PhotoMax=120)
[ -n "$ONLY" ] && ARGS+=("ShowcaseOnly=$ONLY")
[ "${NOAI:-1}" = 0 ] && ARGS+=(ShowcaseNoAI=false)
[ -n "$B" ] && ARGS+=("StructPositions=$B")
[ -n "$U" ] && ARGS+=("UnitPositions=$U")
if [ "${ENEMIES:-1}" != 0 ] && [ "$ONLY" != buildings ]; then
  E=unit_ork_shootaboy_shoota_default,unit_ork_shootaboy_shoota_default,unit_ork_choppaboy_choppa_default,unit_ork_choppaboy_choppa_default,unit_ork_gretchin_blasta_default,unit_ork_deffdread_bigshoota_default
  ARGS+=("EnemyUnits=$E" EnemySlot=4 "EnemyAt=${ENEMY_AT:-125}" "EnemyPos=176;-328")
fi
# DRY=1: say what the run would do and stop (tools/testrun.sh is not started, nothing touches the game host)
if [ "${DRY:-0}" = 1 ]; then
  echo "DRY=1: nothing is installed and nothing runs"
  echo "scenario $MAP, ${SECS:-160} s, out dir $OUT"
  echo "plugin config [Test]:"; for kv in "${ARGS[@]}" "$@"; do echo "  $kv"; done
  echo "command: EXTRA=${EXTRA:-'{\"mode\": \"lobby\"}'} SHOT=${SHOT:-30} bash $ROOT/tools/testrun.sh $MAP ${SECS:-160} $OUT ${ARGS[*]} $*"
  exit 0
fi
mkdir -p "$OUT"
set +e
EXTRA=${EXTRA:-'{"mode": "lobby"}'} SHOT=${SHOT:-30} bash "$ROOT/tools/testrun.sh" "$MAP" "${SECS:-160}" "$OUT" "${ARGS[@]}" "$@" > "$OUT/showcase.log" 2>&1
rc=$?
set -e
echo "run exit $rc (log $OUT/showcase.log)"
grep -h ' showcase \| height \|view blocked\|donor effects: .*removed\|override \|photo camera' "$OUT/factions/factions.log" 2>/dev/null | cut -c1-600 || true
echo "photos: $(ls "$OUT/factions" 2>/dev/null | grep -c '^photo_')"
ls "$OUT/factions" 2>/dev/null | grep '^photo_' | sed 's/^photo_[0-9]*_//; s/\.png$//' | tr '\n' ' '; echo
exit $rc
