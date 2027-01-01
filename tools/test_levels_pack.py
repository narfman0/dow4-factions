#!/usr/bin/env python3
"""Checks which further levels of a model (tools/dow2_level.py) a download holds: test_levels_pack.py <pack repo with a finished out/override>

Those of tools/dow2.json have to be in it, each with both files and its words in <model>.json, and no other one. So the packing has to go through with them, and to stop
when (1) a trial is there, (2) only its name, (3) a released one is missing, whole or in part, or (4) its words are not those of the table. Then a player's own
conversion, which cannot make them: it has to pass, and putting it in has to keep the ones from the download. Works on links in a folder of its own."""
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
ours = rt.levels()
if not ours:
    sys.exit("nothing to check: no level in tools/dow2.json")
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


(model, level), when = next(iter(ours.items()))
other = next(n for n in sorted(rt.read(rt.HERE / "dow2.json")["tyr"]["models"]) if (n, "near") not in ours and not n.startswith("bld_"))


def named(m, name, levels):
    spec = json.loads((m / f"{name}.json").read_text())
    write(m / f"{name}.json", {**spec, "levels": levels})


def trial(m):
    for ext in (".tyrm", ".paint"):
        shutil.copy(m / f"{model}~{level}{ext}", m / f"{other}~near{ext}")
    named(m, other, {"near": {"above": 0.08}})


def less(m, exts, words):
    for ext in exts:
        (m / f"{model}~{level}{ext}").unlink()
    if words:
        spec = json.loads((m / f"{model}.json").read_text())
        del spec["levels"]
        write(m / f"{model}.json", spec)


case("as it is", lambda m: None, False)
case(f"with a trial, {other}~near", trial, True)
case("only the name of a trial", lambda m: named(m, other, {"near": {"above": 0.08}}), True)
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
