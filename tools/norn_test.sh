#!/usr/bin/env bash
# The Tyranids' Norn Emissary the way a player gets it, in one unattended run through box_away.sh: the Heavy Hive raised, its build menu and
# tooltips, bought, panel, filmed walking, fighting and using its ability; then two more beside a Hive Tyrant and a Ravener Alpha, and one falls.
#   tools/norn_test.sh <pack repo> <out dir> [key=value ...]      DRY=1 prints the call. The film: tools/sale_film.py <out> (the fall: tools/stage_film.py)
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,5p' "$0"; exit 2; }
PACKS=$(realpath "$1") OUT=$2; shift 2; export PACKS
U=unit_tyr_norn_emissary M=norn_emissary B=bdg_tyr_production3_s1
O="20 list x|60 grant 4000 800 100 50|100 unit $U|101 look 150 -315|102 raise $B 166 -330|103 wait 60|104 select $B|105 wait 40|106 shot menu|107 tips menu ProductionOptionsGrid|109 slots x|110 produce $U"
O="$O|111 wait 40|112 slots x|113 shot queue|114 wait 760|115 select $U|116 wait 40|117 shot panel|118 tips panel ActiveAbility|119 members $U|120 conditions $U|121 move $U 104 -300"
O="$O|${THEN:-3600} spawn $U -32 -198|3601 look -28 -198|3602 wait 30|3603 hurt $U#2 0.5|3604 foes unit_ork_shootaboy_shoota_default -16 -198 4|3605 track $U#2 24|3606 film bite 11 $U#2 20 5 200 3|3607 wait 60"
O="$O|3608 ability $U#2 abi_tyr_singular_purpose enemy|3609 wait 220|3610 film fall 13 $U#2 22 6 200 3|3611 wait 90|3612 fell $U#2|3613 wait 230"
O="$O|3620 spawn $U -44 -198|3621 spawn unit_tyr_hivetyrant -34 -198|3622 spawn unit_tyr_trygon -24 -198|3623 spawn unit_tyr_carnifex -15 -198|3624 look -30 -198|3625 wait 60|3626 shot sizes"
O="$O|3627 film rowa 5 -30,-198 27 7 0 3|3628 wait 150|3629 film rowb 5 -30,-198 27 7 180 3|3630 wait 150|3631 slots x"
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"untilFinished": false}' OVERRIDE=1 \
  exec tools/box_away.sh tyr "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true Census=true "PlayerOrders=$O" SpawnSlot=1 SpawnAt=95 SpawnUnits=unit_tyr_hivetyrant "SpawnPos=104;-300" "UnitPositions=120;-312" "UnitFilm=$U=$M|$U=$M=abi_tyr_singular_purpose>enemy" \
  "UnitFilmFoes=${FOES:-unit_ork_deffdread_bigshoota_default,unit_ork_shootaboy_shoota_default,unit_ork_choppaboy_choppa_default}" "$@"
