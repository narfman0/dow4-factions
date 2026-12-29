#!/usr/bin/env bash
# box_away_run.sh <pack id> <run name> [key=value ...]: the far half of box_away.sh, runs ON the other machine: Steam without a
# network, one boxmatch.sh in the sandbox there, Steam closed again. Exit 91 = somebody else started a game there (its user, or
# another session's test): the test stops at once, but Steam stays open until that game has ended, because it runs inside it.
set -uo pipefail
W=$HOME/dow4-test/away; M=$W/dow4-mods; ID=$1; NAME=$2; shift 2
PIDFILE=/run/user/$(id -u)/dow4-away.pid; echo $$ > "$PIDFILE"; YIELD=$W/yield; rm -f "$YIELD"
mkdir -p "$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx/plugins/DoW4AutoPlay" "$HOME/dow4-test/runs"      # a sandbox that was never used lacks them
[ -d "$M/.git" ] || git init -q "$M"      # boxrun.sh asks git where its main checkout is
stop_game() { pkill -f '^[A-Z]:.*DoW4Test\.exe'; "$M/tools/sandbox.sh" stop "$HOME/dow4-test/box1" >/dev/null 2>&1; }
other_game() {   # somebody else's game: any other one that Steam started, or the installed Dawn of War IV
  ps -eo args | grep -E '^[^ ]*/reaper SteamLaunch AppId=' | grep -qv 'AppId=2272360 ' || ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; }
finish() {
  trap - EXIT; kill "${WATCH:-0}" 2>/dev/null; stop_game
  if other_game; then   # closing Steam would close that game: a waiter does it afterwards
    export -f other_game; export M
    setsid nohup bash -c 'n=0; while [ $n -lt 3 ]; do sleep 5; if other_game; then n=0; else n=$((n + 1)); fi; done; "$M/tools/steam-isolated.sh" stop' >"$W/waiter.log" 2>&1 </dev/null &
  else "$M/tools/steam-isolated.sh" stop; fi
  rm -f "$PIDFILE"
}
trap finish EXIT; trap 'exit 143' TERM INT HUP
"$M/tools/steam-isolated.sh" start || exit 92
( while sleep 4; do
    if other_game; then
      touch "$YIELD"; pkill -f 'away/factions/tools/(boxmatch|release_test)\.sh'; stop_game; exit; fi
  done ) & WATCH=$!
if [ -n "${RELEASE_REQ:-}" ]; then
  DOW4_MODS=$M "$W/factions/tools/release_test.sh" "$NAME" "$W/release.zip" "$RELEASE_REQ" "$@" 2>&1 | tee "$W/out/$NAME.boxmatch.log"; rc=${PIPESTATUS[0]}
  mkdir -p "$W/out/$NAME"; rsync -a "$HOME/dow4-test/runs/$NAME/" "$W/out/$NAME/"
  [ -e "$YIELD" ] && exit 91
  exit $rc
fi
DOW4_MODS=$M PACKS=$W/pack "$W/factions/tools/boxmatch.sh" "$ID" "$W/out/$NAME" "$@"; rc=$?
[ -e "$YIELD" ] && exit 91
exit $rc
