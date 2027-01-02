#!/usr/bin/env python3
"""Colour presets for a pack: which part of every model takes which of the three army colours.

    pack_paint.py <pack repo> [--force] [--schemes] [model ...]
    pack_paint.py <pack repo> --compare DIR [model ...]     makes all shares afresh into DIR, changes nothing in the pack and
                                                            says which of the pack's own files differ, and by how much

1. <repo>/pack/schemes.json: the race's own colour schemes, from the source's team colour files (--schemes: only this).
   The first is the one the models were converted with (sources.json "teamcolour"), so it is the look they have.
2. <repo>/out/models/<file>.paint beside every .tyrm: the shares picture. With F the model's colour picture and c0 the
   first scheme, all as sRGB 0..1, the plugin (plugin/Paint.cs) shows

       F + red * (primary - primary0) + green * (secondary - secondary0) + blue * (trim - trim0)

   so the first scheme is the model as it is, to the bit, and no picture is made for it. A model converted in colours of its
   own (sources.json, the model's "teamcolour") names them in pack/mapping.json, "paintedIn": [nine numbers]; they are then its
   primary0, secondary0, trim0. This tool checks the entry and says when it is missing.

Where the shares come from
  converted model   the source adds up, per point, a fixed part and a share of each team colour (blender_dow's
                    ApplyTeamcolor: OVERLAY per colour, then ADD). Two more conversions, with the three colours pure
                    red/green/blue and with all three black, differ by exactly those shares. tools/surface_glb.py --also
                    moves them into the model's layout; its light and shade are then put on them.
                    They have to come from the converter that made the model: another one lays the picture out otherwise, and
                    the shares land in the wrong places. recipe() finds it, matches() checks the result against the model and
                    refuses it when it does not fit.
  grafted model     (sources.json "graft") the same two conversions of both models it is made of, put together the same way.
  remade building   its Blender materials: pack/paint.json {"buildings": {"hull": 0, "maroon": 1, "white": 2}} says which
                    are primary, secondary, trim (tools/paint_zones.py paints them in the model's layout);
                    "only": {"bld_x": {"stone": null}} changes the list for one building.

File: gzip of "PNT2", u32 length, DXT1 picture with its smaller sizes.
Incremental like the other steps (record: out/paint/<model>.stamp). env: JOBS conversions at a time (default 4; each needs
its own copy of the Blender user folder, made here), others as in tools/pack_convert.sh and tools/pack_surface.py.
"""
import concurrent.futures
import gzip
import glob
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from glb2tyrm import dds  # noqa: E402
import own_art  # noqa: E402
from pack_models import accepted, load_jsonc, remade  # noqa: E402
from pack_surface import rsh_roots  # noqa: E402
from surface_glb import BLENDER, Glb  # noqa: E402

PAINT_VERSION = "1"
LUM = np.array([.2126, .7152, .0722], np.float32)
SCR = os.path.join(os.environ.get("DOW4_SCRATCH", os.path.expanduser("~/.hermes/cache/scratch")), "ua")
TC_ROOT = os.environ.get("TC_ROOT", os.path.join(SCR, "survey/sga_art/art/team_colours"))
UA_SRC = os.environ.get("UA_SRC", os.path.join(HERE, "../../dow4-tyranids/src/ua/extracted"))
SURVEY = os.environ.get("SURVEY", os.path.join(HERE, "../../dow4-tyranids/out/ua-survey"))
KEYS = ("Primary", "Secondary", "Trim")
OFF_MAX = .08  # see matches(). Measured on all packs 2026-12-31: right conversions up to 5.8 %, wrong ones from 10.3 % up
AGAIN = "Convert it again (tools/pack_convert.sh, FORCE=1) or bring its line in pack/art.tsv or tools/convert_all.sh up to date"
STRONG = 40 / 255  # an army colour whose channels lie further apart than this is a strong one, see gains()
BUILDING_GAIN = .55  # how bright a zone's middle is against its scheme colour (T'au ochre 255,183,94 -> hull 142,101,56)


def tc_file(rel):
    for p in [os.path.join(TC_ROOT, rel)] + sorted(glob.glob(f"{UA_SRC}/*/*/[Dd]ata/art/team_colours/{rel}")):
        if os.path.exists(p):
            return os.path.realpath(p)
    sys.exit("no team colour file " + rel)


def tc_read(path):
    s = open(path, encoding="latin-1", newline="").read()
    r = {}
    for k in KEYS:
        m = re.search(r"\b%s\s*=\s*\{([^}]*)\}" % k, s)
        v = dict(re.findall(r"([rgb])\s*=\s*([\d.]+)", m.group(1))) if m else {}
        r[k] = [int(float(v.get(c, 128))) for c in "rgb"]
    n = re.search(r'force_name\s*=\s*"([^"]*)"', s)
    return n.group(1).strip() if n else "", r


def keep_known(out, dst, skip):
    """A scheme of the pack whose team colour file is not here (scratch is pruned; a pack has files of its own) stays."""
    try:
        was = json.load(open(dst, encoding="utf-8"))
    except (OSError, ValueError):
        return out
    out, have = list(out), {x["id"] for x in out}
    for i, x in enumerate(was):
        if x["id"] not in have and x["id"] not in skip:
            print(f"note: no team colour file for the scheme {x['id']}, it stays as it is in schemes.json")
            out.insert(max(1, min(i, len(out))), x)
    return out


def schemes(repo, src, save=True):
    first = src["teamcolour"]
    main = tc_file(first)
    cfg = os.path.join(repo, "pack", "paint.json")
    cfg = load_jsonc(cfg) if os.path.exists(cfg) else {}
    out, names = [], cfg.get("names", {})
    files = [main] + sorted(p for p in glob.glob(os.path.join(os.path.dirname(main), "*.teamcolour")) if os.path.realpath(p) != main)
    for p in files:
        i = re.sub(r"[^a-z0-9]+", "", os.path.basename(p)[:-len(".teamcolour")].lower())
        if i in cfg.get("skip", []):
            continue
        name, c = tc_read(p)
        name = names.get(i) or (name if name and not name.startswith("$") else i.title())
        out.append({"id": i, "name": name, "primary": c["Primary"], "secondary": c["Secondary"], "trim": c["Trim"]})
    dst = os.path.join(repo, "pack", "schemes.json")
    out = keep_known(out, dst, cfg.get("skip", []))
    txt = "[\n" + ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in out) + "\n]\n"
    if not os.path.exists(dst) or open(dst, encoding="utf-8").read() != txt:
        if save:
            open(dst, "w", encoding="utf-8").write(txt)
        else:
            print("DIFFERS schemes.json")
    print(f"{len(out)} schemes: " + ", ".join(x["name"] for x in out))
    return out, cfg


def pure_colours(src, dst, on):
    """The team colour file with the three colours pure red/green/blue, or black."""
    s = open(src, encoding="latin-1", newline="").read()
    for i, k in enumerate(KEYS):
        v = [255 if on and j == i else 0 for j in range(3)]
        s, n = re.subn(r"(\b%s\s*=\s*\{)[^}]*(\})" % k, lambda m: f"{m[1]}\r\n\t\tb = {v[2]},\r\n\t\tg = {v[1]},\r\n\t\tr = {v[0]},\r\n\t{m[2]}", s)
        if n != 1:
            sys.exit(f"{src}: {k} found {n} times")
    open(dst, "w", encoding="latin-1", newline="").write(s)


def picture(glb):
    """A finished model's colour picture and its glow, 0..1."""
    g = Glb(glb)
    m = g.j["materials"][0]
    f = lambda t, mode: None if t is None else np.asarray(g.picture(t["index"]).convert(mode), np.float32) / 255
    return f(m["pbrMetallicRoughness"].get("baseColorTexture"), "RGB"), f(m.get("emissiveTexture"), "RGB")


def layout(glb):
    g = Glb(glb)
    return np.concatenate([g.acc(p["attributes"]["TEXCOORD_0"]) for m in g.j["meshes"] for p in m["primitives"]])


def write(path, share):
    o = io.BytesIO()
    Image.fromarray(np.clip(np.round(share * 255), 0, 255).astype(np.uint8), "RGB").save(o, "PNG", compress_level=1)
    b = dds(o.getvalue(), False)
    if b[:4] != b"DDS ":
        sys.exit("the picture could not be packed (Pillow 11.2 or newer is needed)")
    with gzip.open(path + ".tmp", "wb", 6) as f:
        f.write(b"PNT2" + struct.pack("<I", len(b)) + b)
    os.replace(path + ".tmp", path)


def run(cmd, log, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    open(log, "a").write(r.stdout + r.stderr)
    return r


def art(repo):
    """The two lists a model can come from, each {name: [name, source .whm, team colour, options]}: pack/art.tsv
    (tools/pack_convert.sh) and the Tyranid repository's own older converter (its tools/convert_all.sh)."""
    f, own = os.path.join(repo, "pack", "art.tsv"), os.path.join(repo, "tools", "convert_all.sh")
    new = {r[0]: r for r in (l.rstrip("\n").split("\t") for l in open(f) if l.strip())} if os.path.exists(f) else {}
    old, V = {}, {}
    for l in open(own) if os.path.exists(own) else []:
        m = re.match(r'\s*([STR])=(\S+)$', l)
        if m:
            V[m[1]] = m[2]
        m = re.match(r'\s*"(Tyranids_Art|UltimateApocalypse_THB) (\S+) (\S+)(?: (\S+))?"', l)
        if m:
            data = "Tyranids_Art/Data" if m[1] == "Tyranids_Art" else "UltimateApocalypse_THB/data"
            rel = re.sub(r"\$([STR])\b", lambda x: V[x[1]], m[2])
            old[m[3]] = [m[3], os.path.join(SCR, "dowroot", data, rel), "", "--vis " + m[4] if m[4] else "", "old"]
    return new, old


def grafted(repo, name):
    """The "graft" entry of a model made out of two others. pack_graft.py imports a tool that imports this one, hence here and not above."""
    from pack_graft import grafts
    return grafts(repo).get(name)


def recipe(repo, name, lists):
    """The line that made out/glb/<name>.glb. pack_convert.sh leaves a <name>.job beside what it converts; without one the
    model is the older converter's, whether or not a generated art.tsv lies there and names it too."""
    new, old = lists
    g = grafted(repo, name)
    if g:  # its colours are the figure's; what hangs on it is part of the record
        return recipe(repo, g["on"], lists) + ["graft " + json.dumps(g, sort_keys=True), *recipe(repo, g["from"], lists)]
    if os.path.exists(os.path.join(repo, "out", "glb", name + ".job")):
        if name in new:
            return new[name]
        raise RuntimeError("converted by tools/pack_convert.sh, but pack/art.tsv " +
                           ("does not name it" if new else "is not there") + ": run tools/draft_art.py")
    if name in old:
        return old[name]
    if name in new:
        return new[name]
    raise RuntimeError("in neither pack/art.tsv nor tools/convert_all.sh: not a model this tool can measure")


def painted_in(row, spec, first):
    """The three colours a model was converted in, 0..1. They must be the ones the plugin counts its schemes from: the first scheme's,
    or the "paintedIn" of the model's mapping.json entry."""
    own, said = first, spec.get("paintedIn")
    if row and row[2]:
        own = tc_read(tc_file(row[2]))[1]
        own = np.array([own[c] for c in KEYS], np.float32) / 255
    want = [int(round(float(x) * 255)) for x in own.ravel()]
    if said is not None and list(said) != want:
        raise RuntimeError(f'"paintedIn" in pack/mapping.json is {said}, but the model was converted in {want}')
    return own, want if said is None and not np.allclose(own, first, atol=1e-3) else None


def matches(base, glbs, full, black, now, own):
    """Do the two measuring conversions (full: pure colours, black) belong to the model? They must have its layout, and the fixed
    part + shares x the colours it was converted in (own) must give its picture (now; all three moved into the finished layout).
    Returns how much of what the army colours paint is off by more than 32 of 255; the rest of the model cannot get a wrong
    colour from a scheme."""
    a = layout(base)
    for g in glbs:
        b = layout(g)
        if a.shape != b.shape or np.abs(a - b).max() > 1e-4:
            raise RuntimeError("the model was not converted this way: its layout is another one. " + AGAIN)
    if "gild" in (Glb(base).j["asset"].get("extras") or {}):  # tools/gild.py has painted on the model since
        return 0.
    share = np.clip(full - black, 0, 1)
    look = (share.max(-1) > .05) & (np.maximum(full, black).max(-1) < .9)  # near white a pure colour is cut off, no sum there
    off = np.abs(np.clip(black + share @ own, 0, 1) - now).max(-1) > 32 / 255
    off = float(off[look].mean()) if look.any() else 0.
    if off > OFF_MAX:
        raise RuntimeError(f"the model was not converted this way: {off:.0%} of its painted surface has other colours than the measuring conversions give. " + AGAIN)
    return off


def gains(times, own):
    """What the shares of the three army colours are multiplied by, (h, w, 3). times: what the surface step multiplied the model's
    colour by (its times.npy). Not the change in brightness: that step also lays a little grey over dark places, and taken for army
    colour it makes a scheme take away more of a dark red than is there (grey armour came out teal). A grey or black army colour
    cannot leave a tint; its factor stays at 1.1 at most, or the dark armour's strong lift makes every lighter scheme too bright."""
    strong = own.max(1) - own.min(1) > STRONG
    return np.where(strong, times[..., None], np.minimum(times[..., None], 1.1))


def measure(repo, name, lists, tc, tmp, bres):
    """The two measuring conversions of a model: in pure colours, in black."""
    g = grafted(repo, name)
    if g:
        from pack_graft import graft
        made = []
        for m in (g["on"], g["from"]):
            os.makedirs(os.path.join(tmp, m), exist_ok=True)
            made.append(measure(repo, m, lists, tc, os.path.join(tmp, m), bres))
        out = [os.path.join(tmp, f"{i}.glb") for i in (1, 0)]
        for a, b, dst in zip(*made, out):
            graft(a, b, dict(g, clips=[]), dst)  # only the picture is measured
        return out
    row = recipe(repo, name, lists)
    if row[2]:  # a model may have a team colour file of its own (sources.json): its other colours, weapons and eyes, are in the
        tc = tc_file(row[2])  # fixed part, and its light is measured against its own first look
    whm, opts = row[1], (row[3] if len(row) > 3 else "").split()
    args, it = [], iter(opts)
    for o in it:
        if o == "--job":
            p = next(it)
            args += ["--job", p if p.startswith("/") else os.path.join(repo, "pack", p)]
        elif o == "--borrow":  # see pack_convert.sh
            sib, clips = next(it).split("=", 1)
            args += ["--xref", os.path.join(os.path.dirname(whm), sib + ".whm") + "=" + clips]
        elif o == "--xref-auto":
            q = subprocess.run([sys.executable, os.path.join(HERE, "xref_spec.py"), SURVEY, "art/ebps/" + whm.split("/art/ebps/")[1]], capture_output=True, text=True)
            if q.returncode == 0 and q.stdout.strip():
                args += ["--xref", q.stdout.strip()]
        else:
            args.append(o)
    log = os.path.join(tmp, "log.txt")
    glbs = []
    for on in (True, False):
        t, g = os.path.join(tmp, f"{int(on)}.teamcolour"), os.path.join(tmp, f"{int(on)}.glb")
        pure_colours(tc, t, on)
        env = dict(os.environ, BRES=bres)
        if row[-1] == "old":  # converted by that repository's own converter, through its own module chain
            env.update(DOWROOT=os.path.join(SCR, "dowroot"), MODULE="Tyranids" if "/Tyranids_Art/" in whm else "UltimateApocalypse_THB",
                       UA_CONVERT=os.path.join(repo, "tools", "ua_convert.py"))
        r = run([os.path.join(HERE, "convert_whm.sh"), whm, g, t] + args, log, env=env)
        if "UA_CONVERT_OK" not in r.stdout + r.stderr or not os.path.exists(g):
            raise RuntimeError("conversion failed, see " + log)
        glbs.append(g)
    return glbs


def converted(repo, name, lists, tc, tmp, bres, own):
    """Shares of a converted model."""
    log, glbs = os.path.join(tmp, "log.txt"), measure(repo, name, lists, tc, tmp, bres)
    base = os.path.join(repo, "out", "glb", name + ".glb")
    done = os.path.join(repo, "out", "surface", name + ".glb")
    opts = json.loads(open(done[:-4] + ".stamp").read().split("\n")[0])["opts"]
    flags = []
    for k, v in opts.items():
        flags += ["--" + k] if v is True else [] if v is False else ["--" + k, str(v)]
    for r_ in rsh_roots():
        flags += ["--rsh", r_]
    keep, again = os.path.join(tmp, "pics"), os.path.join(tmp, "again.glb")
    r = run([sys.executable, os.path.join(HERE, "surface_glb.py"), base, again, "--keep", keep, "--also", glbs[0], "--also", glbs[1], "--also", base] + flags, log)
    if r.returncode:
        raise RuntimeError("surface step failed, see " + log)
    a, b = layout(done), layout(again)
    if a.shape != b.shape or np.abs(a - b).max() > 1e-4:
        raise RuntimeError("the layout is not the finished model's")
    F, glow = picture(done)
    P, O, now = (np.asarray(Image.open(os.path.join(keep, f"also_{i}.png")).convert("RGB"), np.float32) / 255 for i in range(3))
    k = np.clip(P - O, 0, 1)
    k[k < .012] = 0
    off = matches(base, glbs, P, O, now, own)
    more = 1
    if opts.get("lighten"):  # a part made lighter: every scheme's colours in it are, by as much
        part = np.asarray(Image.open(os.path.join(keep, "lighten.png")).convert("RGB"), np.float32)[..., :1] / 255
        more = 1 + (float(opts["lighten"].rsplit(":", 2)[1]) - 1) * part
    return F, k * gains(np.load(os.path.join(keep, "times.npy")).astype(np.float32), own) * more, glow, off


def shares_in(path):
    """The shares picture of a .paint file, 0..1."""
    b = gzip.open(path).read()
    return np.asarray(Image.open(io.BytesIO(b[8:])).convert("RGB"), np.float32) / 255


def differs(old, new, table, own):
    """How far two shares pictures of a model lie apart in the game: the largest difference any scheme shows, as the mean over
    the picture and the share of it that is off by more than 16 of 255."""
    a, b = shares_in(old), shares_in(new)
    if a.shape != b.shape:
        return 1., 1., f"size {a.shape[1]} -> {b.shape[1]}"
    c = np.array([[t[x] for x in ("primary", "secondary", "trim")] for t in table], np.float32) / 255
    worst = max(((float(d.mean()), float((d > 16 / 255).mean()), t["id"]) for t, d in
                 ((t, np.abs((b - a) @ (m - own)).max(-1)) for t, m in zip(table[1:], c[1:]))), default=(0., 0., ""))
    return worst


def zones_of(cfg, name):
    return {k: v for k, v in dict(cfg["buildings"], **cfg.get("only", {}).get(name, {})).items() if v is not None}


def zone_file(blend, size, zones):
    """Where the picture of these zones is kept: beside the real .blend, so that packs which share a building bake it once."""
    blend = os.path.realpath(blend)
    return os.path.join(os.path.dirname(blend), ".zones-" + hashlib.sha1(json.dumps([size, zones], sort_keys=True).encode()).hexdigest()[:10] + ".png")


def zone_picture(blend, size, zones, log):
    png = zone_file(blend, size, zones)
    if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(blend):
        spec = log + ".json"
        json.dump(zones, open(spec, "w"))
        run([BLENDER, "-b", "--factory-startup", blend, "--python", os.path.join(HERE, "paint_zones.py"), "--", png, str(size), spec], log,
            env={"HOME": os.environ["HOME"], "PATH": "/usr/bin:/bin"})
        if not os.path.exists(png) or os.path.getmtime(png) < os.path.getmtime(blend):
            raise RuntimeError("zones not painted, see " + log)
    return png


def building(repo, name, glb, cfg, tmp, first):
    """Shares of a remade building."""
    zones = zones_of(cfg, name)
    F, glow = picture(glb)
    if F.shape[0] != F.shape[1]:
        raise RuntimeError(f"made by the pack's own tool, which put parts of its own beside the building's picture ({F.shape[1]} x {F.shape[0]}): "
                           "its shares cannot be measured here, the ones it has stay")
    png = zone_picture(os.path.join(os.path.dirname(glb), name + ".blend"), F.shape[0], zones, os.path.join(tmp, "log.txt"))
    z = np.asarray(Image.open(png).convert("RGB"), np.float32) / 255
    L, share = F @ LUM, np.zeros_like(z)
    for i in range(3):
        on = z[..., i] > .9
        if on.any():
            k = np.clip(BUILDING_GAIN * L / max(float(np.median(L[on])), .02), 0, 1)
            # never take more of the first scheme's colour away than the picture has: a red gone below nothing and
            # clipped there leaves the new colour with too little red (grey came out cyan)
            for c in range(3):
                if first[i, c] > .2:
                    k = np.minimum(k, F[..., c] / first[i, c])
            share[..., i] = z[..., i] * k
    return F, share, glow


def main():
    argv, apart = sys.argv[1:], None
    if "--compare" in argv:
        i = argv.index("--compare")
        if i + 1 >= len(argv):
            sys.exit(__doc__)
        apart = os.path.abspath(os.path.expanduser(argv[i + 1]))
        del argv[i:i + 2]
    args = [a for a in argv if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    force = apart or "--force" in argv or os.environ.get("FORCE") == "1"
    repo, only = os.path.abspath(os.path.expanduser(args[0])), set(args[1:])
    src = load_jsonc(os.path.join(repo, "pack", "sources.json"))
    table, cfg = schemes(repo, src, not apart)
    if "--schemes" in sys.argv:
        return
    first = np.array([table[0][k] for k in ("primary", "secondary", "trim")], np.float32) / 255
    models = load_jsonc(os.path.join(repo, "pack", "mapping.json")).get("models", {})
    lists, new, tc = art(repo), accepted(repo), tc_file(src["teamcolour"])
    out = apart or os.path.join(repo, "out", "paint")
    os.makedirs(out, exist_ok=True)
    todo, fresh, bad, ours = [], 0, [], own_art.switched_on(repo)
    for name, spec in models.items():
        if only and name not in only or name in ours:          # its .paint came with it (tools/own_art.py)
            continue
        s, glb = spec.get("source", name), None
        if name in new:
            glb, _ = remade(repo, name)
        look = glb or os.path.join(repo, "out", "surface", s + ".glb")
        dst = os.path.join(repo, "out", "models", spec.get("file", name + ".tyrm"))[:-5] + ".paint"
        if not os.path.exists(look):
            bad.append((name, "no finished model"))
            continue
        try:
            row = [] if glb else recipe(repo, s, lists)
            colours = painted_in(row, spec, first)
        except RuntimeError as e:
            bad.append((name, str(e)))
            continue
        st = os.stat(look)
        made = json.dumps([2, cfg.get("buildings"), cfg.get("only", {}).get(name)]) if glb else hashlib.sha1("\t".join(row).encode()).hexdigest()
        want = json.dumps({"paint": PAINT_VERSION, "glb": [st.st_size, st.st_mtime_ns], "job": made, "first": first.tolist()}, sort_keys=True)
        stamp = os.path.join(out, name + ".stamp")
        if not force and os.path.exists(dst) and os.path.exists(stamp) and open(stamp).read() == want:
            fresh += 1
            continue
        todo.append((name, s, glb, dst, stamp, want, colours))
    for name, err in bad:
        print(f"FAILED {name}: {err}", flush=True)
    n = max(1, int(os.environ.get("JOBS", "4")))
    work = os.path.join(out, "work")
    spare = [os.path.join(work, f"bres{i}") for i in range(n)]

    def one(job):
        (name, s, glb, dst, stamp, want, (own, missing)), off = job, None
        live = dst
        if apart:
            dst = os.path.join(out, name + ".paint")
        tmp = os.path.join(work, name)
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        try:
            if glb:
                if not cfg.get("buildings"):
                    raise RuntimeError('pack/paint.json has no "buildings"')
                F, share, glow = building(repo, name, glb, cfg, tmp, first)
            else:
                b = spare.pop()
                try:
                    if not os.path.exists(b):
                        shutil.copytree(os.path.join(SCR, "bres"), b, symlinks=True)
                    F, share, glow, off = converted(repo, s, lists, tc, tmp, b, own)
                finally:
                    spare.append(b)
            if glow is not None:  # what shines by itself keeps its colour
                g = np.asarray(Image.fromarray((glow.max(-1) * 255).astype(np.uint8)).resize(share.shape[1::-1]), np.float32) / 255
                share = share * np.clip(1 - g * 4, 0, 1)[..., None]
            write(dst, share)
            if not apart:
                open(stamp, "w").write(want)
            sheet(os.path.join(out, name + ".jpg"), F, share, table, own)
            shutil.rmtree(tmp, ignore_errors=True)
            line = "ok   %s: painted %s, %.1f MB" % (name, " ".join(f"{int((share[..., i] > .1).mean() * 100)}%" for i in range(3)), os.path.getsize(dst) / 1e6)
            if off is not None:
                line += f", {off:.1%} off"
            if missing and (share.max(-1) > .1).mean() > .001:
                line += f'. It was converted in colours of its own: its entry in pack/mapping.json needs "paintedIn": {missing}'
            if apart:
                m, much, where = differs(live, dst, table, own) if os.path.exists(live) else (1., 1., "the pack has none")
                line = f"{'same   ' if m * 255 < 1 and much < .01 else 'DIFFERS'} {name}: {m * 255:.1f} of 255, {much:.1%} of the picture ({where})" + line[line.index(":") + 1:]
            return name, line, None
        except Exception as e:  # noqa: BLE001 one model must not end the run
            return name, None, str(e)

    with concurrent.futures.ThreadPoolExecutor(n) as ex:
        for name, line, err in ex.map(one, todo):
            print(line or f"FAILED {name}: {err}", flush=True)
            if err:
                bad.append((name, err))
    if not any(n_ == t[0] for n_, _ in bad for t in todo):
        shutil.rmtree(work, ignore_errors=True)  # else the logs stay
    print(f"painted {len(todo) - sum(1 for n_, _ in bad if any(n_ == t[0] for t in todo))}, up to date {fresh}, failed {len(bad)}")
    sys.exit(1 if bad else 0)


def recolour(F, share, table, k, own=None):
    """The model in scheme k. own: the colours it was converted in, when they are not the first scheme's."""
    if k == 0:
        return F
    c = np.array([[t[x] for x in ("primary", "secondary", "trim")] for t in (table[0], table[k])], np.float32) / 255
    return np.clip(knee(F + share @ (c[1] - (c[0] if own is None else own)), F), 0, 1)


def knee(v, F):
    """The light end pulled in like tools/surface_glb.py does, where a scheme goes beyond what the model had."""
    top, was = v.max(-1, keepdims=True), F.max(-1, keepdims=True)
    lim = np.maximum(.62, was)
    return np.where(top > lim, v * (lim + (1 - lim) * .5 * (1 - np.exp(-(top - lim) / ((1 - lim) * .5 + 1e-3)))) / np.maximum(top, 1e-3), v)


def sheet(path, F, share, table, own=None):
    small = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).resize((384, 384), Image.BOX), np.float32) / 255
    f, s = small(F), small(share)
    im = [f, s] + [recolour(f, s, table, k, own) for k in range(1, min(len(table), 8))]
    Image.fromarray((np.concatenate(im, 1) * 255).astype(np.uint8)).save(path, quality=88)


if __name__ == "__main__":
    main()
