#!/usr/bin/env bash
# What does the player see of a unit? Its squad runs to the four sides and stands, photographed by the game's own camera at its usual height;
# then it fires at enemies on the camera's side. For parts nobody makes out from up there (docs/heads-check.md, the Tyranid Warrior's head). Through box_away.sh, slot 1 of OrkTest.
#   tools/turn_shots.sh <pack repo> <unit id> <out dir> [key=value ...]      e.g. SlotSchemes=1:moloch
# Only for packs on Ork rules (slot 1 there). Pictures: factions/order_{run,stand}_{east,west,north,south}.png, order_fire_{east,south}_N.png. OVERRIDE=1: local stand-in models.
# MODEL=<the pack's model name>: three close pictures too (factions/close_N.png), for a README
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,7p' "$0"; exit 2; }
export PACKS; PACKS=$(realpath "$1"); U=$2 OUT=$3; shift 3
ID=$(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['id'])" "$PACKS/pack/pack.json")
N=100 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
side() { o move "$U" "$2" "$3"; o wait 45; o lookat "$U"; o shot "run_$1"; o wait 130; o lookat "$U"; o shot "stand_$1"; }
X=${X:-112} Y=${Y:--314}
o look $X $Y; o spawn "$U" $((X - 12)) $Y; o wait 30
side east $((X + 14)) $Y; side north $((X + 14)) $((Y + 26)); side west $((X - 12)) $((Y + 26)); side south $((X - 12)) $Y
if [ -n "${MODEL:-}" ]; then for i in 1 2 3; do o photo "close_$i" "$MODEL"; o wait 40; done; fi
# the enemy on the camera's side: they stand, fire and show their faces
fire() { for _ in 1 2; do o foes unit_ork_shootaboy_shoota_default "$2" "$3" 4; done; for i in 1 2 3 4 5; do o wait 24; o lookat "$U"; o shot "fire_$1_$i"; done; }
fire east $((X + 14)) $Y; o wait 200; o move "$U" $((X - 12)) $((Y + 10)); o wait 90; fire south $((X - 8)) $((Y - 18))
export SLOT=1 FOLLOW=0 SHOT=60 SECS=1500 MAXREAL=900 PICTURE="${PICTURE:-1920x1080 medium}"
export EXTRA='{"untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0}}'
set -- tools/box_away.sh "$ID" "$OUT" HumanPlayer=true SpawnSlot=1 "PlayerOrders=$ORDERS" "$@"
if [ "${DRY:-0}" = 1 ]; then printf '%q ' "$@"; echo; else "$@"; fi
