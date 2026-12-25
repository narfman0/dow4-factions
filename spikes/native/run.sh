#!/usr/bin/env bash
# Probe run (docs/native-faction.md): install the spike plugin with the given flags, play a scenario with
# dow4-mods' AutoPlay, fetch spike.log, remove the spike plugin again (other plugins on the host are left alone).
#   spikes/native/run.sh <out dir> <seconds> key=value...     e.g. broker=1 res8=1 slot=4
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
S=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}
OUT=$(realpath -m "$1"); SECS=$2; shift 2
export DOW4_HOST=${DOW4_HOST:-9900x}
G=.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4/BepInEx
SSH="ssh -o BatchMode=yes $DOW4_HOST"
SCEN=${SCEN:-HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01}
export DOTNET_ROOT=$S/dotnet9 PATH=$S/dotnet9:$PATH DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
dotnet build "$ROOT/spikes/native" -c Release -p:RefDir="$ROOT/../dow4-mods/ref" -o "$S/natfac/build" -v q -nologo | grep -E ' error |rror\(s\)' || true
cleanup() { $SSH "rm -rf ~/$G/plugins/DoW4NativeSpike ~/$G/nativespike" || true; }
trap cleanup EXIT
$SSH "mkdir -p ~/$G/plugins/DoW4NativeSpike ~/$G/nativespike; rm -f ~/$G/nativespike/spike.log"
scp -q "$S/natfac/build/DoW4NativeSpike.dll" "$DOW4_HOST:$G/plugins/DoW4NativeSpike/"
F=$(mktemp); for kv in "$@"; do echo "$kv"; done > "$F"; scp -q "$F" "$DOW4_HOST:$G/nativespike/flags.txt"; rm -f "$F"
$SSH "P=\$(pgrep -u \$USER -x steam | head -1); [ -n \"\$P\" ] && eval \$(tr '\\0' '\\n' < /proc/\$P/environ | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XDG_RUNTIME_DIR|DBUS_SESSION_BUS_ADDRESS)=' | sed 's/^/export /') && (setsid nohup kde-inhibit --power --screenSaver sleep $((SECS + 600)) >/dev/null 2>&1 &) && kscreen-doctor --dpms on >/dev/null 2>&1" 2>/dev/null || true
set +e
( cd "$ROOT/../dow4-mods" && timeout $((SECS + 500)) tools/autorun.sh "$SCEN" "$SECS" "$OUT" ${SHOT:-0} ) > "$OUT.log" 2>&1
rc=$?
set -e
mkdir -p "$OUT"; scp -q "$DOW4_HOST:$G/nativespike/spike.log" "$OUT/spike.log" || echo "no spike.log"
tail -4 "$OUT.log" | cut -c1-200
echo "--- spike.log"; cut -c1-400 "$OUT/spike.log" 2>/dev/null
exit $rc
