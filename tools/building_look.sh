#!/usr/bin/env bash
# What can go wrong when a building is drawn in another way (plugin/BuildPerf.cs, docs/building-performance.md), photographed in one match: at the edges of the screen, out of
# view and back, selected, going up, a gun at work, collapsing, in other army colours; and close pictures of thinner models.
#   tools/building_look.sh <pack repo on Space Marine rules> <out dir> [words,words...]     words as in BuildPerf.cs, + between them
#   CLOSE="now variant=half ..." MODELS="bld_hq ..."  the close pictures; COLOURS=<scheme id>
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,6p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2 WAYS=${3:-now,onscreen+plain,thinshadow=shadow,lodgroup=half@60/quarter@130,lodswap=half@60/quarter@130}
ID=$(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['id'])" "$REPO/pack/pack.json")
ORDERS="120 look 12 176"; o() { ORDERS="$ORDERS|0 $*"; }
X=12 Y=176 n=0; SITES=("-34 160" "-62 176" "-58 148" "-34 128" "-8 124" "20 122" "48 122")       # a place of its own for the site of every way
o grant 60000 9000; o raise bdg_${ID}_hq_s1 $X $Y 1 20; o raise bdg_${ID}_production1_s1 -14 176 1 40; o raise bdg_${ID}_production2_s1 38 178 1 200; o raise bdg_${ID}_researchcenter_s1 12 152 1 0
o raise bdg_${ID}_listeningpost_s2 -6 200 1 0; o raise bdg_${ID}_powergenerator_s1 26 198 1 0; o raise bdg_${ID}_redeployment_s1 -30 200 1 0; o raise bdg_${ID}_production3_s1 50 150 1 0; o wait 200
for way in ${CLOSE:-}; do
  o buildings "${way//+/ }"; o wait 20
  for m in ${MODELS:-bld_hq bld_aspect_portal bld_support_portal bld_soul_shrine bld_listening_post_2 bld_generator}; do o photo "close-$m-${way//[^a-z]/}" $m; o wait 6; done
  o shot "view-${way//[^a-z]/}"; o wait 6
done
IFS=, read -ra L <<<"$WAYS"
for way in "${L[@]}"; do
  n=$((n + 1)); w=${way//\//,}; w=${w//+/ }; k=$n-$(tr -dc a-z <<<"${way%%=*}")
  [ -z "${COLOURS:-}" ] || o colours "$COLOURS"
  o buildings "$w"; o look $X $Y; o select none; o wait 24; o shot $k-a-middle
  o look -42 176; o wait 12; o shot $k-b-right; o look 66 176; o wait 12; o shot $k-c-left; o look 12 222; o wait 12; o shot $k-d-above; o look 12 136; o wait 12; o shot $k-e-below
  o look 12 -200; o wait 120; o look $X $Y; o wait 3; o shot $k-f-back; o wait 12
  o select bdg_${ID}_hq_s1; o wait 10; o shot $k-g-selected; o select none
  at=${SITES[$(((n - 1) % 7))]}; o build con_${ID}_production2_s1 $at 90; o look $at; o wait 140; o shot $k-h-site1; o wait 120; o shot $k-i-site2; o wait 120; o shot $k-j-site3
  o look $X $Y; o raise bdg_${ID}_turretsmall_base_s1 20 222 1 0; o foes unit_ork_choppaboy_choppa_default 44 236; o look 20 216; o wait 60; o shot $k-k-gun1; o wait 30; o shot $k-l-gun2; o wait 200
  o raise bdg_${ID}_researchcenter_s1 -6 226 1 0; o wait 60; o raze "bdg_${ID}_researchcenter_s1#2"; o wait 8; o shot $k-m-fall1; o wait 14; o shot $k-n-fall2; o wait 24; o shot $k-o-fall3; o wait 100
done
export PACKS=$REPO SLOT=1 FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=3600 MAXREAL=${MAXREAL:-1800} SHOT=3000 PICTURE="${PICTURE:-1920x1080 medium}"
export EXTRA='{"untilFinished": false, "scenario": "HiveCity_HighStratum_mp_2p_01", "difficulty": {"1": 0, "2": 0}}'
exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID" HumanPlayer=true "PlayerOrders=$ORDERS"
