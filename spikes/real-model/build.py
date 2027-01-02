"""Builds the Hormagaunt as content the game loads and draws by itself: prefab, skeleton, mesh, materials, clips and an
Addressables catalog, without the Unity editor. Run with the python of ~/.cache/unitypy-venv (UnityPy, numpy).

    build.py <near.tyrm> <far.tyrm> <out dir>        -> <out dir>/<NAME>/{<NAME>.bundle, catalog_<name>.bin, .hash}

The field layouts (type trees) are read from two of the game's own bundles; no game mesh, picture, clip or number of a
unit goes into the result, apart from the settings of the prefab's components and the material. Private trial: clips and
the far mesh come from Retribution. Nothing of the output may be published.
"""
import copy, hashlib, math, os, struct, sys, zlib
import numpy as np
import UnityPy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tyrm
from catalog import Catalog, write_catalog

UnityPy.config.FALLBACK_UNITY_VERSION = "6000.3.23f1"
NAME = "RealModel"
BASE = os.environ.get("DOW4_BASE", os.path.expanduser("~/dow4-test/game/Addressables/Base"))
T_PREFAB = "3074b60dffd8317c839e372301001b32.bundle"   # layouts of prefab parts; its choppaboy is the model for the component settings
T_PAINT = "e1a4fdbfdc93bc674f4b9ffe4b38181c.bundle"     # layout of the army painter's data and the unit material
T_DATA = "888f8d5656a5bcf315c9478d858dbf4a.bundle"      # layout of an AvatarMask
HEIGHT = 1.45                                            # as in the pack's mapping.json

crc = lambda s: zlib.crc32(s.encode()) & 0xFFFFFFFF
guid = lambda s: hashlib.md5(("dow4-real-model/" + s).encode()).hexdigest()
P = lambda i, f=0: {"m_FileID": f, "m_PathID": i}
V3 = lambda v: dict(zip("xyz", map(float, v)))
V4 = lambda v: dict(zip("xyzw", map(float, v)))


def xf(t=(0, 0, 0), q=(0, 0, 0, 1), s=(1, 1, 1)):
    return {"t": V3(t), "q": V4(q), "s": V3(s)}


def rotm(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def mat(t, q, s):
    m = np.eye(4); m[:3, :3] = rotm(q) * np.asarray(s); m[:3, 3] = t; return m


def sf_of(env):
    return [f for f in env.file.files.values() if hasattr(f, "externals")][0]


class Bundle:
    """a serialized file of our own: the layouts of a stock one, none of its objects"""

    def __init__(self):
        self.env = UnityPy.load(f"{BASE}/{T_PREFAB}"); self.sf = sf_of(self.env)
        self.stock = dict(self.sf.objects); self.proto = {}
        self.sf.objects.clear(); self.trees = {}
        ap = UnityPy.load(f"{BASE}/{T_PAINT}"); self.ap = sf_of(ap); self.keep = [ap]
        dt = UnityPy.load(f"{BASE}/{T_DATA}"); self.dt = sf_of(dt); self.keep.append(dt)
        self.sf.externals[:] = list(self.ap.externals[:2])       # 1 = the game's scripts, 2 = the bundle with its unit shader
        self.types, self.scripts = [], []
        self.cont, self.n = [], 0

    def layout(self, o, sf):
        k = (id(sf), o.type_id)
        if k not in self.proto:
            t = copy.copy(sf.types[o.type_id])
            if t.script_type_index >= 0:
                self.scripts.append(copy.copy(sf.script_types[t.script_type_index])); t.script_type_index = len(self.scripts) - 1
            self.types.append(t); self.proto[k] = len(self.types) - 1
        return self.proto[k]

    def add(self, name, src, sf, tree):
        i = struct.unpack("<q", hashlib.md5(("o/" + name).encode()).digest()[:8])[0]
        o = copy.copy(src); o.assets_file = self.sf; o.path_id = i; tid = self.layout(src, sf); o.type_id = tid; o.serialized_type = self.types[tid]
        self.sf.objects[i] = o; self.trees[i] = (o, tree); return i

    def expose(self, path, i, key, kind, members):
        self.cont.append((path, i, key, kind, members))

    def save(self, file, cab):
        ab = [o for o in self.stock.values() if o.type.name == "AssetBundle"][0]
        pre, cont = [], []
        for path, i, key, kind, mem in self.cont:
            cont.append((path, {"preloadIndex": len(pre), "preloadSize": len(mem), "asset": P(i)})); pre += mem
        t = ab.read_typetree()
        t.update(m_Name=NAME.lower() + ".bundle", m_AssetBundleName=NAME.lower() + ".bundle", m_PreloadTable=pre, m_Container=cont,
                 m_Dependencies=[e.path.split("/")[-1].lower() for e in self.sf.externals])
        o = copy.copy(ab); o.path_id = 1; o.type_id = self.layout(ab, self.sf0()); o.serialized_type = self.types[o.type_id]; self.sf.objects[1] = o; self.trees[1] = (o, t)
        self.sf.types[:] = self.types; self.sf.script_types[:] = self.scripts
        for o, t in self.trees.values():
            assert not t.get("m_StreamData", {}).get("path"), f"{t['m_Name']} points into a stock bundle"
            o.save_typetree(t)
        bf = self.env.file; f = self.sf; f.name = cab; bf.files.clear(); bf.files[cab] = f
        open(file, "wb").write(bf.save(packer="lz4"))

    def sf0(self):
        return self.sf


def first(sf, kind, name=None):
    for o in sf.objects.values() if isinstance(sf.objects, dict) else sf.objects:
        if o.type.name == kind and (name is None or o.peek_name() == name):
            return o
    raise KeyError((kind, name))


def main(near_f, far_f, out):
    near, far = tyrm.load(near_f), tyrm.load(far_f)
    K = HEIGHT / float(far["max"][1] - far["min"][1])
    b = Bundle(); st = b.stock
    pick = lambda kind, **kw: next(o for o in st.values() if o.type.name == kind)
    # the stock prefab: only its component settings are looked at
    ab = next(o for o in st.values() if o.type.name == "AssetBundle").read_typetree()
    root0 = next(v["asset"]["m_PathID"] for k, v in ab["m_Container"] if k.endswith("ork_choppaboy_choppa.prefab"))
    comp0 = {}
    for c in st[root0].read_typetree()["m_Component"]:
        comp0[st[c["component"]["m_PathID"]].type.name] = st[c["component"]["m_PathID"]]
    smr0 = None
    for o in st.values():
        if o.type.name == "SkinnedMeshRenderer" and not o.read_typetree()["m_Bones"]:
            g = st[o.read_typetree()["m_GameObject"]["m_PathID"]].read_typetree()
            if g["m_Name"] == "main": smr0 = o; break
    av0 = next(o for o in st.values() if o.type.name == "Avatar" and o.peek_name() == "ork_choppaboy_choppaAvatar")

    # ---- skeleton: "" , our joints, then leaves that carry the names the game's weapon and effect data ask for
    J = near["joints"]; names = [j[0] for j in J]
    LEAVES = {"root_JNT": "bip01", "spline03_JNT": "bip01 spine3", "att_L_hand": "bip01 l hand", "att_R_hand": "bip01 r hand", "eff_L_hand": "bip01 l hand",
              "eff_R_hand": "bip01 r hand", "eff_slugga": "bip01 r hand", "eff_casing_slugga": "bip01 r hand", "eff_burna": "bip01 r hand", "eff_burnafuel": "bip01 r hand",
              "L_custom_shoulderpauldron_JNT": "bip01 l clavicle", "aim_target": "skeleton_root"}
    node = [("", -1, "", xf())]
    rest = []
    for n, p, t, q, s in J:
        path = (node[p + 1][2] + "/" if p >= 0 else "") + n
        node.append((n, p + 1, path, xf(t * K, q, s))); rest.append(mat(t * K, q, s))
    for n, at in LEAVES.items():
        p = names.index(at) + 1; node.append((n, p, node[p][2] + "/" + n, xf()))
    world = []
    for i, (n, p, t, q, s) in enumerate(J): world.append(rest[i] if p < 0 else world[p] @ rest[i])
    wl = {n: world[names.index(at)] for n, at in LEAVES.items()}
    idx = {n[2]: i for i, n in enumerate(node)}
    skel = {"m_Node": [{"m_ParentId": n[1], "m_AxesId": -1} for n in node], "m_ID": [crc(n[2]) for n in node], "m_AxesArray": []}
    pose = {"m_X": [n[3] for n in node]}
    at = av0.read_typetree(); a = at["m_Avatar"]
    a["m_AvatarSkeleton"]["data"] = skel; a["m_AvatarSkeletonPose"]["data"] = pose; a["m_DefaultPose"]["data"] = copy.deepcopy(pose)
    a["m_SkeletonNameIDArray"] = [crc(n[0]) for n in node]
    a["m_RootMotionBoneIndex"] = -1; a["m_RootMotionBoneX"] = xf(); a["m_RootMotionSkeleton"]["data"] = {"m_Node": [], "m_ID": [], "m_AxesArray": []}
    a["m_RootMotionSkeletonIndexArray"] = []
    at["m_Name"] = "hormagauntAvatar"; at["m_TOS"] = [(crc(n[2]), n[2]) for n in node]; at["m_HumanDescription"]["m_RootMotionBoneName"] = ""
    at["m_AvatarSize"] = 4096 + len(node) * 160
    avatar = b.add("avatar", av0, b.sf, at)

    # ---- meshes
    mesh0 = pick("Mesh")
    def mesh(tag, m, joints):
        pos, nrm, uv, tri = m["pos"] * K, m["nrm"], m["uv"], np.concatenate([i for _, i in m["sub"]]).reshape(-1, 3)
        tan = tangents(pos, nrm, uv, tri)
        t = mesh0.read_typetree(); nj = len(joints); paths = [node[1 + names.index(j[0])][2] for j in joints]
        bind = m["bind"].copy(); bind[:, :3, 3] *= K
        s0 = np.concatenate([pos, nrm, tan], 1).astype("<f4").tobytes(); s1 = uv.astype("<f4").tobytes()
        w = np.zeros(len(pos), dtype=[("w", "<f4", 4), ("i", "<u4", 4)]); o = np.argsort(-m["jw"], 1)
        w["w"] = np.take_along_axis(m["jw"], o, 1); w["i"] = np.take_along_axis(m["ji"], o, 1); w["w"] /= w["w"].sum(1, keepdims=True)
        data = b"".join(x + b"\0" * (-len(x) % 16) for x in (s0, s1, w.tobytes()))
        ch = [{"stream": 0, "offset": 0, "format": 0, "dimension": 0} for _ in range(14)]
        for i, v in {0: (0, 0, 0, 3), 1: (0, 12, 0, 3), 2: (0, 24, 0, 4), 4: (1, 0, 0, 2), 12: (2, 0, 0, 4), 13: (2, 16, 10, 4)}.items(): ch[i] = dict(zip(("stream", "offset", "format", "dimension"), v))
        box = lambda p: {"m_Center": V3((p.min(0) + p.max(0)) / 2), "m_Extent": V3((p.max(0) - p.min(0)) / 2)}
        bb = []
        for j in range(nj):
            p = pos[((m["ji"] == j) & (m["jw"] > 0)).any(1)]
            if len(p): p = p @ bind[j][:3, :3].T + bind[j][:3, 3]
            bb.append({"m_Min": V3(p.min(0)), "m_Max": V3(p.max(0))} if len(p) else {"m_Min": V3([math.inf] * 3), "m_Max": V3([-math.inf] * 3)})
        ib = tri.astype("<u2").tobytes()
        t.update(m_Name=tag, m_SubMeshes=[{"firstByte": 0, "indexCount": tri.size, "topology": 0, "baseVertex": 0, "firstVertex": 0, "vertexCount": len(pos), "localAABB": box(pos)}],
                 m_BindPose=[{f"e{r}{c}": float(x[r][c]) for r in range(4) for c in range(4)} for x in bind], m_BoneNameHashes=[crc(p) for p in paths],
                 m_RootBoneNameHash=crc(node[idx_of("root_JNT")][2]), m_BonesAABB=bb, m_IndexFormat=0, m_IndexBuffer=list(ib), m_LocalAABB=box(pos), m_MeshUsageFlags=1)
        t["m_VertexData"].update(m_VertexCount=len(pos), m_Channels=ch, m_DataSize=data)
        t["m_StreamData"] = {"offset": 0, "size": 0, "path": ""}      # else the vertices are fetched from the stock bundle's .resS and nothing is drawn
        t["m_MeshLodInfo"] = {"m_LodSelectionCurve": {"m_LodSlope": 0.0, "m_LodBias": 0.0}, "m_NumLevels": 1, "m_SubMeshes": [{"m_Levels": [{"m_IndexStart": 0, "m_IndexCount": 0}]}]}
        return t, pos, tri
    idx_of = lambda n: [x[0] for x in node].index(n)
    made = {}
    for tag, m in (("near", near), ("far", far)):
        t, pos, tri = mesh("hormagaunt_" + tag, m, m["joints"])
        sk = b.add("mesh/" + tag, mesh0, b.sf, t)
        # the painter draws its layers on the unfolded model: one part for each of its layers, all the same triangles
        t2 = copy.deepcopy(t); t2["m_Name"] += "_paint"; t2["m_SubMeshes"] = [copy.deepcopy(t["m_SubMeshes"][0]) for _ in range(32)]; t2["m_MeshLodInfo"]["m_SubMeshes"] *= 32
        made[tag] = (sk, b.add("paintmesh/" + tag, mesh0, b.sf, t2), pos)
    rb = np.linalg.inv(wl["root_JNT"]); allp = np.concatenate([made["near"][2], made["far"][2]]) @ rb[:3, :3].T + rb[:3, 3]
    c, e = (allp.min(0) + allp.max(0)) / 2, (allp.max(0) - allp.min(0)) / 2 * 1.25 + 0.15
    bounds = {"m_Center": V3(c), "m_Extent": V3(e)}

    # ---- pictures, material, painter data
    tex0 = first(b.ap, "Texture2D"); mat0 = first(b.ap, "Material"); ap0 = first(b.ap, "MonoBehaviour")
    def tex(tag, dds, srgb):
        t = tex0.read_typetree(); h, w = struct.unpack_from("<II", dds, 12); mips = struct.unpack_from("<I", dds, 28)[0]; raw = dds[128:]
        t.update(m_Name=tag, m_Width=w, m_Height=h, m_CompleteImageSize=len(raw), m_TextureFormat={b"DXT1": 10, b"DXT5": 12}[dds[84:88]], m_MipCount=mips, m_ColorSpace=int(srgb),
                 m_StreamData={"offset": 0, "size": 0, "path": ""}, m_MipmapLimitGroupName="", m_IsReadable=False)
        t["image data"] = raw; return b.add("tex/" + tag, tex0, b.ap, t)
    def flat(tag, rgba):
        t = tex0.read_typetree(); raw = bytes(rgba) * 16
        t.update(m_Name=tag, m_Width=4, m_Height=4, m_CompleteImageSize=64, m_TextureFormat=4, m_MipCount=1, m_ColorSpace=0, m_StreamData={"offset": 0, "size": 0, "path": ""}, m_MipmapLimitGroupName="")
        t["image data"] = raw; return b.add("tex/" + tag, tex0, b.ap, t)
    mats = {}
    region, effect, data0 = flat("region", (0, 0, 0, 0)), flat("effect", (0, 0, 0, 0)), flat("meshdata", (128, 128, 128, 255))
    # ARMY=1: where the scheme's colours go. Red = part of the body, green = kind of material (each 0..31), the lookup = which parts have a material.
    # For the archetype ork_boy the game paints part 0, material 26 in the primary colour and part 1, material 29 in the secondary one; 31/31 stays as it is.
    def regions(tag, file, dds):
        from PIL import Image; import io, gzip
        pic = np.asarray(Image.open(io.BytesIO(dds)).convert("RGB").resize((256, 256)), float)
        if file.endswith(".paint"): sh = Image.open(io.BytesIO(gzip.open(file).read()[8:])).convert("RGB")
        else:
            sh = Image.open(file).convert("RGB"); c = np.asarray(Image.open(file.replace("share.png", "color.png")).convert("RGB").resize((256, 256)), float)
            if np.abs(c[::-1] - pic).mean() < np.abs(c - pic).mean(): sh = sh.transpose(Image.FLIP_TOP_BOTTOM)
        h = np.asarray(sh.resize((1024, 1024)), float); o = np.zeros((1024, 1024, 4), np.uint8); o[...] = (255, 255, 0, 255); k = h.max(-1) > 40
        o[k & (h[..., 0] >= h[..., 1])] = (0, round(26 * 255 / 31), 0, 255); o[k & (h[..., 1] > h[..., 0])] = (round(255 / 31), round(29 * 255 / 31), 0, 255)
        t = tex0.read_typetree(); ids = next(x for x in b.ap.objects.values() if x.type.name == "Texture2D" and x.read_typetree()["m_Name"].endswith("_APid")).read_typetree()
        t.update(m_Name=tag + "_region", m_Width=1024, m_Height=1024, m_CompleteImageSize=o.size, m_TextureFormat=4, m_MipCount=1, m_ColorSpace=0, m_TextureSettings={**ids["m_TextureSettings"], "m_FilterMode": 0},
                 m_StreamData={"offset": 0, "size": 0, "path": ""}, m_MipmapLimitGroupName="")
        t["image data"] = o.tobytes(); return b.add("tex/region_" + tag, tex0, b.ap, t)
    army = os.environ.get("ARMY") == "1"; lookup = [0] * 32
    if army: lookup[26], lookup[29], lookup[31] = 1, 2, -(1 << 31)
    shares = {"near": os.path.expanduser("~/.local/share/dow4-nids/hormagaunt~near/share.png"), "far": sys.argv[2].replace(".tyrm", ".paint")}
    for tag, m in (("near", near), ("far", far)):
        reg = regions(tag, shares[tag], m["tex"][0][1]) if army else region
        col = tex(tag + "_color", m["tex"][0][1], True); nor, msk = (tex(tag + n, m["tex"][i][1], False) for n, i in zip(("_normal", "_mask"), m["maps"][0]))
        mt = mat0.read_typetree(); mt["m_Name"] = "hormagaunt_" + tag
        for k, v in mt["m_SavedProperties"]["m_TexEnvs"]:
            v["m_Texture"] = P({"_BaseColorMap": col, "_NormalMap": nor, "_MaskMap": msk}[k]) if k in ("_BaseColorMap", "_NormalMap", "_MaskMap") else v["m_Texture"]
        mi = mats[tag] = b.add("material/" + tag, mat0, b.ap, mt)
        d = ap0.read_typetree(); d.update(m_Name="hormagaunt_" + tag, _effectMaskTexture=P(effect), _regionMaskTexture=P(reg), _meshDataTexture=P(data0), _regionMaskLookup=lookup, _material=P(mi), _mesh=P(made[tag][1]))
        i = b.add("painter/" + tag, ap0, b.ap, d)
        b.expose(f"{NAME}/hormagaunt_{tag}.asset", i, guid("painter/" + tag), "paint", [P(x) for x in (i, mi, col, nor, msk, reg, effect, data0, made[tag][1])] +
                 [P(ap0.read_typetree()["m_Script"]["m_PathID"], 1), P(mt["m_Shader"]["m_PathID"], 2)] + [P(v["m_Texture"]["m_PathID"], 2) for _, v in mt["m_SavedProperties"]["m_TexEnvs"] if v["m_Texture"]["m_FileID"] == 2])

    # ---- prefabs
    go0, tr0 = pick("GameObject"), pick("Transform")
    def go(tag, name, comps, father=0, t=(0, 0, 0), q=(0, 0, 0, 1)):
        g = go0.read_typetree(); tt = tr0.read_typetree(); gi, ti = (struct.unpack("<q", hashlib.md5(f"o/{tag}/{x}".encode()).digest()[:8])[0] for x in ("go", "tr"))
        ids = []
        for cn, src, sf, tree in comps:
            tree = copy.deepcopy(tree); tree["m_GameObject"] = P(gi); ids.append(b.add(f"{tag}/{cn}", src, sf, tree))
        tt.update(m_GameObject=P(gi), m_LocalPosition=V3(t), m_LocalRotation=V4(q), m_LocalScale=V3((1, 1, 1)), m_Children=[], m_Father=P(father))
        g.update(m_Component=[{"component": P(x)} for x in [ti] + ids], m_Layer=0, m_Name=name, m_Tag=0, m_IsActive=True)
        assert b.add(f"{tag}/go", go0, b.sf, g) == gi and b.add(f"{tag}/tr", tr0, b.sf, tt) == ti
        if father: b.trees[father][1]["m_Children"].append(P(ti))
        return gi, ti, ids
    for tag in ("near", "far"):
        s = smr0.read_typetree(); s.update(m_Mesh=P(made[tag][0]), m_RootBone=P(0), m_AABB=bounds, m_Materials=[P(0)], m_Bones=[])
        gi, ti, ids = go("lod/" + tag, "hormagaunt_main_" + tag, [("smr", smr0, b.sf, s)])
        b.expose(f"{NAME}/hormagaunt_main_{tag}.prefab", gi, guid("lod/" + tag), "go", [P(x) for x in (gi, ti, *ids, made[tag][0])])
    def prefab(tag, name):
        an = comp0["Animator"].read_typetree(); an["m_Avatar"] = P(avatar)
        cap = comp0["CapsuleCollider"].read_typetree(); cap.update(m_Height=HEIGHT, m_Radius=0.45, m_Center=V3((0, HEIGHT / 2, 0)))
        lod = comp0["MonoBehaviour"].read_typetree()
        gi, ti, ids = go(tag, name, [("animator", comp0["Animator"], b.sf, an), ("body", comp0["Rigidbody"], b.sf, comp0["Rigidbody"].read_typetree()), ("capsule", comp0["CapsuleCollider"], b.sf, cap), ("lod", comp0["MonoBehaviour"], b.sf, lod)])
        mem, rootj = [gi, ti, *ids], 0
        for n in LEAVES:
            m4 = wl[n]; r = m4[:3, :3]; cg, ct, _ = go(f"{tag}/{n}", n, [], ti, m4[:3, 3], quat(r)); mem += [cg, ct]; rootj = ct if n == "root_JNT" else rootj
        s = smr0.read_typetree(); s.update(m_Mesh=P(0), m_RootBone=P(rootj), m_AABB=bounds, m_Materials=[P(0)], m_Bones=[])
        mg, mtf, (sm,) = go(f"{tag}/main", "main", [("smr", smr0, b.sf, s)], ti); mem += [mg, mtf, sm]
        ref = lambda g, **k: dict(m_AssetGUID=g, m_SubObjectName="", m_SubObjectType="", **k)
        lv = ["near"] * 4 + ["far"] * 2
        b.trees[ids[3]][1]["_entries"] = [{"_renderer": P(sm), "_prefabs": [ref(guid("lod/" + x)) for x in lv], "_materials": [ref(guid("painter/" + x), _lod=3 if x == "far" else 0, _byteSize=0) for x in lv]}]
        b.expose(f"{NAME}/{name}.prefab", gi, guid(tag), "go", [P(x) for x in mem + [avatar]] + [P(lod["m_Script"]["m_PathID"], 1)])
    prefab("prefab", "hormagaunt"); prefab("corpse", "hormagaunt_corpse")

    # ---- clips
    clip0 = pick("AnimationClip")
    fj = [j[0] for j in far["joints"]]; keys = [(i, node[1 + names.index(n)][2]) for i, n in enumerate(fj)]
    def clip(tag, arr, fps, loop):
        nf = len(arr); arr = arr.astype("f8").copy(); arr[:, :, :3] *= K
        q = arr[:, :, 3:7]; q /= np.linalg.norm(q, axis=2, keepdims=True)
        for f in range(1, nf): q[f] *= np.where((q[f] * q[f - 1]).sum(1) < 0, -1, 1)[:, None]
        cur = np.concatenate([arr[:, :, :3].reshape(nf, -1), q.reshape(nf, -1)], 1).astype("<f4")
        bind = [{"path": crc(p), "attribute": at, "script": P(0), "typeID": 4, "customType": 0, "isPPtrCurve": 0, "isIntCurve": 0, "isSerializeReferenceCurve": 0} for at in (1, 2) for _, p in keys]
        t = clip0.read_typetree(); m = t["m_MuscleClip"]; cl = m["m_Clip"]["data"]
        cl["m_StreamedClip"].update(data=[], curveCount=0); cl["m_ConstantClip"]["data"] = []
        cl["m_DenseClip"].update(m_FrameCount=nf, m_CurveCount=cur.shape[1], m_SampleRate=float(fps), m_BeginTime=0.0, m_SampleArray=cur.reshape(-1).tolist())
        m.update(m_StartTime=0.0, m_StopTime=(nf - 1) / fps, m_LoopTime=bool(loop), m_LoopBlend=False, m_IndexArray=[-1] * len(m["m_IndexArray"]),
                 m_ValueArrayDelta=[{"m_Start": float(x), "m_Stop": float(y)} for x, y in zip(cur[0], cur[-1])], m_ValueArrayReferencePose=[])
        for k in ("m_StartX", "m_StopX"): m[k] = xf()
        t.update(m_Name=tag, m_SampleRate=float(fps), m_MuscleClipSize=cur.size * 4 + cur.shape[1] * 8 + 8192, m_Events=[], m_HasGenericRootTransform=False, m_HasMotionFloatCurves=False)
        t["m_ClipBindingConstant"].update(genericBindings=bind, pptrCurveMapping=[])
        i = b.add("clip/" + tag, clip0, b.sf, t); b.expose(f"{NAME}/{tag}.anim", i, guid("clip/" + tag), "clip", [P(i)])
    for n, (fps, loop, arr) in far["clips"].items():
        tag = n.split("/")[-1]; clip(tag, arr, fps, loop)
        if tag.startswith("die_"): clip(tag + "_lie", np.repeat(arr[-1:], 31, 0), fps, False)

    i1 = far["clips"]["melee_blade/idle_stand_01"]; clip("pause", i1[2][:5], i1[0], False)
    # ---- the bodies that stay: a still mesh in the last pose of each way to die
    for n, (fps, loop, arr) in far["clips"].items():
        if "/die_" not in n: continue
        tag = n.split("/")[-1]; W = []
        for i, j in enumerate(far["joints"]): l = mat(arr[-1, i, :3] * K, arr[-1, i, 3:7], arr[-1, i, 7:]); W.append(l if j[1] < 0 else W[j[1]] @ l)
        bind = far["bind"].copy(); bind[:, :3, 3] *= K; S = np.array(W) @ bind; B = np.einsum("vk,vkab->vab", far["jw"] / far["jw"].sum(1, keepdims=True), S[far["ji"]])
        lie = dict(far, pos=(np.einsum("vab,vb->va", B[:, :3, :3], far["pos"] * K) + B[:, :3, 3]) / K, nrm=np.einsum("vab,vb->va", B[:, :3, :3], far["nrm"]))
        lie["nrm"] = (lie["nrm"] / np.linalg.norm(lie["nrm"], axis=1, keepdims=True)).astype("f4"); lie["pos"] = lie["pos"].astype("f4")
        t, pos, _ = mesh("hormagaunt_" + tag, lie, far["joints"]); t.update(m_BindPose=[], m_BoneNameHashes=[], m_BonesAABB=[], m_RootBoneNameHash=0)
        t["m_VertexData"]["m_Channels"][12:14] = [{"stream": 0, "offset": 0, "format": 0, "dimension": 0}] * 2
        t["m_VertexData"]["m_DataSize"] = t["m_VertexData"]["m_DataSize"][:-len(pos) * 32 - (-len(pos) * 32 % 16)]
        me = b.add("mesh/" + tag, mesh0, b.sf, t); mf0, mr0 = pick("MeshFilter"), pick("MeshRenderer"); mr = mr0.read_typetree(); mr.update(m_Materials=[P(mats["far"])], m_RenderingLayerMask=512, m_Enabled=True, m_CastShadows=1, m_ReceiveShadows=1)
        gi, ti, ids = go("lying/" + tag, "hormagaunt_" + tag, [("mf", mf0, b.sf, dict(mf0.read_typetree(), m_Mesh=P(me))), ("mr", mr0, b.sf, mr)])
        b.expose(f"{NAME}/hormagaunt_{tag}.prefab", gi, guid("lying/" + tag), "lying", [P(x) for x in (gi, ti, *ids, me)])

    # ---- mask of the fighting layer: every joint
    mk0 = first(b.dt, "AvatarMask"); mk = mk0.read_typetree(); mk.update(m_Name="mask_hormagaunt", m_Elements=[{"m_Path": n[2], "m_Weight": 1.0} for n in node])
    i = b.add("mask", mk0, b.dt, mk); b.expose(f"{NAME}/mask.mask", i, guid("mask"), "mask", [P(i)])

    d = f"{out}/{NAME}"; os.makedirs(d, exist_ok=True); cab = "CAB-" + guid("cab"); file = f"{d}/{NAME.lower()}.bundle"
    b.save(file, cab)
    write_catalog(f"{d}/catalog_{NAME.lower()}.bin", NAME, Catalog(f"{BASE}/catalog_base.bin"), file,
                  [(p, k, kind) for p, _, k, kind, _ in b.cont], {k: ["0bcc15acd4fb602ee8e3afc75bc88b60.bundle", "8e1919263e32f7182fedd1b23b9e2867.bundle"] for k in ("paint", "lying")}, ["8e1919263e32f7182fedd1b23b9e2867.bundle"],
                  ap0.read_typetree()["_library"]["m_AssetGUID"])
    print(len(b.sf.objects), "objects", os.path.getsize(file) // 1024, "KB, scale", round(K, 4))
    for p, _, k, kind, _ in b.cont: print(k, kind, p)


def quat(r):
    t = np.trace(r)
    if t > 0: s = math.sqrt(t + 1) * 2; q = ((r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s, s / 4)
    else:
        i = int(np.argmax(np.diag(r))); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(1 + r[i, i] - r[j, j] - r[k, k]) * 2; q = [0] * 4
        q[i] = s / 4; q[j] = (r[j, i] + r[i, j]) / s; q[k] = (r[k, i] + r[i, k]) / s; q[3] = (r[k, j] - r[j, k]) / s
    return np.array(q) / np.linalg.norm(q)


def tangents(p, n, uv, tri):
    e1, e2 = p[tri[:, 1]] - p[tri[:, 0]], p[tri[:, 2]] - p[tri[:, 0]]; d1, d2 = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; r = np.where(np.abs(r) < 1e-12, 1e-12, r)[:, None]
    s, t = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / r, (e2 * d1[:, :1] - e1 * d2[:, :1]) / r
    S, T = np.zeros_like(p, dtype="f8"), np.zeros_like(p, dtype="f8")
    for k in range(3): np.add.at(S, tri[:, k], s); np.add.at(T, tri[:, k], t)
    x = S - n * (S * n).sum(1, keepdims=True); l = np.linalg.norm(x, axis=1, keepdims=True); x = np.where(l < 1e-9, [1.0, 0, 0], x / np.maximum(l, 1e-9))
    return np.concatenate([x, np.where((np.cross(n, x) * T).sum(1, keepdims=True) < 0, -1.0, 1.0)], 1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
