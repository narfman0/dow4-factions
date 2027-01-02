#!/usr/bin/env bash
# The match test of tools/matchrun.sh on THIS machine: the sandboxed copy of the game (dow4-mods tools/sandbox.sh,
# ~/dow4-test/box1), started without a window through a Steam that has no network, at game speed 5 with AutoPlay's
# "fast" start. About 5-6 minutes from launch to a closed game for a whole match, against about 13 on the player's
# machine, and it runs while that machine is busy with something else. Low settings at 720p: judge what the AI
# builds, resources, errors and logs here; judge how things look on the player's machine.
#
#   tools/boxmatch.sh <pack id> <out dir> [key=value config lines for [Test]...]
#
# The pack is put on the slot whose faction on HiveCity_Manufactorum_Custom_OrkTest_6P is its donor (Ork 1,
# AdeptusMechanicus 2, SpaceMarine 3): offline the lobby makes its player rows late, a pack picked for another
# faction's slot keeps that faction's clan and the match crashes while loading. So for SpaceMarine and
# AdeptusMechanicus packs the stock slot of the same faction (the control of matchrun.sh) is the pack itself;
# compare with an earlier run's control. Slots 1-3 VeryHard, 4-6 VeryEasy, as in matchrun.sh.
#
# env: PACKS    pack repos to install (default: only the repo of <pack id>, found among ../dow4-*/pack/pack.json and
#               $PACKS_FROM/*/pack/pack.json; fewer packs load faster)
#      PACKS_FROM  a folder of pack snapshots to look in first (tools/pack_snapshot.py)
#      SLOW     "110-125 700-760": normal speed only between these seconds of game time, for pictures and films that need
#               it; the rest runs at SPEED. Better than SPEED=1 for the whole match, which takes 3 to 5 times as long
#      A run with UnitFilm=, or with HumanPlayer=true and PlayerOrders=, needs neither SLOW nor SPEED=1 nor an exact SECS: it goes at normal speed
#      only while it films or reads tooltips and closes the game 20 s of game time after the last order (Pace=false, PaceGrace=<s>).
#      SPEED    game speed step (default 5; 1 = normal)      SECS  seconds of game time at most (default 900)
#      MAXREAL  seconds of real time at most (default 900)   SHOT  seconds between AutoPlay screenshots (default 60)
#      SLOT     the pack's slot (default by donor, see above; another faction's slot crashes as the battle starts,
#               with AutoPlay's fast start and without it)
#      ALLIES / ENEMIES  AI levels as in matchrun.sh         FOLLOW=0  no Follow camera
#      DOW4_BOX the sandbox (default ~/dow4-test/box1)       DOW4_MODS  the dow4-mods checkout with tools/boxrun.sh
#      PICTURE  "1920x1080 medium": size and quality of this run's picture (default 1280x720 low)
#      OVERRIDE=1  also the packs' local stand-in models (out/override)
#      ARENA=<arena.tsv>  the arena's fights (tools/arena.sh)      NOART=1  packs without models, pictures and voices
#      NOART=cards  only their pictures, no models and voices: what panels and menus need (the Tyranids come whole, the plugin refuses them without)
#      DRY=1    print what would run, run nothing
# One sandbox = one run at a time: the script waits for its turn (box_wait.sh). tools/box_away.sh, same arguments, takes
# whichever of the two machines is free first: use that unless the run has to be on this one.
# NEVER leave a normal (online) Steam running on this machine while tests run on the player's machine: that Steam
# then answers every launch with a "stream it from <this machine>" prompt and nothing starts. This script starts
# the isolated Steam itself when no Steam runs, and refuses when a Steam with a network runs.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || { sed -n '2,33p' "$0"; exit 2; }
ID=$1; OUT=$2; shift 2
case "$ID" in *[!a-z0-9]*|'') echo "pack id must be lower-case letters and digits, got '$ID'" >&2; exit 2 ;; esac
PY=/usr/bin/python3; [ -x "$PY" ] || PY=python3
BOX=${DOW4_BOX:-$HOME/dow4-test/box1}
B=$BOX/game/DawnOfWar4/BepInEx
P=$B/plugins/DoW4Factions
MODS=${DOW4_MODS:-}
if [ -z "$MODS" ]; then for m in "$ROOT/../dow4-mods"; do [ -x "$m/tools/boxrun.sh" ] && { MODS=$(cd "$m" && pwd); break; }; done; fi
[ -n "$MODS" ] || { echo "no dow4-mods checkout with tools/boxrun.sh next to this one (set DOW4_MODS)" >&2; exit 2; }
MAP=HiveCity_Manufactorum_Custom_OrkTest_6P
SPEED=${SPEED:-5}; SECS=${SECS:-900}; MAXREAL=${MAXREAL:-900}; SHOT=${SHOT:-60}; ALLIES=${ALLIES:-4}; ENEMIES=${ENEMIES:-0}

packid() { "$PY" -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))[sys.argv[2]])" "$1/pack/pack.json" "$2"; }
if [ -z "${PACKS:-}" ]; then
  for d in ${PACKS_FROM:+"$PACKS_FROM"/*/pack/pack.json} "$ROOT"/../dow4-*/pack/pack.json; do
    [ -f "$d" ] || continue; r=$(dirname "$(dirname "$d")")
    { [ -n "${PACKS_FROM:-}" ] && [ "${d#"$PACKS_FROM"}" != "$d" ]; } || [ ! -f "$r/.git" ] || continue   # a git worktree holds unfinished work: name it in PACKS
    [ "$(packid "$r" id)" = "$ID" ] && { PACKS=$r; break; }
  done
fi
[ -n "${PACKS:-}" ] || { echo "no pack repo with id '$ID' found (set PACKS)" >&2; exit 2; }
MINE=; for r in $PACKS; do [ "$(packid "$r" id)" = "$ID" ] && MINE=$r; done
[ -n "$MINE" ] || { echo "PACKS has no pack with id '$ID'" >&2; exit 2; }
DONOR=$(packid "$MINE" donor)
case "$DONOR" in Ork) DS=1 ;; AdeptusMechanicus) DS=2 ;; SpaceMarine) DS=3 ;; *) DS=1 ;; esac
SLOT=${SLOT:-$DS}

ARGS=()
# a script of orders or a film ends the run by itself (plugin/Pace.cs); Pace=false = play on until SECS. A film also needs AutoPlay's speed control
case " $* " in *" UnitFilm="*|*" HumanPlayer=true"*" PlayerOrders="*|*" PlayerOrders="*" HumanPlayer=true "*) PACE="Pace=true" ;; *) PACE= ;; esac
case " $* " in *" Pace=false "*) PACE= ;; esac
[ -z "$PACE" ] || [ -z "${SLOW:-}" ] || { echo "SLOW is not needed with Pace=true and is left out (Pace=false to use it)"; SLOW=; }
[ -z "$PACE" ] || [ "${SECS%.*}" -ge 1500 ] || SECS=1500      # the script ends the run; MAXREAL stays the limit in real time
have() { local k=$1 a; shift; for a in "$@"; do [ "${a%%=*}" = "$k" ] && return 0; done; return 1; }
for kv in $PACE "LobbySlots=$SLOT:$ID" Census=true "Follow=$ID" FollowEvery=10; do
  [ "${FOLLOW:-1}" = 0 ] && case "$kv" in Follow*) continue ;; esac
  have "${kv%%=*}" "$@" || ARGS+=("$kv")
done
for kv in "$@"; do case "$kv" in *=*) ARGS+=("$kv") ;; *) echo "not a key=value: '$kv'" >&2; exit 2 ;; esac; done

REQ=$("$PY" - "$MAP" "$SECS" "$MAXREAL" "$SHOT" "$SPEED" "$ALLIES" "$ENEMIES" "${EXTRA:-}" "${SLOW:-}" <<'PYEOF'
import json, sys
m, secs, maxreal, shot, speed, allies, enemies, extra, slow = sys.argv[1:10]
a, e = int(allies), int(enemies)
r = {"scenario": m, "mode": "lobby", "seconds": float(secs), "maxSeconds": float(maxreal), "shotEvery": float(shot),
     "fast": True, "untilFinished": True, "endingGrace": 12, "difficulty": {"1": a, "2": a, "3": a, "4": e, "5": e, "6": e}}
if float(speed) != 1:
    r["speed"] = float(speed)
if slow:
    r["slow"] = [[float(x) for x in w.split("-")] for w in slow.split()]
r.update(json.loads(extra or "{}"))
print(json.dumps(r))
PYEOF
)
NAME=fx-$(basename "$OUT")

if [ "${DRY:-0}" = 1 ]; then
  echo "DRY=1: nothing runs"
  echo "sandbox $BOX, dow4-mods tools from $MODS, plugin $ROOT/build/DoW4Factions/DoW4Factions.dll"
  echo "packs: $PACKS"; echo "pack $ID (donor $DONOR) on slot $SLOT"
  echo "request: $REQ"; echo "config [Test]:"; for kv in "${ARGS[@]}"; do echo "  ${kv%%=*} = ${kv#*=}"; done
  exit 0
fi
[ -d "$B/plugins" ] || { echo "no sandbox at $BOX (dow4-mods tools/sandbox.sh makes it)" >&2; exit 2; }
[ -f "$ROOT/build/DoW4Factions/DoW4Factions.dll" ] || { echo "build the plugin first (tools/build.sh)" >&2; exit 2; }

# one sandbox, one run
. "$ROOT/tools/box_wait.sh"; box_wait || exit 3
# Steam: the isolated one, started here if none runs (DIRECT=1: no Steam, the game's exe without Valve's wrapper)
if [ -z "${DIRECT:-}" ]; then
S=$(pgrep -u "$USER" -x steam | tail -1 || true)
if [ -z "$S" ]; then "$MODS/tools/steam-isolated.sh" start
elif [ "$(readlink "/proc/$S/ns/net")" = "$(readlink /proc/self/ns/net)" ]; then
  echo "a Steam with a network runs on this machine: close it (it blocks launches on the player's machine), then run again" >&2; exit 3
fi
fi

# packs stay in the sandbox between runs and are brought up to date (local disk: seconds); others are removed
clear_factions "$B/plugins"; rm -rf "$P/debug"; mkdir -p "$P/packs" "$P/debug" "$B/config"
cp "$ROOT/build/DoW4Factions/DoW4Factions.dll" "$ROOT/build/DoW4Factions/NVorbis.dll" "$P/"
KEEPIDS=" "
art_of() { case "${NOART:-0}" in 1) false ;; cards) [ "$1" = cards ] || [ "$id" = tyr ] ;; *) true ;; esac; }
for repo in $PACKS; do
  id=$(packid "$repo" id); KEEPIDS="$KEEPIDS$id "; mkdir -p "$P/packs/$id"
  rsync -aL --delete --exclude /models --exclude /cards --exclude /audio "$repo/pack/" "$P/packs/$id/"
  # Tyranids: only the Retribution conversion, never what an old checkout has in out/models (tools/retribution.py)
  art=$repo/out over=${OVERRIDE:-0}; [ "$id" != tyr ] || { art=/nonexistent; over=1; }; [ "${NOART:-0}" != 1 ] || [ "$id" != tyr ] || over=0
  for k in models cards audio; do
    if art_of $k && [ -d "$art/$k" ]; then rsync -aL --delete "$art/$k/" "$P/packs/$id/$k/"; else rm -rf "$P/packs/$id/$k"; mkdir -p "$P/packs/$id/$k"; fi
  done
  if art_of hud && [ -d "$art/hud/$id" ]; then mkdir -p "$P/packs/$id/hud"; rsync -aL "$art/hud/$id/" "$P/packs/$id/hud/"; fi   # tools/make_hud.py
  # OVERRIDE=1: the local stand-in models too (tools/pack_override.py), as in testrun.sh
  if [ "$over" = 1 ]; then for k in models cards audio hud; do
    if art_of $k && [ -d "$repo/out/override/$k" ]; then mkdir -p "$P/packs/$id/$k/override"; rsync -aL "$repo/out/override/$k/" "$P/packs/$id/$k/override/"; fi
  done; fi
  echo "pack $id from $repo"
done
rm -f "$P/arena.tsv"; [ -z "${ARENA:-}" ] || cp "$ARENA" "$P/arena.tsv"
for d in "$P"/packs/*/; do i=$(basename "$d"); case "$KEEPIDS" in *" $i "*) ;; *) rm -rf "$d" ;; esac; done
{
  echo "[General]"; echo "Enabled = true"
  for kv in "${ARGS[@]}"; do case "$kv" in General.*) k=${kv%%=*}; echo "${k#General.} = ${kv#*=}" ;; esac; done
  echo "[Test]"
  for kv in "${ARGS[@]}"; do case "$kv" in General.*|Colours.*) ;; *) echo "${kv%%=*} = ${kv#*=}" ;; esac; done
  echo "[Colours]"
  for kv in "${ARGS[@]}"; do case "$kv" in Colours.*) k=${kv%%=*}; echo "${k#Colours.} = ${kv#*=}" ;; esac; done
} > "$B/config/narfman0.dow4.factions.cfg"

# CONTENT=<folder with a catalog_*.bin and its bundles>: for this run the game finds it under Addressables/ beside its own (spikes/real-model)
if [ -n "${CONTENT:-}" ]; then
  A=$BOX/game/Addressables; [ -L "$A" ] || { echo "$A is no link: an earlier run was cut off, see CONTENT in boxmatch.sh" >&2; exit 2; }
  WAS=$(readlink "$A"); rm "$A"; mkdir "$A"; ln -s "$WAS/Base" "$A/Base"; cp -r "$CONTENT" "$A/"
  trap 'kill $BOX_MARK 2>/dev/null; rm -rf "$A"; ln -s "$WAS" "$A"' EXIT
fi

# SPIKE=<dir with a built probe plugin>: installed for this run only, with SPIKE_FLAGS (key=value ...); its log is fetched
if [ -n "${SPIKE:-}" ]; then
  trap 'kill $BOX_MARK 2>/dev/null; rm -rf "$B/plugins/DoW4SyncSpike" "$B/syncspike"' EXIT
  mkdir -p "$B/plugins/DoW4SyncSpike" "$B/syncspike"; cp "$SPIKE/DoW4SyncSpike.dll" "$B/plugins/DoW4SyncSpike/"
  printf '%s\n' ${SPIKE_FLAGS:-on=1} > "$B/syncspike/flags.txt"
fi

mkdir -p "$(dirname "$OUT")"; RUNLOG="${OUT%/}.boxmatch.log"
if [ -n "${PICTURE:-}" ]; then printf 'RES=%s\nQUALITY=%s\n' $PICTURE > "$BOX/picture"; fi
rm -rf "$HOME/dow4-test/runs/$NAME"   # else the shots of an earlier run of this name stay among the new ones
set +e
[ -z "${WINEDBG:-}" ] || echo "$WINEDBG" > "${DOW4_BOX:-$HOME/dow4-test/box1}/winedebug"
"$MODS/tools/boxrun.sh" "$NAME" "$REQ" > "$RUNLOG" 2>&1; rc=$?
set -e
rm -rf "$OUT"; mkdir -p "$OUT/factions"
cp "${DOW4_BOX:-$HOME/dow4-test/box1}/run.log" "$OUT/game_stderr.log" 2>/dev/null || true
echo "$(sha256sum "$P/DoW4Factions.dll" | cut -d" " -f1) plugin, on $(uname -n)" > "$OUT/build.txt"
rsync -a "$HOME/dow4-test/runs/$NAME/" "$OUT/"; rsync -a "$P/debug/" "$OUT/factions/"; cp "$RUNLOG" "$OUT/matchrun.log"
[ -z "${SPIKE:-}" ] || cp "$B/syncspike/spike.log" "$OUT/" || true
printf '%s\n' "$REQ" > "$OUT/request.taken.json"
echo "run exit $rc: $(grep -E '^(launch|quit) ' "$RUNLOG" | tr '\n' ' ') (log $OUT/matchrun.log)"
if [ ! -s "$OUT/autoplay.log" ]; then
  printf '# Match test: pack `%s`\n\n**The game never started** (no autoplay.log; see matchrun.log). Nothing was tested.\n' "$ID" > "$OUT/match.md"
  echo "the game never started: nothing to summarise"; exit 4
fi
{ grep "speed:" "$OUT/autoplay.log" || true; } | sed -n '1p;$p' | cut -c1-120   # no such line at SPEED=1
"$PY" "$ROOT/tools/match_summary.py" "$OUT" "$ID" || echo "summary failed"
echo "screenshots: $(ls "$OUT/shots" 2>/dev/null | wc -l) in $OUT/shots; summary in $OUT/match.md"
exit $rc
