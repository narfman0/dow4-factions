#!/usr/bin/env bash
# Contact sheets of the models YOU converted for a pack (tools/pack_convert.sh), to judge a build without the game:
#   <repo>/out/sheet-units.png      one row per unit model: front, side, a mid-frame of an attack or move clip
#   <repo>/out/sheet-buildings.png  one row per building model (names starting with bld_): bind pose, idle clip,
#                                   build clip, from above
# Each sheet is also written as pages of three model rows (out/sheet-units-01.png, -02, ...; tools/sheet_pages.py),
# for a reviewer who can open only a few pictures. A converted file whose model is no longer in pack/sources.json
# is left out of the sheets (and named); nothing is deleted.
# Run this yourself; the sheets show your source art and stay under <pack repo>/out/ (git-ignored).
#
#   tools/pack_sheet.sh <pack repo> [model ...]        default: every out/glb/*.glb of a model in sources.json
#
# env: TILE      tile size in pixels (default 300)
#      ROWS      model rows per page (default 3; 0 = no pages)
#      PY        python with Pillow for the pages (default: /usr/bin/python3 when it has it)
#      ALLPARTS=1  also the <model>_allparts.glb exports (every mesh shown at once)
#      DRY=1     print the Blender commands, render nothing
#      BLENDER   (default: ~/.cache/campaign-shots/blender-5.3.1-linux-x64/blender)
#      BRES      Blender user dir with blender_dow installed (its Pillow builds the sheet); default scratch ua/bres.
#                Not while a conversion is running on the same BRES: use a copy (see tools/convert_whm.sh).
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 1 ] || { sed -n '2,20p' "$0"; exit 2; }
REPO=$(realpath "$1"); shift
SCR=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/ua
BRES=${BRES:-$SCR/bres}
BLENDER=${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}
TILE=${TILE:-300}
ROWS=${ROWS:-3}
VENV_PY=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/unitypy-venv/bin/python
if [ -z "${PY:-}" ]; then
  if /usr/bin/python3 -c "import PIL" 2>/dev/null; then PY=/usr/bin/python3
  elif [ -x "$VENV_PY" ]; then PY=$VENV_PY
  else PY=python3; fi
fi
# the models the pack still has; without a sources.json (a plain folder of GLBs) every file counts
known=""; haveknown=0
if known=$(python3 "$ROOT/tools/ua_select.py" models "$REPO" 2>/dev/null); then haveknown=1; fi
units=(); blds=(); dropped=()
for g in "$REPO"/out/glb/*.glb; do
  [ -f "$g" ] || continue
  n=$(basename "$g" .glb)
  if [ $haveknown = 1 ] && ! printf '%s\n' "$known" | grep -qxF -- "${n%_allparts}"; then
    case "$n" in *_allparts) ;; *) dropped+=("$n") ;; esac
    continue
  fi
  case "$n" in *_allparts) [ "${ALLPARTS:-0}" = 1 ] || continue ;; esac
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "${n%_allparts}"; then continue; fi
  [ -f "$REPO/out/surface/$n.glb" ] && g="$REPO/out/surface/$n.glb"   # with its surface maps, if made
  case "$n" in bld_*) blds+=("$g") ;; *) units+=("$g") ;; esac
done
[ ${#dropped[@]} -eq 0 ] || echo "left out, no longer in pack/sources.json: ${dropped[*]}"
if [ ${#units[@]} -eq 0 ] && [ ${#blds[@]} -eq 0 ]; then echo "no GLBs in $REPO/out/glb: run tools/pack_convert.sh first"; exit 1; fi
sheet() {  # <out png> [--buildings] glb...
  local out=$1; shift
  local cmd=(env -i HOME="$HOME" PATH=/usr/bin:/bin BLENDER_USER_RESOURCES="$BRES" "$BLENDER" -b --python "$ROOT/tools/render_sheet.py" -- "$out" "$TILE" "$@")
  local pages=("$PY" "$ROOT/tools/sheet_pages.py" "$out" "$((TILE + 22))" "$ROWS")
  if [ "${DRY:-0}" = 1 ]; then
    printf '%q ' "${cmd[@]}"; echo
    [ "$ROWS" = 0 ] || { printf '%q ' "${pages[@]}"; echo; }
    return 0
  fi
  if "${cmd[@]}" > "${out%.png}.log" 2>&1 && grep -q SHEET_OK "${out%.png}.log"; then
    echo "ok   ${out##*/} ($(grep SHEET_OK "${out%.png}.log" | awk '{print $NF}') models)"
    # a model row is its pictures plus the 22-pixel label line tools/render_sheet.py draws above them
    [ "$ROWS" = 0 ] || "${pages[@]}" || echo "  no pages made for ${out##*/} (the sheet itself is there)"
  else
    echo "FAIL ${out##*/} (see ${out%.png}.log)"; return 1
  fi
}
rc=0
if [ ${#units[@]} -gt 0 ]; then sheet "$REPO/out/sheet-units.png" "${units[@]}" || rc=1; else echo "no unit models"; fi
if [ ${#blds[@]} -gt 0 ]; then sheet "$REPO/out/sheet-buildings.png" --buildings "${blds[@]}" || rc=1; else echo "no building models (bld_*)"; fi
[ "${DRY:-0}" = 1 ] || rm -rf "$REPO/out/_tiles"
exit $rc
