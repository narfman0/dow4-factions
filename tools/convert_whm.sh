#!/usr/bin/env bash
# Convert any DoW1 .whm (UA, its required mods, or a file extracted from a base-game SGA) to GLB.
# usage: tools/convert_whm.sh <whm file> <out.glb> <teamcolour file> [extra ua_convert args, e.g. --vis vis_a,vis_b]
# env: DOWROOT = "DoW folder" of symlinks + .module files (default: scratch ua/dowroot2, whose
#      UltimateApocalypse_THB.module lists every required mod incl. Chaos_Daemons),
#      MODULE = the module folder in it (default UltimateApocalypse_THB), UA_CONVERT = the converter script,
#      BRES = Blender user dir with blender_dow installed. Parallel runs need one BRES copy each:
#      ua_convert.py's factory reset reinstalls the addon's Pillow wheel in place.
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
SCR=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/ua
DOWROOT=${DOWROOT:-$SCR/dowroot2}
BRES=${BRES:-$SCR/bres}
BLENDER=${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}
WHM=$(realpath "$1"); OUT=$(realpath -m "$2"); TC=$(realpath "$3"); shift 3
mkdir -p "$(dirname "$OUT")" "$SCR/run"
cd "$SCR/run"
exec systemd-run --user --scope -q -p MemoryMax=12G \
  env -i HOME="$HOME" PATH=/usr/bin:/bin BLENDER_USER_RESOURCES="$BRES" \
  "$BLENDER" -b --python "${UA_CONVERT:-$ROOT/tools/ua_convert.py}" -- "$DOWROOT/${MODULE:-UltimateApocalypse_THB}" "$WHM" "$OUT" --teamcolour "$TC" "$@"
