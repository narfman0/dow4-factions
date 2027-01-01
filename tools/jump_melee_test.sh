#!/usr/bin/env bash
# Jump troops ordered to jump with enemies already upon them, filmed, with the game's own clips in the log ([Test] JumpWatch). One unattended run, slot 1 by orders.
#   tools/jump_melee_test.sh <pack repo with built out/> <out dir> [key=value...]
#   STOCK=1    slot 1 plays the game's own Space Marines: their Assault Intercessors in the same places, by the same orders (any Space Marine pack is named, nobody plays it)
#   ROUNDS=2   SCENES="free away near meet close through"
#     free     nobody near, 30 m                                     away     out of a melee, 30 m           near   out of a melee onto the nearest enemy
#     meet     onto a squad that comes running from 20 m away        close    the same, they are 10 m away   through   30 m, over a melee of another own squad
# Read: grep "jump watch" <out>/factions/factions.log      Film: tools/stage_film.py <out> film.mp4; then delete <out>/factions/*.rgbz
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,8p' "$0"; exit 2; }
REPO=$(realpath "$1") OUT=$2; shift 2; export PACKS=$REPO
read -r ID DONOR < <(/usr/bin/python3 -c "
import json,re,sys
d=json.loads(re.sub(r',(\s*[}\]])',r'\1',re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M)));print(d['id'],d['donor'])" "$REPO/pack/pack.json")
[ "$DONOR" = SpaceMarine ] || { echo "a pack on Space Marine rules is needed" >&2; exit 2; }
W=$ID LOBBY=1:$ID; [ "${STOCK:-0}" = 0 ] || { W=spm; LOBBY=; }
J=${JUMPER:-unit_${W}_asintjumppack_jump} A=abi_${W}_asintercessor_rocketjump FOE=unit_ork_choppaboy_choppa_default
N=300 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
o look -10 190
for r in $(seq "${ROUNDS:-2}"); do
  for k in ${SCENES:-free away near meet close through}; do
    o spawn $J -20 192; o wait 50; o look -8 188
    case $k in
      away|near) o foes $FOE -12 192 2; o foes $FOE -20 200 2; o wait 100 ;;
      meet) o foes $FOE 2 184 2; o foes $FOE 2 192 2 ;;
      through) o spawn unit_${W}_asintercessor_chainswd_default -8 190; o foes $FOE -4 186 2; o foes $FOE -4 192 2; o wait 70 ;;
    esac
    o health $J 1; o film "$k$r" 7 -2,188 32 12 30 6; o wait 24
    [ $k != close ] || { o foes $FOE -9 188 2; o foes $FOE -9 196 2; o wait 4; }
    case $k in free|away|through) o ability $J $A 10 184 ;; *) o ability $J $A enemy ;; esac
    o wait 120; o fell $J; o wait 60
  done
done
o wait 40
PICTURE="${PICTURE:-1280x720 medium}" FOLLOW=0 SHOT=120 SLOT=1 \
  EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  tools/box_away.sh "$ID" "$OUT" "LobbySlots=$LOBBY" HumanPlayer=true OrderLog=true JumpWatch=true "PlayerOrders=$ORDERS" "$@"
