#!/usr/bin/env bash
# The lobby side of packs online, without going online: a skirmish lobby that the plugin takes for a multiplayer lobby which is public, then
# private, then public again ([Test] PretendOnline=switch). Pictures of the popups and faction lists, and a log of what each state offers.
#
#   tools/online_lobby.sh <out dir, absolute> ["<pack ids>"]      default packs: dke tau eld, picked on slots 1 2 3
#
# Needs AutoPlay with "holdLobby" (dow4-mods). DOW4_BOX, DOW4_MODS as in boxmatch.sh. No art is installed.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd); OUT=${1:?out dir}; IDS=${2:-dke tau eld}
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}; B=$BOX/game/DawnOfWar4/BepInEx; P=$B/plugins/DoW4Factions; CFG=$B/config/narfman0.dow4.factions.cfg
MODS=$(cd "${DOW4_MODS:-$ROOT/../dow4-mods}" && pwd)
mkdir -p "$OUT"
# shellcheck source=box_wait.sh
. "$ROOT/tools/box_wait.sh"; box_wait
S=$(pgrep -u "$USER" -x steam | tail -1 || true)
if [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then echo "a Steam with a network runs on this machine: close it first" >&2; exit 3; fi
rm -rf "$P/debug" "$P/mp" "$P/arena.tsv" "$P/packs"; mkdir -p "$P/packs" "$P/debug" "$B/config"
cp "$ROOT"/build/DoW4Factions/{DoW4Factions,NVorbis}.dll "$P/"
for id in $IDS; do
  for d in "$ROOT"/../dow4-*/pack/pack.json; do
    [ ! -f "$(dirname "$d")/../.git" ] && grep -qE "\"id\": *\"$id\"" "$d" && rsync -aL --exclude /models --exclude /cards --exclude /audio "$(dirname "$d")/" "$P/packs/$id/"
  done
  [ -d "$P/packs/$id" ] || { echo "no pack $id" >&2; exit 2; }
done
printf '[General]\nEnabled = true\n[Test]\nPretendOnline = switch\nFactionLists = true\nLobbySlots = 1:dke,2:tau,3:eld\n' > "$CFG"
rc=0; "$MODS/tools/boxrun.sh" fx-online '{"scenario": "HiveCity_Manufactorum_Custom_OrkTest_6P", "mode": "lobby", "start": false, "holdLobby": 40, "seconds": 5, "maxSeconds": 300}' > "$OUT/boxrun.log" 2>&1 || rc=$?
rsync -a "$HOME/dow4-test/runs/fx-online/" "$OUT/"; rsync -a "$P/debug/" "$OUT/factions/"; rm -f "$CFG"
grep -E "online|lobby: slot|faction lists|failed" "$OUT/factions/factions.log" || true
exit $rc
