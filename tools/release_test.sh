#!/usr/bin/env bash
# release_test.sh <name> "<release zip> [<zip> ...]" | none <AutoPlay request json> [key=value lines for [Test]...]
# Run the sandboxed game with exactly what release zips hold, as a player would install them (unpacked into the game folder one over the
# other, in the order given), then take everything of them out again. Results: ~/dow4-test/runs/<name>: the plugin's log in debug/, every copy of
# the DLL in dll.sha256, the plugin folders and packs in installed.txt; which copy ran is in LogOutput.log and the head of debug/factions.log.
# "none" = no faction plugin: the baseline. Waits for a run of another session to end first.
set -uo pipefail
NAME=$1 ZIP=$2 REQ=$3; shift 3
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}; G=$BOX/game/DawnOfWar4; B=$G/BepInEx; O=$HOME/dow4-test/runs/$NAME
MODS=${DOW4_MODS:-$HOME/workspace/dow4-mods}
. "$(dirname "$0")/box_wait.sh"; box_wait || exit 3
# DIRECT=1: no Steam, the game's exe without Valve's wrapper (dow4-mods tools/boxrun.sh)
S=; [ -n "${DIRECT:-}" ] || S=$(pgrep -u "$USER" -x steam | tail -1 || true)
if [ -n "${DIRECT:-}" ]; then :
elif [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then echo "an online Steam runs here: not started"; exit 3; fi
clean() { clear_factions "$B/plugins"; rm -rf "$G/READ ME FIRST.txt" "$B/plugins/DoW4Factions" "$B/config/narfman0.dow4.factions.cfg"; }
trap 'clean; kill $BOX_MARK 2>/dev/null' EXIT; trap 'exit 143' TERM INT HUP      # a copy left behind would run in place of the next test's
clean; rm -rf "$O"; mkdir -p "$O"
if [ "$ZIP" != none ]; then
  for z in $ZIP; do unzip -qo "$z" -d "$G" || { echo "$z: cannot be unpacked"; exit 2; }; echo "$(basename "$z") $(sha256sum < "$z" | cut -c1-16)"; done > "$O/zips.txt"
  { echo "[General]"; echo "Enabled = true"; echo "[Test]"; echo "Census = true"; for kv in "$@"; do echo "${kv%%=*} = ${kv#*=}"; done; } > "$B/config/narfman0.dow4.factions.cfg"
  (cd "$B/plugins" && sha256sum ./*/DoW4Factions.dll) | tee "$O/dll.sha256"
  echo "$(wc -l < "$O/zips.txt") zips, on $(uname -n)" > "$O/build.txt"
  (cd "$B/plugins" && for p in */packs/*/; do echo "$p $(cat "$p/needs-plugin.txt" 2>/dev/null)"; done) > "$O/installed.txt"
fi
if [ -n "${PICTURE:-}" ]; then printf 'RES=%s\nQUALITY=%s\n' $PICTURE > "$BOX/picture"; fi   # "1920x1080 medium", see dow4-mods tools/sandbox.sh
"$MODS/tools/boxrun.sh" "$NAME" "$REQ" > "$O/boxrun.log" 2>&1; echo "$NAME: boxrun exit $?"
[ "$ZIP" = none ] || cp -r "$B/plugins/DoW4Factions/debug" "$O/debug" 2>/dev/null
for d in "$B"/plugins/*/debug; do case "$d" in */DoW4Factions/debug|*'*'*) ;; *) cp -r "$d" "$O/debug-$(basename "$(dirname "$d")")" ;; esac; done      # 0.7.0 and older write beside their DLL
[ ! -d "$B/plugins/DoW4Factions/online" ] || cp -r "$B/plugins/DoW4Factions/online" "$O/online"     # recordings of online battles (online_zip.py)
cat "$O/boxrun.log"; tail -4 "$O/autoplay.log" 2>/dev/null
