#!/usr/bin/env bash
# A squad that units.json "offers" puts on sale, the way a player gets it, in one unattended run through box_away.sh: its building raised, the build menu and
# the tooltips, bought (money before and after), its panel, then filmed: each ability by order, a walk and a fight, both with the very squad that was bought;
# last another squad of the kind loses most of its health, is brought up to strength by the reinforcement button, and a commander joins it by his own button.
#   tools/sale_test.sh <pack id> <pack repo> <out dir> <unit> <model> <commander> [ability>target ...]      DRY=1 prints the call
#   tools/sale_test.sh csm ../dow4-chaos ~/x/flamer-csm infernus_pyreblaster plague_marine lord "unfeeling_march>self" "general_grenade_throw>enemy"
# Packs on Space Marine rules (slot 1 of the duel map is theirs). AT=<bdg stem> the building (default production1_s1), JOIN=<ability stem> his button,
# REGROW=<ticks> waited between the loss and the button (for a squad that heals itself).
# The enemies shoot: Choppa Boyz are upon the squad before a grenade is thrown, and the game drops the order then (FOES=<id>,<id> for others).
# Read: grep -E "price read back|takes the marks|player order|money|USED|unit film|members" <out>/factions/factions.log; the film: tools/sale_film.py <out>
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 6 ] || { sed -n '2,10p' "$0"; exit 2; }
ID=$1 PACKS=$(realpath "$2") OUT=$3 U=unit_$1_$4 M=$5 C=unit_$1_$6; shift 6; export PACKS
B=bdg_${ID}_${AT:-production1_s1} J=abi_${ID}_${JOIN:-termcptuniq_attach_character}
F="$U=$M"; for a in "$@"; do F="$F|$U=$M=abi_${ID}_$a"; done
O="20 list x|60 grant 3000 500|101 look -28 215|102 raise $B -31.75 228.8|103 wait 60|104 select $B|105 wait 40|106 shot menu|107 tips menu ProductionOptionsGrid|108 unit $U|109 slots x|110 produce $U"
O="$O|111 wait 40|112 slots x|113 shot queue|114 wait 260|115 select $U|116 wait 40|117 shot panel|118 tips panel ActiveAbility|119 members $U|120 conditions $U|121 move $U 10 172"
O="$O|${JOINAT:-3000} spawn $U -22 205|3001 look -25 205|3002 move $U* -22 205|3003 wait 400|3003 hurt $U* 0.35|3004 wait 60|3005 members $U|3006 wait ${REGROW:-100}|3007 members $U"
O="$O|3008 ability $U abi_${ID}_general_unit_reinforcement self|3009 wait 500|3010 members $U|3011 ability $C $J $U|3012 wait 100|3013 select $C|3014 wait 40|3015 shot joined|3016 members $C|3017 slots x"
[ "${DRY:-0}" = 0 ] || set -x
PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 MAXREAL=${MAXREAL:-890} SHOT=60 SLOT=1 ALLIES=0 ENEMIES=0 EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true "PlayerOrders=$O" SpawnSlot=1 SpawnAt=75 "SpawnUnits=$C" "SpawnPos=30;140" "UnitPositions=-30;200" \
  EnemySlot=2 "UnitFilm=$F" "UnitFilmFoes=${FOES:-unit_ork_shootaboy_shoota_default,unit_ork_shootaboy_shoota_default}"
