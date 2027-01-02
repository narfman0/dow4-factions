#!/usr/bin/env bash
# Any pack's buildings going up, at work and letting their units out (docs/building-doors.md): an unattended match through box_away.sh, without a window.
#   tools/stage_test.sh ways <out dir> <pack repo> [building ...]      every unit on its way out of its building: place and height (log: exits, drawn); no film
#   tools/stage_test.sh film <out dir> <pack repo> [building ...]      each goes up, stands idle, makes its first and its largest unit; then one upgrade or research
#   tools/stage_test.sh rest <out dir> <pack repo> [building ...]      the buildings that make nothing, going up side by side (those that can stand anywhere), then finished in a row
#                                                                      env NOPOST=1: without the listening post; FOES=1: enemies come to each one (do its guns still aim?); "delivery": the Orca
#   tools/stage_test.sh study <out dir> <pack repo>                      research or an upgrade in two of the buildings that make units
#   tools/stage_test.sh many <out dir> <pack repo> [building]          eight at work and eight doors opening: what it costs a frame (log: blink, work)
#   tools/stage_test.sh replay <out dir> <eldar repo> <tau repo> <dark eldar repo>      all three in one battle, the first played by orders, the others by the computer:
#                                                                      recorded with all of it drawn, replayed with OwnEffects=false: same battle? (determinism.sh)
# Films: tools/stage_film.py <out dir> <film.mp4>
# Buildings are named without bdg_<id>_: production1, hq ... Which units each one makes stands in this file.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 3 ] || { sed -n '2,20p' "$0"; exit 2; }
WHAT=$1 OUT=$(realpath -m "$2") REPO=$(realpath "$3"); shift 3
ID=$(/usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]+'/pack/pack.json').read(),flags=re.M))['id'])" "$REPO")
N=100 ORDERS= MAP=DesertWasteland_DeepDesert_mp_4P_01 X=-150 Y=40 DIR=225
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); }
tier() { case $ID:$1 in eld:production[123]|tau:production1) echo s2 ;; *) echo s1 ;; esac; }          # the stage that makes everything
units() {                                                                                              # the largest last
  case $ID:$1 in
  eld:hq) echo infiltrat_boltcarbine_default ;;
  eld:production1) echo intercessor_boltrifle_default invictor_incendium_default ;;
  eld:production2) echo outrider_standard_default dreadnoughtrdm_onsgatling_default repulsorexec_plasmainci_default gladiator_reaper_default ;;
  eld:production3) echo bladeguard_default terminator_stormbolter_default dreadnoughtrdm_onsgatling_default ;;
  dke:hq) echo gretchin_blasta_default ;;
  dke:production1) echo stormboy_choppa_default meganob_kustomshoota_default ;;
  dke:production2) echo beastboy_choppa_default wurrboybase_default squighogboy_standard_default ;;
  dke:production3) echo mekboy_standard_default deffkopta_rokkit_default deffdread_bigshoota_default gunwagon_kannon_default ;;
  dke:squighut) echo bombsquig_standard_default ;;
  tau:hq) echo datasmith_standard_default ;;
  tau:production1) echo skiranger_galvrifle_default sicarian_blades_default ironstrider_cognisauto_default devilfish ;;
  tau:production2) echo katabreach_hvyarcrifle_default electropriest_gauntlets_default kastelan_incencomb_default katadestroy_gravcannon_default ;;
  tau:production3) echo dunecrawler_eradicbeamer_default ;;
  tau:production4) echo knightcastellan_standard_default ;;
  esac; }
makers() { case $ID in eld) echo production1 production2 production3 hq ;; dke) echo production1 production2 production3 hq ;; tau) echo production1 production2 production3 production4 hq ;; esac; }
need() {   # one of each maker, out of the way: what the others wait for
  local b K=-222; for b in $(makers) $([ $ID = eld ] && echo researchcenter) $([ $ID = dke ] && echo workshop); do [ $b = hq ] && continue; o raise bdg_${ID}_${b}_$(tier $b) $K 130 1 $DIR; K=$((K + 24)); done; }
gone() {   # "raze" takes the oldest: the one of need() and the one that was filmed, then need()'s again
  local b K=-222; o raze bdg_${ID}_$1_$(tier $1); [ $1 != hq ] || return 0; o wait 100; o raze bdg_${ID}_$1_$(tier $1); o wait 40      # one after the other is through, else both hit the same
  for b in $(makers); do [ $b != $1 ] || o raise bdg_${ID}_$1_$(tier $1) $K 130 1 $DIR; K=$((K + 24)); done; }
crew() { case $ID in dke) for i in 1 2 3; do o spawn unit_dke_gretchin_blasta_default $((X + 22 + 3 * i)) $((Y + 26 - 3 * i)); done ;; tau) for i in 1 2; do o spawn unit_tau_datasmith_standard_default $((X + 22 + 4 * i)) $((Y + 26 - 4 * i)); done ;; esac; }   # Space Marine buildings build themselves
view() { case $ID:$1 in *:hq) echo 84 50 250 9 ;; dke:production3|tau:production3) echo 60 36 250 5 ;; eld:production1) echo 40 24 250 4 ;; *) echo 54 32 250 4 ;; esac; }
site() { case $1 in hq) echo 900 ;; production1) echo 620 ;; *) echo 720 ;; esac; }                       # ticks a building site may take
near() { o film "$1" "$2" $X,$Y $(view "$3"); }
if [ $WHAT = replay ]; then
  OUT=$(realpath -m "$OUT"); mkdir -p "$OUT/installed/packs"; cp build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$OUT/installed/"
  for r in "$REPO" "$@"; do
    id=$(grep -oP '^\s*"id":\s*"\K\w+' "$r/pack/pack.json" | head -1); P=$OUT/installed/packs/$id; mkdir -p "$P/models"
    rsync -a "$r/pack/" "$P/"; cp "$r"/out/models/bld_* "$P/models/"                                     # determinism.sh itself leaves the models out, and then nothing is drawn
  done
  export STEPS=H TICKS=${TICKS:-3400} MAP=DesertWasteland_DeepDesert_mp_4P_01 DONORS="SpaceMarine AdeptusMechanicus Ork" PACK1=eld PACK2=tau PACK3=dke EXTRA=tyr PICTURE="1280x720 medium"
  export GRANT="20 grant 20000 9000" REC="Census=true" REP="General.OwnEffects=false" NEED="StartConstruction StartProduction" DONE="build produce"
  export ORDERS="30 look $X $Y|40 build con_eld_production1_s1 $X $Y $DIR|700 produce unit_eld_intercessor_boltrifle_default 2|1300 produce unit_eld_intercessor_boltrifle_default 1"
  exec tools/determinism.sh "$OUT"
fi
case $WHAT in
film)
  [ $# -gt 0 ] || set -- $(makers)                                                                              # the headquarters last: taking it away ends the match
  need; o wait 60; S=0
  for b in "$@"; do
    [ $ID:$b != tau:production4 ] || continue                                                            # it turns into the Riptide itself ("rest")
    o look $X $((Y + 6)); crew; o wait 30; o grant 20000 9000 300; o site con_${ID}_${b}_s1; o build con_${ID}_${b}_s1 $X $Y $DIR; o wait 2; near $b-built $(($(site $b) / 16)) $b; o wait $(site $b)
    if [ "$(tier $b)" = s2 ]; then o raze bdg_${ID}_${b}_s1; o wait 130; o raise bdg_${ID}_${b}_s2 $X $Y 1 $DIR; o wait 80; fi
    near $b-idle 4 $b; o wait 100
    U=($(units $b)); [ ${#U[@]} -lt 2 ] || { o grant 20000 9000 300; o produce 1:unit_${ID}_${U[0]} '*'; o wait 8; near $b-makes 9 $b; o due unit_${ID}_${U[0]} 2; near $b-${U[0]%%_*} 9 $b; o wait 170; }
    u=${U[-1]}; o grant 20000 9000 300; o exits 90; o produce 1:unit_${ID}_$u '*'; o wait 8; [ ${#U[@]} -gt 1 ] || near $b-makes 9 $b
    o due unit_${ID}_$u 2.5; near $b-${u%%_*} 10 $b; o wait 190; gone $b; o wait 200
  done ;;
rest)                                                                                                     # nothing is razed here: that can end the match
  case $ID in                                                                                            # what can be built, one after the other | what can only be put there
  eld) BUILT="redeployment_s1 powergenerator_s1 turretsmall_base_s1 turretlarge_base_s1 researchcenter_s1" THERE="turretsmall_twinlastalon_s1 droppod_unarmed_s1 powernode_open_s1"; D=spm ;;
  dke) BUILT="banner_s1 squighut_s1 powergenerator_s1 cover_s1 mekgun gorkanaut_s1 workshop_s1" THERE="healingpost_s1 gate_s1 powernode_open_s1"; D=ork ;;
  tau) BUILT="production4_s1 pylon_s1 shieldsmall_s1 shieldlarge_s1 powergenerator_s1 turretsmall" THERE="turretsmall_cognislascannon_s1 turretsmall_plasmaculverin_s1 powernode_open_s1"; D=adm ;;
  esac
  [ $# = 0 ] || BUILT=$* THERE=
  need; o wait 20
  # first, before the allies take it: a requisition point, the post bought on it (an upgrade of the neutral point, so with the stock id), then its 2nd and 3rd tier
  u=$(units production1); S=unit_${ID}_${u%% *}; R="-114.7 -24.8"
  if [ -z "${NOPOST:-}" ]; then
  o grant 20000 9000 300; for p in "-112 -18" "-118 -18"; do o spawn $S $p; done; o look $R; o wait 10; o capture "$S#1" $R; o capture "$S#2" $R; o wait 200
  o upgrade bdg_com_requisition_s1 upg_${D}_listeningpost; o film post-built 14 "${R/ /,}" 32 18 250 3; o wait 260
  for t in 1 2; do o grant 20000 9000 300; o upgrade bdg_${ID}_listeningpost_s$t upg_${ID}_listeningpost_upgrade$t; o wait 4; o film post-tier$((t + 1)) 28 "${R/ /,}" 32 18 250 4; o wait 460; done
  fi
  # all on the same flat spot; what the headquarters has beside it from the start (turrets, generators) is not taken away again: that would hit the old one and end the match
  K=0; SPOTS=("-122 14" "-122 38" "-146 10" "-98 26")
  spot() { SX=$X SY=$Y AWAY=1; case $1 in turret*|mekgun*|powergen*|powernode*|cover*) read SX SY <<<"${SPOTS[K % 4]}"; K=$((K + 1)) AWAY= ;; esac; }
  near2() { case $1 in turret*|mekgun*|powergen*|cover*|droppod*) echo 26 18 250 2 ;; *) echo 38 24 250 4 ;; esac; }
  C=0
  for b in $BUILT; do
    if [ $b = delivery ]; then      # the Orca: called by a stratagem, near a beacon
      o raise bdg_${ID}_pylon_s1 $((X + 14)) $((Y + 14)) 1 $DIR; o look $X $Y; o grant 20000 9000 300 60; o wait 80; o stratagems; o stratagem strat_${ID}_reinforce_fortification $X $Y; MORE="Stratagems=strat_adm_reinforce_fortification StratagemLog=true"
      o film delivery-built 20 $X,$Y $(near2 x); o wait 400; continue
    fi
    spot $b; o look $SX $((SY + 6)); o grant 20000 9000 300; [ $((C++)) -gt 1 ] || crew; o wait 20; o build con_${ID}_$b $SX $SY $DIR; o wait 2; n=${b//_/-}; o film ${n%-s1}-built 34 $SX,$SY $(near2 $b); o wait 560
    [ -z "${FOES:-}" ] || { for i in 1 2 3; do o foes unit_ork_choppaboy_choppa_default $((SX + 14 + 4 * i)) $((SY + 22 - 4 * i)) 4; done; o film ${n%-s1}-fires 8 $SX,$SY $(near2 $b); o wait 140; }   # do the guns of a model in pieces still aim?
    [ -z "$AWAY" ] || { o raze bdg_${ID}_$b; case $b in researchcenter*|workshop*) o wait 100; o raze bdg_${ID}_$b ;; esac; o wait 130; }       # the oldest goes first: need()'s own
  done
  for b in $THERE; do spot $b; o look $SX $((SY + 6)); o raise bdg_${ID}_$b $SX $SY 1 $DIR; o wait 20; n=${b//_/-}; o film ${n%-s1} 5 $SX,$SY $(near2 $b); o wait 90; [ -z "$AWAY" ] || { o raze bdg_${ID}_$b; o wait 130; }; done ;;
study)
  # research or an upgrade in the buildings that make units: the quieter variant, then idle again when it is called off
  case $ID in eld) L="production1_s1:upg_eld_production1_upgrade1 production2_s1:upg_eld_production2_upgrade1" ;; dke) L="production1_s1:res_dke_productionspeed_prod1_all_1" ;; tau) L="production1_s1:res_tau_production1_moremodels_upgrade1 production2_s1:res_tau_production2_moremodels_upgrade1" ;; esac
  AT=("$X $Y" "-122 14"); i=0; for l in $L; do o raise bdg_${ID}_${l%%:*} ${AT[i]} 1 $DIR; i=$((i + 1)); done; o wait 20; need; o wait 60      # these first: an order goes to the oldest that offers it
  i=0; for l in $L; do b=${l%%:*} w=${l#*:}; read X Y <<<"${AT[i]}"; i=$((i + 1)); o look $X $((Y + 6)); o grant 20000 9000 300
    case $w in upg*) o upgrade bdg_${ID}_$b $w ;; *) o research $w ;; esac
    o wait 8; near ${b%_s?}-studies 12 ${b%_s?}; o wait 220; done ;;
many)
  MAP=HiveCity_HighStratum_mp_2p_01; b=${1:-production1}; u=$(units $b); u=unit_${ID}_${u##* }; need; o wait 60
  o look 10 175; for p in "10 175" "35 175" "10 205" "35 148" "-15 205" "-15 175" "10 148" "-15 148"; do o raise bdg_${ID}_${b}_$(tier $b) $p 1 180; done; o wait 150
  for r in 1 2 3; do o grant 20000 9000 300; o produce "1:$u" '*'; o wait 4; o blink making-$r 12; o wait 4; o measured; [ $r != 1 ] || o shot eight; o cancel $u all; o wait 4; done
  for r in 1 2 3; do o grant 20000 9000 300; o produce "1:$u" '*'; o wait 4; o due $u 2.9; o blink gates-$r 2.8; o wait 4; o measured; o hit $u 99999 99; o wait 60; done ;;
ways)
  [ $# -gt 0 ] || set -- $(makers)                                                                              # the headquarters last: taking it away ends the match
  need; o wait 60
  for b in "$@"; do
    o look -146 46; o raise bdg_${ID}_${b}_$(tier $b) $X $Y 1 $DIR; o wait 60; o exits 1000
    for u in $(units $b); do o grant 20000 9000 300; o produce 1:unit_${ID}_$u; o due unit_${ID}_$u 0.3; o wait 30; o shot ${b}_${u%%_*}; o wait 140; done
    gone $b; o wait 200
  done ;;
*) echo "ways, film, rest, study, many or replay, not '$WHAT'" >&2; exit 2 ;;
esac
[ -z "${SHOW:-}" ] || { tr '|' '\n' <<<"$ORDERS"; exit 0; }
export FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=2400 MAXREAL=${MAXREAL:-1190} SLOT=1 PICTURE="${PICTURE:-1920x1080 medium}" PACKS="$REPO"
export EXTRA='{"untilFinished": false, "scenario": "'$MAP'", "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=1:$ID" HumanPlayer=true Census=true ${MORE:-} "PlayerOrders=$ORDERS"
