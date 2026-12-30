#!/usr/bin/env bash
# The matches of the Tau Empire's faction pass (docs/passes/tau.md): one unattended run each, through box_away.sh. Tau on slot 1 of the
# AdmTest map (a Mechanicus pack can sit on the local slot only there).
#   tools/pass_test_tau.sh film|panels|ai|final <pack repo with built out/> <out dir> [key=value...]      DRY=1: print the call, run nothing
#   film    every new, swapped and kept ability once, by order; then /usr/bin/python3 tools/ability_film.py <out> <folder>
#           "unit film NN ability done: ... started by the game 1 times" per scene; NEVER ORDERED or 0 times = fault
#   panels  every unit and both commanders selected, their ability tooltips read, wargear menus open, research menus, three stratagems
#   ai      the computer player with every unit and enemies beside them: grep 'ability log\|ability uses' <out>/factions/factions.log
#   final   short: battlesuits' jump and Markerlights filmed, both Hammerheads, Target Lock's weapons, the Piranha's speed, the other two stratagems, menus
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,10p' "$0"; exit 2; }
WHAT=$1 PACKS=$(realpath "$2") OUT=$3; shift 3
export PACKS
FIRE=unit_tau_skivanguard_radium_default PATH_=unit_tau_skiranger_galvrifle_default KROOT=unit_tau_sicarian_blades_default
VESPID=unit_tau_electropriest_gauntlets_default CRISIS=unit_tau_kastelan_incencomb_default KROOTOX=unit_tau_katabreach_hvyarcrifle_default
BROAD=unit_tau_katadestroy_gravcannon_default PIRANHA=unit_tau_ironstrider_cognisauto_default SKYRAY=unit_tau_dunecrawler_eradicbeamer_default
HAMMER=unit_tau_skorpius_belleroscannon_default RAIL=unit_tau_skorpius_ferrumitecannon RIPTIDE=unit_tau_knightcastellan_standard_default
DRONE=unit_tau_datasmith_standard_default CRISISL=unit_tau_kastelan_hvyphosphor COM=unit_tau_commander ETH=unit_tau_ethereal
CHOPPA=unit_ork_choppaboy_choppa_default SHOOTA=unit_ork_shootaboy_shoota_default DREAD=unit_ork_deffdread_bigshoota_default
ALL="$FIRE $PATH_ $KROOT $VESPID $CRISIS $KROOTOX $BROAD $PIRANHA $SKYRAY $HAMMER $RIPTIDE $DRONE"
E=upg_tau_tchnoarchuniq M=upg_tau_skimarshaluniq
join() { local IFS=,; echo "$*"; }
N=400 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + ${S:-6})); }
extra() { echo "{\"scenario\": \"HiveCity_Manufactorum_Custom_AdmTest_6P\", \"untilFinished\": false, \"difficulty\": {\"1\": $1, \"2\": 0, \"3\": 0, \"4\": $2, \"5\": 0, \"6\": 0}}"; }
# only the film needs the looks; two runs at low fit side by side on the other machine. Speed, SLOW and the end: plugin/Pace.cs
if [ "$WHAT" = film ]; then Q=medium; else Q=low; fi
export PICTURE="${PICTURE:-1920x1080 $Q}" SLOT=1 FOLLOW=0
run() { if [ "${DRY:-0}" = 1 ]; then printf '%q ' env SPEED="$SPEED" SLOW="${SLOW:-}" SECS="$SECS" MAXREAL="$MAXREAL" SHOT="$SHOT" SLOT=1 EXTRA="$EXTRA" tools/box_away.sh tau "$OUT" "$@"; echo; else tools/box_away.sh tau "$OUT" "$@"; fi; }

case $WHAT in
film)
  F=; f() { F="$F${F:+|}$1=$2=$3"; }
  f $FIRE "" "abi_tau_photon_grenades>self"
  f $PATH_ "" "abi_tau_markerlights>self"
  f $VESPID vespid "abi_tau_diving_strike>30"
  f $CRISIS crisis_suit_flamer "abi_tau_jet_pack_jump>30"
  f $KROOTOX krootox "abi_tau_trample>26"
  f $BROAD broadside "abi_tau_braced_fire>self"
  f $PIRANHA piranha "abi_tau_hit_and_run>self"
  f $SKYRAY sky_ray "abi_tau_missile_salvo>self"
  f $HAMMER hammerhead_ion "abi_tau_skorpius_disruptormissile_attack>enemy"
  f $RIPTIDE riptide "abi_tau_knightcastellan_plasmadecimator_supercharged_attack>enemy"
  f $RIPTIDE riptide "abi_tau_knightcastellan_shieldbreakermissile>enemy"
  f $ETH ethereal "abi_tau_tchnoarchuniq_electricity>self>${E}_electricity>$FIRE+$CRISIS"
  f $ETH ethereal "abi_tau_tchnoarchuniq_overload>self>${E}_overload>$FIRE+$CRISIS"
  export SPEED=5 SECS=${SECS:-560} MAXREAL=1100 SHOT=60 EXTRA; EXTRA=$(extra 0 0)
  run HumanPlayer=true AbilityLog=true OrderLog=true SpawnSlot=1 "SpawnPos=-32;-198" SpawnAt=20 \
    "SpawnUnits=$(join $FIRE $PATH_ $VESPID $CRISIS $KROOTOX $BROAD $PIRANHA $SKYRAY $HAMMER $RIPTIDE $ETH $ETH)" \
    "UnitFilm=$F" "UnitFilmFoes=$(join $CHOPPA $SHOOTA $DREAD)" "$@" ;;
panels)
  S=2 o grant 9000 5000 300; S=2 o grant 9000 5000 300
  S=4 o upgrade $ETH#1 ${E}_electricity; S=4 o upgrade $ETH#2 ${E}_overload; S=4 o upgrade $COM#1 ${M}_aurabuff; S=4 o upgrade $COM#2 ${M}_modelincrease
  S=4 o members $CRISIS; S=200 o upgrade $CRISIS upg_tau_kastelan_protocol_protector; S=4 o members $CRISIS
  for u in $ALL $COM#1 $COM#2 $ETH#1 $ETH#2; do
    n=${u#unit_tau_}; n=${n%_default}; n=${n//#/}
    S=20 o select $u; S=6 o shot "$n"; S=6 o tips "$n" ActiveAbility
  done
  for u in $FIRE $PATH_ $CRISIS $BROAD $SKYRAY $HAMMER $COM $ETH; do n=${u#unit_tau_}; S=100 o menu $u "menu_${n%_default}"; done
  export SPEED=5 SECS=${SECS:-$((N / 16 + 120))} MAXREAL=1000 SHOT=60 EXTRA; EXTRA=$(extra 0 0)
  run HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" SelectMoney=true SpawnSlot=1 SpawnAt=15 "SpawnUnits=$(join $ALL $COM $COM $ETH $ETH)" \
    "SpawnPos=110;-300" Stratagems=strat_adm_attack_radbombard,strat_adm_buff_electricity,strat_adm_buff_shroud \
    SpawnStructures=bdg_tau_production1_s1,bdg_tau_production2_s1,bdg_tau_production3_s1,bdg_tau_pylon_s1 \
    SelectShots=bdg_tau_production1,bdg_tau_production2,bdg_tau_production3,bdg_tau_pylon,bdg_tau_hq "$@" ;;
ai)
  S=30 o grant 9000 5000 300; S=10 o upgrade $ETH#1 ${E}_electricity; S=10 o upgrade $ETH#2 ${E}_overload
  export SPEED=${SPEED:-3} SECS=${SECS:-600} MAXREAL=900 SHOT=30 EXTRA; EXTRA=$(extra 4 2)
  run AbilityLog=true RichSlot=1 "PlayerOrders=$ORDERS" SpawnSlot=1 "SpawnPos=110;-300" SpawnAt=20 "SpawnUnits=$(join $ALL $ETH $ETH)" \
    EnemySlot=4 EnemyAt=55 "EnemyPos=110;-250" "EnemyUnits=$(join $CHOPPA $CHOPPA $SHOOTA $SHOOTA $CHOPPA $DREAD $SHOOTA $CHOPPA $DREAD $CHOPPA $SHOOTA $CHOPPA)" "$@" ;;
final)
  # filmed first: the jump of the battlesuits and the Markerlights ("damage taken: slot 4 ... x1.15" in the log); the orders start after it
  N=1400
  S=10 o grant 9000 5000 300; S=20 o select $HAMMER; S=6 o shot hammer_ion; S=20 o select $RAIL; S=6 o shot hammer_rail
  S=10 o members $HAMMER hammer_ion_model; S=10 o members $RAIL hammer_rail_model
  S=10 o members $CRISISL; S=200 o upgrade $CRISISL upg_tau_kastelan_protocol_protector; S=20 o members $CRISISL
  S=4 o track $PIRANHA 14; S=112 o move $PIRANHA 20 -198; S=4 o ability $PIRANHA abi_tau_hit_and_run self; S=112 o move $PIRANHA -32 -198
  for b in hq production1 listeningpost powergenerator turretsmall; do S=100 o menu bdg_tau_$b "menu_$b"; done
  export SPEED=5 SECS=${SECS:-300} MAXREAL=700 SHOT=30 EXTRA; EXTRA=$(extra 0 0)
  run HumanPlayer=true AbilityLog=true OrderLog=true "PlayerOrders=$ORDERS" SelectMoney=true SpawnSlot=1 SpawnAt=15 "SpawnUnits=$(join $HAMMER $RAIL $COM $CRISIS $CRISISL $PATH_ $PIRANHA)" \
    "SpawnPos=-32;-198" "UnitFilm=$CRISIS=crisis_suit_flamer=abi_tau_jet_pack_jump>30|$PATH_==abi_tau_markerlights>self" "UnitFilmFoes=$(join $CHOPPA $SHOOTA $DREAD)" \
    Stratagems=strat_adm_reinforce_fortification,strat_adm_knight_castellan SpawnStructures=bdg_tau_production1_s1,bdg_tau_listeningpost_s1,bdg_tau_powergenerator_s1 "$@" ;;
*) sed -n '2,10p' "$0"; exit 2 ;;
esac
