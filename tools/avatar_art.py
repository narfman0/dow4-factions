#!/usr/bin/env python3
"""Puts an avatar and his sacrificial building, built with art/leaders/build.sh, into a pack repo (docs/avatars-plan.md, step 7).

    tools/avatar_art.py <pack repo> <avatar leader> [<building leader>] [--no-cards]      e.g. ../dow4-death-guard-avart last_toll rotting_belfry

Copies the GLBs to out/glb/{avatar,belfry}.glb, packs them (tools/pack_models.py), makes their cards (tools/pack_cards.sh) and adds the avatar's
sounds (<leader>/sounds.py, when he has one) to out/audio. Did his bake leave textures/zone.png (how much of the army's three colours a place takes),
out/models/<model>.paint is made of it, and he or his building follows the army's colour scheme. What the pack's tables need is in its pack/mapping.json, sources.json and voices.json. A worktree
of a pack has no out/: it gets one here with links to the main checkout's files, so nothing there is changed.
"""
import glob
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEADERS = os.environ.get("LEADERS_OUT", os.path.expanduser("~/.cache/dow4-build/leaders"))
PY = "/usr/bin/python3"


def own_out(repo):
    """out/ of a worktree: real folders, a link for every file of the main checkout."""
    out = os.path.join(repo, "out")
    if os.path.isdir(out) and not os.path.islink(out):
        return
    main = os.path.dirname(subprocess.run(["git", "-C", repo, "rev-parse", "--path-format=absolute", "--git-common-dir"], check=True, capture_output=True, text=True).stdout.strip())
    if os.path.islink(out):
        os.unlink(out)
    for part in ("models", "cards", "audio"):
        for folder, _, files in os.walk(os.path.join(main, "out", part)):
            to = os.path.join(out, os.path.relpath(folder, os.path.join(main, "out")))
            os.makedirs(to, exist_ok=True)
            for f in files:
                os.symlink(os.path.realpath(os.path.join(folder, f)), os.path.join(to, f))
    os.makedirs(os.path.join(out, "glb"), exist_ok=True)


def put(src, dst):
    if os.path.islink(dst):
        os.unlink(dst)
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copy2(src, dst)


def main():
    args = [a for a in sys.argv[1:] if a != "--no-cards"]
    if len(args) not in (2, 3):
        sys.exit(__doc__)
    repo, names = os.path.abspath(os.path.expanduser(args[0])), dict(zip(("avatar", "belfry"), args[1:]))
    own_out(repo)
    for model, leader in names.items():
        put(os.path.join(LEADERS, leader, leader + ".glb"), os.path.join(repo, "out", "glb", model + ".glb"))
        old = os.path.join(repo, "out", "models", model + ".tyrm")
        if os.path.islink(old):
            os.unlink(old)
    subprocess.run([PY, os.path.join(HERE, "pack_models.py"), repo, "--force", *names], check=True)

    for model, leader in names.items():
        if os.path.exists(os.path.join(LEADERS, leader, "textures", "zone.png")):
            paint(repo, os.path.join(LEADERS, leader, "textures"), os.path.join(repo, "out", "models", model + ".paint"))
    if os.path.exists(os.path.join(HERE, "..", "art", "leaders", args[1], "sounds.py")):
        voices(repo, args[1])
    if "--no-cards" not in sys.argv:
        cards(repo, names)


def paint(repo, tex, out):
    import numpy as np
    from PIL import Image
    sys.path.insert(0, HERE)
    import pack_paint
    from pack_models import load_jsonc
    first = load_jsonc(os.path.join(repo, "pack", "schemes.json"))
    first = (first["schemes"] if isinstance(first, dict) else first)[0]
    size = Image.open(os.path.join(tex, "base.png")).size              # the plugin wants the shares as large as the model's picture
    pic = lambda n: np.asarray(Image.open(os.path.join(tex, n + ".png")).convert("RGB").resize(size, Image.BILINEAR), np.float32) / 255
    base, share = pic("base"), pic("zone")
    for i, k in enumerate(("primary", "secondary", "trim")):          # no more than the picture holds of the first scheme's colour, else a dark scheme turns it black
        share[..., i] = np.minimum(share[..., i], (base / np.maximum(np.array(first[k], np.float32) / 255, .05)).min(2))
    pack_paint.write(out, share)
    print("paint:", out, "mean share", [round(float(share[..., i].mean()), 3) for i in range(3)])


def voices(repo, voice):
    sounds = os.path.join(LEADERS, voice, "audio")
    subprocess.run([PY, os.path.join(HERE, "..", "art", "leaders", voice, "sounds.py"), sounds], check=True, stdout=subprocess.DEVNULL)
    index = os.path.join(repo, "out", "audio", "index.json")
    with open(index, encoding="utf-8") as f:
        table = json.load(f)
    table["speech"][voice] = {ev: [f"speech/{voice}/{f}" for f in files] for ev, files in json.load(open(os.path.join(sounds, "index.json"))).items()}
    for f in glob.glob(os.path.join(sounds, "*", "*.ogg")):
        put(f, os.path.join(repo, "out", "audio", "speech", voice, os.path.relpath(f, sounds)))
    if os.path.islink(index):
        os.unlink(index)
    with open(index, "w", encoding="utf-8") as f:
        json.dump(table, f, indent=1)
    print(voice, "sounds:", sum(len(v) for v in table["speech"][voice].values()))


def cards(repo, names):
    from PIL import Image
    tint = ",".join(str(c) for c in Image.open(os.path.join(repo, "out", "cards", "bld_hq.png")).convert("RGB").getpixel((0, 0)))
    for model in names:
        for folder in ("cards", "cards/cut"):
            p = os.path.join(repo, "out", folder, model + ".png")
            if os.path.islink(p):
                os.unlink(p)
    # pack_cards.sh draws two portraits but writes every card again from the portraits it finds, over cards that were made another way (Mortarion's)
    kept = {}
    for p in glob.glob(os.path.join(repo, "out", "cards", "**", "*.png"), recursive=True):
        if os.path.basename(p)[:-4] not in names:
            with open(p, "rb") as f:
                kept[p] = f.read(), os.stat(p).st_mtime
    subprocess.run([os.path.join(HERE, "pack_cards.sh"), repo, *names], check=True, env=dict(os.environ, TINT=tint))
    for p, (data, at) in kept.items():
        with open(p, "rb") as f:
            same = f.read() == data
        if not same:
            with open(p, "wb") as f:
                f.write(data)
        os.utime(p, (at, at))


if __name__ == "__main__":
    main()
