# Sourced by boxmatch.sh, release_test.sh, box_away.sh and others: one run at a time in the sandbox all sessions on this
# machine share, in the order they came.
#
#   . tools/box_wait.sh; box_wait [max seconds]   returns 0 when the sandbox is ours, 3 when the time is up
#
# Busy is a running tools/boxrun.sh or test game, or an rsync into the sandbox. dow4-campaign (its tools/box.sh) also reserves
# the sandbox, for one run or for a whole batch, with a process called "campaign holds the sandbox: tools/boxrun.sh"; it then
# waits 25 s and gives way if something else runs. So a reservation younger than 12 s may still be taken, an older one is
# respected: there may be no game between two runs of a batch. Ours is marked while the packs are installed (BOX_MARK looks like
# a running boxrun.sh to everybody); the mark goes when the caller ends, however it ends.
#
# A test game that no boxrun.sh and no reservation stands behind for three minutes is a leftover (2026-12-31: Steam started the game a
# second time after a run had ended; it sat in the menu and held up the line for an hour). The first in line closes it.
#
# Order: every waiter has a ticket, a file named <time>.<pid>.<here|any> that it keeps locked. The kernel drops the lock with
# the process, so a dead waiter loses its place. Copies of this file from before 2026-12-29 know no tickets and still take any gap.
_BOX_RUN=${XDG_RUNTIME_DIR:-$HOME/.cache}; _BOX_Q=$_BOX_RUN/dow4-box-queue; _BOX_FREE=0; BOX_TICKET=; _BOX_LEFT=; _BOX_HERE=$(dirname "$(readlink -f "${BASH_SOURCE[0]}")")
clear_factions() {   # <a sandbox's BepInEx/plugins>: takes out every other folder with a copy of the plugin (a release zip's), which could run in place of the one in DoW4Factions
  local f; for f in "$1"/*/DoW4Factions.dll; do case "$f" in */DoW4Factions/DoW4Factions.dll|*'*'*) ;; *) rm -rf "${f%/*}" ;; esac; done; }
_box_rsync_in() {   # an rsync whose destination lies on this machine; a copy SENT from here to another host ends in host:path and is not ours
  ps -eo args= | grep -E '^rsync .*dow4-test/(box1|game)/' | grep -v -E ' [^ ]*:[^ ]*$' >/dev/null; }
_box_running() { pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null || _box_rsync_in; }
_box_reserved() {
  local p age
  for p in $(pgrep -f '^campaign holds the sandbox'); do
    age=$(ps -o etimes= -p "$p" 2>/dev/null | tr -d ' ')
    [ "${age:-0}" -ge 12 ] && return 0
  done
  return 1
}
_box_leftover() {   # called while we are first and the sandbox is busy
  if pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || _box_reserved || ! pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null; then _BOX_LEFT=; return; fi
  : "${_BOX_LEFT:=$SECONDS}"
  [ $((SECONDS - _BOX_LEFT)) -ge "${BOX_LEFTOVER:-180}" ] || return 0
  echo "$(date +%T) a test game without a run held the sandbox: closed"; _BOX_LEFT=
  "${DOW4_MODS:-$_BOX_HERE/../../dow4-mods}/tools/sandbox.sh" stop "${DOW4_BOX:-$HOME/dow4-test/box1}" 2>/dev/null || true
}
# Look once more and put up the mark, one caller at a time (two waiting runs once took the sandbox in the same second).
# The lock is only held for that moment and not handed on: a Steam or game started later must not keep it.
_box_take() {
  local lock=$_BOX_RUN/dow4-box.lock owner=$BASHPID
  BOX_MARK=$(
    exec 9>"$lock"; flock 9
    if _box_running || _box_reserved; then exit 1; fi
    OWNER=$owner bash -c 'exec -a "bash tools/boxrun.sh (installing)" tail --pid="$OWNER" -f /dev/null' >/dev/null 2>&1 7>&- 9>&- &
    echo $!; sleep 0.5
  )
}
box_join() {   # get in line: here = only this machine will do, any = the other one too (box_away.sh). Again = the old place
  mkdir -p "$_BOX_Q"; BOX_TICKET=$_BOX_Q/${_BOX_SINCE:=$(date +%s%N)}.$BASHPID.${1:-here}
  exec 7>"$_BOX_RUN/dow4-box-ticket.$BASHPID"; flock 7; mv "$_BOX_RUN/dow4-box-ticket.$BASHPID" "$BOX_TICKET"   # in the line only once it is locked
}
box_leave() { exec 7>&-; [ -z "$BOX_TICKET" ] || rm -f "$BOX_TICKET"; BOX_TICKET=; }
box_first() {   # nobody alive before us? box_first any = among those who can also go to the other machine
  local t
  for t in "$_BOX_Q"/*"${1:+.$1}"; do
    [ "$t" = "$BOX_TICKET" ] && return 0
    [ -e "$t" ] || continue
    flock -n "$t" true 2>/dev/null || return 1
    rm -f "$t"
  done
  return 0
}
box_first_small() {   # as box_first any, but runs that want a big PICTURE do not count (box_away.sh: they cannot use a second place beside each other)
  local t p
  for t in "$_BOX_Q"/*.any; do
    [ "$t" = "$BOX_TICKET" ] && return 0
    [ -e "$t" ] && ! flock -n "$t" true 2>/dev/null || continue
    p=${t##*/}; p=${p#*.}
    case "$( { tr '\0' '\n' < "/proc/${p%%.*}/environ"; } 2>/dev/null | sed -n 's/^PICTURE=//p' || true)" in ''|*low) return 1 ;; esac
  done
  return 1
}
box_try() {   # one look, to be called once a second; 0 = the sandbox is ours. 3 looks in a row: nobody is between installing and starting
  box_first || { _BOX_FREE=0; _BOX_LEFT=; return 1; }
  if _box_running || _box_reserved; then _BOX_FREE=0; _box_leftover; return 1; fi
  _BOX_FREE=$((_BOX_FREE + 1)); [ $_BOX_FREE -ge 3 ] || return 1
  _BOX_FREE=0; _box_take
}
box_line() {   # who waits, first come first
  local t n
  for t in "$_BOX_Q"/*; do
    [ -e "$t" ] && ! flock -n "$t" true 2>/dev/null || continue
    n=$(basename "$t"); t=${n#*.}
    echo "waiting $((($(date +%s) - ${n%%.*} / 1000000000) / 60)) min (${n##*.}): $(ps -o args= -p "${t%%.*}" | cut -c1-110)"
  done
}
box_wait() {
  local t0=$SECONDS
  if [ -n "${BOX_GIVEN:-}" ] && kill -0 "$BOX_GIVEN" 2>/dev/null; then BOX_MARK=$BOX_GIVEN   # box_away.sh waited for us
  else
    _BOX_SINCE=; box_join here
    until box_try; do
      [ $((SECONDS - t0)) -gt "${1:-7200}" ] && { box_leave; echo "sandbox busy for ${1:-7200} s"; return 3; }
      sleep 1
    done
    box_leave; [ $((SECONDS - t0)) -lt 10 ] || echo "waited $((SECONDS - t0)) s for the sandbox"
  fi
  unset BOX_GIVEN
  trap 'kill $BOX_MARK 2>/dev/null' EXIT
}
