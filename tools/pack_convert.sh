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
# would run now, and the converter's version (CONVERTER_VERSION in tools/ua_convert.py). Change a model's options in
# sources.json, redraft, and only that model converts again; a converter fix converts everything again.
# A job with name lists (sources.json "show"/"hide"/"vis"/"clips") carries "--job art/<name>.json" in its options:
# the file is looked up under <repo>/pack/, handed to the converter, and its content is part of the stamp. A job
# file that only narrows the clip list to what mapping.json plays does not make a model stale that was converted
# before with every clip.
# A converted model's line ends with the number of converter warnings (UA_CONVERT_WARN lines in its log: names
# that are not in the model, a selection that matched nothing, the default look replaced by "everything").
# env: FORCE=1   convert every job again
#      ADOPT=1   GLBs converted before the .job files existed: take a GLB that is newer than its source and whose
#                log says the conversion succeeded as made by the job as it stands now, and write its .job
#                (only right if the job's options and the converter have not changed since)
#      DRY=1     check every job's inputs and print what would run; convert nothing, write nothing
#      TC_ROOT   folder holding the team colour files (default: scratch ua/survey/sga_art/art/team_colours)
#      SURVEY    survey folder for borrowed-animation lookups (default: ../dow4-tyranids/out/ua-survey)
#      PY        python with numpy + Pillow for the model build (default: python3)
#      SURFACE=0 no surface maps (tools/pack_surface.py), the colour pictures alone
#      PAINT=0   no colour schemes (tools/pack_paint.py)
#      CONVERT   the converter to call (default: tools/convert_whm.sh)
#      DOWROOT, BRES, BLENDER as in tools/convert_whm.sh
# Look at every result before trusting it (tools/pack_sheet.sh): the converter reports success for models
# that come out with missing or doubled parts.
set -uo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$(realpath "$1"); shift
if grep -Eq '"id"[[:space:]]*:[[:space:]]*"tyr"' "$REPO/pack/pack.json"; then
  echo "Tyranids: art only from Retribution, ../dow4-tyranids/better_models.py --build-only" >&2; exit 2
fi
SCR=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/ua
TC_ROOT=${TC_ROOT:-$SCR/survey/sga_art/art/team_colours}
SURVEY=${SURVEY:-$ROOT/../dow4-tyranids/out/ua-survey}
# numpy and Pillow: the system python when it has them (a scratch venv can be pruned mid-build), else the scratch
# venv, else whatever python3 is on PATH
VENV_PY=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/unitypy-venv/bin/python
if [ -z "${PY:-}" ]; then
  if /usr/bin/python3 -c "import numpy, PIL" 2>/dev/null; then PY=/usr/bin/python3
  elif [ -x "$VENV_PY" ]; then PY=$VENV_PY
  else PY=python3; fi
fi
UA_SRC=${UA_SRC:-$ROOT/../dow4-tyranids/src/ua/extracted}
CONVERT=${CONVERT:-$ROOT/tools/convert_whm.sh}
# CONVERTER_VERSION = "<n>" in tools/ua_convert.py: bumped whenever a change there alters what a conversion writes.
# Setting it in the environment overrides that: CONVERTER_VERSION=1 accepts the models converted before versions
# were recorded as they are (they then lack whatever the newer converter fixes).
CONVERTER_VERSION=${CONVERTER_VERSION:-$(grep -m1 '^CONVERTER_VERSION' "$ROOT/tools/ua_convert.py" | cut -d'"' -f2)}
mkdir -p "$REPO/out/glb"
ok=0; bad=0; fresh=0; warned=0
while IFS=$'\t' read -r name whm tc opts; do
  [ -z "$name" ] && continue
  if [ $# -gt 0 ] && ! printf '%s\n' "$@" | grep -qx "$name"; then continue; fi
  [ -f "$whm" ] || { echo "MISSING source for $name: $whm"; bad=$((bad + 1)); continue; }
  extra=(); plain=(); jobfile=""; jobrel=""; takejob=0; borrow=0
  for o in $opts; do
    if [ $takejob = 1 ]; then
      takejob=0; jobrel=$o
      case "$o" in /*) jobfile=$o ;; *) jobfile="$REPO/pack/$o" ;; esac
      extra+=(--job "$jobfile")
    elif [ "$o" = "--job" ]; then
      takejob=1
    elif [ "$o" = "--borrow" ]; then   # --borrow <sibling model>=<clip,clip>: clips of another model in the same folder
      borrow=1
    elif [ $borrow = 1 ]; then
      borrow=0; spec="$(dirname "$whm")/${o%%=*}.whm=${o#*=}"
      [ -f "${spec%=*}" ] || { echo "MISSING model to borrow from for $name: ${spec%=*}"; bad=$((bad + 1)); }
      extra+=(--xref "$spec"); plain+=(--xref "$spec")
    elif [ "$o" = "--xref-auto" ]; then
      rel=${whm#*/art/ebps/}; spec=$(python3 "$ROOT/tools/xref_spec.py" "$SURVEY" "art/ebps/$rel" 2>/dev/null || true)
      [ -n "$spec" ] && { extra+=(--xref "$spec"); plain+=(--xref "$spec"); }
    else
      extra+=("$o"); plain+=("$o")
    fi
  done
  # a job file (name lists written by draft_art.py): its content is part of the stamp
  jobsum=""; narrow=0
  if [ -n "$jobfile" ]; then
    [ -f "$jobfile" ] || { echo "MISSING job file for $name: $jobfile (run tools/draft_art.py again)"; bad=$((bad + 1)); continue; }
    read -r jobsum narrow < <(python3 "$ROOT/tools/ua_select.py" stamp "$jobfile" 2>/dev/null)
    [ -n "$jobsum" ] || { echo "MISSING readable job file for $name: $jobfile"; bad=$((bad + 1)); continue; }
  fi
  # team colours of the races UA adds itself live in its own module folders, not with the base game's
  tcf="$TC_ROOT/$tc"
  [ -f "$tcf" ] || tcf=$(ls "$UA_SRC"/*/*/[Dd]ata/art/team_colours/"$tc" 2>/dev/null | head -1)
  [ -f "$tcf" ] || { echo "MISSING team colour for $name: $tc"; bad=$((bad + 1)); continue; }
  # one spelling of the path whichever checkout of the tools runs the build (it is part of the stamp)
  tcf=$(realpath "$tcf")
  glb="$REPO/out/glb/$name.glb"; stamp="$REPO/out/glb/$name.job"; log="$REPO/out/glb/$name.log"
  # the job as it would run now; the stamp of the last successful conversion must say the same
  # plus the converter's version, so a converter fix that changes its output makes every model stale
  jobless=$(printf '%s\t%s\t%s\t%s\tconverter:%s' "$name" "$whm" "$tcf" "${plain[*]}" "$CONVERTER_VERSION")
  if [ -n "$jobfile" ]; then
    job=$(printf '%s\t%s\t%s\t%s\tconverter:%s' "$name" "$whm" "$tcf" "${plain[*]} --job $jobrel sha1:$jobsum" "$CONVERTER_VERSION")
  else
    job=$jobless
  fi
  uptodate=0; adopt=0
  if [ "${FORCE:-0}" != 1 ] && [ -f "$glb" ] && [ "$glb" -nt "$whm" ]; then
    if [ -f "$stamp" ]; then
      # stamps written before the path was made canonical spell it through the tools checkout (<checkout>/../...)
      was=$(sed -E ':a; s#/[^/\t]+/\.\./#/#; ta' "$stamp")
      # a stamp from before converter versions were recorded was made by version 1
      case "$was" in *$'\t'converter:*) ;; *) was="$was"$'\t'"converter:1" ;; esac
      [ "$was" = "$job" ] && uptodate=1
      # converted with every clip, and the job file only asks for fewer of them: still good
      [ "${narrow:-0}" = 1 ] && [ "$was" = "$jobless" ] && uptodate=1
    elif [ "${ADOPT:-0}" = 1 ] && grep -q UA_CONVERT_OK "$log" 2>/dev/null; then
      uptodate=1; adopt=1
    fi
  fi
  # DRY=1: check every job's inputs and print what would run, convert nothing
  if [ "${DRY:-0}" = 1 ]; then
    # the events file sits beside the model under the same name in any letter case (Tau_shield_generator.whm / .WHE)
    whe=$(ls "$(dirname "$whm")" 2>/dev/null | grep -ixF "$(basename "${whm%.*}").whe" | head -1)
    [ -n "$whe" ] || echo "  note $name: no .whe beside the model (no animation events)"
    if [ $uptodate = 1 ]; then
      echo "fresh $name (up to date$([ $adopt = 1 ] && echo ', would be adopted'); FORCE=1 converts it again)"; fresh=$((fresh + 1))
    else
      echo "would $name <- ${whm##*/} | ${tcf##*/} | ${extra[*]:0:2} $([ ${#extra[@]} -gt 2 ] && echo "+$(( ${#extra[@]} - 2 )) more")"
    fi
    ok=$((ok + 1)); continue
  fi
  if [ $uptodate = 1 ]; then
    # an adopted model was converted without a job file: with one that only narrows the clips it is stamped as that
    [ $adopt = 1 ] && printf '%s\n' "$([ "${narrow:-0}" = 1 ] && echo "$jobless" || echo "$job")" > "$stamp"
    echo "fresh $name$([ $adopt = 1 ] && echo ' (adopted)')"; fresh=$((fresh + 1)); continue
  fi
  # no stamp while it runs: a conversion that dies half way is never taken for a finished one
  rm -f "$stamp"
  if "$CONVERT" "$whm" "$glb" "$tcf" "${extra[@]}" > "$log" 2>&1 && grep -q UA_CONVERT_OK "$log" && [ -f "$glb" ]; then
    printf '%s\n' "$job" > "$stamp"
    nwarn=$(grep -c '^UA_CONVERT_WARN' "$log"); warned=$((warned + (nwarn > 0 ? 1 : 0)))
    echo "ok   $name $(grep UA_CONVERT_OK "$log" | awk '{print $3" bones "$4" tris "$5" clips"}'), $nwarn warnings$([ "$nwarn" -gt 0 ] && echo " (grep UA_CONVERT_WARN out/glb/$name.log)")"; ok=$((ok + 1))
  else
    echo "FAIL $name (see out/glb/$name.log)"; bad=$((bad + 1))
  fi
done < "$REPO/pack/art.tsv"
if [ "${DRY:-0}" = 1 ]; then echo "dry run: $ok jobs ready ($fresh of them up to date), $bad with missing inputs"; exit 0; fi
echo "converted $ok ($warned with converter warnings), up to date $fresh, failed $bad"
# the same figure with other gear, out of two models converted above (sources.json "graft", tools/pack_graft.py)
if grep -q '"graft"' "$REPO/pack/sources.json"; then
  "$PY" "$ROOT/tools/pack_graft.py" "$REPO" "$@" || exit 1
  # named models take along what is made out of them
  [ $# -eq 0 ] || mapfile -t more < <("$PY" "$ROOT/tools/pack_graft.py" "$REPO" --names "$@") && [ $# -eq 0 ] || set -- "${more[@]}"
fi
# bare steel turned into gold for the models that ask for it (sources.json "gild", tools/gild.py)
if grep -q '"gild"' "$REPO/pack/sources.json"; then "$PY" "$ROOT/tools/gild.py" "$REPO" "$@"; fi
# normal, metal, occlusion and glow maps for what was converted (tools/pack_surface.py; SURFACE=0 leaves the colour only)
if [ "${SURFACE:-1}" = 1 ]; then "$PY" "$ROOT/tools/pack_surface.py" "$REPO" "$@"; fi
"$PY" "$ROOT/tools/pack_models.py" "$REPO" "$@"; rc=$?
# the shares of the army colours, for a pack that has its list (tools/pack_paint.py; PAINT=0 leaves them as they are)
if [ "${PAINT:-1}" = 1 ] && [ -f "$REPO/pack/paint.json" ]; then "$PY" "$ROOT/tools/pack_paint.py" "$REPO" "$@" || rc=1; fi
exit $rc
