# Sourced by boxmatch.sh and release_test.sh: one run at a time in the sandbox all sessions on this machine share.
#
#   . tools/box_wait.sh; box_wait [max seconds]   returns 0 when the sandbox is ours, 3 when the time is up
#
# Busy is a running tools/boxrun.sh or test game. dow4-campaign (its tools/box.sh) also reserves the sandbox, for one run
# or for a whole batch, with a process called "campaign holds the sandbox: tools/boxrun.sh"; it then waits 25 s and gives
# way if something else runs. So a reservation younger than 12 s may still be taken, an older one is respected: there may
# be no game between two runs of a batch. Ours is marked while the packs are installed (BOX_MARK looks like a running
# boxrun.sh to everybody) and the mark goes when the caller ends.
_box_running() { pgrep -f '^bash [^ ]*tools/boxrun\.sh' >/dev/null || pgrep -f '^[A-Z]:.*DoW4Test\.exe' >/dev/null || pgrep -x rsync >/dev/null; }
_box_reserved() {
  local p age
  for p in $(pgrep -f '^campaign holds the sandbox'); do
    age=$(ps -o etimes= -p "$p" 2>/dev/null | tr -d ' ')
    [ "${age:-0}" -ge 12 ] && return 0
  done
  return 1
}
# Look once more and put up the mark, one caller at a time (two waiting runs once took the sandbox in the same second).
# The lock is only held for that moment and not handed on: a Steam or game started later must not keep it.
_box_take() {
  local lock=${XDG_RUNTIME_DIR:-$HOME/.cache}/dow4-box.lock
  BOX_MARK=$(
    exec 9>"$lock"; flock 9
    if _box_running || _box_reserved; then exit 1; fi
    bash -c 'exec -a "bash tools/boxrun.sh (installing)" sleep 900' >/dev/null 2>&1 9>&- &
    echo $!; sleep 0.5
  )
}
box_wait() {
  local t0=$SECONDS free=0
  while :; do   # 3 looks in a row: nobody is between installing and starting
    if _box_running || _box_reserved; then free=0; else free=$((free + 1)); fi
    if [ $free -ge 3 ]; then _box_take && break; free=0; fi
    [ $((SECONDS - t0)) -gt "${1:-7200}" ] && { echo "sandbox busy for ${1:-7200} s"; return 3; }
    sleep 1
  done
  trap 'kill $BOX_MARK 2>/dev/null' EXIT
}
