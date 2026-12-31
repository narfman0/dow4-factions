#!/usr/bin/env python3
"""Make better-looking local stand-ins for a pack's models from your own copy of Warhammer 40,000: Space Marine 2.

    pack_sm2.py <pack repo> <Space Marine 2 folder> [model ...] [--out DIR] [--table FILE]
                [--maxtex 2048] [--maxmap 1024] [--detail 1400] [--dry] [--drop-glb]

tools/better_models.py does all of this for a player. Without model names it makes every model tools/sm2.json lists for
the pack. Results go to <repo>/out/override/models, see tools/pack_override.py.

Nothing of Space Marine 2 is in this repository. Its licence does not allow taking its contents out, so running this is
your decision. Do not pass the results on.
Needs: the game's Mod Tools (Steam app 3856330; their folder in SM2_TOOLS when it is not the usual one), the .NET 8 SDK,
pip install numpy Pillow texture2ddecoder
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sm2  # noqa: E402
import sm2_swarm  # noqa: E402

FIELDS = ("lift", "yaw", "moveSpeed")
KINDS = ("idle", "move", "melee", "fire", "die")


def read(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M))


def make(repo, name, t, paks, a, tmp):
    """-> one line for the log; SystemExit says what is wrong"""
    clips = list(dict.fromkeys(c for k in KINDS for c in t.get(k, [])))
    mod = sm2.Model.once(t["tpl"], paks)
    glb = os.path.join(repo, "out", "sm2", name + ".glb")
    if "swarm" in t:
        missing = [c for c in clips if c not in t["swarm"]["clips"]]
        if missing:
            sys.exit(f"no swarm clip {', '.join(missing)}")
        if a.dry:
            return f"{name} <- {len(t['swarm']['copies'])} x {t['tpl']}, {len(clips)} clips"
        return finish(repo, name, t, glb, sm2_swarm.export(mod, paks, glb, t, a.maxtex, a.maxmap), {}, a)
    show, hide = t.get("show", []), t.get("hide", [])
    lod = t["lod"] if "lod" in t else mod.nearest(t["tris"], show, hide)
    mod.pick(lod, show, hide)
    missing = [c for c in clips if c + ".sani" not in paks.base]
    if missing:
        sys.exit(f"no clip {', '.join(missing)} in the game's files")
    if a.dry:
        return f"{name} <- {t['tpl']} level {lod}, {len(clips)} clips"
    got = sm2.load_clips(clips, paks, tmp)
    if len(got) != len(clips):
        sys.exit(f"could not read {', '.join(c for c in clips if c not in got)}")
    rest = mod.rest()
    for c in got.values():                               # the game hides a held thing by dropping its bone 500 m: keep it in the hand
        for i, n in enumerate(c["names"]):
            if n in rest and n != "CENTRE" and abs(c["pos"][:, i] - rest[n][0]).max() > 100:
                c["pos"][:, i], c["rot"][:, i] = rest[n][0], rest[n][1]
    for source, names in t.get("borrow", {}).items():
        own = sm2.Model.once(source, paks).rest()
        for c in names:
            got[c] = sm2.borrow(got[c], own, mod.rest())
    arms = []
    up = {mod.g["nodes"][c].get("name"): n.get("name") for n in mod.g["nodes"] for c in n.get("children", [])}
    for c in t.get("die", []):
        for bone in t.get("weapons", {}):
            sm2.gripped(got[c], got[(t.get("fire") or t["idle"])[0]], bone, rest, up, "HANDL" if "_L" in bone else "HANDR")
    for bone, w in t.get("weapons", {}).items():
        gun = sm2.Model.once(w["tpl"], paks)
        arms.append((bone, gun, gun.pick(gun.nearest(w["tris"], w.get("show", []), w.get("hide", [])), w.get("show", []), w.get("hide", []))))
    info = sm2.export(mod, paks, glb, lod, show, hide, got, False, a.maxtex, a.maxmap, arms, t.get("tint"), t.get("bones", 120), t.get("swap", ()), a.detail)
    return finish(repo, name, t, glb, info, got, a)


def finish(repo, name, t, glb, info, got, a):
    """GLB -> the plugin's own format, with the settings of the table"""
    if info["missing"]:
        sys.exit(f"no pictures for {', '.join(info['missing'])}")
    cmd = [sys.executable, os.path.join(HERE, "pack_override.py"), repo, name, glb, "--maxtex", str(a.maxtex),
           "--maxmap", str(a.maxmap), "--height", f"{info['height'] * t['scale']:.3f}"]
    if a.out:
        cmd += ["--out", a.out]
    pace = [sm2.speed(got[c]) * t["scale"] for c in t.get("move", []) if c in got]
    for k in FIELDS:
        if k in t:
            cmd += ["--" + k, str(t[k])]
        elif k == "moveSpeed" and pace and min(pace) > 0.5:      # a clip on the spot says nothing about its speed
            cmd += ["--moveSpeed", f"{sum(pace) / len(pace):.2f}"]
    for k in KINDS:
        cmd += [f"--{k}={','.join(t.get(k, []))}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if a.drop_glb:
        os.remove(glb)
    if r.returncode:
        sys.exit((r.stderr or r.stdout).strip()[-600:])
    # the guns that follow the target (plugin/Combat.cs); [] = the pack model's joints do not apply here
    js = os.path.join(a.out or os.path.join(repo, "out", "override", "models"), name + ".json")
    spec = read(js)
    spec["aim"] = t.get("aim", [])
    for k in ("leftHanded", "rightHanded"):   # the hand that holds the blade (tools/hand_check.py)
        if k in t:
            spec[k] = t[k]
    with open(js, "w", encoding="utf-8") as f:
        json.dump(spec, f, indent=1)
    return r.stdout.strip().splitlines()[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("game")
    ap.add_argument("models", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--table", default=os.path.join(HERE, "sm2.json"))
    ap.add_argument("--maxtex", type=int, default=2048)
    ap.add_argument("--maxmap", type=int, default=1024)
    ap.add_argument("--detail", type=int, default=1400, help="pixels over the height of a model that are enough (0 = as large as --maxtex)")
    ap.add_argument("--drop-glb", action="store_true", help="do not keep the GLBs in <repo>/out/sm2")
    ap.add_argument("--dry", action="store_true", help="check names against the game's files, write nothing")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read(os.path.join(repo, "pack", "pack.json"))["id"]
    table = read(a.table).get(pack)
    if not isinstance(table, dict):
        sys.exit(f"{os.path.basename(a.table)} has nothing for pack '{pack}'")
    want = a.models or list(table["models"])
    unknown = [m for m in want if m not in table["models"]]
    if unknown:
        sys.exit(f"not in {os.path.basename(a.table)}: {', '.join(unknown)}; it has: {', '.join(table['models'])}")
    paks, bad = sm2.Paks(os.path.expanduser(a.game)), []
    for name in want:
        with tempfile.TemporaryDirectory(prefix="sm2_") as tmp:
            try:
                print("ok   " + make(repo, name, table["models"][name], paks, a, tmp), flush=True)
            except SystemExit as e:
                print(f"FAIL {name}: {e}", flush=True)
                bad.append(name)
    if bad:
        sys.exit(f"{len(bad)} of {len(want)} failed: {', '.join(bad)}")


if __name__ == "__main__":
    main()
