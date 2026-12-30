#!/usr/bin/env bash
# The owner's side of an online test evening (docs/online-evening.md): puts the test version into the installed game and afterwards
# everything back as it was. Runs ON the machine with the game and touches only BepInEx (plugins, config and two folders of its own,
# evening.part and evening.gone) and ~/dow4-evening:
#
#   scp <zip> <host>:dow4-evening/test.zip ; ssh <host> 'bash -s' -- <command> < tools/online_evening.sh
#
#   status             what is installed now
#   prepare            all plugins and settings go to ~/dow4-evening/before, the test version from ~/dow4-evening/test.zip goes in
#   differ             another version of one faction on purpose (an empty line more in PACK's units.json): the start has to be blocked
#   same               the test version's own file again
#   warn, block        differences only warn, or block the start (online-test.txt; read when a lobby opens, so the game may stay open)
#   collect            the recordings so far and the plugin's log as ~/dow4-evening/recording-<time>.zip. After every part: the log is
#                      overwritten when the game starts, and a lobby without a battle leaves nothing else
#   restore            collect, take the test version out, everything of before back in place, and compare it with the list made by prepare
#
# env: GAME = the folder with DawnOfWar4.exe, EVENING = the folder for all of it (default ~/dow4-evening), PACK=dgu.
# Refuses while the game runs (all but status, warn, block and collect).
#
# Any command may be cut off at any point and given again (tools/online_evening_check.sh tries every line). For that:
#   - Plugins are only ever renamed, never copied: before/plugins and BepInEx/plugins together always hold each of them once.
#   - The only plugin folder that is deleted is one with online-test.txt in it, the mark of the test version. It gets that mark before it
#     comes to its place (unpacked in evening.part, then renamed), and leaves its place in one step too (renamed to evening.gone).
#   - What is neither the test version nor one of the plugins of before is kept in ~/dow4-evening/new-<time>.
set -euo pipefail
GAME=${GAME:-$HOME/.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4}; E=${EVENING:-$HOME/dow4-evening}; PACK=${PACK:-dgu}
B=$GAME/BepInEx; P=$B/plugins; F=$P/DoW4Factions; CFG=narfman0.dow4.factions.cfg; ZIP=$E/test.zip; UNITS=BepInEx/plugins/DoW4Factions/packs/$PACK/units.json
MARK=online-test.txt; NOW=$(date +%Y%m%d-%H%M%S)-$$
die() { echo "STOP: $*" >&2; exit 1; }
idle() { [ -z "$(ps -eo args | grep '^[A-Z]:.*[D]awnOfWar4\.exe' || true)" ] || die "the game runs: close it first"; }
prepared() { [ -e "$E/before/list" ]; }                    # something was put aside
ready() { prepared && [ -e "$E/before/ready" ]; }          # and the test version is complete
testing() { [ -f "$F/$MARK" ]; }                           # the plugin in its place is the test version
installed() { ready && testing || die "the test version is not in place (prepare first; after a restore that was cut off: restore)"; }
list() { (cd "$1" && find plugins config -type f -printf '%s %P %h\n' | LC_ALL=C sort); }      # size and place of every file
version() { [ -f "$F/DoW4Factions.dll" ] && sha256sum "$F/DoW4Factions.dll" | cut -c1-8 || echo none; }
names() { find "$1" -mindepth 1 -maxdepth 1 -printf '%f\n' | LC_ALL=C sort; }
of_before() { grep -qxF -- "$1" "$E/before/names"; }
put() { [ ! -e "$2" ] && [ ! -L "$2" ] || die "$2 is there already, $1 stays where it is: look at it by hand"; mv -T -- "$1" "$2"; }
collect() {
  local what=() o=$E/recording-$NOW.zip
  [ ! -d "$F/online" ] || what+=(online)
  [ ! -f "$F/debug/factions.log" ] || what+=(debug/factions.log)
  [ ${#what[@]} -gt 0 ] || { echo "no recording and no log yet"; return 0; }
  (cd "$F" && zip -qr "$o" "${what[@]}")
  echo "$o: $({ ls "$F/online" 2>/dev/null || true; } | wc -l) battles$([ ! -f "$F/debug/factions.log" ] || echo ", the log of the last start")"
}
[ -d "$P" ] || [ -d "$E/before" ] || die "no BepInEx/plugins in $GAME"

case ${1:-} in
  status)
    if ready; then echo "the TEST VERSION is installed; what was there before is in $E/before"
    elif prepared; then echo "HALF PREPARED: prepare goes on with it, restore undoes it"
    else echo "normal install, no test version"; fi
    echo "plugins: $(ls "$P" | tr '\n' ' ')"; echo "DoW4 Factions build $(version); $MARK: $(grep -v '^#' "$F/$MARK" 2>/dev/null | tr '\n\r' '; ' || true)"
    if ready && testing; then unzip -p "$ZIP" "$UNITS" | cmp -s - "$GAME/$UNITS" && echo "$PACK: as in the test version" || echo "$PACK: ANOTHER VERSION on purpose"; fi ;;
  prepare)
    idle; ! ready || die "already prepared (restore first)"; [ -f "$ZIP" ] || die "no $ZIP"
    unzip -tq "$ZIP" >/dev/null || die "the zip is damaged"
    [ -n "$(unzip -Z1 "$ZIP" "BepInEx/plugins/DoW4Factions/$MARK" 2>/dev/null)" ] || die "this zip is no test version (no $MARK in it)"
    if ! prepared; then
      [ ! -e "$E/before" ] || die "$E/before is there without a list: look at it by hand"
      ! testing || die "a test version is installed already, but nothing was put aside: look at it by hand"
      [ "$(stat -c %d "$E")" = "$(stat -c %d "$P")" ] || die "$E is on another disk than the game: set EVENING to a folder on the same one"
      rm -rf "$E/before.part"; mkdir -p "$E/before.part/plugins"      # left by a try that was cut off; so far everything is still in place
      cp -a "$B/config" "$E/before.part/config"; names "$P" > "$E/before.part/names"; list "$B" > "$E/before.part/list"
      mv -T "$E/before.part" "$E/before"      # from here on restore works, whatever happens below
    fi
    names "$P" | while IFS= read -r n; do
      [ "$n" = DoW4Factions ] && testing && continue
      of_before "$n" || die "$P/$n came in since the first try: restore first"
      put "$P/$n" "$E/before/plugins/$n"
    done
    if ! testing; then
      rm -rf "$B/evening.part"; mkdir "$B/evening.part"
      unzip -qo "$ZIP" 'BepInEx/plugins/DoW4Factions/*' -d "$B/evening.part"
      put "$B/evening.part/BepInEx/plugins/DoW4Factions" "$F"
    fi
    rm -rf "$B/evening.part"
    # his colours stay, the [Test] section goes: leftovers in there count as a difference between two players
    [ ! -f "$E/before/config/$CFG" ] || awk '{ l=$0; sub(/\r$/, "", l) } l ~ /^\[/ { skip = l == "[Test]" || l == "[Multiplayer]" } !skip' "$E/before/config/$CFG" > "$B/config/$CFG"
    touch "$E/before/ready"
    echo "test version installed: build $(version), $(ls "$F/packs" | wc -l) factions; $(wc -l < "$E/before/list") files put aside" ;;
  differ)
    idle; installed; echo >> "$GAME/$UNITS"; echo "$PACK is another version now: the start has to be blocked" ;;
  same)
    idle; installed; unzip -qo "$ZIP" "$UNITS" -d "$GAME"; echo "$PACK is the test version again" ;;
  warn|block)
    installed; sed -i "s/^Check = [a-z]*/Check = $1/" "$F/$MARK"; grep '^Check' "$F/$MARK" ;;
  collect)
    installed; collect ;;
  restore)
    idle; prepared || die "not prepared: nothing to put back"
    [ -d "$E/before/config" ] && [ -d "$E/before/plugins" ] && [ -f "$E/before/names" ] || die "$E/before is not complete: look at it by hand"
    rm -rf "$B/evening.part" "$B/evening.gone"      # unpacked or taken out by a try that was cut off
    if testing; then collect; mv -T "$F" "$B/evening.gone"; rm -rf "$B/evening.gone"; fi
    # what is in there now: plugins of before that are back already, or something that came in since
    names "$P" | while IFS= read -r n; do
      if of_before "$n" && [ ! -e "$E/before/plugins/$n" ]; then continue; fi
      mkdir -p "$E/new-$NOW/plugins"; put "$P/$n" "$E/new-$NOW/plugins/$n"; echo "not from before, kept in $E/new-$NOW/plugins: $n"
    done
    names "$E/before/plugins" | while IFS= read -r n; do put "$E/before/plugins/$n" "$P/$n"; done
    if ! diff -r "$E/before/config" "$B/config" >/dev/null 2>&1; then
      rm -rf "$B/evening.part"; cp -a "$E/before/config" "$B/evening.part"
      if [ -e "$B/config" ]; then mkdir -p "$E/new-$NOW"; mv -T "$B/config" "$E/new-$NOW/config"; fi
      mv -T "$B/evening.part" "$B/config"; echo "the settings of the evening are kept in $E/new-$NOW/config"
    fi
    if diff <(list "$B") "$E/before/list" > "$E/restore.diff"; then
      mv -T "$E/before" "$E/before-done-$NOW"; echo "everything is back as it was: $(ls "$P" | tr '\n' ' ')(build $(version))"
    else
      echo "NOT the same as before, see $E/restore.diff (> = missing now, < = new or another size):" >&2; head -5 "$E/restore.diff" >&2
      echo "All plugins and settings that were put aside are back in place. restore can be given again; $E/before keeps the list until it fits." >&2; exit 1
    fi ;;
  *) echo "status, prepare, differ, same, warn, block, collect or restore" >&2; exit 2 ;;
esac
