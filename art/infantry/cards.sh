#!/usr/bin/env bash
# cards.sh <pack repo> <work dir of one figure> <model>: its card and cut-out in <work dir>/cards, made by tools/pack_cards.sh in a throwaway pack, so that the real one stays as it is
set -euo pipefail; export NOSHINE=${NOSHINE-1}          # no studio highlight: it turned his loin cloth white
T=$(cd "$(dirname "$0")/../.." && pwd)/tools; repo=$(realpath "$1"); work=$(realpath "$2"); m=$3; tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/out/glb" "$tmp/out/cards"; cp -r "$repo/pack" "$tmp/pack"; cp "$work/$m.glb" "$tmp/out/glb/$m.glb"; touch "$tmp/out/cards/faction.png"
/usr/bin/python3 - "$repo" "$tmp" "$m" <<'P'
import json, sys; sys.path.insert(0, "."); repo, tmp, m = sys.argv[1:]; import os
new = json.load(open(repo + "/art/own-art.json"))["models"][m]["mapping"]; d = json.load(open(tmp + "/pack/mapping.json")); d["models"] = {m: dict(new, source=m)}; json.dump(d, open(tmp + "/pack/mapping.json", "w"))
P
TINT=$(/usr/bin/python3 -c "from PIL import Image; import sys; print(','.join(map(str, Image.open(sys.argv[1]).convert('RGB').getpixel((0, 0)))))" "$(realpath ~/workspace/"$(basename "$repo")"/out/cards/"$m".png)") "$T/pack_cards.sh" "$tmp" "$m"
mkdir -p "$work/cards/cut"; cp "$tmp/out/cards/$m.png" "$work/cards/"; cp "$tmp/out/cards/cut/$m.png" "$work/cards/cut/"; echo "cards: $work/cards"
