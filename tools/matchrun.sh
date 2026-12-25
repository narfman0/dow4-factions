#!/usr/bin/env bash
# One real skirmish, played by the AI, with a pack on slot 1: the test that shows what a pack does over a whole match
# (what its AI builds and produces, which models get drawn, voices, texts, pictures, HUD, errors).
#
#   tools/matchrun.sh <pack id> <out dir> [key=value config lines for [Test]...]
#
# The match is started from the lobby on HiveCity_Manufactorum_Custom_OrkTest_6P. Slot 1 (the local player's slot;
# on this map the lobby gives it a skirmish AI like the others, and that AI plays it: dow4-mods diag/run43) picks the
# pack in the faction list. Team 1 = slots 1-3 on VeryHard, team 2 = slots 4-6 on VeryEasy, so the match is decided
# in about ten minutes; AutoPlay quits 25 s after the result ("untilFinished"), or after SECS seconds of play.
# The plugin's Follow camera keeps the game's camera on the pack's army (every fifth look on its base), so the
# screenshots show the pack and its models get drawn; Census=true writes the tables the summary reads.
# Afterwards tools/match_summary.py prints a summary and writes <out dir>/match.md.
#
# env: SECS     seconds of play at most (default 900)
#      SHOT     seconds between AutoPlay's screenshots (default 60)
#      ALLIES   AI level of slots 1-3, 0 VeryEasy .. 4 VeryHard (default 4);  ENEMIES  level of slots 4-6 (default 0)
#      FOLLOW=0 no Follow camera (the game's camera stays at slot 1's start)
#      FAST=1   AutoPlay's fast start (dow4-mods autorun.sh), SPEED=5 the game speed: a match in about half the
#               time. With FAST=1 the pack sits on its donor faction's slot, not slot 1 (see SLOT below), so the HUD
#               is not the pack's: for pictures of the HUD use SPEED alone.
#      SLOT     the pack's slot (default 1; with FAST=1 the donor's: Ork 1, AdeptusMechanicus 2, SpaceMarine 3)
#      DRY=1    print the AutoPlay request, the plugin config and the commands, run nothing
#      SUMMARY_ONLY=1  only read <out dir> again and rewrite match.md
#      and everything tools/testrun.sh reads (PACKS, OVERRIDE, DOW4_HOST, KEEP, WAIT); EXTRA adds AutoPlay request
#      fields to the ones above (a JSON object, e.g. EXTRA='{"tickStats": true}')
# A key=value given here replaces the tool's own value of that key (Follow, FollowEvery, Census, LobbySlots).
# The run replaces and then removes the plugin on the game host, like tools/testrun.sh.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 2 ] || { sed -n '2,24p' "$0"; exit 2; }
ID=$1; OUT=$2; shift 2
case "$ID" in *[!a-z0-9]*|'') echo "pack id must be lower-case letters and digits, got '$ID'" >&2; exit 2 ;; esac
MAP=HiveCity_Manufactorum_Custom_OrkTest_6P
SECS=${SECS:-900}; SHOT=${SHOT:-60}; ALLIES=${ALLIES:-4}; ENEMIES=${ENEMIES:-0}
for n in "$SECS" "$SHOT" "$ALLIES" "$ENEMIES"; do
  case "$n" in *[!0-9]*|'') echo "SECS, SHOT, ALLIES and ENEMIES must be whole numbers" >&2; exit 2 ;; esac
done
PY=/usr/bin/python3; [ -x "$PY" ] || PY=python3

if [ "${SUMMARY_ONLY:-0}" = 1 ]; then exec "$PY" "$ROOT/tools/match_summary.py" "$OUT" "$ID"; fi

# the tool's own config keys, unless the caller gives the key himself
# The pack's slot: 1 (the local player's, so the HUD is the pack's). With FAST=1 the lobby's player rows only come
# once the match starts and the pack is picked too late for a slot of another faction (crash while loading), so
# there the pack goes on the slot whose faction on this map is its donor (Ork 1, AdeptusMechanicus 2, SpaceMarine 3).
# SLOT=<n> says otherwise.
if [ "${FAST:-0}" = 1 ] && [ -z "${SLOT:-}" ]; then
  DONOR=$("$PY" - "$ID" "$ROOT" ${PACKS:-} <<'PYEOF'
import glob, json, os, re, sys
pid, root, repos = sys.argv[1], sys.argv[2], sys.argv[3:]
if not repos:
    repos = [os.path.dirname(os.path.dirname(p)) for p in sorted(glob.glob(os.path.join(root, "..", "dow4-*", "pack", "pack.json")))]
for r in repos:
    try:
        d = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(r, "pack", "pack.json")).read(), flags=re.M))
    except (OSError, ValueError):
        continue
    if d.get("id") == pid:
        print(d.get("donor", "")); break
PYEOF
)
  case "$DONOR" in AdeptusMechanicus) SLOT=2 ;; SpaceMarine) SLOT=3 ;; *) SLOT=1 ;; esac
fi
SLOT=${SLOT:-1}
ARGS=()
have() { local k=$1 a; shift; for a in "$@"; do [ "${a%%=*}" = "$k" ] && return 0; done; return 1; }
for kv in "LobbySlots=$SLOT:$ID" Census=true "Follow=$ID" FollowEvery=10; do
  [ "${FOLLOW:-1}" = 0 ] && case "$kv" in Follow*) continue ;; esac
  have "${kv%%=*}" "$@" || ARGS+=("$kv")
done
for kv in "$@"; do
  case "$kv" in *=*) ARGS+=("$kv") ;; *) echo "not a key=value: '$kv'" >&2; exit 2 ;; esac
done

REQ=$("$PY" - "$ALLIES" "$ENEMIES" "${EXTRA:-}" <<'PYEOF'
import json, sys
allies, enemies = int(sys.argv[1]), int(sys.argv[2])
if not (0 <= allies <= 4 and 0 <= enemies <= 4):
    sys.exit("ALLIES and ENEMIES are AI levels 0 (VeryEasy) .. 4 (VeryHard)")
req = {"mode": "lobby", "untilFinished": True,
       "difficulty": {"1": allies, "2": allies, "3": allies, "4": enemies, "5": enemies, "6": enemies}}
extra = json.loads(sys.argv[3] or "{}")
if not isinstance(extra, dict):
    sys.exit("EXTRA must be a JSON object")
req.update(extra)
print(json.dumps(req))
PYEOF
)

if [ "${DRY:-0}" = 1 ]; then
  echo "scenario: $MAP, at most $SECS s of play, a screenshot every $SHOT s"
  echo "AutoPlay request (as dow4-mods/tools/autorun.sh builds it):"
  "$PY" - "$MAP" "$SECS" "$SHOT" "$REQ" <<'PYEOF'
import json, sys
r = {"scenario": sys.argv[1], "seconds": float(sys.argv[2]), "maxSeconds": float(sys.argv[2]) + 600, "shotEvery": float(sys.argv[3])}
r.update(json.loads(sys.argv[4]))
print("  " + json.dumps(r))
PYEOF
  echo "plugin config [Test]:"; for kv in "${ARGS[@]}"; do echo "  ${kv%%=*} = ${kv#*=}"; done
  echo "command: EXTRA='$REQ' SHOT=$SHOT bash $ROOT/tools/testrun.sh $MAP $SECS $OUT ${ARGS[*]}"
  echo "then:    $PY $ROOT/tools/match_summary.py $OUT $ID"
  exit 0
fi

mkdir -p "$OUT"
set +e
# the log is written beside the run folder: the fetch at the end of the run replaces the folder's contents
RUNLOG="${OUT%/}.matchrun.log"
EXTRA="$REQ" SHOT=$SHOT bash "$ROOT/tools/testrun.sh" "$MAP" "$SECS" "$OUT" "${ARGS[@]}" > "$RUNLOG" 2>&1
rc=$?
set -e
cp "$RUNLOG" "$OUT/matchrun.log" 2>/dev/null || true
echo "run exit $rc (log $OUT/matchrun.log)"
# No autoplay.log: the game never started (seen when a Steam with a network was open on a second machine that has
# the game: the player's machine then answers the launch with a "stream it from there" prompt; and while Steam
# restarts). The Player.log that was fetched is then the PREVIOUS run's: summarising it reports another match.
if [ ! -s "$OUT/autoplay.log" ]; then
  rm -f "$OUT/Player.log" "$OUT/spawns.tsv" "$OUT/status.json"
  printf '# Match test: pack `%s`\n\n**The game never started** (no autoplay.log; see matchrun.log). Nothing was tested.\n' "$ID" > "$OUT/match.md"
  echo "the game never started: nothing to summarise"
  exit 4
fi
"$PY" "$ROOT/tools/match_summary.py" "$OUT" "$ID" || echo "summary failed"
echo "screenshots: $(ls "$OUT/shots" 2>/dev/null | wc -l) in $OUT/shots; summary in $OUT/match.md"
exit $rc
