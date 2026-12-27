#!/usr/bin/env python3
"""One zip per faction: dist/DoW4<Name>-<version>.zip for each pack repo.

    package_pack.py [--art] [--dll FILE] [pack repo ...]

Default repos: every sibling pack but the Tyranids, which have a plugin and a download of their own (name the repo to
pack them for this plugin; that zip and their own plugin must not be installed together). A zip unpacks into
the game folder (next to DawnOfWar4.exe) and holds BepInEx/plugins/DoW4Factions/: the shared plugin and that one pack.
Several can be unpacked over each other: the plugin in them is the same file and each pack has its own folder.

Without --art a zip is code and data tables only, as tools/package.sh makes it: that is the one to publish.
--art adds the models, unit pictures and voices built on this machine and writes dist/local/DoW4<Name>-<version>-full.zip.
Those are made from other people's files: for your own machines, not for a release. Stand-ins made from other games
(an "override" folder) are left out of both.

Nothing is rebuilt: the DLL is the one in build/ (or --dll), so what was tested is what is packed.
"""
import argparse
import glob
import hashlib
import json
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "BepInEx/plugins/DoW4Factions/"
CODE = (".dll", ".json", ".md", "LICENSE")
STORED = (".png", ".ogg", ".tyrm", ".paint")  # packed already


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="*")
    ap.add_argument("--art", action="store_true")
    ap.add_argument("--dll", default=os.path.join(ROOT, "build", "DoW4Factions", "DoW4Factions.dll"))
    a = ap.parse_args()
    version = re.search(r"<Version>(.*?)</Version>", open(os.path.join(ROOT, "plugin", "DoW4Factions.csproj")).read()).group(1)
    if f'Version = "{version}"' not in open(os.path.join(ROOT, "plugin", "Plugin.cs")).read():
        sys.exit("DoW4Factions.csproj and Plugin.Version in Plugin.cs name different versions: bump both")
    repos = a.repos or sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "..", "dow4-*", "pack", "pack.json"))
                              if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(p)), ".git"))
                              and not os.path.dirname(os.path.dirname(p)).endswith("dow4-tyranids"))
    for repo in repos:
        repo = os.path.realpath(repo)
        pack = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "pack.json")).read(), flags=re.M))
        name = "DoW4" + "".join(w.capitalize() for w in os.path.basename(repo).split("-")[1:])
        files = {TOP + "DoW4Factions.dll": a.dll,
                 TOP + "NVorbis.dll": os.path.join(ROOT, "build", "DoW4Factions", "NVorbis.dll"),
                 TOP + "LICENSE": os.path.join(ROOT, "LICENSE"), TOP + "CREDITS.md": os.path.join(ROOT, "CREDITS.md")}
        inside = f"{TOP}packs/{pack['id']}/"
        files[inside + "README.md"] = os.path.join(repo, "README.md")
        for p in glob.glob(os.path.join(repo, "pack", "*.json")):
            if os.path.basename(p) not in ("sources.json", "paint.json"):  # only the art tools read them
                files[inside + os.path.basename(p)] = p
        if a.art:
            for kind in ("models", "cards", "audio"):
                base = os.path.join(repo, "out", kind)
                if not os.path.isdir(base):
                    sys.exit(f"{name}: no out/{kind}, build the art first")
                for folder, dirs, names in os.walk(base):
                    dirs[:] = [d for d in dirs if d != "override"]
                    for n in names:
                        p = os.path.join(folder, n)
                        files[inside + kind + "/" + os.path.relpath(p, base).replace(os.sep, "/")] = p
            for p in glob.glob(os.path.join(repo, "out", "hud", pack["id"], "*.png")):  # only some packs have their own
                files[inside + "hud/" + os.path.basename(p)] = p
        else:
            bad = [n for n in files if not n.endswith(CODE)]
            if bad:
                sys.exit(f"refusing to pack non-code files: {bad[:5]}")
        out = os.path.join(ROOT, "dist", *(["local", f"{name}-{version}-full.zip"] if a.art else [f"{name}-{version}.zip"]))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
            for n in sorted(files):
                z.write(files[n], n, zipfile.ZIP_STORED if n.endswith(STORED) else zipfile.ZIP_DEFLATED)
        print(f"{out}: {os.path.getsize(out) / 1e6:.1f} MB, {len(files)} files")
    print("DLL sha256", hashlib.sha256(open(a.dll, "rb").read()).hexdigest()[:16])


if __name__ == "__main__":
    main()
