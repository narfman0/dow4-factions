#!/usr/bin/env bash
# Convert a pack's models from YOUR OWN copy of the source art and build the runtime files. Run this yourself;
# the results stay under <pack repo>/out/ (git-ignored) and are never part of a repository or release.
#
#   tools/pack_convert.sh <pack repo> [model ...]
#
# Reads <repo>/pack/art.tsv (tools/draft_art.py writes it): name <TAB> source .whm <TAB> team colour <TAB> options.
# Per line: tools/convert_whm.sh -> <repo>/out/glb/<name>.glb, then tools/pack_models.py -> <repo>/out/models/.
# Incremental: a job is skipped when its GLB is there, is newer than the source .whm, and <repo>/out/glb/<name>.job
# (written after a conversion that succeeded) holds the same job: name, source, team colour file and options as they
# would run now. Change a model's options in sources.json, redraft, and only that model converts again.
# env: FORCE=1   convert every job again
#      ADOPT=1   GLBs converted before the .job files existed: take a GLB that is newer than its source and whose
#                log says the conversion succeeded as made by the job as it stands now, and write its .job
#                (only right if the job's options have not changed since)
#      DRY=1     check every job's inputs and print what would run; convert nothing, write nothing
#      TC_ROOT   folder holding the team colour files (default: scratch ua/survey/sga_art/art/team_colours)
#      SURVEY    survey folder for borrowed-animation lookups (default: ../dow4-tyranids/out/ua-survey)
#      PY        python with numpy + Pillow for the model build (default: python3)
#      CONVERT   the converter to call (default: tools/convert_whm.sh)
#      DOWROOT, BRES, BLENDER as in tools/convert_whm.sh
# Look at every result before trusting it (tools/pack_sheet.sh): the converter reports success for models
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
CONVERT=${CONVERT:-$ROOT/tools/convert_whm.sh}
mkdir -p "$REPO/out/glb"
ok=0; bad=0; fresh=0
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
  glb="$REPO/out/glb/$name.glb"; stamp="$REPO/out/glb/$name.job"; log="$REPO/out/glb/$name.log"
  # the job as it would run now; the stamp of the last successful conversion must say the same
  job=$(printf '%s\t%s\t%s\t%s' "$name" "$whm" "$tcf" "${extra[*]}")
  uptodate=0; adopt=0
  if [ "${FORCE:-0}" != 1 ] && [ -f "$glb" ] && [ "$glb" -nt "$whm" ]; then
    if [ -f "$stamp" ]; then
      [ "$(cat "$stamp")" = "$job" ] && uptodate=1
    elif [ "${ADOPT:-0}" = 1 ] && grep -q UA_CONVERT_OK "$log" 2>/dev/null; then
      uptodate=1; adopt=1
    fi
  fi
  # DRY=1: check every job's inputs and print what would run, convert nothing
  if [ "${DRY:-0}" = 1 ]; then
    [ -f "${whm%.whm}.whe" ] || echo "  note $name: no .whe beside the model (no animation events)"
    if [ $uptodate = 1 ]; then
      echo "fresh $name (up to date$([ $adopt = 1 ] && echo ', would be adopted'); FORCE=1 converts it again)"; fresh=$((fresh + 1))
    else
      echo "would $name <- ${whm##*/} | ${tcf##*/} | ${extra[*]:0:2} $([ ${#extra[@]} -gt 2 ] && echo "+$(( ${#extra[@]} - 2 )) more")"
    fi
    ok=$((ok + 1)); continue
  fi
  if [ $uptodate = 1 ]; then
    [ $adopt = 1 ] && printf '%s\n' "$job" > "$stamp"
    echo "fresh $name$([ $adopt = 1 ] && echo ' (adopted)')"; fresh=$((fresh + 1)); continue
  fi
  # no stamp while it runs: a conversion that dies half way is never taken for a finished one
  rm -f "$stamp"
  if "$CONVERT" "$whm" "$glb" "$tcf" "${extra[@]}" > "$log" 2>&1 && grep -q UA_CONVERT_OK "$log" && [ -f "$glb" ]; then
    printf '%s\n' "$job" > "$stamp"
    echo "ok   $name $(grep UA_CONVERT_OK "$log" | awk '{print $3" bones "$4" tris "$5" clips"}')"; ok=$((ok + 1))
  else
    echo "FAIL $name (see out/glb/$name.log)"; bad=$((bad + 1))
  fi
done < "$REPO/pack/art.tsv"
if [ "${DRY:-0}" = 1 ]; then echo "dry run: $ok jobs ready ($fresh of them up to date), $bad with missing inputs"; exit 0; fi
echo "converted $ok, up to date $fresh, failed $bad"
"$PY" "$ROOT/tools/pack_models.py" "$REPO" "$@"
