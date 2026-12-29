#!/usr/bin/env bash
# Every ability of a pack's units in one match (docs/abilities-plan.md; plugin/Abilities.cs), in the sandbox on this machine.
# The match is tools/boxmatch.sh with the pack's AI on its slot; the listed units are spawned for it near its base and a
# group of Orks next to them, so abilities the AI would reach late are tried in the first minutes.
#   tools/ability_match.sh <pack id> <out dir> <unit,unit,...> [key=value...]
# Then: grep 'ability log\|ability uses' <out>/factions/factions.log
# env: as boxmatch.sh (PACKS, SPEED, SECS ...). Waits for the sandbox: start it in the background.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,8p' "$0"; exit 2; }
ID=$1 OUT=$2 UNITS=$3; shift 3
C=unit_ork_choppaboy_choppa_default G=unit_ork_shootaboy_shoota_default D=unit_ork_deffdread_bigshoota_default
PICTURE="${PICTURE:-1920x1080 medium}" SPEED=${SPEED:-3} SECS=${SECS:-420} MAXREAL=${MAXREAL:-900} SHOT=${SHOT:-30} \
  tools/boxmatch.sh "$ID" "$OUT" AbilityLog=true SpawnSlot=1 "SpawnPos=110;-300" SpawnAt=25 "SpawnUnits=$UNITS" \
  EnemySlot=4 EnemyAt=55 "EnemyPos=110;-250" "EnemyUnits=$C,$C,$G,$G,$C,$D,$G,$C,$D,$C,$G,$C" "$@"
