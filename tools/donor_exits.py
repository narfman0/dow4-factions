#!/usr/bin/env python3
"""donor_exits.py [id part ...]      where the game's own buildings let their units out: "TransitPath" and "ExitPosition" of every bdg_*, metres, front = -Y

Read from the game's data (a copy of Addressables/Base, indexed by dow4-assets/tools/index_bundles.py); needs UnityPy: ~/.cache/unitypy-venv/bin/python.
A pack's building needs its way out on this line (docs/building-doors.md). X has the opposite sign in Blender."""
import glob, json, os, sys
import UnityPy
A = os.path.expanduser(os.environ.get("DOW4_ASSETS", "~/workspace/dow4-assets")) + "/"
stem, rows = (lambda p: p.rsplit("/", 1)[-1].rsplit(".", 1)[0]), {}


def walk(x, hit):
    if isinstance(x, dict):
        for k, v in x.items():
            if k in ("ExitPosition", "TransitPath"):
                hit[k] = v
            else:
                walk(v, hit)
    elif isinstance(x, list):
        for v in x:
            walk(v, hit)


for line in open(A + "index.jsonl"):
    d = json.loads(line)
    if d["size"] > 50e6 or not any(stem(c).startswith("bdg_") and c.endswith(".asset") for c in d["containers"]):
        continue
    for name, o in UnityPy.load(glob.glob(A + "src/**/" + d["bundle"], recursive=True)[0]).container.items():
        b = stem(name)
        if b.startswith("bdg_") and name.endswith(".asset") and (not sys.argv[1:] or any(w in b for w in sys.argv[1:])):
            hit = {}
            try:
                walk(o.read_typetree(), hit)
            except Exception as e:
                print(b, "not read:", str(e)[:80], file=sys.stderr); continue
            if hit.get("TransitPath"):
                rows[b] = hit
P = lambda p: f"({p['X']:.2f}, {p['Y']:.2f})"
for b, h in sorted(rows.items()):
    print(f"{b:34} route {' -> '.join(map(P, h['TransitPath'])):46} exit {P(h['ExitPosition']) if 'ExitPosition' in h else '-'}")
