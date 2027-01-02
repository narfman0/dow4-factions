#!/usr/bin/env bash
# Buildings that show what they do (plugin/Stages.cs, Work.cs, Extras.cs "work"), filmed: an unattended match through box_away.sh.
#   tools/work_test.sh film <out dir> <votann repo>     the Hearthkyn hall built, idle, a squad, the upgrade, a walker, destroyed; close and with the game's own camera
#   tools/work_test.sh odd <out dir> <votann repo>      given up and destroyed half built, looked away and back, saved and loaded half built and while it makes something
#   tools/work_test.sh light <out dir> <votann repo>    saved while the gate stands open, loaded: the light goes out with the gate
#   tools/work_test.sh making <out dir> <votann repo>  HOUSE=production2: looked away and back, saved and loaded while the upgraded building makes something
#   tools/work_test.sh lift <out dir> <votann repo>     HOUSE=production2: saved while the tank comes up behind the shut gate, loaded
#   tools/work_test.sh tables <out dir> <votann repo>   a squad made under each pack/effects_<a-e>.json, if there are any: for choosing effects
#   tools/work_test.sh guns <out dir> <votann repo>     Sentry Gun and Bulwark Emplacement fire to both sides
#   tools/work_test.sh usual <out dir> <votann repo>    Forge, Armoury and Hearthhold at work side by side, the game's own camera
#   tools/work_test.sh many <out dir> <votann repo>     eight halls at work, and eight gates opening: what the effects cost a frame (log: blink, work)
#   tools/work_test.sh builds <out dir> <votann repo>   every building that can stand anywhere, one after the other: built (HOUSE="production2 hq ..." for some of them only), then an
#                                                       upgrade or research of its own
#   tools/work_test.sh points | post <out> <votann repo>  a Seam Tap and a Core Generator beside it | the Prospect Marker taken, raised twice
#   tools/work_test.sh sites <out dir> <votann repo>    eight building sites at once: what their sparks cost a frame (log: blink), and the joints (log: work, stages)
#   tools/work_test.sh replay <out dir> <votann repo>   a hall built, making and upgraded, recorded with all of it drawn and replayed with OwnEffects=false: same battle? (determinism.sh)
# Any pack on Space Marine rules can stand in the Votann's place: the ids in the orders take the pack's own.
# Films: tools/stage_film.py <out dir> <film.mp4>. Log: grep -aE "player order|stages|work|effects|frames|doors" <out dir>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,19p' "$0"; exit 2; }
WHAT=$1 OUT=$2; shift 2
ID=$(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]+'/pack/pack.json').read(),flags=re.M))['id'])" "$1")
N=100 ORDERS= SHOT_N=0
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
B=bdg_vot_production1 CON=con_vot_production1_s1 SQUAD=unit_vot_intercessor_boltrifle_default WALKER=unit_vot_invictor_incendium_default UP=upg_vot_production1_upgrade1
X=-150 Y=40 L="-146 46" DIR=225
# HOUSE=production2 (odd, lift, many, replay): the Forge in place of the Muster Hall, with a tank for the squad; HOUSE=production3, hq likewise
case ${HOUSE:-production1} in
production2) SQUAD=unit_vot_gladiator_reaper_default WALKER=unit_vot_dreadnoughtrdm_onsgatling_default FAR="56 33 250 4" ;;
production3) SQUAD=unit_vot_terminator_stormbolter_default WALKER=unit_vot_dreadnoughtrdm_onsgatling_default FAR="50 29 250 4" ;;
hq) SQUAD=unit_vot_infiltrat_boltcarbine_default WALKER=$SQUAD FAR="62 36 250 6" ;;
esac
[ "$WHAT" = builds ] || [ -z "${HOUSE:-}" ] || { B=bdg_vot_$HOUSE CON=con_vot_${HOUSE}_s1 UP=upg_vot_${HOUSE}_upgrade1; }
near() { o film "$1" "$2" $X,$Y ${FAR:-${3:-33} ${4:-19} 250 ${5:-2.5}}; }                                                # the gate looks down the game's screen
case $WHAT in
film)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o grant 9000 3000; o site $CON; o build $CON $X $Y $DIR; o wait 2; near built 24; o wait 420
  near idle 5; o wait 110
  o grant 9000 3000; o produce 1:$SQUAD; o wait 8; near squad 24; o wait 440
  o grant 9000 3000; o produce 1:$SQUAD; o wait 60; o screen 2 usual-squad 20; o wait 380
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
  o grant 9000 3000; o produce 1:$SQUAD 2; o wait 120; o look 60 -300; o wait 100; o look $L; o wait 12; o shot make_back; o save x; o wait 80; o shot make_saved; o load x; o wait 20; o look $L; near made 12; o wait 60; o shot make_loaded; o wait 260 ;;
light)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s1 $X $Y 1 $DIR; o wait 60; o grant 9000 3000; o produce 1:$SQUAD 2; o due $SQUAD 0.2; near open 3; o wait 24; o save x; o wait 40; o load x; o wait 10; o look $L; near after-load 16; o wait 300 ;;
builds)
  FAR=
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look 60 -300; for h in production1_s2 production2_s2 production3_s2 researchcenter_s1 powergenerator_s1; do o raise bdg_vot_$h $((${K:=-210})) 130 1 $DIR; K=$((K + 24)); [ $K != -162 ] || K=-90; done; o wait 60      # (what the others need; not on the headquarters at -142,123)
  far() { case $1 in hq) D="66 38 250 7" ;; production*|redep*) D="54 31 250 4" ;; research*) D="52 30 250 6" ;; turretsmall) D="22 13 250 1" ;; *) D="32 18 250 3" ;; esac; }
  for h in ${HOUSE:-production2 production3 researchcenter redeployment turretlarge turretsmall hq}; do         # (the headquarters last: "raze" takes the oldest, the player's own)
    far $h; FAR=$D; s=${h}_s1; c=$s; case $h in turret*) s=${h}_base_s1; c=$s ;; esac
    o look $L; o grant 9000 3000; o site con_vot_$c; o build con_vot_$c $X $Y $DIR; o wait 2; near "built-$h" ${BUILT:-26}; o wait 560
    o grant 9000 3000; o list; case $h in
      production2|production3) o upgrade bdg_vot_$s upg_vot_${h}_upgrade1; o wait 10; near "upgrade-$h" 8; o wait 260; s=${h}_s2; o raze bdg_vot_$s; o wait 30 ;;             # (the one raised at the start, then this one; a new one for what needs it)
      researchcenter) o raze bdg_vot_$s; o wait 30 ;;      # (without the wait both orders hit the same building, and the next one goes up inside this one)
      hq) continue ;;
    esac; o raze bdg_vot_$s; o wait 260; case $s in *_s2|researchcenter*) o raise bdg_vot_$s -210 130 1 $DIR; o wait 20 ;; esac
  done ;;
guns)
  MAP=DesertWasteland_DeepDesert_mp_4P_01      # the Sentry Gun and the Bulwark Emplacement fire at squads to one side, then to the other
  F=unit_ork_choppaboy_choppa_default
  o look -150 50; o raise bdg_vot_turretsmall_base_s1 -160 40 1 $DIR; o raise bdg_vot_turretlarge_base_s1 -138 40 1 $DIR; o wait 60
  o foes $F -175 8 3; o film guns-left 9 -149,38 40 22 250 3; o wait 200; o foes $F -118 12 3; o film guns-right 9 -149,38 40 22 250 3; o wait 200 ;;
usual)
  MAP=DesertWasteland_DeepDesert_mp_4P_01      # Forge, Armoury and headquarters beside each other, with the game's own camera: idle, all three at work, their units coming out; then the largest tank close up
  T=unit_vot_repulsorexec_plasmainci_default
  o look -150 50; o raise bdg_vot_production2_s2 -150 40 1 $DIR; o raise bdg_vot_production3_s2 -186 40 1 $DIR; o raise bdg_vot_hq_s1 -114 40 1 $DIR; o wait 100
  o grant 9000 3000; o grant 9000 3000; o produce 1:$T; o produce 1:unit_vot_terminator_stormbolter_default; o produce 1:unit_vot_infiltrat_boltcarbine_default; o screen 1 usual-work 14; o measured
  o due $T 4; o screen 2 usual-out 14; o measured; o wait 200
  o grant 9000 3000; o produce 1:$T; o due $T 0.3; o film forge-hekaton 9 -150,40 40 23 250 4; o wait 300 ;;
points)
  MAP=DesertWasteland_DeepDesert_mp_4P_01      # a power node taken before the Orks come, a generator beside it
  S=unit_vot_intercessor_boltrifle_default P2="13.1 -82.9"
  o grant 9000 3000; for p in "13 -76" "8 -80" "18 -80"; do o spawn $S $p; done; o look $P2; o wait 10
  o capture "$S#1" $P2; o wait 60; o film built-tap 20 "${P2/ /,}" 34 19 250 4; o wait 360
  o build con_vot_powergenerator_s1 2.6 -96.3 0; o wait 2; o film built-generator 16 2.6,-96.3 32 18 250 3; o wait 300 ;;
post)
  MAP=DesertWasteland_DeepDesert_mp_4P_01      # a requisition point taken, the post bought on it (an upgrade of the neutral point, so with the stock id), then its 2nd and 3rd tier
  S=unit_vot_intercessor_boltrifle_default R="-114.7 -24.8"
  for h in production1_s2 production2_s2 production3_s2; do o raise bdg_vot_$h $((${K:=-210})) 130 1 $DIR; K=$((K + 24)); [ $K != -162 ] || K=-90; done
  o grant 9000 3000; for p in "-112 -18" "-118 -18"; do o spawn $S $p; done; o look $R; o wait 10; o capture "$S#1" $R; o capture "$S#2" $R; o wait 200
  o grant 9000 3000; o upgrade bdg_com_requisition_s1 upg_spm_listeningpost; o film built-post 14 "${R/ /,}" 32 18 250 3; o wait 260
  for t in 1 2; do o grant 9000 3000; o upgrade bdg_vot_listeningpost_s$t upg_vot_listeningpost_upgrade$t; o wait 4; o film post-tier$((t + 1)) 30 "${R/ /,}" 32 18 250 4; o wait 500; done ;;
making)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s2 $X $Y 1 $DIR; o wait 60; o grant 9000 3000; o produce 1:$SQUAD 2; o wait 60; near making 6; o wait 130; o look 60 -300; o wait 100; o look $L; o wait 12; o shot make_back; o save x; o wait 40; o load x; o wait 10; o look $L; near made 12; o wait 40; o shot make_loaded; o wait 260 ;;
lift)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s2 $X $Y 1 $DIR; o wait 60; o grant 9000 3000; o exits 60; o produce 1:$SQUAD; o due $SQUAD 0.2; near before 2; o wait 28; o save x; o wait 40; o load x; o wait 4; o look $L; o exits 30; near after-load 12; o wait 300 ;;
tables)
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  o look $L; o raise ${B}_s1 $X $Y 1 $DIR; o wait 60
  for t in a b c d e; do
    [ -e "$1/pack/effects_$t.json" ] || continue
    o own table $t; o grant 9000 3000; o produce 1:$SQUAD; o due $SQUAD 4; near "make-$t" 8; o wait 190
    o produce 1:$SQUAD; o due $SQUAD 4; o screen $((++SHOT_N)) "usual-$t" 8; o wait 190
  done ;;
many)
  MAP=HiveCity_HighStratum_mp_2p_01
  o look 10 175; for p in "10 175" "31 175" "10 202" "31 148" "-11 202" "-11 175" "10 148" "-11 148"; do o raise ${B}_s2 $p 1 180; done; o wait 150
  # Compared within a third of a second ("blink"): windows with and without the work some seconds apart swing by up to 10 ms, whatever else the machine does (2027-01-01, five
  # runs). The joints posed for it come on top: the log's "work: ... buildings posed a frame". Walkers: for a squad the game sends a gunship over every hall.
  for r in 1 2 3; do o grant 9000 3000; o produce "1:$WALKER" '*'; o wait 4; o blink making-$r 12; o wait 4; o measured; [ $r != 1 ] || o shot eight; o cancel $WALKER all; o wait 4; done
  for r in 1 2 3 4; do o grant 9000 3000; o produce "1:$WALKER" '*'; o wait 4; o due $WALKER 2.9; o blink gates-$r 2.8; o wait 4; o measured; o hit $WALKER 99999 99; o wait 60; done ;;
sites)
  MAP=HiveCity_HighStratum_mp_2p_01
  o look 10 175; P="10,175 34,175 10,202 34,148 -14,202 -14,175 10,148 -14,148"
  for p in $P; do o grant 9000 3000; o build $CON ${p/,/ } 180; done; o wait 30; o blink sites-1 12; o wait 4; o measured; o shot sites; o slots; o wait 500; o slots ;;
replay)
  OUT=$(realpath -m "$OUT"); V=$(realpath "$1"); P=$OUT/installed/packs/$ID
  mkdir -p "$P/models"; cp build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$OUT/installed/"
  rsync -a "$V/pack/" "$P/"; cp "$V"/out/models/bld_* "$P/models/"                             # determinism.sh itself leaves the models out, and then nothing is drawn
  export STEPS=H TICKS=1700 MAP=DesertWasteland_DeepDesert_mp_4P_01 DONORS="SpaceMarine AdeptusMechanicus Ork" PACK1=$ID PACK2=tau PACK3=dke EXTRA=tyr PICTURE="1280x720 medium"
  export GRANT="20 grant 9000 3000" REC="Census=true" REP="General.OwnEffects=false" NEED="StartConstruction StartProduction StartUpgrade" DONE="build produce upgrade"
  export ORDERS="30 look $L|40 build $CON $X $Y $DIR|420 produce $SQUAD 2|1000 upgrade ${B}_s1 $UP|1250 produce $WALKER"
  if [ "${HOUSE:-production1}" != production1 ]; then                # larger buildings and tanks take longer
    export TICKS=3000 GRANT="20 grant 20000 9000" ORDERS="30 look $L|40 build $CON $X $Y $DIR|800 upgrade ${B}_s1 $UP|1500 produce 1:$SQUAD|2200 produce 1:$WALKER"
  fi
  ORDERS=${ORDERS//_vot_/_${ID}_}; exec tools/determinism.sh "$OUT" ;;
*) echo "film, odd, light, lift, making, tables, builds, points, post, guns, usual, many, sites or replay, not '$WHAT'" >&2; exit 2 ;;
esac
export FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=1500 MAXREAL=${MAXREAL:-890} SLOT=1 PICTURE="${PICTURE:-1920x1080 medium}"     # at the lowest effects quality there are no effects
export EXTRA='{"untilFinished": false, "scenario": "'$MAP'", "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
PACKS=$(realpath "$1"); export PACKS; shift
exec tools/box_away.sh "$ID" "$OUT" LobbySlots=1:$ID HumanPlayer=true Census=true "PlayerOrders=${ORDERS//_vot_/_${ID}_}" "$@"
