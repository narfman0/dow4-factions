#!/usr/bin/env python3
"""Checks that no download can hold another level of a model (tools/dow2_level.py): test_levels_pack.py <pack repo with such a level in out/override>

The packing has to stop (1) with the level there and (2) with only its files gone and its name still in <model>.json; (3) with both gone it has to go through and hold
nothing of it. Works on links in a folder of its own."""
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import package_pack  # noqa: E402

repo = Path(sys.argv[1]).resolve()
if not any("~" in p.name for p in (repo / "out/override/models").iterdir()):
    sys.exit("nothing to check: no level in this pack")
bad = 0


def case(what, want_stop):
    global bad
    try:
        files = package_pack.pack_files(str(t), False)[1]
        r = f"packed, {len(files)} files, {sum('~' in n or '~' in str(p) for n, p in files.items() if not isinstance(p, bytes))} of a level"
        ok = not want_stop and " 0 of a level" in r
    except SystemExit as e:
        r, ok = f"stopped: {str(e)[-150:]}", want_stop
    bad += not ok
    print("ok  " if ok else "FAIL", what, "->", r)


with tempfile.TemporaryDirectory() as tmp:
    t = Path(tmp) / repo.name
    shutil.copytree(repo / "pack", t / "pack")
    for f in ("README.md", "CREDITS.md"):
        shutil.copy(repo / f, t / f)
    shutil.copytree(repo / "out/override", t / "out/override", copy_function=os.link if os.stat(tmp).st_dev == os.stat(repo).st_dev else shutil.copy)
    m = t / "out/override/models"
    case("with a level", True)
    for p in list(m.iterdir()):
        if "~" in p.name:
            p.unlink()
    case("its files gone, its name still in the table", True)
    for p in m.glob("*.json"):
        spec = json.loads(p.read_text())
        if spec.pop("levels", None):
            p.unlink()
            p.write_text(json.dumps(spec))
    case("both gone", False)
sys.exit(bool(bad))
