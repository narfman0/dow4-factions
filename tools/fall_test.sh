#!/usr/bin/env bash
# How squads fall, on film: every squad named is killed three times, by order (all members at once), by enemies it is too weak for, and by order in the
# middle of a melee (the squad mostly leaves the picture there: read the log).
# One unattended run through box_away.sh, 5 to 8 minutes.
#   tools/fall_test.sh <pack id> <pack repo> <out dir> <unit id>... [key=value ...]      DRY=1 prints the call
#   FallAtOnce=false HidePieces=false = the plugin as it was up to 0.8.0
#   EntityStays=true = the dead stay in the simulation for 5 s, as they do now and then by themselves; the old way then leaves no bodies
# Read: tools/fall_read.py <out>   (every member: fell, body, pieces of the donor kept out); films: tools/stage_film.py <out> <out>/film.mp4
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 4 ] || { sed -n '2,7p' "$0"; exit 2; }
ID=$1 PACKS=$(realpath "$2") OUT=$3; shift 3; export PACKS
if grep -q '"donor": *"SpaceMarine"' "$PACKS/pack/pack.json"; then   # a Space Marine pack can only sit on slot 1 of a map where slot 1 is theirs
  MAP=HiveCity_HighStratum_mp_2p_01; X=45 Y=165 FOE=2
else MAP=HiveCity_Manufactorum_Custom_OrkTest_6P; X=100 Y=-300 FOE=4; fi
N=100 O="20 list x"
o() { O="$O|$N $*"; N=$((N + 1)); }
while [ $# -gt 0 ] && [[ $1 != *=* ]]; do
  u=$1; shift; s=${u#unit_"$ID"_}; s=${s//_/}; s=${s:0:12}
  o look $X $Y; o spawn "$u" $X $((Y - 12)); o wait 20; o move "$u" $X $Y; o arrive "$u" $X $Y 4; o wait 30; o members "$u"     # (a walk spreads the men out)
  o film "${s}-order" 11 "$X,$Y" 17 9 200 2; o wait 30; o fell "$u"; o wait 190
  o spawn "$u" $X $Y; o wait 60; o health "$u" 0.06; for x in 12 16; do o foes unit_ork_shootaboy_shoota_default $((X + x)) $Y $FOE; done
  o foes unit_ork_choppaboy_choppa_default $((X + 12)) $((Y + 6)) $FOE
  o film "${s}-foes" 14 "$X,$Y" 22 10 200 2; o attackmove "$u" $((X + 4)) $Y; o wait 260; o fell "$u"; o wait 40
  o spawn "$u" $X $Y; o wait 30; o foes unit_ork_choppaboy_choppa_default $((X + 9)) $Y $FOE; o attackmove "$u" $((X + 5)) $Y; o wait 130
  o film "${s}-melee" 13 "$((X + 4)),$Y" 22 10 200 2; o wait 16; o fell "$u"; o wait 150
done
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 OVERRIDE=1 EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$O" "$@"
