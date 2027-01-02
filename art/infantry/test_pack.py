#!/usr/bin/env python3
"""test_pack.py <pack repo> <copy> [model=donor key prefix,... ...]: a copy of a pack with the figures of our own switched on (tools/own_art.py), for films and tests.

model=prefix: that model's OLD figure stays too, as <model>_old, on the donor models named so: two squads that fight alike, old and new, in one match.
    test_pack.py ../dow4-chaos ~/.cache/dow4-build/own-art/dow4-csm chaos_marine=spm_intercessor_stalkerbolt

ONLY="<model> ..." (environment): only these are switched on; without it all of the list, and all have to be finished.
LONG=<donor unit>,... (environment): these squads have five times the health and do 0.4 of the damage, so that a fight lasts long enough for a film."""
import json, os, re, shutil, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); repo, copy = (os.path.realpath(os.path.expanduser(x)) for x in sys.argv[1:3]); keep = [x.split("=") for x in sys.argv[3:]]
if os.path.exists(copy):
    assert os.path.exists(os.path.join(copy, ".test-pack")), f"{copy} is not a copy made by this tool"; shutil.rmtree(copy)
for d in ("pack", "art"): shutil.copytree(os.path.join(repo, d), os.path.join(copy, d))
open(os.path.join(copy, ".test-pack"), "w").close(); main = os.path.join(repo, "out")
for d in ("models", "cards", "audio"): shutil.copytree(os.path.join(main, d), os.path.join(copy, "out", d), copy_function=lambda a, b: os.symlink(os.path.realpath(a), b))
shutil.copytree(os.path.join(main, "own"), os.path.join(copy, "out", "own"))
load = lambda: json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(copy, "pack", "mapping.json"), encoding="utf-8").read(), flags=re.M)); old = load()["models"]
subprocess.run([sys.executable, os.path.join(H, "..", "..", "tools", "own_art.py"), copy, "on", *os.environ.get("ONLY", "").split()], check=True)
if keep:
    d = load()
    for m, key in keep:
        d["models"][m + "_old"] = dict(old[m]); d["models"][m + "_old"].pop("file", None)
        for ext in (".tyrm", ".paint"):
            if os.path.exists(os.path.join(main, "models", m + ext)): os.symlink(os.path.realpath(os.path.join(main, "models", m + ext)), os.path.join(copy, "out", "models", m + "_old" + ext))
        for key in key.split(","):
            for pre in ("", "mod_"): d["units"][pre + key + "*"] = m + "_old"
            d["units"][key.replace("spm_", d["_id"] + "_", 1) + "*" if "_id" in d else json.load(open(os.path.join(copy, "pack", "pack.json")))["id"] + key[3:] + "*"] = m + "_old"
    json.dump(d, open(os.path.join(copy, "pack", "mapping.json"), "w"), indent=1)
if os.environ.get("LONG"):
    p = os.path.join(copy, "pack", "units.json"); t = open(p, encoding="utf-8").read(); assert t.count('"stats": {') == 1
    open(p, "w", encoding="utf-8").write(t.replace('"stats": {', '"stats": {' + "".join('\n    "%s": { "hp": 5, "damage": 0.4 },' % u for u in os.environ["LONG"].split(","))))
print(copy)
