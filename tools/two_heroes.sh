#!/usr/bin/env bash
# Two commanders of one pack in one match (docs/avatars-plan.md, step 1; plugin/TwoHeroes.cs), in the sandbox on this machine:
# both are bought from the headquarters, fight side by side (pictures: <out>/factions/two_*.png), the second falls and is bought again.
#   tools/two_heroes.sh <pack id> <commander's model> <second one's model> <out dir> [key=value...]
# TwoHeroesListed=false: the comparison, with only the first on the slot's hero list (SECS=45 is enough). The pack rides SpaceMarine
# (slot 3 of the test map). Waits for the sandbox: start it in the background. Read: grep 'two heroes' <out>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 4 ] || { sed -n '2,7p' "$0"; exit 2; }
ID=$1 A=$2 B=$3 OUT=$4; shift 4
C=unit_ork_choppaboy_choppa_default
PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=${SECS:-270} MAXREAL=800 SHOT=4 EXTRA='{"untilFinished": false}' \
  tools/boxmatch.sh "$ID" "$OUT" SpawnSlot=3 EnemySlot=4 "TwoHeroes=unit_${ID}_$A=$A|unit_${ID}_$B=$B" \
  "TwoHeroesFoes=$C,$C,$C,unit_ork_shootaboy_shoota_default" "$@"
