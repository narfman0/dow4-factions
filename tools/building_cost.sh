#!/usr/bin/env bash
# What the buildings cost a frame, in an unattended match (tools/building_cost.py, plugin/BuildPerf.cs, docs/building-performance.md).
#   tools/building_cost.sh <pack repo> <out dir> [rounds [scene,scene...]]     env WAYS, AT, SHOTS as in building_cost.py; PICTURE (default 1920x1080 medium)
# The pack needs the variants for the thin and old ways in its out/models: tools/thin_tyrm.py. One whose variant is missing is drawn as now.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,4p' "$0"; exit 2; }
REPO=$(realpath "$1"); OUT=$2; shift 2
ID=$(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['id'])" "$REPO/pack/pack.json")
export PACKS=$REPO STRONG=1 SLOT=1 FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=3600 MAXREAL=${MAXREAL:-3000} SHOT=3000 PICTURE="${PICTURE:-1920x1080 medium}"
export EXTRA='{"untilFinished": false, "scenario": "HiveCity_HighStratum_mp_2p_01", "difficulty": {"1": 0, "2": 0}}'
exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID" HumanPlayer=true "PlayerOrders=$(/usr/bin/python3 tools/building_cost.py orders "$ID" "$@")"
