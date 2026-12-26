#!/usr/bin/env bash
# Test run: install the plugin + packs on the game host, play a scenario with dow4-mods' AutoPlay, fetch logs and
# photos, then remove the plugin again (the game is left as it was).
#
#   tools/testrun.sh <scenario id> <seconds> <out dir> [key=value config lines for [Test]...]
#   (a key written General.<key>=value goes to the [General] section, e.g. General.HideDonorEffects=false)
# env: PACKS   pack repos to install, space-separated (default: every ../dow4-*/pack/pack.json);
#              a pack repo holds pack/ (pack.json, mapping.json, units.json, names.json) and out/{models,cards}
#      DOW4_HOST (default 9900x), KEEP=1 leaves the plugin installed, EXTRA (AutoPlay request fields, JSON object),
#      WITH_TYRANIDS=1 also installs ../dow4-tyranids (its own plugin) for the run,
#      WAIT=<seconds> wait this long for another test run on the host to finish (default 1500),
#      DRY=1 print host, packs and config, then stop before any ssh/scp (nothing is installed, nothing runs),
#      OVERRIDE=1 also installs each pack's local stand-in models and pictures, <repo>/out/override/{models,cards}
#              (tools/pack_override.py), into packs/<id>/{models,cards}/override/
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SCEN=$1; SECS=$2; OUT=$(realpath -m "$3"); shift 3
export DOW4_HOST=${DOW4_HOST:-9900x}
G=.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx
SSH="ssh -o BatchMode=yes $DOW4_HOST"
P=$G/plugins/DoW4Factions
# default packs: every sibling repo with a pack/pack.json, but not git worktrees of one (their .git is a file) and
# not dow4-tyranids: its pack makes the same _tyr_ ids as the standalone Tyranid plugin installed on the game host,
# and the two clash. WITH_TYR_PACK=1 takes it in (set the standalone plugin aside first: dow4-tyranids tools/aside.sh).
PACKS=${PACKS:-$(for d in "$ROOT"/../dow4-*/pack/pack.json; do [ -f "$d" ] || continue; r=$(dirname "$(dirname "$d")"); [ -f "$r/.git" ] && continue; [ "$(basename "$r")" = dow4-tyranids ] && [ "${WITH_TYR_PACK:-0}" != 1 ] && continue; echo "$r"; done | tr '\n' ' ')}

# DRY=1: say what the run would do and stop before anything touches the game host (no ssh, no scp, no game)
if [ "${DRY:-0}" = 1 ]; then
  echo "DRY=1: nothing is installed and nothing runs"
  echo "host $DOW4_HOST, scenario $SCEN, $SECS s, out dir $OUT, a screenshot every ${SHOT:-30} s"
  echo "plugin: $ROOT/build/DoW4Factions/DoW4Factions.dll"
  echo "packs: $PACKS"
  echo "AutoPlay request fields (EXTRA): ${EXTRA:-none}"
  echo "plugin config:"; for kv in "$@"; do echo "  $kv"; done
  exit 0
fi

# the host runs one game at a time and other sessions test on it too: wait for it to be free
busy() { $SSH "ps -eo args | grep -qE '[D]awnOfWar4\.exe'" && return 0; pgrep -f 'tools/autorun.sh' >/dev/null && return 0; return 1; }
t=0
while busy; do
  [ "$t" -ge "${WAIT:-1500}" ] && { echo "host still busy after ${WAIT:-1500}s"; exit 3; }
  sleep 15; t=$((t + 15))
done
[ "$t" -gt 0 ] && { echo "waited ${t}s for the host"; sleep 8; busy && { echo "host busy again"; exit 3; }; }

$SSH "rm -rf ~/$P; mkdir -p ~/$P/packs ~/$P/debug"
scp -q "$ROOT/build/DoW4Factions/DoW4Factions.dll" "$ROOT/build/DoW4Factions/NVorbis.dll" "$DOW4_HOST:$P/"
for repo in $PACKS; do
  id=$(python3 -c "import json,re,sys;print(json.loads(re.sub(r'^\s*//.*$','',open(sys.argv[1]).read(),flags=re.M))['id'])" "$repo/pack/pack.json")
  $SSH "mkdir -p ~/$P/packs/$id/models ~/$P/packs/$id/cards"
  rsync -a "$repo/pack/" "$DOW4_HOST:$P/packs/$id/"
  [ -d "$repo/out/models" ] && rsync -a "$repo/out/models/" "$DOW4_HOST:$P/packs/$id/models/"
  [ -d "$repo/out/cards" ] && rsync -a "$repo/out/cards/" "$DOW4_HOST:$P/packs/$id/cards/"
  [ -d "$repo/out/audio" ] && rsync -a "$repo/out/audio/" "$DOW4_HOST:$P/packs/$id/audio/"
  if [ "${OVERRIDE:-0}" = 1 ]; then
    for k in models cards; do
      [ -d "$repo/out/override/$k" ] && rsync -a "$repo/out/override/$k/" "$DOW4_HOST:$P/packs/$id/$k/override/"
    done
  fi
  echo "pack $id from $repo"
done
CFG=$(mktemp)
{
  echo "[General]"; echo "Enabled = true"
  for kv in "$@"; do case "$kv" in General.*) k=${kv%%=*}; echo "${k#General.} = ${kv#*=}" ;; esac; done
  echo "[Test]"
  for kv in "$@"; do case "$kv" in General.*) ;; *) echo "${kv%%=*} = ${kv#*=}" ;; esac; done
} > "$CFG"
scp -q "$CFG" "$DOW4_HOST:$G/config/narfman0.dow4.factions.cfg"; rm -f "$CFG"
if [ "${WITH_TYRANIDS:-0}" = 1 ]; then ( cd "$ROOT/../dow4-tyranids" && bash tools/install.sh ) || echo "tyranids install failed"; fi
# wake the screen and keep it awake (Steam waits at ShowInterstitials while the monitor is off)
$SSH "P=\$(pgrep -u \$USER -x steam | head -1); [ -n \"\$P\" ] && eval \$(tr '\\0' '\\n' < /proc/\$P/environ | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XDG_RUNTIME_DIR|DBUS_SESSION_BUS_ADDRESS)=' | sed 's/^/export /') && (setsid nohup kde-inhibit --power --screenSaver sleep $((SECS + 900)) >/dev/null 2>&1 &) && kscreen-doctor --dpms on >/dev/null 2>&1" 2>/dev/null || true
set +e
( cd "$ROOT/../dow4-mods" && SYNC_PACKS=${SYNC_PACKS:-1} timeout $((SECS + 700)) tools/autorun.sh "$SCEN" "$SECS" "$OUT" ${SHOT:-30} )
rc=$?
set -e
mkdir -p "$OUT/factions"
rsync -a "$DOW4_HOST:$P/debug/" "$OUT/factions/" || true
if [ "${KEEP:-0}" != 1 ]; then
  $SSH "rm -rf ~/$P ~/$G/config/narfman0.dow4.factions.cfg"
  if [ "${WITH_TYRANIDS:-0}" = 1 ]; then ( cd "$ROOT/../dow4-tyranids" && bash tools/install.sh --remove ) || true; fi
fi
echo "--- factions.log (head)"; head -70 "$OUT/factions/factions.log" 2>/dev/null | cut -c1-260
exit $rc
