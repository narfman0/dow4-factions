#!/usr/bin/env bash
# Build the art of every sibling pack from YOUR OWN copies of the source files: models, voices, unit pictures.
# Run this yourself; everything lands in each pack's out/ folder (git-ignored) and never in a repository or release.
#
#   tools/pack_all.sh [pack repo ...]        default: every ../dow4-*/pack/sources.json
#
# Per pack: tools/pack_convert.sh (models; incremental, FORCE=1 converts everything again), tools/pack_sheet.sh
# (contact sheets out/sheet-units.png and out/sheet-buildings.png to look at), tools/pack_audio.py, tools/pack_cards.sh,
# each logged to <repo>/out/build-<step>.log. A step that fails is reported and the next one still runs.
# env as in those tools, plus:
#   DRY=1     only check the model jobs' inputs and list which voice sets exist; build nothing
#             (logs go to <repo>/out/dry-<step>.log, so the logs of a real build are left alone)
#   STEPS     which steps to run (default "models sheet audio cards")
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPOS=("$@")
if [ ${#REPOS[@]} -eq 0 ]; then
  for s in "$ROOT"/../dow4-*/pack/sources.json; do [ -f "$s" ] && REPOS+=("$(dirname "$(dirname "$s")")"); done
fi
STEPS=${STEPS:-models sheet audio cards}
DRY=${DRY:-0}
for repo in "${REPOS[@]}"; do
  repo=$(realpath "$repo"); name=$(basename "$repo"); mkdir -p "$repo/out"
  if grep -Eq '"localArt"[[:space:]]*:[[:space:]]*"retribution"' "$repo/pack/pack.json"; then
    echo "$name: player-local only; use better_models.py --build-only, never the old art pipeline"
    continue
  fi
  for step in $STEPS; do
    log="$repo/out/$([ "$DRY" = 1 ] && echo dry || echo build)-$step.log"
    case "$step" in
      models) DRY=$DRY "$ROOT/tools/pack_convert.sh" "$repo" > "$log" 2>&1; rc=$? ;;
      sheet)  if [ "$DRY" = 1 ]; then echo "skipped in a dry run" > "$log"; rc=0; else "$ROOT/tools/pack_sheet.sh" "$repo" > "$log" 2>&1; rc=$?; fi ;;
      audio)  if [ "$DRY" = 1 ]; then python3 "$ROOT/tools/pack_audio.py" "$repo" --list > "$log" 2>&1; else python3 "$ROOT/tools/pack_audio.py" "$repo" > "$log" 2>&1; fi; rc=$? ;;
      cards)  if [ "$DRY" = 1 ]; then echo "skipped in a dry run" > "$log"; rc=0; else "$ROOT/tools/pack_cards.sh" "$repo" > "$log" 2>&1; rc=$?; fi ;;
      *) echo "unknown step $step"; continue ;;
    esac
    printf '%-18s %-7s %s  %s\n' "$name" "$step" "$([ $rc -eq 0 ] && echo ok || echo "FAILED($rc)")" "$(grep -v '^would \|^ok  \|^fresh ' "$log" | tail -1 | cut -c1-110)"
  done
done