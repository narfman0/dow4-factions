#!/usr/bin/env python3
"""Render local Tyranid cards from your own Retribution conversion (numpy, Pillow; no Blender).

    python3 -B tools/dow2_cards.py REPO

Run after pack_dow2.py without --drop-glb. Reads out/dow2/ and out/override/models/;
writes out/override/cards/. Like the converted models, these pictures stay local.
"""
import argparse
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from aim_check import worlds
from glb2tyrm import Glb

# Yaw, elevation, width in GLB units, height above the jaw as a fraction
# of the frame. Keep the face, not the tall horn, inside the lobby crop.
HEADS = {"broodlord": (-17, -9, 1.08, .23), "hive_tyrant": (25, -14, 2.12, .13),
         "swarmlord": (-29, -15, 2.25, .15), "zoanthrope": (-53, -22, 2.6, .07)}
# Several roster entries use the same creature or building. Show the other side.
ANGLES = {"trygon": -38, "biovore": -35, "broodlord": -35, "bld_capillary_vein": -46,
          "bld_improved_nest": -46, "bld_sporechimney": -46, "bld_relichive": -46,
          "old_one_eye": -24, "lictor": 8, "swarmlord": -24, "hive_tyrant": 17,
          "zoanthrope": 55, "bld_hive_nest": -62, "bld_capillarytower": 64}
ELEVATION = {"old_one_eye": 28, "lictor": 7, "zoanthrope": -6, "bld_elitehive": 47}
SIZE = 768


def pose(g, idle):
    """pack_dow2 writes one skin, parent before child, and a key at t=0 on each track."""
    skin = g.j["skins"][0]
    nodes = [dict(g.j["nodes"][i]) for i in skin["joints"]]
    if idle:
        clips = {a["name"]: a for a in g.j.get("animations", [])}
        clip = clips[idle[0]]
        for channel in clip["channels"]:
            target = channel["target"]
            sampler = clip["samplers"][channel["sampler"]]
            nodes[target["node"]][target["path"]] = g.acc(sampler["output"])[0].tolist()
    parents = [-1] * len(nodes)
    for i, node in enumerate(nodes):
        for child in node.get("children", []):
            parents[child] = i
    local = [n["translation"] + n["rotation"] + n["scale"] for n in nodes]
    bind = g.acc(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    return worlds(parents, local) @ bind


def parts(g, idle):
    skin = pose(g, idle)
    jaws = np.array(["jaw" in g.j["nodes"][i]["name"].lower() for i in g.j["skins"][0]["joints"]])
    for mesh in g.j["meshes"]:
        for prim in mesh["primitives"]:
            a = {k: g.acc(v) for k, v in prim["attributes"].items()}
            joints, weights = a["JOINTS_0"], a["WEIGHTS_0"]
            transform = np.einsum("nk,nkij->nij", weights, skin[joints])
            pos = np.einsum("nij,nj->ni", transform[:, :3, :3], a["POSITION"]) + transform[:, :3, 3]
            norm = np.einsum("nij,nj->ni", transform[:, :3, :3], a["NORMAL"])
            jaw = (jaws[joints] * weights).sum(1) > .5
            faces = g.acc(prim["indices"]).reshape(-1, 3)
            material = g.j["materials"][prim["material"]]
            tex = material["pbrMetallicRoughness"]["baseColorTexture"]["index"]
            png = g.image_bytes(g.j["textures"][tex]["source"])[0]
            rgb = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))
            yield pos, norm, jaw, faces, a["TEXCOORD_0"], rgb


def rasterize(screen, faces, depth):
    """Orthographic z-buffer. Keep the winning triangle and its three corner weights."""
    owner = np.full(depth.shape, -1, np.int32)
    bary = np.empty((*depth.shape, 3), np.float32)
    triangles = screen[faces]
    lo = np.maximum(np.ceil(triangles[:, :, :2].min(1)).astype(int), 0)
    hi = np.minimum(np.floor(triangles[:, :, :2].max(1)).astype(int), SIZE - 1)
    for i in np.flatnonzero((lo <= hi).all(1)):
        a, b, c = triangles[i]
        u, v = b - a, c - a
        det = u[0] * v[1] - u[1] * v[0]
        if abs(det) < 1e-6:
            continue
        x0, y0 = lo[i]
        x1, y1 = hi[i] + 1
        x = np.arange(x0, x1, dtype=np.float32) - a[0]
        y = np.arange(y0, y1, dtype=np.float32)[:, None] - a[1]
        s = (x * v[1] - y * v[0]) / det
        t = (y * u[0] - x * u[1]) / det
        z = a[2] + s * u[2] + t * v[2]
        box = np.s_[y0:y1, x0:x1]
        win = (s >= 0) & (t >= 0) & (s + t <= 1) & (z > depth[box])
        if win.any():
            depth[box][win] = z[win]
            owner[box][win] = i
            bary[box][win] = np.stack((1 - s[win] - t[win], s[win], t[win]), axis=1)
    drawn = owner >= 0
    return drawn, faces[owner[drawn]], bary[drawn]


def render(model, yaw, elevation, width=None, above_jaw=0):
    az, el = np.radians([yaw, elevation])
    right = np.array([np.cos(az), 0, -np.sin(az)])
    front = np.array([np.sin(az) * np.cos(el), np.sin(el), np.cos(az) * np.cos(el)])
    camera = np.stack((right, np.cross(right, front), front), axis=1)
    if width is not None:
        jaw = np.concatenate([p[mask] for p, _, mask, *_ in model])
        if not len(jaw):
            raise ValueError("no jaw joint for lobby portrait")
        center = np.median(jaw, axis=0) @ camera
        center[1] -= above_jaw * width
    else:
        points = np.concatenate([p[np.unique(f)] for p, _, _, f, _, _ in model]) @ camera
        lo, hi = points.min(0), points.max(0)
        center = (lo + hi) / 2
        width = max((hi - lo)[:2]) * 1.09
    depth = np.full((SIZE, SIZE), -np.inf, np.float32)
    pixels = np.zeros((SIZE, SIZE, 4), np.float32)
    for pos, norm, _, faces, uv, rgb in model:
        screen = ((pos @ camera - center) * (SIZE / width) + (SIZE - 1) / 2).astype(np.float32)
        mask, corners, weights = rasterize(screen, faces, depth)
        tex = np.einsum("ij,ijk->ik", weights, uv[corners]) % 1
        x, y = (tex * rgb.shape[1::-1]).astype(int).T
        n = np.einsum("ij,ijk->ik", weights, (norm @ camera)[corners])
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-8)
        key = np.maximum(0, n @ [-.45, -.6, .66])
        rim = (1 - np.abs(n[:, 2])) ** 3
        color = rgb[y, x] * (.75 + .78 * key[:, None]) + rim[:, None] * [50, 35, 60]
        pixels[mask, :3] = color
        pixels[mask, 3] = 255
    drawn = np.isfinite(depth)
    if not drawn.any():
        raise ValueError("empty render")
    # Dark terrain props and bone-white carapaces share a frame style. Expose for
    # the subject, not the empty border, with a shoulder to retain bright details.
    rgb = pixels[drawn, :3]
    median = np.median(rgb @ np.array([.299, .587, .114], np.float32))
    rgb *= np.clip(110 / max(median, 1), .75, 3.5)
    bright = np.maximum(rgb - 160, 0)
    pixels[drawn, :3] = np.minimum(rgb, 160) + 95 * bright / (95 + bright)
    return Image.fromarray(pixels.astype(np.uint8))


def card(image):
    y, x = np.mgrid[0:256, 0:256] / 255
    glow = np.maximum(0, 1 - 2 * ((x - .5) ** 2 + (y - .4) ** 2)) ** 2
    bg = Image.fromarray(((1 - .5 * y + .7 * glow)[..., None] * [70, 28, 64]).astype(np.uint8))
    cut = image.resize(bg.size, Image.Resampling.LANCZOS)
    bg.paste(cut, mask=cut)
    return bg


def badge(head):
    out = head.convert("RGBA").resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    mask = Image.new("L", out.size)
    circle = (20, 20, SIZE - 21, SIZE - 21)
    ImageDraw.Draw(mask).ellipse(circle, fill=255)
    out.putalpha(mask)
    ImageDraw.Draw(out).ellipse(circle, outline=(192, 157, 93), width=25)
    return out.resize(head.size, Image.Resampling.LANCZOS)


def build(repo):
    table = json.loads(Path(__file__).with_name("dow2.json").read_text(encoding="utf-8"))["tyr"]["models"]
    out = repo / "out"
    # a sculpt that is not here was left out by pack_dow2.py; its finished card stays
    names = [n for n, t in table.items() if "sculpt" not in t or (out / f"dow2/{n}.glb").exists()]
    dst = out / "override/cards"
    # Finish every render before replacing any previous cards.
    pictures = {}
    specs = {name: json.loads((out / f"override/models/{name}.json").read_text(encoding="utf-8"))
             for name in names}
    for name, spec in specs.items():
        idle = spec["idle"]
        near = out / f"dow2/{name}~near.glb"  # the denser mesh the player sees up close (tools/dow2_level.py)
        model = list(parts(Glb(near if "near" in spec.get("levels", {}) and near.exists() else out / f"dow2/{name}.glb"), idle))
        yaw = spec.get("yaw", 0) + ANGLES.get(name, 33)
        image = render(model, yaw, ELEVATION.get(name, 27 if name.startswith("bld_") else 14))
        pictures[f"cut/{name}.png"] = image.resize((384, 384), Image.Resampling.LANCZOS)
        pictures[f"{name}.png"] = card(image)
        if name in HEADS:
            head = card(render(model, *HEADS[name]))
            pictures[f"lobby/{name}.png"] = head
    pictures["faction.png"] = badge(pictures["lobby/hive_tyrant.png"])
    (dst / "cut").mkdir(parents=True, exist_ok=True)
    (dst / "lobby").mkdir(exist_ok=True)
    for path, picture in pictures.items():
        picture.save(dst / path)
    print(f"{len(names)} cards + cut-outs, {len(HEADS)} heads and faction.png in {dst}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    build(parser.parse_args().repo.expanduser())