#!/usr/bin/env bash
# Transports (docs/transports-plan.md, plugin/Transports.cs): a player's scripted orders for a pack on the Mechanicus rules, slot 1.
# One unattended run through box_away.sh.
#   tools/transport_test.sh <pack repo with built out/> <out dir> [key=value...]          WHAT=tick4 | save | near: the short scripts further down
#   WHAT=reserve | ai tools/transport_test.sh <dow4-inquisition> <out dir> [key=value...] a pack with a real reserve (Space Marine rules), Land Raider
#       and Razorback made transports in a copy of the pack. reserve: slot 1 has one squad in the Teleportarium (Thunderhawk relay) and others in the Land
#       Raider, by orders; what the reserve bar, the unit bar and the cards show. OldPassengers=true = before the filter. ai: computer players, a squad
#       is put into slot 3's Land Raider while the slot's own reserve works. Read: grep -aE "transport|reserve|bars at" factions.log
#   WHAT=hulls tools/transport_test.sh <pack repo> <out dir> [key=value...]     every hull of the pack that has "transport" in units.json, slot 1 by orders:
#       filled to the last place, one squad too many, out again; whoever has "boards": false is sent too and stays outside. A pack on the Space Marine
#       rules. OTHERS="<repo> ...": more packs, for slots 3 (Space Marine), 4 (Ork), 2 (Mechanicus) of the same match: their hulls are filled and emptied
#       by the test. SWAP=<upgrade>: slot 1's last hull gets it with squads inside (another unit is made of it)
#   WHAT=hold tools/transport_test.sh <pack repo> <out dir> [key=value...]      a hull holds still while a squad walks to it and others are sent to its place,
#       and makes way when nobody is to board. HullsHold=false = as up to 0.8.0. A pack on Space Marine or Ork rules. Read: grep -aE "track tick|transport" factions.log
#   WHAT=holdgone tools/transport_test.sh <any pack repo> <out dir>      the game's own Orks, squads of ten: the hull holds still; it makes way again when the
#       squad that was to board is told to stop, or is killed half way
#   WHAT=stock | stockork | stockoff tools/transport_test.sh <any pack repo> <out dir> [key=value...]   the game's own Space Marines / Orks in slot 1, no pack
#       played: boarding, upgrade with squads inside, save and load, every kind of unit. stockoff: with the switch off, the pack in slot 3, and the game saved
#       as <out>/factions/before.bytes; LOAD=<that file> WHAT=stock ...: loads it first
#   WHAT=drive [OTHERS="<repo> ..."] tools/transport_test.sh <pack repo> <out dir> [key=value...]   only computer players, who load, drive and let out by themselves
# A squad boards (the order), the Chimera drives off, the button lets it out; the squad boards again by the click itself, a second one
# finds no room, the Chimera is destroyed and throws it out; a squad with a commander attached goes in and out; cavalry stays outside; an Enginseer repairs the Chimera and does not climb in.
# Read: grep -aE "transport|player order|attach at" <out>/factions/factions.log; <out>/factions/orders.tsv
# Pictures: <out>/factions/order_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2
export PACKS=$REPO
if [ "${WHAT:-all}" = reserve ] || [ "${WHAT:-all}" = ai ]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/transport_test.XXXXXX"); trap 'rm -rf "$T"' EXIT
  export PACKS=$T/$(basename "$REPO"); mkdir "$PACKS"; cp -rL "$REPO/pack" "$PACKS/pack"; ln -s "$REPO/out" "$PACKS/out"
  /usr/bin/python3 - "$PACKS/pack/units.json" <<'EOF'
import json, re, sys
d = json.loads(re.sub(r"^\s*//.*$", "", open(sys.argv[1]).read(), flags=re.M))
for unit, more in (("repulsorexec", {"transport": {"squads": 2}}), ("gladiator_reaper", {"transport": {"squads": 1}}), ("outrider", {"boards": False})):
    d["stats"].setdefault("unit_spm_" + unit, {}).update(more)
json.dump(d, open(sys.argv[1], "w"), indent=1)
EOF
  L=unit_inq_repulsorexec_plasmainci_default I=unit_inq_intercessor_boltrifle_default S=unit_inq_infiltrat_boltcarbine_default P=unit_inq_bladeguard_default
  G=unit_inq_librarian RELAY=bdg_inq_redeployment_s1 U="abi_inq_unload self" N=100 ORDERS=
  o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
  see() { o wait 24; o reserve 1; o shot "$1"; }
  if [ $WHAT = reserve ]; then
    o grant 9000 3000; o look -125 146; o raise $RELAY -125 172; o spawn $L -108 140; o spawn $I -146 146; o spawn $S -146 134; o spawn $P -146 122; o wait 80; see 01_outside
    o enter $S $RELAY; o wait 240; see 02_one_in_the_reserve
    o board $I $L; o wait 200; see 03_passenger_and_reserve; o select $L; see 04_carrier_selected
    o cardclick $I; o look -60 160; o wait 40; o cardfocus $I; o wait 100; o shot 05_double_click; o look -60 160; o wait 40; o cardfocus $P; o wait 100; o shot 05a_double_click_outside; o look -125 146; o wait 30
    o select $I; o wait 10; o move $I -146 146; o wait 80; o reserve 1; o shot 05b_order_to_a_passenger; o select none
    o board $P $L; o wait 200; see 06_two_squads_inside
    o ability $L $U; o wait 60; see 07_both_out; o cardclick $I
    o board $I $L; o wait 200; see 08_in_again
    o spawn $G -140 128; o wait 40; o attach $G $P; o wait 40; o reserve 1; o board $P $L; o wait 240; see 09_with_commander
    o deploy $S -150 150; o wait 200; see 10_reserve_sent_for; o enter $S $RELAY; o wait 240; see 11_reserve_again
    o enter $L $RELAY; o wait 200; see 12_carrier_sent_to_the_relay
    o ability $L $U; o wait 80; see 13_all_out; o board $I $L; o board $P $L; o wait 240; see 13b_before_saving
    o save x; o wait 80; o load x; o wait 200; o look -125 146; see 13c_loaded; o ability $L $U; o wait 80; see 13d_loaded_and_out
    o board $I $L; o board $P $L; o wait 240; o reserve 1
    o fell $L; o wait 60; see 14_destroyed
    LOBBY=1:inq,3:inq KEYS=(HumanPlayer=true OrderLog=true ReserveLog=1) MORE='"untilFinished": false,'
  else
    for t in $(seq 1 40); do ORDERS="$ORDERS${ORDERS:+|}$((t * 480)) gift 3 500 120"; [ $((t % 4)) != 0 ] || ORDERS="$ORDERS|$((t * 480)) stow 3 real|$((t * 480 + 1)) reserve 3"; done
    ORDERS="800 foes $L 10 145 3|801 foes $I 0 150 3|802 foes $P 0 140 3|803 wait 40|804 stow 3|805 wait 20|806 stow 3|807 wait 20|808 reserve 3|809 foes $I 0 150 3|810 wait 40|811 stow 3 real|812 wait 20|813 reserve 3|$ORDERS"
    LOBBY=1:inq,3:inq KEYS=(ReserveLog=3) MORE= L4=${L4:-2}
  fi
  PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SHOT=60 SECS=${SECS:-1500} MAXREAL=${MAXREAL:-900} SLOT=1 \
    EXTRA="{\"scenario\": \"HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01\", $MORE \"difficulty\": {\"1\": ${L1:-0}, \"2\": ${L1:-0}, \"3\": 4, \"4\": ${L4:-0}, \"5\": ${L4:-0}, \"6\": ${L4:-0}}}" \
    tools/box_away.sh inq "$OUT" "LobbySlots=$LOBBY" "${KEYS[@]}" "PlayerOrders=$ORDERS" "$@"; exit
fi
if [ "${WHAT:-all}" = drive ]; then
  # WHAT=drive: computer players only, everybody of them level LEVEL (4 = Very Hard, 2 = Medium; LEVELS="4 4 1 2 4 4" = slot by slot) and with money every half minute (GIFT="req power", "" = none; STAGE=1: also hulls and squads in their bases, three times; LOADAT=tick: saved then and loaded 5 s later;
  #   PLUS="2520 hurt 2:unit_tau_devilfish 0.35": more orders), the pack in
  #   slot 1, OTHERS in 3, 4 and 2 as with hulls; 5 and 6 and whatever is left are the game's own factions. They buy, load, drive and let out by themselves.
  #   Read: tools/transport_orders.py trips <out>      AiTransports=false = tanks only, General.StockTransports=false = not for the game's own factions
  ID=$(/usr/bin/python3 tools/transport_orders.py id "$REPO") ORDERS= L=${LEVEL:-4}; read -r L1 L2 L3 L4 L5 L6 <<< "${LEVELS:-$L $L $L $L $L $L}"; LOBBY=${FIRST:-1}:$ID
  for r in ${OTHERS:-}; do PACKS="$PACKS $(realpath "$r")"; LOBBY=$LOBBY,$(/usr/bin/python3 tools/transport_orders.py slot "$r"); done
  GIFT=${GIFT-600 120}
  [ -z "$GIFT" ] || for t in $(seq 1 40); do for s in 1 2 3 4 5 6; do ORDERS="$ORDERS${ORDERS:+|}$((t * 480 + s)) gift $s $GIFT"; done; done
  [ -z "${STAGE:-}" ] || ORDERS="$(/usr/bin/python3 tools/transport_orders.py drive "$REPO" ${OTHERS:-})|$ORDERS"
  [ -z "${PLUS:-}" ] || ORDERS="$ORDERS|$PLUS"
  [ -z "${LOADAT:-}" ] || ORDERS="$ORDERS|$LOADAT save x|$((LOADAT + 80)) load x"
  ORDERS=$(tr '|' '\n' <<< "$ORDERS" | sed '/^$/d' | sort -sn | paste -sd'|')   # carried out strictly in turn
  export NOART=${NOART-1} FOLLOW=0 SHOT=120 SECS=${SECS:-1200} MAXREAL=${MAXREAL:-900} SLOT=${FIRST:-1}
  EXTRA="{\"scenario\": \"${MAP:-HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01}\", \"difficulty\": {\"1\": $L1, \"2\": $L2, \"3\": $L3, \"4\": $L4, \"5\": $L5, \"6\": $L6}}" \
    tools/box_away.sh "$ID" "$OUT" "LobbySlots=$LOBBY" AiWatchStock=true ${ORDERS:+"PlayerOrders=$ORDERS"} "$@"; exit
fi
if [ "${WHAT:-all}" = hulls ] || [[ "${WHAT:-all}" == hold* ]] || [[ "${WHAT:-all}" == stock* ]]; then
  T=$(mktemp -d "${TMPDIR:-/tmp}/transport_test.XXXXXX"); trap 'rm -rf "$T"' EXIT
  [ -z "${SWAP:-}" ] || { read -r _ BECOMES _ <<< "$(tools/swap_upgrades.py --becomes "$REPO" "$(/usr/bin/python3 tools/transport_orders.py last "$REPO")" "$SWAP")"; export SWAP BECOMES; }
  ORDERS=$(/usr/bin/python3 tools/transport_orders.py "$WHAT" "$REPO" ${OTHERS:-}) || exit 2
  MAP=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01 ID=$(/usr/bin/python3 tools/transport_orders.py id "$REPO") LOBBY= KEYS=()
  if [ "$WHAT" = hulls ]; then
    LOBBY=1:$ID
    for r in ${OTHERS:-}; do PACKS="$PACKS $(realpath "$r")"; LOBBY=$LOBBY,$(/usr/bin/python3 tools/transport_orders.py slot "$r"); done
  elif [ "$WHAT" = hold ]; then MAP=HiveCity_HighStratum_mp_2p_01 LOBBY=1:$ID
  elif [ "$WHAT" = stockork ] || [ "$WHAT" = holdgone ]; then MAP=HiveCity_Manufactorum_Custom_OrkTest_6P
  elif [ "$WHAT" = stockoff ]; then KEYS=(General.StockTransports=false) LOBBY=3:$ID
  elif [ -n "${LOAD:-}" ]; then
    PACKS=$T/$(basename "$REPO"); mkdir "$PACKS"; cp -rL "$REPO/pack" "$PACKS/pack"; ln -s "$REPO/out" "$PACKS/out"; cp "$LOAD" "$PACKS/pack/before.bytes"
  fi
  PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SHOT=60 SECS=${SECS:-1500} MAXREAL=${MAXREAL:-900} SLOT=1 \
    EXTRA="{\"scenario\": \"$MAP\", \"untilFinished\": false, \"difficulty\": {\"1\": 0, \"2\": 0, \"3\": 0, \"4\": 0, \"5\": 0, \"6\": 0}}" \
    tools/box_away.sh "$ID" "$OUT" "LobbySlots=$LOBBY" HumanPlayer=true OrderLog=true AbilityLog=true "${KEYS[@]}" "PlayerOrders=$ORDERS" "$@"; exit
fi
C=unit_gua_chimera A=unit_gua_skivanguard_radium_default#2 B=unit_gua_skiranger_galvrifle_default H=unit_gua_castellan R=unit_gua_sicarian_blades_default D=unit_gua_datasmith_standard_default
X=104 Y=-270
N=300 ORDERS= W=0
# WHAT=save: a squad with a commander inside, saved, loaded, let out, in again, saved and loaded again, thrown out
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
elif [ "${WHAT:-all}" = near ]; then
# WHAT=near: squads of four sizes set down 0 to 12 m from the outline on all sides, in all four ticks between two looks, ONE order each: every one has to
# get in ("boards" in the log, as often as "orders")
o spawn $C $X $Y; o wait 40; K=0; declare -A HAD=([${A%#*}]=1)
KINDS=(${A%#*} unit_gua_electropriest_gauntlets_default unit_gua_katadestroy_gravcannon_default unit_gua_katabreach_hvyarcrifle_default)
for at in "9 0" "10 9" "0 11" "-8 8" "-12 0" "-9 -9" "0 -13" "10 -10" "10 0" "0 10" "-10 0" "0 -10" "15 0" "0 16" "-17 0" "0 -18"; do
  read -r dx dy <<< "$at"; U=${KINDS[$((K % 4))]}; HAD[$U]=$((${HAD[$U]:-0} + 1)); W0=$U#${HAD[$U]}; [ "${HAD[$U]}" != 1 ] || W0=$U
  o spawn $U $((X + dx)) $((Y + dy)); o wait 24; o phase $((K / 4)) 4; o board $W0 $C; o wait 80; o ability $C abi_gua_unload self; o wait 40; o move $W0 $((X - 50)) $((Y + 50)); o wait 90; K=$((K + 1))
done
elif [ "${WHAT:-all}" = save ]; then
see() { o wait 30; o list; o reserve 1; o shot "$1"; }
o look $X $Y; o spawn $C $X $Y; o spawn $H $((X - 22)) $((Y + 8)); o spawn $B $((X - 24)) $((Y + 5)); o wait 60; o attach $H $B; o wait 40; see 01_outside
o board $B $C; o wait 160; o select $C; see 02_inside; o save x; o wait 80; o keep chimera; o load x; o wait 200; o look $X $Y; o select $C; see 03_loaded
o ability $C abi_gua_unload self; o wait 60; o select $B; see 04_out; o board $B $C; o wait 160; o save x; o wait 80; o load x; o wait 200; o look $X $Y; see 05_loaded_again
o fell $C; o wait 60; o select $B; see 06_thrown_out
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
