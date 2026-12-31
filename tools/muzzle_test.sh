#!/usr/bin/env bash
# Do the shots of a pack's vehicles start at the ends of their barrels? One match, slot 1, through box_away.sh; filmed, and every flash, shell and beam measured.
#   tools/muzzle_test.sh <pack id> <pack repo> <out dir> "<unit id>=<model>|..." [key=value ...]
# Then: grep "barrel check" <out dir>/factions/factions.log      film_strips.py <out dir> (skill dow4-modding), or tools/muzzles.py for the same without the game.
# env MAP (default: the map whose slot 1 or 3 is the donor), FOES, SCENES (fight), FOESAT=36 metres, WHERE="x;y|..." places of the units. One unit a run gives the clearest film.
# StockMuzzles=true as key: the shots start at the donor's guns, as before 2026-12-31.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 4 ] || { sed -n '2,7p' "$0"; exit 2; }
ID=$1 PACKS=$(realpath "$2") OUT=$3 FILM=$4; shift 4
case $(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['donor'])" "$PACKS/pack/pack.json") in
  AdeptusMechanicus) S=1 M=HiveCity_Manufactorum_Custom_AdmTest_6P AT=84 ;; Ork) S=1 M=HiveCity_Manufactorum_Custom_OrkTest_6P AT=84 ;; *) S=3 M=HiveCity_Manufactorum_Custom_OrkTest_6P AT=104 ;; esac   # all near slot 1: only what its camera sees is drawn
UNITS= POS= i=0
IFS='|' read -ra L <<< "$FILM"
for u in "${L[@]}"; do UNITS="$UNITS${UNITS:+,}${u%%=*}"; POS="$POS${POS:+|}$((AT + i / 4 * -14));$((-296 - i % 4 * 14))"; i=$((i + 1)); done
export PACKS SLOT=${SLOT:-$S} FOLLOW=0 SHOT=60 PICTURE=${PICTURE:-1920x1080 medium}
export EXTRA="{\"scenario\": \"${MAP:-$M}\", \"untilFinished\": false, \"difficulty\": {\"1\": 0, \"2\": 0, \"3\": 0, \"4\": 0, \"5\": 0, \"6\": 0}}"
DREAD=unit_ork_deffdread_bigshoota_default
RUN=(tools/box_away.sh "$ID" "$OUT" SpawnSlot=$SLOT SpawnAt=6 "SpawnUnits=$UNITS" "UnitPositions=${WHERE:-$POS}" UnitAngle=90 EnemySlot=4 "UnitFilm=$FILM" "UnitFilmFoes=${FOES:-$DREAD,$DREAD}" \
  "UnitFilmScenes=${SCENES:-fight}" UnitFilmFoesAt=${FOESAT:-36} MuzzleCheck=true Census=true "$@")
if [ "${DRY:-0}" = 1 ]; then printf '%q ' "${RUN[@]}"; echo; else "${RUN[@]}"; fi
