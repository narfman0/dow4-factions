#!/usr/bin/python3
"""to_pack.py <work dir> <pack repo> [name ...]: the finished vehicles into a pack: out/glb, out/models/<name>.tyrm and .paint, and their lines in pack/mapping.json (clips by name, height = the model's own box, 1 unit = 1 metre).
Afterwards: MUZZLE_ROOT=... tools/muzzles.py --write <pack>/<name>, tools/pack_cards.sh <pack repo> <name>."""
import glob, json, os, re, shutil, subprocess, sys
T = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools")); sys.path.insert(0, T); import avatar_art
W, P = (os.path.abspath(x) for x in sys.argv[1:3]); here = os.path.dirname(os.path.abspath(__file__)); f = P + "/pack/mapping.json"; s = open(f).read()
for n in sys.argv[3:] or sorted(os.path.basename(x)[:-4] for x in glob.glob(W + "/*.glb")):
    J = json.load(open(next(iter(glob.glob(f"{here}/*/{n}.json"))))); [os.makedirs(f"{P}/out/{d}", exist_ok=True) for d in ("glb", "models")]; shutil.copy(f"{W}/{n}.glb", f"{P}/out/glb/{n}.glb")
    o = subprocess.run(["/usr/bin/python3", T + "/glb2tyrm.py", f"{W}/{n}.glb", f"{P}/out/models/{n}.tyrm", "--maxmap", "1024"], capture_output=True, text=True); print((o.stdout.strip().splitlines() or [o.stderr[-600:]])[-1][:300])
    avatar_art.paint(P, f"{W}/textures/{n}", f"{P}/out/models/{n}.paint")
    import struct; d = open(f"{W}/{n}.glb", "rb").read(); g = json.loads(d[20:20 + struct.unpack("<I", d[12:16])[0]]); C = sorted(a["name"] for a in g["animations"]); box = [g["accessors"][p["attributes"]["POSITION"]] for m in g["meshes"] for p in m["primitives"]]; pick = lambda *k: [c for c in C if c.startswith(k)]
    L = {"idle": pick("idle"), "move": pick("move", "walk"), "moveSpeed": J["motion"]["speed"], "fire": pick("fire"), "melee": pick("melee"), "die": pick("die"), "height": round(max(b["max"][1] for b in box), 2), **J.get("mapping", {}), "_note": f"own model: dow4-factions art/vehicles, gsc/{n}.json. Its file is in metres, height = its whole box"}
    old = re.search(r'^    "%s": \{.*?\}(?=,?\n(?:    "|  \}))' % re.escape(n), s, re.M | re.S); body = ",\n".join(f"      {json.dumps(k)}: {json.dumps(v)}" for k, v in L.items()); s = s[:old.start()] + f'    "{n}": {{\n{body}\n    }}' + s[old.end():]; json.loads(s)
open(f, "w").write(s)
