#!/usr/bin/env bash
# Convert a pack's models from YOUR OWN copy of the source art and build the runtime files. Run this yourself;
# the results stay under <pack repo>/out/ (git-ignored) and are never part of a repository or release.
#
#   tools/pack_convert.sh <pack repo> [model ...]
#
# Reads <repo>/pack/art.tsv (tools/draft_art.py writes it): name <TAB> source .whm <TAB> team colour <TAB> options.
# Per line: tools/convert_whm.sh -> <repo>/out/glb/<name>.glb, then tools/pack_models.py -> <repo>/out/models/.
# env: TC_ROOT   folder holding the team colour files (default: scratch ua/survey/sga_art/art/team_colours)
#      SURVEY    survey folder for borrowed-animation lookups (default: ../dow4-tyranids/out/ua-survey)
#      PY        python with numpy + Pillow for the model build (default: python3)
#      DOWROOT, BRES, BLENDER as in tools/convert_whm.sh
# Look at every result before trusting it (tools/render_sheet.py): the converter reports success for models
# that come out with missing or doubled parts.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$(realpath "$1"); shift
SCR=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/ua
TC_ROOT=${TC_ROOT:-$SCR/survey/sga_art/art/team_colours}
SURVEY=${SURVEY:-$ROOT/../dow4-tyranids/out/ua-survey}
# numpy and Pillow are not in the system python here: prefer the scratch venv when it exists
VENV_PY=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/unitypy-venv/bin/python
PY=${PY:-$([ -x "$VENV_PY" ] && echo "$VENV_PY" || echo python3)}
UA_SRC=${UA_SRC:-$ROOT/../dow4-tyranids/src/ua/extracted}
mkdir -p "$REPO/out/glb"
ok=0; bad=0
while IFS=$'\t' read -r name whm tc opts; do
  [ -z "$name" ] && continue
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$name"; then continue; fi
  [ -f "$whm" ] || { echo "MISSING source for $name: $whm"; bad=$((bad + 1)); continue; }
  extra=()
  for o in $opts; do
    if [ "$o" = "--xref-auto" ]; then
      rel=${whm#*/art/ebps/}; spec=$(python3 "$ROOT/tools/xref_spec.py" "$SURVEY" "art/ebps/$rel" 2>/dev/null || true)
      [ -n "$spec" ] && extra+=(--xref "$spec")
    else
      extra+=("$o")
    fi
  done
  # team colours of the races UA adds itself live in its own module folders, not with the base game's
  tcf="$TC_ROOT/$tc"
  [ -f "$tcf" ] || tcf=$(ls "$UA_SRC"/*/*/[Dd]ata/art/team_colours/"$tc" 2>/dev/null | head -1)
  [ -f "$tcf" ] || { echo "MISSING team colour for $name: $tc"; bad=$((bad + 1)); continue; }
  # DRY=1: check every job's inputs and print what would run, convert nothing
  if [ "${DRY:-0}" = 1 ]; then
    [ -f "${whm%.whm}.whe" ] || echo "  note $name: no .whe beside the model (no animation events)"
    echo "would $name <- ${whm##*/} | ${tcf##*/} | ${extra[*]:0:2} $([ ${#extra[@]} -gt 2 ] && echo "+$(( ${#extra[@]} - 2 )) more")"; ok=$((ok + 1)); continue
  fi
  if "$ROOT/tools/convert_whm.sh" "$whm" "$REPO/out/glb/$name.glb" "$tcf" "${extra[@]}" > "$REPO/out/glb/$name.log" 2>&1 \
     && grep -q UA_CONVERT_OK "$REPO/out/glb/$name.log"; then
    echo "ok   $name $(grep UA_CONVERT_OK "$REPO/out/glb/$name.log" | awk '{print $3" bones "$4" tris "$5" clips"}')"; ok=$((ok + 1))
  else
    echo "FAIL $name (see out/glb/$name.log)"; bad=$((bad + 1))
  fi
done < "$REPO/pack/art.tsv"
if [ "${DRY:-0}" = 1 ]; then echo "dry run: $ok jobs ready, $bad with missing inputs"; exit 0; fi
echo "converted $ok, failed $bad"
"$PY" "$ROOT/tools/pack_models.py" "$REPO" "$@"
