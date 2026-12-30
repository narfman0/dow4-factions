#!/usr/bin/env python3
"""One zip for both players of an online test evening (docs/online-evening.md): the plugin of this checkout's build, the packs that are played, the
switches of the evening (online-test.txt: the start is blocked when versions differ, every online battle is recorded) and a page of instructions.

    online_zip.py [--out FILE] [--packs dgu,dke,tau,eld]

The tables of each pack are those of its repository's origin/main (git archive, so nobody's unfinished work gets in), the art is what is built in the
repository's out/. Not a release: it goes to the players of the evening, not on a page. Prints the zip's checksum and what is in it.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time

import package_pack as pp

HERE = os.path.dirname(os.path.abspath(__file__))
SWITCHES = """# DoW4 Factions, test evening. These lines go before the settings; delete this file and the plugin is as usual.
# Check = block: a match cannot start when the players have different versions. warn: a popup only. Read again whenever a lobby opens.
Check = block
# Record = true: every online battle is written to the folder "online" beside this file. Nothing is sent anywhere.
Record = true
"""


def git(repo, *a, **k):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, **k).stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out")
    ap.add_argument("--packs", default="dgu,dke,tau,eld")
    a = ap.parse_args()
    want, repos = a.packs.split(","), {}
    for p in sorted(glob.glob(os.path.join(pp.ROOT, "..", "dow4-*", "pack", "pack.json"))):
        repo = os.path.realpath(os.path.dirname(os.path.dirname(p)))
        if os.path.isdir(os.path.join(repo, ".git")):
            repos[json.loads(re.sub(r"^\s*//.*$", "", open(p).read(), flags=re.M))["id"]] = repo
    if [x for x in want if x not in repos]:
        sys.exit(f"no repository for {[x for x in want if x not in repos]}")
    dll = os.path.join(pp.ROOT, "build", "DoW4Factions", "DoW4Factions.dll")
    code = hashlib.sha256(open(dll, "rb").read()).hexdigest()
    out = os.path.abspath(a.out or os.path.join(pp.ROOT, "dist", f"DoW4Factions-test-evening-{code[:8]}.zip"))
    here = lambda *x: os.path.join(pp.ROOT, *x)  # noqa: E731
    files = {pp.TOP + "DoW4Factions.dll": dll, pp.TOP + "NVorbis.dll": here("build", "DoW4Factions", "NVorbis.dll"),
             pp.TOP + "NVorbis-LICENSE.txt": here("docs", "licenses", "NVorbis-LICENSE.txt"), pp.TOP + "LICENSE": here("LICENSE"),
             pp.TOP + "CREDITS.md": here("CREDITS.md"), pp.TOP + "README.md": here("README.md"),
             pp.TOP + "online-test.txt": SWITCHES.replace("\n", "\r\n").encode(),
             "READ ME FIRST.txt": open(os.path.join(HERE, "online_evening_friend.txt"), encoding="utf-8").read().replace("\n", "\r\n").encode()}
    with tempfile.TemporaryDirectory() as t:
        stages = []
        for i in want:
            stage = os.path.join(t, os.path.basename(repos[i]))
            os.mkdir(stage)
            subprocess.run(["tar", "-x", "-C", stage], input=git(repos[i], "archive", "origin/main"), check=True)
            if os.path.exists(os.path.join(stage, "out")):
                sys.exit(f"{repos[i]} has out/ in git")
            os.symlink(os.path.join(repos[i], "out"), os.path.join(stage, "out"))
            stages.append(stage)
            print(f"{i}: {os.path.basename(repos[i])} {git(repos[i], 'rev-parse', '--short', 'origin/main').decode().strip()}")
        pp.check_texts(stages, pp.text_check.default_texts())
        for s in stages:
            files.update(pp.pack_files(s, False)[1])
        started = time.time()
        pp.write(out, files)
    print(f"packed in {time.time() - started:.0f} s; plugin {code[:8]}, commit {git(pp.ROOT, 'rev-parse', '--short', 'HEAD').decode().strip()}"
          + (" + local changes" if git(pp.ROOT, "status", "--porcelain", "plugin").strip() else ""))
    h = hashlib.sha256()
    with open(out, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    print("sha256", h.hexdigest())


if __name__ == "__main__":
    main()
