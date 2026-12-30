#!/usr/bin/env bash
# tools/online_evening.sh on a made-up game folder: put aside, install, differ, same, collect, restore; then every command cut off at every
# line and in the middle of its slow steps, and given again. No game, nothing outside a temp folder. Takes about a minute and a half.
set -euo pipefail
X=${SCRIPT:-$(cd "$(dirname "$0")" && pwd)/online_evening.sh}      # SCRIPT=<another one>: does this check find a fault put in on purpose?
S=$(mktemp -d); trap 'kill $(jobs -p) 2>/dev/null; rm -rf "$S"' EXIT
export GAME=$S/game EVENING=$S/ev; B=$GAME/BepInEx; F=$B/plugins/DoW4Factions; N=0
ok() { N=$((N + 1)); echo "ok   $1"; }
bad() { echo "FAIL $1"; [ ! -s "$S/out" ] || sed 's/^/     | /' "$S/out"; exit 1; }
run() { bash "$X" "$@" > "$S/out" 2>&1; }
says() { grep -qF -- "$1" "$S/out" || bad "it should say: $1"; }
sums() { (cd "$B" && find . -type f -exec sha256sum {} + | LC_ALL=C sort -k2); }
same_as_before() { sums | cmp -s - "$S/before" || { sums | diff - "$S/before" | head -5; bad "$1: not the same as before"; }; }
game_runs() { bash -c 'exec -a "Z:/x/DawnOfWar4.exe" sleep 30' & sleep 0.5; }

mkdir -p "$B/plugins/DoW4CustomMaps/recipes" "$B/plugins/With Space" "$F/packs/dgu" "$F/packs/csm" "$B/config" "$EVENING"
echo dll-old > "$F/DoW4Factions.dll"; echo '{"old":1}' > "$F/packs/dgu/units.json"; echo x > "$F/packs/csm/units.json"
echo m > "$B/plugins/DoW4CustomMaps/recipes/a.json"; echo s > "$B/plugins/With Space/a b.dll"; echo l > "$B/plugins/loose.dll"; echo c > "$B/config/BepInEx.cfg"
printf '[Colours]\r\n\r\ndgu = Plague\r\n\r\n[Multiplayer]\r\n\r\nPacks = false\r\n\r\n[Test]\r\n\r\nSlots = 1:x\r\n\r\n[Models]\r\nMeleeStrikes = true\r\n' > "$B/config/narfman0.dow4.factions.cfg"
sums > "$S/before"
D=$S/z/BepInEx/plugins/DoW4Factions; mkdir -p "$D/packs/dgu"; echo dll-new > "$D/DoW4Factions.dll"; echo '{"new":1}' > "$D/packs/dgu/units.json"; echo 'Check = block' > "$D/online-test.txt"
echo hi > "$S/z/READ ME FIRST.txt"

run status; says "normal install"; ok "status before"
if run prepare; then bad "prepare without a zip"; fi; says "no $EVENING/test.zip"; ok "no zip: nothing happens"
same_as_before "no zip"
(cd "$S/z" && zip -qr "$EVENING/test.zip" . -x '*online-test.txt')
if run prepare; then bad "prepare with another zip"; fi; says "no test version"; same_as_before "another zip"; ok "a zip without the mark is refused"
rm "$EVENING/test.zip"; (cd "$S/z" && zip -qr "$EVENING/test.zip" .)
if run restore; then bad "restore without prepare"; fi; ok "restore needs prepare"
cp -a "$S/game" "$S/game0"; cp -a "$S/ev" "$S/ev0"      # the start of every test below

run prepare; says "test version installed"; ok "prepare"
[ "$(ls "$B/plugins")" = DoW4Factions ] && [ "$(ls "$F/packs")" = dgu ] || bad "other plugins or packs are still there"
[ ! -e "$GAME/READ ME FIRST.txt" ] || bad "the instructions landed in the game folder"; ok "only the test version is there"
c=$(tr -d '\r' < "$B/config/narfman0.dow4.factions.cfg"); case "$c" in *Slots*|*"Packs = false"*) bad "old settings are left" ;; *"dgu = Plague"*MeleeStrikes*) ok "colours kept, test and multiplayer settings gone" ;; *) bad "the colours are gone" ;; esac
if run prepare; then bad "prepare twice"; fi; says "already prepared"; ok "not twice"
run differ; run status; says "ANOTHER VERSION"; ok "differ"
/usr/bin/python3 -c 'import json,sys; json.load(open(sys.argv[1]))' "$F/packs/dgu/units.json" || bad "units.json is broken"; ok "the other version can still be read"
run same; run status; says "dgu: as in the test version"; ok "same"
run warn; says "Check = warn"; run block; says "Check = block"; ok "warn and block"
run collect; says "no recording and no log yet"; ok "collect before the first start"
mkdir "$F/debug"; echo "part 1" > "$F/debug/factions.log"      # a lobby without a battle: no folder online
run collect; says "0 battles, the log of the last start"; unzip -p "$(ls -t "$EVENING"/recording-*.zip | head -1)" debug/factions.log | grep -q "part 1" || bad "the log of part 1 is lost"; ok "collect keeps the log when there was no battle"
echo "part 3" > "$F/debug/factions.log"
mkdir -p "$F/online/b1" "$B/plugins/NewThing"; echo t > "$F/online/b1/checksums.tsv"; echo n > "$B/plugins/NewThing/n.dll"; echo changed > "$B/config/BepInEx.cfg"
game_runs
if run restore; then bad "restore with the game running"; fi; says "the game runs"; ok "refuses while the game runs"
kill %1; wait %1 2>/dev/null || true
run collect; says "1 battles"; ok "collect"
rm "$EVENING"/recording-*.zip; cp -a "$S/game" "$S/game1"; cp -a "$S/ev" "$S/ev1"      # the end of an evening
recorded() { local z; for z in "$EVENING"/recording-*.zip; do unzip -p "$z" online/b1/checksums.tsv 2>/dev/null | grep -q t && unzip -p "$z" debug/factions.log | grep -q "part 3" && return 0; done; bad "$1: no recording kept"; }
kept() { [ -n "$(find "$EVENING" "$B" -path '*/NewThing/n.dll')" ] || bad "$1: a plugin installed meanwhile was lost"; }
run restore; says "everything is back"; ok "restore"
same_as_before restore; ok "every file as before"
kept restore; [ ! -e "$B/plugins/NewThing" ] || bad "the new plugin is still installed"; ok "a plugin installed meanwhile is kept"
recorded restore; ok "the recording and the log are kept"
[ "$(cat "$EVENING"/new-*/config/BepInEx.cfg)" = changed ] || bad "the settings of the evening are gone"; ok "the settings of the evening are kept"
if run restore; then bad "restore twice"; fi; says "not prepared"; same_as_before "restore twice"; ok "a second restore does nothing"

from() { rm -rf "$S/game" "$S/ev"; cp -a "$S/game$1" "$S/game"; cp -a "$S/ev$1" "$S/ev"; }
# the case that lost his plugin once: something differs, restore is given again and again
from 1; echo more >> "$EVENING/before/plugins/loose.dll"
for i in 1 2 3; do if run restore; then bad "restore $i should find a difference"; fi; says "NOT the same"; [ "$(cat "$F/DoW4Factions.dll")" = dll-old ] || bad "restore $i took his own DoW4Factions away"; done
if run differ; then bad "differ on his own plugin"; fi; if run same; then bad "same on his own plugin"; fi; [ "$(cat "$F/packs/dgu/units.json")" = '{"old":1}' ] || bad "his own units.json was changed"
echo l > "$B/plugins/loose.dll"; run restore; same_as_before "after the difference is gone"; ok "restore given again after a difference: his own plugin stays"
from 1; rm "$F/online-test.txt"; run restore; same_as_before "without the mark"; [ -n "$(find "$EVENING"/new-*/plugins/DoW4Factions -name checksums.tsv)" ] || bad "a DoW4Factions without the mark was deleted"; ok "a DoW4Factions without the mark is kept, not deleted"
from 0; mkdir -p "$EVENING/before.part/config"; echo old > "$EVENING/before.part/config/x"; run prepare; [ ! -e "$EVENING/before/config/config" ] && [ ! -e "$EVENING/before/config/x" ] || bad "settings of an earlier try are mixed in"; run restore; same_as_before "before.part"; ok "a left-over before.part is cleared"
from 0; echo x > "$F/online-test.txt"; if run prepare; then bad "prepare over a test version"; fi; says "nothing was put aside"; ok "a test version nobody prepared is not touched"

# ---- cut off at every command: CUT=n kills the shell in front of its n-th one ----
{ sed -n '1p' "$X"; echo 'set -T; __n=0; trap '"'"'[ "$BASHPID" != "$$" ] || [ "$((++__n))" != "$CUT" ] || kill -9 $$'"'"' DEBUG'; sed '1d' "$X"; } > "$S/cut.sh"
# the loops run in a subshell of their own: there the count goes on from the shell's, and the whole script dies
{ sed -n '1p' "$X"; echo 'set -T; __n=0; trap '"'"'[ "$((++__n))" != "$CUT" ] || kill -9 $$ $BASHPID'"'"' DEBUG'; sed '1d' "$X"; } > "$S/cut2.sh"
finish() {      # after a cut: what a person may do next, and it always has to end in the state of before
  local how=$1 what=$2
  case $how in
    restore) if prepared_now; then run restore || bad "$what: restore fails"; fi ;;
    restore2) if prepared_now; then run restore || bad "$what: restore fails"; fi; run restore || true ;;
    again) if run prepare; then [ -f "$F/online-test.txt" ] && [ "$(ls "$B/plugins")" = DoW4Factions ] || bad "$what: prepare again is not complete"; else grep -q "already prepared" "$S/out" || bad "$what: prepare again fails"; fi
           run restore || bad "$what: restore after it fails" ;;
  esac
  same_as_before "$what, then $how"
  [ -z "$(ls -d "$B"/evening.* 2>/dev/null)" ] && [ ! -e "$EVENING/before" ] || bad "$what, then $how: something is left over"
}
prepared_now() { [ -e "$EVENING/before/list" ]; }
cuts=0
for script in cut cut2; do
  for how in restore restore2 again; do
    n=0; while :; do
      n=$((n + 1)); from 0
      if (CUT=$n bash "$S/$script.sh" prepare > "$S/out" 2>&1; exit $?) 2>/dev/null; then break; fi
      cuts=$((cuts + 1)); finish $how "prepare cut off at $n"
    done
    [ $n -gt 15 ] || bad "only $n places to cut prepare"
  done
  for how in restore restore2; do
    n=0; while :; do
      n=$((n + 1)); from 1
      if (CUT=$n bash "$S/$script.sh" restore > "$S/out" 2>&1; exit $?) 2>/dev/null; then break; fi
      cuts=$((cuts + 1)); run differ || true; run same || true; run warn || true      # must not touch his own files
      finish $how "restore cut off at $n"; recorded "restore cut off at $n"; kept "restore cut off at $n"
    done
    [ $n -gt 15 ] || bad "only $n places to cut restore"
  done
done
ok "prepare and restore cut off in front of every command, $cuts times: always back to the state of before"

# ---- cut off in the middle of a slow step: the tool does half of its work, then the script is killed ----
mkdir "$S/half"
for t in rm cp unzip awk zip; do printf '#!/usr/bin/env bash\nexec /usr/bin/env bash "%s/half.sh" %s "$@"\n' "$S" $t > "$S/half/$t"; chmod +x "$S/half/$t"; done
cat > "$S/half.sh" <<'EOF'
t=$1; shift; real=/usr/bin/$t; n=$(($(cat "$COUNT") + 1)); echo $n > "$COUNT"
[ $n = "$AT" ] || exec "$real" "$@"
last=${*: -1}
case $t in
  rm) find "$last" -type f 2>/dev/null | LC_ALL=C sort -r | head -2 | while IFS= read -r f; do /usr/bin/rm -f "$f"; done ;;      # the mark first
  cp) /usr/bin/cp -a "$@"; find "$last" -type f | head -1 | while IFS= read -r f; do /usr/bin/rm -f "$f"; done ;;
  unzip) case "$1" in -qo) /usr/bin/unzip "$@"; [ ! -d "$last" ] || find "$last/BepInEx" \( -name DoW4Factions.dll -o -name online-test.txt \) -exec /usr/bin/rm -f {} + ;; esac ;;
  awk) echo half ;;
  zip) echo half > "$2" ;;
esac
p=$PPID; while [ "$(ps -o args= -p "$p" | grep -c online_evening.sh)" = 0 ] && [ "$p" -gt 1 ]; do p=$(ps -o ppid= -p "$p" | tr -d ' '); done
top=$p; while [ "$(ps -o args= -p "$(ps -o ppid= -p "$top" | tr -d ' ')" | grep -c 'online_evening.sh ')" != 0 ]; do top=$(ps -o ppid= -p "$top" | tr -d ' '); done
kill -9 "$top" "$p"
EOF
export COUNT=$S/count; cuts=0
for how in restore again; do for at in 1 2 3 4 5 6 7 8 9 10; do
  from 0; echo 0 > "$COUNT"
  if (AT=$at PATH=$S/half:$PATH bash "$X" prepare > "$S/out" 2>&1; exit $?) 2>/dev/null; then break; fi
  cuts=$((cuts + 1)); finish $how "prepare cut off inside tool call $at"
done; done
for at in 1 2 3 4 5 6 7 8 9 10; do
  from 1; echo 0 > "$COUNT"
  if (AT=$at PATH=$S/half:$PATH bash "$X" restore > "$S/out" 2>&1; exit $?) 2>/dev/null; then break; fi
  cuts=$((cuts + 1)); finish restore2 "restore cut off inside tool call $at"; recorded "restore cut off inside tool call $at"; kept "restore cut off inside tool call $at"
done
[ $cuts -ge 10 ] || bad "only $cuts cuts inside a tool"
ok "cut off inside rm, cp, unzip, awk and zip, $cuts times: always back to the state of before"
echo "$N checks, 0 failed"
