#!/usr/bin/env bash
# Convert again only the models of a pack that came out black, then rebuild what is made from them. Run this
# yourself, from your own copies of the source art; everything stays under <pack repo>/out/ (git-ignored).
#
#   tools/pack_rebake.sh <pack repo> [<pack repo> ...]
#
# Per repo: tools/glb_black.py names the models whose converted file shows black surface (whole meshes, faces
# outside their picture's 0..1 square, a mostly black material). Those models are converted again whatever their
# stamps say (FORCE=1 tools/pack_convert.sh <repo> <models>, which also rebuilds their runtime models), then the
# contact sheets (tools/pack_sheet.sh, all models: a sheet is one picture) and the unit pictures of those models
# (tools/pack_cards.sh <repo> <models>) are made again, and glb_black.py is asked once more what is still black.
# A repo with nothing flagged is left alone. Logs: <repo>/out/rebake-<step>.log.
# env: DRY=1    list the models and what would run; convert and render nothing, write nothing but
#               <repo>/out/dry-rebake-<step>.log
#      ALSO     more model names to convert again besides the flagged ones ("slaughterer fury"); a name that is
#               no job of a repo is skipped for that repo
#      STEPS    which steps to run after the list (default "models sheet cards")
#      PY       python with numpy + Pillow (default: /usr/bin/python3 when it has them)
#      and everything tools/pack_convert.sh, pack_sheet.sh and pack_cards.sh read (TC_ROOT, BRES, BLENDER, ...)
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
[ $# -ge 1 ] || { sed -n '2,19p' "$0"; exit 2; }
VENV_PY=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/unitypy-venv/bin/python
if [ -z "${PY:-}" ]; then
  if /usr/bin/python3 -c "import numpy, PIL" 2>/dev/null; then PY=/usr/bin/python3
  elif [ -x "$VENV_PY" ]; then PY=$VENV_PY
  else PY=python3; fi
fi
export PY
DRY=${DRY:-0}
STEPS=${STEPS:-models sheet cards}
for repo in "$@"; do
  repo=$(realpath "$repo"); name=$(basename "$repo")
  [ -f "$repo/pack/art.tsv" ] || { echo "$name: no pack/art.tsv (tools/draft_art.py writes it): skipped"; continue; }
  [ -d "$repo/out/glb" ] || { echo "$name: no out/glb (nothing converted yet): skipped"; continue; }
  if ! flagged=$("$PY" "$ROOT/tools/glb_black.py" "$repo" --names); then
    echo "$name: tools/glb_black.py could not read every file (see above); going on with what it read"
  fi
  models=()
  for m in $flagged ${ALSO:-}; do
    [[ " ${models[*]:-} " == *" $m "* ]] && continue
    if cut -f1 "$repo/pack/art.tsv" | grep -qxF -- "$m"; then models+=("$m"); fi
  done
  if [ ${#models[@]} -eq 0 ]; then echo "$name: nothing flagged, nothing to do"; continue; fi
  echo "$name: ${#models[@]} models to convert again: ${models[*]}"
  pre=$([ "$DRY" = 1 ] && echo dry-rebake || echo rebake)
  for step in $STEPS; do
    log="$repo/out/$pre-$step.log"
    case "$step" in
      models) FORCE=1 DRY=$DRY "$ROOT/tools/pack_convert.sh" "$repo" "${models[@]}" > "$log" 2>&1; rc=$? ;;
      sheet)  DRY=$DRY "$ROOT/tools/pack_sheet.sh" "$repo" > "$log" 2>&1; rc=$? ;;
      cards)  if [ "$DRY" = 1 ]; then echo "to run: tools/pack_cards.sh $repo ${models[*]}" > "$log"; rc=0
              else "$ROOT/tools/pack_cards.sh" "$repo" "${models[@]}" > "$log" 2>&1; rc=$?; fi ;;
      *) echo "unknown step $step"; continue ;;
    esac
    printf '  %-7s %s  %s\n' "$step" "$([ $rc -eq 0 ] && echo ok || echo "FAILED($rc)")" "$(grep -v '^would \|^ok  \|^fresh \|^env ' "$log" | tail -1 | cut -c1-120)"
  done
  if [ "$DRY" != 1 ]; then
    left=$("$PY" "$ROOT/tools/glb_black.py" "$repo" --names | tr '\n' ' ')
    echo "  still black after the re-bake: ${left:-nothing}"
  fi
done
