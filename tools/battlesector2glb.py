#!/usr/bin/env python3
"""Turn a unit of your own installed copy of Warhammer 40,000: Battlesector into a GLB for tools/pack_override.py.

    battlesector2glb.py list <bundle or game folder> [--faction tyranid]
    battlesector2glb.py show <bundle or game folder> <prefab> [--faction tyranid]
    battlesector2glb.py convert <bundle or game folder> <prefab> <out.glb> [--faction tyranid]
                        [--clips a,b] [--hide mesh,mesh] [--weapon 1=Powersword ...] [--maxtex 2048] [--maxmap 1024]

<prefab> is a name `list` prints (TyranidHormagauntModel00). Nothing of that game is part of this repository, and
what this writes is for your own machine only: do not pass it on. Read the game's licence (End Users Agreement.pdf
in its folder) before you use this; its section 3.4 does not allow copying or reusing the game's content, so whether
you run this is your decision.

The GLB holds the prefab as the game shows it: every visible skinned mesh and rigid part at full detail, one skin,
the clips of its animation controller at 30 fps, and per material the colour, normal, metallic-roughness and
occlusion picture. Hand weapons are prefabs of their own that the game hangs on a unit's numbered weapon slots: `show`
prints the slots and the weapons there are, --weapon puts one on. A clip name used twice in the controller gets "#2", "#3" ... at the second and later clip.

Needs: pip install UnityPy numpy Pillow
"""
import argparse
import glob
import io
import json
import os
import re
import struct
import sys
import zlib

import numpy as np

UNITY = "6000.0.62f1"  # what the bundles were built with; their headers do not say
FPS = 30.0
MIRROR = np.diag([-1.0, 1.0, 1.0, 1.0])  # Unity is left-handed, glTF right-handed: mirror X


# ------------------------------------------------------------------------------------------------ reading the bundle
def find_bundle(path, faction):
    path = os.path.expanduser(path)
    if os.path.isfile(path):
        return path
    name = f"faction-{faction}_assets_all.bundle"
    for pat in (name, "StreamingAssets/" + name, "*_Data/StreamingAssets/" + name):
        hit = glob.glob(os.path.join(glob.escape(path), pat))
        if hit:
            return hit[0]
    sys.exit(f"no {name} under {path}")


def load(path, faction):
    import UnityPy
    UnityPy.config.FALLBACK_UNITY_VERSION = UNITY
    main = find_bundle(path, faction)
    # parts used by several factions (the Rhino hull, bolters, belt grenades) sit in other bundles beside it
    more = ["allfactionsshared"] + (["imperiumshared", "bloodangels"] if faction == "adeptasororitas" else [])
    shared = [os.path.join(os.path.dirname(main), f"faction-{n}_assets_all.bundle") for n in more]
    return UnityPy.load(main, *[f for f in shared if os.path.exists(f)])


def prefabs(env):
    out = {}
    for k in env.container.keys():
        m = re.search(r"/UnitModels/.*?([^/]+)\.prefab$", k)
        if m:
            out[m.group(1)] = env.container[k]
    return out


def weapons(env):
    """-> {name: prefab} of the hand weapons"""
    return {k.rsplit("/", 1)[1][:-7]: env.container[k] for k in env.container.keys()
            if "/Weapons/" in k and k.endswith(".prefab")}


def components(go):
    for c in go.m_Component:
        yield c.component if hasattr(c, "component") else c


def transform_of(go):
    return next(c for c in components(go) if c.type.name in ("Transform", "RectTransform")).read()


def pid(ptr):
    return ptr.m_PathID if hasattr(ptr, "m_PathID") else ptr.path_id


class Node:
    def __init__(self, tid, name, parent, t, active):
        self.tid, self.name, self.parent, self.active = tid, name, parent, active
        p, q, s = t.m_LocalPosition, t.m_LocalRotation, t.m_LocalScale
        self.t = np.array([-p.x, p.y, p.z])
        self.r = np.array([q.x, -q.y, -q.z, q.w])
        self.s = np.array([s.x, s.y, s.z])
        self.path = ""


class Prefab:
    """The part of a unit prefab under its Animator: nodes (parents first), renderers, clips."""

    def __init__(self, obj):
        found = []

        def seek(t):
            go = t.m_GameObject.read()
            for c in components(go):
                if c.type.name == "Animator":
                    a = c.read()
                    if pid(a.m_Controller):
                        found.append((t, a))
                        return
            for ch in t.m_Children:
                seek(ch.read())

        seek(transform_of(obj.read()))
        if not found:
            sys.exit("no animated model in this prefab")
        self.nodes, self.renderers = [], []
        self.held = []  # (slot node, matrix below it, mesh, materials, name) of attached weapon parts
        # effects have animators of their own: take the one with the most bones under it
        best = None
        for t, a in found:
            self.nodes, self.renderers = [], []
            self._walk(t, -1, True)
            n = sum(len(getattr(r, "m_Bones", []) or []) for _, r in self.renderers)
            if best is None or n > best[0]:
                best = (n, a, self.nodes, self.renderers)
        _, self.animator, self.nodes, self.renderers = best
        self.nodes[0].t, self.nodes[0].r, self.nodes[0].s = np.zeros(3), np.array([0, 0, 0, 1.0]), np.ones(3)
        self.index = {n.tid: i for i, n in enumerate(self.nodes)}
        self.by_hash = {zlib.crc32(n.path.encode()): i for i, n in enumerate(self.nodes)}
        self.slots = {}
        for c in components(obj.read()):
            if c.type.name != "MonoBehaviour":
                continue
            try:
                tree = c.deref().read_typetree()
            except Exception:
                continue
            for ref in tree.get("weaponSlots") or []:
                slot = c.assetsfile.objects[ref["m_PathID"]]
                node = self.index.get(transform_of(slot.read().m_GameObject.read()).object_reader.path_id)
                if node is not None:
                    self.slots[slot.read_typetree()["weaponSlotNumber"]] = node
        self.clips = {}
        seen = set()
        for p in self.animator.m_Controller.read().m_AnimationClips:
            if pid(p) in seen:
                continue
            seen.add(pid(p))
            try:
                c = p.read()
            except Exception:  # a clip that lives in another bundle
                continue
            name, k = c.m_Name, 2
            while name in self.clips:
                name, k = f"{c.m_Name}#{k}", k + 1
            self.clips[name] = c

    def _walk(self, t, parent, active):
        go = t.m_GameObject.read()
        active = active and bool(go.m_IsActive)
        i = len(self.nodes)
        n = Node(t.object_reader.path_id, go.m_Name, parent, t, active)
        if parent >= 0:
            up = self.nodes[parent].path
            n.path = (up + "/" if up else "") + go.m_Name
        self.nodes.append(n)
        mesh_filter = None
        for c in components(go):
            if c.type.name == "MeshFilter":
                mesh_filter = c.read()
        for c in components(go):
            if c.type.name in ("SkinnedMeshRenderer", "MeshRenderer"):
                r = c.read()
                r.kind, r.filter = c.type.name, mesh_filter
                if active and r.m_Enabled:
                    self.renderers.append((i, r))
        for ch in t.m_Children:
            self._walk(ch.read(), i, active)

    def attach(self, number, weapon):
        """Hang a weapon prefab's visible parts on weapon slot `number`."""
        if number not in self.slots:
            sys.exit(f"no weapon slot {number}; there are: {sorted(self.slots)}")
        before = len(self.held)

        def walk(t, m):
            go = t.m_GameObject.read()
            if not go.m_IsActive or re.match(r"(FX_|light|spark|effect|Quad|Basic_fire|Point Light)", go.m_Name, re.I):
                return
            p, q, s = t.m_LocalPosition, t.m_LocalRotation, t.m_LocalScale
            m = m @ trs(np.array([-p.x, p.y, p.z]), np.array([q.x, -q.y, -q.z, q.w]), np.array([s.x, s.y, s.z]))
            parts = {c.type.name: c for c in components(go)}
            if "MeshRenderer" in parts and "MeshFilter" in parts:
                r, f = parts["MeshRenderer"].read(), parts["MeshFilter"].read()
                if r.m_Enabled and pid(f.m_Mesh):
                    self.held.append((self.slots[number], m, f.m_Mesh, r.m_Materials, go.m_Name))
            for ch in t.m_Children:
                walk(ch.read(), m)

        walk(transform_of(weapon.read()), np.eye(4))
        return len(self.held) - before

    def world(self, i):
        m = np.eye(4)
        while i >= 0:
            n = self.nodes[i]
            m = trs(n.t, n.r, n.s) @ m
            i = n.parent
        return m


def trs(t, q, s):
    x, y, z, w = q / np.linalg.norm(q)
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * s[None, :]
    m[:3, 3] = t
    return m


# ------------------------------------------------------------------------------------------------ meshes
def read_mesh(mesh):
    """-> attributes in glTF space, triangle lists per submesh, inverse bind matrices"""
    from UnityPy.helpers.MeshHelper import MeshHandler
    h = MeshHandler(mesh)
    h.process()
    n = len(h.m_Vertices)
    pos = np.array(h.m_Vertices, np.float32).reshape(n, -1)[:, :3].copy()
    pos[:, 0] *= -1
    nrm = np.array(h.m_Normals, np.float32).reshape(n, -1)[:, :3].copy()
    nrm[:, 0] *= -1
    ln = np.linalg.norm(nrm, axis=1, keepdims=True)
    ln[ln == 0] = 1
    uv = np.array(h.m_UV0, np.float32).reshape(n, -1)[:, :2].copy()
    uv[:, 1] = 1 - uv[:, 1]
    joints = weights = None
    if h.m_BoneIndices:
        joints = np.array(h.m_BoneIndices).reshape(n, -1)[:, :4].astype(np.int64)
        if h.m_BoneWeights:
            weights = np.array(h.m_BoneWeights, np.float32).reshape(n, -1)[:, :4]
        else:
            weights = np.zeros(joints.shape, np.float32)
            weights[:, 0] = 1
        pad = 4 - joints.shape[1]
        joints, weights = np.pad(joints, ((0, 0), (0, pad))), np.pad(weights, ((0, 0), (0, 4 - weights.shape[1])))
        s = weights.sum(1, keepdims=True)
        s[s == 0] = 1
        weights = weights / s
    subs = [np.array(t, np.uint32).reshape(-1, 3)[:, [0, 2, 1]].reshape(-1) for t in h.get_triangles()]
    binds = []
    for b in mesh.m_BindPose or []:
        a = np.array([[getattr(b, f"e{r}{c}") for c in range(4)] for r in range(4)], np.float64)
        binds.append(MIRROR @ a @ MIRROR)
    return pos, nrm / ln, uv, joints, weights, subs, binds


# ------------------------------------------------------------------------------------------------ clips
def decode_clip(clip):
    """-> length, {(path hash, 1 position | 2 rotation | 3 scale | 4 euler): values [frames, 3 or 4], Unity space}"""
    mc = clip.m_MuscleClip
    start, length = float(mc.m_StartTime), max(float(mc.m_StopTime) - float(mc.m_StartTime), 0.0)
    frames = max(int(round(length * FPS)) + 1, 2)
    at = np.linspace(start, start + length, frames)
    binds = clip.m_ClipBindingConstant.genericBindings
    sizes = [(4 if b.attribute == 2 else 3) if b.typeID == 4 and b.attribute in (1, 2, 3, 4) else 1 for b in binds]
    values = np.full((sum(sizes), frames), np.nan)
    data = mc.m_Clip.data

    raw = struct.pack(f"<{len(data.m_StreamedClip.data)}I", *data.m_StreamedClip.data)
    off, keys = 0, {}
    while off < len(raw):
        t, n = struct.unpack_from("<fi", raw, off)
        off += 8
        for _ in range(n):
            k = struct.unpack_from("<i4f", raw, off)
            off += 20
            keys.setdefault(k[0], []).append((t,) + k[1:])
    for k, ks in keys.items():
        a = np.array(ks, np.float64)
        i = np.clip(np.searchsorted(a[:, 0], at, side="right") - 1, 0, len(a) - 1)
        t0 = np.where(np.isfinite(a[i, 0]) & (np.abs(a[i, 0]) < 1e30), a[i, 0], at)
        d = at - t0
        values[k] = ((a[i, 1] * d + a[i, 2]) * d + a[i, 3]) * d + a[i, 4]

    ns, dense = int(data.m_StreamedClip.curveCount), data.m_DenseClip
    nd = int(dense.m_CurveCount)
    if nd and dense.m_FrameCount:
        a = np.array(dense.m_SampleArray, np.float64).reshape(dense.m_FrameCount, nd)
        ft = dense.m_BeginTime + np.arange(dense.m_FrameCount) / dense.m_SampleRate
        for k in range(nd):
            values[ns + k] = np.interp(at, ft, a[:, k])
    const = getattr(data.m_ConstantClip, "data", None)
    for k, v in enumerate(const if const is not None else []):
        if ns + nd + k < len(values):
            values[ns + nd + k] = v

    tracks, k = {}, 0
    for b, n in zip(binds, sizes):
        if n > 1 and not np.isnan(values[k:k + n]).any():
            tracks[(b.path, b.attribute)] = values[k:k + n].T
        k += n
    return length, tracks


def euler_quat(v):
    x, y, z = np.radians(v).T / 2
    cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.stack([cy * sx * cz + sy * cx * sz, sy * cx * cz - cy * sx * sz,
                     cy * cx * sz - sy * sx * cz, cy * cx * cz + sy * sx * sz], 1)


def gltf_track(kind, v):
    if kind == 1:
        return "translation", (v * [-1, 1, 1]).astype(np.float32)
    if kind == 3:
        return "scale", v.astype(np.float32)
    q = (euler_quat(v) if kind == 4 else v) * [1, -1, -1, 1]
    q = q / np.linalg.norm(q, axis=1, keepdims=True)
    flip = np.cumprod(np.where(np.sum(q[1:] * q[:-1], 1) < 0, -1, 1))
    q[1:] *= flip[:, None]
    return "rotation", q.astype(np.float32)


# ------------------------------------------------------------------------------------------------ pictures
def shrink(im, size):
    if max(im.size) > size:
        im = im.resize((max(1, im.width * size // max(im.size)), max(1, im.height * size // max(im.size))))
    return im


def png(im):
    b = io.BytesIO()
    im.save(b, "PNG")
    return b.getvalue()


def srgb_to_linear(v):
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def pictures(mat, maxtex, maxmap):
    """-> {slot: (name, png)} in glTF's channel layout"""
    from PIL import Image
    tex = {}
    for slot, t in mat.m_SavedProperties.m_TexEnvs:
        if pid(t.m_Texture):
            try:
                tex[slot] = t.m_Texture.read()
            except Exception:
                print(f"warn: {mat.m_Name}: picture {slot} is in another bundle, skipped", file=sys.stderr)
    out = {}
    if "_MainTex" in tex:
        t = tex["_MainTex"]
        out["color"] = (t.m_Name, png(shrink(t.image.convert("RGB"), maxtex)))
    if "_BumpMap" in tex:
        t = tex["_BumpMap"]
        a = np.asarray(shrink(t.image.convert("RGBA"), maxmap), np.float32) / 255
        # DXT5nm keeps X in alpha; a normal map stored as plain RGB has a flat alpha
        x = (a[..., 3] if a[..., 3].std() > 0.004 else a[..., 0]) * 2 - 1
        y = a[..., 1] * 2 - 1
        z = np.sqrt(np.clip(1 - x * x - y * y, 0, 1))
        n = np.stack([x, y, z], -1)
        n = np.round((n * 0.5 + 0.5) * 255).astype(np.uint8)
        out["normal"] = (t.m_Name, png(Image.fromarray(n, "RGB")))
    if "_MetallicGlossMap" in tex or "_OcclusionMap" in tex:
        ref = tex.get("_MetallicGlossMap") or tex["_OcclusionMap"]
        im = shrink(ref.image.convert("RGBA"), maxmap)
        orm = np.full((im.height, im.width, 3), 255, np.uint8)
        orm[..., 1], orm[..., 2] = 166, 0
        if "_MetallicGlossMap" in tex:
            a = np.asarray(im)
            # the picture is stored as sRGB: its metal channel goes through the curve, alpha (smoothness) does not
            metal = np.round(255 * srgb_to_linear(a[..., 0] / 255.0)).astype(np.uint8) if ref.m_ColorSpace else a[..., 0]
            orm[..., 1], orm[..., 2] = 255 - a[..., 3], metal
        if "_OcclusionMap" in tex:
            orm[..., 0] = np.asarray(tex["_OcclusionMap"].image.convert("RGB").resize(im.size))[..., 1]
        out["orm"] = (re.sub(r"_(S|AO)$", "", ref.m_Name) + "_ORM", png(Image.fromarray(orm, "RGB")))
    return out


# ------------------------------------------------------------------------------------------------ GLB
class Glb:
    def __init__(self):
        self.d = {"asset": {"version": "2.0", "generator": "battlesector2glb"}, "scene": 0, "scenes": [{"nodes": [0]}],
                  "nodes": [], "meshes": [], "skins": [], "animations": [], "accessors": [], "bufferViews": [],
                  "materials": [], "textures": [], "images": [], "samplers": [{"magFilter": 9729, "minFilter": 9987}]}
        self.b = bytearray()

    def view(self, data):
        self.b += b"\0" * (-len(self.b) % 4)
        self.d["bufferViews"].append({"buffer": 0, "byteOffset": len(self.b), "byteLength": len(data)})
        self.b += data
        return len(self.d["bufferViews"]) - 1

    def acc(self, a, box=False):
        a = np.ascontiguousarray(a)
        n = 1 if a.ndim == 1 else a.shape[1]
        d = {"bufferView": self.view(a.tobytes()), "count": len(a),
             "componentType": {"f": 5126, "u": 5125 if a.itemsize == 4 else 5123}[a.dtype.kind],
             "type": {1: "SCALAR", 2: "VEC2", 3: "VEC3", 4: "VEC4", 16: "MAT4"}[n]}
        if box:
            f = a.reshape(len(a), n)
            d["min"], d["max"] = f.min(0).tolist(), f.max(0).tolist()
        self.d["accessors"].append(d)
        return len(self.d["accessors"]) - 1

    def texture(self, name, data):
        self.d["images"].append({"bufferView": self.view(data), "mimeType": "image/png", "name": name})
        self.d["textures"].append({"source": len(self.d["images"]) - 1, "sampler": 0})
        return {"index": len(self.d["textures"]) - 1}

    def save(self, path):
        self.b += b"\0" * (-len(self.b) % 4)
        self.d["buffers"] = [{"byteLength": len(self.b)}]
        js = json.dumps({k: v for k, v in self.d.items() if v != []}, separators=(",", ":")).encode()
        js += b" " * (-len(js) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(js) + len(self.b)))
            f.write(struct.pack("<I4s", len(js), b"JSON") + js + struct.pack("<I4s", len(self.b), b"BIN\0") + self.b)


def in_place(prefab, tracks):
    """Take the way a looping move clip travels out of it: DoW4 moves the unit, the clip only has to step."""
    far = {}
    for (path, kind), v in tracks.items():
        node = prefab.by_hash.get(path)
        if kind == 1 and node is not None and np.abs(v[-1] - v[0]).max() > 0.3:
            far[node] = (path, kind)
    for node, key in far.items():
        up = prefab.nodes[node].parent
        while up >= 0 and up not in far:
            up = prefab.nodes[up].parent
        if up < 0:  # the topmost node that travels; what hangs below it only follows
            v = tracks[key]
            tracks[key] = v - np.linspace(0, 1, len(v))[:, None] * (v[-1] - v[0])


def convert(prefab, out, clips=None, hide=(), maxtex=2048, maxmap=1024):
    g = Glb()
    d = g.d
    for n in prefab.nodes:
        d["nodes"].append({"name": n.name, "translation": n.t.tolist(), "rotation": n.r.tolist(), "scale": n.s.tolist()})
    for i, n in enumerate(prefab.nodes):
        if n.parent >= 0:
            d["nodes"][n.parent].setdefault("children", []).append(i)
    joints, ibms = [], []  # joint k = node joints[k] with inverse bind matrix ibms[k]

    def joint(node, ibm):
        for k, (n, m) in enumerate(zip(joints, ibms)):
            if d["nodes"][n].get("_of", n) == node and np.abs(m - ibm).max() < 1e-4:
                return k
        if node in joints:  # the same bone bound differently by another mesh: a helper joint that sits on the bone
            d["nodes"].append({"name": f"{prefab.nodes[node].name}__bind{len(joints)}", "translation": [0, 0, 0],
                               "rotation": [0, 0, 0, 1], "scale": [1, 1, 1], "_of": node})
            d["nodes"][node].setdefault("children", []).append(len(d["nodes"]) - 1)
            node = len(d["nodes"]) - 1
        joints.append(node)
        ibms.append(ibm)
        return len(joints) - 1

    # every node of the hierarchy is a joint, so that no transform between bones is lost
    materials, tris, parts, box = {}, 0, [], []
    todo = [(node, None, r.m_Mesh if r.kind == "SkinnedMeshRenderer" else (r.filter.m_Mesh if r.filter else None),
             r.m_Materials, prefab.nodes[node].name, r) for node, r in prefab.renderers]
    todo += [(node, m, ptr, mats, name, None) for node, m, ptr, mats, name in prefab.held]
    for node, below, ptr, mats, name, r in todo:
        if name in hide or ptr is None or not pid(ptr):
            continue
        try:
            mesh = ptr.read()
        except Exception:  # shared props (a grenade on the belt) live in another bundle
            print(f"warn: {name}: its mesh is in another bundle, left out", file=sys.stderr)
            continue
        if not sum(sm.indexCount for sm in mesh.m_SubMeshes):
            continue
        pos, nrm, uv, jn, wt, subs, binds = read_mesh(mesh)
        if below is not None:  # a weapon part, put where it sits on its slot
            pos = (pos @ below[:3, :3].T + below[:3, 3]).astype(np.float32)
            nrm = nrm @ np.linalg.inv(below[:3, :3])
            nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
            if np.linalg.det(below[:3, :3]) < 0:
                subs = [i.reshape(-1, 3)[:, ::-1].reshape(-1) for i in subs]
        if r is not None and r.kind == "SkinnedMeshRenderer" and jn is not None and len(r.m_Bones):
            table = np.zeros(max(len(binds), int(jn.max()) + 1), np.int64)
            for k in sorted(set(jn[wt > 0].tolist())):
                bone = prefab.index.get(pid(r.m_Bones[k]))
                if bone is None:
                    sys.exit(f"{name}: bone {k} is outside the animated model")
                table[k] = joint(bone, binds[k])
            jn = np.where(wt > 0, table[jn], 0)
        else:  # rigid part: bound to its own node
            jn, wt = np.zeros((len(pos), 4), np.int64), np.zeros((len(pos), 4), np.float32)
            jn[:, 0], wt[:, 0] = joint(node, np.eye(4)), 1
        at = {"POSITION": g.acc(pos, True), "NORMAL": g.acc(nrm.astype(np.float32)), "TEXCOORD_0": g.acc(uv),
              "JOINTS_0": g.acc(jn.astype(np.uint16)), "WEIGHTS_0": g.acc(wt.astype(np.float32))}
        prims = []
        # the plugin sizes a model by its bind-pose box in model space, weapons included
        w = prefab.world(node) if (r is None or r.kind != "SkinnedMeshRenderer") else None
        y = pos[:, 1] if w is None else pos @ w[1, :3] + w[1, 3]
        box += [y.min(), y.max()]
        for k, idx in enumerate(subs):
            if not len(idx) or not len(mats):
                continue
            mp = mats[min(k, len(mats) - 1)]
            if pid(mp) not in materials:
                mat = mp.read()
                pic = pictures(mat, maxtex, maxmap)
                m = {"name": mat.m_Name, "pbrMetallicRoughness": {"metallicFactor": 0.0, "roughnessFactor": 0.65}}
                if "color" in pic:
                    m["pbrMetallicRoughness"]["baseColorTexture"] = g.texture(*pic["color"])
                if "normal" in pic:
                    m["normalTexture"] = g.texture(*pic["normal"])
                if "orm" in pic:
                    t = g.texture(*pic["orm"])
                    m["pbrMetallicRoughness"].update(metallicRoughnessTexture=t, metallicFactor=1.0, roughnessFactor=1.0)
                    m["occlusionTexture"] = t
                d["materials"].append(m)
                materials[pid(mp)] = len(d["materials"]) - 1
            prims.append({"attributes": at, "indices": g.acc(idx), "material": materials[pid(mp)]})
            tris += len(idx) // 3
        d["meshes"].append({"name": name, "primitives": prims})
        d["nodes"].append({"name": name + "_mesh", "mesh": len(d["meshes"]) - 1, "skin": 0})
        d["scenes"][0]["nodes"].append(len(d["nodes"]) - 1)
        parts.append(name)
    used = set(joints)
    for i in range(len(prefab.nodes)):
        if i not in used:
            joints.append(i)
            ibms.append(np.linalg.inv(prefab.world(i)))
    for n in d["nodes"]:
        n.pop("_of", None)
    d["skins"].append({"joints": joints, "skeleton": 0,
                       "inverseBindMatrices": g.acc(np.array([m.T.reshape(16) for m in ibms], np.float32))})

    names = list(prefab.clips) if clips is None else clips
    missing = [c for c in names if c not in prefab.clips]
    for c in names:
        if c in missing:
            continue
        length, tracks = decode_clip(prefab.clips[c])
        if re.match(r"(move|run|walk)", c, re.I):
            in_place(prefab, tracks)
        an, times = {"name": c, "channels": [], "samplers": []}, {}
        for (path, kind), v in tracks.items():
            node = prefab.by_hash.get(path)
            if node is None:
                continue
            if len(v) not in times:
                times[len(v)] = g.acc(np.linspace(0, length, len(v)).astype(np.float32), True)
            what, v = gltf_track(kind, v)
            an["samplers"].append({"input": times[len(v)], "output": g.acc(v)})
            an["channels"].append({"sampler": len(an["samplers"]) - 1, "target": {"node": node, "path": what}})
        if an["channels"]:
            d["animations"].append(an)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    g.save(out)
    return {"tris": tris, "joints": len(joints), "parts": parts, "clips": len(d["animations"]), "missing": missing,
            "height": round(float(max(box) - min(box)), 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=("list", "show", "convert"))
    ap.add_argument("game", help="the game's folder, or one faction-*_assets_all.bundle")
    ap.add_argument("prefab", nargs="?")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--faction", default="tyranid")
    ap.add_argument("--clips", help="comma-separated; default: all")
    ap.add_argument("--hide", default="", help="comma-separated mesh names to leave out")
    ap.add_argument("--weapon", action="append", default=[], metavar="SLOT=NAME")
    ap.add_argument("--maxtex", type=int, default=2048)
    ap.add_argument("--maxmap", type=int, default=1024)
    a = ap.parse_args()
    env = load(a.game, a.faction)
    units = prefabs(env)
    if a.what == "list":
        print("\n".join(sorted(units)))
        return
    if a.prefab not in units:
        sys.exit(f"no prefab '{a.prefab}'; names: {', '.join(sorted(units))}")
    p = Prefab(units[a.prefab])
    arms = weapons(env)
    for w in a.weapon:
        number, name = w.split("=", 1)
        if name not in arms:
            sys.exit(f"no weapon '{name}'; names: {', '.join(sorted(arms))}")
        p.attach(int(number), arms[name])
    if a.what == "show":
        for i, r in p.renderers:
            print("mesh", p.nodes[i].name, r.kind)
        for n, i in sorted(p.slots.items()):
            print("weapon slot", n, "on", p.nodes[i].name)
        print("weapons:", ", ".join(sorted(arms)))
        for n, c in p.clips.items():
            print("clip", n, f"{c.m_MuscleClip.m_StopTime - c.m_MuscleClip.m_StartTime:.2f} s")
        return
    if not a.out:
        ap.error("convert needs <out.glb>")
    info = convert(p, a.out, a.clips.split(",") if a.clips else None, set(a.hide.split(",")), a.maxtex, a.maxmap)
    print(json.dumps(info))


if __name__ == "__main__":
    main()
