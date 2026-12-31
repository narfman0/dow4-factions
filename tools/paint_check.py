#!/usr/bin/env python3
"""The plugin's recolouring (plugin/Recolour.cs) against tools/pack_paint.py's own, on built models, without the game.

    paint_check.py <pack repo> [model ...]      (default: three models)

Per model and scheme: the mean and the worst 1 % difference (of 255), and that points without army colour did not change.
Exit 1 when a model is off. Pictures go to <pack repo>/out/paint/check_<model>.jpg: now, then every scheme by the plugin.
"""
import gzip
import io
import json
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from pack_models import load_jsonc  # noqa: E402
from pack_paint import recolour  # noqa: E402

NET = os.path.join(os.environ.get("DOW4_SCRATCH", os.path.expanduser("~/.hermes/cache/scratch")), "dotnet9")


def tyrm_picture(path):
    b = gzip.open(path).read()
    o = 8
    n = struct.unpack_from("<I", b, o)[0]
    o += 4
    for _ in range(n):
        o += 2 + struct.unpack_from("<H", b, o)[0] + 44
    o += 4
    o += 2 + struct.unpack_from("<H", b, o)[0]
    return b[o + 4:o + 4 + struct.unpack_from("<I", b, o)[0]]


def look(b):
    return np.asarray(Image.open(io.BytesIO(b)).convert("RGB"), np.float32) / 255


def main():
    repo = os.path.abspath(sys.argv[1])
    made = {s.get("file", n + ".tyrm")[:-5]: s.get("paintedIn") for n, s in load_jsonc(f"{repo}/pack/mapping.json")["models"].items()}
    names = sys.argv[2:] or sorted(f[:-6] for f in os.listdir(f"{repo}/out/models") if f.endswith(".paint"))[:3]
    table = json.load(open(f"{repo}/pack/schemes.json", encoding="utf-8"))
    env = dict(os.environ, DOTNET_ROOT=NET, PATH=NET + ":" + os.environ["PATH"], DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_NOLOGO="1")
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        r = subprocess.run(["dotnet", "build", os.path.join(HERE, "paint_check"), "-c", "Release", "-o", t + "/bin", "-v", "q", "-p:BaseIntermediateOutputPath=" + t + "/obj/"],
                           env=env, capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stdout[-1500:])
        for m in names:
            p, s = tyrm_picture(f"{repo}/out/models/{m}.tyrm"), gzip.open(f"{repo}/out/models/{m}.paint").read()[8:]
            open(t + "/p", "wb").write(p)
            open(t + "/s", "wb").write(s)
            F, k = look(p), look(s)
            row, own = [F], made.get(m) or [x for q in ("primary", "secondary", "trim") for x in table[0][q]]
            for i in range(1, len(table)):
                d = [(b - a) / 255 for a, b in zip(own, [x for q in ("primary", "secondary", "trim") for x in table[i][q]])]
                r = subprocess.run([t + "/bin/paint_check", t + "/p", t + "/s", t + "/o"] + [repr(x) for x in d], env=env, capture_output=True, text=True)
                if r.returncode:
                    sys.exit(m + ": " + r.stderr[-800:])
                got, want = look(open(t + "/o", "rb").read()), recolour(F, k, table, i, np.array(own, np.float32).reshape(3, 3) / 255)
                e = np.abs(got - want).max(-1) * 255
                still = np.abs(got - F).max(-1)[k.max(-1) == 0]
                mean, worst, moved = float(e.mean()), float(np.percentile(e, 99)), float((still * 255 > 24).mean()) if still.size else 0.0
                ok = mean < 4 and worst < 32 and moved < .02  # two rounds of DXT1 give about 2 and 15
                bad += not ok
                row.append(got)
                print(f"{'ok ' if ok else 'BAD'} {m} {table[i]['name']}: mean {mean:.2f}, 1% above {worst:.0f}, unpainted points moved {moved * 100:.2f}%, {r.stdout.strip()}")
            im = [np.asarray(Image.fromarray((x * 255).astype(np.uint8)).resize((512, 512), Image.BOX)) for x in row]
            Image.fromarray(np.concatenate(im, 1)).save(f"{repo}/out/paint/check_{m}.jpg", quality=90)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
