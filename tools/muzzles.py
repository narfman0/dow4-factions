#!/usr/bin/env python3
"""muzzles.py: where do the shots of the packs' vehicles start, and where do their barrels end?

  tools/muzzles.py [<pack>[/<model>] ...]            the list: every gun of the donor, its distance from the barrel it stands for, before and after
  tools/muzzles.py --write [...]                     put "muzzle" into the packs' pack/mapping.json (and into the .json of local stand-ins)
  tools/muzzles.py --joints <pack>/<model>[*]        the joints with something drawn on them: the front end and the size of each, in metres
  tools/muzzles.py --pictures <dir> [...]            side, top and front of every model: red = the donor's gun, green = the end chosen for it
  tools/muzzles.py --missing [<pack> ...]            vehicles without an entry: run it after a pack got new models
  tools/muzzles.py --md [...]                        the list as a table for docs/muzzles.md

The table is tools/muzzles.json. "donors": the effect bones of the game's vehicles, metres from the middle of the unit when it aims ahead
(x right, y up, z ahead). "models": "<pack>[,<pack>]/<model>": {"<donor's bone, * = any end>": "<place>"}. A name with a * behind the model is a local
stand-in (out/override/models). A place is a joint of our model: the front end of what is drawn on it. "joint:l" / "joint:r": of its left or right
half (twin barrels on one joint), "joint:u" / "joint:d" of the upper or lower one, "joint@x,y,z" the front end of what lies within half a metre
of that point (a gun that is part of a body), "joint!x,y,z" that very point (metres, in the pose of the first firing clip). "-" = leave it at the donor's gun. "_" is a remark. The first name that fits counts.
Men on foot have one gun: their donor is "infantry" with the one bone "eff_*" (all of them), nothing measured.
Packs are looked for beside this checkout; MUZZLE_ROOT=<dir> looks for dow4-<pack> there first, its out/ too when it has models.
"""
import collections, fnmatch, gzip, json, os, re, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.realpath(__file__))
SIDE = os.path.realpath(HERE + "/../..")
TABLE = HERE + "/muzzles.json"


def jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path).read(), flags=re.M))


def repo(pack):
    """(folder with pack/, folder with out/): a worktree has no art of its own"""
    root = os.path.join(os.environ.get("MUZZLE_ROOT", ""), f"dow4-{pack}")
    if os.environ.get("MUZZLE_ROOT") and os.path.isdir(root + "/pack"):
        return root, root if os.path.isdir(root + "/out/override/models") or os.path.isdir(root + "/out/models") else os.path.join(SIDE, f"dow4-{pack}")
    own = os.path.join(SIDE, f"dow4-{pack}-muzzle")
    main = os.path.join(SIDE, f"dow4-{pack}")
    return (own if os.path.isdir(own) else main), main


def trs(p):
    px, py, pz, x, y, z, w, sx, sy, sz = map(float, p)
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array([sx, sy, sz])
    m[:3, 3] = (px, py, pz)
    return m


class Model:
    """a .tyrm (plugin/TyrModel.cs), posed as mapping.json has it fire and put where the plugin puts it"""

    def __init__(self, path, spec):
        b, o = gzip.open(path).read(), 8

        def u32():
            nonlocal o
            o += 4
            return struct.unpack_from("<I", b, o - 4)[0]

        def text():
            nonlocal o
            n = struct.unpack_from("<H", b, o)[0]
            o += 2 + n
            return b[o - n:o].decode()

        def arr(kind, n):
            nonlocal o
            a = np.frombuffer(b, kind, n, o)
            o += a.nbytes
            return a

        self.names, par, rest = [], [], []
        for _ in range(u32()):
            self.names.append(text())
            par.append(int(arr("<i4", 1)[0]))
            rest.append(arr("<f4", 10))
        for _ in range(u32()):
            text()
            n = u32()
            o += n
        nv, nj = u32(), len(self.names)
        self.pos = arr("<f4", nv * 3).reshape(-1, 3)
        arr("<f4", nv * 5)
        idx, w = arr("<u2", nv * 4).reshape(-1, 4), arr("<f4", nv * 4).reshape(-1, 4)
        bind = arr("<f4", nj * 16).reshape(-1, 4, 4).transpose(0, 2, 1)
        tri = []
        for _ in range(u32()):
            o += 4
            tri.append(arr("<i4", u32()))
        self.tri = np.concatenate(tri).reshape(-1, 3)
        box = arr("<f4", 6)
        clips = {}
        for _ in range(u32()):
            n = text()
            _, frames, _ = struct.unpack_from("<fIB", b, o)
            o += 9
            clips[n.lower()] = arr("<f4", frames * nj * 10).reshape(frames, nj, 10)
        self.clip = next((c for c in spec.get("fire", []) + spec.get("idle", []) if c.lower() in clips), None)
        pose = clips[self.clip.lower()][0] if self.clip else rest
        world = []
        for i, p in enumerate(pose):
            world.append(trs(p) if par[i] < 0 else world[par[i]] @ trs(p))
        skin = np.array(world) @ bind
        v = np.concatenate([self.pos, np.ones((nv, 1))], 1)
        p = sum(w[:, c:c + 1] * np.einsum("nij,nj->ni", skin[idx[:, c]], v)[:, :3] for c in range(4))
        tall = float(box[4] - box[1])
        s, a = (spec.get("height") or tall) / tall, np.radians(spec.get("yaw", 0))
        self.turn = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
        self.scale, self.lift, self.skin = s, np.array([0, spec.get("lift", 0), 0]), skin
        self.at = self.put(p)
        self.owner = idx[np.arange(nv), w.argmax(1)]

    def put(self, p):
        return (p * self.scale) @ self.turn.T + self.lift

    def place(self, how):
        """(joint, point in the units of the model file as it was built, the same in metres with the unit aiming ahead)"""
        joint, kind, rest = re.match(r"(.*?)(?:([:@!])([^:@!]*))?$", how).groups()
        if joint not in self.names:
            raise SystemExit(f"no joint '{joint}'; it has: {', '.join(self.names)}")
        j = self.names.index(joint)
        if kind == "!":
            q = (self.turn.T @ (np.array([float(x) for x in rest.split(",")]) - self.lift)) / self.scale
            local = np.linalg.inv(self.skin[j]) @ np.append(q, 1)
            return joint, local[:3], self.put(q)
        pick = self.owner == j
        if kind == ":":
            axis, want = {"l": (0, -1), "r": (0, 1), "u": (1, 1), "d": (1, -1)}[rest]
            x = self.at[:, axis]
            mid = (x[pick].min() + x[pick].max()) / 2
            pick = pick & ((x - mid) * want > 0)
        elif kind == "@":
            pick = pick & (np.linalg.norm(self.at - [float(x) for x in rest.split(",")], axis=1) < 0.5)
        if not pick.any():
            raise SystemExit(f"nothing drawn at '{how}'")
        pick = pick & (self.at[:, 2] > self.at[pick][:, 2].max() - 0.12)
        mid = lambda q: (q[pick].min(0) + q[pick].max(0)) / 2      # the middle of the ring, however its points are spread
        local = mid(self.pos)
        return joint, local, self.put((self.skin[j] @ np.append(local, 1))[:3])


def models(only):
    table = jsonc(TABLE)
    for key, guns in table["models"].items():
        packs, name = key.split("/")
        for pack in packs.split(","):
            label = f"{pack}/{name}"
            if only and pack not in only and label not in only:
                continue
            where, art = repo(pack)
            if not os.path.exists(where + "/pack/mapping.json"):
                print(f"{label}: no {where}", file=sys.stderr)
                continue
            spec = dict(jsonc(where + "/pack/mapping.json")["models"][name.rstrip("*")])
            path = f"{art}/out/models/{spec.get('file', name + '.tyrm')}"
            if name.endswith("*"):
                path = f"{art}/out/override/models/{name[:-1]}.tyrm"
                spec.update(jsonc(path[:-5] + ".json"))
            if os.path.exists(path):
                yield table, pack, name, spec, path, guns
            else:
                print(f"{label}: no {path}", file=sys.stderr)


def missing(only):
    """vehicles of the game that a pack draws as a model without an entry in the table: a new model, or one that really has no gun"""
    table = jsonc(TABLE)
    have = {(p, k.split("/")[1]) for k in table["models"] for p in k.split("/")[0].split(",")}
    for pack in sorted({p for p, _ in have}):
        if not os.path.exists(repo(pack)[0] + "/pack/mapping.json"):
            continue
        units = {k.lower(): v for k, v in jsonc(repo(pack)[0] + "/pack/mapping.json")["units"].items()}
        for d in table["donors"]:
            keys = [k for k in units if k == d or k.endswith("*") and d.startswith(k[:-1])]
            model = units[max(keys, key=len)] if keys else None
            if model not in (None, "none") and (pack, model) not in have and (not only or pack in only):
                print(f"{pack}/{model} stands for {d} and is not in tools/muzzles.json")


def donors_of(table, pack, name, guns):
    """the game's vehicles this model stands for"""
    return next((d for k, d in table["drawn"].items() if name.rstrip("*") == k.split("/")[1] and pack in k.split("/")[0].split(",")), [])


def spots(table, pack, name, spec, path, guns):
    m, out, seen = Model(path, spec), [], set()
    for d in donors_of(table, pack, name, guns):
        for bone, was in table["donors"][d].items():
            if bone in seen:
                continue
            seen.add(bone)
            how = next((h for k, h in guns.items() if k != "_" and fnmatch.fnmatchcase(bone, k)), None)
            if how is None:
                raise SystemExit(f"{pack}/{name}: nothing said about {bone} of {d}")
            if how != "-":
                j, local, end = m.place(how)
                out.append((d, bone, was, j, local, end))
            else:
                out.append((d, bone, was, None, None, None))
    return m, out


def local_guns(pack, key, spec, path):
    table = jsonc(TABLE)
    guns = table["models"].get(f"{pack}/{key}*")
    if not guns:
        return {}
    _, rows = spots(table, pack, key, spec, path, guns)
    return {b: [j, *(round(float(x), 5) for x in p)] for _, b, _, j, p, _ in rows if j}


def write(path, names):
    """adds "muzzle" to models of a mapping.json, one gun to a line, and leaves every other byte alone"""
    text = open(path).read()
    for name, guns in names.items():
        if name:
            head = re.search(r'^( +)"%s": \{ *\n' % re.escape(name), text, re.M)
            if not head:
                raise SystemExit(f"{path}: no model '{name}' that starts on a line of its own")
            start, pad = head.end(), head[1]
            end = start + re.search(r"^%s\}" % pad, text[start:], re.M).start()
        else:
            start, pad, end = text.index("{") + 1, "", text.rindex("}")
            start += text[start] == "\n"
        body = re.sub(r',?\s*"muzzle": \{[^}]*\}', "", text[start:end].rstrip())
        step = re.match(r" *", body)[0]
        rows = [f'{step}{step[len(pad):]}{json.dumps(b)}: [{json.dumps(j)}, {", ".join(f"{x:.4g}" for x in p)}]' for b, j, p in guns]
        body += f',\n{step}"muzzle": {{\n' + ",\n".join(rows) + f"\n{step}}}\n" if rows else "\n"
        text = text[:start] + body + text[end:]
    json.loads(re.sub(r"^\s*//.*$", "", text, flags=re.M))
    open(path, "w").write(text)


def picture(m, label, rows, path):
    from PIL import Image, ImageDraw
    rng = np.random.default_rng(1)
    a, b, c = (m.at[m.tri[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    area = np.linalg.norm(n, axis=1) + 1e-12
    t = np.repeat(np.arange(len(area)), rng.multinomial(400000, area / area.sum()))
    r, q = np.sqrt(rng.random(len(t)))[:, None], rng.random(len(t))[:, None]
    p, n = a[t] * (1 - r) + b[t] * r * (1 - q) + c[t] * r * q, np.abs(n / area[:, None])[t]
    marks = [(w, (255, 90, 90)) for _, _, w, _, _, _ in rows if w] + [(e, (90, 255, 90)) for *_, e in rows if e is not None]
    pts = np.array([x for x, _ in marks] + [m.at.min(0), m.at.max(0)])
    lo, hi = pts.min(0) - 0.4, pts.max(0) + 0.4
    size = hi - lo
    s = min(620 / size[2], 330 / max(size[0], size[1]))
    views = (lambda v: (v[..., 2] - lo[2], v[..., 1] - lo[1]), 0, size[2], size[1], 1), (lambda v: (v[..., 2] - lo[2], hi[0] - v[..., 0]), 1, size[2], size[0], 1), \
            (lambda v: (hi[0] - v[..., 0], v[..., 1] - lo[1]), 2, size[0], size[1], 1)
    ims = []
    for uv, axis, w, h, _ in views:
        W, H = int(w * s) + 1, int(h * s) + 1
        g = np.full((H, W), 25, np.uint8)
        o = np.argsort(p[:, axis])
        u, v = uv(p[o])
        g[np.clip((H - v * s).astype(int), 0, H - 1), np.clip((u * s).astype(int), 0, W - 1)] = (60 + 110 * n[o][:, axis]).astype(np.uint8)
        im = Image.fromarray(g).convert("RGB")
        d = ImageDraw.Draw(im)
        for was, *_, end in ((r[2], r[5]) for r in rows):
            if was and end is not None:
                (x0, y0), (x1, y1) = uv(np.array(was)), uv(np.array(end))
                d.line([x0 * s, H - y0 * s, x1 * s, H - y1 * s], fill=(120, 120, 60))
        for x, col in marks:
            u, v = uv(np.array(x))
            d.ellipse([u * s - 3, H - v * s - 3, u * s + 3, H - v * s + 3], fill=col)
        ims.append(im)
    I = Image.new("RGB", (ims[0].width + 6 + ims[2].width, 16 + max(ims[0].height, ims[2].height) + 4 + ims[1].height))
    ImageDraw.Draw(I).text((3, 2), label, fill=(255, 255, 255))
    I.paste(ims[0], (0, 16)); I.paste(ims[2], (ims[0].width + 6, 16)); I.paste(ims[1], (0, 20 + max(ims[0].height, ims[2].height)))
    I.save(path)


def main():
    a = sys.argv[1:]
    if "-h" in a or "--help" in a:
        return print(__doc__)
    if a[:1] == ["--missing"]:
        return missing(a[1:])
    if a[:1] == ["--joints"]:
        for pack, name in (x.split("/") for x in a[1:]):
            where, art = repo(pack)
            spec, path = dict(jsonc(where + "/pack/mapping.json")["models"][name.rstrip("*")]), f"{art}/out/models/{name}.tyrm"
            if name.endswith("*"):
                path = f"{art}/out/override/models/{name[:-1]}.tyrm"
                spec.update(jsonc(path[:-5] + ".json"))
            m = Model(path, spec)
            print(f"{pack}/{name}, {m.clip}")
            for j, n in enumerate(m.names):
                q = m.at[m.owner == j]
                if len(q) > 5:
                    f = q[q[:, 2] > q[:, 2].max() - 0.12]
                    print(f"  {n:32} ends {np.round((f.min(0) + f.max(0)) / 2, 2).tolist()} size {np.round(np.ptp(q, axis=0), 1).tolist()}")
        return
    pictures = a[a.index("--pictures") + 1] if "--pictures" in a else None
    only = [x for x in a if not x.startswith("--") and x != pictures]
    todo, md = collections.defaultdict(dict), "--md" in a
    if md:
        print("| Pack | Model | Main gun, before | Its other guns, before | All, after | |\n|---|---|---|---|---|---|")
    for table, pack, name, spec, path, guns in models(only):
        m, rows = spots(table, pack, name, spec, path, guns)
        far = lambda r: float(np.linalg.norm(r[5] - r[2])) if r[2] and r[5] is not None else None
        before = [x for x in map(far, rows) if x is not None]
        if md:
            first = next(k for k in guns if k != "_" and any(fnmatch.fnmatchcase(r[1], k) for r in rows))
            lead = [x for r, x in ((r, far(r)) for r in rows) if x is not None and fnmatch.fnmatchcase(r[1], first)]
            rest = [x for r, x in ((r, far(r)) for r in rows) if x is not None and not fnmatch.fnmatchcase(r[1], first)]
            span = lambda l: "-" if not l else f"{min(l):.1f}" if max(l) - min(l) < 0.05 else f"{min(l):.1f} to {max(l):.1f}"
            print(f"| {pack} | {name.replace('_', ' ').replace('*', ', local stand-in')} | {span(lead)} | {span(rest)} | {'0' if any(r[3] for r in rows) else 'as before'} | {guns.get('_', '')} |")
        elif "--write" not in a:
            print(f"{pack}/{name}, {spec.get('height')} m, {m.clip}")
            for d, bone, was, j, local, end in rows:
                f = far((d, bone, was, j, local, end))
                print(f"  {bone:46} {str(was):24} -> {'left' if j is None else f'{j} {np.round(end, 2).tolist()}'}{'' if f is None else f', {f:.1f} m off before'}")
        if pictures:
            os.makedirs(pictures, exist_ok=True)
            picture(m, f"{pack}/{name}   red: the donor's guns   green: the ends chosen", rows, f"{pictures}/{pack}_{name.replace('*', '+')}.png")
        guns = [(b, j, p) for _, b, _, j, p, _ in rows if j]
        if name.endswith("*"):
            todo[path[:-5] + ".json"][""] = guns
        else:
            todo[repo(pack)[0] + "/pack/mapping.json"][name] = guns
    if "--write" in a:
        for path, names in todo.items():
            write(path, names)
            print(f"{path}: {len(names)} models, {sum(map(len, names.values()))} guns")


if __name__ == "__main__":
    main()