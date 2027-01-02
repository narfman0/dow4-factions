#!/usr/bin/env bash
# The Tyranids' Old One Eye the way a player gets him, in one unattended run through box_away.sh: the Hive Cyst raised, its menu and tooltips, bought; a second one
# refused while he grows and while he lives; his panel; beside the Carnifexes and the Norn Emissary; a charge, a fight, his fall; then he can be bought again.
#   tools/old_one_eye_test.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call
# Read: grep -E "player order|limit|price read back|members|USED|money" <out>/factions/factions.log; pictures factions/order_*.png; films: tools/stage_film.py
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,6p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
U=unit_tyr_old_one_eye B=bdg_tyr_production3_s1
N=100 O="20 list x|60 grant 9000 3000 100 50"
o() { O="$O|$N $*"; N=$((N + 1)); }
o unit $U; o look 150 -315; o raise $B 166 -330; o wait 60; o select $B; o wait 40; o shot menu; o tips menu ProductionOptionsGrid
o slots x; o produce $U; o wait 40; o slots x; o unit $U; o shot queue; o produce $U; o wait 20; o unit $U
o wait 700; o unit $U; o produce $U; o wait 20; o unit $U; o select $B; o wait 40; o shot menu_taken; o tips menu_taken ProductionOptionsGrid
o select $U; o wait 40; o shot panel; o tips panel ActiveAbility; o members $U; o conditions $U
# beside those he could be mistaken for
X=-46; for u in unit_tyr_carnifex unit_tyr_deffdread_melee unit_tyr_norn_emissary; do o spawn $u $X -198; X=$((X + 11)); done
o move $U -13 -198; o arrive $U -13 -198 6; o select none; o look -28 -198; o wait 60; o shot row; o film row 5 -28,-198 24 9 180 2; o wait 150
# charge, fight, fall
o look 114 -300; o move $U 96 -300; o arrive $U 96 -300 8; o foes unit_ork_shootaboy_shoota_default 122 -300 4; o foes unit_ork_deffdread_bigshoota_default 126 -294 4
o film charge 16 $U 22 9 200 3; o wait 50; o ability $U abi_tyr_battering_charge enemy; o wait 60; o attackmove $U 122 -300; o wait 420; o members $U
o move $U 96 -300; o wait 260; o lookat $U; o wait 30; o film fall 12 $U 20 8 200 3; o wait 30; o fell $U; o wait 260
o unit $U; o produce $U; o wait 40; o unit $U; o slots x
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' OVERRIDE=1 \
  exec tools/box_away.sh tyr "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true Census=true "PlayerOrders=$O" "$@"
