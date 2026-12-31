#!/usr/bin/env bash
# Avatars 4 (docs/avatars-plan.md, steps 5 and 6): what the avatar does, and a computer player's altar, in a test copy of the Death Guard (avatar_pack.py --belfry).
#   tools/avatar_rules.sh rules <death guard repo with built out/> <out dir> [key=value...]   by script on a person's slot: Creeping Rot, Death Knell, his
#                       blows on several squads and on a building, no retreat, the blighted ground under friend and foe
#   tools/avatar_rules.sh buildings <repo> <out dir> [key=value...]   how fast he alone brings down a production building and a headquarters, far from every other
#                       unit; at the same time troops of about his price do the same to a second headquarters. Read: grep -a "track tick" factions.log
#   tools/avatar_rules.sh ai <repo> <out dir> [key=value...]   a whole match, computer players only, the pack on slots 1 and 3; LEVELS="3 2 2" = how good
#                       slots 1, 3 and all others are (0 very easy ... 4 very hard); slot 1 gets 400 requisition and 60 power every 30 s,
#                       GIFT="800 120" another sum, GIFTS=0 nothing; PIT=1 the building the altar needs stands from the start
# Read: grep -aE "altar|giant|primarch|ability log|track|hit at" <out>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,10p' "$0"; exit 2; }
KIND=$1 REPO=$(realpath "$2") OUT=$3; shift 3
COPY=${ALTAR_COPY:-$HOME/.cache/dow4-build/avatar-$(basename "$OUT")/dow4-death-guard}
/usr/bin/python3 tools/avatar_pack.py --belfry "$REPO" "$COPY"
export PACKS=$COPY
A=unit_dgu_avatar PM=unit_dgu_intercessor_boltrifle_default POX=unit_dgu_infiltrat_boltcarbine_default FOE=unit_spm_intercessor_boltrifle_default
case $KIND in
rules)
  N=100 ORDERS=; W=0
  o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
  o look 20 175; o spawn $A 0 175; o wait 40; o members $A; o select $A; o wait 30; o shot 1_panel; o tips 1_avatar ActiveAbility
  # Death Knell on a squad on its way, before anybody fights
  o foes $FOE 38 175; o wait 8; o buffs 2:$FOE; o ability $A abi_dgu_death_knell self; o wait 24; o buffs 2:$FOE; o shot 3_knell; o wait 30; o buffs 2:$FOE; o wait 150
  # Creeping Rot alone: a squad of the enemy's 12 m off, then he strikes, several squads at once
  o foes $FOE 22 175; o foes $FOE 24 183; o foes $FOE 24 167; o wait 20; o members 2:$FOE; o track 2:$FOE 12; o attackmove $A 24 175; o wait 200; o members 2:$FOE; o members 2:$FOE#2; o members 2:$FOE#3; o shot 2_strikes; o buffs 2:$FOE
  o wait 100
  # a building of the enemy's
  o raise bdg_spm_production1_s1 45 185 2; o wait 30; o hit 2:bdg_spm_production1_s1 1; o attackmove $A 45 185; o wait 160; o hit 2:bdg_spm_production1_s1 1; o wait 160; o shot 4_building
  # he falls among his own men and the enemy's
  o lookat $A; o wait 20; o spawn $PM 40 178; o wait 60; o hit $PM 1; o hit $A 100000 100; o hit $A 100000 100; o wait 24; o shot 5_falls; o wait 60; o hit $PM 1; o wait 60; o hit $PM 1; o members $PM; o lookat $PM; o shot 6_blight; o wait 330; o members $PM; o shot 7_after
  export PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 100))} MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1
  export EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
  exec tools/box_away.sh dgu "$OUT" LobbySlots=1:dgu HumanPlayer=true OrderLog=true AbilityLog=true "PlayerOrders=$ORDERS" "$@" ;;
buildings)
  N=100 ORDERS=; W=0
  o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
  HQ=bdg_spm_hq_s1 P=bdg_spm_production1_s1 CSM=unit_dgu_asintercessor_chainswd_default LR=unit_dgu_repulsorexec_plasmainci_default
  o raise $P 285 -135 2; o raise $HQ 262 -190 2; o spawn $A 285 -88; o wait 40; o look 285 -110; o select $A; o wait 30; o shot 1_panel; o tips 1_avatar ActiveAbility; o wait 60
  o track 2:$P 60; o attackmove $A 285 -135; o wait 400; o shot 2_production; o look 262 -165; o wait 100
  o track "2:$HQ*" 200; o attackmove $A 262 -190; o raise $HQ -299 -45 2
  for u in $POX $CSM $LR $CSM $POX; do o spawn $u $((-323 + 12 * (N % 5))) 12; done
  for u in $POX $POX#2 $CSM $CSM#2 $LR; do o attackmove $u -299 -45; done
  o wait 330; o shot 3_hq; for i in 1 2 3 4; do o wait 700; done
  export PICTURE="${PICTURE:-1920x1080 low}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 100))} MAXREAL=${MAXREAL:-900} SHOT=60 SLOT=1
  export EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
  exec tools/box_away.sh dgu "$OUT" LobbySlots=1:dgu HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" "$@" ;;
ai)
  read -r L1 L3 LX <<< "${LEVELS:-3 2 2}"; ORDERS=
  for t in $(seq 1 "${GIFTS:-70}"); do ORDERS="$ORDERS|$((t * 480)) gift 1 ${GIFT:-400 60}"; done
  [ "${PIT:-0}" != 1 ] || ORDERS="|300 raise bdg_dgu_production3_s2 -184 130 1$ORDERS"
  EXTRA="{\"scenario\": \"HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01\", \"difficulty\": {\"1\": $L1, \"3\": $L3, \"2\": $LX, \"4\": $LX, \"5\": $LX, \"6\": $LX}}"
  export EXTRA SECS=${SECS:-2400} MAXREAL=${MAXREAL:-1000} PICTURE="${PICTURE:-1280x720 low}"
  exec tools/box_away.sh dgu "$OUT" LobbySlots=1:dgu,3:dgu AbilityLog=true "PlayerOrders=${ORDERS#|}" "$@" ;;
*) echo "rules, buildings or ai, not '$KIND'" >&2; exit 2 ;;
esac
