#!/usr/bin/env bash
# Does the donor's look ever stay on a pack's unit, wreck or building without the look through the whole scene (docs/swarm-performance.md, "The look is gone")?
# One unattended run through box_away.sh: every vehicle and building named is put up, the camera goes away, it is destroyed there, and the camera comes back to the wreck;
# then the same in full view; then a squad that leaves the view and comes back, is saved and loaded out of view, and is killed.
#   tools/look_test.sh <pack repo> <out dir> [unit_... | bdg_...]... [key=value ...]      DRY=1 prints the call
#   Announce=false General.KeepLooking=true = as up to 0.9.0: the log's "look: ..." lines then say what only that look found
# Read: grep -aE "look: |look through|showed the donor|vehicle falls|remains" <out>/factions/factions.log; pictures <out>/factions/order_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
read -r ID DONOR < <(/usr/bin/python3 -c "import json,re,sys;p=json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M));print(p['id'],p['donor'])" "$PACKS/pack/pack.json")
case $DONOR in
  SpaceMarine) MAP=HiveCity_HighStratum_mp_2p_01 X=-10 Y=190 AX=45 AY=100 SQ=intercessor_boltrifle_default L=(unit_dreadnoughtrdm_onsgatling_default unit_gladiator_reaper_default unit_outrider_standard_default unit_repulsorexec_plasmainci_default bdg_production1_s1) ;;
  AdeptusMechanicus) MAP=HiveCity_Manufactorum_Custom_AdmTest_6P X=100 Y=-300 AX=-40 AY=-300 SQ=skivanguard_radium_default L=(unit_kastelan_incencomb_default unit_dunecrawler_eradicbeamer_default unit_knightcastellan_standard_default unit_ironstrider_cognisauto_default bdg_production1_s1) ;;
  *) MAP=HiveCity_Manufactorum_Custom_OrkTest_6P X=100 Y=-300 AX=-40 AY=-300 SQ=choppaboy_choppa_default L=(unit_deffdread_bigshoota_default unit_deffkopta_rokkit_default unit_gorkanaut_megashoota_default unit_gunwagon_kannon_default bdg_production1_s1) ;;
esac
N=(); while [ $# -gt 0 ] && [[ $1 != *=* ]]; do N+=("$1"); shift; done; [ ${#N[@]} = 0 ] || L=("${N[@]}")
O="100 look $X $Y|0 grant 9000 9000"
o() { O="$O|0 $*"; }
for l in "${L[@]}"; do
  u=${l/_/_${ID}_}; [[ $l != *_${ID}_* ]] || u=$l; s=${u#*_"$ID"_}; s=${s//_/}; s=${s:0:12}
  case $u in bdg_*) up="raise $u $X $Y" down="raze $u" ;; *) up="spawn $u $X $Y" down="fell $u" ;; esac
  for how in away view; do
    o look $X $Y; o $up; o wait 50; o shot "$s-$how-0"; [ $how = view ] || { o look $AX $AY; o wait 30; }
    o "$down"
    o wait 6; o look $X $Y; for k in 1 2 3; do o wait 8; o shot "$s-$how-$k"; done; o wait 180; o shot "$s-$how-4"; o wait 10
  done
done
q=unit_${ID}_$SQ
o look $X $Y; o spawn $q $X $Y; o wait 40; o look $AX $AY; o wait 40; o save x; o wait 90; o load x; o wait 60; o look $X $Y; o wait 6; o shot loaded-1; o wait 80; o shot loaded-2
o look $AX $AY; o wait 60; o look $X $Y; o wait 6; o shot back; o fell $q; o wait 10; o shot dead; o wait 100; o slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=3000 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false}" \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true DonorWatch=true "PlayerOrders=$O" "$@"
