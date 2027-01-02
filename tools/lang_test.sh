#!/usr/bin/env bash
# The packs in the game's other languages (plugin/Lang.cs, tools/lang_check.py), in the sandboxed game.
#
#   tools/lang_test.sh lobby  <out dir> [key=value...]             six packs in the lobby, a picture in each language (factions/lobby_<code>.png)
#   tools/lang_test.sh codes  <out dir> [key=value...]             the same with the packs' online codes behind their names (texts_<code>.tsv), pictures of the popups
#   tools/lang_test.sh battle <pack id> <out dir> [key=value...]   a battle: headquarters, builder and a squad selected, tooltips of the build menus, in each language;
#                                                                  the last one is set the way the settings screen does it, then English again
#   tools/lang_test.sh texts  <pack id> <out dir> [key=value...]   every text of every pack installed as a player reads it in English (factions/texts_en.tsv), to compare builds
#
# env: LANGS (codes, default all twelve; battle: de-DE ru-RU ja-JP ko-KR zh-CN zh-TW tr-TR), PACKS as in boxmatch.sh, TIPS=0 no tooltips
# Every mode also writes debug/texts_<code>.tsv: tools/lang_left.py reads English and donor words out of those.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,13p' "$0"; exit 2; }
MODE=$1; shift
SIX='"scenario": "HiveCity_Manufactorum_Custom_OrkTest_6P", "untilFinished": false'
ALL="de-DE es-ES fr-FR it-IT ja-JP ko-KR pl-PL pt-BR ru-RU tr-TR zh-CN zh-TW"
export PICTURE=${PICTURE:-1920x1080 low} FOLLOW=0 SHOT=60
N=700 ORDERS=
o() { ORDERS="$ORDERS${ORDERS:+|}$N $*"; N=$((N + ${S:-8})); }
duel() {   # the player has to be slot 1, for the texts only his own pack answers; only the Ork packs fit that slot of the six-player map
  [ "$1" = tyr ] || SIX='"scenario": "HiveCity_HighStratum_mp_2p_01", "untilFinished": false, "difficulty": {"2": 0}'
  export SLOT=1
}
case $MODE in
  lobby|codes)
    OUT=$1; shift; L=(${LANGS:-$ALL})
    export EXTRA="{$SIX, \"fast\": false, \"start\": false, \"holdLobby\": $((${#L[@]} * 5 + 20)), \"seconds\": 5, \"maxSeconds\": 400}"
    if [ $MODE = codes ]; then   # no art: then it may go to the other machine too, and the Tyranids, who need theirs, stay out
      export NOART=1; exec tools/box_away.sh tau "$OUT" LobbySlots=1:dke,2:tau,3:vot,4:dae "LangTour=$(IFS=,; echo "${L[*]}")" PretendOnline=private "$@"
    fi
    exec tools/box_away.sh tyr "$OUT" "LobbySlots=1:tyr,2:tau,3:vot,4:dke,6:dae" "LangTour=$(IFS=,; echo "${L[*]}")" "$@" ;;
  texts)
    ID=$1 OUT=$2; shift 2; duel $ID; S=40; o texts en; export SECS=120 MAXREAL=500 EXTRA="{$SIX}" ;;
  battle)
    ID=$1 OUT=$2; shift 2; duel $ID
    case $ID in
      tyr) B=unit_tyr_rippers Q=unit_tyr_termagant ;;
      tau) B=unit_tau_datasmith_standard_default Q=unit_tau_skivanguard_radium_default ;;
      eld) B=unit_eld_infiltrat_boltcarbine_default Q=unit_eld_intercessor_boltrifle_default ;;
      *)   B=${BUILDER:?builder unit id} Q=${SQUAD:?squad unit id} ;;
    esac
    o grant 5000 3000 300
    L=(${LANGS:-de-DE ru-RU ja-JP ko-KR zh-CN zh-TW tr-TR}); last=${L[-1]}
    for l in "${L[@]}"; do
      if [ "$l" = "$last" ]; then S=50 o langsetting "$l"; else S=50 o lang "$l"; fi
      S=12 o select none
      S=30 o select bdg_${ID}_hq_s1; o shot ${l}_hq
      [ "${TIPS:-1}" = 0 ] || S=24 o tips ${l}_hq ProductionOptionsGrid
      S=30 o select "$B"; o shot ${l}_builder
      [ "${TIPS:-1}" = 0 ] || S=24 o tips ${l}_builder StrategemAbilitiesContainer
      S=30 o select "$Q"; o shot ${l}_squad   # not "menu": its picture comes later, in the next language's letters
      [ "${TIPS:-1}" = 0 ] || S=24 o tips ${l}_squad PRIMARY_UpgradeSlotsSection
      o texts "$l"
    done
    S=50 o langsetting en-GB; S=30 o select bdg_${ID}_hq_s1; o shot en_hq; o texts en
    export SECS=$((N / 16 + 200)) MAXREAL=${MAXREAL:-1400} EXTRA="{$SIX}"
    set -- SpawnSlot=1 SpawnAt=20 "SpawnUnits=$Q,$B" SelectMoney=true "$@" ;;
  *) echo "no such mode: $MODE" >&2; exit 2 ;;
esac
exec tools/box_away.sh "$ID" "$OUT" HumanPlayer=true OrderLog=true "PlayerOrders=$ORDERS" "$@"
