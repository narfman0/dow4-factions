#!/usr/bin/env bash
# Is the fixed box of every Tyranid unit ([Test] FixedBox, off by itself; plugin/Lod.cs Room, docs/swarm-performance.md) large enough in a match, and is every one of them there when it comes out of the fog?
# One unattended run through box_away.sh: each unit fights Orks and is killed while its points are measured against the box ("units box <model>: ... poses looked at" in
# factions.log, one line a model at the end), then one squad of each stands in the fog as an enemy's until ours are put beside them
# (order_fog*.png; "member" lines: shown or not, on the screen or not).
#   tools/box_test.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call, PARTS="box" or "fog" only one of them
# Before it, without the game: tools/box_check.py <pack repo>
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
U=(termagant hormagaunt rippers genestealer warrior ravener carnifex deffdread_melee biovore trygon norn_emissary tyrant_guard warrior_talons mekboy_standard_default bombsquig_standard_default alphasquiguniq_default
   hivetyrant broodlord swarmlord neurothrope)
C=unit_ork_choppaboy_choppa_default S=unit_ork_shootaboy_shoota_default O="100 look 100 -300"
o() { O="$O|0 $*"; }
has() { [[ " ${PARTS:-box fog} " == *" $1 "* ]]; }
if has box; then
  o units box
  for u in "${U[@]}"; do
    u=unit_tyr_$u; o spawn "$u" 92 -300; o wait 40; o foes $C 112 -300 4; o foes $S 120 -296 4; o attackmove "$u" 110 -300; o wait 190; o fell "$u"; o wait 120
  done
  o units now; o wait 10
fi
if has fog; then   # a place far from both armies' eyes, the enemy's in rows of five, then ours in the middle of them
  X=92 Y=-100 i=0
  for u in "${U[@]}"; do o foes "unit_tyr_$u" $((X - 32 + 16 * (i % 5))) $((Y - 24 + 16 * (i / 5))) 6; i=$((i + 1)); done
  all() { for u in "${U[@]}"; do o members "6:unit_tyr_$u"; done; }
  o look $X $Y; o wait 60; o shot fog0; all
  for p in "-6 -2" "6 -2" "0 8" "-12 6" "12 6" "0 -12"; do o spawn unit_tyr_swarmlord $((X + ${p% *})) $((Y + ${p#* })); done; for k in 1 2 3; do o wait 2; o shot fog$k; done; all; o shot fog4
  o units offscreen; o wait 6; o shot fog5-measured; o units now; o wait 6; o shot fog6
fi
o slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-1000} SHOT=3000 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' \
  exec tools/box_away.sh tyr "$OUT" LobbySlots=1:tyr,6:tyr FixedBox=tyr HumanPlayer=true OrderLog=true DonorWatch=true "PlayerOrders=$O" "$@"
