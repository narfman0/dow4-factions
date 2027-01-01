#!/usr/bin/python3
"""lift.py <in.glb> <out.glb> <gamma>      lifts the dark tones of a finished model's colour picture, hue kept: 1 = as it is, .8 = 37 of 255 becomes 54, 14 becomes 25

For a paint that is right in Blender and too black in the game's light. Only the colour picture changes; layout, normal map, gloss and glow stay.
The value used stands in the file (asset.extras.lifted), so nobody lifts twice."""
import io, os, sys
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
from surface_glb import Glb  # noqa: E402

LUM = np.array([.2126, .7152, .0722], np.float32)


def lift(src, dst, gamma):
    g = Glb(src); j = g.j
    if "lifted" in (j["asset"].get("extras") or {}):
        raise ValueError("lifted already: " + str(j["asset"]["extras"]["lifted"]))
    done = set()
    for m in j["materials"]:
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture")
        if t is None or j["textures"][t["index"]]["source"] in done:
            continue
        i = j["textures"][t["index"]]["source"]; done.add(i)
        a = np.asarray(Image.open(io.BytesIO(bytes(g.view(j["images"][i]["bufferView"])))).convert("RGB"), np.float32) / 255
        L = np.maximum(a @ LUM, 1 / 255)
        f = io.BytesIO()
        Image.fromarray((np.clip(a * (L ** (gamma - 1))[..., None], 0, 1) * 255).round().astype(np.uint8)).save(f, "PNG", compress_level=6)
        j["images"][i].update(bufferView=g.add_view(f.getvalue()), mimeType="image/png")
    j["asset"].setdefault("extras", {})["lifted"] = gamma
    g.save(dst)


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    lift(sys.argv[1], sys.argv[2], float(sys.argv[3]))
