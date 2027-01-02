#!/usr/bin/env bash
# The packs in the game's other languages (plugin/Lang.cs, tools/lang_check.py), in the sandboxed game.
#
#   tools/lang_test.sh lobby  <out dir> [key=value...]             packs in the lobby, pictures in each language (factions/lobby_<code>.png, ..._list.png)
#   tools/lang_test.sh codes  <out dir> [key=value...]             the same with the packs' online codes behind their names (texts_<code>.tsv), pictures of the popups
#   tools/lang_test.sh battle <pack id> <out dir> [key=value...]   a battle: headquarters, builder and a squad selected, tooltips of the build menus, in each language;
#                                                                  the last one is set the way the settings screen does it, then English again
#   tools/lang_test.sh texts  <pack id> <out dir> [key=value...]   every text of every pack installed as a player reads it in English (factions/texts_en.tsv), to compare builds
#   tools/lang_test.sh panel  <out dir> [key=value...]             the unit panel of any packs' units: pictures of it, and where each line ends and the unit's picture begins
#                                                                  (factions/panel_<code>_<unit>.png, panel_lines.tsv; tools/lang_sheet.py puts them together). Which
#                                                                  units: env PICKS, a file "code<tab>unit id" (and "<tab>new": made again each time, for one that does not live long), else tools/panel_lines.py --picks over all of PACKS
#
# env: LANGS (codes, default all twelve; battle: de-DE ru-RU ja-JP ko-KR zh-CN zh-TW tr-TR), PACKS as in boxmatch.sh, TIPS=0 no tooltips
# Every mode also writes debug/texts_<code>.tsv: tools/lang_left.py reads English and donor words out of those.
set -euo pipefail
cd "$(dirname "$0")/.."
[ $# -ge 2 ] || { sed -n '2,16p' "$0"; exit 2; }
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
    export EXTRA="{$SIX, \"fast\": false, \"start\": false, \"holdLobby\": $((${#L[@]} * 6 + 20)), \"seconds\": 5, \"maxSeconds\": 400}"
    # no art: then it may go to the other machine too, and the Tyranids, who need theirs, stay out
    export NOART=1; [ $MODE = lobby ] || set -- PretendOnline=private "$@"
    exec tools/box_away.sh tau "$OUT" LobbySlots=1:cus,2:gua,3:csm,4:vot "LangTour=$(IFS=,; echo "${L[*]}")" "$@" ;;
  texts)
    ID=$1 OUT=$2; shift 2; duel $ID; S=40; o texts en; export SECS=120 MAXREAL=500 EXTRA="{$SIX}" ;;
  panel)   # slot 1 is an Ork player without a pack; the units are put down beside his headquarters and selected one after the other
    OUT=$1; shift; : "${PACKS:?the pack repos}"; L=(${LANGS:-de-DE ru-RU pl-PL tr-TR ja-JP}); PY=/usr/bin/python3
    T=${TMPDIR:-/tmp}/panel-$(basename "$OUT"); rm -rf "$T"; mkdir -p "$T"; S=
    [ -n "${PICKS:-}" ] || { PICKS=$T/picks.tsv; $PY tools/panel_lines.py $PACKS "$(IFS=,; echo "${L[*]}")" --picks | awk -F'\t' 'NF>3{print $1 "\t" $3}' > "$PICKS"; }
    for r in $PACKS; do   # the tables as they are now, and the pictures: the run may have to wait, and a worktree has no out/
      d=$T/$(basename "$r"); mkdir -p "$d"; cp -r "$r/pack" "$d/pack"
      a=$($PY -c 'import sys; sys.path.insert(0, "tools"); import panel_lines; print(panel_lines.art(sys.argv[1]) or "")' "$r"); [ -z "$a" ] || ln -s "${a%/out/*}/out" "$d/out"; S="$S $d"
    done
    export PACKS=${S# } NOART=cards SLOT=1 SECS=${SECS:-3000} MAXREAL=${MAXREAL:-1400} EXTRA="{$SIX}"; S=; n=0
    ID=$($PY -c 'import sys; sys.path.insert(0, "tools"); import text_check; print(text_check.Pack(sys.argv[1]).id)' "${PACKS%% *}")
    for u in $(cut -f2 "$PICKS" | sort -u); do S=4 o spawn "$u" $((60 + n % 10 * 9)) $((-330 + n / 10 * 9)); n=$((n + 1)); done
    N=$((N + 60))
    for l in "${L[@]}"; do
      S=50 o lang "$l"; S=12 o select none
      for u in $(awk -F'\t' -v l="$l" '$1 == l {print $2 ($3 == "new" ? "+" : "")}' "$PICKS" | sort -u); do
        case $u in *+) u=${u%+}; S=24 o spawn "$u" 50 -300 ;; esac
        S=8 o select "$u"; S=8 o panel "${l}_$u"
      done
    done
    set -- LobbySlots= Census=false "$@" ;;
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
