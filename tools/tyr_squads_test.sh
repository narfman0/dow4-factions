#!/usr/bin/env bash
# The Tyranids' Tyrant Guard, Warriors with talons and Carnifex with Crushing Claws the way a player gets them, in one unattended run through box_away.sh: both
# buildings raised, their menus and tooltips, both squads bought and enlarged, their panels and abilities; a Carnifex buys his claws; all of them beside the units
# they could be mistaken for, from the game's own camera; each in a fight, and each falls.
#   tools/tyr_squads_test.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call
# Read: grep -E "player order|price read back|members|USED|buffs|money" <out>/factions/factions.log; pictures factions/order_*.png; films: tools/stage_film.py
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,7p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
G=unit_tyr_tyrant_guard W=unit_tyr_warrior_talons C=unit_tyr_carnifex K=unit_tyr_deffdread_melee
N=100 O="20 list x|60 grant 9000 3000 100 50"
o() { O="$O|$N $*"; N=$((N + 1)); }
buy() {   # building, place, unit, name
  o look "$2" "$3"; o raise "$1" "$2" "$3"; o wait 60; o select "$1"; o wait 40; o shot "menu_$5"; o tips "menu_$5" ProductionOptionsGrid
  o unit "$4"; o slots x; o produce "$4"; o wait 40; o slots x; o shot "queue_$5"; }
panel() { o select "$1"; o wait 40; o shot "panel_$2"; o tips "panel_$2" ActiveAbility; o members "$1"; o conditions "$1"; }
buy bdg_tyr_production3_s1 166 -330 $G guard
buy bdg_tyr_production1_s1 200 -300 $W talons
o wait 560; panel $G guard; panel $W talons
o move $G 112 -296; o move $W 104 -306
for u in $G $W; do for i in 1 2 3 4 5 6; do o veteran $u; done; o wait 30; o upgrade $u upg_tyr_meganob_moremodels; o wait 200; o upgrade $u upg_tyr_meganob_moremodels2; o wait 200; o members $u; done
o select $G; o wait 40; o shot full_guard; o select $W; o wait 40; o shot full_talons
o lookat $G; o wait 200; o buffs $W; o film organism 9 $G 18 6 200 2; o wait 80; o ability $G abi_tyr_guardian_organism self; o wait 40; o buffs $W; o buffs $G; o wait 130
o film surge 7 $W 20 6 200 2; o wait 80; o ability $W abi_tyr_adrenal_surge self; o wait 16; o buffs $W; o move $W 84 -306; o wait 120
# the Carnifex buys his claws
o spawn $C 120 -310; o look 120 -310; o wait 60; o slots x; o upgrade $C upg_tyr_deffdread_melee; o wait 420; o slots x; panel $K claws
# beside the units they could be mistaken for
X=-52; for u in unit_tyr_genestealer unit_tyr_warrior unit_tyr_meganob_kustomshoota_default $W $G $C $K unit_tyr_alphasquiguniq_default unit_tyr_norn_emissary; do
  o spawn $u $X -198; X=$((X + 11)); done
o select none; o look -10 -198; o wait 130; o shot row; o zoom 0.45; o wait 60; o look -30 -198; o wait 30; o shot row_left; o look 12 -198; o wait 30; o shot row_right; o zoom home; o wait 30
o film rowa 5 -28,-198 24 9 180 2; o wait 150; o film rowb 5 14,-198 26 9 180 3; o wait 150
# a fight each, with the squads that were bought; then each falls where no enemy is left
fight() {   # unit, name, foes...
  local u=$1 n=$2; shift 2; o look 114 -300; o move "$u" 104 -300; o arrive "$u" 104 -300 8; for f in "$@"; do o foes "$f" 122 -300 4; done
  o film "fight$n" 16 "$u" 22 9 200 3; o wait 50; o attackmove "$u" 122 -300; o wait 420; o members "$u"; o move "$u" 96 -300; o wait 260; o lookat "$u"; o wait 30
  o film "fall$n" 12 "$u" 20 8 200 3; o wait 30; o fell "$u"; o wait 260; }
fight $W talons unit_ork_shootaboy_shoota_default unit_ork_choppaboy_choppa_default
fight $G guard unit_ork_shootaboy_shoota_default unit_ork_choppaboy_choppa_default
fight $K claws unit_ork_deffdread_bigshoota_default unit_ork_choppaboy_choppa_default
o slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' OVERRIDE=1 \
  exec tools/box_away.sh tyr "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true Census=true "PlayerOrders=$O" "$@"
