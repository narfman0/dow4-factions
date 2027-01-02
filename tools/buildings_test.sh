#!/usr/bin/env bash
# Every building of a pack going up, at work and letting its largest unit out, filmed: an unattended match through box_away.sh. For packs on Space Marine or Ork rules.
#   tools/buildings_test.sh halls <out dir> <pack repo>     one after the other, close: built, a squad, the largest unit (HOUSE="production1 hq" for some only)
#   tools/buildings_test.sh rest <out dir> <pack repo>      the buildings that make nothing, in two groups; the research; power node and post taken and raised; the small turret's missiles
#   tools/buildings_test.sh pack <out dir> <pack repo>      the short film of a whole pack: halls together, their largest units, headquarters, the others, post
#   tools/buildings_test.sh points <out dir> <pack repo>    only power node, post with its tiers going up, research close, generator, the small turret and its missiles
#   tools/buildings_test.sh turret <out dir> <pack repo>    Space Marine rules: only the small turret going up and its upgrade to missiles, from start to end; that again with the game's own camera
#   tools/buildings_test.sh drop <out dir> <pack repo>      Space Marine rules: a squad out of the reserve by drop pod, and the small turret's upgrade to missiles
#   tools/buildings_test.sh pod <out dir> <pack repo>       Space Marine rules: three drop pods, each filmed from the sky to the shut pod, every 1/60 s a picture; the log counts the frames that show the game's own (donor watch: pod)
#   tools/buildings_test.sh many <out dir> <pack repo>      eight buildings (HOUSE) at work and eight opening: what it costs a frame (log: blink, work)
#   tools/buildings_test.sh replay <out dir> <pack repo>    a battle recorded with all of it drawn, replayed with OwnEffects=false: the same? (determinism.sh)   POD=1: two drop pods, replayed with the game's own falling
# Films: tools/stage_film.py <out dir> <film.mp4>. The Votann have a script of their own with more cases (work_test.sh).
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,15p' "$0"; exit 2; }
WHAT=$1 OUT=$(realpath -m "$2") REPO=$(realpath "$3"); shift 3
read -r ID ORK HERO < <(python3 - "$REPO/pack/pack.json" <<'P'
import json, re, sys
k = json.loads(re.sub(r"^\s*//.*$", "", open(sys.argv[1], encoding="utf-8").read(), flags=re.M))
h = (k.get("heroes") or [""])[0]
print(k["id"], int("Ork" in json.dumps([k.get(x) for x in ("donor", "faction", "base", "rides")])), h if isinstance(h, str) else h.get("unit") or h.get("id"))
P
)
N=100 ORDERS= S=0 MAP=DesertWasteland_DeepDesert_mp_4P_01
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
rich() { o grant 9000 3000 100; }
b() { echo "bdg_${ID}_$1"; }; con() { echo "con_${ID}_$1"; }; u() { echo "unit_${ID}_$1"; }
# building: its site (ticks), camera (distance height aim), a squad, its largest unit
if [ "$ORK" = 1 ]; then
  HALLS="production1 production2 production3 squighut hq"
  data() { case $1 in
    production1) T=560 CAM="46 30 4" SQUAD=choppaboy_choppa_default BIG=meganob_kustomshoota_default ;;
    production2) T=560 CAM="50 32 4" SQUAD=beastboy_choppa_default BIG=squighogboy_standard_default ;;
    production3) T=640 CAM="54 34 5" SQUAD=deffdread_bigshoota_default BIG=gunwagon_kannon_default ;;
    squighut) T=420 CAM="40 26 3" SQUAD= BIG=bombsquig_standard_default ;;
    hq) T=900 CAM="80 48 9" SQUAD=choppaboy_choppa_default BIG=bloodthirster ;; esac; }
  GROUP1="powergenerator_s1 workshop_s1 banner_s1" GROUP2="mekgun gorkanaut_s1 squighut_s1" STUDY=res_${ID}_boost_meleedamage_1 POST=ork NODE=
else
  HALLS="production1 production2 production3 hq"
  data() { case $1 in
    production1) T=480 CAM="46 30 4" SQUAD=intercessor_boltrifle_default BIG=invictor_incendium_default ;;
    production2) T=620 CAM="54 34 4" SQUAD=gladiator_reaper_default BIG=repulsorexec_plasmainci_default ;;
    production3) T=620 CAM="50 32 4" SQUAD=terminator_stormbolter_default BIG=dreadnoughtrdm_onsgatling_default ;;
    hq) T=900 CAM="72 44 7" SQUAD=infiltrat_boltcarbine_default BIG=${HERO#unit_${ID}_} ;; esac; }
  GROUP1="redeployment_s1 researchcenter_s1 powergenerator_s1" GROUP2="turretlarge_base_s1 turretsmall_base_s1" STUDY=res_${ID}_resistance_meleedamage_1 POST=spm NODE=1
fi
X=-150 Y=40 DIR=225 HEAD=250 STEP=18
near() { o film "$1" "$2" $X,$Y $3 $4 $HEAD $5; }                       # name seconds distance height aim
before() {                                                              # what the others need to be allowed, out of sight
  local k=-210 h; o look 60 -300
  for h in $([ "$ORK" = 1 ] && echo "production1_s1 production2_s1 production3_s1 workshop_s1" || echo "production1_s2 production2_s2 production3_s2 researchcenter_s1"); do o raise "$(b $h)" $k 130 1 $DIR; k=$((k + 24)); [ $k != -162 ] || k=-90; done
  o wait 60
}
hall() {                                                                # one building close: going up, a squad, its largest unit
  data $1; local s N2=2; X=-150 Y=40 HEAD=250; [ $1 != hq ] || { X=-90 Y=108; }
  o look $X $((Y + 4)); rich; o site "$(con ${1}_s1)"; o build "$(con ${1}_s1)" $X $Y $DIR; o wait 2; near "$1-built" $((T / 16)) $CAM; o wait $((T + 40))
  [ $1 != squighut ] || N2=1
  s=$(b ${1}_s1); if [ "$ORK" = 0 ] && [ $1 != hq ]; then rich; o upgrade $s upg_${ID}_${1}_upgrade1; o wait 8; near "$1-upgrade" 5 $CAM; o wait 380; s=$(b ${1}_s2); fi
  for q in $SQUAD $BIG; do rich; o produce "1:$(u $q)"; o due "$(u $q)" 5; near "$1-${q%%_*}" 13 $CAM; o wait 300; done
  S=$((S + 1)); rich; o produce "1:$(u $BIG)"; o due "$(u $BIG)" 4; o screen $S "usual-$1" 9; o wait 220
  [ $1 = hq ] || { o raze "$s#$N2"; o wait 220; }
}
group() {                                                               # several at once: group <name> <seconds> <distance height aim> <id>...
  local n=$1 t=$2 cam=$3 k=0 at i; shift 3
  X=-150 Y=40 HEAD=250; o look $X $((Y + 4)); for i in "$@"; do rich; done; for i in "$@"; do o site "$(con $i)"; done; near "$n" $t $cam       # (the film first: a small one stands within seconds)
  for i in "$@"; do at=$((X - STEP * ($# - 1) / 2 + STEP * k)); o build "$(con $i)" $at $((Y - STEP * ($# - 1) / 2 + STEP * k)) $DIR; [ "$ORK" = 0 ] || o wait 6; k=$((k + 1)); done      # (the wait: two builders sent in one frame, only the second goes)
  o wait $((t * 16 + 60))
}
crew() { [ "$ORK" = 0 ] || for i in 1 2 3; do o spawn $(u gretchin_blasta_default) $((X + 20 + 4 * i)) $((Y + 24 - 4 * i)); done; }    # Ork rules: a builder for each, one leaves his site when he is sent to the next
clear() { local i; for i in "$@"; do o raze "$(b $i)"; done; o wait 220; }
R="-114.7 -24.8" P="13.1 -82.9" Q=$(u $([ "$ORK" = 1 ] && echo choppaboy_choppa_default || echo intercessor_boltrifle_default))
taken() {                                                               # first thing of all, before the others have them: a requisition point, and a power node (filmed as it goes up)
  local p; for p in "-112 -18" "-118 -18"; do o spawn $Q $p; done; [ -z "$NODE" ] || for p in "13 -76" "8 -80" "18 -80"; do o spawn $Q $p; done
  o look $R; o wait 10; o capture "$Q#1" $R; o capture "$Q#2" $R; [ -z "$NODE" ] || { o capture "$Q#3" $P; o look $P; o wait 30; o film node-built ${1:-18} "${P/ /,}" 36 22 250 4; o wait 330; }; o wait 120
}
post() {                                                                # the next tier glows on the old one for 40-50 s (ticks of each rule set below), then stands up within 4 s: filmed apart
  local t at; o look $R; o wait 20
  rich; o upgrade bdg_com_requisition_s1 upg_${POST}_listeningpost; o film post-built 18 "${R/ /,}" 34 21 250 3; o wait 300
  for t in 1 2; do rich; o upgrade "$(b listeningpost_s$t)" upg_${ID}_listeningpost_upgrade$t; o wait 4; o film post-work$((t + 1)) 6 "${R/ /,}" 34 21 250 4
    at=$([ "$ORK" = 1 ] && echo 690 || echo $((440 + 160 * t))); o wait $((at - 4)); o film post-tier$((t + 1)) 12 "${R/ /,}" 34 21 250 4; o wait 230; done
}
missiles() {                                                            # the small turret's upgrade, on the one at X Y; the two that stand at the start have to be gone (bare), else one of them gets it, out of the picture
  rich; near missiles 22 24 15 2; o upgrade "$(b turretsmall_base_s1)" upg_${ID}_turretsmall_twinlastalon; o wait 460
}
bare() { o raze "$(b turretsmall_base_s1)#2"; o raze "$(b turretsmall_base_s1)#1"; o wait 120; }
study() { rich; o research $STUDY; o wait 10; near study 8 "$1" "$2" "$3"; o wait 200; }
case $WHAT in
halls) before; for h in ${HOUSE:-$HALLS}; do hall $h; done ;;
rest)
  taken; before; post; o raze "$(b $([ "$ORK" = 1 ] && echo workshop || echo researchcenter)_s1)"; o wait 120
  STEP=18; X=-150 Y=40; crew; group others-built 34 "76 48 4" $GROUP1; study 76 48 4; clear $GROUP1; [ -z "$NODE" ] || bare; group guns-built 26 "52 33 3" $GROUP2; [ -z "$NODE" ] || { X=-141 Y=49; missiles; } ;;
points)
  taken; before; post; X=-66 Y=130; o look $X $((Y + 4)); study 46 30 4
  [ -z "$NODE" ] || { X=-150 Y=40; bare; group generator-built 16 "32 18 3" powergenerator_s1; clear powergenerator_s1; group turret-built 14 "24 15 2" turretsmall_base_s1; missiles; } ;;
turret) before; X=-150 Y=40; o look $X $((Y + 4)); bare; group turret-built 14 "24 15 2" turretsmall_base_s1; missiles
  rich; o raise "$(b turretsmall_base_s1)" -128 40 1 $DIR; o look -128 44; o wait 40; o upgrade "$(b turretsmall_base_s1)" upg_${ID}_turretsmall_twinlastalon; o screen 1 usual-upgrade 18; o wait 330 ;;
pack)
  taken 12; before; post; STEP=22; X=-150 Y=40; crew; group halls-built 38 "96 64 4" production1_s1 production2_s1 production3_s1
  for h in production1 production2 production3; do rich; [ "$ORK" = 1 ] || o upgrade "$(b ${h}_s1)" upg_${ID}_${h}_upgrade1; done; o wait 10; [ "$ORK" = 1 ] || near halls-upgrade 6 96 64 4; o wait 420
  k=0; for h in production1 production2 production3; do data $h; rich; o produce "1:$(u $BIG)"; X=$((-172 + 22 * k)) Y=$((18 + 22 * k)); k=$((k + 1)); o look $X $((Y + 4)); o due "$(u $BIG)" 5; near "$h-at-work" 13 $CAM; o wait 230; done
  data hq; X=-90 Y=108; o look $X $((Y + 4)); rich; rich; o build "$(con hq_s1)" $X $Y $DIR; o wait 2; near hq-built $([ "$ORK" = 1 ] && echo 46 || echo 36) $CAM; o wait $([ "$ORK" = 1 ] && echo 740 || echo 500)
  rich; o produce "1:$(u $BIG)"; o due "$(u $BIG)" 5; near hq-at-work 13 $CAM; o wait 220
  for h in production1 production2 production3; do o raze "$(b ${h}_s$([ "$ORK" = 1 ] && echo 1 || echo 2))#2"; done; o raze "$(b $([ "$ORK" = 1 ] && echo workshop || echo researchcenter)_s1)"; o wait 240
  STEP=18; group others-built 34 "76 48 4" $GROUP1; study 76 48 4; clear $GROUP1; group guns-built 24 "52 33 3" $GROUP2 ;;
drop)
  before; o look $X $((Y + 4)); o spawn $Q $((X + 30)) $((Y + 30)); o wait 40; o store $Q; o wait 20; near drop 20 34 22 3; o deploy $Q $X $Y; o wait 400; near dropped 6 34 22 3; o wait 110; bare
  X=-122 Y=14; o look $X $((Y + 4)); rich; o site "$(con turretsmall_base_s1)"; o build "$(con turretsmall_base_s1)" $X $Y $DIR; o wait 300; missiles ;;
pod)                                                                    # (a pod comes 4.5 s after its order; the first of a match as the player sees it, at the game's own pace)
  set -- DonorWatch=true "$@"; X=-150 Y=16; o look $X $((Y + 4)); for p in "30 30" "34 24" "24 34"; do o spawn $Q $((X + ${p% *})) $((Y + ${p#* })); done; o wait 40; o store "$Q*"; o wait 20
  o deploy "$Q*" $X $Y; o wait 20; o screen 1 usual 9; o wait 200
  X=-150 Y=40; o look $X $((Y + 4)); o deploy "$Q*" $X $Y; o wait 40; o film each-sky 6.5 $X,$Y 62 9 $HEAD 17; o wait 110
  X=-126 Y=40; o look $X $((Y + 4)); o deploy "$Q*" $X $Y; o wait 40; o film each-land 6.5 $X,$Y 27 17 $HEAD 3; o wait 130 ;;
many)
  MAP=HiveCity_HighStratum_mp_2p_01; h=${HOUSE:-production1}; data $h; W=$(u $BIG); B=$(b ${h}_s$([ "$ORK" = 1 ] || [ $h = hq ] && echo 1 || echo 2))
  o look 10 175; for p in "10 175" "36 175" "10 205" "36 148" "-16 205" "-16 175" "10 148" "-16 148"; do o raise $B $p 1 180; done; o wait 150
  for r in 1 2 3; do rich; rich; o produce "1:$W" '*'; o wait 4; o blink making-$r 12; o wait 4; o measured; [ $r != 1 ] || o shot eight; o cancel $W all; o wait 4; done
  for r in 1 2 3; do rich; rich; o produce "1:$W" '*'; o wait 4; o due $W 2.9; o blink gates-$r 2.8; o wait 4; o measured; o hit $W 99999 99; o wait 60; done ;;
replay)
  P=$OUT/installed/packs/$ID; mkdir -p "$P/models"; cp build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$OUT/installed/"; rsync -a "$REPO/pack/" "$P/"; cp "$REPO"/out/models/bld_* "$P/models/"
  data production1; OTHERS=$(for i in csm tau dke; do [ $i = $ID ] || echo $i; done); set -- $OTHERS
  export STEPS=H TICKS=3000 MAP PACK1=$ID PACK2=$1 PACK3=$2 EXTRA=tyr PICTURE="1280x720 medium" GRANT="20 grant 20000 9000" REC="Census=true" REP="General.OwnEffects=false"
  export DONORS="$([ "$ORK" = 1 ] && echo "Ork AdeptusMechanicus SpaceMarine" || echo "SpaceMarine AdeptusMechanicus Ork")"
  export NEED="StartConstruction StartProduction" DONE="build produce"
  [ -z "${POD:-}" ] || { export GRANT="20 spawn $Q -120 70|21 spawn $Q -116 64|60 store $Q*" REC="DonorWatch=true" REP="PodFalls=false" NEED="DeployReservist" DONE=" " TICKS=${TICKS_POD:-1400}
    export ORDERS="80 look $X $((Y + 4))|100 deploy $Q* $X $Y|300 deploy $Q* -126 40"; exec tools/determinism.sh "$OUT"; }
  export ORDERS="30 look -146 46|40 build $(con production1_s1) $X $Y $DIR|700 produce 1:$(u $SQUAD) 2|1900 produce 1:$(u $SQUAD)"
  exec tools/determinism.sh "$OUT" ;;
*) sed -n '2,15p' "$0"; exit 2 ;;
esac
export DIRECT=${DIRECT-1} FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=3000 MAXREAL=${MAXREAL:-1100} SLOT=1 PICTURE="${PICTURE:-1920x1080 medium}" PACKS=$REPO
export EXTRA='{"untilFinished": false, "scenario": "'$MAP'", "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
[ -z "${SHOW:-}" ] || { tr '|' '\n' <<<"$ORDERS"; exit 0; }
exec tools/box_away.sh $ID "$OUT" LobbySlots=1:$ID HumanPlayer=true Census=true "PlayerOrders=$ORDERS" "$@"
