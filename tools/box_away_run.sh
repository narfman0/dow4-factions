#!/usr/bin/env bash
# box_away_run.sh <pack id> <run name> [key=value ...]: the far half of box_away.sh, runs ON the other machine: Steam without a
# network, one boxmatch.sh in the sandbox there, Steam closed again. Exit 91 = the machine's user started a game: all stopped.
set -uo pipefail
W=$HOME/dow4-test/away; M=$W/dow4-mods; ID=$1; NAME=$2; shift 2
PIDFILE=/run/user/$(id -u)/dow4-away.pid; echo $$ > "$PIDFILE"; YIELD=$W/yield; rm -f "$YIELD"
mkdir -p "$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx/plugins/DoW4AutoPlay" "$HOME/dow4-test/runs"      # a sandbox that was never used lacks them
[ -d "$M/.git" ] || git init -q "$M"      # boxrun.sh asks git where its main checkout is
stop_game() { pkill -f '^[A-Z]:.*DoW4Test\.exe'; "$M/tools/sandbox.sh" stop "$HOME/dow4-test/box1" >/dev/null 2>&1; }
finish() { trap - EXIT; kill "${WATCH:-0}" 2>/dev/null; stop_game; "$M/tools/steam-isolated.sh" stop; rm -f "$PIDFILE"; }
trap finish EXIT; trap 'exit 143' TERM INT HUP
"$M/tools/steam-isolated.sh" start || exit 92
( while sleep 4; do   # its user comes first: another game, or the installed one
    if ps -eo args | grep -E '[S]teamLaunch AppId=' | grep -qv 'AppId=2272360' || ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; then
      touch "$YIELD"; pkill -f 'away/factions/tools/boxmatch\.sh'; stop_game; exit; fi
  done ) & WATCH=$!
DOW4_MODS=$M PACKS=$W/pack "$W/factions/tools/boxmatch.sh" "$ID" "$W/out/$NAME" "$@"; rc=$?
[ -e "$YIELD" ] && exit 91
exit $rc
