#!/usr/bin/python3
"""readme_shots.py <pack repo>... : the pictures of a pack's README, from saved test runs.

Reads <repo>/docs/shots.json, writes docs/base.jpg, docs/match.jpg, docs/units/*.jpg, docs/buildings/*.jpg and the
two marked blocks of README.md (<!-- base --> and <!-- shots -->). Starts no game: it only picks from out/runs.
To replace a picture after a new run, change its run name in shots.json and run this again. Needs Pillow.

shots.json:
  pack       pack id (as in the photo file names)
  base       {"run", "shot"}: screenshot number (or name) of out/runs/<run>/shots
  match      {"run", "shot", "crop": [x, y, width, height]}: crop is in the screenshot's own pixels;
             "staged": true when it is no match but a test run with attackers put next to the pack's army
  base       may have a "crop" too
  units      [[model, name], ...] or [[model, name, run], ...]: out/runs/<run>/factions/photo_*_<pack>_<model>_Idle.png
  buildings  same
  run        the run used where an entry names none
  missing    names with no usable picture yet (said so in the README)
"""
import glob, json, os, re, sys
from PIL import Image

RUNS = os.environ.get("RUNS") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out", "runs")
COLS = 3


def one(pattern):
    hits = sorted(glob.glob(os.path.join(RUNS, pattern)))
    if len(hits) != 1:
        sys.exit(f"{pattern}: {len(hits)} files, expected 1")
    return Image.open(hits[0]).convert("RGB")


def shot(c):
    """a run's screenshot, by number (007_Running_90s.png) or by name (base_02.png)"""
    n = c["shot"]
    im = one(f"{c['run']}/shots/{n}.png" if isinstance(n, str) else f"{c['run']}/shots/{n:03d}_*.png")
    if c.get("crop"):
        x, y, w, h = c["crop"]
        im = im.crop((x, y, x + w, y + h))
    return im


def save(im, width, path):
    im.resize((width, round(im.height * width / im.width)), Image.LANCZOS).save(
        path, quality=86, optimize=True, progressive=True)


def table(repo, cfg, kind):
    folder = os.path.join(repo, "docs", kind)
    os.makedirs(folder, exist_ok=True)
    cells, keep = [], set()
    for model, name, *run in cfg[kind]:
        im = one(f"{run[0] if run else cfg['run']}/factions/photo_*_{cfg['pack']}_{model}_Idle.png")
        w, h = im.size  # the subject is in the middle of the photo
        save(im.crop((int(w * .15), int(h * .15), int(w * .85), int(h * .85))), 960, f"{folder}/{model}.jpg")
        keep.add(f"{model}.jpg")
        cells.append(f"![{name}](docs/{kind}/{model}.jpg)<br>{name}")
    for old in set(os.listdir(folder)) - keep:
        os.remove(os.path.join(folder, old))
    cells += [""] * (-len(cells) % COLS)
    rows = ["| " + " | ".join(cells[i:i + COLS]) + " |" for i in range(0, len(cells), COLS)]
    return "\n".join(["|" + " |" * COLS, "|" + "---|" * COLS] + rows)


def block(text, name, body):
    new, n = re.subn(f"<!-- {name} -->.*?<!-- /{name} -->", lambda m: f"<!-- {name} -->\n{body}\n<!-- /{name} -->",
                     text, flags=re.S)
    if n != 1:
        sys.exit(f"README.md: {n} '{name}' blocks, expected 1")
    return new


for repo in sys.argv[1:]:
    cfg = json.load(open(f"{repo}/docs/shots.json"))
    readme = open(f"{repo}/README.md").read()
    title = readme.split("\n", 1)[0].lstrip("# ").replace(" for Dawn of War IV", "")

    b, m = cfg["base"], cfg["match"]
    for c, width, name in ((b, 1920, "base"), (m, 1600, "match")):
        im = shot(c)
        save(im, min(width, im.width), f"{repo}/docs/{name}.jpg")

    if m.get("staged"):
        intro = [f"![{title} fighting Orks in a test run](docs/match.jpg)",
                 "*All pictures are from test runs that place the faction's units and buildings on the map at once; in the "
                 "one above Orks were put next to them.*"]
    else:
        intro = [f"![{title} in a match between AI players](docs/match.jpg)",
                 "*A match between AI players. The picture at the top is a test run that places the faction's units and "
                 "buildings on the map at once; the ones below are from the same kind of run.*"]
    shots = [*intro,
             "### Unit pictures", table(repo, cfg, "units"), "### Building pictures", table(repo, cfg, "buildings")]
    if cfg.get("missing"):
        shots.append("No usable picture yet: " + ", ".join(cfg["missing"]) + ".")
    readme = block(readme, "base", f"![{title}: units and buildings in the game](docs/base.jpg)")
    readme = block(readme, "shots", "\n\n".join(shots))
    open(f"{repo}/README.md", "w").write(readme)
    print(f"{repo}: {len(cfg['units'])} units, {len(cfg['buildings'])} buildings")
