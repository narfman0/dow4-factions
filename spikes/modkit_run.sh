#!/usr/bin/env bash
# Try DoW4 ModKit + its UA Guard pack on the current game build, then remove every trace of it (docs/modkit.md).
# Needs both zips (Nexus mods 12 and 13) in ~/Downloads on the game host and ../dow4-mods for AutoPlay.
#   modkit_run.sh <run name> [allow]      "allow" sets Compat/AllowUnknownBuild = true
set -uo pipefail
export DOW4_HOST=${DOW4_HOST:-9900x}; H=$DOW4_HOST; D=.local/share/Steam/steamapps/common/DawnOfWar4/DawnOfWar4; B=$D/BepInEx
OUT=$(cd "$(dirname "$0")/.." && pwd)/out/runs/$1; mkdir -p "$(dirname "$OUT")"
clean() { ssh $H "rm -rf ~/$B/plugins/DoW4.ModKit ~/$B/plugins/DoW4.ModKit.Packs ~/$B/ModKit ~/$B/config/*odkit*.cfg ~/$B/config/*ModKit*.cfg 2>/dev/null; ls ~/$B/plugins | tr '\n' ' '"; }
trap clean EXIT
ssh $H "ps -eo args | grep -qE '[D]awnOfWar4\.exe'" && { echo "game running"; trap - EXIT; exit 2; }
ssh $H "ls -d ~/$B/plugins/DoW4.ModKit* 2>/dev/null" | grep -q . && { echo "ModKit already installed: not touching it"; trap - EXIT; exit 3; }
ssh $H "cd ~/$D && unzip -q -o ~/Downloads/'DoW4 ModKit 0.5.0 12 0.5 2026-12-01T22-47Z IhrstOne5.zip' && unzip -q -o ~/Downloads/'DoW4 UA FactionPacks 13 1 2026-12-01T22-56Z KnLCGfzvy.zip' && ls BepInEx/plugins BepInEx/plugins/DoW4.ModKit.Packs | tr '\n' ' '"; echo
if [ "${2:-}" = allow ]; then ssh $H "printf '[Compat]\nAllowUnknownBuild = true\n' > ~/$B/config/dow4.modkit.cfg"; fi
ssh $H "P=\$(pgrep -u \$USER -x steam | head -1); [ -n \"\$P\" ] && eval \$(tr '\\0' '\\n' < /proc/\$P/environ | grep -E '^(DISPLAY|WAYLAND_DISPLAY|XDG_RUNTIME_DIR|DBUS_SESSION_BUS_ADDRESS)=' | sed 's/^/export /') && (setsid nohup kde-inhibit --power --screenSaver sleep 700 >/dev/null 2>&1 &) && kscreen-doctor --dpms on >/dev/null 2>&1" 2>/dev/null || true
( cd ~/workspace/dow4-mods && timeout 560 tools/autorun.sh HiveCity_Manufactorum_HiveCity_01_Skirmish_6P_01 45 "$OUT" 0 ) > "$OUT.log" 2>&1
echo "autorun rc $?"; tail -2 "$OUT.log" | cut -c1-160
ssh $H "ls ~/$B/config | grep -i modkit; ls ~/$B/ModKit 2>/dev/null | tr '\n' ' '"; echo
