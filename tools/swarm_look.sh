#!/usr/bin/env bash
# Tyranid gaunts with thinner meshes and with a fixed box (plugin/SwarmPerf.cs, docs/swarm-performance.md), filmed in one unattended run: the game's own camera zooming,
# a fight, close up, dying, two army colour schemes, half out of the picture, an enemy's squad in the fog. Films: tools/swarm_look.py <out dir> <film folder>
#   tools/swarm_look.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call, PARTS="fight fog" films only these. The pack: a copy with the levels "low" and "far", as for tools/swarm_cost.sh
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,4p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
T=unit_tyr_termagant H=unit_tyr_hormagaunt S=unit_tyr_genestealer C=unit_ork_choppaboy_choppa_default D=unit_ork_deffdread_bigshoota_default O=
o() { O="$O${O:+|}0 $*"; }
horde() { local k=0 p; for p in "$@"; do k=$((k + 1)); [ $((k % 2)) = 1 ] && o spawn $T "$p" || o spawn $H "$p"; done; }
zoom() { o units "$3"; o wait 10; o screen "$1" "$2" 9; o wait 26; o zoom 0.05 7; o wait 20; o measured; o zoom home; o wait 30; }
orks() { for p in "-6 -190" "-6 -198" "-6 -206" "-12 -194" "-12 -202"; do o foes $C "$p" 4; done; for p in "-4 -194" "-4 -204"; do o foes $D "$p" 4; done; }
has() { [[ " ${PARTS:-zoom edge death fight schemes fog} " == *" $1 "* ]]; }
O="300 look -34 -200"
horde "-44 -190" "-44 -199" "-44 -208" "-36 -190" "-36 -199" "-36 -208" "-28 -190" "-28 -199" "-28 -208" "-52 -199"
o wait 160
if has zoom; then
  zoom 1 zoomnow now; zoom 2 zoomsize level=size; zoom 3 zoomonscreen onscreen
  o levels duo:low; o screen 4 duo-standlow 4; o wait 20; o measured; o levels duo:far; o screen 5 duo-standfar 4; o wait 20; o measured; o levels own
fi
if has edge; then   # half of them beyond the picture's edge
  o zoom 0.35; for at in "-34 -184" "-20 -200" "-34 -216"; do o look "$at"; n=${at// /_}; for w in now onscreen; do o units $w; o wait 25; o shot "edge$n-$w"; o wait 10; done; done
  o zoom home; o look -24 -200
fi
o units box
if has death; then for k in far low; do [ $k = far ] && U=$H || U=$T; o levels duo:$k; o film duo-death$k 6 $U 8 4 130 0.5; o wait 14; o fell $U; o wait 110; done; fi
if has fight; then for l in far low; do
  orks; o attackmove "$T*" -12 -198; o attackmove "$H*" -8 -198; o wait 14; o levels duo:$l; o screen "$([ $l = far ] && echo 6 || echo 7)" duo-fight$l 7; o wait 20; o measured
  for n in 1 2; do horde "-28 -192" "-28 -200" "-28 -208" "-36 -196" "-36 -204"; done; o wait 10; orks; o attackmove "$T*" -14 -198; o attackmove "$H*" -12 -198; o wait 20; o film duo-close$l 6 -18,-198 15 7 90 0.8; o wait 130
  horde "-32 -192" "-32 -200" "-32 -208" "-40 -196"; o wait 30
done; fi
if has schemes; then
  o units box; o colours behemoth; o levels duo:low; o spawn $T -70 -198; o spawn $H -70 -206; o wait 50; o film duo-behemothlow 4 -70,-202 12 4 20 0.8; o wait 80
  o colours kraken; o levels duo:far; o spawn $T -70 -214; o spawn $H -70 -222; o wait 50; o film duo-krakenfar 4 -70,-218 12 4 20 0.8; o wait 80; o levels own
fi
if has fog; then   # an enemy's Genestealers: nobody of ours near, then a squad of ours beside them
  o foes $S 92 -100 6; o look 92 -100; for w in now level=low+onscreen; do o units $w; o wait 20; o members 6:$S; o track 6:$S 1; o shot "fog-${w//[=+]/}"; o wait 10; done
  o spawn $T 92 -108; o wait 16; o members 6:$S; o shot seen-levellowonscreen; o units now; o wait 10; o shot seen-now; o wait 12
fi
o units now; o slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-1000} SHOT=3000 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' \
  exec tools/box_away.sh tyr "$OUT" LobbySlots=1:tyr,6:tyr HumanPlayer=true OrderLog=true "PlayerOrders=$O" "$@"
