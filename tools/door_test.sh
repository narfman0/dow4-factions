#!/usr/bin/env bash
# Units on their way out of their buildings (plugin/Doors.cs), filmed: an unattended match through box_away.sh.
#   tools/door_test.sh stock <out dir>                 the game's own Orks, Adeptus Mechanicus and Space Marines
#   tools/door_test.sh packs <out dir> <repo> ...      packs on their donor's slot (SpaceMarine 1, AdeptusMechanicus 2, Ork 3; one pack a donor)
#   tools/door_test.sh door <out dir> <votann repo>    the first door (Hearthkyn hall): squads, walkers, stage 1 and 2, many of them at work (frame time)
#   tools/door_test.sh show <out dir> <votann repo>    the same hall for a film to look at: brighter map, gate towards the camera, squads in
#                                                      a row, a walker, out of view and back
#   tools/door_test.sh ways <out dir> <repo>           every unit of a pack on SpaceMarine rules (HOUSE="production2_s2 ..." for some buildings only) on its way out of its own building: place and height (log: exits, drawn), one film each, and one of every building at work
#                                                      WAYS="production1_s1:choppaboy_choppa_default,stormboy_choppa_default hq_s1:..." for a pack on other rules
#   tools/door_test.sh still <out dir> <repo> ...      one pack on SpaceMarine or Ork rules (slot 1) and/or one on AdeptusMechanicus (slot 2):
#                                                      does a building stand still while it makes a squad? Every frame filmed and logged, the player's screen too, drawn as up to 0.7.0 (old) and now (new): tools/still_check.py <out dir>
# Films: tools/stage_film.py <out dir> <film.mp4>. Log: grep -aE "player order|exits|doors" <out dir>/factions/factions.log
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,15p' "$0"; exit 2; }
WHAT=$1 OUT=$2; shift 2
N=100 W=0 ORDERS= LOBBY= ID=vot
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + 1)); [ "$1" != wait ] || W=$((W + $2)); }
packid() { /usr/bin/python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]+'/pack/pack.json').read(),flags=re.M))[sys.argv[2]])" "$1" "$2"; }
# site: map place on Deep Desert, round the base of slot 1; every building faces map -y, the camera stands before it, to one side
site() { case $1 in A) S="-101 50" ;; B) S="-150 40" ;; C) S="-90 108" ;; D) S="-125 126" ;; esac; }
hall() { site "$1"; o look $S; o raise "$3" $S "$2"; o wait 40; }                # site slot building
out() {   # site slot unit film-name [seconds [distance height]]
  site "$1"; o gift "$2" 1500 300 100; o produce "$2:$3"; o due "$3" 1.5; o exits 10; o film "$4" "${5:-11}" "${S/ /,}" "${6:-34}" "${7:-22}" 30 3; o wait 190; }
case $WHAT in
stock|packs)
  a=ork b=adm c=spm
  for r in "$@"; do
    i=$(packid "$r" id); ID=$i
    case $(packid "$r" donor) in Ork) a=$i s=3 ;; AdeptusMechanicus) b=$i s=2 ;; *) c=$i s=1 ;; esac
    LOBBY="$LOBBY${LOBBY:+,}$s:$i"
  done
  MAP=DesertWasteland_DeepDesert_mp_4P_01
  hall A 1 bdg_${c}_production1_s2; out A 1 unit_${c}_infiltrat_boltcarbine_default spm-squad; out A 1 unit_${c}_invictor_incendium_default spm-walker
  hall B 1 bdg_${c}_production2_s2; out B 1 unit_${c}_gladiator_reaper_default spm-tank 13
  hall C 3 bdg_${a}_production1_s1; out C 3 unit_${a}_shootaboy_shoota_default ork-squad
  hall D 3 bdg_${a}_production3_s1; out D 3 unit_${a}_deffdread_bigshoota_default ork-walker 13; out D 3 unit_${a}_gunwagon_kannon_default ork-tank 13
  o raze "1:bdg_${c}_production1_s2"; o raze "1:bdg_${c}_production2_s2"; o wait 400
  hall A 2 bdg_${b}_production1_s2; out A 2 unit_${b}_skiranger_galvrifle_default adm-squad
  hall B 2 bdg_${b}_production3_s1; out B 2 unit_${b}_dunecrawler_eradicbeamer_default adm-tank 13 ;;
door)
  B=bdg_vot_production1 X=63.2 Y=228.2; SQUAD=unit_vot_intercessor_boltrifle_default WALKER=unit_vot_invictor_incendium_default
  LOBBY=1:vot MAP=HiveCity_HighStratum_mp_2p_01
  near() { o film "$1" "$2" $X,$Y 36 20 210 2; }                                                                   # the gate faces map +y, towards the game's camera
  o look 63 215; o grant 9000 1500; o raise ${B}_s1 $X $Y 1 180; o wait 40; o exits 400
  o produce $SQUAD 2; o due $SQUAD 1.5; o wait 500                                                    # two squads one after the other
  o grant 9000 1500; o produce $SQUAD; o due $SQUAD 1.5; o screen 1 usual 12; o wait 220                           # the game's own camera
  o upgrade ${B}_s1 upg_vot_production1_upgrade1; o wait 760; o grant 9000 1500                                    # a walker needs the upgraded hall
  o produce $WALKER; o due $WALKER 1.5; o wait 240; o grant 9000 1500; o produce $WALKER; o due $WALKER 1.5; o screen 2 usual-walker 12; o wait 220
  for p in "24 160" "48 172" "0 150" "-24 165" "-50 165" "-50 196" "-20 200"; do o raise ${B}_s2 $p; done
  o look 10 175; o wait 100; o frames eight-idle 5; o wait 4; o measured; o grant 9000 3000; o produce "1:$SQUAD" '*'; o wait 20; o frames eight-at-work 5; o wait 4; o measured
  o due $SQUAD 0.1; o frames eight-doors 3; o wait 4; o measured; o shot eight; o wait 200; o frames eight-after 5; o wait 4; o measured
  o grant 9000 3000; o produce "1:$SQUAD" '*'; o due $SQUAD 1.5; o film eight 12 0,170 75 60 0 2; o wait 220 ;;
show)
  B=bdg_vot_production1 X=-150 Y=40 L="-146 46"; SQUAD=unit_vot_intercessor_boltrifle_default WALKER=unit_vot_invictor_incendium_default
  LOBBY=1:vot MAP=DesertWasteland_DeepDesert_mp_4P_01
  near() { o film "$1" "$2" $X,$Y 33 19 250 2.5; }                                                                 # the gate looks down the game's screen
  o look $L; o grant 9000 1500; o raise ${B}_s1 $X $Y 1 225; o wait 60; o exits 200
  o produce $SQUAD 2; o due $SQUAD 2; near squads 24; o wait 450
  o grant 9000 1500; o produce $SQUAD; o due $SQUAD 2; o screen 1 usual-squad 9; o wait 220
  o upgrade ${B}_s1 upg_vot_production1_upgrade1; o wait 760; o grant 9000 1500
  o produce $WALKER; o due $WALKER 2; near walker 9; o wait 240; o grant 9000 1500; o produce $WALKER; o due $WALKER 2; o screen 2 usual-walker 9; o wait 220
  # looked away as they set out, back while they still walk, and after that
  o grant 9000 1500; o produce $SQUAD; o due $SQUAD 0.3; o look 60 -300; o wait 11; o look $L; o wait 4; o shot back_open; o screen 3 back 8; o wait 160
  o produce $SQUAD; o due $SQUAD 0.3; o look 60 -300; o wait 160; o look $L; o wait 10; o shot back_shut; o wait 60 ;;
ways)
  ID=$(packid "$1" id) LOBBY=1:$(packid "$1" id) MAP=DesertWasteland_DeepDesert_mp_4P_01 X=-150 Y=40
  way() { local b=$1 u busy=1; shift; [[ " ${HOUSE:-$b} " == *" $b "* ]] || return 0; o look -146 46; o raise bdg_${ID}_$b $X $Y 1 225; o wait 60; o exits 400
    for u in "$@"; do [ -z "${HEROES:-}" ] || { o heroes; o unit unit_${ID}_$u; }; o grant 9000 3000; o produce 1:unit_${ID}_$u; [ -z "$busy" ] || { o wait 50; o film "$b-work" 5 $X,$Y 56 33 250 3; busy=; }; o due unit_${ID}_$u 1.2; o film "$b-$u" 8 $X,$Y 56 33 250 3; o wait 200; done; o raze bdg_${ID}_$b; o wait 300; }
  if [ -n "${WAYS:-}" ]; then for w in $WAYS; do IFS=, read -ra U <<<"${w#*:}"; way "${w%%:*}" "${U[@]}"; done; else
  way production1_s2 intercessor_boltrifle_default invictor_incendium_default
  way production2_s2 outrider_standard_default dreadnoughtrdm_onsgatling_default gladiator_reaper_default repulsorexec_plasmainci_default
  way production3_s2 bladeguard_default eradic_meltarifle_default terminator_stormbolter_default dreadnoughtrdm_onsgatling_default
  [ "$ID" != vot ] || : "${HEROES:=high_kahl}"
  way hq_s1 infiltrat_boltcarbine_default ${HEROES:-}; fi ;;
still)
  a=ork b=adm c=spm h=spm
  for r in "$@"; do
    i=$(packid "$r" id); ID=$i
    case $(packid "$r" donor) in Ork) a=$i h=$i s=1 ;; AdeptusMechanicus) b=$i s=2 ;; *) c=$i h=$i s=1 ;; esac    # the player has to see the building: his own or his ally's
    LOBBY="$LOBBY${LOBBY:+,}$s:$i"
  done
  MAP=DesertWasteland_DeepDesert_mp_4P_01 MORE="FilmRate=0 StillRoot=false"
  one() {   # name site slot building unit
    site "$2"; o look $S; o raise "$4" $S "$3" 225; o wait 40; o gift "$3" 1500 300 100; o produce "$3:$5"; o due "$5" 0.6
    o film "$1" 6 "${S/ /,}" 33 19 250 2.5; o turns "$1" 6.5; o measured; o wait 30
    o gift "$3" 1500 300 100; o produce "$3:$5"; o due "$5" 0.6; o turns "$1-player" 4 30; o measured; o wait 30; }
  all() { [ $c = spm ] || one "$c-$1" A 1 bdg_${c}_production1_s2 unit_${c}_infiltrat_boltcarbine_default
          [ $a = ork ] || one "$a-$1" C 1 bdg_${a}_production1_s1 unit_${a}_shootaboy_shoota_default
          [ $b = adm ] || one "$b-$1" B 2 bdg_${b}_production1_s2 unit_${b}_skiranger_galvrifle_default; }
  o lookat bdg_${h}_hq_s1; o wait 60; o film "$h-hq-old" 5 bdg_${h}_hq_s1 50 30 250 2.5; o turns "$h-hq-old" 5.5; o measured; o wait 10; o turns "$h-hq-old-player" 4 30; o measured   # the game set this one up
  all old; o stillroot on; for x in "1:bdg_${c}_production1_s2" "1:bdg_${a}_production1_s1" "2:bdg_${b}_production1_s2"; do case $x in *_spm_*|*_ork_*|*_adm_*) ;; *) o raze "$x" ;; esac; done; o wait 400; all new ;;
*) echo "stock, packs, door, show, ways or still, not '$WHAT'" >&2; exit 2 ;;
esac
export FOLLOW=0 ALLIES=0 ENEMIES=0 SECS=1500 MAXREAL=${MAXREAL:-890} EXTRA='{"untilFinished": false}'
[ -z "${MAP:-}" ] || export SLOT=1 PICTURE="${PICTURE:-1920x1080 low}" EXTRA='{"untilFinished": false, "scenario": "'$MAP'", "difficulty": {"1": 0, "2": 0, "3": 0, "4": 0}}'
if [ $# -gt 0 ]; then PACKS=$(for r in "$@"; do realpath "$r"; done | tr '\n' ' '); PACKS=${PACKS% }; export PACKS; else export NOART=1; fi
exec tools/box_away.sh "$ID" "$OUT" "LobbySlots=$LOBBY" HumanPlayer=true "PlayerOrders=$ORDERS" ${MORE:-}
