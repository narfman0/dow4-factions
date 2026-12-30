#!/usr/bin/env bash
# Transports (docs/transports-plan.md, plugin/Transports.cs): a player's scripted orders for a pack on the Mechanicus rules, slot 1.
# One unattended run through box_away.sh.
#   tools/transport_test.sh <pack repo with built out/> <out dir> [key=value...]          WHAT=tick4: the short script further down
# A squad boards (the order), the Chimera drives off, the button lets it out; the squad boards again by the click itself, a second one
# finds no room, the Chimera is destroyed and throws it out; a squad with a commander attached goes in and out; cavalry stays outside; an Enginseer repairs the Chimera and does not climb in.
# Read: grep -aE "transport|player order|attach at" <out>/factions/factions.log; <out>/factions/orders.tsv
# Pictures: <out>/factions/order_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
export PACKS=$REPO
C=unit_gua_chimera A=unit_gua_skivanguard_radium_default#2 B=unit_gua_skiranger_galvrifle_default H=unit_gua_castellan R=unit_gua_sicarian_blades_default D=unit_gua_datasmith_standard_default
X=104 Y=-270
N=300 ORDERS= W=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }   # one after the other
# WHAT=tick4: letting out on ticks that divide by 4, the ones on which the plugin also reads the reserve. The button's command works 2 ticks
# after its order, a unit that "fell" pushes down is gone 3 ticks later. Wanted for each: the tick, "on its way out: no passenger", never "found in".
out4() { o phase 1 4; o ability $C abi_gua_unload self; o wait 60; o unit $C; o list; }
if [ "${WHAT:-all}" = tick4 ]; then
o look $X $Y; o spawn $C $X $Y; o spawn ${A%#*} $((X - 26)) $Y; o wait 60
o board $A $C; o wait 160; o select $C; o wait 30; o shot 01_inside; o list
out4; o shot 02_button_grey
o board $A $C; o wait 120; o shot 03_inside_again; out4
o fell $C 1; o wait 60; o unit $C
o spawn $C $X $((Y + 5)); o spawn $H $((X - 22)) $((Y + 8)); o wait 60; o attach $H $B; o move $B $((X - 24)) $((Y + 5)); o wait 160
o board $B $C; o wait 160; o select $C; o wait 30; o shot 04_with_commander; out4; o shot 05_button_grey
o board $B $C; o wait 160; o fell $C 1; o wait 60; o unit $C; o select $B; o wait 30; o shot 06_thrown_out_with_commander; o list
else
o look $X $Y; o spawn $C $X $Y; o spawn ${A%#*} $((X - 26)) $Y; o wait 60; o list
o select $C; o wait 30; o shot 01_empty_button_grey
o select $A; o wait 20; o shot 02_squad_outside
o board $A $C; o wait 24; o shot 03_walks; o wait 120; o shot 04_inside
o select $C; o wait 30; o shot 05_button; o tips unload Upgrade; o list
o move $C $((X - 10)) $((Y + 45)); o look $((X - 6)) $((Y + 25)); o wait 50; o shot 06_drives; o wait 150; o look $((X - 10)) $((Y + 45)); o wait 30; o shot 07_there
o ability $C abi_gua_unload self; o wait 16; o shot 08_unloads; o wait 40; o shot 09_out; o list
o select $C; o wait 20; o shot 09b_button_grey_again; o move $A $((X - 30)) $((Y + 50)); o wait 120
o spawn $B $((X - 34)) $((Y + 36)); o wait 60
o rightclick $A $C; o wait 30; o shot 10_click; o wait 130; o rightclick $B#2 $C; o board $B#2 $C; o wait 130; o shot 11_full
o fell $C; o wait 4; o shot 12_destroyed; o wait 24; o shot 13_thrown_out; o select $A; o wait 30; o shot 14_hurt; o list
o move $A $((X + 30)) $((Y + 60)); o spawn $C $X $((Y + 5)); o spawn $H $((X - 22)) $((Y + 8)); o spawn $R $((X + 24)) $((Y + 5)); o look $X $((Y + 8)); o wait 60
o attach $H $B; o move $B $((X - 24)) $((Y + 5)); o wait 160; o shot 15_with_commander
o board $B $C; o wait 160; o select $C; o wait 30; o shot 16_both_inside; o list
o move $C $((X + 8)) $((Y + 30)); o wait 120; o ability $C abi_gua_unload self; o wait 60; o select $B; o wait 30; o shot 17_both_out; o list
o board $R $C; o look $((X + 10)) $((Y + 28)); o wait 200; o shot 18_cavalry_stays; o list
o hurt $C 0.5; o ability $D abi_gua_datasmith_repair $C; o wait 330; o select $C; o wait 20; o shot 18b_repaired_from_outside; o list
o move $C $((X - 20)) $((Y + 50)); o wait 10; o board $B $C; o wait 200; o look $((X - 20)) $((Y + 50)); o wait 20; o select $C; o wait 20; o shot 19_boards_after_a_chase; o ability $C abi_gua_unload self; o wait 60; o shot 20_second_unloading; o list
o board $B $C; o wait 120; o fell $C; o wait 60; o select $B; o wait 20; o shot 21_thrown_out_with_commander; o list
fi
PICTURE="1920x1080 medium" SPEED=${SPEED:-1} FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 60))} MAXREAL=${MAXREAL:-1200} SHOT=60 SLOT=1 \
  EXTRA='{"scenario": "HiveCity_Manufactorum_Custom_AdmTest_6P", "untilFinished": false, "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 0}}' \
  exec tools/box_away.sh gua "$OUT" HumanPlayer=true OrderLog=true AbilityLog=true "PlayerOrders=$ORDERS" "$@"
