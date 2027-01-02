#!/usr/bin/env python3
"""The switch for figures of our own that replace borrowed ones, a whole faction at a time (docs/own-art-plan.md).

    own_art.py <pack repo> status                 which figures wait, which are finished, on or off
    own_art.py <pack repo> take <work dir> [model ...]   puts finished figures into <repo>/out/own/<model>/ (model, army colours, cards); the pack does not change
    own_art.py <pack repo> on [model ...]         changes over: the lines in pack/mapping.json and the files in out/models and out/cards
    own_art.py <pack repo> off                    the old pack again, byte for byte

The list is <repo>/art/own-art.json, in git: {"on": false, "models": {model: {"mapping": {the lines for pack/mapping.json}}}}. No pack file reads it: while it is off,
nothing in pack/ and nothing in a zip is different. A model the pack does not have yet (another man of a squad, "oneEach" in docs/pack-authoring.md) is added as a new entry and
taken out again ("added" in the list while it is on). "on" keeps the old lines in the list ("was") and the old files in out/own/.before/, so that "off" puts exactly those back.
tools/pack_models.py and tools/pack_paint.py leave a figure alone that is switched on. Tests and films: a copy or a worktree of the pack with the switch on, never the live one.
<work dir> holds a folder per model as art/infantry makes it: <model>/<model>.glb and <model>/build/textures/zone.png. Needs a python with numpy and Pillow.
"""
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ("models/{}.tyrm", "models/{}.paint", "cards/{}.png", "cards/cut/{}.png")


def listed(repo):
    path = os.path.join(repo, "art", "own-art.json")
    try:
        return json.load(open(path, encoding="utf-8"))
    except FileNotFoundError:
        return {"on": False, "models": {}}


def switched_on(repo):
    """Names of the figures of ours that stand in the pack at the moment."""
    d = listed(repo)
    return {*d.get("was", {}), *d.get("added", {})} if d.get("on") else set()


def save(repo, d):
    with open(os.path.join(repo, "art", "own-art.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(d, indent=1, ensure_ascii=False) + "\n")


def entry(text, model):
    """(start, end) of a model's lines in the text of mapping.json: from the brace after its name to the one that closes it; None when there is no such model"""
    at = re.search(r'"models"\s*:\s*\{', text).end()
    m = re.compile(r'"%s"\s*:\s*(?=\{)' % re.escape(model)).search(text, at)
    if not m:
        return None
    return m.end(), m.end() + json.JSONDecoder().raw_decode(text[m.end():])[1]


def rewrite(repo, lines, added=()):
    """puts these lines in; returns what stood there before, and the new entries it had to add. added: entries to take out again"""
    path = os.path.join(repo, "pack", "mapping.json")
    with open(path, encoding="utf-8", newline="") as f:
        text = f.read()
    was, fresh = {}, {}
    for piece in added:
        if text.count(piece) != 1:
            sys.exit("pack/mapping.json: an entry that the switch added has been changed by hand, nothing done: " + piece[:60])
        text = text.replace(piece, "")
    for model, new in lines.items():
        found = entry(text, model)
        if not found:
            at = re.search(r'"models"\s*:\s*\{', text).end()
            fresh[model] = f'\n    "{model}": {new},'
            text = text[:at] + fresh[model] + text[at:]
            continue
        a, b = found
        was[model] = text[a:b]
        text = text[:a] + new + text[b:]
    json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    return was, fresh


def ready(repo, model):
    return os.path.exists(os.path.join(repo, "out", "own", model, f"models/{model}.tyrm"))


def take(repo, work, names):
    import numpy as np
    from PIL import Image
    sys.path.insert(0, HERE)
    import avatar_art
    d = listed(repo)
    avatar_art.own_out(repo)          # a worktree gets folders of its own with links to the main checkout's files
    for model in names or d["models"]:
        src = os.path.join(work, model)
        glb, zone = os.path.join(src, model + ".glb"), os.path.join(src, "build", "textures")
        if not os.path.exists(glb):
            print(f"{model}: not built yet ({glb})")
            continue
        out = os.path.join(repo, "out", "own", model)
        shutil.rmtree(out, ignore_errors=True)
        for sub in ("models", "cards/cut"):
            os.makedirs(os.path.join(out, sub))
        clips = [c for k in ("idle", "move", "melee", "fire", "die", "run") for c in d["models"][model]["mapping"].get(k, [])]
        r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, os.path.join(out, "models", model + ".tyrm"), "--maxmap", "1024", *sum((["--clip", c] for c in clips), [])], capture_output=True, text=True)
        if r.returncode:
            sys.exit(r.stderr[-2000:])
        info = json.loads(r.stdout.strip().splitlines()[-1])
        if info.get("missing"):
            sys.exit(f"{model}: clips not in the model: {info['missing']}")
        size = Image.open(os.path.join(zone, "base.png")).size
        avatar_art.paint(repo, zone, os.path.join(out, "models", model + ".paint"))
        for kind in ("cards/%s.png", "cards/cut/%s.png"):
            p = os.path.join(src, kind % model)
            if os.path.exists(p):
                shutil.copy2(p, os.path.join(out, kind % model))
            else:
                print(f"{model}: no {kind % model}, the old picture would stay")
        print(f"{model}: {info.get('tris')} triangles, {info.get('joints')} joints, {len(info['clips'])} clips, picture {size[0]}, height {info.get('height')}")


def turn(repo, on, names):
    d = listed(repo)
    before = os.path.join(repo, "out", "own", ".before")
    if on:
        if d.get("on"):
            sys.exit("already on")
        names = names or list(d["models"])
        lacking = [m for m in names if not ready(repo, m)]
        if lacking:
            sys.exit("not finished, nothing changed: " + ", ".join(lacking))
        was, fresh = rewrite(repo, {m: json.dumps(d["models"][m]["mapping"], ensure_ascii=False, indent=2).replace("\n", "\n    ") for m in names})
        for m in names:
            for f in FILES:
                f = f.format(m)
                new, live, old = (os.path.join(x, f) for x in (os.path.join(repo, "out", "own", m), os.path.join(repo, "out"), before))
                if not os.path.exists(new):
                    continue
                os.makedirs(os.path.dirname(old), exist_ok=True)
                if os.path.lexists(live):
                    os.rename(live, old)          # the file itself, or the link of a worktree
                shutil.copy2(new, live)
        d["on"], d["was"] = True, was
        if fresh:
            d["added"] = fresh
    else:
        if not d.get("on"):
            sys.exit("already off")
        rewrite(repo, d["was"], d.get("added", {}).values())
        for m in [*d["was"], *d.get("added", {})]:
            for f in FILES:
                f = f.format(m)
                live, old = os.path.join(repo, "out", f), os.path.join(before, f)
                if os.path.exists(os.path.join(repo, "out", "own", m, f)) and os.path.lexists(live):
                    os.remove(live)
                if os.path.lexists(old):
                    os.rename(old, live)
        shutil.rmtree(before, ignore_errors=True)
        d["on"] = False
        del d["was"]
        d.pop("added", None)
    save(repo, d)


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[1] not in ("status", "take", "on", "off") or (a[1] == "take" and len(a) < 3):
        sys.exit(__doc__)
    repo = os.path.abspath(os.path.expanduser(a[0]))
    if a[1] == "take":
        return take(repo, os.path.abspath(os.path.expanduser(a[2])), a[3:])
    if a[1] != "status":
        turn(repo, a[1] == "on", a[2:])
    d = listed(repo)
    print(os.path.basename(repo) + ": figures of our own are " + ("ON" if d.get("on") else "off"))
    for m in d["models"]:
        print(f"  {m:20} {'in the pack' if m in switched_on(repo) else 'finished, waits' if ready(repo, m) else 'not built here'}")


if __name__ == "__main__":
    main()
