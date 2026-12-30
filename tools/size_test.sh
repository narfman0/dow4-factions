#!/usr/bin/env bash
# How big are a pack's tanks beside the game's own? Written for the Imperial Guard (docs/tank-sizes.md); unattended, through box_away.sh, slot 1 of the AdmTest map.
#   tools/size_test.sh pair  <pack repo> <pack repo with the old mapping.json> <out dir>    one picture: old size | Rogal Dorn and Cadians | new size
#   tools/size_test.sh drive <pack repo> <out dir>      out of the factory, squads beside it, a 20 m passage, selected: factions/order_*.png
#   tools/size_test.sh rings <pack repo> <out dir>      every hull and the Rogal Dorn selected in turn: factions/order_ring_*.png
#   tools/size_test.sh film  <pack repo> <out dir>      every hull walks and fires: factions/uf_*.rgbz, then film_strips.py
# "pair" makes a copy of the pack in ~/.cache/dow4-build/size-pair in which <model>_old stands for the old height. DRY=1: print the call, run nothing
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,8p' "$0"; exit 2; }
WHAT=$1 PACKS=$(realpath "$2"); shift 2
RUSS=unit_gua_dunecrawler_eradicbeamer_default VANQ=unit_gua_dunecrawler_neutronlaser BANE=unit_gua_knightcastellan_standard_default DORN=unit_gua_skorpius_ferrumitecannon
MEN=unit_gua_skivanguard_radium_default BASI=unit_gua_skorpius_belleroscannon_default CHIM=unit_gua_chimera HYDRA=unit_gua_dunecrawler_daedalus
CHOPPA=unit_ork_choppaboy_choppa_default DREAD=unit_ork_deffdread_bigshoota_default
export SLOT=1 FOLLOW=0 SHOT=${SHOT:-60} EXTRA='{"scenario": "HiveCity_Manufactorum_Custom_AdmTest_6P", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0}}'
go() { export PACKS PICTURE; if [ "${DRY:-0}" = 1 ]; then printf '%q ' tools/box_away.sh gua "$OUT" "$@"; echo; else tools/box_away.sh gua "$OUT" "$@"; fi; }
join() { local IFS=,; echo "$*"; }

case $WHAT in
pair)
  OLD=$(realpath "$1") OUT=$2; shift 2; T=~/.cache/dow4-build/size-pair; rm -rf "$T"; mkdir -p "$T"; cp -r "$PACKS/pack" "$T/pack"; ln -s "$(realpath "$PACKS/out")" "$T/out"
  /usr/bin/python3 - "$T/pack" "$OLD/pack/mapping.json" <<'P'
import json, sys
d, old = sys.argv[1], json.load(open(sys.argv[2]))
m, u = json.load(open(d + '/mapping.json')), json.load(open(d + '/units.json'))
for name, donor in (('leman_russ', 'unit_adm_dunecrawler_eradicbeamer_default'), ('baneblade', 'unit_adm_knightcastellan_standard_default')):
    short = 'old' + name.replace('_', '')
    m['models'][name + '_old'] = dict(m['models'][name], file=name + '.tyrm', height=old['models'][name]['height'])
    m['units']['gua_%s*' % short] = m['units']['gua_' + short] = name + '_old'
    u['extra']['unit_gua_' + short] = {'donor': donor, 'card': name}
    print(name, 'old', old['models'][name]['height'], 'new', m['models'][name]['height'])
json.dump(m, open(d + '/mapping.json', 'w'), indent=2); json.dump(u, open(d + '/units.json', 'w'), indent=2)
P
  PACKS=$T PICTURE="1920x1080 medium" SPEED=1 SECS=60 MAXREAL=600; export SPEED SECS MAXREAL
  # the first one is where the game's camera looks: the middle of the row; seen from the north (HEAD=180), so the old ones stand left
  go SpawnSlot=1 SpawnAt=6 "SpawnUnits=$(join $DORN $MEN $MEN unit_gua_oldlemanruss unit_gua_oldbaneblade $RUSS $BANE)" \
    "UnitPositions=${AT:-113;-306|122.5;-306|103.5;-306|131;-306|144.5;-306|95;-306|80;-306}" UnitAngle=${ANGLE:-325} \
    "GroupShot=baneblade_old,leman_russ_old,leman_russ,baneblade" GroupShotDistance=${DIST:-1.05} GroupShotPitch=${PITCH:-30} GroupShotHeading=${HEAD:-180} "$@" ;;
drive)
  OUT=$1; shift; N=100 ORDERS=
  o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + ${S:-1})); }
  shots() { local n=$1 u=$2 c=$3 g=$4 i; for i in $(seq "$c"); do o lookat "$u"; o shot "${n}_$i"; o wait "$g"; done; }
  o grant 9000 5000 300; o grant 9000 5000 300; o look 112 -300
  # the Mars Pattern lands with the Baneblade inside; a building that is only raised makes none, so one is put where it stands
  o raise bdg_gua_production3_s1 84 -312; o raise bdg_gua_production4_s1 136 -306; o produce $RUSS; o wait 40; o spawn $BANE 136 -306; o wait 20
  o lookat $BANE; o shot bane_out_0; o move $BANE 112 -272; shots bane_out $BANE 7 24
  # squads and a tank told to stand where it stands (the first squad of the slot is one it starts with)
  o spawn $MEN 100 -290; o spawn $MEN 122 -290; o spawn $VANQ 112 -290; o wait 30; for u in $MEN#2 $MEN#3 $VANQ; do o move $u 112 -270; done; o wait 120
  o select $BANE; o lookat $BANE; o shot together_bane_selected; o select $VANQ; o lookat $VANQ; o shot together_russ_selected; o select none; o photo together_bane baneblade; o photo together_russ leman_russ_vanquisher
  # two super-heavies ordered to one place, by one order
  o spawn $BANE 126 -286; o wait 20; o move $BANE* 118 -290; o wait 150; o lookat $BANE#1; o shot two_banes
  # out of the Motor Pool (40 s to build), then the ring of the game's own Rogal Dorn
  o lookat $RUSS; o shot russ_out_0; o move $RUSS 112 -322; shots russ_out $RUSS 4 16
  o spawn $DORN 100 -330; o wait 30; o select $DORN; o lookat $DORN; o shot dorn_selected
  # the passage at 208,-254, about 20 m wide
  o look 208 -272; o spawn $BANE 208 -284; o spawn $VANQ 200 -292; o spawn $MEN 216 -290; o wait 30; o shot gate_0
  o move $BANE#3 208 -222; o move $VANQ#2 202 -218; o move $MEN#4 214 -218; shots gate $BANE#3 11 24
  # the real thing, if the slot may build it: the Mars Pattern lands and lets its tank out
  o build con_gua_production4_s1 160 -300 0; o wait 700; o look 160 -300; o shot landed; o list
  export SECS=1500 MAXREAL=900; PICTURE=${PICTURE:-1920x1080 low}
  go HumanPlayer=true SpawnSlot=1 "PlayerOrders=$ORDERS" "$@" ;;
rings)
  OUT=$1; shift; N=100 ORDERS= i=0
  o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
  o look 112 -300; for u in $BANE $DORN $RUSS $VANQ $HYDRA $BASI $CHIM; do o spawn $u $((84 + i % 4 * 20)) $((-326 + i / 4 * 26)); i=$((i + 1)); done; o wait 60
  for u in $BANE $DORN $RUSS $VANQ $HYDRA $BASI $CHIM; do o select $u; o lookat $u; o wait 10; o shot ring_$u; done; o list
  export SECS=1500 MAXREAL=900; PICTURE=${PICTURE:-1920x1080 low}
  go HumanPlayer=true SpawnSlot=1 "PlayerOrders=$ORDERS" "$@" ;;
film)
  OUT=$1; shift; F="$RUSS=leman_russ|$BANE=baneblade|$VANQ=leman_russ_vanquisher|$HYDRA=hydra|$BASI=basilisk|$CHIM=chimera"; PICTURE=${PICTURE:-1920x1080 medium}
  go SpawnSlot=1 SpawnAt=6 "SpawnUnits=$(join $RUSS $BANE $VANQ $HYDRA $BASI $CHIM)" "UnitPositions=84;-316|84;-296|72;-330|72;-344|72;-284|88;-344" UnitAngle=90 \
    EnemySlot=4 "UnitFilm=$F" "UnitFilmFoes=$(join $DREAD $CHOPPA $CHOPPA $DREAD)" "$@" ;;
*) sed -n '2,8p' "$0"; exit 2 ;;
esac
