#!/usr/bin/python3
"""all.py <table> <work dir> <out dir> [names ...] [fast]: the last step for a whole faction of Tripo models: wear.py for every line of <table>.json beside this file, over the finished pictures the builds left in <work dir>/<figure>/build/textures.
Start it after every build, recoat or anim run; those write the clean pictures again. It stops when the pictures on disk are not the ones in the model (built half, or already dirty), since dirt must never go on twice.
One after the other, 1 to 3 GB each, waits for 6 GB of free memory and is the first to go when memory runs out (choom), so that it takes no other job down."""
import io, json, os, struct, subprocess, sys, tempfile, time
from PIL import Image
H = os.path.dirname(os.path.abspath(__file__))


def same(tex, glb):
    d = open(glb, "rb").read(); n = struct.unpack_from("<I", d, 12)[0]; j = json.loads(d[20:20 + n]); at = 28 + n
    for im in j["images"]:
        v = j["bufferViews"][im["bufferView"]]; q = im["name"].split("_")[-1]
        if q in ("base", "orm"):
            a, b = Image.open(io.BytesIO(d[at + v.get("byteOffset", 0):][:v["byteLength"]])).convert("RGB"), Image.open(f"{tex}/{q}.png").convert("RGB")
            if a.size != b.size or a.tobytes() != b.tobytes(): return False
    return True


def main():
    a = [x for x in sys.argv[1:] if x != "fast"]; T = json.load(open(os.path.join(H, a[0] + ".json"))); W, O = (os.path.abspath(x) for x in a[1:3]); names = a[3:] or [n for n in T if n[0] != "_"]; bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        for n in names:
            w = {**T["_all"], **T[n]}; d = w.pop("from"); tex, glb = f"{W}/{w.pop('pictures', d)}/build/textures", f"{W}/{d}/{n}.glb"
            if not same(tex, glb): print(n, "SKIPPED: the pictures in", tex, "are not the ones in", glb, flush=True); bad += 1; continue
            while int(next(l for l in open("/proc/meminfo") if l.startswith("MemAvailable")).split()[1]) < 6e6: time.sleep(5)
            f = f"{tmp}/{n}.json"; json.dump({"wear": w}, open(f, "w")); r = subprocess.run(["choom", "-n", "1000", "--", "nice", "-n", "10", "/usr/bin/python3", H + "/wear.py", f, tex, glb, f"{O}/{n}", *(["fast"] if "fast" in sys.argv else [])], capture_output=True, text=True); print(r.stdout.strip() or f"{n} FAILED {r.returncode}: {r.stderr[-600:]}", flush=True); bad += r.returncode != 0
    sys.exit(bad > 0)


main()
