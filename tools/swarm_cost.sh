#!/usr/bin/env bash
# What a Tyranid swarm costs a frame, in an unattended match (tools/swarm_cost.py, plugin/SwarmPerf.cs, docs/swarm-performance.md).
#   tools/swarm_cost.sh <pack repo> <out dir> [rounds [scene,scene...]] [-- key=value ...]   env WAYS, WINDOW, SHOTS, AT as in swarm_cost.py; PICTURE (default 1920x1080 medium)
# The pack is a copy whose out/override has the levels: tools/dow2_native_levels.py ("low"), tools/thin_tyrm.py with far=0.28 ("far"). Without them those ways are drawn as now.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,4p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
A=(); while [ $# -gt 0 ] && [ "$1" != -- ]; do A+=("$1"); shift; done; [ $# = 0 ] || shift
export STRONG=1 SLOT=1 FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=3600 MAXREAL=${MAXREAL:-3000} SHOT=3000 PICTURE="${PICTURE:-1920x1080 medium}"
export EXTRA='{"untilFinished": false, "scenario": "HiveCity_HighStratum_mp_2p_01", "difficulty": {"1": 0, "2": 0}}'
exec tools/box_away.sh tyr "$OUT" LobbySlots=1:tyr HumanPlayer=true "PlayerOrders=$(/usr/bin/python3 tools/swarm_cost.py orders "${A[@]}")" "$@"
