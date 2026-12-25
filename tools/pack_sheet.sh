#!/usr/bin/env bash
# Contact sheets of the models YOU converted for a pack (tools/pack_convert.sh), to judge a build without the game:
#   <repo>/out/sheet-units.png      one row per unit model: front, side, a mid-frame of an attack or move clip
#   <repo>/out/sheet-buildings.png  one row per building model (names starting with bld_): bind pose, idle clip,
#                                   build clip, from above
# Run this yourself; the sheets show your source art and stay under <pack repo>/out/ (git-ignored).
#
#   tools/pack_sheet.sh <pack repo> [model ...]        default: every out/glb/*.glb
#
# env: TILE      tile size in pixels (default 300)
#      ALLPARTS=1  also the <model>_allparts.glb exports (every mesh shown at once)
#      DRY=1     print the Blender commands, render nothing
#      BLENDER   (default: ~/.cache/campaign-shots/blender-5.3.1-linux-x64/blender)
#      BRES      Blender user dir with blender_dow installed (its Pillow builds the sheet); default scratch ua/bres.
#                Not while a conversion is running on the same BRES: use a copy (see tools/convert_whm.sh).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 1 ] || { sed -n '2,15p' "$0"; exit 2; }
REPO=$(realpath "$1"); shift
SCR=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/ua
BRES=${BRES:-$SCR/bres}
BLENDER=${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}
TILE=${TILE:-300}
units=(); blds=()
for g in "$REPO"/out/glb/*.glb; do
  [ -f "$g" ] || continue
  n=$(basename "$g" .glb)
  case "$n" in *_allparts) [ "${ALLPARTS:-0}" = 1 ] || continue ;; esac
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "${n%_allparts}"; then continue; fi
  case "$n" in bld_*) blds+=("$g") ;; *) units+=("$g") ;; esac
done
if [ ${#units[@]} -eq 0 ] && [ ${#blds[@]} -eq 0 ]; then echo "no GLBs in $REPO/out/glb: run tools/pack_convert.sh first"; exit 1; fi
sheet() {  # <out png> [--buildings] glb...
  local out=$1; shift
  local cmd=(env -i HOME="$HOME" PATH=/usr/bin:/bin BLENDER_USER_RESOURCES="$BRES" "$BLENDER" -b --python "$ROOT/tools/render_sheet.py" -- "$out" "$TILE" "$@")
  if [ "${DRY:-0}" = 1 ]; then printf '%q ' "${cmd[@]}"; echo; return 0; fi
  if "${cmd[@]}" > "${out%.png}.log" 2>&1 && grep -q SHEET_OK "${out%.png}.log"; then
    echo "ok   ${out##*/} ($(grep SHEET_OK "${out%.png}.log" | awk '{print $NF}') models)"
  else
    echo "FAIL ${out##*/} (see ${out%.png}.log)"; return 1
  fi
}
rc=0
if [ ${#units[@]} -gt 0 ]; then sheet "$REPO/out/sheet-units.png" "${units[@]}" || rc=1; else echo "no unit models"; fi
if [ ${#blds[@]} -gt 0 ]; then sheet "$REPO/out/sheet-buildings.png" --buildings "${blds[@]}" || rc=1; else echo "no building models (bld_*)"; fi
[ "${DRY:-0}" = 1 ] || rm -rf "$REPO/out/_tiles"
exit $rc
