"""Build every model listed in data/mapping.json into out/tyrm/<model>.tyrm with just the clips it uses.

    make_models.py [model ...]
Run with the scratch unitypy-venv python (numpy + Pillow), from a directory without stray .py files.
"""
import json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_jsonc(p):
    txt = open(p).read()
    txt = re.sub(r"^\s*//.*$", "", txt, flags=re.M)
    return json.loads(txt)


def main():
    m = load_jsonc(os.path.join(ROOT, "data", "mapping.json"))
    only = set(sys.argv[1:])
    os.makedirs(os.path.join(ROOT, "out", "tyrm"), exist_ok=True)
    for name, spec in m["models"].items():
        if only and name not in only:
            continue
        clips = []
        for k in ("idle", "move", "melee", "fire", "die"):
            for c in spec.get(k, []):
                if c not in clips:
                    clips.append(c)
        src = os.path.join(ROOT, "out", "ua", spec.get("source", name) + ".glb")
        dst = os.path.join(ROOT, "out", "tyrm", spec.get("file", name + ".tyrm"))
        r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "glb2tyrm.py"), src, dst, "--clips", ",".join(clips)],
                           capture_output=True, text=True)
        warn = [l for l in r.stderr.splitlines() if "warn" in l or "skip" in l or "Error" in l]
        if r.returncode:
            print(f"{name}: FAILED\n{r.stderr[-2000:]}")
            continue
        info = json.loads(r.stdout.strip().splitlines()[-1])
        print(f"{name}: {info['joints']} joints, {info['tris']} tris, clips {len(info['clips'])}/{len(clips)}, "
              f"height {info['bounds'][1][1] - info['bounds'][0][1]:.2f}, {os.path.getsize(dst) // 1024} KB" +
              ("" if not warn else "  " + "; ".join(sorted(set(warn))[:4])))


if __name__ == "__main__":
    main()
