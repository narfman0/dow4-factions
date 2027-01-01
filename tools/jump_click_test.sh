#!/usr/bin/env bash
# Jump troops, clicks on transports, places over the bar, vehicle sizes, heavy bolters (docs/small-faults.md, feedback of 2027-01-01). One unattended run, slot 1 by orders.
#   tools/jump_click_test.sh <pack repo with built out/> <out dir> [key=value...]
#   WHAT=jump   any pack with jump troops: three jumps filmed, near, far and from the side (JUMPER=<unit id> when it is neither Space Marine nor Ork rules)
#               FIGHT=<s> of film for the jump among enemies (8)
#               UPGRADE="unit_ID_asintercessor_chainswd_default upg_ID_asintjumppack_chainswd"  the squad on foot buys its jump packs first (Space Marine rules)
#   WHAT=seats  a pack with a transport, Ork rules or a Space Marine Rhino: one mouse click to board, out, in again; the figures over the bar; one jump, not filmed (2 min)
#   WHAT=all    Sisters of Battle (default): that, and a right click with the mouse itself on a Rhino (squad alone; squad and Rhino selected; Rhino full), the
#               vehicles in a row beside infantry, each one selected, and the Retributors firing
# Before the change: OldClick=true JumpHeight=false General.TransportSeats=false, with a pack checkout from before it.
# Read: grep -aE "jump |transport|sign |shots" <out>/factions/factions.log     Film: tools/stage_film.py <out> film.mp4; then delete <out>/factions/*.rgbz
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,12p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2; export PACKS=$REPO
read -r ID DONOR < <(/usr/bin/python3 -c "
import json,re,sys
d=json.loads(re.sub(r',(\s*[}\]])',r'\1',re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M)));print(d['id'],d['donor'])" "$REPO/pack/pack.json")
if [ "$DONOR" = Ork ]; then J=${JUMPER:-unit_${ID}_stormboy_choppa_default} A=abi_${ID}_stormboy_rocketjump FOE=unit_spm_intercessor_boltrifle_default
else J=${JUMPER:-unit_${ID}_asintjumppack_jump} A=abi_${ID}_asintercessor_rocketjump FOE=unit_ork_choppaboy_choppa_default; fi
N=300 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
o grant 9000 6000 300; o look -10 190
if [ "${WHAT:-all}" = all ]; then
  R=unit_${ID}_rhino B=unit_${ID}_intercessor_boltrifle_default C=unit_${ID}_bladeguard_default E=unit_${ID}_eliminator_boltsniper_default
  U="abi_${ID}_unload self"
  o spawn $R -10 190; o spawn $B -32 184; o wait 60; o look -10 190; o wait 30; o shot seats_0
  o mouse $B $R; o wait 260; o reserve 1; o shot seats_1                      # the squad alone, from 20 m
  o spawn $C -32 196; o wait 60; o mouse $C $R both; o wait 260; o reserve 1; o shot seats_2    # the Rhino in the selection too
  o spawn $B -32 172; o wait 60; o mouse $B#2 $R; o wait 50; o shot seats_full; o wait 200; o shot seats_full_beside
  o ability $R $U; o wait 80; o reserve 1; o shot seats_out
  o move $B -60 150; o move $C -60 160; o move $B#2 -60 170; o move $R -60 190; o wait 160
fi
if [ "${WHAT:-all}" = seats ]; then
  if [ "$DONOR" = Ork ]; then R=unit_${ID}_gunwagon_kannon_default B=unit_${ID}_choppaboy_choppa_default; else R=unit_${ID}_rhino B=unit_${ID}_intercessor_boltrifle_default; fi
  o spawn $R -10 190; o spawn $B -32 184; o wait 60; o look -10 190; o wait 30; o shot seats_0
  o mouse $B $R; o wait 260; o reserve 1; o shot seats_1
  o ability $R "abi_${ID}_unload self"; o wait 80; o reserve 1; o shot seats_out
  o mouse $B $R; o wait 260; o reserve 1; o shot seats_again
  o spawn $J -20 176; o wait 90; o ability $J $A 10 176; o wait 150      # one jump, in the log only
else
if [ -n "${UPGRADE:-}" ]; then
  # as a player gets them: the squad on foot buys its jump packs (15 s)
  read -r FOOT UPG <<< "${UPGRADE//ID/$ID}"
  o spawn $FOOT -20 192; o wait 90; o look -12 190; o film upgrade 20 $FOOT 14 4 30 3; o shot foot; o upgrade $FOOT $UPG; o wait 330; o shot packs; o look -5 186
else
  o spawn $J -20 192; o wait 90; o look -5 186
fi
o film jump1 7 $J 22 8 90 6; o wait 60; o ability $J $A 10 184; o wait 130
o wait 450; o film jump2 7 $J 13 4 20 3; o wait 60; o ability $J $A -24 190; o wait 130
o wait 450; o foes $FOE 12 184 2; o film jump3 ${FIGHT:-8} $J 30 12 60 8; o wait 60; o ability $J $A 10 184; o wait $((${FIGHT:-8} * 16 + 22))
fi
if [ "${WHAT:-all}" = all ]; then
  o spawn $E -20 176; o wait 60; o foes $FOE 24 176 2; o foes $FOE 26 184 2; o film guns 12 $E 12 4 60 2; o wait 220
  o move $E -60 120; o wait 60
  V=(unit_${ID}_rhino unit_${ID}_gladiator_reaper_default unit_${ID}_gladiator_valiant unit_${ID}_repulsorexec_plasmainci_default)
  x=-26; for v in "${V[@]:1}"; do o spawn $v $x 186; x=$((x + 14)); done; o spawn $R $x 186; o spawn $C -6 176; o wait 100
  o look -6 184; o film sizes 4 -6,182 34 11 0 3; o wait 90; o shot sizes
  for v in "${V[@]}"; do o select $v; o wait 10; o shot "ring_${v#unit_${ID}_}"; done; o select none
fi
o wait 40
PICTURE="${PICTURE:-1920x1080 medium}" SPEED=${SPEED:-1} FOLLOW=0 SHOT=120 SECS=1500 MAXREAL=${MAXREAL:-700} SLOT=1 \
  EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true ReserveLog=1 "PlayerOrders=$ORDERS" "$@"
