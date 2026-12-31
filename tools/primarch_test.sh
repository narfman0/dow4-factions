#!/usr/bin/env bash
# Avatars 1b (docs/avatars-plan.md): the primarch beside the commander on the player's own slot. Each call is one unattended run through box_away.sh.
#   tools/primarch_test.sh player <pack id> <primarch> <commander> <pack repo> <out dir>  the lobby by clicks; his button grey, the third production
#                                                    building raised (still grey) and upgraded, both heroes bought, the primarch falls and is bought again
#   tools/primarch_test.sh start <pack id> <primarch> <commander> <pack repo> <out dir>   30 s: who is on whose hero list (slot 1 a person, slot 3 a computer)
#   LEFT=1 ... start ...                                                       the lobby by clicks, with the primarch left over as slot 1's choice
#   tools/primarch_test.sh ai <pack id> <primarch> <commander> <pack repo> <out dir>      a whole match, computer players only, the pack on slots 1 and 3;
#                                                    LEVELS="2 1 2" = how good slots 1, 3 and all the others are (0 very easy ... 4 very hard)
#   tools/primarch_test.sh gifts <pack id> <primarch> <commander> <pack repo> <out dir>   the same match, with 400 requisition and 60 power every 30 s
#                                                    for slots 1 and 3 alike, so that both reach the upgrade soon
# Read: grep -E "lobby|battle slot|primarch|PAID|heroes at|player order" <out>/factions/factions.log; pictures <out>/factions/{click,order}_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# = 6 ] || { sed -n '2,12p' "$0"; exit 2; }
KIND=$1 ID=$2 P=unit_$2_$3 C=unit_$2_$4 HQ=bdg_$2_hq_s1 P3=bdg_$2_production3 UP=upg_$2_production3_upgrade1 SQUAD=unit_$2_infiltrat_boltcarbine_default; export PACKS=$5; OUT=$6
DUEL=HiveCity_HighStratum_mp_2p_01 SIX=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01   # slot 1 (and 3) are Space Marines there, as the packs want
case $KIND in
  player)
    ORDERS="20 list x|40 heroes x|50 select $HQ|60 grant 9000 1500|100 shot 1_menu|101 tips 1_grey ${TIP_PATH:-}"
    # the building alone is not enough, its upgrade is what counts
    ORDERS="$ORDERS|101 look 14 215|102 raise ${P3}_s1 -31.75 228.8|103 wait 60|104 heroes x|105 select $SQUAD|106 wait 8|107 select $HQ|108 wait 32|109 shot 1b_building"
    ORDERS="$ORDERS|109 conditions ${P3}_s1|109 upgrade ${P3}_s1 $UP|109 wait ${UPTICKS:-780}|109 list x|109 heroes x|109 select $SQUAD|109 wait 8|109 select $HQ|109 wait 32|109 shot 1c_upgraded"
    ORDERS="$ORDERS|110 produce $C|111 wait 24|112 produce $P|113 wait 40|114 shot 2_bought|115 heroes x|115 unit $P"
    ORDERS="$ORDERS|116 move $C 0 190|117 move $P 45 190|118 wait 160|119 select $HQ|120 wait 40|121 heroes x|121 unit $P|122 shot 3_both|122 tips 3_there ${TIP_PATH:-}"
    # his own men stand beside him for half a minute: a commander gets up from that, for nothing
    # the menu is filled when a building is selected, not when a hero falls: select something else first
    ORDERS="$ORDERS|123 fell $P|124 wait 24|125 heroes x|126 select $SQUAD|127 wait 8|128 select $HQ|129 wait 32|130 shot 4_fallen|130 move $SQUAD 45 190|130 move $C 47 188|130 wait 700|130 heroes x|130 look 45 190|130 shot 4b_beside|130 look 14 215|130 select $HQ|130 wait 32|131 produce $P|132 wait 40|133 heroes x|134 wait 760|135 heroes x|136 wait 24|137 shot 5_back"
    ORDERS="$ORDERS|138 fell $P|139 fell $C|140 wait 24|141 heroes x|142 select $SQUAD|143 wait 8|144 select $HQ|145 wait 32|146 shot 6_both_down"
    PICTURE="1920x1080 low" FOLLOW=0 MAXREAL=1000 SHOT=60 EXTRA="{\"scenario\": \"$DUEL\", \"fast\": false, \"untilFinished\": false, \"difficulty\": {\"2\": 0}}" \
      exec tools/box_away.sh "$ID" "$OUT" LobbySlots= "LobbyClicks=1:$ID,1:list,1:left=$P,1:refresh" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" ;;
  start)
    LOBBY=("LobbySlots=1:$ID,3:$ID") FAST=true
    [ "${LEFT:-0}" = 0 ] || { LOBBY=("LobbySlots=3:$ID" "LobbyClicks=1:$ID,1:left=$P"); FAST=false; }
    PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=30 MAXREAL=700 SHOT=10 EXTRA="{\"scenario\": \"$SIX\", \"fast\": $FAST, \"untilFinished\": false}" \
      exec tools/box_away.sh "$ID" "$OUT" "${LOBBY[@]}" HumanPlayer=true "PlayerOrders=40 heroes x|50 select $HQ|60 grant 3000 500|100 shot 1_menu" ;;
  ai)
    read -r L1 L3 LX <<< "${LEVELS:-2 1 0}"
    EXTRA="{\"scenario\": \"$SIX\", \"difficulty\": {\"1\": $L1, \"3\": $L3, \"2\": $LX, \"4\": $LX, \"5\": $LX, \"6\": $LX}}" SECS=${SECS:-4500} MAXREAL=${MAXREAL:-1000} exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID,3:$ID" ;;
  gifts)
    read -r L1 L3 LX <<< "${LEVELS:-2 1 2}"; ORDERS=
    for t in $(seq 1 ${GIFTS:-60}); do ORDERS="$ORDERS|$((t * 480)) gift 1 400 60|$((t * 480)) gift 3 400 60"; done
    EXTRA="{\"scenario\": \"$SIX\", \"difficulty\": {\"1\": $L1, \"3\": $L3, \"2\": $LX, \"4\": $LX, \"5\": $LX, \"6\": $LX}}" SECS=${SECS:-2400} MAXREAL=${MAXREAL:-1000} \
      exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID,3:$ID" AbilityLog=true "PlayerOrders=${ORDERS#|}" ;;
  *) echo "player, start, ai or gifts, not '$KIND'" >&2; exit 2 ;;
esac
