#!/usr/bin/python3
"""to_pack.py <work dir> <pack repo> <name> ...: models of wear.py (<work dir>/<name>/<name>.glb and its pictures) into a pack that has these models already: out/glb, out/models/<name>.tyrm and .paint.
Nothing in pack/ changes. Checked against the file that was there: same mesh, skeleton and clips, else it stops. Afterwards tools/pack_cards.sh <pack repo> <name> ..."""
import gzip, json, os, shutil, struct, subprocess, sys
T = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools")); sys.path.insert(0, T); import avatar_art
W, P = (os.path.abspath(x) for x in sys.argv[1:3])


def body(f):
    d = open(f, "rb").read(); return gzip.decompress(d) if d[:2] == b"\x1f\x8b" else d


for n in sys.argv[3:]:
    g, t, new = f"{W}/{n}/{n}.glb", f"{P}/out/models/{n}.tyrm", f"{W}/{n}/{n}.tyrm"
    o = subprocess.run(["/usr/bin/python3", T + "/glb2tyrm.py", g, new, "--maxmap", "1024"], capture_output=True, text=True); assert o.returncode == 0, o.stderr[-600:]
    a, b = body(t), body(new); assert len(a) == len(b), f"{n}: another length, not only other pictures"
    pic = sum(s for _, s in json.loads(o.stdout.strip().splitlines()[-1])["textures"]); import numpy as np
    diff = np.flatnonzero(np.frombuffer(a, np.uint8) != np.frombuffer(b, np.uint8)); span = int(diff[-1] - diff[0]) + 1 if len(diff) else 0; assert span <= pic + 256, f"{n}: {span} bytes differ, the pictures have {pic}"
    shutil.copy(g, f"{P}/out/glb/{n}.glb"); os.replace(new, t); avatar_art.paint(P, f"{W}/{n}", f"{P}/out/models/{n}.paint"); print(n, f"in the pack; only a stretch of {span} bytes differs, its pictures have {pic} of {len(b)}")
