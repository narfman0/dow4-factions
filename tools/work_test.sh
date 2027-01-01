#!/usr/bin/env bash
# Buildings that show what they do (plugin/Stages.cs, Work.cs, Extras.cs "work"), filmed: an unattended match through box_away.sh.
#   tools/work_test.sh film <out dir> <votann repo>     the Hearthkyn hall built, idle, a squad, the upgrade, a walker, destroyed; close and with the game's own camera
#   tools/work_test.sh odd <out dir> <votann repo>      given up and destroyed half built, looked away and back, saved and loaded half built and while it makes something
#   tools/work_test.sh light <out dir> <votann repo>    saved while the gate stands open, loaded: the light goes out with the gate
#   tools/work_test.sh tables <out dir> <votann repo>   a squad made under each pack/effects_<a-e>.json, if there are any: for choosing effects
#   tools/work_test.sh many <out dir> <votann repo>     eight halls at work: frame time with the work shown and not (OwnEffects) in turns; tools/building_cost.py read <out dir>
#   tools/work_test.sh replay <out dir> <votann repo>   a hall built, making and upgraded, recorded with all of it drawn and replayed with OwnEffects=false: same battle? (determinism.sh)
# Films: tools/stage_film.py <out dir> <film.mp4>. Log: grep -aE "player order|stages|work|effects|frames|doors" <out dir>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,10p' "$0"; exit 2; }
WHAT=$1 OUT=$2; shift 2
N=100 ORDERS= SHOT_N=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
B=bdg_vot_production1 CON=con_vot_production1_s1 SQUAD=unit_vot_intercessor_boltrifle_default WALKER=unit_vot_invictor_incendium_default UP=upg_vot_production1_upgrade1
X=-150 Y=40 L="-146 46" DIR=225
near() { o film "$1" "$2" $X,$Y "${3:-33}" "${4:-19}" 250 "${5:-2.5}"; }                                                # the gate looks down the game's screen
own() { if [ $1 = work ]; then o own on; else o own off; fi; }
case $WHAT in
film)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o grant 9000 3000; o site $CON; o build $CON $X $Y $DIR; o wait 2; near built 24; o wait 420
  near idle 5; o wait 110
  o grant 9000 3000; o produce $SQUAD; o wait 8; near squad 24; o wait 440
  o grant 9000 3000; o produce $SQUAD; o wait 60; o screen 2 usual-squad 20; o wait 380
  o upgrade ${B}_s1 $UP; o wait 10; near upgrade 12; o wait 300; o grant 9000 3000
  o look -86 114; o build $CON -90 108 $DIR; o screen 1 usual-built 24; o wait 420; o upgrade ${B}_s1 $UP; o wait 20; o screen 3 usual-upgrade 8; o wait 220; o look $L; o wait 40
  o produce $WALKER; o due $WALKER 12; near walker 20; o wait 420
  near destroyed 11; o wait 12; o raze ${B}_s2; o wait 260 ;;
odd)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  begin() { o grant 9000 3000; o build $CON $X $Y $DIR; }
  o look $L; begin; o wait 250; near given-up 9; o wait 24; o scrap ${B}_s1; o wait 220
  begin; o wait 250; near destroyed-half 10; o wait 24; o raze ${B}_s1; o wait 300
  begin; o wait 50; o look 60 -300; o wait 60; o look $L; o wait 12; o shot site_back; o save x; o wait 40; o shot site_saved; o load x; o wait 20; o look $L; near loaded 12; o wait 60; o shot site_loaded; o wait 400
  o grant 9000 3000; o produce $SQUAD 2; o wait 120; o look 60 -300; o wait 100; o look $L; o wait 12; o shot make_back; o save x; o wait 80; o shot make_saved; o load x; o wait 20; o look $L; near made 12; o wait 60; o shot make_loaded; o wait 260 ;;
light)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s1 $X $Y 1 $DIR; o wait 60; o grant 9000 3000; o produce $SQUAD 2; o due $SQUAD 0.2; near open 3; o wait 24; o save x; o wait 40; o load x; o wait 10; o look $L; near after-load 16; o wait 300 ;;
tables)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s1 $X $Y 1 $DIR; o wait 60
  for t in a b c d e; do
    [ -e "$1/pack/effects_$t.json" ] || continue
    o own table $t; o grant 9000 3000; o produce $SQUAD; o due $SQUAD 4; near "make-$t" 8; o wait 190
    o produce $SQUAD; o due $SQUAD 4; o screen $((++SHOT_N)) "usual-$t" 8; o wait 190
  done ;;
many)
  MAP=HiveCity_HighStratum_mp_2p_01
  o look 10 175; for p in "10 175" "31 175" "10 202" "31 148" "-11 202" "-11 175" "10 148" "-11 148"; do o raise ${B}_s2 $p 1 180; done; o wait 150
  # "now" = nothing of the work shown, "work" = all of it: read with tools/building_cost.py read <out dir>. Walkers: for a squad the game sends a gunship over every hall.
  # Given up before they are done, so that no crowd gathers in the picture. Two windows a walker, each way first by turns, all at normal speed: right after
  # speed 5 a frame takes some milliseconds longer, and another game on the machine swings by more than the work costs.
  export SPEED=1 MAXREAL=${MAXREAL:-480}
  for r in 1 2 3 4 5 6 7 8 9 10; do
    o grant 9000 3000; o produce "1:$WALKER" '*'
    [ $((r % 2)) = 1 ] && both="now work" || both="work now"
    for w in $both; do own $w; o wait 1; o perf eight-${w}_$r 3; o wait 2; o measured; done
    o cancel $WALKER all; o wait 4
  done
  own work; o grant 9000 3000; o produce "1:$WALKER" '*'; o wait 60; o shot eight
  for w in work now now work; do r=$((r + 1)); own $w; o due $WALKER 3.5; o perf doors-${w}_$r 4; o wait 4; o measured; o hit $WALKER 99999 99; o wait 60; o grant 9000 3000; o produce "1:$WALKER" '*'; done ;;
replay)
  OUT=$(realpath -m "$OUT"); V=$(realpath "$1"); P=$OUT/installed/packs/vot
  mkdir -p "$P/models"; cp build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$OUT/installed/"
  rsync -a "$V/pack/" "$P/"; cp "$V"/out/models/bld_barracks.* "$P/models/"                             # determinism.sh itself leaves the models out, and then nothing is drawn
  export STEPS=H TICKS=1700 MAP=DesertWasteland_DeepDesert_mp_4P_01 DONORS="SpaceMarine AdeptusMechanicus Ork" PACK1=vot PACK2=tau PACK3=dke EXTRA=tyr PICTURE="1280x720 medium"
  export GRANT="20 grant 9000 3000" REC="Census=true" REP="General.OwnEffects=false" NEED="StartConstruction StartProduction StartUpgrade" DONE="build produce upgrade"
  export ORDERS="30 look $L|40 build $CON $X $Y $DIR|420 produce $SQUAD 2|1000 upgrade ${B}_s1 $UP|1250 produce $WALKER"
  exec tools/determinism.sh "$OUT" ;;
*) echo "film, odd, light, tables, many or replay, not '$WHAT'" >&2; exit 2 ;;
esac
export FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=1500 MAXREAL=${MAXREAL:-890} SLOT=1 PICTURE="${PICTURE:-1920x1080 medium}"     # at the lowest effects quality there are no effects
export EXTRA='{"untilFinished": false, "scenario": "'$MAP'", "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
PACKS=$(realpath "$1"); export PACKS; shift
exec tools/box_away.sh vot "$OUT" LobbySlots=1:vot HumanPlayer=true Census=true "PlayerOrders=$ORDERS" "$@"
