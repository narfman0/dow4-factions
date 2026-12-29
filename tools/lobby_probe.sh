#!/usr/bin/env bash
# The lobby probe, ONLINE: one launch of the sandbox copy that opens ONE PRIVATE lobby on the account Steam is logged in
# with, tries two user properties, leaves and closes the game (plugin/LobbyProbe.cs, docs/multiplayer.md).
#
#   ONLINE_OK=1 OWN_REQUEST_OK=1 tools/lobby_probe.sh <out dir, absolute>          DRY=1 prints the plan, runs nothing
#
# env: ONLINE_OK=1       the owner allows an online lobby now. Without it nothing runs
#      OWN_REQUEST_OK=1  the probe may make the lobby with its own request, private from the start (the game's own request
#                        is public and cannot be hooked: see LobbyProbe.cs). Without it there would be no lobby: refused
#      AWAY_DOWN_OK=1    go on when the owner's machine does not answer (then nobody has checked that no game runs there)
#      CLOUD_OK=1        go on when Steam's cloud list has files of the game that were changed here and not uploaded yet
#      WAIT=7200         seconds to wait for the sandbox
#      DOW4_BOX, DOW4_MODS  as in boxmatch.sh          DOW4_AWAY  the owner's machine, else ~/.config/dow4/game-host
#
# This machine's Steam normally runs without a network (dow4-mods tools/steam-isolated.sh). For the probe it is closed, a
# normal one is started, and whatever happens the EXIT trap closes the game and the online Steam, puts the sandbox's own
# plugins and settings back and starts the Steam without a network again. No login is ever typed here: when Steam wants
# one, the run stops. Exit code: 0 the probe ran to its end and left, 1 it stopped early, 2 refused, 3 a step failed,
# 5 SOMETHING WAS NOT PUT BACK (read the last lines).
set -uo pipefail
ROOT=$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)
OUT=${1:-}; OUT=${OUT%/}
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}; MODS=${DOW4_MODS:-$ROOT/../dow4-mods}
B=$BOX/game/DawnOfWar4/BepInEx; PL=$B/plugins; P=$PL/DoW4Factions; CFG=$B/config/narfman0.dow4.factions.cfg
ASIDE=$B/lobby-probe-aside                 # the sandbox's own plugins and our config file wait here during the launch
PLAYER="$BOX/prefix/pfx/drive_c/users/steamuser/AppData/LocalLow/KingArt GmbH/DawnOfWar4/Player.log"
STEAM_DIR=$HOME/.local/share/Steam; NEXT=$HOME/.config/dow4-test/next; APP=2272360
MANIFEST=$STEAM_DIR/steamapps/appmanifest_$APP.acf
LOGIN_MAX=${LOGIN_MAX:-150}; START_MAX=${START_MAX:-150}; GAME_MAX=${GAME_MAX:-480}; STALL_MAX=${STALL_MAX:-45}; SETTLE=${SETTLE:-10}
DLL=$ROOT/build/DoW4Factions
HOST=${DOW4_AWAY:-$(cat "$HOME/.config/dow4/game-host" 2>/dev/null || echo 9900x)}
export XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-/run/user/$(id -u)}

refuse() { echo "REFUSED: $*" >&2; exit 2; }
case "$OUT" in /*) ;; *) refuse "the out dir must be an absolute path" ;; esac
[ -f "$DLL/DoW4Factions.dll" ] && [ -f "$DLL/NVorbis.dll" ] || refuse "build the plugin first (tools/build.sh)"
grep -qa LobbyProbe "$DLL/DoW4Factions.dll" || refuse "this build has no lobby probe (tools/build.sh)"

if [ "${DRY:-0}" = 1 ]; then
  cat <<EOF
DRY=1: nothing runs
plugin   $DLL/DoW4Factions.dll $(sha256sum "$DLL/DoW4Factions.dll" | cut -d' ' -f1)
sandbox  $BOX, tools of $MODS, out $OUT
 1. refuse when a game runs on $HOST, or a newer build of the game is there (read-only check over ssh)
 2. wait for the sandbox and hold it until the end; refuse when a Steam with a network already runs here
 3. move everything in $PL and our settings to $ASIDE; install only DoW4Factions, no packs
 4. close the Steam without a network, start a normal one, wait for its login (at most $LOGIN_MAX s, no password typed)
 5. look at $HOST again; launch app $APP; wait for the game to quit by itself (at most $GAME_MAX s, then close it)
 6. copy factions.log, lobby_probe.tsv, LogOutput.log and Player.log (not printed) to the out dir
 7. always: close the game and the online Steam, put plugins and settings back, start the Steam without a network
 8. print step, value sent, server's answer, read-back
ONLINE_OK=${ONLINE_OK:-not set} OWN_REQUEST_OK=${OWN_REQUEST_OK:-not set}
EOF
  exit 0
fi
[ "${ONLINE_OK:-}" = 1 ] || refuse "this opens an online lobby on the owner's account. ONLINE_OK=1 says he allows it now"
[ "${OWN_REQUEST_OK:-}" = 1 ] || refuse "there is no safe hook on the game's own (public) lobby request. OWN_REQUEST_OK=1 lets the probe send its own private one (docs/multiplayer.md)"
[ -d "$PL" ] || refuse "no sandbox at $BOX"
for t in steam-isolated.sh sandbox.sh; do [ -x "$MODS/tools/$t" ] || refuse "no $t in $MODS/tools (set DOW4_MODS)"; done
MODS=$(cd "$MODS" && pwd)
[ ! -e "$OUT/launched" ] || refuse "$OUT already holds a run"
umask 077; mkdir -p "$OUT/installed" || refuse "cannot write to $OUT"
log() { local l; l="$(date '+%F %T') $*"; echo "$l"; echo "$l" >> "$OUT/lobby_probe.log"; }
die() { log "STOP: $*"; exit 3; }

acf() { sed -nE "s/^[[:space:]]*\"$1\"[[:space:]]+\"([^\"]*)\".*/\1/p" "$MANIFEST" 2>/dev/null | head -1; }
BUILD=$(acf buildid)

# ---- the owner's machine: only looked at. Prints why not; nothing = free
away_busy() {
  local r there
  r=$(timeout 25 ssh -o BatchMode=yes -o ConnectTimeout=8 "$HOST" 'bash -s' 2>/dev/null <<'EOF'
ps -eo args | grep -qE '^[A-Z]:.*(DawnOfWar4|DoW4Test)\.exe' && echo "busy Dawn of War IV runs there"
ps -eo args | grep -qE '[S]teamLaunch AppId=' && echo "busy a Steam game runs there"
pgrep -x steam >/dev/null && echo "note Steam is open there"
echo "build $(sed -nE 's/^[[:space:]]*"buildid"[[:space:]]+"([0-9]+)".*/\1/p' ~/.local/share/Steam/steamapps/appmanifest_2272360.acf 2>/dev/null)"
echo looked
EOF
  )
  if ! grep -qx looked <<< "$r"; then
    [ "${AWAY_DOWN_OK:-0}" = 1 ] || echo "it does not answer, so nobody knows whether the account is in use there (AWAY_DOWN_OK=1 goes on)"
    return
  fi
  grep -m1 '^busy ' <<< "$r" | cut -c6-
  there=$(sed -n 's/^build //p' <<< "$r")
  [ -n "$there" ] && [ -n "$BUILD" ] && [ "$there" -gt "$BUILD" ] && echo "it has build $there of the game, this machine $BUILD: an online Steam would update the files all tests here use"
  grep -q '^note ' <<< "$r" && log "$HOST: Steam is open there; the launch here may hang at a 'stream it' question (then this run stops)" >&2
  return 0
}

# ---- Steam here
steam_pids() { pgrep -u "$USER" -x steam; }
steam_state() {   # none, isolated, online
  local p n; p=$(steam_pids | tail -1); [ -n "$p" ] || { echo none; return; }
  n=$(readlink "/proc/$p/ns/net"); [ -n "$n" ] || { echo unknown; return; }
  [ "$n" = "$(readlink /proc/self/ns/net)" ] && echo online || echo isolated
}
# in a scope of its own: when this script runs as a systemd service, everything left in the service is killed at its end
outside() { if systemd-run --user --scope -q true 2>/dev/null; then systemd-run --user --scope -q --collect "$@"; else "$@"; fi; }
game_pids() { pgrep -u "$USER" -f '^[A-Z]:.*DoW4Test\.exe'; }
since() { local n; n=$(stat -c %s "$1" 2>/dev/null || echo 0); [ "$n" -ge "$2" ] && tail -c +$(($2 + 1)) "$1" 2>/dev/null || cat "$1" 2>/dev/null; }
size() { stat -c %s "$1" 2>/dev/null || echo 0; }

# ---- the sandbox's own plugins
put_back() {
  [ -d "$ASIDE" ] || return 0
  if [ -e "$P" ] && [ -e "$ASIDE/moved" ] && [ ! -e "$P/lobby-probe.marker" ]; then log "NOT PUT BACK: $P is not ours; the plugins are in $ASIDE"; return 1; fi
  if [ -e "$ASIDE/moved" ]; then rm -rf "$P"; rm -f "$CFG"; fi
  local f bad=0
  for f in "$ASIDE"/plugins/* "$ASIDE"/plugins/.[!.]*; do
    [ -e "$f" ] || continue
    if [ -e "$PL/${f##*/}" ]; then log "NOT PUT BACK: ${f##*/} is in $PL again; the old one stays in $ASIDE"; bad=1
    else mv "$f" "$PL/" || bad=1; fi
  done
  if [ -e "$ASIDE/config/${CFG##*/}" ]; then
    if [ -e "$CFG" ]; then log "NOT PUT BACK: $CFG is there again; the old one stays in $ASIDE"; bad=1
    else mv "$ASIDE/config/${CFG##*/}" "$CFG" || bad=1; fi
  fi
  [ $bad = 0 ] && rm -rf "$ASIDE"
  return $bad
}
collect() {
  [ "$LAUNCHED" = 1 ] && [ "$COLLECTED" = 0 ] || return 0
  COLLECTED=1
  local f
  for f in "$P/debug/factions.log" "$P/debug/lobby_probe.tsv" "$B/LogOutput.log" "$PLAYER"; do
    if [ "$f" -nt "$OUT/launched" ]; then cp "$f" "$OUT/" || log "could not copy $f"; else log "no ${f##*/} of this launch"; fi
  done
}
close_game() {
  local p i; p=$(game_pids); [ -n "$p" ] || return 0
  log "closing the game: process $(echo $p)"
  kill -TERM $p 2>/dev/null
  for i in $(seq 1 10); do game_pids >/dev/null || return 0; sleep 1; done
  p=$(game_pids); [ -n "$p" ] && kill -KILL $p 2>/dev/null
  for i in $(seq 1 5); do game_pids >/dev/null || return 0; sleep 1; done
  "$MODS/tools/sandbox.sh" stop "$BOX"     # everything with this sandbox's prefix, by process id
}

STEAM_TOUCHED=0; LAUNCHED=0; COLLECTED=0; HOLD=; BOX_MARK=
cleanup() {
  local rc=$? bad=0 i s
  trap '' INT TERM HUP; trap - EXIT
  log "putting everything back"
  rm -f "$NEXT"
  [ "$LAUNCHED" = 1 ] && close_game
  collect
  put_back || bad=1
  if [ $STEAM_TOUCHED = 1 ]; then
    for i in 1 2 3; do
      s=$(steam_state); [ "$s" = isolated ] && break
      [ "$s" = none ] || outside "$MODS/tools/steam-isolated.sh" stop || { log "try $i: Steam did not close"; sleep 3; continue; }
      outside "$MODS/tools/steam-isolated.sh" start || log "try $i: the Steam without a network did not start"
    done
    s=$(steam_state)
    if [ "$s" = isolated ]; then log "the Steam without a network runs again"
    else bad=1; log "NOT PUT BACK: Steam here is '$s'. By hand: $MODS/tools/steam-isolated.sh stop; $MODS/tools/steam-isolated.sh start"; fi
    [ "$(acf buildid)" = "$BUILD" ] || log "LOOK: Steam changed the game's build from $BUILD to $(acf buildid)"
  fi
  [ $bad = 0 ] && log "plugins and settings of the sandbox are back" || rc=5
  kill $HOLD $BOX_MARK 2>/dev/null
  log "end, exit code $rc"
  exit $rc
}

# ---- 1, 2: checks and the turn in the sandbox
w=$(away_busy); [ -z "$w" ] || refuse "$HOST: $w"
cp "$DLL/DoW4Factions.dll" "$DLL/NVorbis.dll" "$OUT/installed/" || die "cannot copy the plugin"
log "plugin $(sha256sum "$OUT/installed/DoW4Factions.dll" | cut -d' ' -f1), commit $(git -C "$ROOT" rev-parse --short HEAD 2>/dev/null)$(git -C "$ROOT" diff --quiet HEAD -- plugin 2>/dev/null || echo ' + local changes')"
log "waiting for the sandbox"
# shellcheck source=box_wait.sh
. "${BOX_WAIT:-$ROOT/tools/box_wait.sh}"; box_wait "${WAIT:-7200}" || die "the sandbox did not come free"
trap cleanup EXIT; trap 'exit 130' INT TERM HUP
# box_wait's own mark ends after 15 minutes; this one lasts for the whole run
bash -c 'exec -a "$1" sleep 2700' _ "${HOLD_NAME:-bash tools/boxrun.sh (lobby probe)}" >/dev/null 2>&1 & HOLD=$!
s=$(steam_state)
case $s in isolated | none) ;; *) die "a Steam with a network runs on this machine already ($s): it is not ours to close" ;; esac
[ -z "$(game_pids)" ] || die "the sandbox's game runs"
[ "$(acf StateFlags)" = 4 ] || die "Steam's files of the game are not in order here (StateFlags $(acf StateFlags))"
n=$(cat "$STEAM_DIR"/userdata/*/$APP/remotecache.vdf 2>/dev/null | grep -E '"syncstate"' | grep -vc '"1"')
[ "${n:-0}" = 0 ] || [ "${CLOUD_OK:-0}" = 1 ] || die "$n of the owner's cloud files of the game were changed here: an online Steam would upload them or ask (CLOUD_OK=1 goes on)"
w=$(away_busy); [ -z "$w" ] || die "$HOST: $w"
if [ -d "$ASIDE" ]; then log "an earlier probe was cut off: putting its plugins back first"; put_back || die "that failed"; fi

# ---- 3: only this plugin
log "installing"
mkdir -p "$ASIDE/plugins" "$ASIDE/config" || die "cannot write to the sandbox"
ls -A "$PL" > "$OUT/plugins-before.txt"
for f in "$PL"/* "$PL"/.[!.]*; do [ -e "$f" ] || continue; mv "$f" "$ASIDE/plugins/" || die "could not move ${f##*/} aside"; done
if [ -e "$CFG" ]; then mv "$CFG" "$ASIDE/config/" || die "could not move the settings aside"; fi
touch "$ASIDE/moved" || die "cannot write to the sandbox"
{ mkdir -p "$P" && touch "$P/lobby-probe.marker" && cp "$OUT/installed/DoW4Factions.dll" "$OUT/installed/NVorbis.dll" "$P/"; } || die "could not install the plugin"
printf '[General]\nEnabled = true\n[Test]\nLobbyProbe = true\nLobbyProbeOwnRequest = true\n' > "$CFG" || die "could not write the settings"
[ "$(ls -A "$PL")" = DoW4Factions ] || die "more than this plugin is installed"

# ---- 4: Steam with a network
d=$(pgrep -u "$USER" -x plasmashell | head -1); [ -n "$d" ] || die "no desktop session"
SESSION=(HOME="$HOME" USER="$USER" PATH="${SESSION_PATH:-/usr/bin:/bin:/usr/sbin}" LANG=C.UTF-8)
while IFS= read -r l; do SESSION+=("$l"); done < <(tr '\0' '\n' < "/proc/$d/environ" | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XDG_RUNTIME_DIR|DBUS_SESSION_BUS_ADDRESS|XAUTHORITY)=')
STEAM_TOUCHED=1
if [ "$s" = isolated ]; then log "closing the Steam without a network"; outside "$MODS/tools/steam-isolated.sh" stop || die "it did not close"; fi
[ "$(steam_state)" = none ] || die "a Steam still runs"
CONN=$STEAM_DIR/logs/connection_log.txt; c0=$(size "$CONN")
log "starting Steam with a network"
env "${SESSION[@]}" kscreen-doctor --dpms on >/dev/null 2>&1   # Steam does not launch while the screen sleeps
outside bash -c 'setsid nohup env -i "$@" -silent >/dev/null 2>&1 &' _ "${SESSION[@]}" steam
t=$SECONDS
until since "$CONN" "$c0" | grep -qE '\] \[Logged On,'; do
  if since "$CONN" "$c0" | grep -qE "LogOnResponse\(\).*'(Invalid Password|Access Denied|Expired|Revoked|Account Logon Denied|Invalid Login Auth Code|[^']*Two[- ]?Factor[^']*)'"; then die "Steam wants a login: nothing is typed here"; fi
  [ $((SECONDS - t)) -lt "$LOGIN_MAX" ] || die "Steam is not logged in after $LOGIN_MAX s (it may ask for a login)"
  sleep 1
done
[ "$(steam_state)" = online ] || die "Steam is '$(steam_state)', not online"
log "Steam is logged in after $((SECONDS - t)) s"
sleep "$SETTLE"
[ "$(acf StateFlags)" = 4 ] && [ "$(acf buildid)" = "$BUILD" ] || die "Steam wants to update the game (StateFlags $(acf StateFlags)): not launched"

# ---- 5: the one launch
w=$(away_busy); [ -z "$w" ] || die "$HOST: $w"
CONSOLE=$STEAM_DIR/logs/console_log.txt; c0=$(size "$CONSOLE")
mkdir -p "${NEXT%/*}"; echo "$BOX" > "$NEXT"; touch "$OUT/launched"; sleep 1
LAUNCHED=1; log "launch"; t=$SECONDS; ask=; asked=0
env -i "${SESSION[@]}" steam -applaunch $APP >/dev/null 2>&1 &
until [ -n "$(game_pids)" ]; do
  q=$(since "$CONSOLE" "$c0" | grep -aE "GameAction.*AppID $APP" | tail -1 | grep -oE 'waiting for user response to [A-Za-z]+' | sed 's/.* //')
  [ "$q" = "$ask" ] || { ask=$q; asked=$SECONDS; }
  [ -z "$ask" ] || [ $((SECONDS - asked)) -lt "$STALL_MAX" ] || die "Steam asks something ($ask) and waits: not answered here"
  [ $((SECONDS - t)) -lt "$START_MAX" ] || die "the game did not start within $START_MAX s"
  sleep 1
done
log "the game runs"
while [ -n "$(game_pids)" ]; do
  [ $((SECONDS - t)) -lt "$GAME_MAX" ] || die "the game still runs $GAME_MAX s after the launch: it is closed now (the server sees the connection end)"
  sleep 1
done
log "the game quit by itself after $((SECONDS - t)) s"
collect

# ---- 8: the answers
T=$OUT/lobby_probe.tsv
[ -s "$T" ] || die "no lobby_probe.tsv: the plugin did not run (LogOutput.log in $OUT)"
echo
awk -F'\t' '/^#/ { print; next } NF > 4 { printf "%-26s %-38s %-34s %-38s %s\n", $1, substr($2 ($2 != "" && $3 != "" ? "=" : "") $3, 1, 38), $4, $5, $6 }' "$T"
echo
if grep -qx '# end ok' "$T" && grep -qx '# connection closed yes' "$T"; then exit 0; fi
log "the probe did not run to its end: see lobby_probe.tsv and factions.log in $OUT"
exit 1
