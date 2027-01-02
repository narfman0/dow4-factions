#!/usr/bin/env bash
# spikes/real-model/build.sh <out dir>: the trial's content folder (<out dir>/RealModel) from the local models; nothing of it may be published
exec ~/.cache/unitypy-venv/bin/python "$(dirname "$0")/build.py" "${NEAR:-$HOME/workspace/dow4-own-art/tyranids/hormagaunt/final/hormagaunt~near.tyrm}" "${FAR:-$HOME/workspace/dow4-tyranids/out/override/models/hormagaunt.tyrm}" "$1"
