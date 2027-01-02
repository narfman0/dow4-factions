#!/usr/bin/env bash
# box_away.sh: boxmatch.sh on whichever machine is free. Same arguments and environment as boxmatch.sh.
#
#   tools/box_away.sh <pack id> <out dir> [key=value ...]      tools/box_away.sh --status   (all machines)
#
# The run waits in line for both (box_wait.sh) and takes what comes free first, the sandbox here when both are. There it goes
# into that machine's own sandbox (~/dow4-test/box1: no window, no sound, own plugins and settings), through a Steam without a
# network that is started for the run and closed after it. "There" is the owner's machine; for helpers see below.
# "Free" there: it answers, no Steam and no game runs, 20 GB of memory are available, no ~/.config/dow4/no-games file.
# When its user opens Steam or a game there, or makes the no-games file, the run stops and waits for the sandbox here, at its
# old place in the line. His Steam is never closed. A lost connection does not stop the run: the result is fetched later.
# Two runs fit there side by side, each in a sandbox of its own (box1, box2); measured, neither gets slower. Here only one does.
# Two runs with a PICTURE of medium or high quality would fill the graphics memory there (16 GB): of those only one at a time.
# SPIKE and DOW4_BOX run here only, several packs too unless NOART=1 (then only their tables are copied there) or NOART=cards (tables and pictures; the Tyranids whole). --status: who is free, what runs and who waits.
#
# Helpers (phobos since 2027-01-02): slow machines that nobody plays on. They take a run only when neither the sandbox here nor the
# owner's machine has a place free, and only a small one: DIRECT=1, PICTURE low or none, nothing that films or measures time or
# frames. That is seen from the run itself: SPEED=1, UnitFilm=, SyncFilm=, Deaths=, tickStats, the orders film, screen, frames, perf.
# env STRONG=1: this run films or measures in some other way: never on a helper. Say it when in doubt.
# A small run may pass older ones in the line that cannot go to a helper. When heatguard there closes a test (75 C), or a helper gives
# no result, the run goes back to its old place in the line and is played on another machine.
#
# The other machines: ~/.config/dow4/game-hosts, a line each: <name> <places> [helper]. Without that file the one name in
# ~/.config/dow4/game-host, with two places. env DOW4_AWAY=<name>: only that one. No name = always here.
# Each needs: the same game build, the sandbox (dow4-mods tools/sandbox.sh setup), steam-wrap.sh as the game's launch option.
# env DIRECT=1: without Steam, on either machine (dow4-mods tools/boxrun.sh). The usual way for a worker's run. After a game update it ends with
# "no dump of game build" until dow4-mods tools/unwrap_dow4.py knows the new build: run without DIRECT until then.
# env RELEASE_ZIP="<file> [<file> ...]" RELEASE_REQ=<AutoPlay json>: release_test.sh with these zips, unpacked in this order, instead of boxmatch.sh; the
# key=value go to it. All 15 factions at once are gigabytes: DOW4_BOX=~/dow4-test/box1 keeps such a run here.
# env AWAY_PLACES=1: only one run at a time there (default: its places in game-hosts, else 2).
# env ONLY_AWAY=1: do not use the sandbox here (to test the way there). With DOW4_AWAY=<helper> it waits for that one in a line of its own.
set -uo pipefail
ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd); MODS=${DOW4_MODS:-$ROOT/../dow4-mods}
FIRST=$(cat ~/.config/dow4/game-host 2>/dev/null); SPOTS=; HELPERS=      # <name>:<place> of the owner's machine, of the helpers
while read -r h n k; do
  case "$h" in ''|'#'*) continue ;; esac
  [ -z "${DOW4_AWAY:-}" ] || [ "$h" = "$DOW4_AWAY" ] || continue
  if [ "$k" = helper ]; then HELPERS="$HELPERS $h:1"; else for i in $(seq 1 "${AWAY_PLACES:-${n:-2}}"); do SPOTS="$SPOTS $h:$i"; done; fi
done < <(cat ~/.config/dow4/game-hosts 2>/dev/null || echo "$FIRST")
[ -n "$SPOTS$HELPERS" ] || [ -z "${DOW4_AWAY:-}" ] || for i in $(seq 1 "${AWAY_PLACES:-2}"); do SPOTS="$SPOTS $DOW4_AWAY:$i"; done
B=$HOME/dow4-test/box1/game/DawnOfWar4/BepInEx
place() {   # <name>:<1 or 2>: the machine, folder, service, sandbox and lock of that place
  HOST=${1%:*}; N=${1##*:}; local x=; [ "$N" = 1 ] || x=$N
  HELPER=; case " $HELPERS " in *" $1 "*) HELPER=1 ;; esac
  W=dow4-test/away$x; UNIT=dow4-away$x; B0=dow4-test/box$N/game/DawnOfWar4/BepInEx; AWAY_LOCK=${XDG_RUNTIME_DIR:-$HOME/.cache}/dow4-box-away$x.lock
  [ "$HOST" = "$FIRST" ] || AWAY_LOCK=${AWAY_LOCK%.lock}-$HOST.lock      # the first machine's locks keep the name that older copies of this script use
  SSH="ssh -o BatchMode=yes -o ConnectTimeout=5 -o ServerAliveInterval=10 -o ServerAliveCountMax=6 $HOST"; }
. "$ROOT/tools/box_wait.sh"
case "${PICTURE:-}" in ''|*low) BIG= ;; *) BIG=big ;; esac
PASS=   # pass: older runs wait before us, but only such as cannot start beside the big picture that runs there now
may_look() { PASS=; box_first any && return 0; [ -z "$BIG" ] && box_first_small && PASS=pass; }

why_not() {   # BIG=big: this run needs much graphics memory. Prints why the place chosen with place() is not free; nothing = free
  [ -z "$HELPER" ] || { helper_why_not; return; }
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
helper_why_not() {   # nobody plays there, so an open Steam does not matter; its game build has to be the one here, its heat guard at work
  timeout 20 $SSH "bash -s $(cksum < "$HOME/dow4-test/box1/game/version.txt" | tr ' ' -)" 2>/dev/null <<'EOF' || echo "it does not answer"
[ -e ~/.config/dow4/no-games ] && { echo "switched off there (~/.config/dow4/no-games)"; exit 0; }
run=/run/user/$(id -u); export XDG_RUNTIME_DIR=$run
if systemctl --user is-active -q dow4-away || { [ -e "$run/dow4-away.pid" ] && kill -0 "$(cat "$run/dow4-away.pid")" 2>/dev/null; }; then echo "a test runs there"; exit 0; fi
ps -eo args | grep -qE '^[A-Z]:.*\.[e]xe' && { echo "a game runs there"; exit 0; }
[ "$(free -g | awk '/^Mem/{print $7}')" -ge 20 ] || { echo "too little memory free there"; exit 0; }
[ "$(cksum < ~/dow4-test/box1/game/version.txt | tr ' ' -)" = "$1" ] || { echo "no sandbox box1 with this game build there"; exit 0; }
systemctl --user is-active -q heatguard || { echo "its heatguard does not run"; exit 0; }
t=$(nvidia-smi --query-gpu=temperature.gpu --format=csv,noheader); [ "${t:-99}" -lt 60 ] || echo "its graphics card is still at ${t:-?} C"      # its fan reading is broken, always 0
EOF
}
here_idle() { ! _box_running && ! _box_reserved; }
small() {   # [key=value ...]: may this run go to a helper?
  [ -n "${DIRECT:-}" ] && [ -z "$BIG" ] && [ "${STRONG:-0}" = 0 ] && [ "${SPEED:-5}" != 1 ] || return 1
  ! printf '%s\n' "$@" "${EXTRA:-}" "${RELEASE_REQ:-}" | grep -qE '^(UnitFilm|SyncFilm|Deaths)=.|"tickStats": *true|^PlayerOrders=(.*\|)? *[^ |]+ (film|screen|frames|perf) '; }
first_small() {   # nobody alive before us who could go to a helper too? Such tickets have a word in them, those of older copies of this script are empty
  local t; for t in "$_BOX_Q"/*; do [ "$t" = "$BOX_TICKET" ] && return 0; [ -s "$t" ] && ! flock -n "$t" true 2>/dev/null && return 1; done; return 0; }
join() { box_join "$1"; [ -z "$HELP" ] || echo small >&7; }
idle=0
better() {   # is a place free on a faster machine? Then whoever is first takes it in a moment. Free for the third time in half a minute = nobody in front wants it
  local p free=
  if [ "${ONLY_AWAY:-0}" != 1 ] && here_idle; then free=1; ! box_first || return 0; fi
  if [ $KIND = any ] && [ -z "$free" ]; then for p in $SPOTS; do
    place "$p"; flock -n "$AWAY_LOCK" true || continue
    [ -n "$(PASS=; why_not)" ] || { free=1; break; }
  done; fi
  [ -n "$free" ] || { idle=0; return 1; }
  idle=$((idle + 1)); [ $idle -lt 3 ]
}

if [ "${1:-}" = --status ]; then
  here_idle && echo "here: free" || { echo "here: busy"; ps -eo etime=,args= | grep -E '^ *[0-9:-]+ bash [^ ]*tools/boxrun\.sh [^(]' | cut -c1-120; }
  for p in $SPOTS $HELPERS; do
    place "$p"; w=$(why_not); [ -n "$w" ] || flock -n "$AWAY_LOCK" true || w="a run is being copied there"
    echo "$HOST, place $N: ${w:-free}${HELPER:+ (helper: small DIRECT=1 runs, when nothing else is free)}"
  done
  [ -n "$SPOTS$HELPERS" ] || echo "no other machine named"
  box_line; exit 0
fi
[ $# -ge 2 ] || { sed -n '2,37p' "$0"; exit 2; }
ID=$1; OUT=$(realpath -m "$2"); shift 2; NAME=$(basename "$OUT")
# boxmatch.sh finds the pack and checks the arguments
if [ -z "${RELEASE_ZIP:-}" ] || [ -z "${PACKS:-}" ]; then
  plan=$(DRY=1 "$ROOT/tools/boxmatch.sh" "$ID" "$OUT" "$@") || exit 2
  PACKS=$(sed -n 's/^packs: //p' <<< "$plan"); export PACKS
  [ "${DRY:-0}" = 1 ] && { echo "$plan"; small "$@" && echo "a helper machine may take it" || echo "no helper machine: it films, measures, has a big picture, or DIRECT=1 is missing"; exit 0; }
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
# Returns its exit code, or: 90 not started, 91 its user wants the machine, 92 no Steam, 93 no result, 94 a helper got too hot.
away() {
  local rc r lost=0 patience=1800 O=$W/out/$NAME; [ -z "$HELPER" ] || patience=600
  $SSH "mkdir -p ~/$W/dow4-mods/build ~/$W/factions/build ~/$W/pack ~/$W/out ~/.local/share/dow4-test; rm -f ~/$O.rc ~/$O.away.log
        find ~/$W/out -mindepth 1 -maxdepth 1 -mtime +7 -exec rm -rf {} +" || return 90
  { rsync -a --delete "$MODS/tools" "$MODS/packs" "$HOST:$W/dow4-mods/" && rsync -a --delete "$MODS/build/AutoPlay" "$HOST:$W/dow4-mods/build/" &&
    rsync -a --delete "$ROOT/tools" "$HOST:$W/factions/" && rsync -a --delete "$ROOT/build/DoW4Factions" "$HOST:$W/factions/build/" &&
    send_packs && rsync -a "$MODS/tools/sandbox.sh" "$MODS/tools/steam-wrap.sh" "$HOST:.local/share/dow4-test/" &&
    rsync -a --mkpath --exclude /maps "$B/plugins/DoW4CustomMaps/" "$HOST:$B0/plugins/DoW4CustomMaps/" && rsync -a "$B/config/narfman0.dow4.custommaps.cfg" "$HOST:$B0/config/"; } || return 90
  local v=() k; [ -z "$HELPER" ] || v+=(HELPER=1); [ "$(wc -w <<< "$PACKS")" = 1 ] || v+=("PACK_DIRS=$(for p in $PACKS; do basename "$p"; done | paste -sd,)")
  for k in SPEED SLOW SECS MAXREAL SHOT ALLIES ENEMIES FOLLOW PICTURE EXTRA SLOT NOART OVERRIDE WINEDBG DIRECT; do [ -n "${!k:-}" ] && v+=("$k=$(printf %q "${!k}")"); done
  [ -z "$HELPER" ] || v+=("MAXREAL=$((2 * ${MAXREAL:-900}))")      # the later MAXREAL counts: the same match needs about twice the time on a helper
  # DIRECT=1 runs on the game's exe without Valve's wrapper (dow4-mods tools/unwrap_dow4.py): the copied code section of
  # the game build goes along, so the other machine needs no Steam-started run of its own to make it
  if [ -n "${DIRECT:-}" ]; then rsync -a --mkpath ~/.cache/dow4-unwrap/ "$HOST:.cache/dow4-unwrap/" || return 90; fi
  if [ -n "${RELEASE_ZIP:-}" ]; then send_zips || return 90; v+=("RELEASE_REQ=$(printf %q "$RELEASE_REQ")"); fi
  if [ -n "${ARENA:-}" ]; then rsync -aL "$ARENA" "$HOST:$W/arena.tsv" || return 90; v+=("ARENA=\$HOME/$W/arena.tsv"); fi     # an arena checkout's list of fights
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
         [ $((SECONDS - lost)) -lt $patience ] || { rc=93; break; } ;;
    esac
  done
  trap - TERM INT HUP
  [ $rc = 93 ] && return 93
  [ $rc != 94 ] || { $SSH "tail -1 ~/$O.away.log; rm -rf ~/$O ~/$O.*"; return 94; }      # cut off in the middle: its summary would only mislead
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

# try_places <name:place> ...: start at the first one that is free. Returns when the run did not end well there (gone=1) or none was free (all= why)
try_places() {
  local p no rc; all= gone=
  for p in "$@"; do
    place "$p"; exec 8>"$AWAY_LOCK"
    flock -n 8 || continue
    no=$(why_not)
    if [ -z "$no" ]; then
      box_leave; echo "$(date +%T) away: running on $HOST, place $N"; away "${ARGS[@]}"; rc=$?
      case $rc in 90) echo "away: could not start on $HOST" ;; 91) echo "away: stopped there, its user wants the machine" ;; 92) echo "away: Steam did not start on $HOST" ;; 93) echo "away: no result from $HOST" ;;
        94) echo "away: $HOST got too hot and closed the test, it is played again elsewhere" ;; *) exit $rc ;; esac
      if [ -n "$HELPER" ]; then HELPERS= HELP=; else KIND=here; fi      # not again for this run
      [ "${ONLY_AWAY:-0}" != 1 ] || [ $KIND = any ] || exit $rc
      join $KIND; gone=1; break
    fi
    all="$all${all:+; }$HOST, place $N: $no"
  done
  exec 8>&-
}

ARGS=("$@"); KIND=any; HELP=
{ [ "$(wc -w <<< "$PACKS")" = 1 ] || [ "${NOART:-0}" = 1 ] || [ "${NOART:-0}" = cards ]; } && [ -z "${SPIKE:-}${DOW4_BOX:-}" ] || { SPOTS=; HELPERS=; }
[ -n "$SPOTS" ] || KIND=here
[ -z "$HELPERS" ] || ! small "$@" || HELP=1
if [ "${ONLY_AWAY:-0}" = 1 ] && [ $KIND = here ]; then
  [ -n "$HELP" ] || { echo "ONLY_AWAY=1, but this run may not go to ${DOW4_AWAY:-another machine} (see the head of this script)"; exit 2; }
  _BOX_Q=$_BOX_Q-helper      # nobody else has to wait behind it
fi
join $KIND; said=; look=0; hlook=0
while :; do
  [ "${ONLY_AWAY:-0}" != 1 ] && box_try && here "$@"
  if [ $KIND = any ] && [ $SECONDS -ge $look ] && may_look && { [ "${ONLY_AWAY:-0}" = 1 ] || ! box_first || ! here_idle; }; then
    look=$((SECONDS + 10)); try_places $SPOTS
    [ -z "$all" ] || [ -n "$gone" ] || [ "$all" = "$said" ] || { echo "$(date +%T) away: not on $all"; said=$all; }
  fi
  if [ -n "$HELP" ] && [ $SECONDS -ge $hlook ] && first_small; then
    hlook=$((SECONDS + 10))
    if ! better; then
      try_places $HELPERS
      case "$all" in *"does not answer"*) hlook=$((SECONDS + 60)) ;; esac      # switched off: do not hold up the other looks for it
      [ -z "$all" ] || [ -n "$gone" ] || [ "$all" = "${hsaid:-}" ] || { echo "$(date +%T) away: not on $all"; hsaid=$all; }
    fi
  fi
  [ $SECONDS -gt "${WAIT:-14400}" ] && { echo "all machines busy for ${WAIT:-14400} s"; exit 3; }
  sleep 1
done
