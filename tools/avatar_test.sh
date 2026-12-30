#!/usr/bin/env bash
# Avatars 2 (docs/avatars-plan.md): the placeholder avatar on the player's own slot. One unattended run through box_away.sh.
#   tools/avatar_test.sh <death guard repo with built out/> <out dir> [key=value...]
# Bought at the headquarters; more orders for one while he is being built, in every tick around the moment he comes out, and while he
# lives; population and upkeep before, during and after; a walk, a fight, his fall; bought again with two orders in one tick.
# Read: grep -E "unit at|PAID|not paid|limit |population|voices dgu: shout.*avatar" <out>/factions/factions.log; <out>/factions/orders.tsv;
# "photo" lines: his clip in every close picture; pictures <out>/factions/{order,walk,fight,falls}_*.png
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
REPO=$1 OUT=$2; shift 2
COPY=${AVATAR_COPY:-$HOME/.cache/dow4-build/avatar-pack-$(basename "$OUT")/dow4-death-guard}
/usr/bin/python3 tools/avatar_pack.py "$REPO" "$COPY"
A=unit_dgu_avatar HQ=bdg_dgu_hq_s1 M=unit_dgu_mortarion SQUAD=unit_dgu_infiltrat_boltcarbine_default
N=300 ORDERS="20 unit $A|280 unit $A"
o() { ORDERS="$ORDERS|$N $*"; N=$((N + 1)); }   # one after the other: each waits for the one before it
o grant 7000 1500; o select $HQ; o wait 40; o shot 1_menu
o produce $A; o wait 4; o unit $A; o produce $A; o wait 90; o unit $A; o shot 2_building
o wait 800; for _ in $(seq 100); do o produce $A; done; o wait 90; o unit $A     # 60 s = 960 ticks after the purchase: he comes out in here
o select $A; o wait 30; o shot 3_lives; o select $HQ; o wait 30; o shot 4_menu_while_he_lives; o produce $A; o wait 90; o unit $A
o select $A; o look 45 165; o move $A 45 175; o wait 60; o photo walk avatar; o wait 60; o shot 5_walks
for x in 35 45 55; do o foes unit_ork_choppaboy_choppa_default $x 140; done; o foes unit_ork_shootaboy_shoota_default 45 130; o attackmove $A 45 145
for i in $(seq 12); do o wait 14; o photo fight_$i avatar; done; o shot 6_fights; o unit $A
o fell $A; for i in $(seq 10); do o photo falls_$i avatar; o wait 6; done; o shot 7_gone; o unit $A; o wait 100; o photo falls_late avatar; o wait 100; o unit $A
o look 14 200
o select $SQUAD; o wait 8; o select $HQ; o wait 32; o shot 8_menu_after; o produce $A 2; o wait 90; o unit $A; o wait 500; o wait 450; o unit $A; o shot 9_back
o produce $M; o wait 90; o unit $M; o wait 800; o unit $M
export PACKS=$COPY
PICTURE="1920x1080 medium" SPEED=1 FOLLOW=0 SECS=${SECS:-300} MAXREAL=1200 SHOT=30 SLOT=1 \
  EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  exec tools/box_away.sh dgu "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" "$@"
