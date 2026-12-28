"""Space Marine 2 crowd creatures (the Ripper): no skeleton, a picture holds where every vertex is in every frame. This reads
the picture, finds a small skeleton that moves the same way, and writes a swarm of them as one skinned GLB.
Used by tools/pack_sm2.py for rows of tools/sm2.json with "swarm"."""
import math
import os

import numpy as np

import sm2


def frames(mod, paks, data):
    """-> positions per frame (frames x vertices x 3), faces, uv per face corner, material name"""
    prim = mod.meshes["body"][0]["primitives"][0]
    a = prim["attributes"]
    head = paks.read(data + ".pct.resource").decode("utf-8", "replace")
    num = lambda k: int(sm2.re.search(rf"^\s*{k}:\s*(\d+)", head, sm2.re.M).group(1))
    w, h = num("sx"), num("sy")
    pic = np.frombuffer(paks.read(data + "_0.pct_mip"), np.uint8).reshape(h, w, 4)[..., :3].astype(float) / 255
    column = np.floor(mod.acc(a["TEXCOORD_1"])[:, 0] * w).astype(int)
    rest = np.zeros((w, 3))
    rest[column] = mod.acc(a["POSITION"])
    # frame 0 is the model as it is stored: that gives the scale, the order and the direction of the axes
    m = np.linalg.lstsq(np.c_[pic[0], np.ones(w)], rest, rcond=None)[0]
    pos = np.concatenate([pic, np.ones((h, w, 1))], -1) @ m
    if np.abs(pos[0] - rest).max() > 0.02:
        raise SystemExit(f"{data}: frame 0 is not the stored model, this picture is laid out in another way")
    pos[0] = rest
    corner = mod.acc(prim["indices"]).reshape(-1, 3)
    return pos, column[corner], mod.acc(a["TEXCOORD_0"])[corner], mod.texture(prim["material"])[0]


def rigid(a, b, w):
    """best turn and shift from points a to points b (both n x 3) with weights w"""
    w = w / w.sum()
    ca, cb = w @ a, w @ b
    u, _, vt = np.linalg.svd((a - ca).T @ ((b - cb) * w[:, None]))
    d = np.diag([1, 1, np.sign(np.linalg.det(vt.T @ u.T)) or 1])
    r = vt.T @ d @ u.T
    return r, cb - r @ ca


def skeleton(pos, bones=16, rounds=25):
    """Bones and weights (four at most per vertex) that move frame 0 like all the frames. -> R, T, weights, error in m"""
    f, v, _ = pos.shape
    rest = pos[0]
    track = (pos - pos.mean(1, keepdims=True)).transpose(1, 0, 2).reshape(v, -1)
    seeds = [int(np.argmax(np.linalg.norm(track - track.mean(0), axis=1)))]
    for _ in range(bones - 1):
        seeds.append(int(np.argmax(np.min([np.linalg.norm(track - track[s], axis=1) for s in seeds], axis=0))))
    label = np.argmin([np.linalg.norm(track - track[s], axis=1) for s in seeds], axis=0)
    weight = np.eye(bones)[label] + 1e-6
    for turn in range(rounds):
        r, t = np.zeros((f, bones, 3, 3)), np.zeros((f, bones, 3))
        for b in range(bones):
            w = weight[:, b] ** 2 + 1e-9
            for k in range(f):
                r[k, b], t[k, b] = rigid(rest, pos[k], w)
        where = np.einsum("fbij,vj->fbvi", r, rest) + t[:, :, None]                 # every vertex carried by every bone
        far = np.sqrt(((where - pos[:, None]) ** 2).sum(-1).mean(0)).T              # vertex x bone
        weight = np.zeros((v, bones))
        for i in range(v):
            best = np.argsort(far[i])[:1 if turn < rounds // 2 else 4]
            a = where[:, best, i].transpose(0, 2, 1).reshape(-1, len(best))
            g, y = a.T @ a, a.T @ pos[:, i].reshape(-1)
            keep = list(range(len(best)))
            while True:                                                              # least squares, sum 1, none below 0
                n = len(keep)
                q = np.zeros((n + 1, n + 1))
                q[:n, :n], q[:n, n], q[n, :n] = g[np.ix_(keep, keep)] + 1e-6 * np.eye(n), 1, 1
                x = np.linalg.solve(q, np.r_[y[keep], 1])[:n]
                if n == 1 or x.min() >= 0:
                    break
                keep.pop(int(np.argmin(x)))
            weight[i, best[keep]] = np.clip(x, 0, 1)
    made = np.einsum("vb,fbvi->fvi", weight, where)
    return r, t, weight, float(np.sqrt(((made - pos) ** 2).sum(-1).mean()))


def quaternion(r):
    m = np.eye(4)
    m[:3, :3] = r.T
    return sm2.trs(m)[1]


def export(mod, paks, out, row, maxtex, maxmap):
    s = row["swarm"]
    pos, faces, uv, tex = frames(mod, paks, s["data"])
    r, t, weight, err = skeleton(pos, s.get("bones", 16))
    used = [b for b in range(weight.shape[1]) if weight[:, b].max() > 0.01]
    rest, w = pos[0], sm2.Glb()
    pivot = {b: (weight[:, b] @ rest) / weight[:, b].sum() for b in used}
    normal = np.zeros_like(rest)
    np.add.at(normal, faces.reshape(-1), np.repeat(np.cross(rest[faces[:, 1]] - rest[faces[:, 0]], rest[faces[:, 2]] - rest[faces[:, 0]]), 3, 0))
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-9)
    if np.sum(np.einsum("ij,ij->i", normal, rest - rest.mean(0))) < 0:               # faces must look outwards
        faces, uv, normal = faces[:, ::-1], uv[:, ::-1], -normal
    corners, back = np.unique(np.c_[faces.reshape(-1), uv.reshape(-1, 2).round(5)], axis=0, return_inverse=True)
    vert = corners[:, 0].astype(int)
    order = np.argsort(-weight[:, used], axis=1)[:, :4]
    top = np.take_along_axis(weight[:, used], order, 1)
    top /= top.sum(1, keepdims=True)

    copies = s["copies"]                                                             # [x, z, turn in degrees, size, frames ahead]
    joints, ibm, P, N, J, W, F = [], [], [], [], [], [], []
    w.j["nodes"].append(dict(name="swarm", children=[]))
    for c, (x, z, turn, size, _) in enumerate(copies):
        a = math.radians(turn) / 2
        root = len(w.j["nodes"])
        w.j["nodes"][0]["children"].append(root)
        w.j["nodes"].append(dict(name=f"body{c}", translation=[x, 0, z], rotation=[0, math.sin(a), 0, math.cos(a)], scale=[size] * 3, children=[]))
        base = sm2.compose([x, 0, z], [0, math.sin(a), 0, math.cos(a)], [size] * 3)
        first = len(joints)
        for b in used:
            w.j["nodes"][root]["children"].append(len(w.j["nodes"]))
            joints.append(len(w.j["nodes"]))
            w.j["nodes"].append(dict(name=f"b{c}_{b}", translation=pivot[b].tolist()))
            ibm.append(np.linalg.inv(sm2.compose(pivot[b], [0, 0, 0, 1], [1, 1, 1]) @ base).reshape(16))
        F.append(back.reshape(-1, 1) + sum(len(p) for p in P))
        P.append((np.c_[rest[vert], np.ones(len(vert))] @ base)[:, :3])
        N.append(normal[vert] @ base[:3, :3] / size)
        J.append(order[vert] + first)
        W.append(top[vert])
    P, N, J, W = np.concatenate(P), np.concatenate(N), np.concatenate(J), np.concatenate(W)
    w.j["skins"].append(dict(joints=joints, inverseBindMatrices=w.acc(np.array(ibm, np.float32), "MAT4")))
    pics = {k: w.image(v) for k, v in sm2.material(tex, paks, maxtex, maxmap).items()}
    pbr = dict(metallicFactor=1.0, roughnessFactor=1.0, baseColorTexture=dict(index=pics["color"]), metallicRoughnessTexture=dict(index=pics["orm"]))
    w.j["materials"].append(dict(name=tex, pbrMetallicRoughness=pbr, normalTexture=dict(index=pics["normal"]), occlusionTexture=dict(index=pics["orm"])))
    att = dict(POSITION=w.acc(P.astype(np.float32), "VEC3", True), NORMAL=w.acc(N.astype(np.float32), "VEC3"),
               TEXCOORD_0=w.acc(np.tile(corners[:, 1:], (len(copies), 1)).astype(np.float32), "VEC2"),
               JOINTS_0=w.acc(J.astype(np.uint16), "VEC4"), WEIGHTS_0=w.acc(W.astype(np.float32), "VEC4"))
    tri = np.concatenate(F).astype(np.uint32)
    w.j["meshes"].append(dict(name=mod.name, primitives=[dict(attributes=att, indices=w.acc(tri, "SCALAR"), material=0)]))
    w.j["nodes"].append(dict(name=mod.name + "_mesh", mesh=0, skin=0))
    w.j["scenes"].append(dict(nodes=[0, len(w.j["nodes"]) - 1]))

    for name, (first, last, laps) in s["clips"].items():                             # frames first..last of the picture, repeated
        n = last - first
        steps = n * laps + 1
        time = w.acc((np.arange(steps) / s.get("fps", 30)).astype(np.float32), "SCALAR", True)
        an = dict(name=name, samplers=[], channels=[])

        def key(node, path, values, typ):
            an["samplers"].append(dict(input=time, output=w.acc(np.asarray(values, np.float32), typ), interpolation="LINEAR"))
            an["channels"].append(dict(sampler=len(an["samplers"]) - 1, target=dict(node=node, path=path)))
        fall = name == s.get("fall")                                                  # the game has no death for them: roll over and lie
        for c, (x, z, turn, size, ahead) in enumerate(copies):
            at = np.full(steps, first) if fall else first + (np.arange(steps) + ahead) % n
            for i, b in enumerate(used):
                node = joints[c * len(used) + i]
                key(node, "rotation", [quaternion(r[k, b]) for k in at], "VEC4")
                key(node, "translation", [r[k, b] @ pivot[b] + t[k, b] for k in at], "VEC3")
            if fall:
                u = np.clip((np.arange(steps) / (steps - 1) * 1.6 - 0.06 * (c % 5)), 0, 1) ** 2 * math.radians(150 if c % 2 else -150) / 2
                a = math.radians(turn) / 2
                # first the copy's own turn about y, then the roll about its long axis
                roll = np.c_[math.sin(a) * np.sin(u), math.sin(a) * np.cos(u), math.cos(a) * np.sin(u), math.cos(a) * np.cos(u)]
                key(1 + c * (len(used) + 1), "rotation", roll, "VEC4")
                key(1 + c * (len(used) + 1), "translation", np.c_[np.full(steps, x), 0.38 * size * np.sin(np.abs(u)), np.full(steps, z)], "VEC3")
        w.j["animations"].append(an)
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    w.save(out)
    print(f"{out}: {len(copies)} x {mod.name}, {len(tri) // 3} triangles, {len(joints)} bones, off the original motion by {err * 1000:.1f} mm")
    return dict(tris=len(tri) // 3, height=float(P[:, 1].max() - P[:, 1].min()), bones=len(joints), missing=[])
