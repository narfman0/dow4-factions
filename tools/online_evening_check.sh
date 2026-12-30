#!/usr/bin/env bash
# tools/online_evening.sh on a made-up game folder: put aside, install, differ, same, collect, restore. No game, nothing outside a temp folder.
set -euo pipefail
X=$(cd "$(dirname "$0")" && pwd)/online_evening.sh
S=$(mktemp -d); trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$S"' EXIT
export GAME=$S/game EVENING=$S/ev; B=$GAME/BepInEx; N=0
ok() { N=$((N + 1)); echo "ok   $1"; }
bad() { echo "FAIL $1"; exit 1; }
run() { bash "$X" "$@" > "$S/out" 2>&1; }
says() { grep -qF -- "$1" "$S/out" || { cat "$S/out"; bad "it should say: $1"; }; }
sums() { (cd "$B" && find . -type f -exec sha256sum {} + | LC_ALL=C sort -k2); }

mkdir -p "$B/plugins/DoW4CustomMaps/recipes" "$B/plugins/With Space" "$B/plugins/DoW4Factions/packs/dgu" "$B/plugins/DoW4Factions/packs/csm" "$B/config" "$EVENING"
echo dll-old > "$B/plugins/DoW4Factions/DoW4Factions.dll"; echo '{"old":1}' > "$B/plugins/DoW4Factions/packs/dgu/units.json"; echo x > "$B/plugins/DoW4Factions/packs/csm/units.json"
echo m > "$B/plugins/DoW4CustomMaps/recipes/a.json"; echo s > "$B/plugins/With Space/a b.dll"; echo c > "$B/config/BepInEx.cfg"
printf '[Colours]\r\n\r\ndgu = Plague\r\n\r\n[Multiplayer]\r\n\r\nPacks = false\r\n\r\n[Test]\r\n\r\nSlots = 1:x\r\n\r\n[Models]\r\nMeleeStrikes = true\r\n' > "$B/config/narfman0.dow4.factions.cfg"
sums > "$S/before"
D=$S/z/BepInEx/plugins/DoW4Factions; mkdir -p "$D/packs/dgu"; echo dll-new > "$D/DoW4Factions.dll"; echo '{"new":1}' > "$D/packs/dgu/units.json"; echo 'Check = block' > "$D/online-test.txt"
echo hi > "$S/z/READ ME FIRST.txt"

run status; says "normal install"; ok "status before"
if run prepare; then bad "prepare without a zip"; fi; says "no $EVENING/test.zip"; ok "no zip: nothing happens"
sums | cmp -s - "$S/before" || bad "touched something"
(cd "$S/z" && zip -qr "$EVENING/test.zip" .)
if run restore; then bad "restore without prepare"; fi; ok "restore needs prepare"
run prepare; says "test version installed"; ok "prepare"
[ "$(ls "$B/plugins")" = DoW4Factions ] && [ "$(ls "$B/plugins/DoW4Factions/packs")" = dgu ] || bad "other plugins or packs are still there"
[ ! -e "$GAME/READ ME FIRST.txt" ] || bad "the instructions landed in the game folder"; ok "only the test version is there"
c=$(tr -d '\r' < "$B/config/narfman0.dow4.factions.cfg"); case "$c" in *Slots*|*"Packs = false"*) bad "old settings are left" ;; *"dgu = Plague"*MeleeStrikes*) ok "colours kept, test and multiplayer settings gone" ;; *) bad "the colours are gone" ;; esac
if run prepare; then bad "prepare twice"; fi; says "already prepared"; ok "not twice"
run differ; run status; says "ANOTHER VERSION"; ok "differ"
/usr/bin/python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$B/plugins/DoW4Factions/packs/dgu/units.json" || bad "units.json is broken"; ok "the other version can still be read"
run same; run status; says "dgu: as in the test version"; ok "same"
run warn; says "Check = warn"; run block; says "Check = block"; ok "warn and block"
mkdir -p "$B/plugins/DoW4Factions/online/b1" "$B/plugins/NewThing"; echo t > "$B/plugins/DoW4Factions/online/b1/checksums.tsv"; echo changed > "$B/config/BepInEx.cfg"
bash -c 'exec -a "Z:/x/DawnOfWar4.exe" sleep 30' & sleep 0.5
if run restore; then bad "restore with the game running"; fi; says "the game runs"; ok "refuses while the game runs"
kill %1; wait %1 2>/dev/null || true
run collect; says "1 battles"; ok "collect"
run restore; says "everything is back"; ok "restore"
sums | cmp -s - "$S/before" || { sums | diff - "$S/before"; bad "not the same as before"; }; ok "every file as before"
[ -d "$EVENING/new/NewThing" ] || bad "a plugin installed meanwhile was lost"; ok "a plugin installed meanwhile is kept"
unzip -l "$(ls -t "$EVENING"/recording-*.zip | head -1)" | grep -q online/b1/checksums.tsv || bad "no recording kept"; ok "the recording is kept"
echo "$N checks, 0 failed"
