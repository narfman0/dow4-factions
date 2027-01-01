#!/usr/bin/env bash
# Do a pack's tanks still fit where they drive, at the heights its mapping.json gives them now? One unattended run through box_away.sh, slot 1 by orders, 3 to 4 minutes.
#   tools/size_drive.sh <pack repo with built out/> <out dir> [key=value...]        WHAT=out: the factory only   DRY=1: print the orders, run nothing
# Out of the factory, through a passage 20 m wide with a second hull and a squad, two of the largest sent to one spot, each hull selected (its ring),
# a squad that boards and leaves, and the two hulls firing at Orks. Pictures: <out>/factions/order_*.png; what moved where: orders.tsv, "track" and "exits" lines in factions.log.
# The Guard has its own, older test: size_test.sh.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,7p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2; export PACKS=$REPO
read -r ID DONOR < <(/usr/bin/python3 -c "
import json,re,sys
d=json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M));print(d['id'],d['donor'])" "$REPO/pack/pack.json")
U=unit_$ID
# FIRST, LAST: what the factory makes. BIG, SECOND: what is set down. Other units with the same models, so that "#1" always means the one meant
case $DONOR in
SpaceMarine) FIRST=${U}_gladiator_reaper_default LAST=${U}_repulsorexec_plasmainci_default BIG=${U}_repulsorexec_lasdestroyer SECOND=${U}_gladiator_valiant MEN=${U}_intercessor_boltrifle_default; HULLS="$BIG $SECOND ${U}_invictor_twinautocannon" ;;
Ork)         FIRST=${U}_deffdread_bigshoota_default LAST=${U}_gunwagon_kannon_default BIG=${U}_gunwagon_killkannon SECOND=${U}_deffdread_megablasta MEN=${U}_choppaboy_choppa_default; HULLS="$BIG $SECOND" ;;
*)           FIRST=${U}_dunecrawler_eradicbeamer_default LAST=${U}_skorpius_ferrumitecannon BIG=${U}_skorpius_belleroscannon_default SECOND=${U}_dunecrawler_daedalus MEN=${U}_skivanguard_radium_default; HULLS="$BIG $SECOND $([ "$ID" != tau ] || echo ${U}_commander)" ;;
esac
STAGE=s1; [ "$DONOR" != SpaceMarine ] || STAGE=s2     # the Space Marines' hall makes tanks only when it has been upgraded
PLANTS="production2 production3"
CARRIER=${CARRIER-$(/usr/bin/python3 -c "
import json,re,sys
u=json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M)).get('extra',{})
print(next((k for k in u if re.search('rhino|devilfish|chimera',k)),''))" "$REPO/pack/units.json")}
[ -z "$CARRIER" ] || HULLS="$HULLS $CARRIER"
N=100 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
shots() { local n=$1 u=$2 c=$3 g=$4 i; for i in $(seq "$c"); do o lookat "$u"; o shot "${n}_$i"; o wait "$g"; done; }
o grant 9000 6000 500 50; o grant 9000 6000 500 50; o look 0 160; o exits 120
x=-52; for p in $PLANTS; do o raise "bdg_${ID}_${p}_$STAGE" $x 160; x=$((x + 104)); done; o wait 40; o list
# 1. out of the factory, first: the hulls set down later fill the population limit. Which building makes it is the game's choice
o produce "$FIRST"; o due "$FIRST" 2; shots out_first "$FIRST#1" 5 16; o produce "$LAST"; o due "$LAST" 2; shots out_last "$LAST#1" 6 16; o move "$FIRST#1" -40 215; o move "$LAST#1" 50 215; o wait 120
if [ "${WHAT:-all}" != out ]; then
# 2. the passage north of the base, 20 m wide
o spawn "$BIG" 0 150; o spawn "$SECOND" -8 166; o spawn "$MEN" 10 166; o wait 30; o look 0 140; o shot pass_0
o move "$BIG#1" 0 60; o move "$SECOND#1" -6 72; o move "$MEN*" 8 72; shots pass "$BIG#1" 8 24
# 3. two of them to one spot
o spawn "$BIG" -14 60; o wait 20; o move "$BIG#1" 0 40; o move "$BIG#2" 0 40; o wait 140; o lookat "$BIG#2"; o shot two_big
# 4. rings
i=0; for u in $HULLS; do o spawn "$u" $((-40 + i * 20)) 205; i=$((i + 1)); done; o wait 60
i=0; for u in $HULLS; do o look $((-40 + i * 20)) 205; n=1; [ "$u" != "$BIG" ] || n=3; [ "$u" != "$SECOND" ] || n=2; o select "$u#$n"; o wait 6; o shot "ring_${u#"$U"_}"; i=$((i + 1)); done; o select none
# 5. boarding
if [ -n "$CARRIER" ]; then
  o spawn "$CARRIER" 0 185; o spawn "$MEN" -22 185; o wait 60; o move "$MEN*" -22 185; o wait 60; o board "$MEN*" "$CARRIER#2"; shots board "$CARRIER#2" 3 40; o reserve 1
  o ability "$CARRIER#2" "abi_${ID}_unload" self; o wait 60; o lookat "$CARRIER#2"; o shot board_out; o reserve 1
fi
# 6. shots: do they start at the barrels?
o look 60 170; o spawn "$BIG" 60 150; o spawn "$SECOND" 76 150; for x in 54 62 70 78; do o foes unit_ork_choppaboy_choppa_default $x 186; done; o wait 10
for i in 1 2 3 4 5 6 7 8; do o shot "fire_$i"; o wait 7; done
fi
o list; o wait 20
[ "${DRY:-0}" != 1 ] || { echo "$ORDERS" | tr '|' '\n'; exit 0; }
PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SHOT=600 SECS=1500 MAXREAL=${MAXREAL:-700} SLOT=1 \
  EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true ReserveLog=1 "PlayerOrders=$ORDERS" "$@"
