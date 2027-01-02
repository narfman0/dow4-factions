#!/usr/bin/env bash
# The lobby side of packs online, without going online: a skirmish lobby that the plugin takes for a multiplayer lobby ([Test] PretendOnline),
# with made-up players in it. Pictures of the popups (factions/online_popup_N.png) and a log.
#
#   [MODE=...] tools/online_lobby.sh <out dir, absolute> ["<pack ids>"]      default packs: dke tau dgu, picked on slots 1 2 3
#
# MODE=switch  the lobby is public, then private, then public again; the faction lists of each state
#      block   another player who differs in one way after the other, 6 s each (PLAYERS); then the start is asked for and has to be blocked
#      warn    the same with Check = warn: the popups come, the match starts
#      guest   a player whose version differs; his host starts all the same: our side has to leave the lobby before anything is loaded
#      start   a difference that is put right; the match starts, is recorded (online/), and at tick FAILAT a part of the plugin fails on
#              purpose: the match has to end with a message (FAILAT=-1: while the battle is set up)
#      rematch after 40 s of battle back to the lobby, as with the button of the result screen, and the start is asked for again: it has to work,
#              and both matches are recorded. OLD=1: the lobby before the battle is not forgotten, as before 2026-12-30: blocked, wrongly
# PLAYERS="Alex=same>fail" with block or guest: our own check fails on this PC: that has to block, or leave the lobby, too
# env: PLAYERS (see plugin/Gate.cs, Pretend), FAILAT=1200 (0 = never), DOW4_BOX, DOW4_MODS as in boxmatch.sh. No art is installed.
# Needs AutoPlay with "holdLobby" (dow4-mods).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); OUT=${1:?out dir}; IDS=${2:-dke tau dgu}; MODE=${MODE:-switch}
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}; B=$BOX/game/DawnOfWar4/BepInEx; P=$B/plugins/DoW4Factions; CFG=$B/config/narfman0.dow4.factions.cfg
MODS=$(cd "${DOW4_MODS:-$ROOT/../dow4-mods}" && pwd)
read -r A1 A2 A3 <<< "$IDS"
SLOTS=1:$A1${A2:+,2:$A2}${A3:+,3:$A3}; LAST=${A3:-$A1}
ALL="Alex=none>plugin>settings>missing:$LAST>pack:$LAST>left:sob>same>pack:$LAST"
MAP='"scenario": "HiveCity_Manufactorum_Custom_OrkTest_6P", "mode": "lobby"'
case $MODE in
  switch) TEST="PretendOnline = switch\nFactionLists = true\n"; FILE=; REQ="{$MAP, \"start\": false, \"holdLobby\": 40, \"seconds\": 5, \"maxSeconds\": 300}" ;;
  block)  TEST="PretendOnline = private\nPretendPlayers = ${PLAYERS:-$ALL}\n"; FILE="Check = block"; REQ="{$MAP, \"holdLobby\": 66, \"seconds\": 5, \"maxSeconds\": 190}" ;;
  warn)   TEST="PretendOnline = private\nPretendPlayers = ${PLAYERS:-Alex=pack:$LAST}\n"; FILE="Check = warn"; REQ="{$MAP, \"holdLobby\": 25, \"seconds\": 10, \"maxSeconds\": 300}" ;;
  guest)  TEST="PretendOnline = private\nPretendPlayers = ${PLAYERS:-Alex=pack:$LAST}\nPretendStart = guest\n"; FILE="Check = block"; REQ="{$MAP, \"start\": false, \"holdLobby\": 45, \"seconds\": 5, \"maxSeconds\": 180}" ;;
  start)  TEST="PretendOnline = private\nPretendPlayers = ${PLAYERS:-Alex=pack:$LAST>same}\nFailAt = ${FAILAT:-1200}\n"; FILE="Check = block\nRecord = true"; REQ="{$MAP, \"holdLobby\": 30, \"seconds\": 0, \"maxSeconds\": 300, \"speed\": 5}" ;;
  rematch) TEST="PretendOnline = private\nPretendPlayers = ${PLAYERS:-Alex=same}\nPretendStart = rematch${OLD:+-old}\n"; FILE="Check = block\nRecord = true"; REQ="{$MAP, \"holdLobby\": 20, \"seconds\": 0, \"maxSeconds\": 330, \"speed\": 5}" ;;
  *) echo "MODE: switch, block, warn, guest, start, rematch" >&2; exit 2 ;;
esac
mkdir -p "$OUT"
# shellcheck source=box_wait.sh
. "$ROOT/tools/box_wait.sh"; box_wait
unset DIRECT      # the online lobby has not been tried without Steam
S=$(pgrep -u "$USER" -x steam | tail -1 || true)
if [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then echo "a Steam with a network runs on this machine: close it first" >&2; exit 3; fi
clear_factions "$B/plugins"; rm -rf "$P/debug" "$P/mp" "$P/online" "$P/online-test.txt" "$P/arena.tsv" "$P/packs"; mkdir -p "$P/packs" "$P/debug" "$B/config"
cp "$ROOT"/build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$P/"
for id in $IDS; do
  for d in "$ROOT"/../dow4-*/pack/pack.json; do
    [ ! -f "$(dirname "$d")/../.git" ] && grep -qE "\"id\": *\"$id\"" "$d" && rsync -aL --exclude /models --exclude /cards --exclude /audio "$(dirname "$d")/" "$P/packs/$id/"
  done
  [ -d "$P/packs/$id" ] || { echo "no pack $id" >&2; exit 2; }
done
# shellcheck disable=SC2059
{ printf "[General]\nEnabled = true\n[Test]\nLobbySlots = $SLOTS\n$TEST" > "$CFG"; [ -z "$FILE" ] || printf "$FILE\n" > "$P/online-test.txt"; }
cp "$CFG" "$OUT/config.cfg"; echo "$(sha256sum "$P/DoW4Factions.dll" | cut -d' ' -f1) plugin, MODE=$MODE, on $(uname -n)" > "$OUT/build.txt"
rc=0; "$MODS/tools/boxrun.sh" fx-online "$REQ" > "$OUT/boxrun.log" 2>&1 || rc=$?
rsync -a --delete "$HOME/dow4-test/runs/fx-online/shots" "$OUT/" || true
rsync -a --exclude /shots "$HOME/dow4-test/runs/fx-online/" "$OUT/"; rsync -a "$P/debug/" "$OUT/factions/"; [ ! -d "$P/online" ] || rsync -a "$P/online" "$OUT/"
rm -rf "$CFG" "$P/online-test.txt" "$P/online"      # nothing of it stays for the next run of anyone
grep -aE "online|gate|fault|lobby: slot|faction lists|failed|checksums" "$OUT/factions/factions.log" || true
exit $rc
