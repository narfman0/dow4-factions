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
# Two runs fit there side by side, each in a sandbox of its own (box1, box2); measured, neither gets slower. Here only one does.
# Two runs with a PICTURE of medium or high quality would fill the graphics memory there (16 GB): of those only one at a time.
# SPIKE and DOW4_BOX run here only, several packs too unless NOART=1 (then only their tables are copied there) or NOART=cards (tables and pictures; the Tyranids whole). --status: who is free, what runs and who waits.
#
# The other machine's name: env DOW4_AWAY, else ~/.config/dow4/game-host. No name = always here.
# It needs: the same game build, the sandbox (dow4-mods tools/sandbox.sh setup), steam-wrap.sh as the game's launch option.
# env DIRECT=1: without Steam, on either machine (dow4-mods tools/boxrun.sh). The usual way for a worker's run. After a game update it ends with
# "no dump of game build" until dow4-mods tools/unwrap_dow4.py knows the new build: run without DIRECT until then.
# env RELEASE_ZIP="<file> [<file> ...]" RELEASE_REQ=<AutoPlay json>: release_test.sh with these zips, unpacked in this order, instead of boxmatch.sh; the
# key=value go to it. All 15 factions at once are gigabytes: DOW4_BOX=~/dow4-test/box1 keeps such a run here.
# env AWAY_PLACES=1: only one run at a time there (default 2).
# env ONLY_AWAY=1: do not use the sandbox here (to test the way there).
set -uo pipefail
ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods}
HOST=${DOW4_AWAY:-$(cat ~/.config/dow4/game-host 2>/dev/null)}; PLACES=$(seq 1 "${AWAY_PLACES:-2}")
B=$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx
place() {   # 1 or 2: the folder, service, sandbox and lock of that place on the other machine
  N=$1; local x=; [ "$N" = 1 ] || x=$N
  W=dow4-test/away$x; UNIT=dow4-away$x; B0=dow4-test/box$N/game/DawnOfWar4/BepInEx; AWAY_LOCK=${XDG_RUNTIME_DIR:-$HOME/.cache}/dow4-box-away$x.lock; }
SSH="ssh -o BatchMode=yes -o ConnectTimeout=5 -o ServerAliveInterval=10 -o ServerAliveCountMax=6 $HOST"
. "$ROOT/tools/box_wait.sh"
case "${PICTURE:-}" in ''|*low) BIG= ;; *) BIG=big ;; esac
PASS=   # pass: older runs wait before us, but only such as cannot start beside the big picture that runs there now
may_look() { PASS=; box_first any && return 0; [ -z "$BIG" ] && box_first_small && PASS=pass; }

why_not() {   # BIG=big: this run needs much graphics memory. Prints why the place chosen with place() is not free; nothing = free
  [ -n "$HOST" ] || { echo "no other machine named"; return; }
  # tests of other sessions in the installed game there are driven from here and copy files first, before anything runs there
  pgrep -f 'tools/(testrun|autorun|matchrun|showcase)\.sh' >/dev/null && { echo "another session tests there"; return; }
  timeout 20 $SSH "bash -s $N ${BIG:-small} $PASS" 2>/dev/null <<'EOF' || echo "it does not answer"
[ -e ~/.config/dow4/no-games ] && { echo "switched off there (~/.config/dow4/no-games)"; exit 0; }
run=/run/user/$(id -u); me=dow4-away; other=dow4-away2; [ "$1" = 1 ] || { me=dow4-away2; other=dow4-away; }
at_work() { systemctl --user is-active -q "$1" || { [ -e "$run/$1.pid" ] && kill -0 "$(cat "$run/$1.pid")" 2>/dev/null; }; }
at_work $me && { echo "a test runs there"; exit 0; }
if at_work $other; then      # beside it: Steam and one test copy are expected, but not his Steam and not another game
  cmp -s "$run/$other.pid" "$run/$other.shared" || { echo "the test there was started by an older box_away.sh and has to be alone"; exit 0; }
  [ -z "${3:-}" ] || [ -e "$run/$other.big" ] || { echo "an older run goes first"; exit 0; }
  [ "${2:-}" != big ] || [ ! -e "$run/$other.big" ] || { echo "a run with a big picture is there already"; exit 0; }
  net=$(readlink /proc/self/ns/net)
  for p in $(pgrep -x steam); do [ "$(readlink "/proc/$p/ns/net")" = "$net" ] && { echo "Steam is open there"; exit 0; }; done
  ps -eo args | grep -E '^[^ ]*/reaper SteamLaunch AppId=' | grep -qv 'AppId=2272360 ' && { echo "a game runs there"; exit 0; }
  ps -eo args | grep -qE '^[A-Z]:.*[D]awnOfWar4\.exe' && { echo "a game runs there"; exit 0; }
else
  [ -z "${3:-}" ] || { echo "an older run goes first"; exit 0; }
  pgrep -x steam >/dev/null && { echo "Steam is open there"; exit 0; }
  ps -eo args | grep -qE '[S]teamLaunch AppId|^[A-Z]:.*\.[e]xe' && { echo "a game runs there"; exit 0; }
fi
[ "$(free -g | awk '/^Mem/{print $7}')" -ge 20 ] || { echo "too little memory free there"; exit 0; }
[ -d ~/dow4-test/box$1/game/DawnOfWar4 ] || { echo "no sandbox box$1 there"; exit 0; }
cmp -s ~/dow4-test/box$1/game/version.txt ~/dow4-test/box1/game/version.txt || echo "sandbox box$1 there has another game build than box1"
EOF
}
here_idle() { ! _box_running && ! _box_reserved; }

if [ "${1:-}" = --status ]; then
  here_idle && echo "here: free" || { echo "here: busy"; ps -eo etime=,args= | grep -E '^ *[0-9:-]+ bash [^ ]*tools/boxrun\.sh [^(]' | cut -c1-120; }
  for n in $PLACES; do
    place "$n"; w=$(why_not); [ -n "$w" ] || flock -n "$AWAY_LOCK" true || w="a run is being copied there"
    echo "${HOST:-other machine}, place $n: ${w:-free}"
  done
  box_line; exit 0
fi
[ $# -ge 2 ] || { sed -n '2,26p' "$0"; exit 2; }
ID=$1; OUT=$(realpath -m "$2"); shift 2; NAME=$(basename "$OUT")
# boxmatch.sh finds the pack and checks the arguments
if [ -z "${RELEASE_ZIP:-}" ] || [ -z "${PACKS:-}" ]; then
  plan=$(DRY=1 "$ROOT/tools/boxmatch.sh" "$ID" "$OUT" "$@") || exit 2
  PACKS=$(sed -n 's/^packs: //p' <<< "$plan"); export PACKS
  [ "${DRY:-0}" = 1 ] && { echo "$plan"; exit 0; }
fi

# one pack: with its art into pack/; several (NOART=1): their tables into packs/<repository name>/ (NOART=cards: and their pictures)
send_packs() {
  local pack=$PACKS p l=()
  if [ "$(wc -w <<< "$PACKS")" = 1 ]; then
    rsync -aL --delete --delete-excluded --include='/pack/***' --include=/out/ --include='/out/'{models,cards,audio,hud,override}'/***' --exclude='*' "$pack/" "$HOST:$W/pack/"; return
  fi
  for p in $PACKS; do l+=("$(basename "$p")"); done
  $SSH "mkdir -p ~/$W/packs; cd ~/$W/packs && for d in *; do case ' ${l[*]} ' in *\" \$d \"*) ;; *) rm -rf \"\$d\" ;; esac; done" || return 1
  local only=(--include='/pack/***'); [ "${NOART:-}" != cards ] || only+=(--include=/out/ --include='/out/cards/***' --include='/out/override/***')   # an override folder is the Tyranids', who need all of it
  for p in $PACKS; do rsync -aL --delete --delete-excluded "${only[@]}" --exclude='*' "$p/" "$HOST:$W/packs/$(basename "$p")/" || return 1; done
}

send_zips() {   # release/01-<name>.zip, 02-...: the order matters
  local z n=0; $SSH "rm -rf ~/$W/release ~/$W/release.zip; mkdir -p ~/$W/release" || return 1
  for z in $RELEASE_ZIP; do n=$((n + 1)); rsync -aL "$z" "$HOST:$W/release/$(printf %02d $n)-$(basename "$z")" || return 1; done
}

# The run there is a service of that machine, so it does not depend on this connection. It leaves <name>.rc when it is over.
# Returns its exit code, or: 90 not started, 91 its user wants the machine, 92 no Steam, 93 no result.
away() {
  local rc r lost=0 O=$W/out/$NAME
  $SSH "mkdir -p ~/$W/dow4-mods/build ~/$W/factions/build ~/$W/pack ~/$W/out ~/.local/share/dow4-test; rm -f ~/$O.rc ~/$O.away.log
        find ~/$W/out -mindepth 1 -maxdepth 1 -mtime +7 -exec rm -rf {} +" || return 90
  { rsync -a --delete "$MODS/tools" "$MODS/packs" "$HOST:$W/dow4-mods/" && rsync -a --delete "$MODS/build/AutoPlay" "$HOST:$W/dow4-mods/build/" &&
    rsync -a --delete "$ROOT/tools" "$HOST:$W/factions/" && rsync -a --delete "$ROOT/build/DoW4Factions" "$HOST:$W/factions/build/" &&
    send_packs && rsync -a "$MODS/tools/sandbox.sh" "$MODS/tools/steam-wrap.sh" "$HOST:.local/share/dow4-test/" &&
    rsync -a --mkpath --exclude /maps "$B/plugins/DoW4CustomMaps/" "$HOST:$B0/plugins/DoW4CustomMaps/" && rsync -a "$B/config/narfman0.dow4.custommaps.cfg" "$HOST:$B0/config/"; } || return 90
  local v=() k; [ "$(wc -w <<< "$PACKS")" = 1 ] || v+=("PACK_DIRS=$(for p in $PACKS; do basename "$p"; done | paste -sd,)")
  for k in SPEED SLOW SECS MAXREAL SHOT ALLIES ENEMIES FOLLOW PICTURE EXTRA SLOT NOART OVERRIDE WINEDBG DIRECT; do [ -n "${!k:-}" ] && v+=("$k=$(printf %q "${!k}")"); done
  # DIRECT=1 runs on the game's exe without Valve's wrapper (dow4-mods tools/unwrap_dow4.py): the copied code section of
  # the game build goes along, so the other machine needs no Steam-started run of its own to make it
  if [ -n "${DIRECT:-}" ]; then rsync -a --mkpath ~/.cache/dow4-unwrap/ "$HOST:.cache/dow4-unwrap/" || return 90; fi
  if [ -n "${RELEASE_ZIP:-}" ]; then send_zips || return 90; v+=("RELEASE_REQ=$(printf %q "$RELEASE_REQ")"); fi
  if [ -n "${ARENA:-}" ]; then rsync -aL "$ARENA" "$HOST:$W/arena.tsv" || return 90; v+=("ARENA=\$HOME/$W/arena.tsv"); fi     # an arena checkout's list of fights
  if [ -n "${CONTENT:-}" ]; then rsync -a --delete --mkpath "${CONTENT%/}/" "$HOST:$W/content/$(basename "$CONTENT")/" || return 90; v+=("CONTENT=\$HOME/$W/content/$(basename "$CONTENT")"); fi
  trap 'echo "away: stopping the run on $HOST"; $SSH "touch ~/$W/cancel"; exit 143' TERM INT HUP
  $SSH "rm -f ~/$W/cancel; systemctl --user kill $UNIT.service 2>/dev/null && sleep 1; systemctl --user reset-failed $UNIT.service 2>/dev/null; systemd-run --user --collect -q -p KillMode=process --unit=$UNIT env SLOT_AWAY=$N ${v[*]} bash ~/$W/factions/tools/box_away_run.sh $ID $NAME $([ $# = 0 ] || printf '%q ' "$@")" || { trap - TERM INT HUP; return 90; }
  while :; do
    sleep 5
    r=$(timeout 30 $SSH "systemctl --user is-active -q $UNIT && echo running || cat ~/$O.rc 2>/dev/null || echo gone")
    case "$r" in
      running) [ $lost = 0 ] || echo "$(date +%T) away: $HOST answers again"; lost=0 ;;
      gone) rc=93; $SSH "SLOT_AWAY=$N bash ~/$W/factions/tools/box_away_run.sh --clean" >/dev/null 2>&1; break ;;      # killed: what it left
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

KIND=any; [ -n "$HOST" ] && { [ "$(wc -w <<< "$PACKS")" = 1 ] || [ "${NOART:-0}" = 1 ] || [ "${NOART:-0}" = cards ]; } && [ -z "${SPIKE:-}${DOW4_BOX:-}" ] || KIND=here
box_join $KIND; said=; look=0
while :; do
  [ "${ONLY_AWAY:-0}" != 1 ] && box_try && here "$@"
  if [ $KIND = any ] && [ $SECONDS -ge $look ] && may_look && { [ "${ONLY_AWAY:-0}" = 1 ] || ! box_first || ! here_idle; }; then
    look=$((SECONDS + 10))
    all=
    for n in $PLACES; do
      place "$n"; exec 8>"$AWAY_LOCK"
      flock -n 8 || continue
      no=$(why_not)
      if [ -z "$no" ]; then
        box_leave; echo "$(date +%T) away: running on $HOST, place $N"; away "$@"; rc=$?
        case $rc in 90) echo "away: could not start on $HOST" ;; 91) echo "away: stopped there, its user wants the machine" ;; 92) echo "away: Steam did not start on $HOST" ;; 93) echo "away: no result from $HOST" ;; *) exit $rc ;; esac
        KIND=here; [ "${ONLY_AWAY:-0}" != 1 ] || exit $rc      # not again for this run
        box_join here; all=; break
      fi
      all="$all${all:+; }place $N: $no"
    done
    [ -z "$all" ] || [ "$all" = "$said" ] || { echo "$(date +%T) away: not on $HOST: $all"; said=$all; }
    exec 8>&-
  fi
  [ $SECONDS -gt "${WAIT:-14400}" ] && { echo "both machines busy for ${WAIT:-14400} s"; exit 3; }
  sleep 1
done
