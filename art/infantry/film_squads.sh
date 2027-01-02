#!/usr/bin/env bash
# film_squads.sh <pack> <out dir> "<name>:<unit id>:<kind> ..." [key=value ...]: one match, squad after squad shows what it does: stand, walk, shoot (kind gun), fight hand to hand, leap (kind leap), use an
#   ability (kind cast=<ability id>), blow up (kind bomb: no melee, no healing), fall. Kind beside=<unit id>: stand next to that squad, nothing else; kind fall: only the fall. Films <scene>-<name>; paired moves: SyncFilm=<n> in the run's factions/film_*.jpg.
#   MAP=, AT="x y": another map and the middle of an open place of 60 x 60 m there (default: a hall at night). Then tools/stage_film.py <out dir> <film.mp4>. DRY=1: only the orders.
#   FOESLOT=<n>: whose the enemies are (default 2). On a map for four slot 2 is our ally and nobody fights: 3 there.
#   CLEAR=1: take away what is left of the enemies after every scene, else they kill the next squad before its film. HEAL=<ticks>: how often the squad shown is healed (12; 4 for a man alone).
#   RAZE="<id>#3 <id>#2 <id>": first take down these buildings of ours: near a base the start turrets shoot every enemy before the film sees him (their ids: spawns.tsv of any run, with the pack's word for the donor's).
set -euo pipefail
cd "$(dirname "$0")/../.."; PACK=$(realpath "$1") OUT=$2 LIST=$3; shift 3; ID=$(/usr/bin/python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["id"])' "$PACK/pack/pack.json"); export PACKS=$PACK
FOE=${FOE:-unit_spm_intercessor_boltrifle_default} CLOSE=${CLOSE:-unit_spm_asintercessor_chainswd_default} N=100 W=0 ORDERS= MAP=${MAP:-HiveCity_HighStratum_mp_2p_01} S=0; read -r DX DY <<< "${AT:-44 206}"; DX=$((DX - 44)) DY=$((DY - 206))
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
p() { echo "$((DX + $1)) $((DY + $2))"; }
for t in ${RAZE:-}; do o raze "$t"; done
keep() { for _ in $(seq $(($2 * 12 / ${HEAL:-12}))); do o health "$1" 1; o wait ${HEAL:-12}; done; }          # the squad shown stays on its feet until the others are down
clear() { [ -z "${CLEAR:-}" ] || o fell "${FOESLOT:-2}:$1"; }
falls() {          # a squad that won would be the one that falls, somewhere else, so it goes first; the film needs a moment to start
  [ "$k" = fall ] || { o fell "$u"; o wait 20; }
  o spawn "$u" $(p 60 222); o wait 50; o film "fall-$n" 7 $(p 60 222 | tr ' ' ,) 11 8 60 .6; o wait 26; o fell "$u"; o wait 140; }
for x in $LIST; do IFS=: read -r n u k <<< "$x"; S=$((S + 1))
  if [ "$k" = duel ]; then          # nothing but close combat, three times: the squad wins twice, the third time it is left to its fate
    for i in 1 2 3; do o spawn "$u" $(p 60 222); o wait 40; o lookat "$u"; o style "$u" melee; o foes "$CLOSE" $(p 56 218) ${FOESLOT:-2}; o foes "$CLOSE" $(p 64 218) ${FOESLOT:-2}; o wait 4; o film "duel$i-$n" 9 "$u" 7 3.5 $((30 * i)) 1.1; o attackmove "$u" $(p 58 220); [ $i = 3 ] && o wait 260 || keep "$u" 30; done; o fell "$u"; continue
  fi
  [ "$k" != fall ] || { falls; continue; }
  if [[ "$k" = beside=* ]]; then          # only standing next to another squad, to compare the sizes
    o spawn "$u" $(p 57 222); o spawn "${k#*=}" $(p 63 222); o wait 60; o lookat "$u"; o wait 30; o film "beside-$n" 5 $(p 60 222 | tr " " ,) 9 4 60 1.2; o shot "beside-$n"; o wait 90; o fell "$u"; o fell "${k#*=}"; o wait 100; continue
  fi
  o spawn "$u" $(p 60 222); o wait 50; o lookat "$u"; o wait 30; o film "stand-$n" 4 $(p 60 222 | tr " " ,) 9 4 60 1.2; o shot "stand-$n"; o wait 75
  o film "walk-$n" 6 "$u" 11 6 320 1.2; o move "$u" $(p 46 208); o wait 130; o lookat "$u"
  case $k in
    gun) o foes "$FOE" $(p 46 182) ${FOESLOT:-2}; o wait 4; o film "shoot-$n" 7 "$u" 11 6 40 1.2; o attackmove "$u" $(p 46 204); keep "$u" 24; clear "$FOE";;
    leap) o film "leap-$n" 8 $(p 54 216 | tr " " ,) 27 9 45 4; o wait 16; o ability "$u" abi_${ID}_stormboy_rocketjump $(p 62 224); keep "$u" 24;;
    cast=*) o foes "$FOE" $(p 46 190) ${FOESLOT:-2}; o wait 20; o film "cast-$n" 6 "$u" 8 4 40 1.2; o ability "$u" ${k#cast=} self; keep "$u" 24;;
  esac
  o move "$u" $(p 56 216); o wait 110; o lookat "$u"
  o foes "$CLOSE" $(p 48 206) ${FOESLOT:-2}; o wait 4; [ "$k" != gun ] || o style "$u" melee; o film "melee-$n" 9 "$([ "$k" = bomb ] && p 48 206 | tr " " , || echo "$u")" 11 6 30 1.2; o shot "melee-$n"; o attackmove "$u" $(p 50 209); [ "$k" = bomb ] && o wait 200 || keep "$u" 34; clear "$CLOSE"
  [ "$k" = bomb ] && continue
  falls; done
export PICTURE="${PICTURE:-1920x1080 medium}" FOLLOW=0 SECS=${SECS:-$(((N + W) / 16 + 200))} MAXREAL=${MAXREAL:-1100} SHOT=60 SLOT=1
export EXTRA='{"scenario": "'$MAP'", "untilFinished": false, "difficulty": {"1": 0, "2": 0}}'
[ -z "${DRY:-}" ] || { echo "$ID, $W ticks, ${SECS} s"; echo "$ORDERS" | tr '|' '\n'; exit 0; }
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:"$ID" HumanPlayer=true OrderLog=true Census=true "PlayerOrders=$ORDERS" "$@"
