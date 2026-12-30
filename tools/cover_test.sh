#!/usr/bin/env bash
# Squads behind low walls and in garrisons (plugin/Cover.cs, docs/garrisons.md). Unattended runs through box_away.sh.
#   tools/cover_test.sh match  <pack repo> <out dir> [key=value...]   a whole match on the Labyrinth of Steel, the pack on slots 1 and 3
#   tools/cover_test.sh stock  <pack repo> <out dir> [key=value...]   the same match, nobody plays the pack
#   tools/cover_test.sh staged <pack repo> <out dir> [key=value...]   a player's orders on High Stratum, for a pack on Space Marine rules: one
#       squad of Infiltrators goes behind a wall and out again, a second one takes the same wall; a squad of Intercessors, 29 in
#       this test copy of the pack (the game spawns 21 of them), goes into a garrison and out again; then all Infiltrators die.
#       Pictures: factions/<name>.png close, order_<name>.png the screen
# Read: grep -aE "cover|places for" <out>/factions/factions.log; grep -c "does not exist anymore" <out>/Player.log
# The old behaviour: add StockCover=true.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,11p' "$0"; exit 2; }
MODE=$1 REPO=$(realpath "$2") OUT=$(realpath -m "$3"); shift 3
ID=$(sed -n 's/^ *"id": *"\([a-z0-9]*\)".*/\1/p' "$REPO/pack/pack.json" | head -1)
export PACKS=$REPO
SIX=HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01
case "$MODE" in
  match) EXTRA="{\"scenario\": \"$SIX\"}" exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID,3:$ID" CoverWatch=true "$@" ;;
  stock) EXTRA="{\"scenario\": \"$SIX\"}" FOLLOW=0 exec tools/box_away.sh "$ID" "$OUT" LobbySlots= CoverWatch=true "$@" ;;
  staged) ;;
  *) sed -n '2,11p' "$0"; exit 2 ;;
esac

T=${TMPDIR:-/tmp}/cover-test/$(basename "$OUT")/$(basename "$REPO"); rm -rf "$T"; mkdir -p "$T"; cp -r "$REPO/pack" "$T/"; ln -s "$REPO/out" "$T/out"
/usr/bin/python3 - "$T/pack/units.json" <<'EOF'
import json, re, sys
u = json.loads(re.sub(r'^\s*//.*$', '', open(sys.argv[1]).read(), flags=re.M))
for k in ('unit_spm_intercessor', 'unit_spm_infiltrat'):
    u['stats'].setdefault(k, {})['hp'] = 20   # nobody dies on the way
u['stats']['unit_spm_intercessor']['squad'] = 7
json.dump(u, open(sys.argv[1], 'w'), indent=1)
EOF
export PACKS=$T
S=unit_${ID}_infiltrat_boltcarbine_default B=unit_${ID}_intercessor_boltrifle_default
N=420 ORDERS= WAITS=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || WAITS=$((WAITS + $2)); }
see() { o members "$1" "$2"; o shot "$2"; }
# the wall at 128 61, the garrison at 279 47. #1 is the squad the slot starts with, #2 and #3 are the ones spawned here
o look 128 61; o wait 40; o cover "$S#2" 128 61; o wait 260; see "$S#2" wall_in; o move "$S#2" 100 95; o wait 260; see "$S#2" wall_out
o cover "$S#3" 128 61; o wait 260; see "$S#3" wall_second
o look 279 47; o cover $B 279 47 garrison; o wait 420; see $B garrison_in; o move $B 235 85; o wait 260; see $B garrison_out
o fell $S; o wait 100
PICTURE="1920x1080 medium" SLOT=1 SPEED=${SPEED:-2} FOLLOW=0 SECS=${SECS:-$(((N + WAITS) / 16 + 45))} MAXREAL=${MAXREAL:-900} SHOT=60 \
  EXTRA='{"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}}' \
  exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true "PlayerOrders=$ORDERS" CoverWatch=true SpawnAt=15 "SpawnUnits=$S,$S,$B" "UnitPositions=118;85|138;90|262;75" "$@"
