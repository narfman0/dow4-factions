#!/usr/bin/env bash
# box_away.sh: boxmatch.sh on whichever machine is free. Same arguments and environment as boxmatch.sh.
#
#   tools/box_away.sh <pack id> <out dir> [key=value ...]      tools/box_away.sh --status
#
# The sandbox here goes first when it is idle. When it is busy and the other machine is free, the run goes there: into that
# machine's own sandbox (~/dow4-test/box1: no window, no sound, own plugins and settings), through a Steam without a
# network that is started for the run and closed after it. Else the script looks again every 20 s until one is free.
# "Free" there: it answers, no Steam and no game runs, 20 GB of memory are available, no ~/.config/dow4/no-games file.
# When somebody else's game starts there during a run, the run is stopped and starts again here; Steam closes after that game.
#
# The other machine's name: env DOW4_AWAY, else ~/.config/dow4/game-host. No name = always here.
# It needs: the same game build, the sandbox (dow4-mods tools/sandbox.sh setup), steam-wrap.sh as the game's launch option.
# env RELEASE_ZIP=<file> RELEASE_REQ=<AutoPlay json>: release_test.sh with that zip instead of boxmatch.sh; the key=value go to it.
# env ONLY_AWAY=1: do not use the sandbox here (to test the way there).
set -uo pipefail
ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods}
HOST=${DOW4_AWAY:-$(cat ~/.config/dow4/game-host 2>/dev/null)}; W=dow4-test/away
B0=dow4-test/box1/game/DawnOfWar4/BepInEx; B=$HOME/$B0
SSH="ssh -o BatchMode=yes -o ConnectTimeout=5 -o ServerAliveInterval=10 -o ServerAliveCountMax=6 $HOST"
. "$ROOT/tools/box_wait.sh"

why_not() {   # prints why the other machine is not free; nothing = free
  [ -n "$HOST" ] || { echo "no other machine named"; return; }
  # tests of other sessions in the installed game there are driven from here and copy files first, before anything runs there
  pgrep -f 'tools/(testrun|autorun|matchrun|showcase)\.sh' >/dev/null && { echo "another session tests there"; return; }
  timeout 20 $SSH 'bash -s' 2>/dev/null <<'EOF' || echo "it does not answer"
[ -e ~/.config/dow4/no-games ] && { echo "switched off there (~/.config/dow4/no-games)"; exit 0; }
[ -e "/run/user/$(id -u)/dow4-away.pid" ] && kill -0 "$(cat "/run/user/$(id -u)/dow4-away.pid")" 2>/dev/null && { echo "a test runs there"; exit 0; }
pgrep -x steam >/dev/null && { echo "Steam is open there"; exit 0; }
ps -eo args | grep -qE '[S]teamLaunch AppId|^[A-Z]:.*\.[e]xe' && { echo "a game runs there"; exit 0; }
[ "$(free -g | awk '/^Mem/{print $7}')" -ge 20 ] || { echo "too little memory free there"; exit 0; }
[ -d ~/dow4-test/box1/game/DawnOfWar4 ] || echo "no sandbox there"
EOF
}
here_idle() { ! _box_running && ! _box_reserved; }

if [ "${1:-}" = --status ]; then
  here_idle && echo "here: free" || echo "here: busy"
  w=$(why_not); echo "${HOST:-other machine}: ${w:-free}"; exit 0
fi
[ $# -ge 2 ] || { sed -n '2,16p' "$0"; exit 2; }
ID=$1; OUT=$(realpath -m "$2"); shift 2; NAME=$(basename "$OUT")

away() {
  local pack=${PACKS:?PACKS (one pack repo) is needed for a run on the other machine} rc
  $SSH "mkdir -p ~/$W/dow4-mods/build ~/$W/factions/build ~/$W/pack ~/$W/out ~/.local/share/dow4-test" || return 90
  { rsync -a --delete "$MODS/tools" "$MODS/packs" "$HOST:$W/dow4-mods/" && rsync -a --delete "$MODS/build/AutoPlay" "$HOST:$W/dow4-mods/build/" &&
    rsync -a --delete "$ROOT/tools" "$HOST:$W/factions/" && rsync -a --delete "$ROOT/build/DoW4Factions" "$HOST:$W/factions/build/" &&
    rsync -aL --delete "$pack/" "$HOST:$W/pack/" && rsync -a "$MODS/tools/sandbox.sh" "$MODS/tools/steam-wrap.sh" "$HOST:.local/share/dow4-test/" &&
    rsync -a --mkpath --exclude /maps "$B/plugins/DoW4CustomMaps/" "$HOST:$B0/plugins/DoW4CustomMaps/" && rsync -a "$B/config/narfman0.dow4.custommaps.cfg" "$HOST:$B0/config/"; } || return 90
  local v=() k; for k in SPEED SECS MAXREAL SHOT ALLIES ENEMIES FOLLOW PICTURE EXTRA SLOT NOART WINEDBG; do [ -n "${!k:-}" ] && v+=("$k=$(printf %q "${!k}")"); done
  if [ -n "${RELEASE_ZIP:-}" ]; then rsync -aL "$RELEASE_ZIP" "$HOST:$W/release.zip" || return 90; v+=("RELEASE_REQ=$(printf %q "$RELEASE_REQ")"); fi
  if [ -n "${ARENA:-}" ]; then rsync -aL "$ARENA" "$HOST:$W/arena.tsv" || return 90; v+=("ARENA=\$HOME/$W/arena.tsv"); fi     # an arena checkout's list of fights
  $SSH "env ${v[*]} bash ~/$W/factions/tools/box_away_run.sh $ID $NAME $([ $# = 0 ] || printf '%q ' "$@")"; rc=$?
  [ $rc = 91 ] && return 91
  flock -u 8                                   # the next run may start while the results (films: gigabytes) come back
  mkdir -p "$OUT"; rsync -a --delete "$HOST:$W/out/$NAME/" "$OUT/" && rsync -a "$HOST:$W/out/$NAME.boxmatch.log" "${OUT%/}.boxmatch.log" && $SSH "rm -rf ~/$W/out/$NAME ~/$W/out/$NAME.boxmatch.log ~/dow4-test/runs/fx-$NAME"
  return $rc
}

t0=$SECONDS; said=
while :; do
  if [ "${ONLY_AWAY:-0}" != 1 ] && here_idle; then
    sleep 3; here_idle && { echo "away: running here"
      [ -z "${RELEASE_ZIP:-}" ] || { "$ROOT/tools/release_test.sh" "$NAME" "$RELEASE_ZIP" "$RELEASE_REQ" "$@"; rc=$?; mkdir -p "$OUT"; rsync -a "$HOME/dow4-test/runs/$NAME/" "$OUT/"; exit $rc; }
      exec "$ROOT/tools/boxmatch.sh" "$ID" "$OUT" "$@"; }
  fi
  if [ -n "$HOST" ] && [ "$(wc -w <<< "${PACKS:-}")" = 1 ]; then
    exec 8>"${XDG_RUNTIME_DIR:-$HOME/.cache}/dow4-box-away.lock"
    if flock -n 8; then
      no=$(why_not)
      if [ -z "$no" ]; then
        echo "$(date +%T) away: running on $HOST"; away "$@"; rc=$?
        case $rc in 90) echo "away: could not copy to $HOST" ;; 91) echo "away: stopped there, somebody started a game there" ;; *) exit $rc ;; esac
        HOST=      # not again for this run
      elif [ "$no" != "$said" ]; then echo "$(date +%T) away: not on $HOST: $no"; said=$no; fi
    fi
    exec 8>&-
  fi
  [ $((SECONDS - t0)) -gt "${WAIT:-14400}" ] && { echo "both machines busy for ${WAIT:-14400} s"; exit 3; }
  sleep 20
done
