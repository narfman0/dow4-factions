#!/usr/bin/env bash
# The owner's side of an online test evening (docs/online-evening.md): puts the test version into the installed game and afterwards
# everything back as it was. Runs ON the machine with the game and touches only BepInEx/plugins, BepInEx/config and ~/dow4-evening:
#
#   scp <zip> <host>:dow4-evening/test.zip ; ssh <host> 'bash -s' -- <command> < tools/online_evening.sh
#
#   status             what is installed now
#   prepare            all plugins and settings go to ~/dow4-evening/before, the test version from ~/dow4-evening/test.zip goes in
#   differ             another version of one faction on purpose (an empty line more in PACK's units.json): the start has to be blocked
#   same               the test version's own file again
#   warn, block        differences only warn, or block the start (online-test.txt; read when a lobby opens, so the game may stay open)
#   collect            the recordings so far as ~/dow4-evening/recording-<time>.zip
#   restore            collect, take the test version out, everything of before back in place, and compare it with the list made by prepare
#
# env: GAME = the folder with DawnOfWar4.exe, EVENING = the folder for all of it (default ~/dow4-evening), PACK=dgu.
# Refuses while the game runs (all but status, warn, block and collect). Nothing is deleted but the test version itself.
set -euo pipefail
GAME=${GAME:-$HOME/.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4}; E=${EVENING:-$HOME/dow4-evening}; PACK=${PACK:-dgu}
B=$GAME/BepInEx; P=$B/plugins; F=$P/DoW4Factions; CFG=narfman0.dow4.factions.cfg; ZIP=$E/test.zip; UNITS=BepInEx/plugins/DoW4Factions/packs/$PACK/units.json
die() { echo "STOP: $*" >&2; exit 1; }
idle() { [ -z "$(ps -eo args | grep '^[A-Z]:.*[D]awnOfWar4\.exe' || true)" ] || die "the game runs: close it first"; }
prepared() { [ -e "$E/before/list" ]; }
list() { (cd "$1" && find plugins config -type f -printf '%s %P %h\n' | LC_ALL=C sort); }      # size and place of every file
version() { [ -f "$F/DoW4Factions.dll" ] && sha256sum "$F/DoW4Factions.dll" | cut -c1-8 || echo none; }
[ -d "$P" ] || die "no BepInEx/plugins in $GAME"

case ${1:-} in
  status)
    prepared && echo "the TEST VERSION is installed; what was there before is in $E/before" || echo "normal install, no test version"
    echo "plugins: $(ls "$P" | tr '\n' ' ')"; echo "DoW4 Factions build $(version); online-test.txt: $(grep -v '^#' "$F/online-test.txt" 2>/dev/null | tr '\n\r' '; ' || true)"
    prepared && { unzip -p "$ZIP" "$UNITS" | cmp -s - "$GAME/$UNITS" && echo "$PACK: as in the test version" || echo "$PACK: ANOTHER VERSION on purpose"; } || true ;;
  prepare)
    idle; prepared && die "already prepared (restore first)"; [ -f "$ZIP" ] || die "no $ZIP"
    [ ! -e "$E/before" ] || die "$E/before is there without a list: look at it by hand"
    unzip -tq "$ZIP" >/dev/null || die "the zip is damaged"
    mkdir -p "$E/before.part"; list "$B" > "$E/before.part/list.part"
    cp -a "$B/config" "$E/before.part/config"; mkdir "$E/before.part/plugins"; mv "$E/before.part" "$E/before"
    mv "$E/before/list.part" "$E/before/list"      # from here on restore works, whatever happens below
    find "$P" -mindepth 1 -maxdepth 1 -exec mv -t "$E/before/plugins" {} +
    unzip -qo "$ZIP" 'BepInEx/*' -d "$GAME"
    # his colours stay, the [Test] section goes: leftovers in there count as a difference between two players
    [ ! -f "$B/config/$CFG" ] || awk '{ l=$0; sub(/\r$/, "", l) } l ~ /^\[/ { skip = l == "[Test]" || l == "[Multiplayer]" } !skip' "$E/before/config/$CFG" > "$B/config/$CFG"
    echo "test version installed: build $(version), $(ls "$F/packs" | wc -l) factions; $(wc -l < "$E/before/list") files put aside" ;;
  differ)
    idle; prepared || die "not prepared"; echo >> "$GAME/$UNITS"; echo "$PACK is another version now: the start has to be blocked" ;;
  same)
    idle; prepared || die "not prepared"; unzip -qo "$ZIP" "$UNITS" -d "$GAME"; echo "$PACK is the test version again" ;;
  warn|block)
    prepared || die "not prepared"; sed -i "s/^Check = [a-z]*/Check = $1/" "$F/online-test.txt"; grep '^Check' "$F/online-test.txt" ;;
  collect)
    [ -d "$F/online" ] || { echo "no recordings yet"; exit 0; }
    o=$E/recording-$(date +%Y%m%d-%H%M%S).zip; (cd "$F" && zip -qr "$o" online); echo "$o: $(ls "$F/online" | wc -l) battles" ;;
  restore)
    idle; prepared || die "not prepared: nothing to put back"
    if [ -d "$F/online" ]; then o=$E/recording-$(date +%Y%m%d-%H%M%S).zip; (cd "$F" && zip -qr "$o" online); echo "recordings: $o"; fi
    # anything but the test version that came in since (a plugin installed during the evening) is kept
    rm -rf "$F"; if [ -n "$(ls -A "$P")" ]; then mkdir -p "$E/new"; find "$P" -mindepth 1 -maxdepth 1 -exec mv -t "$E/new" {} +; echo "new plugins kept in $E/new: $(ls "$E/new" | tr '\n' ' ')"; fi
    find "$E/before/plugins" -mindepth 1 -maxdepth 1 -exec mv -t "$P" {} +
    rm -rf "$B/config"; cp -a "$E/before/config" "$B/config"
    if diff <(list "$B") "$E/before/list" > "$E/restore.diff"; then
      mv "$E/before" "$E/before-done-$(date +%Y%m%d-%H%M%S)"; echo "everything is back as it was: $(ls "$P" | tr '\n' ' ')(build $(version))"
    else echo "NOT the same as before, see $E/restore.diff:" >&2; head -5 "$E/restore.diff" >&2; exit 1; fi ;;
  *) echo "status, prepare, differ, same, warn, block, collect or restore" >&2; exit 2 ;;
esac
