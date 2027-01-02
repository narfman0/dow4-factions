#!/usr/bin/env bash
# The Hormagaunt as a model of the game's own, in a match on this machine: spikes/real-model/run.sh <out dir> <orders file> [key=value ...]
# REAL=0 = the same orders with the overlay, as the pack is today. Content: spikes/real-model/build.sh ~/.cache/dow4-build/realmodel (CONTENT=<folder> for another).
set -euo pipefail
H=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$H/../.." && pwd)
OUT=$1 O=$2; shift 2
ORDERS=$(tr '\n' '|' < "$O"); ORDERS=${ORDERS%|}
if [ "${REAL:-1}" = 1 ]; then set -- RealModel=hormagaunt,choppaboy_choppa "$@"; export CONTENT=${CONTENT:-$HOME/.cache/dow4-build/realmodel/RealModel}; fi
export DIRECT=1 PICTURE=${PICTURE:-"1920x1080 medium"} ALLIES=${ALLIES:-0} ENEMIES=${ENEMIES:-0} FOLLOW=0 SLOT=1
exec "$ROOT/tools/box_away.sh" tyr "$OUT" LobbySlots=1:tyr HumanPlayer=true "PlayerOrders=$ORDERS" "$@"
