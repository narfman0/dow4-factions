"""Several buildings through addstages.py and stages.py in ONE Blender, one after the other: on a full machine every start waits for a slot of its own.

    blender_away.py -b --python-use-system-env --python tools/remake/addstages_batch.py -- <recipe.py>:<stages.py>[:heading[:sheet]] ...      (addstages_batch.sh)

sheet = build, work, all or no. Q as in addstages.py. A building that fails is named at the end and does not stop the others."""
import os
import runpy
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
jobs, bad = sys.argv[sys.argv.index("--") + 1:], []
keep, path = set(sys.modules), list(sys.path)


def run(script, *args):
    for n in [n for n in sys.modules if n not in keep and os.path.dirname(getattr(sys.modules[n], "__file__", None) or "").find("remake") >= 0 or n == "addstages"]:
        del sys.modules[n]
    sys.path[:] = [HERE, os.path.dirname(args[0]), os.path.dirname(args[1])] + path
    sys.argv[sys.argv.index("--") + 1:] = args
    main = sys.modules["__main__"]
    try:
        runpy.run_path(os.path.join(HERE, script), run_name="__main__")
    except SystemExit as e:
        if e.code not in (None, 0):
            raise RuntimeError(f"{script} ended with {e.code}")
    finally:
        sys.modules["__main__"] = main


for j in jobs:
    rec, cfg, head, sheet = (j.split(":") + ["25", "all"])[:4] if j.count(":") < 3 else j.split(":")
    name, t = os.path.basename(rec)[:-3], time.time()
    print("JOB", name, flush=True)
    try:
        run("addstages.py", rec, cfg)
        out = os.path.join(os.path.dirname(rec), name)
        if sheet != "no":
            run("stages.py", f"{out}/{name}.glb", f"{out}/stages", head, sheet)
    except Exception:
        traceback.print_exc()
        bad.append(name)
    print("JOB DONE", name, f"{time.time() - t:.0f} s", flush=True)
print("BATCH", len(jobs) - len(bad), "made; failed:", bad or "none", flush=True)
