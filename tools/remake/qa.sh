#!/usr/bin/env bash
# The look at the end: qa.sh <race>/<model> [new.glb]  -> <repo>/out/remake/<model>/qa.jpg (upper row old, lower row new) and QA lines. See qa.py.
set -euo pipefail
here="$(cd "$(dirname "$(realpath "$0")")" && pwd)"; race="${1%/*}"; model="${1#*/}"; d="${DOW4_WS:-$HOME/workspace}/dow4-$race/out/remake/$model"
glb="$(realpath "${2:-$d/$model.glb}")"; t="$(mktemp -d)"; trap 'rm -rf "$t"' EXIT
# cpu 4 (and its twin 16) of this machine is faulty; the graphics card draws, so this does not go to another machine
taskset -c 0-3,5-15,17-23 env -i HOME="$HOME" PATH=/usr/bin:/bin XDG_RUNTIME_DIR="$XDG_RUNTIME_DIR" ${DOW4_WS:+DOW4_WS="$DOW4_WS"} \
    "${BLENDER:-$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender}" -b --factory-startup --python-exit-code 3 -P "$here/qa.py" -- "$race" "$model" "$glb" "$t" >"$t/log" 2>&1 || { tail -n 15 "$t/log"; exit 1; }
grep "^QA" "$t/log"
uv run --quiet --no-project --with pillow python - "$t" "${QA_OUT:-$d/qa.jpg}" <<'E'
import json, sys
from PIL import Image, ImageDraw
t, out = sys.argv[1:]; Z = json.load(open(t + "/_qa.json")); n = 4; w = 400
S = Image.new("RGB", (n * w, -(-len(Z) // n) * (2 * w + 30)), "#222"); d = ImageDraw.Draw(S)
for i, name in enumerate(Z):
    x, y = i % n * w, i // n * (2 * w + 30); d.text((x + 6, y + 5), name + "   (old above, new below)", fill="white", font_size=17)
    for k, key in enumerate(("old", "new")):
        S.paste(Image.open(f"{t}/_qa_{key}_{i}.png").convert("RGB"), (x, y + 30 + k * w))
S.save(out, quality=90); print("QA sheet", out, S.size)
E
