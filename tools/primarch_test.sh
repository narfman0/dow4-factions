#!/usr/bin/env bash
# Avatars 1b (docs/avatars-plan.md): the primarch beside the commander on the player's own slot. Each call is one unattended run through box_away.sh.
#   tools/primarch_test.sh player <pack id> <primarch> <commander> <pack repo> <out dir>  the lobby by clicks, both bought, the primarch falls and is bought again
#   tools/primarch_test.sh start <pack id> <primarch> <commander> <pack repo> <out dir>   30 s: who is on whose hero list (slot 1 a person, slot 3 a computer)
#   LEFT=1 ... start ...                                                       the lobby by clicks, with the primarch left over as slot 1's choice
#   tools/primarch_test.sh ai <pack id> <primarch> <commander> <pack repo> <out dir>      a whole match, computer players only, the pack on slots 1 and 3
# Read: grep -E "lobby|battle slot|primarch|PAID|heroes at|player order" <out>/factions/factions.log; pictures <out>/factions/{click,order}_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# = 6 ] || { sed -n '2,8p' "$0"; exit 2; }
KIND=$1 ID=$2 P=unit_$2_$3 C=unit_$2_$4 HQ=bdg_$2_hq_s1 SQUAD=unit_$2_infiltrat_boltcarbine_default; export PACKS=$5; OUT=$6
DUEL=HiveCity_HighStratum_mp_2p_01 SIX=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01   # slot 1 (and 3) are Space Marines there, as the packs want
case $KIND in
  player)
    ORDERS="20 list x|40 heroes x|50 select $HQ|60 grant 3000 500|100 shot 1_menu|110 produce $C|111 wait 24|112 produce $P|113 wait 40|114 shot 2_bought|115 heroes x"
    ORDERS="$ORDERS|116 move $C 0 190|117 move $P 45 190|118 wait 160|119 select $HQ|120 wait 40|121 heroes x|122 shot 3_both"
    # the menu is filled when a building is selected, not when a hero falls: select something else first
    ORDERS="$ORDERS|123 fell $P|124 wait 24|125 heroes x|126 select $SQUAD|127 wait 8|128 select $HQ|129 wait 32|130 shot 4_fallen|131 produce $P|132 wait 40|133 heroes x|134 wait 760|135 heroes x|136 wait 24|137 shot 5_back"
    ORDERS="$ORDERS|138 fell $P|139 fell $C|140 wait 24|141 heroes x|142 select $SQUAD|143 wait 8|144 select $HQ|145 wait 32|146 shot 6_both_down"
    PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=${SECS:-260} MAXREAL=1000 SHOT=20 EXTRA="{\"scenario\": \"$DUEL\", \"fast\": false, \"untilFinished\": false, \"difficulty\": {\"2\": 0}}" \
      exec tools/box_away.sh "$ID" "$OUT" LobbySlots= "LobbyClicks=1:$ID,1:list,1:left=$P,1:refresh" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" ;;
  start)
    LOBBY=("LobbySlots=1:$ID,3:$ID") FAST=true
    [ "${LEFT:-0}" = 0 ] || { LOBBY=("LobbySlots=3:$ID" "LobbyClicks=1:$ID,1:left=$P"); FAST=false; }
    PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=30 MAXREAL=700 SHOT=10 EXTRA="{\"scenario\": \"$SIX\", \"fast\": $FAST, \"untilFinished\": false}" \
      exec tools/box_away.sh "$ID" "$OUT" "${LOBBY[@]}" HumanPlayer=true "PlayerOrders=40 heroes x|50 select $HQ|60 grant 3000 500|100 shot 1_menu" ;;
  ai)
    EXTRA="{\"scenario\": \"$SIX\"}" exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID,3:$ID" ;;
  *) echo "player, start or ai, not '$KIND'" >&2; exit 2 ;;
esac
