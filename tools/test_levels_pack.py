#!/usr/bin/env python3
"""Checks which further levels of a model (tools/dow2_level.py) a download holds: test_levels_pack.py <pack repo with a finished out/override>

RELEASED below names the meshes of our own that may be in a download: none. The owner keeps the own sculpts aside until the whole faction has them (2027-01-01), so the
packing has to go through without any, and to stop when (1) one is there, (2) only its files or (3) only its name.
Once some are released (here and in tools/dow2.json) they have to be in it, each with both files and its words in <model>.json: the packing stops too when (4) one is
missing, whole or in part, or (5) its words are not those of the table; and a player's own conversion, which cannot make them, has to keep the ones from the download.
Works on links in a folder of its own."""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import package_pack  # noqa: E402
import retribution as rt  # noqa: E402

repo = Path(sys.argv[1]).resolve()
RELEASED = set()  # {("hormagaunt", "near"), ...}: only on the owner's word
ours = rt.levels()
bad = 0


def say(ok, what, r):
    global bad
    bad += not ok
    print("ok  " if ok else "FAIL", what, "->", r)


def write(p, spec):
    p.unlink()  # a link: never write through it
    p.write_text(json.dumps(spec), encoding="utf-8")


def case(what, change, stops):
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / repo.name
        shutil.copytree(repo / "pack", t / "pack")
        for f in ("README.md", "CREDITS.md"):
            shutil.copy(repo / f, t / f)
        shutil.copytree(repo / "out/override", t / "out/override", copy_function=os.link if os.stat(tmp).st_dev == os.stat(repo).st_dev else shutil.copy)
        change(t / "out/override/models")
        try:
            files = package_pack.pack_files(str(t), False)[1]
            got = {n.split("/models/override/")[1] for n, p in files.items() if "~" in n or "~" in Path(str(p) if not isinstance(p, bytes) else "").name}
            say(not stops and got == {f.split("/")[1] for x in ours for f in rt.level_files(*x)}, what, f"packed, {len(files)} files, of levels: {sorted(got)}")
        except SystemExit as e:
            say(stops, what, f"stopped: {str(e)[-170:]}")


say(set(ours) == RELEASED, "meshes of our own in tools/dow2.json", sorted("~".join(x) for x in ours) or "none")
other = next(n for n in sorted(rt.read(rt.HERE / "dow2.json")["tyr"]["models"]) if (n, "near") not in ours and not n.startswith("bld_"))


def named(m, name, levels):
    spec = json.loads((m / f"{name}.json").read_text())
    write(m / f"{name}.json", {**spec, "levels": levels})


def trial(m, name=other, words=True):
    for ext in (".tyrm", ".paint"):
        shutil.copy(m / f"{name}{ext}", m / f"{name}~near{ext}")
    if words:
        named(m, name, {"near": {"above": 0.08}})


def less(m, exts, words):
    for ext in exts:
        (m / f"{model}~{level}{ext}").unlink()
    if words:
        spec = json.loads((m / f"{model}.json").read_text())
        del spec["levels"]
        write(m / f"{model}.json", spec)


case("as it is", lambda m: None, False)
for name in sorted({other, "hormagaunt", "termagant"} - {n for n, _ in ours}):
    case(f"with a trial, {name}~near", lambda m: trial(m, name), True)
case("only the files of a trial", lambda m: trial(m, words=False), True)
case("only the name of a trial", lambda m: named(m, other, {"near": {"above": 0.08}}), True)
if not ours:
    sys.exit(bool(bad))

(model, level), when = next(iter(ours.items()))
case(f"without {model}~{level}", lambda m: less(m, (".tyrm", ".paint"), True), True)
case("its files gone, its name still there", lambda m: less(m, (".tyrm", ".paint"), False), True)
case("its colours missing", lambda m: less(m, (".paint",), False), True)
case("shown at another size than the table says", lambda m: named(m, model, {level: {"above": 0.5}}), True)

with tempfile.TemporaryDirectory() as tmp:
    src, root = Path(tmp) / "src", Path(tmp) / "BepInEx/plugins/DoW4Tyranids/packs/tyr"
    shutil.copytree(repo / "pack", root)
    shutil.copytree(repo / "out/override", src)
    for k in rt.KINDS:
        shutil.copytree(src / k, root / k / "override")
    less(src / "models", (".tyrm", ".paint"), True)
    rt.install(root, src, True)
    now, was = root / "models/override", repo / "out/override/models"
    same = all((now / f.split("/")[1]).read_bytes() == (was / f.split("/")[1]).read_bytes() for f in rt.level_files(model, level))
    say(same and json.loads((now / f"{model}.json").read_text())["levels"] == {level: when}, "a player's own conversion over the download", "the level of the download stays" if same else "the level is lost")
    shutil.rmtree(root / "models")
    rt.install(root, src, True)
    say("levels" not in json.loads((now / f"{model}.json").read_text()), "and over a pack without one", "no word of it")
sys.exit(bool(bad))
