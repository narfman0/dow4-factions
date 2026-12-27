#!/usr/bin/env bash
# Before/after picture from the asset viewer's compare page: shots.sh <race> <model> [view,view...]
#   -> <repo>/out/remake/<model>/compare.jpg      views: game front left back close top (default game,close,front,back)
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"
curl -fs -o /dev/null http://127.0.0.1:8799/viewer/compare.html || {
    systemd-run --user --quiet --unit=dow4-remake-viewer --collect /usr/bin/python3 "$here/serve.py" 8799; sleep 1; }
exec 8>"$HOME/.cache/dow4-remake/shot$((RANDOM % 3))"; flock 8
exec taskset -c 0-3,5-15,17-23 timeout 240 uv run --quiet --no-project --with playwright --with pillow python "$here/shots.py" "$@"
