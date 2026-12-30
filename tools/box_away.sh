#!/usr/bin/env bash
# box_away.sh: boxmatch.sh on whichever machine is free. Same arguments and environment as boxmatch.sh.
#
#   tools/box_away.sh <pack id> <out dir> [key=value ...]      tools/box_away.sh --status
#
# The run waits in line for both (box_wait.sh) and takes what comes free first, the sandbox here when both are. There it goes
# into that machine's own sandbox (~/dow4-test/box1: no window, no sound, own plugins and settings), through a Steam without a
# network that is started for the run and closed after it.
# "Free" there: it answers, no Steam and no game runs, 20 GB of memory are available, no ~/.config/dow4/no-games file.
# When its user opens Steam or a game there, or makes the no-games file, the run stops and waits for the sandbox here, at its
# old place in the line. His Steam is never closed. A lost connection does not stop the run: the result is fetched later.
# Several packs, SPIKE and DOW4_BOX run here only. --status: who is free, what runs and who waits.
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
. "$ROOT/tools/box_wait.sh"; AWAY_LOCK=${XDG_RUNTIME_DIR:-$HOME/.cache}/dow4-box-away.lock

why_not() {   # prints why the other machine is not free; nothing = free
  [ -n "$HOST" ] || { echo "no other machine named"; return; }
  # tests of other sessions in the installed game there are driven from here and copy files first, before anything runs there
  pgrep -f 'tools/(testrun|autorun|matchrun|showcase)\.sh' >/dev/null && { echo "another session tests there"; return; }
  timeout 20 $SSH 'bash -s' 2>/dev/null <<'EOF' || echo "it does not answer"
[ -e ~/.config/dow4/no-games ] && { echo "switched off there (~/.config/dow4/no-games)"; exit 0; }
systemctl --user is-active -q dow4-away && { echo "a test runs there"; exit 0; }
[ -e "/run/user/$(id -u)/dow4-away.pid" ] && kill -0 "$(cat "/run/user/$(id -u)/dow4-away.pid")" 2>/dev/null && { echo "a test runs there"; exit 0; }
pgrep -x steam >/dev/null && { echo "Steam is open there"; exit 0; }
ps -eo args | grep -qE '[S]teamLaunch AppId|^[A-Z]:.*\.[e]xe' && { echo "a game runs there"; exit 0; }
[ "$(free -g | awk '/^Mem/{print $7}')" -ge 20 ] || { echo "too little memory free there"; exit 0; }
[ -d ~/dow4-test/box1/game/DawnOfWar4 ] || echo "no sandbox there"
EOF
}
here_idle() { ! _box_running && ! _box_reserved; }

if [ "${1:-}" = --status ]; then
  here_idle && echo "here: free" || { echo "here: busy"; ps -eo etime=,args= | grep -E '^ *[0-9:-]+ bash [^ ]*tools/boxrun\.sh [^(]' | cut -c1-120; }
  w=$(why_not); [ -n "$w" ] || flock -n "$AWAY_LOCK" true || w="a run is being copied there"
  echo "${HOST:-other machine}: ${w:-free}"; box_line; exit 0
fi
[ $# -ge 2 ] || { sed -n '2,24p' "$0"; exit 2; }
ID=$1; OUT=$(realpath -m "$2"); shift 2; NAME=$(basename "$OUT")
# boxmatch.sh finds the pack and checks the arguments
if [ -z "${RELEASE_ZIP:-}" ] || [ -z "${PACKS:-}" ]; then
  plan=$(DRY=1 "$ROOT/tools/boxmatch.sh" "$ID" "$OUT" "$@") || exit 2
  PACKS=$(sed -n 's/^packs: //p' <<< "$plan"); export PACKS
  [ "${DRY:-0}" = 1 ] && { echo "$plan"; exit 0; }
fi

# The run there is a service of that machine, so it does not depend on this connection. It leaves <name>.rc when it is over.
# Returns its exit code, or: 90 not started, 91 its user wants the machine, 92 no Steam, 93 no result.
away() {
  local pack=$PACKS rc r lost=0 O=$W/out/$NAME
  $SSH "mkdir -p ~/$W/dow4-mods/build ~/$W/factions/build ~/$W/pack ~/$W/out ~/.local/share/dow4-test; rm -f ~/$O.rc ~/$O.away.log
        find ~/$W/out -mindepth 1 -maxdepth 1 -mtime +7 -exec rm -rf {} +" || return 90
  { rsync -a --delete "$MODS/tools" "$MODS/packs" "$HOST:$W/dow4-mods/" && rsync -a --delete "$MODS/build/AutoPlay" "$HOST:$W/dow4-mods/build/" &&
    rsync -a --delete "$ROOT/tools" "$HOST:$W/factions/" && rsync -a --delete "$ROOT/build/DoW4Factions" "$HOST:$W/factions/build/" &&
    rsync -aL --delete --delete-excluded --include='/pack/***' --include=/out/ --include='/out/'{models,cards,audio,hud,override}'/***' --exclude='*' "$pack/" "$HOST:$W/pack/" && rsync -a "$MODS/tools/sandbox.sh" "$MODS/tools/steam-wrap.sh" "$HOST:.local/share/dow4-test/" &&
    rsync -a --mkpath --exclude /maps "$B/plugins/DoW4CustomMaps/" "$HOST:$B0/plugins/DoW4CustomMaps/" && rsync -a "$B/config/narfman0.dow4.custommaps.cfg" "$HOST:$B0/config/"; } || return 90
  local v=() k; for k in SPEED SLOW SECS MAXREAL SHOT ALLIES ENEMIES FOLLOW PICTURE EXTRA SLOT NOART OVERRIDE WINEDBG; do [ -n "${!k:-}" ] && v+=("$k=$(printf %q "${!k}")"); done
  if [ -n "${RELEASE_ZIP:-}" ]; then rsync -aL "$RELEASE_ZIP" "$HOST:$W/release.zip" || return 90; v+=("RELEASE_REQ=$(printf %q "$RELEASE_REQ")"); fi
  if [ -n "${ARENA:-}" ]; then rsync -aL "$ARENA" "$HOST:$W/arena.tsv" || return 90; v+=("ARENA=\$HOME/$W/arena.tsv"); fi     # an arena checkout's list of fights
  trap 'echo "away: stopping the run on $HOST"; $SSH "touch ~/$W/cancel"; exit 143' TERM INT HUP
  $SSH "rm -f ~/$W/cancel; systemd-run --user --collect -q -p KillMode=process --unit=dow4-away env ${v[*]} bash ~/$W/factions/tools/box_away_run.sh $ID $NAME $([ $# = 0 ] || printf '%q ' "$@")" || { trap - TERM INT HUP; return 90; }
  while :; do
    sleep 5
    r=$(timeout 30 $SSH "systemctl --user is-active -q dow4-away && echo running || cat ~/$O.rc 2>/dev/null || echo gone")
    case "$r" in
      running) [ $lost = 0 ] || echo "$(date +%T) away: $HOST answers again"; lost=0 ;;
      gone) rc=93; $SSH "~/$W/dow4-mods/tools/sandbox.sh stop ~/dow4-test/box1; ~/$W/dow4-mods/tools/steam-isolated.sh stop own" >/dev/null 2>&1; break ;;      # killed: what it left
      [0-9]*) rc=$r; break ;;
      *) [ $lost != 0 ] || { lost=$SECONDS; echo "$(date +%T) away: $HOST does not answer, the run there goes on"; }
         [ $((SECONDS - lost)) -lt 1800 ] || { rc=93; break; } ;;
    esac
  done
  trap - TERM INT HUP
  [ $rc = 93 ] && return 93
  $SSH "cat ~/$O.away.log"
  case $rc in 91|92) return $rc ;; esac
  flock -u 8                                   # the next run may start while the results (films: gigabytes) come back
  mkdir -p "$OUT"; rsync -a --delete "$HOST:$O/" "$OUT/" && rsync -a "$HOST:$O.boxmatch.log" "${OUT%/}.boxmatch.log" &&
    $SSH "rm -rf ~/$O ~/$O.boxmatch.log ~/$O.away.log ~/$O.rc ~/dow4-test/runs/fx-$NAME" || echo "away: the results are not all here, look on $HOST in ~/$O"
  return $rc
}

here() {   # the sandbox is ours: hand the mark on
  echo "$(date +%T) away: running here"; box_leave; export BOX_GIVEN=$BOX_MARK
  [ -n "${RELEASE_ZIP:-}" ] || exec "$ROOT/tools/boxmatch.sh" "$ID" "$OUT" "$@"
  "$ROOT/tools/release_test.sh" "$NAME" "$RELEASE_ZIP" "$RELEASE_REQ" "$@"; local rc=$?
  mkdir -p "$OUT"; rsync -a "$HOME/dow4-test/runs/$NAME/" "$OUT/"; exit $rc
}

KIND=any; [ -n "$HOST" ] && [ "$(wc -w <<< "$PACKS")" = 1 ] && [ -z "${SPIKE:-}${DOW4_BOX:-}" ] || KIND=here
box_join $KIND; said=; look=0
while :; do
  [ "${ONLY_AWAY:-0}" != 1 ] && box_try && here "$@"
  if [ $KIND = any ] && [ $SECONDS -ge $look ] && box_first any && { [ "${ONLY_AWAY:-0}" = 1 ] || ! box_first || ! here_idle; }; then
    look=$((SECONDS + 10))
    exec 8>"$AWAY_LOCK"
    if flock -n 8; then
      no=$(why_not)
      if [ -z "$no" ]; then
        box_leave; echo "$(date +%T) away: running on $HOST"; away "$@"; rc=$?
        case $rc in 90) echo "away: could not start on $HOST" ;; 91) echo "away: stopped there, its user wants the machine" ;; 92) echo "away: Steam did not start on $HOST" ;; 93) echo "away: no result from $HOST" ;; *) exit $rc ;; esac
        KIND=here; [ "${ONLY_AWAY:-0}" != 1 ] || exit $rc      # not again for this run
        box_join here
      elif [ "$no" != "$said" ]; then echo "$(date +%T) away: not on $HOST: $no"; said=$no; fi
    fi
    exec 8>&-
  fi
  [ $SECONDS -gt "${WAIT:-14400}" ] && { echo "both machines busy for ${WAIT:-14400} s"; exit 3; }
  sleep 1
done
