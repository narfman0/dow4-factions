#!/usr/bin/env bash
# Build a pack's unit pictures from the models YOU converted (tools/pack_convert.sh). Run this yourself; the results
# stay under <pack repo>/out/ (git-ignored) and are never part of a repository or release.
#
#   tools/pack_cards.sh <pack repo> [model ...]
#
# Renders <repo>/out/glb/<model>.glb for every model in pack/mapping.json to out/portraits/<model>.png (Blender,
# transparent), then crops each onto a gradient as out/cards/<model>.png, the picture the plugin shows for the
# units mapped to that model. The lobby's faction icon is out/cards/faction.png: supply that picture yourself, or
# keep the one tools/pack_icon.py makes here from the first commander's picture (it never replaces an existing one).
# A model that is no longer in pack/sources.json gets no portrait and no card (its old files stay where they are).
# env: BLENDER  (default: ~/.cache/campaign-shots/blender-5.3.1-linux-x64/blender)
#      PY       python with Pillow (default: python3)
#      TINT     background colour r,g,b (default 70,28,64)
#      SIZE     render size in pixels (default 512)
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
REPO=$(realpath "$1"); shift
BLENDER=${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}
# numpy and Pillow: the system python when it has them (a scratch venv can be pruned mid-build), else the scratch
# venv, else whatever python3 is on PATH
VENV_PY=${DOW4_SCRATCH:-$HOME/.hermes/cache/scratch}/unitypy-venv/bin/python
if [ -z "${PY:-}" ]; then
  if /usr/bin/python3 -c "import numpy, PIL" 2>/dev/null; then PY=/usr/bin/python3
  elif [ -x "$VENV_PY" ]; then PY=$VENV_PY
  else PY=python3; fi
fi
mkdir -p "$REPO/out/portraits" "$REPO/out/cards"
"$BLENDER" -b --python "$ROOT/tools/render_portraits.py" -- "$REPO/out/portraits" "${SIZE:-512}" "$REPO" "$@" 2>&1 \
  | grep -E "^(PORTRAIT|NO MODEL)" || true
"$PY" "$ROOT/tools/make_cards.py" "$REPO" ${TINT:+"$TINT"} | wc -l | sed 's/$/ cards written/'
"$PY" "$ROOT/tools/pack_icon.py" "$REPO" || echo "no faction icon made (the lobby shows the donor's)"
