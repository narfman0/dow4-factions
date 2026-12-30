#!/usr/bin/env bash
# box_away_run.sh <pack id> <run name> [key=value ...]: the far half of box_away.sh, runs ON the other machine as the user service
# dow4-away: Steam without a network, one boxmatch.sh in the sandbox there, Steam closed again. Its output is <name>.away.log,
# its exit code <name>.rc, written last. 91 = the user of the machine opened Steam or a game (or another session's test did, or
# ~/.config/dow4/no-games or a cancel came): the test stops at once. 92 = Steam did not start.
# Only our own Steam is ever closed, and not while somebody's game runs inside it.
set -uo pipefail
W=$HOME/dow4-test/away; M=$W/dow4-mods; ID=$1; NAME=$2; shift 2
RC=$W/out/$NAME.rc; rm -f "$RC"; exec >"$W/out/$NAME.away.log" 2>&1
PIDFILE=/run/user/$(id -u)/dow4-away.pid; echo $$ > "$PIDFILE"; YIELD=$W/yield; rm -f "$YIELD"; WATCH=
mkdir -p "$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx/plugins/DoW4AutoPlay" "$HOME/dow4-test/runs"      # a sandbox that was never used lacks them
[ -d "$M/.git" ] || git init -q "$M"      # boxrun.sh asks git where its main checkout is
stop_game() { pkill -f '^[A-Z]:.*DoW4Test\.exe'; "$M/tools/sandbox.sh" stop "$HOME/dow4-test/box1" >/dev/null 2>&1; }
other_game() {   # somebody else's game: any other one that Steam started, or the installed Dawn of War IV
  ps -eo args | grep -E '^[^ ]*/reaper SteamLaunch AppId=' | grep -qv 'AppId=2272360 ' || ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; }
his_steam() {   # a Steam with the machine's normal network is not ours
  local p me; me=$(readlink /proc/self/ns/net)
  for p in $(pgrep -u "$USER" -x steam); do [ "$(readlink "/proc/$p/ns/net")" = "$me" ] && return 0; done; return 1; }
wanted() {   # why we have to go; nothing = stay
  if his_steam; then echo "Steam was opened"; elif other_game; then echo "a game was started"
  elif [ -e ~/.config/dow4/no-games ]; then echo "~/.config/dow4/no-games is there"; elif [ -e "$W/cancel" ]; then echo "cancelled from the other side"; fi; }
finish() {
  local rc=$?
  trap - EXIT; [ -z "$WATCH" ] || kill "$WATCH" 2>/dev/null; stop_game
  if other_game && ! his_steam; then   # it runs inside our Steam: a waiter closes that afterwards
    export -f other_game; export M
    setsid nohup bash -c 'n=0; while [ $n -lt 3 ]; do sleep 5; if other_game; then n=0; else n=$((n + 1)); fi; done; "$M/tools/steam-isolated.sh" stop own' >"$W/waiter.log" 2>&1 </dev/null &
  else "$M/tools/steam-isolated.sh" stop own; fi
  rm -f "$PIDFILE"; [ ! -s "$YIELD" ] || { rc=91; echo "stopped: $(cat "$YIELD")"; }
  echo $rc > "$RC"
}
trap finish EXIT; trap 'exit 143' TERM INT HUP
why=$(wanted); [ -z "$why" ] || { echo "$why" > "$YIELD"; exit 91; }      # since box_away.sh looked, files were copied
"$M/tools/steam-isolated.sh" start || exit 92
( while sleep 4; do
    why=$(wanted); [ -z "$why" ] || { echo "$why" > "$YIELD"; pkill -f 'away/factions/tools/(boxmatch|release_test)\.sh'; stop_game; exit; }
  done ) & WATCH=$!
if [ -n "${RELEASE_REQ:-}" ]; then
  DOW4_MODS=$M "$W/factions/tools/release_test.sh" "$NAME" "$W/release.zip" "$RELEASE_REQ" "$@" 2>&1 | tee "$W/out/$NAME.boxmatch.log"; rc=${PIPESTATUS[0]}
  mkdir -p "$W/out/$NAME"; rsync -a "$HOME/dow4-test/runs/$NAME/" "$W/out/$NAME/"
  exit $rc
fi
DOW4_MODS=$M PACKS=$W/pack "$W/factions/tools/boxmatch.sh" "$ID" "$W/out/$NAME" "$@"
