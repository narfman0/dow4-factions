#!/usr/bin/env python3
"""What is in a DoW1 model file (.whm), read without Blender: names and numbers only, nothing is converted.

    whm_info.py <model.whm> [--json] [--show NAME ...]

Prints the meshes (name as the model spells it, vertex count, bind-pose bounds) and the animations (frames, seconds,
moving bones, and for each animation which meshes it switches on or off: that is how DoW picks wargear, through the
vis_* animations). --json prints the same as one JSON object. --show adds the height of just those meshes.

As a module:
    info = whm_info.read(path)
    info["meshes"]       { name: {"verts": n, "lo": [x, y, z], "hi": [x, y, z]} }     z is up, model units
                         a mesh kept in another model file is {"verts": 0, "file": "<that model>"}: its name
                         is known, its size is not
                         several meshes of one name are one entry: "verts" and the box cover them all, "copies"
                         says how many and "each" lists each one's own verts and box (a name in a show or hide
                         list selects all of them; the converter numbers them name, name.001, ...)
    info["animations"]   { name: {"frames": n, "seconds": s, "bones": n, "moving": n, "vis": {mesh: value},
                                  "cameras": [name, ...]} }
                         vis value 0 = the animation hides the mesh, otherwise it shows it; meshes an animation
                         does not list keep whatever the idle animation gave them; cameras = the cameras the
                         animation moves (sync-kill and death clips carry them)
    info["cameras"]      [name, ...]   the cameras the model itself holds. An animation borrowed from another
                         model (.whe XREF) may move a camera this model lacks: the converter skips that track
    info["errors"]       chunks that could not be read (the rest of the file is still listed)
    whm_info.height(info, names=None)     top minus bottom of the named meshes (all meshes when names is None)
    whm_info.find(info["meshes"], name)   the model's spelling of a mesh or animation name, else None

File layout this relies on (Relic Chunky): a 24-byte file header, then chunks of
    4s kind ("FOLD"|"DATA")  4s id  u32 version  u32 size  u32 name length  name  body[size]
A mesh is a FOLD MSLC chunk named after the mesh, holding a DATA DATA chunk: 13 bytes, i32 bone count, per bone
(i32 length, name, i32), i32 vertex count, i32 vertex format, then vertex count * 3 floats (x, up, z).
The mesh group (FOLD MSGR) also holds a DATA DATA list: i32 count, per mesh (name, path of the model file that
holds it or empty, i32 parent).
The shadow copies a converter may make (<mesh>_shadow) are not meshes of the file and are not listed.
An animation is a FOLD ANIM chunk named after it, holding a DATA DATA chunk: i32 frames, f32 seconds, i32 bone
count, per bone (name, i32 n position keys * 16 bytes, i32 n rotation keys * 20 bytes, 1 byte), i32 mesh count,
per mesh (name, i32 mode; mode 2 = visibility track: 8 bytes, i32 keys + 1, 4 bytes, f32 first value, keys *
(f32 time, f32 value); mode 0 = texture track: 8 bytes, i32 keys * 8 bytes); then, when that DATA DATA chunk is
version 2 or later, i32 camera count, per camera (name, i32 n position keys * 16 bytes, i32 n rotation keys * 20
bytes). The model's own cameras are a DATA CAMS chunk: i32 count, per camera (name, 13 floats).
"""
import json
import struct
import sys


def _chunks(data, start, end, version=False):
    """Chunks between start and end: (kind, id, name, body start, body end), plus the chunk version when asked."""
    p = start
    while p + 20 <= end:
        kind, cid = data[p:p + 4], data[p + 4:p + 8]
        if kind not in (b"FOLD", b"DATA"):
            return
        _ver, size, nlen = struct.unpack_from("<3I", data, p + 8)
        name = data[p + 20:p + 20 + nlen].rstrip(b"\0").decode("latin1")
        body = p + 20 + nlen
        if body + size > len(data):
            return
        yield (kind, cid, name, body, body + size, _ver) if version else (kind, cid, name, body, body + size)
        p = body + size


def _string(data, p):
    n = struct.unpack_from("<i", data, p)[0]
    if n < 0 or p + 4 + n > len(data):
        raise ValueError("string runs past the end of the file")
    return data[p + 4:p + 4 + n].decode("latin1"), p + 4 + n


def _mesh(data, start, end):
    for kind, cid, _name, body, _stop in _chunks(data, start, end):
        if kind != b"DATA" or cid != b"DATA":
            continue
        q = body + 13
        bones = struct.unpack_from("<i", data, q)[0]
        q += 4
        for _ in range(bones):
            _bone, q = _string(data, q)
            q += 4
        verts, _fmt = struct.unpack_from("<ii", data, q)
        q += 8
        if verts <= 0:
            return {"verts": 0}
        f = struct.unpack_from("<%df" % (verts * 3), data, q)
        xs, ups, zs = f[0::3], f[1::3], f[2::3]
        # the same axes as the survey's bounds: x and the depth axis mirrored, z up
        return {"verts": verts,
                "lo": [round(-max(xs), 3), round(-max(zs), 3), round(min(ups), 3)],
                "hi": [round(-min(xs), 3), round(-min(zs), 3), round(max(ups), 3)]}
    return {"verts": 0}


def _mesh_list(data, body, info):
    """The mesh group's own list: meshes kept in another model file are only named here."""
    q = body
    count = struct.unpack_from("<i", data, q)[0]
    q += 4
    for _ in range(count):
        name, q = _string(data, q)
        path, q = _string(data, q)
        q += 4
        if path and name not in info["meshes"]:
            info["meshes"][name] = {"verts": 0, "file": path.replace("\\", "/")}


def _cameras(data, body):
    q = body
    count = struct.unpack_from("<i", data, q)[0]
    q += 4
    names = []
    for _ in range(count):
        name, q = _string(data, q)
        q += 52
        names.append(name)
    return names


def _anim(data, start, end):
    for kind, cid, _name, body, stop, ver in _chunks(data, start, end, True):
        if kind != b"DATA" or cid != b"DATA":
            continue
        q = body
        frames, seconds = struct.unpack_from("<if", data, q)
        q += 8
        bones = struct.unpack_from("<i", data, q)[0]
        q += 4
        moving = 0
        for _ in range(bones):
            _bone, q = _string(data, q)
            kp = struct.unpack_from("<i", data, q)[0]
            q += 4 + kp * 16
            kr = struct.unpack_from("<i", data, q)[0]
            q += 4 + kr * 20 + 1
            if kp > 1 or kr > 1:
                moving += 1
        meshes = struct.unpack_from("<i", data, q)[0]
        q += 4
        vis = {}
        for _ in range(meshes):
            mesh, q = _string(data, q)
            mode = struct.unpack_from("<i", data, q)[0]
            q += 4
            if mode == 2:
                q += 8
                keys = struct.unpack_from("<i", data, q)[0] - 1
                q += 8
                vis[mesh] = round(struct.unpack_from("<f", data, q)[0], 3)
                q += 4 + max(keys, 0) * 8
            elif mode == 0:
                q += 8
                keys = struct.unpack_from("<i", data, q)[0]
                q += 4 + keys * 8
            else:
                raise ValueError(f"mesh track mode {mode}")
        cams = []
        if ver >= 2 and q + 4 <= stop:
            count = struct.unpack_from("<i", data, q)[0]
            q += 4
            for _ in range(count):
                cam, q = _string(data, q)
                kp = struct.unpack_from("<i", data, q)[0]
                q += 4 + kp * 16
                kr = struct.unpack_from("<i", data, q)[0]
                q += 4 + kr * 20
                cams.append(cam)
        return {"frames": frames, "seconds": round(seconds, 3), "bones": bones, "moving": moving, "vis": vis,
                "cameras": cams}
    return {"frames": 0, "seconds": 0.0, "bones": 0, "moving": 0, "vis": {}, "cameras": []}


def read(path):
    with open(path, "rb") as f:
        data = f.read()
    at = data.find(b"Relic Chunky")
    if at < 0:
        raise ValueError(f"{path}: not a Relic Chunky file")
    info = {"meshes": {}, "animations": {}, "cameras": [], "errors": []}

    def walk(start, end, parent=b""):
        for kind, cid, name, body, stop in _chunks(data, start, end):
            try:
                if kind == b"DATA":
                    if cid == b"DATA" and parent == b"MSGR":
                        _mesh_list(data, body, info)
                    elif cid == b"CAMS":
                        info["cameras"] += _cameras(data, body)
                elif cid == b"MSLC":
                    m, old = _mesh(data, body, stop), info["meshes"].get(name)
                    if old is not None and "file" not in old:
                        # a second mesh of the same name: one entry (a name selects them all), with a count and
                        # each one's own size
                        each = old.get("each") or [{k: old[k] for k in ("verts", "lo", "hi") if k in old}]
                        each.append(dict(m))
                        boxes = [e for e in each if e.get("verts")]
                        m = {"verts": sum(e.get("verts", 0) for e in each), "copies": len(each), "each": each}
                        if boxes:
                            m["lo"] = [min(e["lo"][i] for e in boxes) for i in range(3)]
                            m["hi"] = [max(e["hi"][i] for e in boxes) for i in range(3)]
                    info["meshes"][name] = m
                elif cid == b"ANIM":
                    info["animations"][name] = _anim(data, body, stop)
                else:
                    walk(body, stop, cid)
            except (struct.error, ValueError) as e:
                info["errors"].append(f"{cid.decode('latin1')} {name}: {e}")
    walk(at + 24, len(data))
    return info


def find(table, name):
    """The key of `table` (meshes or animations) that `name` means: exact spelling first, then ignoring case."""
    if name in table:
        return name
    low = name.lower()
    return next((k for k in table if k.lower() == low), None)


def height(info, names=None):
    """Top minus bottom (model units, bind pose) of the named meshes, all meshes when names is None; None when
    none of them has vertices."""
    keys = list(info["meshes"]) if names is None else [k for k in (find(info["meshes"], n) for n in names) if k]
    boxes = [info["meshes"][k] for k in keys if info["meshes"][k].get("verts")]
    if not boxes:
        return None
    return round(max(b["hi"][2] for b in boxes) - min(b["lo"][2] for b in boxes), 3)


def main():
    args = sys.argv[1:]
    if not args or args[0].startswith("-"):
        sys.exit(__doc__)
    shown = args[args.index("--show") + 1:] if "--show" in args else None
    if shown is not None:
        shown = [a for a in shown if a != "--json"]
    info = read(args[0])
    info["height"] = height(info)
    if shown is not None:
        info["shown"] = {"names": shown, "height": height(info, shown),
                         "unknown": [n for n in shown if find(info["meshes"], n) is None]}
    if "--json" in args:
        print(json.dumps(info, indent=1))
        return
    count = sum(m.get("copies", 1) for m in info["meshes"].values())
    names = f" under {len(info['meshes'])} names" if count != len(info["meshes"]) else ""
    print(f"{count} meshes{names}, height {info['height']}")
    for name, m in info["meshes"].items():
        box = f"z {m['lo'][2]:.2f} .. {m['hi'][2]:.2f}" if m.get("verts") else ("in " + m["file"] if m.get("file") else "no vertices")
        twice = ""
        if m.get("copies", 1) > 1:
            twice = f"  x{m['copies']}: {m['copies']} meshes of this name ({', '.join(str(e.get('verts', 0)) for e in m['each'])} verts)"
        print(f"  {name!r:40} {m.get('verts', 0):6} verts  {box}{twice}")
    if info["cameras"]:
        print(f"{len(info['cameras'])} cameras: {info['cameras']}")
    print(f"{len(info['animations'])} animations")
    for name, a in info["animations"].items():
        on = [m for m, v in a["vis"].items() if v]
        off = [m for m, v in a["vis"].items() if not v]
        line = f"  {name!r:40} {a['frames']:4} frames {a['seconds']:6.2f} s  {a['moving']:3} moving bones"
        if name.lower().startswith("vis_") or not a["moving"]:
            line += f"  shows {on}" + (f" hides {off}" if off else "")
        if a.get("cameras"):
            line += f"  moves cameras {a['cameras']}"
        print(line)
    if shown is not None:
        print(f"shown meshes: height {info['shown']['height']}" +
              (f", not in the model: {info['shown']['unknown']}" if info["shown"]["unknown"] else ""))
    for e in info["errors"]:
        print("  ! unreadable:", e)


if __name__ == "__main__":
    main()
