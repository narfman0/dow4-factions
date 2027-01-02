#!/usr/bin/env bash
# Do the fallen keep their colours? A pack's squad is shot dead by Orks twice, first as up to 0.9.0, then as now, and after it a stock Skitarii
# squad, all on the same ground in one unattended match (box_away.sh, 5 minutes): the later ones lie on everything the shots before left there.
#   tools/dead_colours.sh <pack id> <pack repo> <out dir> <unit id> [key=value ...]      DRY=1 prints the call
# Films: tools/stage_film.py <out> <out>/film.mp4; log: "falls ... layers 1 (alive 512)" = the ground's marks are painted over him, "layers 512" = they are not
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 4 ] || { sed -n '2,6p' "$0"; exit 2; }
ID=$1 PACKS=$(realpath "$2") OUT=$3 UNIT=$4; shift 4; export PACKS
MAP=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01 X=-150 Y=150 ORK=unit_ork_shootaboy_shoota_default
N=100 O="20 list x"
o() { O="$O|$N $*"; N=$((N + 1)); }
shot_dead() {   # <slot> <unit> <name>
  o look $X $Y; o foes "$2" $X $Y "$1"; o wait 20; o health "$1:$2*" 0.2
  for x in 10 13 16; do o foes $ORK $((X + x)) $Y 4; done
  o film "$3" 13 "$X,$Y" 20 10 200 2; o wait 150; o shot "$3"; o wait 90; o fell "4:$ORK"; o wait 60; }
o fell "1:$UNIT"      # the squad it starts with stands near by
for way in old keep; do o bodies $way; shot_dead 1 "$UNIT" "$ID-$way"; done
shot_dead 3 unit_adm_skivanguard_radium_default stock-skitarii      # slot 3 has no pack
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"fast\": false}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$O" "$@"
