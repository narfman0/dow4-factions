#!/usr/bin/env bash
# box_away_run.sh <pack id> <run name> [key=value ...]: the far half of box_away.sh, runs ON the other machine as the user service
# dow4-away: Steam without a network, one boxmatch.sh in the sandbox there, Steam closed again. Its output is <name>.away.log,
# its exit code <name>.rc, written last. 91 = the user of the machine opened Steam or a game (or another session's test did, or
# ~/.config/dow4/no-games or a cancel came): the test stops at once. 92 = Steam did not start.
# env HELPER=1: a machine that nobody plays on (box_away.sh): only the no-games file and a cancel end the run early, and 94 = heatguard there
# (~/dow4-test/heatguard.sh, a line in heatguard.log each time) closed the test because the graphics card was too hot: no result.
# Only our own Steam is ever closed, and not while somebody's game runs inside it.
# env SLOT_AWAY=2: the second place, for a run beside the first: service dow4-away2, folder away2, sandbox box2. Both use one Steam;
# the run that ends last closes it.   box_away_run.sh --clean: put away what a killed run of this place left.
set -uo pipefail
X=; [ "${SLOT_AWAY:-1}" = 1 ] || X=$SLOT_AWAY
W=$HOME/dow4-test/away$X; M=$W/dow4-mods; RUN=/run/user/$(id -u); UNIT=dow4-away$X; OTHER=dow4-away; [ -n "$X" ] || OTHER=dow4-away2
export DOW4_BOX=$HOME/dow4-test/box${X:-1}; NEXT=$HOME/.config/dow4-test/next; WATCH=
stop_game() {
  pkill -f "^bash $M/tools/boxrun\.sh"; ( flock 9; [ ! -e "$NEXT" ] || sed -i "\\#^$DOW4_BOX\$#d" "$NEXT" ) 9>"$NEXT.lock"
  "$M/tools/sandbox.sh" stop "$DOW4_BOX" >/dev/null 2>&1; }
other_test() { [ -e "$RUN/$OTHER.pid" ] && kill -0 "$(cat "$RUN/$OTHER.pid")" 2>/dev/null; }
other_game() {   # somebody else's game: any other one that Steam started, or the installed Dawn of War IV
  ps -eo args | grep -E '^[^ ]*/reaper SteamLaunch AppId=' | grep -qv 'AppId=2272360 ' || ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe'; }
his_steam() {   # a Steam with the machine's normal network is not ours
  local p me; me=$(readlink /proc/self/ns/net)
  for p in $(pgrep -u "$USER" -x steam); do [ "$(readlink "/proc/$p/ns/net")" = "$me" ] && return 0; done; return 1; }
hot() { cat "$HOME/dow4-test/heatguard.log" 2>/dev/null | wc -l; }
wanted() {   # why we have to go; nothing = stay
  if [ -z "${HELPER:-}" ] && his_steam; then echo "Steam was opened"; elif [ -z "${HELPER:-}" ] && other_game; then echo "a game was started"
  elif [ -e ~/.config/dow4/no-games ]; then echo "~/.config/dow4/no-games is there"; elif [ -e "$W/cancel" ]; then echo "cancelled from the other side"; fi; }
leave() {   # our game and our name first, then Steam, if nobody else needs it. One at a time: a run that starts now waits for the lock
  stop_game; rm -f "$RUN/$UNIT.pid" "$RUN/$UNIT.shared" "$RUN/$UNIT.big"
  exec 5>"$RUN/dow4-away-steam.lock"; flock 5
  if other_test; then echo "Steam stays open for the other test"
  elif other_game && ! his_steam; then   # it runs inside our Steam: a waiter closes that afterwards
    export -f other_game; export M
    setsid nohup systemd-run --user --scope --collect -q bash -c 'n=0; while [ $n -lt 3 ]; do sleep 5; if other_game; then n=0; else n=$((n + 1)); fi; done; "$M/tools/steam-isolated.sh" stop own' >"$W/waiter.log" 2>&1 </dev/null 5>&- &
  else "$M/tools/steam-isolated.sh" stop own 5>&-; fi
  exec 5>&-
}
mkdir -p "${NEXT%/*}"
[ "${1:-}" != --clean ] || { leave; exit; }
ID=$1; NAME=$2; shift 2
RC=$W/out/$NAME.rc; rm -f "$RC"; exec >"$W/out/$NAME.away.log" 2>&1
YIELD=$W/yield; rm -f "$YIELD"
echo $$ > "$RUN/$UNIT.pid"; echo $$ > "$RUN/$UNIT.shared"      # .shared: this run bears another one beside it (box_away.sh looks)
rm -f "$RUN/$UNIT.big"; case "${PICTURE:-}" in ''|*low) ;; *) false ;; esac || : > "$RUN/$UNIT.big"
mkdir -p "$DOW4_BOX/game/DawnOfWar4/BepInEx/plugins/DoW4AutoPlay" "$HOME/dow4-test/runs"      # a sandbox that was never used lacks them
[ -d "$M/.git" ] || git init -q "$M"      # boxrun.sh asks git where its main checkout is
finish() {
  local rc=$?
  trap - EXIT; [ -z "$WATCH" ] || kill "$WATCH" 2>/dev/null; leave
  [ ! -s "$YIELD" ] || { rc=91; echo "stopped: $(cat "$YIELD")"; }
  [ -z "${HELPER:-}" ] || [ "$(hot)" = "$HOT" ] || { rc=94; echo "stopped by heatguard: $(tail -1 "$HOME/dow4-test/heatguard.log")"; }
  echo $rc > "$RC"
}
HOT=$(hot); trap finish EXIT; trap 'exit 143' TERM INT HUP
why=$(wanted); [ -z "$why" ] || { echo "$why" > "$YIELD"; exit 91; }      # since box_away.sh looked, files were copied
# Steam gets a scope of its own (the waiter in leave() too): inside this service it would keep the service's name taken while the other test still plays
# DIRECT=1: no Steam at all for this run (dow4-mods tools/unwrap_dow4.py, boxrun.sh DIRECT=1)
[ -n "${DIRECT:-}" ] || ( flock 5; pgrep -u "$USER" -x steam >/dev/null || systemd-run --user --scope --collect -q --unit="dow4-away-steam-$$" "$M/tools/steam-isolated.sh" start 5>&- ) 5>"$RUN/dow4-away-steam.lock" || exit 92
( while sleep 4; do
    why=$(wanted); [ -z "$why" ] || { echo "$why" > "$YIELD"; pkill -f "^bash $W/factions/tools/(boxmatch|release_test)\.sh"; stop_game; exit; }
  done ) & WATCH=$!
tail --pid=$$ -f /dev/null & export BOX_GIVEN=$!      # this sandbox is ours: box_wait.sh would wait for the test beside us
if [ -n "${RELEASE_REQ:-}" ]; then
  DOW4_MODS=$M bash "$W/factions/tools/release_test.sh" "$NAME" "$(echo "$W"/release/*.zip)" "$RELEASE_REQ" "$@" 2>&1 | tee "$W/out/$NAME.boxmatch.log"; rc=${PIPESTATUS[0]}
  mkdir -p "$W/out/$NAME"; rsync -a "$HOME/dow4-test/runs/$NAME/" "$W/out/$NAME/"
  exit $rc
fi
P=$W/pack; [ -z "${PACK_DIRS:-}" ] || P=$(for d in ${PACK_DIRS//,/ }; do echo -n "$W/packs/$d "; done)      # several packs
DOW4_MODS=$M PACKS=${P% } bash "$W/factions/tools/boxmatch.sh" "$ID" "$W/out/$NAME" "$@"
