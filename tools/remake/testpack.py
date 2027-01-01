#!/usr/bin/python3
"""testpack.py <pack repo> <own art folder of the race> <test copy> [model=height ...] [--old] [--cards] [--only a,b]

A copy of a pack in which finished own models are switched on, for matches and films. The pack itself is not touched.
  <own art>/<model>/<model>.glb, .blend, report.json (tools/remake/mini/build.sh) for every model that has them
  recipes/<race>/mapping.json    the lines the pack's mapping.json gets with them; paint.json beside it: which part takes which army colour
  model=height                   other heights in metres, as in mapping.json
  --old                          the pack's present model of each too, as unit unit_<id>_old<model without _> with the same rules, for pictures old beside new
Then the usual tools: pack_models.py (runtime file, old model's scale), pack_paint.py (army colours). --cards: their unit pictures too, give the pack's
background as TINT (Chaos Space Marines 70,28,64)."""
import json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.realpath(__file__)); TOOLS = os.path.dirname(HERE)
args = [a for a in sys.argv[1:] if not a.startswith("--") and "=" not in a]
if len(args) < 3: sys.exit(__doc__)
repo, art, dst = (os.path.abspath(os.path.expanduser(a)) for a in args[:3])
heights = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a and not a.startswith("--"))}
race = os.path.basename(art); names = []
for n in sorted(os.listdir(art)):
    try: rep = json.load(open(f"{art}/{n}/report.json"))
    except (OSError, ValueError): continue
    if rep.get("final") and not rep.get("failed") and all(os.path.exists(f"{art}/{n}/{n}{e}") for e in (".glb", ".blend")): names.append(n)
    else: print(n, "left out: not a final build, or a gate failed")
if "--only" in sys.argv: names = [n for n in names if n in sys.argv[sys.argv.index("--only") + 1].split(",")]
shutil.rmtree(dst, ignore_errors=True); os.makedirs(dst + "/out")
shutil.copytree(repo + "/pack", dst + "/pack")
for k in ("models", "cards", "audio", "hud", "glb", "surface", "paint", "portraits", "remake"):      # copies that share their blocks with the pack's files
    if os.path.isdir(f"{repo}/out/{k}"): subprocess.run(["cp", "-a", "--reflink=auto", f"{repo}/out/{k}", f"{dst}/out/{k}"], check=True)
load = lambda p: json.loads(re.sub(r"^\s*//.*$", "", open(p, encoding="utf-8").read(), flags=re.M))
pid = load(dst + "/pack/pack.json")["id"]; m, u = load(dst + "/pack/mapping.json"), load(dst + "/pack/units.json")
lines = f"{HERE}/recipes/{race}/mapping.json"
new = load(lines) if os.path.exists(lines) else {}; donors = new.get("donors", {})
for k, v in new.get("models", {}).items():
    if k in names: m["models"][k].update(v)
colours = f"{HERE}/recipes/{race}/paint.json"
if os.path.exists(colours):
    c = load(dst + "/pack/paint.json"); c.setdefault("only", {}).update({k: v for k, v in load(colours).items() if k in names})
    json.dump(c, open(dst + "/pack/paint.json", "w"), indent=1)
for k, v in heights.items(): m["models"][k]["height"] = v
if "--old" in sys.argv:
    src = load(repo + "/pack/mapping.json")["models"]
    for n in names:
        f, short = m["models"][n].get("file", n + ".tyrm"), "old" + n.replace("_", "")
        for e in (".tyrm", ".paint"):
            if os.path.exists(f"{dst}/out/models/{f[:-5]}{e}"): shutil.copy2(f"{dst}/out/models/{f[:-5]}{e}", f"{dst}/out/models/{n}_old{e}")
        m["models"][n + "_old"] = dict(src[n], file=n + "_old.tyrm", height=m["models"][n]["height"])
        m["units"] = {f"{pid}_{short}": n + "_old", f"{pid}_{short}*": n + "_old", **m["units"]}
        if n not in donors: sys.exit(f"{lines}: no \"donors\" entry for {n}, needed for --old")
        u["extra"][f"unit_{pid}_{short}"] = {"donor": donors[n], "card": n}
json.dump(m, open(dst + "/pack/mapping.json", "w"), indent=1); json.dump(u, open(dst + "/pack/units.json", "w"), indent=1)
for n in names:
    d = f"{dst}/out/remake/{n}"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for f in (n + ".glb", n + ".blend", "report.json"): subprocess.run(["cp", "-a", "--reflink=auto", f"{art}/{n}/{f}", d], check=True)
with open(dst + "/out/remake/accepted.txt", "a") as f: f.write("# switched on in this test copy only\n" + "".join(n + "\n" for n in names))
env = dict(os.environ, JOBS=os.environ.get("JOBS", "1"))
for cmd in ([sys.executable, TOOLS + "/pack_models.py", dst, *names], [sys.executable, TOOLS + "/pack_paint.py", dst, *names]): subprocess.run(cmd, check=True, env=env)
if "--cards" in sys.argv:                                       # pack_cards.sh writes every card of the pack again: the others go back to what they were
    subprocess.run([TOOLS + "/pack_cards.sh", dst, *names], check=True, env=env)
    for d in ("cards", "cards/cut", "cards/lobby"):
        for f in os.listdir(f"{repo}/out/{d}") if os.path.isdir(f"{repo}/out/{d}") else []:
            if f.endswith(".png") and f[:-4] not in names: shutil.copy2(f"{repo}/out/{d}/{f}", f"{dst}/out/{d}/{f}")
print("test copy", dst, "with", ", ".join(names))
