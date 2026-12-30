#!/usr/bin/env bash
# release_test.sh <name> <release zip | none> <AutoPlay request json> [key=value lines for [Test]...]
# Run the sandboxed game with exactly what a release zip holds, as a player would install it (unpacked into the
# game folder), then take the plugin out again. Results: ~/dow4-test/runs/<name> (plugin logs in debug/).
# "none" = no faction plugin: the baseline. Waits for a run of another session to end first.
set -uo pipefail
NAME=$1 ZIP=$2 REQ=$3; shift 3
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}; G=$BOX/game/DawnOfWar4; B=$G/BepInEx; O=$HOME/dow4-test/runs/$NAME
MODS=${DOW4_MODS:-$HOME/workspace/dow4-mods}
. "$(dirname "$0")/box_wait.sh"; box_wait || exit 3
S=$(pgrep -u "$USER" -x steam | tail -1 || true)
if [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then echo "an online Steam runs here: not started"; exit 3; fi
clean() { rm -rf "$G/READ ME FIRST.txt" "$B/plugins/DoW4Factions" "$B/config/narfman0.dow4.factions.cfg"; }
clean; rm -rf "$O"; mkdir -p "$O"
if [ "$ZIP" != none ]; then
  unzip -qo "$ZIP" -d "$G"
  { echo "[General]"; echo "Enabled = true"; echo "[Test]"; echo "Census = true"; for kv in "$@"; do echo "${kv%%=*} = ${kv#*=}"; done; } > "$B/config/narfman0.dow4.factions.cfg"
  sha256sum "$B/plugins/DoW4Factions/DoW4Factions.dll" | tee "$O/dll.sha256"
fi
if [ -n "${PICTURE:-}" ]; then printf 'RES=%s\nQUALITY=%s\n' $PICTURE > "$BOX/picture"; fi   # "1920x1080 medium", see dow4-mods tools/sandbox.sh
"$MODS/tools/boxrun.sh" "$NAME" "$REQ" > "$O/boxrun.log" 2>&1; echo "$NAME: boxrun exit $?"
[ "$ZIP" = none ] || cp -r "$B/plugins/DoW4Factions/debug" "$O/debug" 2>/dev/null
[ ! -d "$B/plugins/DoW4Factions/online" ] || cp -r "$B/plugins/DoW4Factions/online" "$O/online"     # recordings of online battles (online_zip.py)
clean
cat "$O/boxrun.log"; tail -4 "$O/autoplay.log" 2>/dev/null
