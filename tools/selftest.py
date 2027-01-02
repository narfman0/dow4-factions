#!/usr/bin/env python3
"""Checks of the art tools on tiny made-up inputs: no game art, no Blender, nothing outside a temp folder.

    selftest.py [-v]

Covers ua_select.py (name lists, shadow copies, "export everything" warnings, clip lists), whm_info.py (on a
model file written here), draft_art.py (job files, derived clips, extra keys, name checks), pack_convert.sh
(stamps, job files, warning counts, dry run; with a stand-in converter), glb2tyrm.py and pack_models.py (on a GLB
written here; needs numpy), pack_audio.py --list and its file kinds (plus the real decoder on made-up silence when
vgmstream-cli and ffmpeg are there), pack_check.py, glb_black.py (on GLBs written here) and the converter's bake
(ua_bake.py, in Blender on a made-up scene when /usr/bin/blender is there; BLENDER_TEST names another Blender,
NO_BLENDER_TEST=1 leaves it out). Exit code 1 when a check fails.
"""
import contextlib
import gzip
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ua_select  # noqa: E402
import whm_info  # noqa: E402

VERBOSE = "-v" in sys.argv
FAILED = []
COUNT = [0]


def check(what, ok, detail=""):
    COUNT[0] += 1
    if not ok:
        FAILED.append(what)
    if VERBOSE or not ok:
        print(("ok   " if ok else "FAIL ") + what + (f"   [{detail}]" if not ok and str(detail) else ""))


def run(cmd, env=None, cwd=None):
    e = dict(os.environ)
    e.update(env or {})
    r = subprocess.run(cmd, capture_output=True, text=True, env=e, cwd=cwd)
    return r.returncode, r.stdout + r.stderr


# ---------------------------------------------------------------- made-up files
def chunk(kind, cid, name, body, ver=1):
    n = name.encode("latin1")
    return kind + cid + struct.pack("<3I", ver, len(body), len(n)) + n + body


def lstr(s):
    b = s.encode("latin1")
    return struct.pack("<i", len(b)) + b


def write_whm(path, meshes, anims, elsewhere=(), cameras=(), anim_cameras=None):
    """meshes: {name: [(x, up, z), ...]}; anims: {name: {mesh: visible value}}; elsewhere: [(mesh, other file)];
    cameras: the model's own camera names; anim_cameras: {animation: [camera names it moves]}."""
    msgr = b""
    pairs = list(meshes.items()) if isinstance(meshes, dict) else list(meshes)   # a list may repeat a name
    meshes = dict(pairs)
    for name, verts in pairs:
        body = b"\0" * 13 + struct.pack("<i", 0) + struct.pack("<ii", len(verts), 2)
        for v in verts:
            body += struct.pack("<3f", *v)
        msgr += chunk(b"FOLD", b"MSLC", name, chunk(b"DATA", b"DATA", "", body, 2))
    listing = struct.pack("<i", len(pairs) + len(elsewhere))
    for name, _verts in pairs:
        listing += lstr(name) + lstr("") + struct.pack("<i", -1)
    for name, other in elsewhere:
        listing += lstr(name) + lstr(other) + struct.pack("<i", -1)
    msgr += chunk(b"DATA", b"DATA", "", listing)
    rsgm = chunk(b"FOLD", b"MSGR", "", msgr)
    for name, vis in anims.items():
        body = struct.pack("<if", 30, 1.0) + struct.pack("<i", 0) + struct.pack("<i", len(vis))
        for mesh, value in vis.items():
            body += lstr(mesh) + struct.pack("<i", 2) + b"\0" * 8 + struct.pack("<i", 1) + b"\0" * 4 + struct.pack("<f", value)
        if anim_cameras is not None:
            moved = anim_cameras.get(name, [])
            body += struct.pack("<i", len(moved))
            for cam in moved:
                body += lstr(cam) + struct.pack("<i", 1) + b"\0" * 16 + struct.pack("<i", 2) + b"\0" * 40
        rsgm += chunk(b"FOLD", b"ANIM", name, chunk(b"DATA", b"DATA", name, body, 2), 3)
    if cameras:
        rsgm += chunk(b"DATA", b"CAMS", "", struct.pack("<i", len(cameras)) + b"".join(lstr(c) + b"\0" * 52 for c in cameras))
    data = b"Relic Chunky\r\n\x1a\0" + struct.pack("<II", 1, 1)
    data += chunk(b"DATA", b"FBIF", "FileBurnInfo", b"\0" * 8) + chunk(b"FOLD", b"RSGM", "model", rsgm, 3)
    with open(path, "wb") as f:
        f.write(data)


def write_glb(path, clips=("IDLE_1", "Run", "die")):
    """Two joints, one skinned triangle 2 units tall, one vertex no triangle uses 100 units up, some clips."""
    buf = b""
    views, accs = [], []

    def acc(fmt, rows, ctype, atype):
        nonlocal buf
        raw = b"".join(struct.pack("<" + fmt, *r) for r in rows)
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw)})
        buf += raw + b"\0" * (-len(raw) % 4)
        a = {"bufferView": len(views) - 1, "componentType": ctype, "count": len(rows), "type": atype}
        if atype == "VEC3":
            a["min"] = [min(r[i] for r in rows) for i in range(3)]
            a["max"] = [max(r[i] for r in rows) for i in range(3)]
        accs.append(a)
        return len(accs) - 1

    pos = acc("3f", [(0, 0, 0), (1, 0, 0), (0, 2, 0), (0, 100, 0)], 5126, "VEC3")
    nrm = acc("3f", [(0, 0, 1)] * 4, 5126, "VEC3")
    uv = acc("2f", [(0, 0), (1, 0), (0, 1), (0, 0)], 5126, "VEC2")
    jnt = acc("4H", [(0, 0, 0, 0), (0, 0, 0, 0), (1, 0, 0, 0), (1, 0, 0, 0)], 5123, "VEC4")
    wgt = acc("4f", [(1, 0, 0, 0)] * 4, 5126, "VEC4")
    idx = acc("H", [(0,), (1,), (2,)], 5123, "SCALAR")
    ibm = acc("16f", [(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1)] * 2, 5126, "MAT4")
    times = acc("f", [(0.0,), (1.0,)], 5126, "SCALAR")
    move = acc("3f", [(0, 1, 0), (0, 1.5, 0)], 5126, "VEC3")
    anims = [{"name": c, "samplers": [{"input": times, "output": move, "interpolation": "LINEAR"}],
              "channels": [{"sampler": 0, "target": {"node": 1, "path": "translation"}}]} for c in clips]
    js = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0, 2]}],
          "nodes": [{"name": "root", "children": [1]}, {"name": "tip", "translation": [0, 1, 0]},
                    {"name": "body", "mesh": 0, "skin": 0}],
          "meshes": [{"primitives": [{"attributes": {"POSITION": pos, "NORMAL": nrm, "TEXCOORD_0": uv,
                                                    "JOINTS_0": jnt, "WEIGHTS_0": wgt}, "indices": idx}]}],
          "skins": [{"joints": [0, 1], "inverseBindMatrices": ibm}],
          "animations": anims, "accessors": accs, "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    j = json.dumps(js).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(buf), 0x004E4942) + buf)


def read_tyrm(path):
    """Clips and bounds of a .tyrm (format in glb2tyrm.py)."""
    d = gzip.open(path, "rb").read()
    p = 8

    def u32():
        nonlocal p
        v = struct.unpack_from("<I", d, p)[0]
        p += 4
        return v

    def rstr():
        nonlocal p
        n = struct.unpack_from("<H", d, p)[0]
        s = d[p + 2:p + 2 + n].decode()
        p += 2 + n
        return s

    nj = u32()
    for _ in range(nj):
        rstr()
        p += 4 + 40
    for _ in range(u32()):
        rstr()
        p += 4 + struct.unpack_from("<I", d, p)[0]
    nv = u32()
    p += nv * (12 + 12 + 8 + 8 + 16) + nj * 64
    for _ in range(u32()):
        p += 4
        p += 4 + struct.unpack_from("<I", d, p)[0] * 4
    bounds = struct.unpack_from("<6f", d, p)
    p += 24
    clips = []
    for _ in range(u32()):
        name = rstr()
        fps, nf, loop = struct.unpack_from("<fIB", d, p)
        p += 9 + nf * nj * 40
        clips.append((name, nf, loop))
    return {"bounds": bounds, "clips": clips, "joints": nj, "verts": nv}


# ---------------------------------------------------------------- ua_select
def test_select():
    rows = [("Body", "Body", 100), ("wych cult arena", "wych cult arena", 50), ("merged material-[a,b]", "m", 30),
            ("Body_shadow", "Body_shadow", 100), ("non_shadow", "non_shadow", 40), ("flag", "flag", 10)]
    r = ua_select.select_meshes(rows, set(), ["Body", "wych cult arena", "merged material-[a,b]"], None, True, False)
    check("show: names with spaces and commas select their meshes", r["hidden"] == {3, 4, 5} and not r["warns"], r)
    r = ua_select.select_meshes(rows, set(), ["body", "nope"], None, True, False)
    check("show: a name differing in case still matches, with a note", 0 not in r["hidden"] and any("ignoring case" in n for n in r["notes"]), r)
    check("show: a name not in the model is a warning", any("show names not in the model: nope" in w for w in r["warns"]), r)
    r = ua_select.select_meshes(rows, set(), ["nope"], None, True, False)
    check("show: matching nothing is a warning", any("show matched no mesh" in w for w in r["warns"]), r)
    r = ua_select.select_meshes(rows, set(), ua_select.split_csv("BODY,flag"), None, False, False)
    check("--show a,b: lower-cased comparison as before", r["hidden"] == {1, 2, 3, 4} and not r["warns"], r)
    r = ua_select.select_meshes(rows, set(), None, ["flag"], False, True)
    check("hide: everything but the list, shadow copy left out too", r["hidden"] == {3, 5} and r["shadows"] == {3}, r)
    check("shadow copy: only a mesh named after another mesh (non_shadow stays)", 4 not in r["hidden"])
    r = ua_select.select_meshes(rows, set(), ["Body", "Body_shadow"], None, True, False)
    check("shadow copy: kept when a show list names it", r["hidden"] == {1, 2, 4, 5} and not r["shadows"], r)
    r = ua_select.select_meshes(rows, set(), None, ["nope"], False, True)
    check("hide: matching nothing is a warning", any("hide matched no mesh" in w for w in r["warns"]), r)
    r = ua_select.select_meshes(rows, set(), None, ua_select.split_csv("none"), False, False)
    check("--hide none: every mesh, no warning", r["hidden"] == {3} and not r["warns"], r)
    r = ua_select.select_meshes(rows, set(), None, [], False, True)
    check('"hide": []: every mesh, no warning', r["hidden"] == {3} and not r["warns"], r)
    r = ua_select.select_meshes(rows, {"flag"}, None, None)
    check("default look: hides what the animations hide", r["hidden"] == {3, 5} and not r["warns"], r)
    r = ua_select.select_meshes(rows, {"body", "wych cult arena", "m", "non_shadow"}, None, None)
    check("default look under a quarter of the triangles: everything exported, with a warning",
          r["hidden"] == {3} and any("every mesh is exported" in w for w in r["warns"]), r)
    r = ua_select.select_meshes([("a", "a", 10), ("a_shadow.001", "a_shadow.001", 10)], set(), None, None)
    check("shadow copy: Blender's .001 numbering", r["hidden"] == {1}, r)

    have = ["idle_1", "IDLE_2", "melee 2", "die"]
    check("clips: job names are whole strings", ua_select.select_clips(have, ["melee 2", "idle_1"], True) == (["idle_1", "melee 2"], []))
    check("clips: a missing name is reported", ua_select.select_clips(have, ["idle_1", "run"], True) == (["idle_1"], ["run"]))
    check("clips: [] exports none", ua_select.select_clips(have, [], True) == ([], []))
    check("clips: --clips none exports none, no missing name", ua_select.select_clips(have, ["none"], False) == ([], []))
    check("clips: --clips a,b lower-cased as before", ua_select.select_clips(have, ["idle_2", "DIE"], False) == (["IDLE_2", "die"], []))
    check("clips: a clip really called none is kept", ua_select.select_clips(["none"], ["none"], False) == (["none"], []))


def test_black():
    try:
        import numpy as np
    except ImportError:
        print("skip black-bake check (no numpy in this python)")
        return
    px = np.zeros((8, 8, 4), np.float32)
    check("black bake: an empty bake is black", ua_select.black_share(px) == 1.0)
    px[:4, :, 3] = 1.0
    check("black bake: written pixels all black", ua_select.black_share(px) == 1.0)
    px[:4, :, :3] = 0.3
    check("black bake: a coloured island on a cleared picture is not black", ua_select.black_share(px) == 0.0)
    px[0, 0, :3] = 0.0
    check("black bake: share counts written pixels only", abs(ua_select.black_share(px) - 1 / 32) < 1e-6)


# ---------------------------------------------------------------- ua_convert.py sections, with stand-ins for Blender
def section(name):
    src = open(os.path.join(HERE, "ua_convert.py")).read()
    start = src.index("# ---- " + name)
    end = src.index("\n# ---- ", start + 10) if "\n# ---- " in src[start + 10:] else len(src)
    return src[start:end]


class Obj:
    def __init__(self, name, tris=10):
        self.name = name
        self.data = types.SimpleNamespace(name=name)
        self.tris = tris


def convert_env(opts, job, meshes, anims):
    out = []
    env = {"opts": opts, "job": job, "ua_select": ua_select, "meshes": meshes, "anims": anims, "whe": None,
           "anim_names": {a["name"] for a in anims}, "hidden_default": set(), "messages": [],
           "tri_count": lambda objs: sum(o.tris for o in objs), "warn": out.append}
    return env, out


def test_convert_sections():
    meshes = [Obj("Hull", 100), Obj("the r leg", 30), Obj("Hull_shadow", 100), Obj("spare gun", 20)]
    anims = [{"name": "idle", "mesh_visibility": {"spare gun": {"force_invisible": True, "alpha0": None}}},
             {"name": "vis_gun", "mesh_visibility": {"spare gun": {"force_invisible": False, "alpha0": None}}}]
    code = section("mesh selection")
    env, warns = convert_env({}, {"show": ["Hull", "the r leg"]}, meshes, anims)
    exec(code, env)
    check("ua_convert: job show list", env["hidden_objs"] == {"Hull_shadow", "spare gun"} and not warns, (env["hidden_objs"], warns))
    check("ua_convert: report names the list", env["default_vis"] == "show:Hull | the r leg", env["default_vis"])
    env, warns = convert_env({"--show": "hull,the"}, {}, meshes, anims)
    exec(code, env)
    check("ua_convert: --show comma list still works and warns about the name it cannot hold",
          env["hidden_objs"] == {"the r leg", "Hull_shadow", "spare gun"} and len(warns) == 1 and "the" in warns[0], warns)
    env, warns = convert_env({}, {"vis": ["vis_gun", "vis_nope"]}, meshes, anims)
    env["hidden_default"] = {"spare gun"}
    exec(code, env)
    check("ua_convert: job vis list shows its meshes and warns about an unknown animation",
          env["hidden_objs"] == {"Hull_shadow"} and len(warns) == 1 and "vis_nope" in warns[0], (env["hidden_objs"], warns))
    env, warns = convert_env({}, {}, meshes, anims)
    env["hidden_default"] = {"hull", "the r leg"}
    exec(code, env)
    check("ua_convert: wrong default look is exported whole and warned about",
          env["hidden_objs"] == {"Hull_shadow"} and len(warns) == 1, (env["hidden_objs"], warns))
    check("ua_convert: shadow copies stay out of the _allparts set", env["shadow_objs"] == {"Hull_shadow"})

    class Actions(list):
        def remove(self, a):
            list.remove(self, a)

    def clips(opts, job):
        acts = Actions(types.SimpleNamespace(name=n, use_fake_user=False) for n in ("idle", "Melee 2", "die"))
        env, warns = convert_env(opts, job, meshes, anims)
        env["bpy"] = types.SimpleNamespace(data=types.SimpleNamespace(actions=acts))
        exec(section("clip selection").split("\ndef export(")[0], env)
        return [a.name for a in acts], env["clips_kept"], warns

    left, kept, warns = clips({}, {"clips": ["Melee 2", "run"]})
    check("ua_convert: job clips keep whole names and warn about a missing one", left == ["Melee 2"] and len(warns) == 1 and "run" in warns[0], (left, warns))
    left, kept, warns = clips({}, {"clips": []})
    check('ua_convert: "clips": [] removes every animation without a warning', left == [] and kept == [] and not warns, (left, warns))
    left, kept, warns = clips({"--clips": "none"}, {})
    check("ua_convert: --clips none does the same", left == [] and kept == [] and not warns, (left, warns))
    left, kept, warns = clips({}, {})
    check("ua_convert: no clip option keeps every animation", len(left) == 3 and kept is None and not warns)
    left, kept, warns = clips({"--clips": "IDLE,die"}, {})
    check("ua_convert: --clips a,b as before", left == ["idle", "die"] and not warns, (left, warns))


def test_shared_materials():
    """ua_convert.py: a mesh that names a shared material the file does not list gets it from the game's files; an unknown name stays without."""
    class Loader:
        def __init__(self):
            self.created_materials = {"art/a": "A"}
            self.layout = types.SimpleNamespace(find={"art/b.rsh": "file b"}.get)
            self.read = []

        def load_rsh(self, reader, path):
            self.read.append(path)
            self.created_materials[path] = reader.upper()

        def CH_FOLDMSLC(self, names):
            return [self.created_materials.get(n) for n in names]

    exec(section("shared materials a model uses but does not list"), {"importer": types.SimpleNamespace(WhmLoader=Loader, open_reader=lambda d: d)})
    ld = Loader()
    got = ld.CH_FOLDMSLC(["art/a", "art/b", "art/b", "art/none"])
    check("ua_convert: a shared material the model does not list is read, once", got == ["A", "FILE B", "FILE B", None] and ld.read == ["art/b"], (got, ld.read))


def test_camera_guard():
    """ua_convert.py's guard around the animation reader, with a stand-in reader that does what blender_dow's does:
    looks the camera up, makes a slot for it, assigns the clip and keys it, without checking for None."""
    class Slots(list):
        def new(self, id_type, name):
            self.append(types.SimpleNamespace(name_display=name))
            return self[-1]

    class Cam:
        def __init__(self):
            self.animation_data = None
            self.keys = 0

        def animation_data_create(self):
            self.animation_data = types.SimpleNamespace(action=None, action_slot=None)

        def keyframe_insert(self, data_path, frame):
            self.keys += 1

    class Loader:
        def __init__(self):
            self.created_cameras = {"own": Cam()}
            self.actions = {}

        def CH_FOLDANIM(self, reader):
            action = self.actions[reader["name"]] = types.SimpleNamespace(name=reader["name"], slots=Slots())
            for name in reader["cams"]:
                cam = self.created_cameras.get(name)
                slot = action.slots.new(id_type="OBJECT", name=name)
                if cam.animation_data is None:  # the line that raised AttributeError on None
                    cam.animation_data_create()
                cam.animation_data.action = action
                cam.animation_data.action_slot = slot
                cam.location = (1, 2, 3)
                cam.keyframe_insert(data_path="location", frame=0)
            if reader.get("boom"):
                raise ValueError("boom")

    env = {"importer": types.SimpleNamespace(WhmLoader=Loader), "types": types}
    exec(section("cameras an animation moves"), env)
    ld = Loader()
    own = ld.created_cameras
    ld.CH_FOLDANIM({"name": "idle", "cams": ["own"]})
    check("ua_convert cameras: a clip whose camera exists is keyed as before, nothing reported",
          own["own"].keys == 1 and env["camera_skips"] == [] and [s.name_display for s in ld.actions["idle"].slots] == ["own"])
    ld.CH_FOLDANIM({"name": "sync_kill_7", "cams": ["killcam_1", "own"]})
    check("ua_convert cameras: a camera the model lacks is skipped, not a crash",
          env["camera_skips"] == [("sync_kill_7", "killcam_1")] and own["own"].keys == 2, env["camera_skips"])
    check("ua_convert cameras: its slot is taken out of the clip again",
          [s.name_display for s in ld.actions["sync_kill_7"].slots] == ["own"], ld.actions["sync_kill_7"].slots)
    check("ua_convert cameras: the loader's own camera table is back afterwards", ld.created_cameras is own and list(own) == ["own"])
    try:
        ld.CH_FOLDANIM({"name": "bad", "cams": [], "boom": True})
        raised = False
    except ValueError:
        raised = True
    check("ua_convert cameras: another error of the reader still comes through", raised and ld.created_cameras is own)


# ---------------------------------------------------------------- whm_info
def test_whm(tmp):
    path = os.path.join(tmp, "Thing.whm")
    write_whm(path, {"Body": [(0, 0, 0), (1, 2, 0), (0, 2, 1)], "the r leg": [(0, -1, 0), (0, 0, 0)],
                     "banner pole": [(0, 0, 0), (0, 9, 0)]},
              {"idle": {"banner pole": 0.0}, "vis_banner": {"banner pole": 1.0}, "melee 2": {}},
              elsewhere=[("borrowed head", "art/ebps/races/x/troops/other")])
    info = whm_info.read(path)
    check("whm_info: mesh names as the model spells them", list(info["meshes"]) == ["Body", "the r leg", "banner pole", "borrowed head"], list(info["meshes"]))
    check("whm_info: bounds, z up", info["meshes"]["Body"]["lo"][2] == 0 and info["meshes"]["Body"]["hi"][2] == 2, info["meshes"]["Body"])
    check("whm_info: a mesh kept in another file is named", info["meshes"]["borrowed head"].get("file", "").endswith("other"))
    check("whm_info: animations and their visibility flags",
          info["animations"]["idle"]["vis"] == {"banner pole": 0.0} and info["animations"]["vis_banner"]["vis"] == {"banner pole": 1.0} and "melee 2" in info["animations"])
    check("whm_info: height of all meshes and of some", whm_info.height(info) == 10.0 and whm_info.height(info, ["Body", "the r leg"]) == 3.0,
          (whm_info.height(info), whm_info.height(info, ["Body", "the r leg"])))
    check("whm_info: no errors", not info["errors"], info["errors"])
    rc, out = run([sys.executable, os.path.join(HERE, "whm_info.py"), path, "--json"])
    check("whm_info.py --json", rc == 0 and json.loads(out)["height"] == 10.0, out[:200])
    rc, out = run([sys.executable, os.path.join(HERE, "whm_info.py"), path])
    check("whm_info.py table", rc == 0 and "'the r leg'" in out and "vis_banner" in out, out[:300])
    check("whm_info: a model without cameras", info["cameras"] == [] and info["animations"]["idle"]["cameras"] == [], info["cameras"])
    lender = os.path.join(tmp, "Lender.whm")
    write_whm(lender, {"Body": [(0, 0, 0), (1, 2, 0), (0, 2, 1)]}, {"idle": {}, "sync_kill_7": {"Body": 1.0}, "die": {}},
              cameras=["killcam_1", "wargear cam"], anim_cameras={"sync_kill_7": ["killcam_1"]})
    li = whm_info.read(lender)
    check("whm_info: the model's cameras and the cameras each animation moves",
          li["cameras"] == ["killcam_1", "wargear cam"] and li["animations"]["sync_kill_7"]["cameras"] == ["killcam_1"]
          and li["animations"]["die"]["cameras"] == [] and not li["errors"] and len(li["animations"]) == 3, li)
    rc, out = run([sys.executable, os.path.join(HERE, "whm_info.py"), lender])
    check("whm_info.py table names them", "2 cameras" in out and "moves cameras ['killcam_1']" in out, out[:400])
    return path


# ---------------------------------------------------------------- draft_art + pack_convert + pack_models
def make_pack(tmp, whm):
    survey = os.path.join(tmp, "survey")
    repo = os.path.join(tmp, "dow4-test")
    os.makedirs(os.path.join(survey, "probe"))
    os.makedirs(os.path.join(survey, "automap"))
    os.makedirs(os.path.join(repo, "pack"))
    json.dump({"ok": True, "whm": whm}, open(os.path.join(survey, "probe", "testrace__thing.json"), "w"))
    json.dump({"thing": {"idle": ["idle"], "melee": ["melee 2"]}}, open(os.path.join(survey, "automap", "testrace.json"), "w"))
    json.dump({"id": "tst", "name": "Test", "value": 20, "donor": "Ork",
               "heroes": [{"id": "unit_tst_boss", "donor": "unit_ork_warboss", "card": "walker"}]},
              open(os.path.join(repo, "pack", "pack.json"), "w"))
    return survey, repo


def sources(repo, models, **top):
    d = {"race": "testrace", "teamcolour": "tc/test.teamcolour", "models": models}
    d.update(top)
    json.dump(d, open(os.path.join(repo, "pack", "sources.json"), "w"))


def draft(survey, repo):
    rc, out = run([sys.executable, os.path.join(HERE, "draft_art.py"), survey, repo, "--force"])
    art = {l.split("\t")[0]: l.split("\t") for l in open(os.path.join(repo, "pack", "art.tsv")).read().splitlines() if l}
    mapping = json.load(open(os.path.join(repo, "pack", "mapping.json")))
    jobs = {f[:-5]: json.load(open(os.path.join(repo, "pack", "art", f)))
            for f in os.listdir(os.path.join(repo, "pack", "art")) if f.endswith(".json")}
    return rc, out, art, mapping, jobs


def test_draft(tmp, whm):
    survey, repo = make_pack(tmp, whm)
    sources(repo, {
        "walker": {"source": "thing", "donor": ["boy"], "keys": ["tls_bdg_tst_mekgun*", "ork_exact_id"],
                   "show": ["Body", "the r leg"], "mapping": {"move": ["melee 2"], "die": []}},
        "old": {"source": "thing", "donor": ["nob"], "args": "--show body,banner --clips idle --allparts 0"},
        "plain": {"source": "thing", "donor": ["grot"], "clips": "all"},
        "static": {"source": "thing", "donor": ["hq"], "building": True, "clips": [], "hide": []},
        "typo": {"source": "thing", "donor": ["x"], "show": ["Body", "the l leg"], "clips": ["idle", "melee 3"]},
    })
    rc, out, art, mapping, jobs = draft(survey, repo)
    check("draft_art: runs", rc == 0, out)
    check("draft_art: extra keys written as given", mapping["units"].get("tls_bdg_tst_mekgun*") == "walker" and mapping["units"].get("ork_exact_id") == "walker", mapping["units"])
    check("draft_art: donor stems still make the three prefix keys", all(mapping["units"].get(k) == "walker" for k in ("ork_boy*", "mod_ork_boy*", "tst_boy*")))
    check("draft_art: no 'no move clip' note when the hand mapping gives a move clip", "_note" not in mapping["models"]["walker"], mapping["models"]["walker"])
    check("draft_art: the note stays when there is none", "_note" in mapping["models"]["plain"])
    check("draft_art: job file with the show list and clips derived from the merged mapping",
          jobs["walker"].get("show") == ["Body", "the r leg"] and jobs["walker"].get("clips") == ["idle", "melee 2"] and jobs["walker"].get("derived") == ["clips"], jobs.get("walker"))
    check("draft_art: shown meshes' own height recorded, no height in the mapping",
          jobs["walker"]["info"].get("shown_height") == 3.0 and jobs["walker"]["info"].get("height") == 10.0 and "height" not in mapping["models"]["walker"], jobs["walker"].get("info"))
    check("draft_art: job line passes --job", art["walker"][3].endswith("--job art/walker.json"), art["walker"][3])
    check("draft_art: old args string untouched and no job file", art["old"][3] == "--bake all --show body,banner --clips idle --allparts 0" and "old" not in jobs, art["old"][3])
    check('draft_art: "clips": "all" keeps the every-clip export and writes no job file', art["plain"][3] == "--bake all" and "plain" not in jobs, art["plain"][3])
    check('draft_art: "clips": [] and "hide": [] reach the job file', jobs["static"].get("clips") == [] and jobs["static"].get("hide") == [] and "derived" not in jobs["static"], jobs.get("static"))
    check('draft_art: "clips": [] leaves the mapping entry without clips', "idle" not in mapping["models"]["static"] and mapping["models"]["plain"].get("idle") == ["idle"], mapping["models"])
    check("draft_art: unknown mesh and clip names are reported", "the l leg" in out and "melee 3" in out and "banner" in out, out)
    check("draft_art: known names are not reported", "walker:" not in out and "static:" not in out, out)
    check("draft_art: the job folder ignores itself in git", open(os.path.join(repo, "pack", "art", ".gitignore")).read() == "*\n")
    sources(repo, {"plain": {"source": "thing", "donor": ["grot"]}}, clips="all", cards={"cyrus": "plain", "boss": "ghost"})
    rc, out, art, mapping, jobs = draft(survey, repo)
    check('draft_art: "cards" copied into mapping.json, an unknown model reported', mapping.get("cards") == {"cyrus": "plain", "boss": "ghost"} and "'ghost'" in out, (mapping.get("cards"), out))
    check('draft_art: pack-wide "clips": "all"; job files of dropped models are removed', art["plain"][3] == "--bake all" and not jobs, (art, jobs))
    return survey, repo


def test_convert(tmp, survey, repo, glb):
    """pack_convert.sh with a stand-in converter: stamps, job files, warnings, dry run."""
    tc = os.path.join(tmp, "tcroot", "tc")
    os.makedirs(tc)
    open(os.path.join(tc, "test.teamcolour"), "w").write("x")
    conv = os.path.join(tmp, "fakeconv.sh")
    open(conv, "w").write('#!/usr/bin/env bash\nwhm=$1; glb=$2; shift 3\necho "args: $*"\ncp "$FAKE_GLB" "$glb"\n'
                          'case "$*" in *typo*) echo "UA_CONVERT_WARN show names not in the model: x";'
                          ' echo "UA_CONVERT_WARN clips not in the model: y";; esac\necho "UA_CONVERT_OK $glb 2 1 3"\n')
    os.chmod(conv, 0o755)
    env = {"CONVERT": conv, "FAKE_GLB": glb, "TC_ROOT": os.path.join(tmp, "tcroot"), "PY": sys.executable,
           "UA_SRC": os.path.join(tmp, "none"), "SURVEY": survey, "FORCE": "0", "ADOPT": "0", "DRY": "0"}
    sh = os.path.join(HERE, "pack_convert.sh")
    sources(repo, {
        "walker": {"source": "thing", "donor": ["boy"], "show": ["Body", "the r leg"], "mapping": {"move": ["Run"], "idle": ["idle_1"]}},
        "plain": {"source": "thing", "donor": ["grot"], "clips": "all", "mapping": {"idle": ["idle_1"], "die": ["DIE", "nope"]}},
        "typo": {"source": "thing", "donor": ["x"], "show": ["Body"], "clips": []},
    })
    draft(survey, repo)
    whe = os.path.join(os.path.dirname(open(os.path.join(repo, "pack", "art.tsv")).read().split("\t")[1]), "THING.WHE")
    rc, out = run(["bash", sh, repo], dict(env, DRY="1"))
    check("pack_convert DRY: all jobs ready", "dry run: 3 jobs ready" in out, out)
    check("pack_convert DRY: reports a missing .whe", out.count("no .whe beside the model") == 3, out)
    open(whe, "w").write("x")
    rc, out = run(["bash", sh, repo], dict(env, DRY="1"))
    check("pack_convert DRY: finds the .whe whatever its letter case", "no .whe" not in out, out)
    check("pack_convert DRY: writes nothing", not os.listdir(os.path.join(repo, "out", "glb")))
    rc, out = run(["bash", sh, repo], env)
    check("pack_convert: converts", "converted 3 (1 with converter warnings), up to date 0, failed 0" in out, out)
    check("pack_convert: ok line carries the warning count", "ok   typo 2 bones 1 tris 3 clips, 2 warnings" in out and "ok   walker 2 bones 1 tris 3 clips, 0 warnings" in out, out)
    log = open(os.path.join(repo, "out", "glb", "walker.log")).read()
    check("pack_convert: the converter gets the job file's full path", f"--job {repo}/pack/art/walker.json" in log, log)
    stamp = open(os.path.join(repo, "out", "glb", "walker.job")).read()
    check("pack_convert: stamp holds the job file's hash and the converter version", "sha1:" in stamp and "converter:" in stamp, stamp)
    rc, out2 = run(["bash", sh, repo], env)
    check("pack_convert: second run converts nothing", "converted 0 (0 with converter warnings), up to date 3, failed 0" in out2, out2)
    # the job file's content changes -> that model only
    sources(repo, {
        "walker": {"source": "thing", "donor": ["boy"], "show": ["Body"], "mapping": {"move": ["Run"], "idle": ["idle_1"]}},
        "plain": {"source": "thing", "donor": ["grot"], "clips": "all", "mapping": {"idle": ["idle_1"], "die": ["DIE", "nope"]}},
        "typo": {"source": "thing", "donor": ["x"], "show": ["Body"], "clips": []},
    })
    draft(survey, repo)
    rc, out3 = run(["bash", sh, repo], env)
    check("pack_convert: a changed job file converts that model again", "ok   walker" in out3 and "fresh plain" in out3 and "fresh typo" in out3, out3)
    # a model converted with every clip stays good when its job only narrows the clips to the mapping's
    sources(repo, {
        "walker": {"source": "thing", "donor": ["boy"], "show": ["Body"], "mapping": {"move": ["Run"], "idle": ["idle_1"]}},
        "plain": {"source": "thing", "donor": ["grot"], "mapping": {"idle": ["idle_1"], "die": ["DIE", "nope"]}},
        "typo": {"source": "thing", "donor": ["x"], "show": ["Body"], "clips": []},
    })
    rc, o, art, mapping, jobs = draft(survey, repo)
    rc, out4 = run(["bash", sh, repo], env)
    check("pack_convert: derived clips alone do not make a converted model stale", jobs.get("plain", {}).get("derived") == ["clips"] and "fresh plain" in out4, out4)
    rc, out5 = run(["bash", sh, repo], dict(env, CONVERTER_VERSION="test-next"))
    check("pack_convert: a new converter version converts everything again", "converted 3" in out5, out5)
    rc, out6 = run(["bash", sh, repo, "typo"], dict(env, FORCE="1"))
    check("pack_convert: FORCE=1 and a model argument", "converted 1 " in out6 and "ok   typo" in out6, out6)
    os.remove(os.path.join(repo, "pack", "art", "walker.json"))
    rc, out7 = run(["bash", sh, repo], dict(env, DRY="1"))
    check("pack_convert: a missing job file is reported, not ignored", "MISSING job file for walker" in out7, out7)
    draft(survey, repo)
    return out + out3


def test_models(tmp, repo, glb, convert_out):
    try:
        import numpy  # noqa: F401
    except ImportError:
        print("skip glb2tyrm / pack_models checks (no numpy in this python)")
        return
    out = os.path.join(tmp, "one.tyrm")
    rc, txt = run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, out, "--clip", "idle_1", "--clip", "RUN", "--clip", "nope", "--clips", "Die"])
    info = next((json.loads(l) for l in txt.splitlines() if l.startswith("{")), {})
    t = read_tyrm(out) if rc == 0 else {"clips": [], "bounds": [0] * 6}
    check("glb2tyrm: clips found ignoring letter case, written under the names asked for",
          [c[0] for c in t["clips"]] == ["Die", "idle_1", "RUN"], (rc, txt[-300:]))
    check("glb2tyrm: missing clip reported", info.get("missing") == ["nope"] and "clip nope missing" in txt, txt[-300:])
    check("glb2tyrm: IDLE_1 and Run loop, die does not", {c[0]: c[2] for c in t["clips"]} == {"Die": 0, "idle_1": 1, "RUN": 1}, t["clips"])
    check("glb2tyrm: height box from the vertices triangles use (2, not 100)", abs(t["bounds"][4] - 2.0) < 1e-5 and info.get("height") == 2.0, (t["bounds"], info.get("height")))
    rc, txt = run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, out, "--no-clips"])
    check("glb2tyrm: --no-clips writes a model without animation", rc == 0 and read_tyrm(out)["clips"] == [], txt[-200:])
    rc, txt = run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, out, "--clips", ""])
    check('glb2tyrm: --clips "" still means none', rc == 0 and read_tyrm(out)["clips"] == [], txt[-200:])
    rc, txt = run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), glb, out])
    check("glb2tyrm: no clip option keeps every animation", rc == 0 and len(read_tyrm(out)["clips"]) == 3, txt[-200:])

    check("pack_models (from pack_convert): clips written and clips not found are printed",
          "plain: " in convert_out and "2 of 4 clips written" in convert_out and "NOT in the GLB: melee 2, nope" in convert_out, convert_out)
    check("pack_models: last line counts models with clips not found", "with clips not found 2" in convert_out, convert_out)
    pm = [sys.executable, os.path.join(HERE, "pack_models.py"), repo]
    run(pm)
    rc, txt = run(pm)
    check("pack_models: second run rebuilds nothing", "built 0, up to date 3" in txt and "with clips not found 2" in txt, txt)
    m = json.load(open(os.path.join(repo, "pack", "mapping.json")))
    m["models"]["walker"]["fit"] = 1.2
    json.dump(m, open(os.path.join(repo, "pack", "mapping.json"), "w"))
    rc, txt = run(pm)
    check("pack_models: a change the plugin reads from mapping.json (fit) rebuilds nothing", "built 0, up to date 3" in txt, txt)
    m["models"]["walker"]["idle"] = ["IDLE_1", "die"]
    json.dump(m, open(os.path.join(repo, "pack", "mapping.json"), "w"))
    rc, txt = run(pm)
    check("pack_models: a changed clip list rebuilds that model", "built 1, up to date 2" in txt and "walker: " in txt, txt)
    os.utime(os.path.join(repo, "out", "glb", "typo.glb"), ns=(1, 1))
    rc, txt = run(pm)
    check("pack_models: a changed GLB rebuilds that model", "built 1, up to date 2" in txt and "typo: " in txt and "0 of 0 clips" in txt, txt)
    rc, txt = run(pm + ["--force"])
    check("pack_models: --force rebuilds all", "built 3, up to date 0" in txt, txt)
    rc, txt = run(pm, {"FORCE": "1"})
    check("pack_models: FORCE=1 rebuilds all", "built 3, up to date 0" in txt, txt)


# ---------------------------------------------------------------- pack_audio --list
def test_audio(tmp, repo):
    root = os.path.join(tmp, "speech")
    for rel in ("testrace/boyz/selection/a.fda", "testrace/nobz/attack/b.fda", "Chaos_Marines/Brass_Scorpion/attack/c.fda"):
        os.makedirs(os.path.dirname(os.path.join(root, "sound", "speech", "races", rel)), exist_ok=True)
        open(os.path.join(root, "sound", "speech", "races", rel), "w").write("x")
    json.dump({"ids": {"_boy": ["boyz"], "_scorpion": ["chaos_marines/brass_scorpion"], "_kroot": ["tau/krootox"], "_mute": []},
               "default": ["boyz"]}, open(os.path.join(repo, "pack", "voices.json"), "w"))
    rc, out = run([sys.executable, os.path.join(HERE, "pack_audio.py"), repo, "--list"],
                  {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    lines = dict(l.split(":", 1) for l in out.splitlines() if ":" in l)
    check("pack_audio --list: another race's set is found under the name as written",
          lines.get("found", "").split() == ["boyz", "chaos_marines/brass_scorpion"], out)
    check("pack_audio --list: a set that is not there is listed", lines.get("not found", "").split() == ["tau/krootox"], out)
    check("pack_audio --list: other sets of the pack's own race", lines.get("other sets there", "").split() == ["nobz"], out)
    import pack_audio
    check("pack_audio: output folder of a cross-race set", pack_audio.folder("chaos_marines/brass_scorpion") == "chaos_marines__brass_scorpion")
    test_audio_kinds(tmp, pack_audio)
    return root


def fda_bytes(bare, channels=2, rate=22050, frames=8):
    """A made-up speech file in the layout of the real ones: silence, with or without the FileBurnInfo chunk."""
    info = chunk(b"DATA", b"INFO", "", struct.pack("<7i", channels, 16, 2048, rate, 0, -1, 0))
    sound = b"\0" * (256 * channels * frames)
    fold = chunk(b"FOLD", b"FDA ", "", info + chunk(b"DATA", b"DATA", "", struct.pack("<I", len(sound)) + sound))
    burn = b"" if bare else chunk(b"DATA", b"FBIF", "FileBurnInfo\0", b"\0" * 47)
    return b"Relic Chunky\r\n\x1a\0" + struct.pack("<II", 1, 1) + burn + fold


def test_audio_kinds(tmp, pack_audio):
    d = os.path.join(tmp, "fda")
    os.makedirs(d)
    files = {"Burned1.fda": fda_bytes(False), "Bare1.fda": fda_bytes(True), "Wave1.fda": b"RIFF\x24\0\0\0WAVEfmt ",
             "Aiff1.fda": b"FORM\0\0\0\x10AIFF", "Ogg1.fda": b"OggS\0\x02", "Junk1.fda": b"hello, not a sound"}
    for name, data in files.items():
        open(os.path.join(d, name), "wb").write(data)
    kinds = {n: pack_audio.kind(os.path.join(d, n)) for n in files}
    check("pack_audio: a file with FileBurnInfo is what the decoder expects", kinds["Burned1.fda"][0] == "fda", kinds)
    check("pack_audio: a file without FileBurnInfo is told apart, with where its sound folder starts", kinds["Bare1.fda"] == ("fda-bare", 24), kinds)
    check("pack_audio: WAV, AIFF and Ogg under the .fda name go to ffmpeg", all(kinds[n][0] == "plain" for n in ("Wave1.fda", "Aiff1.fda", "Ogg1.fda")), kinds)
    check("pack_audio: anything else is unknown and shows its first bytes", kinds["Junk1.fda"][0] == "unknown" and "hello" in kinds["Junk1.fda"][1], kinds)
    fixed = os.path.join(d, "Fixed1.fda")
    pack_audio.with_burn_info(os.path.join(d, "Bare1.fda"), 24, fixed)
    data = open(fixed, "rb").read()
    check("pack_audio: the copy for the decoder = header, empty FileBurnInfo, the same sound folder",
          pack_audio.kind(fixed)[0] == "fda" and data[24:32] == b"DATAFBIF" and data[24 + 33:] == files["Bare1.fda"][24:]
          and data[:24] == files["Bare1.fda"][:24], data[:80])
    # with the real decoder, when it is built here: made-up silence only, never a game file
    if not (os.path.isfile(pack_audio.VGM) and os.access(pack_audio.VGM, os.X_OK) and shutil.which("ffmpeg")):
        print("skip the decoder checks of pack_audio (no vgmstream-cli at VGM, or no ffmpeg)")
        return
    rc_bare, _ = run([pack_audio.VGM, "-m", os.path.join(d, "Bare1.fda")])
    rc_fixed, out = run([pack_audio.VGM, "-m", fixed])
    check("pack_audio + vgmstream: it refuses the file without FileBurnInfo and opens the copy", rc_bare != 0 and rc_fixed == 0 and "Relic" in out, (rc_bare, rc_fixed, out[-200:]))
    wav = os.path.join(d, "Plain1.fda")
    import wave
    w = wave.open(wav, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(22050)
    w.writeframes(b"\0\0" * 4000)
    w.close()
    res = {n: pack_audio.convert(os.path.join(d, "out"), ("v", "ev", n.lower()[:-4]), os.path.join(d, n))
           for n in ("Burned1.fda", "Bare1.fda", "Plain1.fda", "Junk1.fda")}
    check("pack_audio + vgmstream + ffmpeg: both chunk layouts and a plain WAV come out as .ogg",
          all(res[n][1] and open(res[n][1], "rb").read(4) == b"OggS" for n in ("Burned1.fda", "Bare1.fda", "Plain1.fda")), res)
    check("pack_audio: a failure says what the file is", res["Junk1.fda"][1] is None and res["Junk1.fda"][2].endswith("]") and "[unknown" in res["Junk1.fda"][2], res["Junk1.fda"])


# ---------------------------------------------------------------- pack_check
def test_check(tmp, repo, root):
    runs = os.path.join(tmp, "runs", "r1", "factions")
    os.makedirs(runs)
    open(os.path.join(runs, "dump_Ork.txt"), "w").write("\r\n".join([
        "## unit model ork_boy_shoota x9 model ork_nob_big x1 unit_ork_boyz (UnitData)",
        "  .SimulationData.Models[0].ModelDataIdentifier = ork_boy_shoota",
        "  .SimulationData.Models[1].ModelDataIdentifier = ork_nob_big",
        "## unit vehicle md_ork_trukk x1 unit_ork_trukk (UnitData)",
        "  .SimulationData.Vehicles[0].VehicleDataIdentifier = md_ork_trukk",
        "## unit vehicle ork_trukk_wreck x1 unit_ork_trukk_wreck (UnitData)",
        "  .SimulationData.Vehicles[0].VehicleDataIdentifier = ork_trukk_wreck",
        "## unit model tls_vehicle_ork_boss x1 unit_ork_boss_tls (UnitData)",
        "  .SimulationData.Models[0].ModelDataIdentifier = tls_vehicle_ork_boss",
        "## unit model ork_boy_shoota x9 unit_oth_boyz (UnitData)",
        "  .SimulationData.Models[0].ModelDataIdentifier = oth_model",
        "## structure bdg_ork_hq_s1 (StructureData)", ""]))
    open(os.path.join(runs, "twins_tst.tsv"), "w").write("\r\n".join([
        "structure\tbdg_ork_hq_s1\tbdg_tst_hq_s1", "structure\tbdg_ork_hut_s1\tbdg_tst_hut_s1",
        "unit\tunit_ork_boyz\tunit_tst_boyz", "ability\tabi_ork_boyz_yell\tabi_tst_boyz_yell", ""]))
    json.dump({"models": {"walker": {"move": ["run_1"]}, "spare": {"move": ["run_1"], "moveSpeed": 5}},
               "units": {"ork_boy*": "walker", "ork_boss*": "walker", "ork_infernus*": "walker", "mod_ork_boy*": "walker",
                         "bdg_tst_hq*": "walker", "bdg_tst_headquarter*": "walker", "ork_ghost": "nomodel"}},
              open(os.path.join(repo, "pack", "mapping.json"), "w"))
    json.dump({"prefixes": {"unit_tst_boyz": "Boyz", "abi_tst_boyz_yell": "Yell", "bdg_tst_rok": "Rok"}},
              open(os.path.join(repo, "pack", "names.json"), "w"))
    json.dump({"units": [{"id": "unit_tst_boss", "donor": "unit_ork_boss", "hp": 1.5, "armor": 2, "invuln": 0.3, "melee": True, "tag": "Monster",
                          "cost": 1.2, "time": 0.8},
                         {"id": "unit_tst_bad", "donor": "unit_ork_bad", "armor": 11, "ap": 1.5, "invuln": 2, "melee": "yes", "tag": "Gargantuan", "time": 0},
                         {"id": "unit_ork_wrong", "donor": "unit_ork_x"}],
               "stats": {"unit_ork_boy": {"squad": 2, "hp": 0.5, "concealed": 30, "aoc": 0, "ap": -1, "tag": "lightinfantry"},
                         "unit_ork_kopta": {"damage": 0, "aoc": 9, "concealed": -5, "dmg": 2, "_note": "comment"}},
               "buildings": {"hp": 1.2, "cost": "cheap"}},
              open(os.path.join(repo, "pack", "units.json"), "w"))
    rc, out = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                  {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})

    def part(tag):
        body = out.split("\n" + tag, 1)[1] if "\n" + tag in out else ""
        return [l.strip() for l in body.split("\n\n")[0].splitlines()[1:]]

    check("pack_check: exits 0 and finds the dump and twin list", rc == 0 and "dump_Ork.txt" in out and "twins_tst.tsv" in out, out)
    check("pack_check: donor models without a key (wreck not dressed by a prefix, md_ taken off, other packs' twins left out)",
          [l.split()[0] for l in part("1a.")] == ["md_ork_trukk", "ork_nob_big", "ork_trukk_wreck"], part("1a."))
    check("pack_check: a tls_ puppet is matched without its tls_", not part("1b."), part("1b."))
    check("pack_check: building twins without a key", part("1c.") == ["bdg_tst_hut_s1"], part("1c."))
    check("pack_check: keys that match nothing", [l.split()[0] for l in part("2a.")] == ["ork_infernus*", "bdg_tst_headquarter*", "ork_ghost"], part("2a."))
    check("pack_check: secondary keys apart", [l.split()[0] for l in part("2b.")] == ["mod_ork_boy*"], part("2b."))
    check("pack_check: key to an undefined model, unused model", part("2c.") == ["ork_ghost -> nomodel"] and part("2d.") == ["spare"], (part("2c."), part("2d.")))
    check("pack_check: a model with a move clip and no moveSpeed", part("2f.") == ["walker"], part("2f."))
    check("pack_check: a commander card that is a model is not reported", part("3.") == [], part("3."))
    pk = json.load(open(os.path.join(repo, "pack", "pack.json")))
    pk["heroes"][0]["card"] = "saint"
    json.dump(pk, open(os.path.join(repo, "pack", "pack.json"), "w"))
    rc, out2 = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                   {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    check("pack_check: a commander card that is no model is", "unit_tst_boss: card 'saint'" in out2, out2)
    check("pack_check: no primarch marked", "3b. primarch marks: 0  (of 0 marked (none))" in out, out)
    pk["heroes"][0]["primarch"] = True
    json.dump(pk, open(os.path.join(repo, "pack", "pack.json"), "w"))
    rc, out3 = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                   {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    check("pack_check: the only hero marked as primarch is a fault", "3b. primarch marks: 1  (of 1 marked (unit_tst_boss))" in out3, out3)
    check("pack_check: voice sets not found", part("4.")[:1] == ["tau/krootox"], part("4."))
    check("pack_check: name prefixes without a twin (ability prefixes count)", part("5.") == ["bdg_tst_rok -> Rok"], part("5."))
    six = part("6.")
    want = ["unit_tst_bad: armor 11", "unit_tst_bad: ap 1.5", "unit_tst_bad: invuln 2", "unit_tst_bad: melee 'yes'", "unit_tst_bad: tag 'Gargantuan'",
            "unit_tst_bad: time 0", "unit_ork_wrong: id must start with unit_tst_", "stats unit_ork_kopta: damage 0", "stats unit_ork_kopta: aoc 9",
            "stats unit_ork_kopta: concealed -5", "stats unit_ork_kopta: unknown key 'dmg'", "buildings: cost 'cheap'"]
    check("pack_check: units.json values out of range, of the wrong type, unknown keys and bad ids are listed",
          all(any(l.startswith(w) for l in six) for w in want) and len(six) == len(want), six)
    check("pack_check: good combat keys (armor/invuln/melee/tag, concealed/aoc 0/negative ap, tag in any case) and cost/time pass",
          not any(l.startswith("unit_tst_boss") or l.startswith("stats unit_ork_boy") for l in six), six)
    import pack_check
    check("pack_check: no wargear list, said so", "8. weapon upgrades that still name the game's models: not checked" in out and "stock models n/a" in out, out[-600:])
    wargear = os.path.join(runs, "wargear_tst.tsv")
    squad = "squad\tunit_tst_boyz\tmd_tst_boyz=ork_boy\tupg_tst_big,upg_tst_any\r\nsquad\tunit_tst_plain\tork_nob=ork_nob\tupg_tst_plain\r\n"
    open(wargear, "w").write("upgrade\tupg_tst_big\tE[0]\tmd_tst_wg_big=ork_big\tmd_tst_boyz=ork_boy,md_tst_wg_any=ork_any\r\n"
                             "upgrade\tupg_tst_any\tE[0]\tmd_tst_wg_any=ork_any\t\r\nupgrade\tupg_tst_plain\tE[0]\tork_big=ork_big\tork_nob=ork_nob\r\n" + squad)
    check("pack_check.wargear_problems: lists of the pack's copies pass, and a squad of the game's own models keeps the game's list",
          pack_check.wargear_problems(wargear) == ([], 3, 2), pack_check.wargear_problems(wargear))
    open(wargear, "w").write("upgrade\tupg_tst_big\tE[0]\tork_big=ork_big\tork_boy=ork_boy\r\nupgrade\tupg_tst_any\tE[0]\tork_any=ork_any\t\r\n" + squad)
    probs = pack_check.wargear_problems(wargear)[0]
    check("pack_check.wargear_problems: a list that names the game's model, and the game's model put in (with a list and without one)",
          probs == ["upg_tst_any E[0]: puts the game's own ork_any into unit_tst_boyz", "upg_tst_big E[0]: looks for ork_boy, unit_tst_boyz has md_tst_boyz",
                    "upg_tst_big E[0]: puts the game's own ork_big into unit_tst_boyz"], probs)
    rc, out4 = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                   {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    check("pack_check: finds the wargear list of a run and counts it", "8. weapon upgrades that still name the game's models: 3" in out4 and "upgrades naming stock models 3" in out4, out4[-900:])
    good = {"abilities": {"abi_tst_yell": {"like": "abi_ork_x", "give": ["unit_ork_boy"], "cooldown": 30, "buff": {"AllDamage": 0.2},
                                           "with": [["buff_ork_y", "MotionSpeed", 0.2]], "stack": False, "duration": 8, "smoke": True}, "abi_ork_boyz_jump": {"range": 20, "fallen": True}}}
    text = {"names": {"tooltip_abi_tst_yell_title": "Yell", "tooltip_abi_tst_yell_content": "Yells."}}
    check("pack_check.ability_problems: a good table has none", pack_check.ability_problems(good, "tst", text) == [], pack_check.ability_problems(good, "tst", text))
    bad = {"abilities": {"abi_tst_yell": {"give": []}, "abi_ork_boyz_jump": {"like": "abi_spm_x", "cooldwn": 3, "damage": 0, "fallen": 1, "with": [["a", "b"]]}}}
    probs = pack_check.ability_problems(bad, "tst", {})
    check("pack_check.ability_problems: no like, no unit, bad key, three bad values, four texts missing", len(probs) == 10, probs)
    check("pack_check.stat_problems: population, upkeep and limit",
          pack_check.stat_problems("x", {"population": 40, "upkeep": [150, 0], "limit": 1}) == [] and pack_check.stat_problems("x", {"upkeep": 90.5}) == []
          and len(pack_check.stat_problems("x", {"population": 2.5, "upkeep": [1], "limit": 2})) == 3)
    offer = {"at": "bdg_spm_hq", "like": "unit_spm_x", "unit": "unit_tst_big", "price": [1200, 150], "time": 45, "needs": "bdg_spm_production3_s2", "marks": True, "rating": 4}
    check("pack_check.units_problems: offers and what they need",
          pack_check.units_problems({"offers": [offer]}, "tst") == []
          and len(pack_check.units_problems({"offers": [{**offer, "needs": "bdg_spm_production3", "price": 1200, "neds": 1, "like": "", "marks": 1, "rating": 0}]}, "tst")) == 6)
    import primarch_fights
    f, (lo, hi) = primarch_fights.even([(x, 0.8 - 0.65 * x) for x in (0.5, 0.7, 0.9, 1.0, 1.2, 1.4, 2.0)] * 3)
    check("primarch_fights.even: the factor at which the fight is even", 1.0 < f < 1.4 and lo <= f <= hi, (f, lo, hi))
    own = {"hp": 17500, "attackRange": -5, "weapons": {"wpn_a": {"damage": 2700, "ap": 10}}, "orders": ["abi_com_retreat"], "slots": []}
    check("pack_check.stat_problems: own numbers", pack_check.stat_problems("x", {"own": own}) == [], pack_check.stat_problems("x", {"own": own}))
    probs = pack_check.stat_problems("x", {"own": {"hp": 0, "armor": 7.5, "sped": 1, "weapons": {"wpn_a": {"dmg": 1}, "gun": {}}, "orders": ["upg_x"]}})
    check("pack_check.stat_problems: six wrong own numbers", len(probs) == 6, probs)
    check("pack_check.ability_problems: refill and hit", pack_check.ability_problems({"abilities": {"abi_x_y": {"refill": 20, "hit": {"damage": 80}}}}, "tst") == []
          and len(pack_check.ability_problems({"abilities": {"abi_x_y": {"refill": -1, "hit": {"dmg": 80}}}}, "tst")) == 2)
    check("pack_check: a unit's sign", pack_check.stat_problems("x", {"icon": "HeavyMelee"}) == [] and pack_check.stat_problems("x", {"icon": {"Sniper": "Rocket"}}) == []
          and len(pack_check.stat_problems("x", {"icon": "Heavy"})) == 1 and len(pack_check.stat_problems("x", {"icon": {"Snipr": "Rocket"}})) == 1)
    check("pack_check.stat_problems: transport and boards",
          pack_check.stat_problems("x", {"transport": {"squads": 2}, "boards": False}) == []
          and len(pack_check.stat_problems("x", {"transport": 1, "boards": 0})) == 2 and len(pack_check.stat_problems("x", {"transport": {"squads": 0}})) == 1)
    check("pack_check.stat_problems: stealth, style and silent",
          pack_check.stat_problems("x", {"stealth": False, "style": "melee", "silent": True}) == []
          and pack_check.stat_problems("x", {"stealth": [30, 15], "silent": ["wpn_ork_slugga"]}) == []
          and len(pack_check.stat_problems("x", {"stealth": [30], "style": "hand", "silent": ["slugga"]})) == 3
          and len(pack_check.stat_problems("x", {"stealth": True, "concealed": 10})) == 1 and len(pack_check.stat_problems("x", {"style": "ranged", "silent": True})) == 1)
    import panel_lines as pl
    check("panel_lines: a long line is broken where the panel ends, markup does not count, a name may be drawn smaller than the lines below",
          pl.lines("• <indent=3%>Dobre w zwarciu</indent>\n• <indent=3%>Szybkie</indent>") == ["Dobre w zwarciu", "Szybkie"]
          and pl.breaks("Хорошо показывает себя на любой дальности.", "ru-RU") == ["Хорошо показывает себя на любой", "дальности."]
          and pl.width("Necronkrieger", "de-DE", "name") < pl.width("Necronkrieger", "de-DE") < pl.BOX / 2, pl.breaks("Хорошо показывает себя на любой дальности.", "ru-RU"))
    if pl.Image:
        cut = os.path.join(tmp, "cut.png")
        im = pl.Image.new("RGBA", (384, 384), (0, 0, 0, 0))
        im.paste((90, 90, 90, 255), (192, 0, 384, 384))      # from the middle of the picture on
        im.save(cut)
        check("panel_lines: a line's room ends where the picture begins", abs(pl.room(cut, 0, "de-DE") - (pl.PICTURE - pl.LEFT + pl.SIZE / 2)) < 3, pl.room(cut, 0, "de-DE"))
        # English the pack has other words in than the game: those words are what the panel shows, in every language without a translation
        u = object.__new__(pl.Units)
        u.pack, u.texts, u.all = text_check_pack(tmp), {"unit_spm_a_description": "Free at maximum Supply"}, [("unit_tst_a", "unit_spm_a", cut)]
        game = {"unit_spm_a_description": "Kostenlos bei vollem Nachschub"}
        shown = [pl.measure(u, lang, {}, game)[0][3:5] for lang in ("en-GB", "de-DE")]
        check("panel_lines: a text with exchanged words is measured with them", shown == [("Free at maximum Zeal",) * 2] * 2, shown)
        import lang_check as lc
        s = type("S", (), {"id": "tst", "units": u})
        u.art, u.texts = tmp, {"unit_spm_a_description": "Short\nGood versus absolutely everybody"}
        found = lc.check([s], lc.ENGLISH)
        check("lang_check: English lines behind the picture are found", [(f[0], f[2], f[4]) for f in found] == [(False, "behind the picture", "Good versus absolutely everybody")], found)
    import panel_places
    one = lambda tag, pre=None, *o: [tag, "Single", pre, False, list(o)]  # noqa: E731
    slots = {"unit_ork_boyz_default": [one("weapon", None, "upg_ork_gun"), ["nob", "Loadout", None, False, ["upg_ork_nob"]], one("more", None, "upg_ork_more"),
                                       ["attach", "AttachBuff", "upg_ork_attach", False, []], one("more2", None, "upg_ork_more2")],
             "unit_ork_pair_default": [["gear", "Double", None, False, ["a"]], ["gear", "Double", None, False, ["b"]], one("x")]}
    spot = os.path.join(tmp, "panel", "dow4-tst")
    os.makedirs(os.path.join(spot, "pack"))
    json.dump({"id": "tst", "donor": "Ork"}, open(os.path.join(spot, "pack", "pack.json"), "w"))

    def panel(units):
        json.dump(units, open(os.path.join(spot, "pack", "units.json"), "w"))
        return panel_places.of_pack(spot, slots)
    rows = panel({})
    check("panel_places: a leader takes two places, a joined commander's gift none, two slots of one tag share a double one", [r[2] for r in rows] == [5, 3], rows)
    rows = panel({"abilities": {"abi_tst_yell": {"like": "x", "give": ["unit_ork_boyz"]}, "abi_tst_jump": {"like": "x", "give": ["unit_ork_boyz"], "by": "upg_ork_nob"}},
                  "stats": {"unit_ork_boyz": {"stealth": True}}})
    check("panel_places: an ability and Stealth add a place each, one that comes by an upgrade does not", [r[2] for r in rows] == [7, 3], rows)
    check("panel_places: the line names unit and slots", panel_places.wide(rows, {"prefixes": {"unit_tst_boyz": "Boyz"}})
          == ["unit_tst_boyz_default (Boyz): 7 places: weapon, nob (2), more, more2, upg_spm_phoboscptuniq_stealth, abi_tst_yell"], panel_places.wide(rows))
    rows = panel({"abilities": {"abi_tst_yell": {"like": "x", "give": ["unit_ork_boyz"]}}, "drop": {"unit_tst_boyz": ["*"]}})
    check("panel_places: dropped upgrades take their places along, the pack's own ability stays", rows[0][2] == 1, rows)
    many = panel({"abilities": {f"abi_tst_{i}": {"like": "x", "give": ["unit_ork_boyz"]} for i in range(6)}})
    check("panel_places: more than ten places are called a fault", "MORE THAN 10" in panel_places.wide(many)[0], panel_places.wide(many))
    table = {"leaders": {"unit_ork_boy": {"figure": "champion", "hp": 1.2}}}
    says = {"names": {"upg_tst_champion_name": "Champion", "upg_tst_champion_description": "Leads."}}
    check("pack_check.leader_problems: a good table has none", pack_check.leader_problems(table, "tst", says, {"tst_champion": "boss"}) == [],
          pack_check.leader_problems(table, "tst", says, {"tst_champion": "boss"}))
    table["leaders"]["unit_ork_kopta"] = {"figure": "champion", "cost": 2}
    table["leaders"]["unit_ork_nob"] = {"figure": "The Boss"}
    probs = pack_check.leader_problems(table, "tst", {}, {})
    check("pack_check.leader_problems: a figure twice, a bad name, a useless key, texts and mapping keys missing", len(probs) == 9, probs)
    check("pack_check.list_problems: dropResearch and ownUpgrades",
          pack_check.list_problems({"dropResearch": ["res_ork_x"], "ownUpgrades": ["upg_spm_y"]}, "ork") == []
          and len(pack_check.list_problems({"dropResearch": ["res_spm_x", "upg_ork_x"], "ownUpgrades": ["upg_ork_y"]}, "ork")) == 3
          and len(pack_check.list_problems({"dropResearch": "res_ork_x"}, "ork")) == 1)
    check("pack_check.ability_problems: the unit an ability calls",
          pack_check.ability_problems({"abilities": {"abi_ork_spawn": {"calls": "unit_ork_boy"}}}, "tst", text) == []
          and len(pack_check.ability_problems({"abilities": {"abi_ork_spawn": {"calls": 3}}}, "tst", text)) == 1)
    check("pack_check.stat_problems: armor as a whole float is fine, a bool is no number",
          pack_check.stat_problems("x", {"armor": 3.0}) == [] and len(pack_check.stat_problems("x", {"armor": True, "invuln": False})) == 2)
    check("pack_check: summary counts units.json problems", f"units.json problems {len(want)}" in out, out[-300:])
    check("pack_check: summary line", "SUMMARY tst: unit models without key 3" in out, out[-300:])


# ---------------------------------------------------------------- glb_black + the bake (ua_bake.py)
def write_tex_glb(path, parts, pictures):
    """parts: [(mesh, material, [((x, y, z), (u, v)) * 3 per triangle])]; pictures: {material: (rgba rows or None,
    alpha mode)}: a GLB with one node per part and the pictures embedded as PNG."""
    import io
    from PIL import Image
    buf = b""
    views, accs, nodes, meshes, mats, texs, imgs = [], [], [], [], [], [], []

    def view(raw):
        nonlocal buf
        views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(raw)})
        buf += raw + b"\0" * (-len(raw) % 4)
        return len(views) - 1

    index = {}
    for name, (rows, mode) in pictures.items():
        mat = {"name": name, "pbrMetallicRoughness": {}, "alphaMode": mode}
        if rows is not None:
            im = Image.new("RGBA", (len(rows[0]), len(rows)))
            im.putdata([px for row in rows for px in row])
            b = io.BytesIO()
            im.save(b, "PNG")
            imgs.append({"bufferView": view(b.getvalue()), "mimeType": "image/png"})
            texs.append({"source": len(imgs) - 1})
            mat["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(texs) - 1}
        else:
            mat["pbrMetallicRoughness"]["baseColorFactor"] = [0.0, 0.0, 0.0, 1.0]
        index[name] = len(mats)
        mats.append(mat)
    for mesh, material, tris in parts:
        pos = b"".join(struct.pack("<3f", *p) for p, _uv in tris)
        uv = b"".join(struct.pack("<2f", *t) for _p, t in tris)
        accs.append({"bufferView": view(pos), "componentType": 5126, "count": len(tris), "type": "VEC3"})
        accs.append({"bufferView": view(uv), "componentType": 5126, "count": len(tris), "type": "VEC2"})
        meshes.append({"name": mesh, "primitives": [{"attributes": {"POSITION": len(accs) - 2, "TEXCOORD_0": len(accs) - 1},
                                                     "material": index[material]}]})
        nodes.append({"name": mesh, "mesh": len(meshes) - 1})
    js = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}], "nodes": nodes,
          "meshes": meshes, "materials": mats, "textures": texs, "images": imgs, "accessors": accs,
          "bufferViews": views, "buffers": [{"byteLength": len(buf)}]}
    j = json.dumps(js).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)))
        f.write(struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(buf), 0x004E4942) + buf)


def square(x, size, u0, v0, u1, v1):
    """Two triangles: a square of the given side on the model, over the given rectangle of the picture."""
    a, b, c, d = ((x, 0, 0), (u0, v0)), ((x + size, 0, 0), (u1, v0)), ((x + size, size, 0), (u1, v1)), ((x, size, 0), (u0, v1))
    return [a, b, c, a, c, d]


def test_glb_black(tmp):
    try:
        import numpy  # noqa: F401
        import PIL  # noqa: F401
    except ImportError:
        print("skip the glb_black checks (no numpy or Pillow in this python)")
        return
    import glb_black
    grey, black, clear = (120, 110, 100, 255), (0, 0, 0, 255), (0, 0, 0, 0)
    # a picture whose left half is painted and whose right half was never written
    half = [[grey] * 8 + [black] * 8 for _ in range(16)]
    dark = [[(9, 8, 7, 255)] * 16 for _ in range(16)]          # dark art, not black
    cut = [[grey] * 8 + [clear] * 8 for _ in range(16)]
    pics = {"hull": (half, "OPAQUE"), "armour": (dark, "OPAQUE"), "glass": (cut, "MASK"), "bare": (None, "OPAQUE"),
            "spare": (half, "OPAQUE")}
    good = [("body", "hull", square(0, 4, 0.05, 0.05, 0.45, 0.95)), ("plate", "armour", square(5, 4, 0.1, 0.1, 0.9, 0.9)),
            ("pane", "glass", square(10, 2, 0.0, 0.0, 1.0, 1.0)), ("rivet", "hull", square(13, 0.2, 0.6, 0.1, 0.9, 0.9))]
    path = os.path.join(tmp, "black_good.glb")
    write_tex_glb(path, good, pics)
    m = glb_black.measure(path)
    check("glb_black: a picture half black where no triangle looks, dark art, a cut-out and a small black detail are not flagged",
          m["findings"] == [], m["findings"])
    row = {r["material"]: r for r in m["materials"]}
    check("glb_black: the unwritten half of the picture counts for nothing; the detail is measured",
          row["hull"]["picture"]["black"] == 0.5 and 0 < row["hull"]["of_model"] < 0.01, row["hull"])
    check("glb_black: a material no exported mesh uses is not listed", "spare" not in row, list(row))
    check("glb_black: texels a cut-out does not draw are skipped", row["glass"]["black"] == 0.0, row["glass"])
    # the three ways a model is black
    path = os.path.join(tmp, "black_bad.glb")
    write_tex_glb(path, [("body", "hull", square(0, 4, 0.05, 0.05, 0.45, 0.95)),
                         ("arm", "hull", square(5, 2, 0.55, 0.1, 0.95, 0.9)),
                         ("far", "hull", square(8, 2, -0.45, 0.1, -0.05, 0.9)),
                         ("near", "hull", square(11, 2, 1.05, 0.1, 1.45, 0.9))], pics)
    m = glb_black.measure(path)
    rules = {(f["rule"], tuple(f["meshes"])) for f in m["findings"]}
    check("glb_black: a whole mesh on unwritten texels is flagged by name", ("part", ("arm", "far")) in rules, rules)
    check("glb_black: triangles outside the 0..1 square that sample black are flagged (near is painted: not black)",
          not any(r == "tile" for r, _m in rules), rules)
    write_tex_glb(path, [("body", "hull", square(0, 4, 0.05, 0.05, 0.45, 0.95)),
                         ("far", "hull", square(8, 3, -0.45, 0.1, 0.25, 0.9))], pics)
    m = glb_black.measure(path)
    check("glb_black: a mesh that is black only where it leaves the picture's square: rule tile",
          [f["rule"] for f in m["findings"]] == ["tile"] and abs(m["findings"][0]["black"] - 1.0) < 1e-6, m["findings"])
    write_tex_glb(path, [("body", "hull", square(0, 4, 0.05, 0.05, 0.45, 0.95)),
                         ("slab", "bare", square(5, 4, 0, 0, 1, 1))], pics)
    m = glb_black.measure(path)
    check("glb_black: a material without a picture and with a black colour is flagged", {f["material"] for f in m["findings"]} == {"bare"}, m["findings"])
    write_tex_glb(path, [("skin", "hull", square(0, 4, 0.2, 0.05, 0.9, 0.95))], pics)
    m = glb_black.measure(path)
    check("glb_black: most of a material's surface black: rule material", [f["rule"] for f in m["findings"]] == ["material"], m["findings"])
    # the command line, on a pack folder: models dropped from sources.json and _allparts files are left out
    repo = os.path.join(tmp, "dow4-black")
    os.makedirs(os.path.join(repo, "out", "glb"))
    os.makedirs(os.path.join(repo, "pack"))
    json.dump({"models": {"tank": {}, "hut": {}}}, open(os.path.join(repo, "pack", "sources.json"), "w"))
    for name in ("tank", "tank_allparts", "gone"):
        shutil.copy(path, os.path.join(repo, "out", "glb", name + ".glb"))
    shutil.copy(os.path.join(tmp, "black_good.glb"), os.path.join(repo, "out", "glb", "hut.glb"))
    rc, out = run([sys.executable, os.path.join(HERE, "glb_black.py"), repo, "--names"])
    check("glb_black --names: only the flagged models of sources.json", rc == 0 and out.split() == ["tank"], out)
    rc, out = run([sys.executable, os.path.join(HERE, "glb_black.py"), repo])
    check("glb_black: says which GLBs it left out and counts the rest", "no longer in pack/sources.json: gone" in out and "2 models, flagged 1: tank" in out, out)
    rc, out = run([sys.executable, os.path.join(HERE, "glb_black.py"), repo, "--json"])
    data = json.loads(out)
    check("glb_black --json: one object, the same answer", list(data.values())[0]["flagged"] == ["tank"], out[:200])
    return repo


def test_blender_away(tmp):
    """tools/blender_away.py where no other machine takes the job: it must be blender itself, whatever the reason."""
    import blender_away
    tool = os.path.join(HERE, "blender_away.py")
    fake = os.path.join(tmp, "fake blender")
    with open(fake, "w") as f:
        f.write('#!/bin/bash\nprintf "<%s>" "$@"; exit 7\n')
    os.chmod(fake, 0o755)
    args = ["-b", "it's \"q\"", "$HOME", ""]
    want = "".join(f"<{a}>" for a in args)
    for what, env in (("no machine named", {"BLENDER_HOST": "local"}), ("the machine does not answer", {"BLENDER_HOST": "nosuchhost.invalid"})):
        r = subprocess.run([tool] + args, env=dict(os.environ, BLENDER_LOCAL=fake, **env), capture_output=True, text=True)
        check(f"blender_away, {what}: runs here with the same arguments and exit code", (r.stdout, r.returncode) == (want, 7), r.stdout + r.stderr)
    old = dict(os.environ)
    try:
        os.environ.update(MY_TOKEN="x", AWS_SECRET_ACCESS_KEY="x", SSH_AUTH_SOCK="x", THREADS="5", PYTHONPATH="/x")
        env = blender_away.clean_env()
    finally:
        os.environ.clear()
        os.environ.update(old)
    check("blender_away: settings go along, secrets and the session do not",
          env.get("THREADS") == "5" and "PYTHONPATH" in env and not {"MY_TOKEN", "AWS_SECRET_ACCESS_KEY", "SSH_AUTH_SOCK", "HOME"} & set(env), sorted(env))
    check("blender_away: a file the other machine would not see keeps the job here",
          blender_away.not_visible(["-P", "/etc/hostname"]) == "/etc/hostname", "")
    check("blender_away: so does a result to be written where it would be lost",
          blender_away.not_visible(["--", "/var/not-there.png"]) == "/var/not-there.png", "")
    os.environ["BLENDER_HOST"] = "one two:box\nlocal three"
    try:
        check("blender_away: several machines in their order, up to 'local'", blender_away.hosts() == ["one", "two:box"], blender_away.hosts())
    finally:
        os.environ.clear()
        os.environ.update(old)
    draws, uses, plain = (os.path.join(tmp, n) for n in ("draws_it.py", "uses_it.py", "bakes.py"))
    for f, text in ((draws, "s.render.engine = 'BLENDER_WORKBENCH'\n"), (uses, "import bpy, sys\nfrom draws_it import x\n"), (plain, "s.render.engine = 'CYCLES'\n")):
        with open(f, "w") as out:
            out.write(text)
    check("blender_away: a script that draws, itself or through its own module, and a render keep away from a box without a graphics card",
          blender_away.needs_gpu(["--python", draws]) and blender_away.needs_gpu(["--python", uses]) and blender_away.needs_gpu(["x.blend", "-f", "1"]), "")
    check("blender_away: baking does not", blender_away.needs_gpu(["-b", "--python", plain, "--", "-f"]) is None, "")
    r = subprocess.run([tool, "-b", "--python", draws], env=dict(os.environ, BLENDER_LOCAL=fake, BLENDER_HOST="nosuchhost.invalid:box"), capture_output=True, text=True)
    check("blender_away: such a job runs here at once", r.returncode == 7 and "no graphics card" in r.stderr, r.stderr)


def blender_for_tests():
    for b in (os.environ.get("BLENDER_TEST"), "/usr/bin/blender"):
        if b and os.path.isfile(b) and os.access(b, os.X_OK):
            return b
    return None


def test_bake_blender(tmp):
    """The converter's bake on a made-up scene, in Blender (tools/bake_selftest.py says what is in it)."""
    blender = blender_for_tests()
    try:
        import numpy as np
        import PIL  # noqa: F401
    except ImportError:
        blender = None
    if not blender or os.environ.get("NO_BLENDER_TEST"):
        print("skip the bake checks in Blender (no /usr/bin/blender, numpy or Pillow; or NO_BLENDER_TEST is set)")
        return
    import glb_black
    out_dir = os.path.join(tmp, "bake")
    os.makedirs(out_dir)
    res = {}
    for mode in ("old", "new", "old-each", "each", "glue"):
        r = subprocess.run(["env", "-i", "HOME=" + os.environ.get("HOME", "/tmp"), "PATH=/usr/bin:/bin", blender, "-b",
                            "--factory-startup", "--python", os.path.join(HERE, "bake_selftest.py"), "--", mode, out_dir],
                           capture_output=True, text=True)
        line = next((l for l in r.stdout.splitlines() if l.startswith("BAKE_SELFTEST ")), None)
        if line is None:
            check(f"bake in Blender ({mode}): ran", False, (r.stdout + r.stderr)[-600:])
            return
        res[mode] = json.loads(line.split(" ", 1)[1])
        res[mode]["measure"] = glb_black.measure(res[mode]["glb"])
    old, new = res["old"]["rows"], res["new"]["rows"]
    check("bake before: faces one tile over, at negative u, and two tiles up on a second material bake black",
          old["tile_1_0/one"]["black"] == 1.0 and old["mirror_b/one"]["black"] == 1.0 and old["two_mats/two"]["black"] == 1.0, old)
    check("bake before: the part of a face beyond the picture's edge bakes black", 0.5 < old["crossing/one"]["black"] < 0.75, old["crossing/one"])
    check("bake before: a visible mesh is black where faded meshes share its texels", old["in_tile/one"]["black"] > 0.4, old["in_tile/one"])
    check("bake before: one mesh without faces fails the whole bake",
          res["old"]["failure_with_faceless_mesh"]["baked"] == 0 and "No faces found" in res["old"]["failure_with_faceless_mesh"]["warnings"][0],
          res["old"]["failure_with_faceless_mesh"])
    check("bake before: the old check (98 % of the picture) said nothing about the material that is 73 % black on the model",
          not any(" one " in w for w in res["old"]["warnings"]), res["old"]["warnings"])
    found = {(f["rule"], f["material"]) for f in res["old"]["measure"]["findings"]}
    check("glb_black on the old result: flags all three materials", {m for _r, m in found} == {"one", "two", "none"} and ("tile", "two") in found, found)
    for mode in ("new", "glue"):
        rows = res[mode]["rows"]
        ref = rows["plain/plain"]["error"]
        check(f"bake now ({mode}): nothing the model shows is black",
              all(v["black"] in (0.0, None) for v in rows.values()), rows)
        check(f"bake now ({mode}): every face gets the texel its coordinates name, as close as the unrepaired path gets",
              all(v["error"] is None or v["error"] <= ref + 1.5 for v in rows.values()), rows)
        check(f"bake now ({mode}): says what it treated", res[mode]["faceless"] == ["no_faces"] and set(res[mode]["tiles"]) == {"one", "two"}
              and [n for n, _a in res[mode]["unfaded"]] == ["aa_faded", "zz_faded"], res[mode])
        check(f"bake now ({mode}): the material without a picture is a flat colour with a warning, nothing else warned",
              list(res[mode]["flat"]) == ["none"] and len(res[mode]["warnings"]) == 1 and "no source picture for none" in res[mode]["warnings"][0], res[mode]["warnings"])
        check(f"bake now ({mode}): the finished file passes glb_black", res[mode]["measure"]["findings"] == [] and res[mode]["bake_findings"] == [],
              res[mode]["measure"]["findings"])
    check("bake now: the team colour's primary reaches the flat material (the converter's own lines)",
          all(abs(a - b) < 0.01 for a, b in zip(res["glue"]["flat"]["none"], (0.0331, 0.1329, 0.3185))), res["glue"]["flat"])
    check("bake now: a material inside its picture with no faded mesh bakes to the same picture as before (--bake all)",
          res["old"]["plain_digest"] == res["new"]["plain_digest"] == res["glue"]["plain_digest"], (res["old"]["plain_digest"], res["new"]["plain_digest"]))
    check("bake now: and the same with one bake per material", res["old-each"]["plain_digest"] == res["each"]["plain_digest"])
    each = res["each"]["rows"]
    check("bake now, one bake per material: the first material is right",
          all(v["black"] == 0.0 for k, v in each.items() if k.endswith("/one")), each)

    # a face that the mesh bake wrote before and the whole-tile bake writes now: the same colours in both files
    def sampled(mode, mesh, material):
        js, binc = glb_black.read_glb(res[mode]["glb"])
        for node in js["nodes"]:
            if node.get("name") != mesh or "mesh" not in node:
                continue
            for prim in js["meshes"][node["mesh"]]["primitives"]:
                mat = js["materials"][prim["material"]]
                if mat["name"] != material:
                    continue
                idx = glb_black.accessor(js, binc, prim["indices"]).ravel().astype(int).reshape(-1, 3)
                uv = glb_black.accessor(js, binc, prim["attributes"]["TEXCOORD_0"]).astype(float)[idx]
                pic = glb_black._picture(js, binc, js["textures"][mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"], {})
                pts = np.einsum("sk,nkc->nsc", glb_black.BARY, uv).reshape(-1, 2)
                h, w = pic.shape[:2]
                return pic[np.minimum((np.mod(pts[:, 1], 1) * h).astype(int), h - 1), np.minimum((np.mod(pts[:, 0], 1) * w).astype(int), w - 1)][:, :3].astype(int)
        return None

    a, b = sampled("old", "two_mats", "one"), sampled("new", "two_mats", "one")
    check("bake now: a face baked through the whole tile has the colours the mesh bake gave it",
          a is not None and b is not None and int(np.abs(a - b).max()) <= 1, None if a is None or b is None else int(np.abs(a - b).max()))


# ---------------------------------------------------------------- batch 4: small tool requests, the re-bake command
def test_batch4_tools(tmp, survey, repo, root, black_repo):
    # whm_info: several meshes of one name
    path = os.path.join(tmp, "Twice.whm")
    tri = [(0, 0, 0), (1, 2, 0), (0, 2, 1)]
    write_whm(path, [("Body", tri), ("helmet", tri), ("helmet", tri + [(0, 5, 0)]), ("helmet", tri[:2])], {"idle": {}})
    info = whm_info.read(path)
    h = info["meshes"]["helmet"]
    check("whm_info: three meshes of one name are one entry with a count and each one's size",
          h.get("copies") == 3 and [e["verts"] for e in h["each"]] == [3, 4, 2] and h["verts"] == 9 and h["hi"][2] == 5.0
          and "copies" not in info["meshes"]["Body"], h)
    rc, out = run([sys.executable, os.path.join(HERE, "whm_info.py"), path])
    check("whm_info.py table: says x3 and counts 4 meshes under 2 names", "x3: 3 meshes of this name (3, 4, 2 verts)" in out and "4 meshes under 2 names" in out, out[:300])

    # draft_art: what the model's own animations say about a look
    import draft_art
    look = os.path.join(tmp, "Look.whm")
    write_whm(look, {"Body": tri, "marker": tri, "claw": tri, "hair": tri, "shield": tri},
              {"idle": {"marker": 0.0, "claw": 0.0, "hair": 0.0, "shield": 0.0}, "vis": {"claw": 1.0, "hair": 1.0},
               "vis_shield": {"shield": 1.0, "hair": 0.0}, "build": {"marker": 1.0}})
    li = whm_info.read(look)
    n = draft_art.look_notes({"show": ["Body", "marker", "claw"]}, {}, li)
    check("draft_art: a show name the finished look hides and no vis animation shows is reported (a wargear option is not)",
          len(n) == 1 and "marker (hidden by idle, shown by no vis animation)" in n[0] and "claw" not in n[0], n)
    n = draft_art.look_notes({"show": ["Body", "hair", "shield"], "vis": ["vis_shield"]}, {}, li)
    check("draft_art: a show name hidden by a vis animation the entry itself names is reported", len(n) == 1 and "hair (hidden by vis_shield)" in n[0] and "shield (" not in n[0], n)
    n = draft_art.look_notes({}, {}, li)
    check("draft_art: a default look that drops meshes another vis animation shows is reported (an animation called plain vis counts)",
          len(n) == 1 and "leaves out 2 of 5 meshes" in n[0] and "claw (vis)" in n[0] and "hair (vis)" in n[0] and "marker" not in n[0], n)
    check("draft_art: and says that the default look does not read an animation called vis", "only the animation 'vis' shows" in n[0], n)
    opt = os.path.join(tmp, "Options.whm")
    write_whm(opt, {"Body": tri, "a": tri, "b": tri, "c": tri, "d": tri, "e": tri},
              {"idle": {"a": 0.0, "b": 0.0, "c": 0.0}, "vis_a": {"a": 1.0}, "vis_b": {"b": 1.0}, "vis_c": {"c": 1.0}})
    oi = whm_info.read(opt)
    n = draft_art.look_notes({}, {}, oi)
    check("draft_art: the options the default look did not take are reported when they are a third of the meshes",
          len(n) == 1 and "leaves out 2 of 6 meshes that other vis animations" in n[0] and "b (vis_b)" in n[0], n)
    write_whm(opt, {"Body": tri, "a": tri, "b": tri, "c": tri, "d": tri, "e": tri, "f": tri},
              {"idle": {"a": 0.0, "b": 0.0}, "vis_a": {"a": 1.0}, "vis_b": {"b": 1.0}})
    check("draft_art: one option of seven meshes left out is no report", draft_art.look_notes({}, {}, whm_info.read(opt)) == [])
    check("draft_art: nothing to say about a show list of visible meshes, or an entry that hides nothing",
          draft_art.look_notes({"show": ["Body"]}, {}, li) == [] and draft_art.look_notes({"hide": []}, {}, li) == [])

    # sources.json: a model's own team colour
    sources(repo, {"walker": {"source": "thing", "donor": ["boy"], "clips": "all", "teamcolour": "tc/other.teamcolour"},
                   "plain": {"source": "thing", "donor": ["grot"], "clips": "all"}})
    rc, out, art, mapping, jobs = draft(survey, repo)
    check("draft_art: a model's own teamcolour goes into its job, the others keep the pack's",
          art["walker"][2] == "tc/other.teamcolour" and art["plain"][2] == "tc/test.teamcolour", (art["walker"][2], art["plain"][2]))
    tcroot = os.path.join(tmp, "tcroot")
    env = {"CONVERT": os.path.join(tmp, "fakeconv.sh"), "FAKE_GLB": os.path.join(tmp, "synthetic.glb"), "TC_ROOT": tcroot,
           "PY": sys.executable, "UA_SRC": os.path.join(tmp, "none"), "SURVEY": survey, "FORCE": "0", "ADOPT": "0", "DRY": "1"}
    rc, out = run(["bash", os.path.join(HERE, "pack_convert.sh"), repo], env)
    check("pack_convert: a model's team colour file that is not there is reported for that model only",
          "MISSING team colour for walker: tc/other.teamcolour" in out and "MISSING team colour for plain" not in out, out)
    open(os.path.join(tcroot, "tc", "other.teamcolour"), "w").write("x")
    rc, out = run(["bash", os.path.join(HERE, "pack_convert.sh"), repo], env)
    check("pack_convert DRY: the job runs with the model's own team colour", "would walker <- Thing.whm | other.teamcolour" in out, out)

    # ua_select models, pack_sheet DRY, sheet pages, cards of dropped models
    rc, out = run([sys.executable, os.path.join(HERE, "ua_select.py"), "models", repo])
    check("ua_select.py models: the names of sources.json", rc == 0 and out.split() == ["walker", "plain"], out)
    rc, out = run([sys.executable, os.path.join(HERE, "ua_select.py"), "models", tmp])
    check("ua_select.py models: exit code 3 without a sources.json", rc == 3, (rc, out))
    rc, out = run(["bash", os.path.join(HERE, "pack_sheet.sh"), repo], {"DRY": "1", "PY": sys.executable, "BLENDER": "/nonexistent/blender"})
    check("pack_sheet DRY: a converted file of a model sources.json dropped is left out and named",
          "left out, no longer in pack/sources.json: typo" in out and "typo.glb" not in out and "walker.glb" in out, out)
    check("pack_sheet DRY: pages of three model rows after the sheet", "sheet_pages.py" in out and "sheet-units.png 322 3" in out, out)
    rc, out = run(["bash", os.path.join(HERE, "pack_sheet.sh"), tmp + "/nopack"], {"DRY": "1"})
    try:
        from PIL import Image
    except ImportError:
        Image = None
        print("skip the sheet page and card checks (no Pillow in this python)")
    if Image is not None:
        sheet = os.path.join(tmp, "sheet-units.png")
        im = Image.new("RGB", (30, 70))
        for r in range(7):
            im.paste((r * 30, 10, 10), (0, r * 10, 30, r * 10 + 10))
        im.save(sheet)
        Image.new("RGB", (4, 4)).save(os.path.join(tmp, "sheet-units-05.png"))
        rc, out = run([sys.executable, os.path.join(HERE, "sheet_pages.py"), sheet, "10", "3"])
        sizes = [Image.open(os.path.join(tmp, "sheet-units-%02d.png" % i)).size for i in (1, 2, 3)]
        check("sheet_pages: 7 rows become pages of 3, 3 and 1 rows", rc == 0 and sizes == [(30, 30), (30, 30), (30, 10)] and "7 rows on 3 pages" in out, (sizes, out))
        check("sheet_pages: a page holds its own rows", Image.open(os.path.join(tmp, "sheet-units-02.png")).getpixel((5, 5))[0] == 90)
        check("sheet_pages: an older page beyond the last is named, not deleted, and the sheet stays",
              "sheet-units-05.png" in out and os.path.exists(os.path.join(tmp, "sheet-units-05.png")) and os.path.exists(sheet), out)
        ports = os.path.join(repo, "out", "portraits")
        os.makedirs(ports, exist_ok=True)
        for name in ("walker", "typo"):
            pim = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
            pim.paste((200, 100, 50, 255), (8, 8, 24, 24))
            pim.save(os.path.join(ports, name + ".png"))
        rc, out = run([sys.executable, os.path.join(HERE, "make_cards.py"), repo])
        cards = sorted(os.listdir(os.path.join(repo, "out", "cards")))
        check("make_cards: the unit panel's picture has no background",
              Image.open(os.path.join(repo, "out", "cards", "cut", "walker.png")).getpixel((383, 383))[3] < 128)
        check("make_cards: no card for a model sources.json dropped; its portrait stays", cards == ["cut", "walker.png"] and "typo.png" in out
              and os.path.exists(os.path.join(ports, "typo.png")), (cards, out))
        os.makedirs(os.path.join(ports, "lobby"), exist_ok=True)
        Image.new("RGBA", (64, 64), (0, 0, 0, 0)).save(os.path.join(ports, "lobby", "walker.png"))
        card = os.path.join(repo, "out", "cards", "walker.png")
        Image.new("RGB", (256, 256), (10, 90, 20)).save(card)
        before = open(card, "rb").read()
        rc, out = run([sys.executable, os.path.join(HERE, "make_cards.py"), repo, "--heads"])
        head = os.path.join(repo, "out", "cards", "lobby", "walker.png")
        corner = Image.open(head).getpixel((0, 0)) if os.path.exists(head) else None
        check("make_cards --heads: the lobby picture on the card's own background, the card untouched",
              rc == 0 and corner is not None and corner[1] > 80 and corner[0] < 30 and open(card, "rb").read() == before, (corner, out))
    heads = json.load(open(os.path.join(HERE, "lobby_heads.json")))
    known = {"bone", "yaw", "up", "zoom", "shift", "size", "glb", "show"}
    check("lobby_heads.json: only keys that render_portraits.py reads", all("/" in k and set(v) <= known for k, v in heads.items()), heads)

    # pack_check: voice sets when no speech root is set
    json.dump({"ids": {"_boy": ["boyz"], "_kroot": ["tau/krootox"]}, "default": ["boyz"]}, open(os.path.join(repo, "pack", "voices.json"), "w"))
    dow = os.path.join(tmp, "dowroot")
    os.makedirs(os.path.join(dow, "Mod", "Data"), exist_ok=True)
    shutil.copytree(os.path.join(root, "sound"), os.path.join(dow, "Mod", "Data", "sound"), dirs_exist_ok=True)
    cmd = [sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")]
    rc, out = run(cmd, {"SPEECH_ROOTS": "", "DOWROOT": dow})
    check("pack_check: without SPEECH_ROOTS missing sets are 'speech root not set', not a list",
          "speech root not set (1 of 2 sets" in out and "voice sets not found n/a (speech root not set)" in out and "\n    tau/krootox" not in out, out[-600:])
    rc, out = run(cmd, {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    check("pack_check: with SPEECH_ROOTS they are listed as before", "4. voice sets not found: 1" in out and "\n    tau/krootox" in out, out[-600:])

    # pack_rebake.sh: only the models glb_black flags, DRY writes nothing but out/dry-*.log
    if black_repo is None:
        return
    whm = os.path.join(tmp, "Thing.whm")
    open(os.path.join(black_repo, "pack", "art.tsv"), "w").write(
        "tank\t%s\ttc/test.teamcolour\t--bake all\nhut\t%s\ttc/test.teamcolour\t--bake all\n" % (whm, whm))
    sh = os.path.join(HERE, "pack_rebake.sh")
    renv = {"CONVERT": os.path.join(tmp, "fakeconv.sh"), "FAKE_GLB": os.path.join(tmp, "black_good.glb"), "TC_ROOT": tcroot,
            "PY": sys.executable, "UA_SRC": os.path.join(tmp, "none"), "SURVEY": survey, "BLENDER": "/nonexistent/blender"}

    def tree():
        return sorted(os.path.relpath(os.path.join(d, f), black_repo) + ":%d" % os.path.getsize(os.path.join(d, f))
                      for d, _s, fs in os.walk(black_repo) for f in fs)

    before = tree()
    rc, out = run(["bash", sh, black_repo, os.path.join(tmp, "nopack")], dict(renv, DRY="1"))
    after = tree()
    new = [f.split(":")[0] for f in after if f not in before]
    check("pack_rebake DRY: names the flagged model only", "1 models to convert again: tank" in out and "no pack/art.tsv" in out, out)
    check("pack_rebake DRY: writes nothing but out/dry-*.log", new and all(f.startswith("out/dry-rebake-") and f.endswith(".log") for f in new)
          and all(f in after for f in before), new)
    log = open(os.path.join(black_repo, "out", "dry-rebake-models.log")).read()
    check("pack_rebake DRY: the model would convert again though it is up to date, the other is not touched",
          "would tank <- Thing.whm" in log and "hut" not in log, log)
    check("pack_rebake DRY: sheet and cards steps say what they would run",
          "render_sheet.py" in open(os.path.join(black_repo, "out", "dry-rebake-sheet.log")).read()
          and "pack_cards.sh" in open(os.path.join(black_repo, "out", "dry-rebake-cards.log")).read())
    rc, out = run(["bash", sh, black_repo], dict(renv, DRY="1", ALSO="hut nope"))
    check("pack_rebake: ALSO adds a model by name, a name that is no job is skipped", "2 models to convert again: tank hut" in out, out)
    rc, out = run(["bash", sh, black_repo], dict(renv, STEPS="models"))
    log = open(os.path.join(black_repo, "out", "rebake-models.log")).read()
    check("pack_rebake: converts the flagged model again and then finds nothing black",
          "ok   tank" in log and "hut" not in log.split("converted")[0] and "still black after the re-bake: nothing" in out, (out, log[-400:]))
    rc, out = run(["bash", sh, black_repo], dict(renv, DRY="1"))
    check("pack_rebake: a pack with nothing flagged is left alone", "nothing flagged, nothing to do" in out, out)


def test_showcase_spots():
    """tools/showcase.sh: every spawn spot lies in slot 1's own base on the test map (its walled yard, the lane
    north of it and the square the lane ends in), clear of its headquarters, and the default lists keep units and
    buildings apart. The numbers are the ones the script's header gives."""
    import math
    import re
    text = open(os.path.join(HERE, "showcase.sh"), encoding="utf-8").read()

    def spots(s):
        return [tuple(float(v) for v in part.split(";")) for part in s.split("|")]

    b = spots(re.search(r"^BSPOTS='([^']+)'", text, re.M).group(1))
    us = [spots(m) for m in re.findall(r"^\s+U='([0-9;|.-]+)'", text, re.M)]
    boxes = [(64, -360, 160, -272), (88, -272, 130, -232), (0, -232, 130, -176)]

    def own(x, y):
        return any(x0 <= x <= x1 and y0 <= y <= y1 for x0, y0, x1, y1 in boxes)

    check("showcase.sh: 25 building spots, 43 unit spots alone and 32 beside the buildings", len(b) == 25 and [len(u) for u in us] == [43, 32], (len(b), [len(u) for u in us]))
    every = b + [q for u in us for q in u]
    check("showcase.sh: every spot is in slot 1's own base (none east of x 160, where slot 2's yard begins)",
          all(own(x, y) for x, y in every), [q for q in every if not own(*q)])
    check("showcase.sh: no spot within 26 of slot 1's headquarters", all(math.hypot(x - 152.8, y + 349.5) >= 26 for x, y in every))
    check("showcase.sh: building spots are 24 apart", min(math.dist(p, q) for i, p in enumerate(b) for q in b[i + 1:]) >= 24)
    check("showcase.sh: beside the buildings, units stand 16 from every building spot and 12 apart",
          min(math.dist(p, q) for p in us[1] for q in b) >= 16 and min(math.dist(p, q) for i, p in enumerate(us[1]) for q in us[1][i + 1:]) >= 12)
    check("showcase.sh: the shown slot's AI is off unless NOAI=0", 'ARGS+=(ShowcaseNoAI=false)' in text and '"${NOAI:-1}" = 0' in text)


def test_matchrun(tmp):
    """tools/matchrun.sh (dry) and tools/match_summary.py on a made-up run folder that carries the log lines the
    batch 5 plugin writes: the request is a lobby start with slots 1-3 VeryHard and 4-6 VeryEasy until the match is
    decided, the caller's keys replace the tool's, and the summary finds units, models, voices, texts, pictures,
    HUD sprites and errors."""
    import json
    import re
    sh = os.path.join(HERE, "matchrun.sh")
    rc, out = run(["bash", sh, "tau", os.path.join(tmp, "m"), "FollowEvery=6"], env={"DRY": "1", "SECS": "600"})
    m = re.search(r"^  (\{.*\})$", out, re.M)
    req = json.loads(m.group(1)) if m else {}
    check("matchrun.sh dry: lobby request until the match is decided, team 1 VeryHard, team 2 VeryEasy, 600 s cap",
          rc == 0 and req.get("mode") == "lobby" and req.get("untilFinished") is True and req.get("seconds") == 600.0 and req.get("shotEvery") == 60.0 and
          req.get("difficulty") == {"1": 4, "2": 4, "3": 4, "4": 0, "5": 0, "6": 0} and req.get("scenario") == "HiveCity_Manufactorum_Custom_OrkTest_6P", out[:400])
    check("matchrun.sh dry: pack on slot 1, census and follow camera on; the caller's key replaces the tool's",
          "LobbySlots = 1:tau" in out and "Census = true" in out and "Follow = tau" in out and "FollowEvery = 6" in out and "FollowEvery = 10" not in out, out[:600])
    rc2, out2 = run(["bash", sh, "tau", os.path.join(tmp, "m"), "Census=false"], env={"DRY": "1", "FOLLOW": "0", "EXTRA": '{"tickStats": true}'})
    check("matchrun.sh dry: FOLLOW=0 leaves the follow keys out, EXTRA adds request fields",
          rc2 == 0 and "Follow" not in out2.split("command:")[0] and '"tickStats": true' in out2 and "Census = false" in out2 and "Census = true" not in out2, out2[:600])
    rc3, out3 = run(["bash", sh, "Tau", os.path.join(tmp, "m")], env={"DRY": "1"})
    rc4, out4 = run(["bash", sh, "tau", os.path.join(tmp, "m")], env={"DRY": "1", "ALLIES": "7"})
    check("matchrun.sh: a bad pack id and a bad AI level are refused", rc3 == 2 and rc4 != 0, (rc3, rc4))

    rd = os.path.join(tmp, "match-run")
    os.makedirs(os.path.join(rd, "factions"))
    w = lambda name, text: open(os.path.join(rd, name), "w", encoding="utf-8").write(text)
    w("request.taken.json", json.dumps({"scenario": "Map_X", "mode": "lobby", "untilFinished": True}))
    w("status.json", '{"phase":"Quitting","seconds":700,"note":"the match is over"}')
    w("autoplay.log", "10:00:00.000 slot 1: difficulty set to VeryHard\n10:00:25.000 phase Running: lobby start\n10:00:40.000 teams: team 1 = slots 1, 2, 3\n"
                      "10:09:53.000 screen: InGame -> IngameSequence at 568 s of play\n10:10:27.000 phase Quitting: the match is over\n")
    w("spawns.tsv", "seconds\tkind\tidentifier\tslot\tx\ty\tentity\n140.0\tstructure\tbdg_tau_hq_s1\t1\t1\t2\t3\n300.0\tstructure\tbdg_tau_pylon_s1\t1\t1\t2\t4\n"
                    "310.0\tunit\tunit_tau_skivanguard_radium_default\t1\t1\t2\t5\n311.0\tunit\tunit_ork_boy\t4\t1\t2\t6\n"
                    "320.0\tstructure\tbdg_adm_listeningpost_s1\t2\t1\t2\t7\n330.0\tstructure\tbdg_adm_listeningpost_s2\t2\t1\t2\t8\n"
                    "340.0\tstructure\tbdg_adm_production2_s1\t2\t1\t2\t9\n350.0\tstructure\tbdg_adm_listeningpost_s1\t1\t1\t2\t10\n")
    w("Player.log", "<Info>: [SpawnUnitAction] Trying to spawn Unit #5 with Identifier: unit_tau_skivanguard_radium_default\r\n"
                    "<Info>: [SpawnUnitAction] Trying to spawn Unit #7 with Identifier: unit_tau_skivanguard_radium_default\r\n"
                    "<Info>: [SpawnUnitAction] Trying to spawn Unit #6 with Identifier: unit_ork_boy\r\n"
                    "<Info>: [SpawnStructureAction] Trying to spawn Structure with Identifier: bdg_tau_pylon_s1\r\n"
                    "<Error>: [ConstructionSystem] Could not find valid ConstructionOption with identifier bdg_nec_x 12\r\n"
                    "<Error>: [ConstructionSystem] Could not find valid ConstructionOption with identifier bdg_nec_x 13\r\n"
                    "<Error>: [WeaponView] md_tau_x failed to find its SharedAimBoneWeapon\r\nNullReferenceException: boom\r\n"
                    ' {"player_match_outcome":"win","x":1}\r\n<Info>: [Game] -- Battle Disposed --\r\n')
    w("factions/factions.log",
      "10:00:01.000 voices tau: 16 voice sets, 840 lines, 19 unit rules\n"
      "10:00:20.000 battle slot 1: AdeptusMechanicus, heroes [unit_tau_commander], AI Skirmish, PACK tau; scheme ''\n"
      "10:00:20.100 battle slot 2: AdeptusMechanicus, heroes [unit_adm_x], AI Skirmish; scheme ''\n"
      "10:00:20.200 whitelists: slot 1 (tau): the scenario lists 39 constructions, 70 units, 87 research, 425 upgrades; added for the pack's twins: 10 constructions, 17 units, 22 research, 91 upgrades\n"
      "10:00:20.300 ai tau: 7 phases of the AdeptusMechanicus build order copied with the pack's ids, 12 army compositions registered as copies\n"
      "10:00:30.000 ai tau slot 1: planning in the pack's ids, difficulty VeryHard\n"
      "10:00:50.000 ai tau slot 1: phase 0 UltraEarly, army 2 units rating 10 (phase wants 1-4), income req 300/0/570 power 15/0/15 (now/required/target), owns structures {bdg_tau_hq_s1: 1}, units {}, purchases 1, last [Builder: x]\n"
      "10:03:50.000 ai tau slot 1: phase 2 EarlyMid, army 6 units rating 40 (phase wants 4-7), income req 700/500/900 power 40/30/60 (now/required/target), owns structures {bdg_tau_hq_s1: 1, bdg_tau_listeningpost_s2: 2}, units {}, purchases 30, last [ResourceUpgrade: y]\n"
      "10:03:51.000 ai stock AdeptusMechanicus slot 2: phase 3 Mid, army 7 units rating 50 (phase wants 5-9), income req 800/600/900 power 50/30/60 (now/required/target), owns structures {bdg_adm_hq_s1: 1}, units {}, purchases 33, last [Research: z]\n"
      "10:00:21.000 donor effects: md_tau_a slot -1 'StatusEffect_Anihilith_Corrupted' type Status status NoosphereBuff skinned-mesh False target 'spline03_JNT' -> removed (donor default)\n"
      "10:00:22.000 hud tau: listing InGameHud\n"
      "10:00:22.100 hud sprite ADM_HUD_FRAME tex atlas|x tint hue 43 sat 0.56 at Parent/Frame; pixels: grey 71%, coloured 14% around hue 45 (four fifths within 30-60), mean sat 0.31\n"
      "10:00:22.200 hud sprite Generic_Tile tex atlas tint hue 356 sat 0.80 at Parent/Tile\n"
      "10:00:23.000 overlay: md_tau_commander_escort (slot 1) is mapped to \"none\": donor hidden (4 renderers), nothing drawn in its place\n"
      "10:01:00.000 facing tau/fire_warrior (md_tau_a): moves along its front; mean +0.97 over 40 samples\n"
      "10:01:01.000 facing tau/kroot (md_tau_b): moves BACKWARDS: mapping.json \"yaw\": 180 wanted (it has 0); mean -0.95 over 40 samples\n"
      "10:01:02.000 follow tau: look 1, camera to its army (9 of 12 models within 35 m) at map 10,-20 (positions from the simulation)\n"
      "10:01:12.000 follow tau: look 3, camera to its base (bdg_tau_hq_s1) at map 1,2 (positions from the simulation)\n"
      "10:02:00.000 models tau: drawn 2 of 3 [fire_warrior kroot]; never drawn [riptide]\n"
      "10:02:00.100 voices tau: lines played 7 [fire_warrior x5, advisor:ethereal x2]; shouts without a line 3 ['notify_kill' -> kroot/attack (no such event in its voice sets (attack)) x2; 'idle' -> -/selection (silent by voices.json) x1]\n"
      "10:02:01.000 status: ticks 9, overlays 3, names 5, cards 4/0/0/9, voices 7 played/3 silent/40 clips, hud 0 swapped/0 recoloured/0 tinted, donor effects removed 1 (live stopped 0)\n")
    w("factions/lockeys.tsv", "unit_tau_a_name\tFire Warriors\tpack\nunit_tau_b_name\tSkitarii\tdonor\nunit_tau_c_name\t\tnone\nbdg_tau_d_description\tx\tprefix\nbdg_adm_hq_s1_name\tForgeshrine\n")
    w("factions/imagekeys.tsv", "SomeKey\nUnitCardSpriteAtlas$$Icon_UnitCard_ADM_Ranger\tpathfinder\tserved\nUnitCardSpriteAtlas$$Icon_UnitCard_ADM_Robot\tcrisis_suit\tmissed\n")
    rc5, text = run([sys.executable, os.path.join(HERE, "match_summary.py"), rd, "tau"])
    md = os.path.join(rd, "match.md")
    wrote = os.path.exists(md) and open(md, encoding="utf-8").read() == text
    check("match_summary.py: writes match.md and prints it", rc5 == 0 and wrote, text[:300])
    check("match_summary.py: result, length and outcome", "match decided: **yes**, after 568 s" in text and "**win**" in text and "after the match result (normal)" in text, text[:600])
    check("match_summary.py: units of the pack only, per id, from both logs", "| `unit_tau_skivanguard_radium_default` | 2 | 1 |" in text and "unit_ork_boy" not in text)
    check("match_summary.py: models drawn and never drawn, the blank puppet, the model that moves backwards",
          "drawn at least once: 2 of 3" in text and "**never drawn**: `riptide`" in text and "md_tau_commander_escort" in text and "**1 move backwards**" in text and "tau/kroot" in text)
    check("match_summary.py: every slot's structures side by side by kind, the stock slot of the donor faction named as the control",
          "| structure kind | slot 1 AdeptusMechanicus PACK tau VeryHard | slot 2 AdeptusMechanicus |" in text and "| `listeningpost_s2` |  | 1 |" in text and
          "| `listeningpost_s1` | 1 | 1 |" in text and "control for the pack (same donor faction, stock AI): slot 2" in text, text[:1500])
    check("match_summary.py: totals per slot (upgrade stages, production buildings), the pack's whitelist warnings counted",
          "| slot 2 AdeptusMechanicus | 3 | 1 | 1 | 1 (1 kinds) | 0 | 0 | 0 | 0 |" in text and "naming a `_tau_` id: **0**" in text, text[:2500])
    check("match_summary.py: AI census: setup lines, phases over time per slot, the last line of the pack and of the control",
          "slot 1 (tau): 2 census lines; phases: 0 UltraEarly at 0 s; 2 EarlyMid at 180 s" in text and "slot 2 (stock AdeptusMechanicus): 1 census lines; phases: 3 Mid at 0 s" in text and
          "7 phases of the AdeptusMechanicus build order copied" in text and "added for the pack's twins: 10 constructions" in text and "planning in the pack's ids" in text and
          "last: `10:03:50.000 ai tau slot 1: phase 2 EarlyMid" in text, text[:3500])
    check("match_summary.py: buildings with their first time, follow camera looks", "| `bdg_tau_pylon_s1` | 1 | 1 | 300.0 |" in text and "2 looks (1 at the army, 1 at the base)" in text)
    check("match_summary.py: voice lines per set and shouts without a line", "lines played: **7**" in text and "fire_warrior x5" in text and "shouts without a line: **3**" in text and "silent by voices.json" in text)
    check("match_summary.py: texts by source, name keys without a text, pictures served and missed",
          "donor 1, none 1, pack 1, prefix 1" in text and "`unit_tau_c_name`" in text and "**served 1, missed 1**" in text and "model `crisis_suit` has no picture" in text)
    check("match_summary.py: HUD sprite list with tints (a | in an atlas name does not break the table)",
          "2 sprite names" in text and "| `ADM_HUD_FRAME` | atlas/x | 43 | 0.56 | Parent/Frame | grey 71%, coloured 14% around hue 45" in text and "(356, 0.8): 1" in text)
    check("match_summary.py: error classes, exception types, aim-bone faults, donor effects by reason",
          "| `ConstructionSystem` | 2 |" in text and "`NullReferenceException` 1" in text and "SharedAimBoneWeapon`: **1**" in text and "removed (donor default): 1 lines" in text)
    rc6, bare = run([sys.executable, os.path.join(HERE, "match_summary.py"), tmp, "tau", "--no-write"])
    check("match_summary.py: a folder without logs is reported, not an error", rc6 == 0 and "Missing: autoplay.log" in bare and not os.path.exists(os.path.join(tmp, "match.md")), bare[:300])


def test_resource(tmp, repo, root):
    """pack.json "resource" (engine batch 8): pack_check's section 7, the match summary's Resource section on the
    lines plugin/Resource.cs writes, and two things read from the plugin's source: its entity kinds are the tool's,
    and the command point handlers are hooked on one class only (the game folded the SpaceMarine, AdeptusMechanicus
    and Necron brokers' handlers into one native function each: two hooks would sit on the same code)."""
    import pack_check
    import re
    good = {"name": "Soul Essence", "blurb": "Taken from the dying.", "donorIncome": False,
            "income": {"kill": {"model": 0.28, "vehicle": 1.2, "hero": 4}, "loss": {"model": 0.0},
                       "time": {"perMinute": 0.5, "perStructure": {"hq": 0.2, "<twin stem>": 0.0}}, "damage": {"per1000": 0.1}, "capture": 0.5}}
    twins = ["bdg_tst_hq_s1", "bdg_tst_hut_s1", "tls_bdg_tst_gun_s1"]
    check("pack_check.resource_problems: a full block passes (the sketch's '<twin stem>' placeholder is skipped)",
          pack_check.resource_problems(good, "Ork", twins) == [], pack_check.resource_problems(good, "Ork", twins))
    check("pack_check.stem_of: the id after bdg_<pack>_, tls_ ignored",
          pack_check.stem_of("bdg_dke_listeningpost_s2") == "listeningpost_s2" and pack_check.stem_of("tls_bdg_tst_gun_s1") == "gun_s1" and pack_check.stem_of("unit_x") is None)
    bad = {"name": "", "donorIncome": "no", "colour": 3,
           "income": {"kill": {"model": -1, "tank": 1, "hero": 50}, "loss": 2, "time": {"perMinute": "x", "perStructure": {"shrine": 0.2, "gun": 0.1}, "perHour": 1},
                      "damage": {"per100": 1}, "capture": True, "research": 1}}
    probs = pack_check.resource_problems(bad, "Ork", twins)
    want = ["name ''", "donorIncome 'no'", "unknown key 'colour'", "income.kill.model: -1", "income.kill.tank: unknown kind", "income.kill.hero: 50 is a lot",
            "income.loss must be an object", "income.time.perMinute: 'x'", "income.time.perStructure.shrine: no building twin's stem", "income.time.perHour: unknown key",
            "income.damage.per100: unknown key", "income.capture: True", "income.research: unknown key"]
    check("pack_check.resource_problems: wrong types, unknown keys and kinds, large amounts, a stem no twin has",
          all(any(p.startswith(w) for p in probs) for w in want) and len(probs) == len(want), probs)
    check("pack_check.resource_problems: stems are not checked without a twin list; a Necron donor and an empty rule are said",
          pack_check.resource_problems({"name": "X", "income": {"time": {"perStructure": {"shrine": 1}}}}, "SpaceMarine", None) == [] and
          any("Necron has no faction resource" in p for p in pack_check.resource_problems({"name": "X"}, "Necron")) and
          any("earns nothing" in p for p in pack_check.resource_problems({"name": "X", "donorIncome": False, "income": {"kill": {"model": 0}}}, "Ork")) and
          any("a lot of command points" in p for p in pack_check.resource_problems({"name": "X", "income": {"capture": 3}}, "SpaceMarine")))
    pj = os.path.join(repo, "pack", "pack.json")
    before = open(pj).read()
    pk = json.loads(before)
    pk["resource"] = dict(good, income=dict(good["income"], time={"perStructure": {"hq": 0.2, "shrine": 0.1}}))
    json.dump(pk, open(pj, "w"))
    rc, out = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                  {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    open(pj, "w").write(before)
    check("pack_check: section 7 lists the pack.json resource problems and the summary counts them",
          rc == 0 and '7. pack.json "resource" values the plugin refuses, ignores or cannot match: 1' in out and "income.time.perStructure.shrine" in out and
          "resource problems 1" in out, out[-700:])
    rc, out = run([sys.executable, os.path.join(HERE, "pack_check.py"), repo, "--runs", os.path.join(tmp, "runs")],
                  {"SPEECH_ROOTS": root, "DOWROOT": os.path.join(tmp, "none")})
    check("pack_check: a pack without a resource block says so", rc == 0 and '7. pack.json "resource": none' in out and "resource problems n/a" in out, out[-400:])

    src = open(os.path.join(HERE, "..", "plugin", "Resource.cs"), encoding="utf-8").read()
    m = re.search(r"Kinds = \{([^}]*)\}", src)
    check("plugin/Resource.cs: the entity kinds of kill/loss are pack_check's",
          m is not None and tuple(x.strip().strip('"') for x in m.group(1).split(",")) == pack_check.RESOURCE_KINDS, m.group(1) if m else "no Kinds")
    shared = re.search(r"SharedHandlers =\s*\{([^}]*)\}", src)
    check("plugin/Resource.cs: the command point handlers are hooked on the SpaceMarine class alone (one native function for three brokers)",
          shared is not None and "OnUnitRemoved" in shared.group(1) and "foreach (var m in SharedHandlers) Pre(h, typeof(SpaceMarineResourceBroker)" in src and
          len(re.findall(r"typeof\((?:AdeptusMechanicus|Necron)ResourceBroker\), (?!\"OnEntityConverted\")", src)) == 0 and
          src.count('"OnBattleSlotChanged", nameof(') == 2, shared.group(1) if shared else "no SharedHandlers")

    rd = os.path.join(tmp, "resource-run")
    os.makedirs(os.path.join(rd, "factions"))
    line = ("resource dke slot 1: Soul Essence, meter {m}/70 (step {st} of 7), +{k} kills ({kn}), +0 losses (0), +{t} time, +0 damage, +{c} capture ({cn}) since the last line, "
            "donor income calls skipped {sk}; totals: kills {K} ({Kn}), losses 0 (0), time {T}, damage 0, capture {C} ({Cn}), all {A} in {g} grants over {s} s, skipped {S}; "
            "Waaagh slot, donor income off, income modifier 1, damage the donor counted {d}; buildings counted: hq x1; 30 buildings followed, 14 resource points seen")
    open(os.path.join(rd, "factions", "factions.log"), "w", encoding="utf-8").write("\n".join([
        '10:00:01.000 dke: resource "Soul Essence" in the Ork Waaagh slot: kill model 0.28, 0.2 a minute per hq, 0.5 per point captured; donor income off',
        "10:00:02.000 hooked OrkResourceBroker.Plan (resource)", "10:00:02.100 hooked OrkResourceBroker.OnEntitySpawned (resource)",
        "10:00:02.200 hooked StatisticSystem.OnEntityRemoved (resource)",
        "10:00:20.000 battle slot 1: Ork, heroes [unit_dke_archon], AI Skirmish, PACK dke; scheme ''",
        "10:00:20.100 battle slot 4: Ork, heroes [unit_ork_x], AI Skirmish; scheme ''",
        "10:00:20.200 resource dke slot 1: Soul Essence (Waaagh slot of the Ork broker): kill model 0.28, 0.2 a minute per hq, 0.5 per point captured; donor income off",
        "10:01:20.000 " + line.format(m="10.7", st=3, k="0", kn=0, t="0.2", c="0.5", cn=1, sk=900, K="0", Kn=0, T="0.2", C="0.5", Cn=1, A="0.7", g=3, s=60, S=900, d="0"),
        "10:01:20.100 resource stock slot 4 (Ork): Waaagh, meter 10/70 (step 2 of 7), damage the broker counted 0 (+0 since the last line), meter at the first look 10, 60 s",
        "10:01:20.200 resource stock slot 2 (SpaceMarine): CommandPoints, meter 0.4/-, damage the broker counted 0 (+0 since the last line), meter at the first look 0, 60 s",
        "10:03:20.000 " + line.format(m="15.9", st=3, k="4.2", kn=15, t="0.4", c="0.5", cn=1, sk=1800, K="4.2", Kn=15, T="0.6", C="1", Cn=2, A="5.8", g=12, s=180, S=2700, d="5200"),
        "10:03:20.100 resource stock slot 4 (Ork): Waaagh, meter 16/70 (step 3 of 7), damage the broker counted 9000 (+9000 since the last line), meter at the first look 10, 180 s",
        "10:03:20.200 resource stock slot 2 (SpaceMarine): CommandPoints, meter 1.2/-, damage the broker counted 4000 (+4000 since the last line), meter at the first look 0, 180 s",
        "10:03:21.000 resource: grant failed: Exception: made up", ""]))
    rc, text = run([sys.executable, os.path.join(HERE, "match_summary.py"), rd, "dke", "--no-write"])
    body = text.split("## Resource", 1)[1].split("\n## ", 1)[0] if "## Resource" in text else ""
    check("match_summary.py Resource: the rule as loaded and as it started, hooks counted, faults counted",
          rc == 0 and 'pack.json: `resource "Soul Essence" in the Ork Waaagh slot' in body and "rule in this battle: `dke slot 1: Soul Essence (Waaagh slot of the Ork broker)" in body and
          "hooks installed for it: 3" in body and "faults (`resource: ... failed`, `could not hook`): **1**" in body, body[:900])
    check("match_summary.py Resource: totals per source with points a minute, calls skipped, the meter over time",
          "| kills | 4.2 | 15 | 1.40 |" in body and "| capture | 1 | 2 | 0.33 |" in body and "| **all** | 5.8 | 12 grants | 1.93 |" in body and
          "donor income calls skipped: **2700**" in body and "meter over time: 0 s 10.7/70 step 3, 120 s 15.9/70 step 3" in body and
          "Waaagh slot, donor income **off**" in body and "0 s 0/0/0.2/0/0.5, 120 s 4.2/0/0.4/0/0.5" in body, body[:1600])
    check("match_summary.py Resource: one stock slot of the same resource beside it (the Ork slot, not the SpaceMarine one)",
          "### slot 4: stock Ork (the control: the donor's own income)" in body and "meter over time: 0 s 10/70 step 2, 120 s 16/70 step 3" in body and
          "4500 a minute between the first and the last line" in body and "+6.00 in 120 s (+3.00 a minute, spending included)" in body and "stock SpaceMarine" not in body, body[-900:])
    rc, text = run([sys.executable, os.path.join(HERE, "match_summary.py"), os.path.join(tmp, "match-run"), "tau", "--no-write"])
    check("match_summary.py Resource: a log without resource lines says so", rc == 0 and "## Resource" in text and "no `resource <pack> slot N:` census line" in text)

    # pack_snapshot.py: a copy of a pack with the block from a tables file, the repo itself untouched
    import pack_snapshot
    commented = '{\n  // a comment\n  "id": "tst",\n  "heroes": [ { "id": "a" } ]\n}\n'
    merged = pack_snapshot.load_jsonc(pack_snapshot.with_block(commented, good))
    check("pack_snapshot.with_block: the block goes in before the closing brace, comments kept", merged["resource"] == good and merged["id"] == "tst" and
          "// a comment" in pack_snapshot.with_block(commented, good))
    tables = os.path.join(tmp, "tables.json")
    json.dump({"tst": good, "other": {"name": "X"}}, open(tables, "w"))
    snap = os.path.join(tmp, "snap")
    rc, out = run([sys.executable, os.path.join(HERE, "pack_snapshot.py"), snap, repo, "--tables", tables, "--donor-income", "true"])
    copy = os.path.join(snap, os.path.basename(repo), "pack", "pack.json")
    got = json.load(open(copy)) if os.path.exists(copy) else {}
    check("pack_snapshot.py: writes the copy with the block (donorIncome as asked), prints PACKS=, leaves the repo's pack.json alone",
          rc == 0 and got.get("resource", {}).get("name") == "Soul Essence" and got["resource"]["donorIncome"] is True and
          out.strip().splitlines()[-1].startswith("PACKS='" + snap) and open(pj).read() == before and
          os.path.exists(os.path.join(snap, os.path.basename(repo), "pack", "mapping.json")), out[-400:])
    pk2 = json.loads(before)
    pk2["resource"] = {"name": "Own"}
    json.dump(pk2, open(pj, "w"))
    rc, out = run([sys.executable, os.path.join(HERE, "pack_snapshot.py"), snap, repo, "--tables", tables])
    kept = json.load(open(copy))["resource"]
    open(pj, "w").write(before)
    check("pack_snapshot.py: a pack's own resource block is kept", rc == 0 and kept == {"name": "Own"} and "its own resource block kept" in out, out[-300:])
    # the numbers themselves live in each pack repository's pack.json (one place); checked when the repos are there
    root = os.path.dirname(os.path.dirname(HERE))
    found = {}
    for d in sorted(os.listdir(root)):
        pj2 = os.path.join(root, d, "pack", "pack.json")
        if d.startswith("dow4-") and os.path.isfile(pj2) and not os.path.isfile(os.path.join(root, d, ".git")):
            try:
                pk3 = json.loads("\n".join(l for l in open(pj2, encoding="utf-8").read().splitlines() if not l.lstrip().startswith("//")))
            except ValueError:
                continue
            if pk3.get("donor") and "resource" in pk3:
                found[pk3["id"]] = pack_check.resource_problems(pk3["resource"], pk3["donor"])
    if found:
        check("pack repositories next to this one: every pack.json resource block is without a problem",
              all(v == [] for v in found.values()), {k: v for k, v in found.items() if v})


def test_better_models(tmp):
    """better_models.py on made-up Steam folders: finding the games, installing, keeping the player's files, removing."""
    import better_models as bm
    steam, second = os.path.join(tmp, "steam"), os.path.join(tmp, "second drive")
    for d in (steam, second):
        os.makedirs(os.path.join(d, "steamapps", "common"))
    with open(os.path.join(steam, "steamapps", "libraryfolders.vdf"), "w") as f:
        f.write('"libraryfolders"\n{\n "0" { "path" "%s" }\n "1" { "path" "%s" "apps" { "1295500" "1" } }\n}\n' % (steam, second.replace("\\", "\\\\")))

    def app(lib, appid, folder, flags):
        os.makedirs(os.path.join(lib, "steamapps", "common", folder), exist_ok=True)
        with open(os.path.join(lib, "steamapps", f"appmanifest_{appid}.acf"), "w") as f:
            f.write('"AppState"\n{\n "appid" "%s"\n "StateFlags" "%d"\n "installdir" "%s"\n}\n' % (appid, flags, folder))

    app(steam, bm.DOW4, "DawnOfWar4", 4)
    app(second, bm.BATTLESECTOR, "Warhammer 40000 Battlesector", 1026)
    libs = bm.libraries(bm.steam_roots(steam))
    check("better_models.py: finds the Steam library on another drive, and a game still downloading is not installed",
          len(libs) == 2 and bm.find_app(libs, bm.BATTLESECTOR) == (None, "installing") and bm.find_app(libs, "1") == (None, "missing"), libs)
    app(second, bm.BATTLESECTOR, "Warhammer 40000 Battlesector", 4)
    game = bm.find_app(libs, bm.DOW4)[0]
    plug = os.path.join(game, "DawnOfWar4", "BepInEx", "plugins")
    check("better_models.py: finds the installed game; no target while the pack is not there",
          bm.find_app(libs, bm.BATTLESECTOR)[1] == "installed" and bm.plugin_folders(game, "tau") == [], game)
    def installed(folder, pack, version):
        d = os.path.join(plug, folder, "packs", pack)
        os.makedirs(d)
        open(os.path.join(d, "pack.json"), "w").close()
        if version:
            with open(os.path.join(d, "needs-plugin.txt"), "w") as f:
                f.write(version)
        return os.path.join(d, "models", "override")

    installed("DoW4Factions", "tyr", "")
    to = bm.plugin_folders(game, "tyr")
    check("better_models.py: the installed pack's folder is the target", len(to) == 1, to)
    old, new = installed("DoW4Factions", "tau", "0.9.0"), installed("DoW4Tau", "tau", "0.10.0")
    check("better_models.py: of a pack installed twice the newer one is the target, and --remove looks in both",
          bm.plugin_folders(game, "tau") == [new] and bm.plugin_folders(game, "tau", every=True) == [old, new], bm.plugin_folders(game, "tau"))

    src, at = os.path.join(tmp, "made"), to[0]
    os.makedirs(src)
    os.makedirs(at)

    def put(folder, name, text):
        with open(os.path.join(folder, name), "w") as f:
            f.write(text)

    def get(name):
        with open(os.path.join(at, name)) as f:
            return f.read()

    for m in ("a", "b"):
        put(src, m + ".tyrm", "new " + m)
        put(src, m + ".json", "{}")
    put(at, "b.tyrm", "the player's own")
    first = bm.install(src, at, ["a", "b"])
    check("better_models.py: installs, and leaves an override of the player's own alone",
          first == (1, ["b"]) and get("a.tyrm") == "new a" and get("b.tyrm") == "the player's own" and not os.path.exists(os.path.join(at, "b.json")), first)
    put(src, "a.tyrm", "newer a")
    again = bm.install(src, at, ["a"])
    check("better_models.py: a second run replaces its own files", again == (1, []) and get("a.tyrm") == "newer a", again)
    bm.install(src, at, ["b"], force=True)
    put(at, "b.tyrm", "edited since")
    gone = bm.remove(at)
    check("better_models.py --remove: takes out its own files only, not one changed since",
          gone == (3, ["b.tyrm"]) and os.listdir(at) == ["b.tyrm"], (gone, os.listdir(at)))

    import types
    half = bm.missing_for_sm2(types.SimpleNamespace(sm2_tools=None), libs)
    check("better_models.py: says that Space Marine 2 needs its Mod Tools", half[0] is None and "Mod Tools" in half[1], half)

    repo = os.path.join(tmp, "eldar-like")
    os.makedirs(os.path.join(repo, "pack"))
    put(os.path.join(repo, "pack"), "pack.json", '{"id": "nope", "name": "Nobody"}')
    rc, out = run([sys.executable, os.path.join(HERE, "better_models.py"), repo, "--steam", steam])
    check("better_models.py: a pack without better models says so and is no error", rc == 0 and "no better models known" in out, out[-300:])
    put(os.path.join(repo, "pack"), "pack.json", '{"id": "eld", "name": "Eldar"}')
    rc, out = run([sys.executable, os.path.join(HERE, "better_models.py"), repo, "--steam", steam, "--check"])
    check("better_models.py --check: Eldar come from Dawn of War III", rc == 0 and "Dawn of War III" in out and "banshee" in out, out[-400:])
    put(os.path.join(repo, "pack"), "pack.json", '{"id": "tyr", "name": "Tyranids"}')
    rc, out = run([sys.executable, os.path.join(HERE, "better_models.py"), repo, "--steam", steam, "--check"])
    check("better_models.py --check: names both games and changes nothing", rc == 0 and "goes to:" in out and not os.path.exists(os.path.join(repo, "out")), out[-400:])
    os.remove(os.path.join(second, "steamapps", f"appmanifest_{bm.BATTLESECTOR}.acf"))
    rc, out = run([sys.executable, os.path.join(HERE, "better_models.py"), repo, "--steam", steam, "--yes"])
    check("better_models.py: without Battlesector the pack's models stay, no error, and --yes does not start a download",
          rc == 0 and "not installed in Steam" in out and "own models stay" in out, out[-400:])


def test_dow3():
    """The Dawn of War III readers on made-up data: rotation packing, archive index, clip clean-up, colours, the table."""
    try:
        import numpy as np
        import dow3_files as d3
        import dow3_glb as dg
    except ImportError as e:
        print(f"skip Dawn of War III tools: {e}")
        return
    rng = np.random.default_rng(3)
    q = rng.normal(size=(200, 4))
    q /= np.linalg.norm(q, axis=1, keepdims=True)
    packed = np.zeros((200, 3), "<u2")
    for i, v in enumerate(q):
        k = int(np.argmax(np.abs(v)))
        a = [int(round(x * 0x3FFF * 2 ** 0.5)) + 0x3FFF for x in np.delete(v, k)]
        packed[i] = a[0] | (k & 1) << 15, a[1] | (k >> 1) << 15, a[2] | (v[k] < 0) << 15
    off = np.abs(dg.unpack_rotations(packed) - q).max()
    check("dow3_glb.py: 48 bit rotations come back", off < 1e-3, off)

    body = struct.pack("<4s4sIII", b"DATA", b"INFO", 1, 3, 2) + b"n\0" + b"abc"
    b = b"Relic Chunky\r\n\x1a\0" + struct.pack("<II", 4, 1) + struct.pack("<4s4sIII", b"FOLD", b"MODL", 1, len(body), 0) + body
    c = d3.chunky(b).first("INFO")
    check("dow3_files.py: nested chunks", c is not None and c.name == "n" and c.data() == b"abc", c)

    unit = dg.Unit.__new__(dg.Unit)
    unit.bones = [("root", -1, np.eye(4), np.eye(4)), ("gun", 0, np.eye(4), np.eye(4))]
    unit.index, unit.held = {"root": 0, "gun": 1}, {"gun"}
    v = np.zeros((5, 2, 12))
    v[:, 0, 2], v[:, 1, 0], v[:, 0, 1] = np.arange(5) * 2, [0, 0, 1, 5, 9], np.arange(5)
    w = dg.settle(unit, ["root", "gun"], v)
    check("dow3_glb.py: a death stays within 2 m, keeps its fall and its weapon",
          abs(w[-1, 0, 2] - 2) < 1e-6 and (w[:, 0, 1] == v[:, 0, 1]).all() and not w[:, 1, 0].any(), w[-1])

    px = np.array([[[0.0, 0.0, 0.5], [0.5, 0.0, 0.0], [0.4, 0.4, 0.4]]])
    n = dg.swap_colours(px, [[200, 280, "808080"]])
    check("dow3_glb.py: swap changes the hues named and no other",
          n[0, 0, 0] == n[0, 0, 2] and (n[0, 1:] == px[0, 1:]).all(), n)

    with open(os.path.join(HERE, "dow3.json"), encoding="utf-8") as f:
        table = json.load(f)
    odd = [f"{p}/{m}" for p, t in table.items() if isinstance(t, dict) for m, e in t["models"].items()
           if not (e.get("idle") and e.get("die") and e["meshes"] and e["skeleton"] and 0.2 < e["scale"] < 3
                   and all(len(c) == 6 for c in e.get("tint", {}).values()))]
    check("dow3.json: every entry is complete", not odd, odd)


def test_sm2():
    """Space Marine 2 as a source: the tables and the arithmetic, on made-up data (nothing of that game is needed)"""
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        print("skip the sm2 checks (no numpy or Pillow in this python)")
        return
    import sm2
    import sm2_swarm
    with open(os.path.join(HERE, "sm2.json"), encoding="utf-8") as f:
        table = json.load(f)
    rows = {n: r for k, v in table.items() if k != "_comment" for n, r in v["models"].items()}
    bad = [n for n, r in rows.items() if not all(r.get(k) for k in ("tpl", "scale", "idle", "move", "die"))
           or not (r.get("tris") or "lod" in r or "swarm" in r)]
    check("sm2.json: every model has a name, a size and clips to stand, move and die", rows and not bad, bad)
    lost = [n for n, r in rows.items() for c in sum(r.get("borrow", {}).values(), []) if c not in sum((r.get(k, []) for k in ("idle", "move", "melee", "fire", "die")), [])]
    lost += [n for n, r in rows.items() if "swarm" in r for k in ("idle", "move", "melee", "fire", "die") for c in r.get(k, []) if c not in r["swarm"]["clips"]]
    check("sm2.json: borrowed clips are used, swarm clips are there", not lost, lost)

    grey = Image.new("RGB", (8, 4), (100, 100, 100))
    mask = Image.new("RGB", (8, 4))
    mask.paste((255, 0, 0), (0, 0, 4, 4))
    a = np.asarray(sm2.painted(grey, mask, {"r": "800000"}))
    check("sm2: paint goes where the mask is and nowhere else", a[0, 0].tolist() == [128, 0, 0] and a[0, 7].tolist() == [100, 100, 100], a[0].tolist())
    two = Image.new("RGB", (8, 4), (20, 60, 200))
    two.paste((200, 60, 20), (4, 0, 8, 4))
    a = np.asarray(sm2.swapped(two, [[180, 260, "202020"]]))
    check("sm2: a hue in the picture is swapped, others stay", a[0, 0].tolist() == [32, 32, 32] and a[0, 7].tolist() == [200, 60, 20], a[0].tolist())

    one, turn = np.ones(3), lambda deg: np.array([0, 0, np.sin(np.radians(deg) / 2), np.cos(np.radians(deg) / 2)])
    rest = {"HANDR": (np.array([1.0, 0, 0]), turn(0), one), "GUN_ANIM": (np.zeros(3), turn(0), one), "Gun_pose": (np.zeros(3), turn(0), one)}
    names = list(rest)
    clip = lambda hand, gun: dict(names=names, frames=len(hand), pos=np.array([[h[0], [0, 0, 0], g] for h, g in zip(hand, gun)], float),
                                  rot=np.array([[turn(h[1]), turn(0), turn(0)] for h in hand]))
    live, dead = clip([([1, 0, 0], 0)], [[1, 0.5, 0]]), clip([([1, 0, 0], 0), ([0, 2, 0], 90)], [[9, 9, 9], [9, 9, 9]])
    sm2.gripped(dead, live, "Gun_pose", rest, {"Gun_pose": "GUN_ANIM"}, "HANDR")
    check("sm2: a dying model keeps its weapon in the hand", np.allclose(dead["pos"][:, 2], [[1, 0.5, 0], [-0.5, 2, 0]], atol=1e-6), dead["pos"][:, 2].tolist())

    rng = np.random.default_rng(4)
    body = rng.uniform(-1, 1, (40, 3))
    frames = np.stack([np.where(np.arange(40)[:, None] < 20, body, body @ sm2.compose([0, 0, 0], turn(d), one)[:3, :3] + [3, 0, d / 90]) for d in (0, 30, 60, 90)])
    frames[0] = np.where(np.arange(40)[:, None] < 20, body, body + [3, 0, 0])
    r, t_, weight, err = sm2_swarm.skeleton(frames, 2, 8)
    check("sm2_swarm: finds the two bones of a thing that moves in two parts", err < 1e-3 and np.allclose(weight.sum(1), 1, atol=1e-6), err)


def test_paint(tmp):
    """tools/pack_paint.py: team colour files read and rewritten, and the mixing formula."""
    try:
        import numpy as np
        import pack_paint
    except (ImportError, SystemExit) as e:
        print(f"skip the paint checks ({e})")
        return
    f, g = os.path.join(tmp, "a.teamcolour"), os.path.join(tmp, "b.teamcolour")
    one = "\t%s = \r\n\t{\r\n\t\tb = %d,\r\n\t\tg = %d,\r\n\t\tr = %d,\r\n\t},\r\n"
    open(f, "w", newline="").write('x = {\r\n\tforce_name = "Test Sept",\r\n' + one % ("Primary", 3, 2, 1) + one % ("Trim", 9, 8, 7) + one % ("Secondary", 6, 5, 4)
                                   + one % ("Weapons", 12, 11, 10) + "}\r\n")
    name, c = pack_paint.tc_read(f)
    check("paint: a team colour file is read", (name, c) == ("Test Sept", {"Primary": [1, 2, 3], "Secondary": [4, 5, 6], "Trim": [7, 8, 9]}), str((name, c)))
    pack_paint.pure_colours(f, g, True)
    c = pack_paint.tc_read(g)[1]
    check("paint: the measuring file has pure colours and keeps the rest", [c[k] for k in pack_paint.KEYS] == [[255, 0, 0], [0, 255, 0], [0, 0, 255]]
          and "r = 10" in open(g).read(), str(c))
    table = [{"primary": [100, 50, 0], "secondary": [0, 0, 0], "trim": [0, 0, 0]}, {"primary": [0, 50, 100], "secondary": [0, 0, 0], "trim": [0, 0, 0]}]
    F, k = np.zeros((1, 2, 3), np.float32) + .4, np.zeros((1, 2, 3), np.float32)
    k[0, 0, 0] = .5
    out = pack_paint.recolour(F, k, table, 1)
    check("paint: a share moves its point by the colour difference, no share leaves it", np.allclose(out[0, 0], [.4 - 50 / 255, .4, .4 + 50 / 255], atol=1e-3)
          and np.allclose(out[0, 1], .4), str(out))
    check("paint: the first scheme changes nothing", np.array_equal(pack_paint.recolour(F, k, table, 0), F))

    # the light and shade step lays a little grey over dark places; it must not count as army colour
    from surface_glb import lift
    red, iron = np.array([[170, 0, 10]] * 3, np.float32) / 255, np.array([[141, 141, 141]] * 3, np.float32) / 255
    k0 = np.zeros((40, 3), np.float32)
    k0[:, 0] = np.linspace(.12, .6, 40)  # dark red to full red, nothing else in the picture
    made_red, times = lift(k0 @ red)[:2]
    grey = made_red + (k0[None] * pack_paint.gains(times[None], red))[0] @ (iron - red)
    check("paint: dark red armour with the grey lift comes out grey in a grey scheme", float(np.ptp(grey, axis=1).max()) < 1.5 / 255
          and float(np.ptp(made_red, axis=1).min()) > 30 / 255, str((grey * 255).round(1).tolist()[::13]))
    g3 = pack_paint.gains(np.full((1, 1), 2., np.float32), np.array([[42, 42, 42], [170, 0, 10], [208, 155, 69]], np.float32) / 255)
    check("paint: only the shares of a grey or black army colour are held at 1.1", np.allclose(g3, [[[1.1, 2, 2]]]), str(g3))

    # a model converted in colours of its own (the Chaos legions' daemons)
    made = [20, 50, 60, 0, 0, 0, 0, 0, 0]
    out = pack_paint.recolour(F, k, table, 1, np.array(made, np.float32).reshape(3, 3) / 255)
    check("paint: a model made in other colours is counted from those", np.allclose(out[0, 0], [.4 - 10 / 255, .4, .4 + 20 / 255], atol=1e-3), str(out[0, 0]))
    first = np.array([[100, 50, 0], [0, 0, 0], [0, 0, 0]], np.float32) / 255
    god = os.path.join(tmp, "god.teamcolour")
    open(god, "w", newline="").write(one % ("Primary", 60, 50, 20) + one % ("Trim", 0, 0, 0) + one % ("Secondary", 0, 0, 0))
    row = ["fiend", "/x/fiend.whm", god, ""]
    own, missing = pack_paint.painted_in(row, {"paintedIn": made}, first)
    check("paint: \"paintedIn\" that names the model's own colour file is accepted", missing is None and np.allclose(own.ravel() * 255, made, atol=1e-3), str((own, missing)))
    check("paint: a missing \"paintedIn\" is told", pack_paint.painted_in(row, {}, first)[1] == made)
    check("paint: a model in the first scheme's colours needs none", pack_paint.painted_in([], {}, first)[1] is None)
    try:
        said = str(pack_paint.painted_in(row, {"paintedIn": [1] * 9}, first))
    except RuntimeError as e:
        said = str(e)
    check("paint: a wrong \"paintedIn\" is refused", "was converted in [20, 50, 60" in said, said)

    # a building whose picture the pack's own tool has made wider (Custodes headquarters)
    real, pack_paint.picture = pack_paint.picture, lambda glb: (np.zeros((4, 8, 3), np.float32), None)
    try:
        said = str(pack_paint.building(tmp, "bld_hq", os.path.join(tmp, "bld_hq.glb"), {"buildings": {}}, tmp, first))
    except Exception as e:  # noqa: BLE001 the kind of error is what is tested
        said = f"{type(e).__name__}: {e}"
    pack_paint.picture = real
    check("paint: a building the pack's own tool put together is refused in words", said.startswith("RuntimeError: made by the pack's own tool") and "8 x 4" in said, said)

    # which converter made a model: a generated art.tsv beside the models of an older converter must not change the answer
    repo = os.path.join(tmp, "paint_repo")
    for d in ("pack", "tools", "out/glb"):
        os.makedirs(os.path.join(repo, d))
    open(os.path.join(repo, "tools", "convert_all.sh"), "w").write('T=art/ebps/troops\nCORE=(\n  "Tyranids_Art $T/warrior.whm warrior vis_a,vis_b"\n)\n')
    tsv, job = os.path.join(repo, "pack", "art.tsv"), os.path.join(repo, "out", "glb", "warrior.job")

    def told(name):
        try:
            return pack_paint.recipe(repo, name, pack_paint.art(repo))
        except RuntimeError as e:
            return str(e)
    without = told("warrior")
    open(tsv, "w").write("warrior\t/x/warrior.whm\trace/a.teamcolour\t--bake all\ntank\t/x/tank.whm\trace/a.teamcolour\t--bake all\n")
    check("paint: an older converter's model is measured with that converter, with and without pack/art.tsv",
          without == told("warrior") and without[-2:] == ["--vis vis_a,vis_b", "old"] and without[1].endswith("Tyranids_Art/Data/art/ebps/troops/warrior.whm"), str(without))
    check("paint: a model that only pack/art.tsv names is measured from there", told("tank")[1] == "/x/tank.whm", str(told("tank")))
    open(job, "w").close()
    check("paint: a model pack_convert.sh made is measured from pack/art.tsv", told("warrior")[1] == "/x/warrior.whm", str(told("warrior")))
    os.remove(tsv)
    check("paint: without its pack/art.tsv it is refused, not measured another way", "pack/art.tsv is not there" in told("warrior"), str(told("warrior")))

    # and whatever the lists say: the measuring conversions must give the model's own picture back
    from remake_colours import write_glb

    def glb(name, uv, extras=None):
        doc = {"asset": {"version": "2.0", "extras": extras or {}}, "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": 24}],
               "accessors": [{"bufferView": 0, "componentType": 5126, "count": 3, "type": "VEC2"}], "buffers": [{"byteLength": 24}],
               "meshes": [{"primitives": [{"attributes": {"TEXCOORD_0": 0}}]}]}
        write_glb(os.path.join(tmp, name), doc, np.array(uv, np.float32).tobytes())
        return os.path.join(tmp, name)

    def refused(*a):
        try:
            pack_paint.matches(*a)
        except RuntimeError as e:
            return str(e)
        return ""
    uv = [[0, 0], [1, 0], [0, 1]]
    base, same, other, gold = glb("m.glb", uv), glb("m0.glb", uv), glb("m1.glb", [[0, 0], [.5, 0], [0, 1]]), glb("m2.glb", uv, {"gild": {}})
    own = np.array([[.8, .2, .2], [.1, .5, .1], [0, 0, 1]], np.float32)
    share, black = np.zeros((10, 10, 3), np.float32), np.full((10, 10, 3), .1, np.float32)
    share[:5, :, 0], share[5:, :, 1] = .6, .4
    now = black + share @ own
    painted = now.copy()
    painted[:2] = [.2, .6, .2]  # a fifth of the model has another picture
    check("paint: the right conversions are accepted", refused(base, [same, same], black + share, black, now, own) == "")
    check("paint: conversions with another picture are refused", "20% of its painted surface" in refused(base, [same, same], black + share, black, painted, own),
          refused(base, [same, same], black + share, black, painted, own))
    check("paint: conversions with another layout are refused", "layout is another one" in refused(base, [same, other], black + share, black, now, own))
    check("paint: a model gilded after its conversion is not refused for that", refused(gold, [same, same], black + share, black, painted, own) == "")

    known = os.path.join(tmp, "schemes.json")
    json.dump([{"id": "a"}, {"id": "lost"}, {"id": "b"}, {"id": "unwanted"}], open(known, "w"))
    with contextlib.redirect_stdout(io.StringIO()) as said:
        ids = [x["id"] for x in pack_paint.keep_known([{"id": "a"}, {"id": "b"}], known, ["unwanted"])]
    check("paint: a scheme whose team colour file is missing stays where it was, and it says so", ids == ["a", "lost", "b"] and "lost" in said.getvalue(), str(ids))


def test_surface(tmp):
    """Surface maps: the picture blocks in a .tyrm, the layout, and (with Blender) a whole model."""
    try:
        import numpy as np
        from PIL import Image
        import surface_glb
        import glb2tyrm
    except ImportError as e:
        print(f"skip the surface checks ({e})")
        return
    import io
    a = np.zeros((16, 32, 4), np.uint8)
    a[:8] = (250, 0, 0, 255)
    a[8:] = (0, 0, 250, 90)
    b = io.BytesIO()
    Image.fromarray(a).save(b, "PNG")
    d = glb2tyrm.dds(b.getvalue(), True)
    if d[:4] == b"DDS ":
        h, w, mips = struct.unpack_from("<I", d, 12)[0], struct.unpack_from("<I", d, 16)[0], struct.unpack_from("<I", d, 28)[0]
        sizes = sum(max(1, (32 >> i) // 4) * max(1, (16 >> i) // 4) * 16 for i in range(6))
        check("glb2tyrm: DXT5 picture with every smaller size", (w, h, mips, d[84:88]) == (32, 16, 6, b"DXT5") and len(d) == 128 + sizes,
              str((w, h, mips, len(d) - 128, sizes)))
        first = np.asarray(Image.open(io.BytesIO(d)).convert("RGBA"))[0, 0]
        check("glb2tyrm: DXT rows go bottom row first", first[2] > 200 and first[0] < 40, str(first))
    else:
        print("skip the DXT checks (this Pillow cannot write DXT)")
    odd = io.BytesIO()
    Image.new("RGB", (20, 16)).save(odd, "PNG")
    check("glb2tyrm: a picture of odd size stays a PNG", glb2tyrm.dds(odd.getvalue(), False)[:4] == b"\x89PNG")

    sq = np.array([[(0, 0), (9, 0), (9, 9)], [(0, 0), (9, 9), (0, 9)]], float)
    twice = np.concatenate([sq, sq])
    isl = surface_glb.unfold(np.zeros(4, int), twice)
    check("surface: a piece lying over itself is taken apart", len(set(isl)) == 2 and isl[0] != isl[2] or isl[0] != isl[3], str(isl))
    check("surface: a flat piece stays whole", len(set(surface_glb.unfold(np.zeros(2, int), sq))) == 1)
    tri, _w, over = surface_glb.rasterise(sq / 10, 64)
    check("surface: drawing covers the square once", over == 0 and abs((tri >= 0).mean() - 0.81) < 0.05, f"{over} {(tri >= 0).mean()}")
    img = np.zeros((64, 64, 1), np.float32)
    have = np.zeros((64, 64), bool)
    img[10, 10], have[10, 10] = 0.7, True
    check("surface: empty points take the nearest colour", abs(float(surface_glb.fill(img, have).min()) - 0.7) < 1e-4)

    blender = os.environ.get("BLENDER") or surface_glb.BLENDER
    if not os.access(blender, os.X_OK) or os.environ.get("NO_BLENDER_TEST"):
        print("skip the whole-model surface check (no Blender)")
        return
    src, dst = os.path.join(tmp, "skin.glb"), os.path.join(tmp, "skin.surface.glb")
    write_glb(src)
    r = subprocess.run([sys.executable, os.path.join(HERE, "surface_glb.py"), src, dst, "--size", "256"], capture_output=True, text=True,
                       env=dict(os.environ, BLENDER=blender))
    if not os.path.exists(dst):
        check("surface: a skinned model comes out", False, (r.stdout + r.stderr)[-500:])
        return
    o, n = surface_glb.Glb(src), surface_glb.Glb(dst)
    p, q = o.j["meshes"][0]["primitives"][0], n.j["meshes"][0]["primitives"][0]
    oi, ni = o.acc(p["indices"]).reshape(-1), n.acc(q["indices"]).reshape(-1)
    same = all(np.array_equal(o.acc(p["attributes"][k])[oi], n.acc(q["attributes"][k])[ni])
               for k in ("POSITION", "NORMAL", "JOINTS_0", "WEIGHTS_0"))
    check("surface: places, normals and weights are untouched", same)
    clips = [[(o_.acc(s["input"]).tobytes(), o_.acc(s["output"]).tobytes()) for a_ in o_.j["animations"] for s in a_["samplers"]] for o_ in (o, n)]
    check("surface: animations are untouched", clips[0] == clips[1] and len(clips[0]) == 3)
    m = n.j["materials"][0]
    check("surface: one material with normal, metal and occlusion maps", len(n.j["materials"]) == 1 and "normalTexture" in m
          and "occlusionTexture" in m and "metallicRoughnessTexture" in m["pbrMetallicRoughness"])
    out = os.path.join(tmp, "skin.tyrm")
    r = subprocess.run([sys.executable, os.path.join(HERE, "glb2tyrm.py"), dst, out], capture_output=True, text=True)
    info = json.loads(r.stdout.strip().splitlines()[-1]) if r.returncode == 0 else {}
    check("surface: the runtime file has the maps and the clips", info.get("maps") == 1 and len(info.get("clips", [])) == 3, r.stderr[-300:])

    # a part made lighter: the corner held by "tip", not the two held by "root"
    lit = os.path.join(tmp, "skin.lit.glb")
    r = subprocess.run([sys.executable, os.path.join(HERE, "surface_glb.py"), src, lit, "--size", "256", "--lighten", "^tip$:1.4:10"], capture_output=True, text=True,
                       env=dict(os.environ, BLENDER=blender))
    if not os.path.exists(lit):
        check("surface: --lighten", False, (r.stdout + r.stderr)[-500:])
        return
    t = surface_glb.Glb(lit)

    def corner(g, k):
        q_ = g.j["meshes"][0]["primitives"][0]
        i = g.acc(q_["indices"]).reshape(-1)
        uv = g.acc(q_["attributes"]["TEXCOORD_0"])[i]
        x, y = np.clip((uv[k] * .9 + uv.mean(0) * .1) * 256, 0, 255).astype(int)
        return float(np.asarray(g.picture(0).convert("RGB"), np.float32)[y, x].mean())
    was, now = [corner(n, k) for k in range(3)], [corner(t, k) for k in range(3)]
    check("surface: --lighten makes the named joint's part lighter and leaves the rest", now[2] > was[2] * 1.35 and all(abs(now[k] - was[k]) < was[k] * .2 + 4 for k in (0, 1)), f"{was} {now}")
    import lighten_glb
    try:
        lighten_glb.lighten(dst, "^tip$:1.4:10")
        none = False
    except ValueError:
        none = True
    lighten_glb.lighten(dst, "^tip$|^root$:1.4:10")
    now = [corner(surface_glb.Glb(dst), k) for k in range(3)]
    check("lighten_glb: whole triangles only, and a stand-in's picture gets lighter", none and all(abs(now[k] - (was[k] * 1.4 + 10)) < 4 for k in range(3)), f"{none} {was} {now}")


def test_icons(tmp):
    """tools/icon_check.py: every state, and the faults of an icons.json."""
    repo = os.path.join(tmp, "dow4-icontest")
    for d in ("pack/icons", "out/cards"):
        os.makedirs(os.path.join(repo, d))
    for f in ("pack/icons/plates.png", "pack/icons/spare.png", "out/cards/tank.png", "out/cards/hall.png"):
        open(os.path.join(repo, f), "wb").close()
    tables = {"pack.json": {"id": "tst", "name": "Test", "donor": "Ork"},
              "mapping.json": {"models": {}, "units": {"ork_gunwagon*": "tank", "bdg_tst_hq*": "hall"}},
              "units.json": {"units": [{"id": "unit_tst_boss", "donor": "unit_spm_primarch_lion"}], "leaders": {"unit_ork_x": {"figure": "boss"}}, "ownUpgrades": ["upg_spm_hide"], "dropResearch": ["res_ork_dull"],
                             "icons": {"upg_ork_b": "upg_imp_b"}, "drop": {"unit_ork_x": ["upg_ork_gone"]},
                             "abilities": {"abi_tst_new": {"like": "abi_spm_smite"}, "abi_tst_open": {"like": "abi_nec_far"}, "abi_ork_shout": {"like": "abi_spm_cry"}, "abi_ork_jump": {"range": 5}}},
              "icons.json": {"icons": {"Icon_res_ork_armour": "plates", "upg_ork_one": "missing", "upg_ork_nobody": "plates", "abi_spm_lion_charge": "plates", "upg_spm_lion_charge": "plates", "abi_tst_new": "plates", "upg_tst_boss": "plates", "upg_spm_hide": "plates"}, "keep": {"Icon_upg_ork_plus": "fits"}}}
    for n, t in tables.items():
        json.dump(t, open(os.path.join(repo, "pack", n), "w"))
    rows = [("res_ork_a", "research", "Icon_res_ork_armour"), ("res_ork_b", "research", "Icon_res_ork_armour"), ("upg_ork_p", "upgrade", "Icon_upg_ork_plus"),
            ("upg_ork_j", "upgrade", "Icon_abi_ork_jump"), ("upg_ork_b", "upgrade", "Icon_upg_ork_b"), ("upg_ork_g", "upgrade", "Icon_upg_ork_gunwagon_gun"),
            ("upg_ork_z", "upgrade", "Icon_upg_ork_zap"), ("upg_ork_gone", "upgrade", "Icon_upg_ork_gone"), ("con_ork_hq_s1", "construction", "con_ork_hq_s1"),
            ("con_ork_wall_s1", "construction", "con_ork_wall_s1"), ("bdg_ork_post", "structure", "Generic_Icon_x"), ("res_ork_dull", "research", "Icon_res_ork_dull"), ("upg_ork_one", "upgrade", "Icon_upg_ork_one"),
            ("abi_ork_shout", "ability", ""), ("abi_ork_jump", "ability", "Icon_abi_ork_leap")]
    other = [{"id": "abi_spm_smite", "kind": "ability", "icon": "Icon_abi_spm_smite"}, {"id": "abi_spm_cry", "kind": "ability", "icon": "", "from": "upg_spm_cry"},
             {"id": "upg_spm_cry", "kind": "upgrade", "icon": "Icon_abi_spm_cry"}, {"id": "upg_spm_hide", "kind": "upgrade", "icon": "Icon_upg_spm_hide"}]
    icons = os.path.join(tmp, "icons.json")
    json.dump({"Ork": [{"id": i, "kind": k, "icon": n} for i, k, n in rows], "SpaceMarine": other}, open(icons, "w"))
    census = os.path.join(tmp, "imagekeys.tsv")
    open(census, "w").write("A$$Icon_abi_spm_smite\nA$$Icon_abi_spm_smite\ttank\tserved\nA$$Icon_res_ork_armour\nA$$Icon_res_ork_armour\tplates\tserved\n")
    code, said = run([sys.executable, os.path.join(HERE, "icon_check.py"), icons, repo, "--list", "--census", census])
    state = {" ".join(l[24:77].split()): l.split()[1] for l in said.splitlines() if l.startswith("  ") and "fault" not in l}
    check("icon states", state == {"Icon_res_ork_armour": "own", "Icon_upg_ork_plus": "keep", "Icon_abi_ork_jump": "ability", "Icon_upg_ork_b": "stock",
                                   "Icon_upg_ork_gunwagon_gun": "card", "Icon_upg_ork_zap": "DONOR", "con_ork_hq_s1": "own", "con_ork_wall_s1": "DONOR",
                                   "Icon_upg_ork_one": "own", "Icon_abi_spm_smite": "own", "like abi_nec_far": "ability", "Icon_abi_spm_cry": "ability", "leader boss": "own", "Icon_upg_spm_hide": "own",
                                   "Icon_abi_ork_leap": "ability", "Icon_abi_spm_lion_charge": "own", "Icon_abi_spm_lion_battlecry": "ability"}, str(state) + said)
    check("icons of a leader made from a campaign unit", "_lion_charge, which" not in said, said)
    check("icon faults", all(x in said for x in ("names upg_ork_nobody", "icons/missing.png is missing", "icons/spare.png is used by nothing", "Icon_abi_spm_smite: the match showed tank, not icons/plates"))
          and said.count("the match showed") == 1 and code == 1, said)


def test_words(tmp):
    """tools/text_check.py: the word swaps as in plugin/Names.cs. tools/pack_words.py: pairs from the tables, hand edits kept."""
    import text_check
    words = sorted([("Ork", "Daemon"), ("Deffkopta", "Drone"), ("Meganobz", "Terminators"), ("Waaagh!", "Favour")], key=lambda w: -len(w[0]))
    for was, want in (("Orky Orks", "Orky Daemons"), ("2 Deffkoptas", "2 Drones"), ("Meganobz.", "Terminators."),
                      ("Unlocked by gaining enough Waaagh! Build more", "Unlocked by gaining enough Favour. Build more"),
                      ("Insufficient Waaagh!", "Insufficient Favour"), ("Increases Waaagh! when built", "Increases Favour when built")):
        got = text_check.reword(words, was)
        check(f"words: {was}", got == want, got)
    repo = os.path.join(tmp, "dow4-wordtest")
    os.makedirs(os.path.join(repo, "pack"))
    json.dump({"id": "tst", "name": "Test", "donor": "Ork"}, open(os.path.join(repo, "pack", "pack.json"), "w"))
    json.dump({"prefixes": {"unit_tst_deffkopta": "Drone", "bdg_tst_hq": "Rift"}, "weapons": {"rokkit": "Mortar"}, "words": [["Mega Bossbunka", "Great Rift"]]},
              open(os.path.join(repo, "pack", "names.json"), "w"))
    run([sys.executable, os.path.join(HERE, "pack_words.py"), repo])
    got = json.load(open(os.path.join(repo, "pack", "names.json")))["words"]
    check("pack_words: units, weapons, hand edits", got == [["Mega Bossbunka", "Great Rift"], ["Rokkit Launcha", "Mortar"], ["Deffkopta", "Drone"]], got)
    import pack_words
    for one, many in (("Herald of Tzeentch", "Heralds of Tzeentch"), ("Holy Reliquary", "Holy Reliquaries"), ("Wraithguard", "Wraithguard"), ("Acolyte Marksmen", "Acolyte Marksmen"),
                      ("Hekaton Land Fortress", "Hekaton Land Fortresses"), ("Rangers", "Rangers"), ("Falcon", "Falcons")):
        check(f"plural of {one}", pack_words.plural(one) == many, pack_words.plural(one))
    check("pack_words: article and plural of a building", pack_words.forms("Armoury", "Machine Pit", True) == [("Armouries", "Machine Pits"), ("an Armoury", "a Machine Pit")],
          pack_words.forms("Armoury", "Machine Pit", True))
    # text_check: what is a finding, and that "keep" takes a name off the list
    json.dump({"id": "tst", "name": "Test", "donor": "SpaceMarine"}, open(os.path.join(repo, "pack", "pack.json"), "w"))
    texts = {"upg_spm_a_name": "Burning Hatred", "upg_spm_b_description": "Grants <b>Burning Hatred</b> to a Terminator", "bdg_spm_c_description": "Built by a Terminator"}
    for keep, words, want in (([], [["Terminator", "Guard"]], {"name upg_spm_a_name"}), (["Burning Hatred"], [["Terminator", "Guard"]], set()),
                              (["Burning Hatred"], [], {"body upg_spm_b_description", "body bdg_spm_c_description"}),
                              (["Burning Hatred"], [["Terminator", "Angel"]], {"slip upg_spm_b_description", "slip bdg_spm_c_description"})):
        json.dump({"names": {}, "keep": keep, "words": words}, open(os.path.join(repo, "pack", "names.json"), "w"))
        got = {f"{f[0]} {f[1]}" for f in text_check.check(text_check.Pack(repo), texts)}
        check(f"text_check: keep {keep}, words {words}", got == want, got)
    mech = {"tooltip_overview_noosphere_network_buff_level_7_content": "Unlocks units:\n• <indent=3%>Skorpius Disintegrator</indent>",
            "tooltip_noosphere_network_buff_level_7_title": "Network Strength VII", "context_menu_tooltip_x_label": "Kastelan Time"}
    json.dump({"id": "tst", "name": "Test", "donor": "AdeptusMechanicus"}, open(os.path.join(repo, "pack", "pack.json"), "w"))
    json.dump({"names": {}, "words": []}, open(os.path.join(repo, "pack", "names.json"), "w"))
    got = {f"{f[0]} {f[1]}" for f in text_check.check(text_check.Pack(repo), mech)}
    check("text_check: network tooltips and labels", got == {"body tooltip_overview_noosphere_network_buff_level_7_content", "body context_menu_tooltip_x_label"}, got)
    json.dump({"id": "tst", "name": "Test", "donor": "SpaceMarine"}, open(os.path.join(repo, "pack", "pack.json"), "w"))
    json.dump({"names": {}, "keep": ["Burning Hatred"], "words": []}, open(os.path.join(repo, "pack", "names.json"), "w"))
    import package_pack
    dump = os.path.join(tmp, "texts.tsv")
    open(dump, "w").write("".join(f"{k}\t{v}\n" for k, v in texts.items()))
    try:
        package_pack.check_texts([repo], dump)
        said = ""
    except SystemExit as e:
        said = str(e.code)
    check("package_pack stops at the donor's words", said.startswith("2 texts") and "bdg_spm_c_description" in said, said)


def text_check_pack(tmp):
    """a pack that says "Zeal" where its donor says "Supply\""""
    import text_check
    repo = os.path.join(tmp, "zeal", "dow4-x")
    os.makedirs(os.path.join(repo, "pack"))
    for name, d in (("pack.json", {"id": "tst", "name": "Test", "donor": "SpaceMarine"}), ("names.json", {"words": [["Supply", "Zeal"]]})):
        with open(os.path.join(repo, "pack", name), "w") as f:
            json.dump(d, f)
    return text_check.Pack(repo)


def test_languages(tmp):
    """tools/lang_check.py: texts taken apart and put together, what makes a translation unusable, files written and read, stale ones noticed."""
    import lang_check as lc
    repo = os.path.join(tmp, "langs", "dow4-x")
    os.makedirs(os.path.join(repo, "pack"))

    def write(name, d):
        with open(os.path.join(repo, "pack", name), "w") as f:
            json.dump(d, f)

    texts = {"unit_spm_a_description": "Unlocks:\n• <indent=3%>Assault Intercessor 20</indent>", "unit_spm_b_description": "Nothing of ours in it"}
    write("pack.json", {"id": "tst", "name": "Test", "donor": "SpaceMarine", "heroes": [{"id": "unit_tst_h", "name": "Boss", "blurb": "Strong\nand old"}]})
    write("names.json", {"names": {"unit_tst_a_name": "Banshees", "upg_tst_x_name": "Exarch: Power Blade"}, "words": [["Assault Intercessor", "Banshee"]]})
    write("mapping.json", {"models": {"war_walker": {}}})
    s = lc.Source(repo, texts)
    check("lang_check: the texts of a pack", set(s.own) == {"Test", "Boss", "Strong\nand old", "Banshees", "Exarch: Power Blade", "War Walker"} and list(s.borrowed) == ["unit_spm_a_description"], (s.own, s.borrowed))
    for t in list(s.own) + list(s.borrowed.values()) + ["• <indent=3%>A <b>b</b> c</indent>\n\nEnd", "Hardened Armour III"]:
        p = lc.pieces(t)
        check(f"lang_check: pieces of {t[:20]!r}", "".join(x if isinstance(x, str) else x[0] for x in p) == t, p)
    german = {"Unlocks:": "Schaltet frei:", "Banshee 20": "20 Banshee", "Exarch:": "Exarch:", "Power Blade": "Energieklinge", "Banshees": "Banshees", "Boss": "Chef"}
    refused = lc.put([s], "de-DE", {lc.code(k): v for k, v in german.items()})
    have = s.read("de-DE")
    check("lang_check: put", not refused and have["own"].get("Exarch: Power Blade") == "Exarch: Energieklinge" and
          have["borrowed"]["unit_spm_a_description"][1] == "Schaltet frei:\n• <indent=3%>20 Banshee</indent>", (refused, have))
    for english, text, good in (("Deals 5 <b>fire</b>", "5 <b>Feuer</b>", True), ("Deals 5", "Macht 6", False), ("{0} has come", "Er kam", False), ("a\nb", "a b", False), ("<b>a</b>", "</b>a<b>", False), ("5", "５", True)):
        check(f"lang_check: {text!r} for {english!r}", (lc.wrong(english, text) is None) == good, lc.wrong(english, text))
    write("names.json", {"names": {"unit_tst_a_name": "Banshees"}, "words": [["Assault Intercessor", "Howling Banshee"]]})
    got = {(f[0], f[2]) for f in lc.check([lc.Source(repo, texts)], "de-DE")}
    check("lang_check: a changed source", (False, "stale") in got and (False, "missing") in got and not any(f[0] for f in got), got)


def test_zips(tmp):
    """package_pack.py: each faction in a folder of its own with the plugin in it, the Nexus set and the plugin alone in DoW4Factions/."""
    import zipfile
    repo = os.path.join(tmp, "zips", "dow4-two-words")
    os.makedirs(os.path.join(repo, "pack"))
    for name, text in (("pack.json", '{"id": "two", "name": "Two Words", "donor": "Ork"}'), ("names.json", "{}"), ("units.json", "{}"), ("mapping.json", '{"models": {}, "units": {}}')):
        with open(os.path.join(repo, "pack", name), "w") as f:
            f.write(text)
    for name in ("README.md", "dll"):
        with open(os.path.join(repo, name), "w") as f:
            f.write(name)

    def packed(*options):
        out = os.path.join(tmp, "zips", "-".join(("out",) + options))
        code = ("import sys, os, zipfile, package_pack as p; p.check_texts = lambda *a: None; shared = p.shared_files;"
                "p.shared_files = lambda top, dll: {k: (dll if k.endswith('.dll') else v) for k, v in shared(top, dll).items()}; p.main()")
        rc, said = run([sys.executable, "-c", code, "--tables", "--dll", os.path.join(repo, "dll"), "--out", out, *options, repo], env={"PYTHONPATH": HERE})
        return {re.sub(r"-[\d.]+\d", "", z): set(zipfile.ZipFile(os.path.join(out, z)).namelist()) for z in os.listdir(out)} if rc == 0 else said

    top, mine, old = "BepInEx/plugins/", "BepInEx/plugins/DoW4TwoWords/", "BepInEx/plugins/DoW4Factions/"
    z = packed("--all")
    one = z["DoW4TwoWords.zip"] if "DoW4TwoWords.zip" in z else set()
    check("package_pack.py: a faction's zip holds one folder, with the plugin and the pack in it",
          one and all(n.startswith(mine) for n in one) and {mine + n for n in ("DoW4Factions.dll", "NVorbis.dll", "packs/two/pack.json", "packs/two/needs-plugin.txt")} <= one, z)
    every = z["DoW4Factions-all.zip"] if "DoW4Factions-all.zip" in z else set()
    check("package_pack.py --all: everything in DoW4Factions/", every and all(n.startswith(old) for n in every) and {old + "DoW4Factions.dll", old + "packs/two/pack.json"} <= every, z)
    z = packed("--split")
    one = z["DoW4TwoWords.zip"] if "DoW4TwoWords.zip" in z else set()
    check("package_pack.py --split: the pack alone, where every version of the plugin finds it", one and all(n.startswith(old + "packs/two/") for n in one), z)


def test_swaps(tmp):
    """tools/swap_upgrades.py: which upgrades replace a vehicle or unit, and what a run's log says of it."""
    import swap_upgrades as sw
    repo = os.path.join(tmp, "swaprepo")
    os.makedirs(os.path.join(repo, "pack"))
    put = lambda name, d: json.dump(d, open(os.path.join(repo, "pack", name), "w"))  # noqa: E731
    put("pack.json", {"id": "tst", "donor": "Ork"})
    put("mapping.json", {"units": {"ork_deffdread*": "walker", "ork_deffdread_melee": "ripper", "ork_warbossuniq*": "boss"}})
    put("units.json", {"units": [{"id": "unit_tst_boss", "donor": "unit_ork_warbossuniq_default"}], "drop": {"unit_ork_gunwagon": ["*"]}})
    rows = sw.of_pack(repo)
    walker = [r for r in rows if r[1] == "unit_tst_deffdread_bigshoota_default" and r[2] == "upg_tst_deffdread_melee"]
    check("swap_upgrades: a walker's upgrade turns the unit into the pack's other one, with its model",
          len(walker) == 1 and walker[0][0] == "unit" and walker[0][3:6] == ("walker", "ripper", "unit_tst_deffdread_melee"), walker)
    boss = [r for r in rows if r[1] == "unit_tst_boss"]
    check("swap_upgrades: a commander's weapons replace his vehicle and leave the unit, the one he comes with is left out",
          boss and all(r[0] == "vehicle" and r[3:6] == ("boss", "boss", "unit_tst_boss") for r in boss) and not any(r[2].endswith("weapon_default") for r in boss), boss)
    check("swap_upgrades: upgrades the pack dropped are not listed", not any("gunwagon" in r[1] for r in rows), rows)
    good = "\n".join(["replaced: walker e12 (md_tst_walker) slot 1, no body", "vehicle dies: md_tst_ripper e20 slot 1, donor's wreck timed 5.00 s",
                      "body ripper e20: clip die_1 t 0.0", "body ripper e20 after 1 s: clip die_1 t 1.0", "vehicle dies: ork_deffdread e30 slot 4, donor's wreck none 0.00 s"])
    check("swap_upgrades --log: a replaced walker without a body and a dead one with one body pass, stock vehicles do not count", sw.check_log(good, 1)[1] == [], sw.check_log(good, 1))
    late = good + "\nbody boss e13: clip die_1 t 0.0\nreplaced: boss e13 slot 1, body taken away after 0.02 s"
    check("swap_upgrades --log: a body that was taken away at once is told, not a fault", sw.check_log(late)[1] == [] and any("for a moment" in x for x in sw.check_log(late)[0]), sw.check_log(late))
    bad = good + "\nbody walker e12: clip die_2 t 0.0"
    check("swap_upgrades --log: a replaced walker that left a body is a fault", sw.check_log(bad)[1] == ["walker e12 was replaced and left a body"], sw.check_log(bad))
    check("swap_upgrades --log: a dead vehicle without a body, a missing death and a run without a swap are faults",
          [len(sw.check_log(t, n)[1]) for t, n in ((good.replace("body ripper e20: ", ""), None), (good, 2), ("", None))] == [1, 1, 1])
    code = open(os.path.join(HERE, "..", "plugin", "Wargear.cs"), encoding="utf-8").read()
    check("plugin: both ways the game removes what an upgrade replaced are marked as no death", "EntityRemovalType.Replace || __1 == EntityRemovalType.Converted" in code)


def test_graft(tmp):
    """tools/pack_graft.py: a body of two pieces in one mesh, a pack from a lender whose back bone stands elsewhere and has another number."""
    try:
        import numpy as np
    except ImportError:
        print("skip the graft checks (no numpy in this python)")
        return
    import pack_graft
    from remake_colours import write_glb

    def skinned(path, bones, meshes, clips):
        """bones: {name: rest place}; meshes: {name: [(triangle, bone)]}; clips: {name: {bone: [places]}}"""
        o, names = pack_graft.Out(), list(bones)

        def acc(x, kind, comp=5126):
            x = np.asarray(x, pack_graft.TYPES[comp]).reshape(-1, pack_graft.WIDTH[kind])
            o.j["accessors"].append({"bufferView": o.view(x.tobytes()), "componentType": comp, "count": len(x), "type": kind})
            return len(o.j["accessors"]) - 1
        binds = [np.eye(4) for _ in names]
        for m, n in zip(binds, names):
            m[:3, 3] = -np.array(bones[n], float)
        nodes = [{"name": n, "translation": list(map(float, bones[n]))} for n in names]
        o.j.update(asset={"version": "2.0"}, scene=0, materials=[], meshes=[],
                   skins=[{"joints": list(range(len(names))), "inverseBindMatrices": acc([m.T for m in binds], "MAT4")}])
        for name, parts in meshes.items():
            n = 3 * len(parts)
            joints = [[names.index(b), 0, 0, 0] for _t, b in parts for _ in range(3)]
            at = {"POSITION": acc([t for t, _b in parts], "VEC3"), "NORMAL": acc([[0, 0, 1]] * n, "VEC3"), "TEXCOORD_0": acc([[0, 0]] * n, "VEC2"),
                  "JOINTS_0": acc(joints, "VEC4", 5121), "WEIGHTS_0": acc([[1, 0, 0, 0]] * n, "VEC4")}
            o.j["materials"].append({"name": name + "_mat"})
            o.j["meshes"].append({"name": name, "primitives": [{"attributes": at, "indices": acc(range(n), "SCALAR", 5125), "material": len(o.j["materials"]) - 1}]})
            nodes.append({"name": name, "mesh": len(o.j["meshes"]) - 1, "skin": 0})
        o.j["nodes"], o.j["scenes"] = nodes, [{"nodes": list(range(len(nodes)))}]
        o.j["animations"] = [{"name": c, "samplers": [{"input": acc(range(len(k)), "SCALAR"), "output": acc(k, "VEC3")} for k in ch.values()],
                              "channels": [{"sampler": i, "target": {"node": names.index(b), "path": "translation"}} for i, b in enumerate(ch)]} for c, ch in clips.items()]
        o.j["buffers"] = [{"byteLength": len(o.b)}]
        write_glb(path, o.j, bytes(o.b))
        return path

    def tri(z):
        return [[0, 0, z], [1, 0, z], [0, 1, z]]
    man = skinned(os.path.join(tmp, "man.glb"), {"back": (0, 1, 0), "axe": (1, 1, 0)}, {"body": [(tri(0), "back"), (tri(-1), "back")], "bag": [(tri(-2), "back")]},
                  {"idle_1": {"back": [(0, 1, 0), (0, 2, 0)], "axe": [(5, 5, 5), (6, 6, 6)]}, "run": {"back": [(0, 1, 0)]}})
    flyer = skinned(os.path.join(tmp, "flyer.glb"), {"root": (0, 0, 0), "back": (0, 1.5, 0)}, {"pack": [(tri(-3), "back")], "suit": [(tri(0), "root")]},
                    {"fly": {"back": [(0, 1, 0), (0, 9, 0)], "root": [(0, 0, 0)]}, "idle_1": {"back": [(0, 0, 0)]}})
    dst = os.path.join(tmp, "man_jump.glb")
    said = pack_graft.graft(man, flyer, {"drop": ["bag"], "cut": {"body": -0.5}, "parts": ["pack"], "clips": ["fly"]}, dst)
    m = pack_graft.Model(dst)
    shown = [n["name"] for n in m.j["nodes"] if "mesh" in n]
    check("graft: the dropped mesh is gone, the lent one is there, nothing else of the lender", shown == ["body", "pack"] and len(m.j["materials"]) == 2, f"{shown}; {said}")
    prim = {n: m.j["meshes"][m.mesh_node(n)["mesh"]]["primitives"][0] for n in shown}
    check("graft: the piece behind the line is cut, the one before it stays", m.array(prim["body"]["indices"]).ravel().tolist() == [0, 1, 2])
    pos, joints = m.array(prim["pack"]["attributes"]["POSITION"]), m.array(prim["pack"]["attributes"]["JOINTS_0"])
    check("graft: the lent part hangs on the figure's own bone and moved with it", set(joints[:, 0]) == {0} and np.allclose(pos, np.array(tri(-3)) - [0, .5, 0]), pos.tolist())
    clip = {x["name"]: {m.j["nodes"][c["target"]["node"]]["name"]: m.array(x["samplers"][c["sampler"]]["output"]).tolist() for c in x["channels"]} for x in m.j["animations"]}
    check("graft: the lent clip comes in, the figure's own stay its own", set(clip) == {"idle_1", "run", "fly"} and clip["idle_1"]["back"][1] == [0, 2, 0], clip)
    check("graft: a bone the lender lacks is held as the idle clip begins", clip["fly"] == {"back": [[0, 1, 0], [0, 9, 0]], "axe": [[5, 5, 5]]}, clip["fly"])
    try:
        pack_graft.graft(man, flyer, {"parts": ["suit"]}, dst)
        told = ""
    except SystemExit as e:
        told = str(e)
    check("graft: a part on a bone the figure does not have is refused", "hangs on root" in told, told)


def test_stage_fire():
    """The fire of a building at work in a legion's own colours (tools/remake_colours.py)."""
    try:
        import numpy as np
        from remake_colours import FIRE, refire
    except ImportError as e:
        print(f"skip the fire checks ({e})")
        return
    f = np.stack([FIRE[0], FIRE[1], FIRE[0] * .5, [.4, .4, .4]]).astype(np.float32)[None]
    got = refire(f, np.array([[1, 1, 1, 0]], np.float32), [[104, 196, 24], [206, 255, 96]])[0] * 255
    check("fire: forge and heart take the legion's two colours", np.allclose(got[:2], [[104, 196, 24], [206, 255, 96]], atol=2), got.tolist())
    check("fire: half as bright stays half as bright", np.allclose(got[2], [52, 98, 12], atol=2), got[2].tolist())
    check("fire: what is no fire keeps its colour", np.allclose(got[3], [102] * 3), got[3].tolist())


def main():
    tmp = tempfile.mkdtemp(prefix="dow4-selftest-")
    try:
        test_select()
        test_black()
        test_convert_sections()
        test_shared_materials()
        test_camera_guard()
        whm = test_whm(tmp)
        survey, repo = test_draft(tmp, whm)
        glb = os.path.join(tmp, "synthetic.glb")
        write_glb(glb)
        convert_out = test_convert(tmp, survey, repo, glb)
        test_models(tmp, repo, glb, convert_out)
        root = test_audio(tmp, repo)
        test_check(tmp, repo, root)
        test_showcase_spots()
        test_matchrun(tmp)
        test_resource(tmp, repo, root)
        black_repo = test_glb_black(tmp)
        test_batch4_tools(tmp, survey, repo, root, black_repo)
        test_better_models(tmp)
        test_dow3()
        test_sm2()
        test_blender_away(tmp)
        test_bake_blender(tmp)
        test_paint(tmp)
        test_surface(tmp)
        test_icons(tmp)
        test_words(tmp)
        test_languages(tmp)
        test_zips(tmp)
        test_swaps(tmp)
        test_graft(tmp)
        test_stage_fire()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{COUNT[0] - len(FAILED)} of {COUNT[0]} checks passed" + (f"; FAILED: {'; '.join(FAILED)}" if FAILED else ""))
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
