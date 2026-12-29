#!/usr/bin/env python3
"""The release zips: dist/DoW4<Name>-<version>.zip per faction and dist/DoW4Factions-<version>.zip, the plugin alone.

    package_pack.py [--tables] [--all] [--out DIR] [--dll FILE] [pack repo ...]

Default repos: every sibling pack; the plugin alone (to update it without the art) is packed then too. A faction's zip unpacks into the game folder (next
to DawnOfWar4.exe) and holds BepInEx/plugins/DoW4Factions/: the shared plugin and its packs, with their models, unit
pictures, icons, voices and HUD pictures (owner's decision, 2026-12-27; where they come from: CREDITS.md). Several can be
unpacked over each other: the plugin in them is the same file and each pack has its own folder.

Never packed: stand-ins made from other games by better_models.py (the "override" folders).
--all also makes DoW4Factions-<version>-all.zip with every pack: one file to test them together, not for a release (GitHub
takes less than 2 GiB a file).
--tables leaves the art out: dist/tables/, to test what the plugin does without models.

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
STORED = (".png", ".ogg", ".tyrm", ".paint")  # packed already
ART = {"models": (".tyrm", ".paint"), "cards": (".png",), "audio": (".ogg", ".json"), "hud": (".png",)}
GITHUB = 2 ** 31  # a release file has to be smaller


def pack_files(repo, tables):
    """-> pack id, zip name part, {name in the zip: file}"""
    pack = json.loads(re.sub(r"^\s*//.*$", "", open(os.path.join(repo, "pack", "pack.json")).read(), flags=re.M))
    name = "DoW4" + "".join(w.capitalize() for w in os.path.basename(repo).split("-")[1:])
    inside = f"{TOP}packs/{pack['id']}/"
    files = {inside + "README.md": os.path.join(repo, "README.md")}
    credits = os.path.join(repo, "CREDITS.md")
    if os.path.exists(credits):  # a pack with third-party sculpts names their makers in the download itself
        files[inside + "CREDITS.md"] = credits
    for p in glob.glob(os.path.join(repo, "pack", "*.json")):
        if os.path.basename(p) not in ("sources.json", "paint.json"):  # only the art tools read them
            files[inside + os.path.basename(p)] = p
    for p in glob.glob(os.path.join(repo, "pack", "icons", "*.png")):  # our own drawings, in the repository like the tables
        files[inside + "icons/" + os.path.basename(p)] = p
    if tables:
        return name, files
    for kind, ends in ART.items():
        base = os.path.join(repo, "out", *(("hud", pack["id"]) if kind == "hud" else (kind,)))
        if not os.path.isdir(base):
            if kind == "hud":  # only some packs have their own
                continue
            sys.exit(f"{name}: no out/{kind}, build the art first")
        for folder, dirs, names in os.walk(base):
            dirs[:] = [d for d in dirs if d != "override"]
            for n in names:
                p = os.path.join(folder, n)
                if not n.endswith(ends):
                    sys.exit(f"{name}: {p} is not a kind of file that belongs in out/{kind}")
                files[inside + kind + "/" + os.path.relpath(p, base).replace(os.sep, "/")] = p
    return name, files


def write(out, files):
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(files):
            z.write(files[n], n, zipfile.ZIP_STORED if n.endswith(STORED) else zipfile.ZIP_DEFLATED)
    size = os.path.getsize(out)
    print(f"{out}: {size / 1e6:.1f} MB, {len(files)} files" + (", TOO LARGE for a GitHub release" if size >= GITHUB else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="*")
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--out", help="folder for the zips instead of dist/")
    ap.add_argument("--dll", default=os.path.join(ROOT, "build", "DoW4Factions", "DoW4Factions.dll"))
    a = ap.parse_args()
    version = re.search(r"<Version>(.*?)</Version>", open(os.path.join(ROOT, "plugin", "DoW4Factions.csproj")).read()).group(1)
    if f'Version = "{version}"' not in open(os.path.join(ROOT, "plugin", "Plugin.cs")).read():
        sys.exit("DoW4Factions.csproj and Plugin.Version in Plugin.cs name different versions: bump both")
    repos = a.repos or sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "..", "dow4-*", "pack", "pack.json"))
                              if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(p)), ".git")))  # not a git worktree
    shared = {TOP + "DoW4Factions.dll": a.dll,
              TOP + "NVorbis.dll": os.path.join(ROOT, "build", "DoW4Factions", "NVorbis.dll"),
              TOP + "NVorbis-LICENSE.txt": os.path.join(ROOT, "docs", "licenses", "NVorbis-LICENSE.txt"),
              TOP + "LICENSE": os.path.join(ROOT, "LICENSE"), TOP + "CREDITS.md": os.path.join(ROOT, "CREDITS.md")}
    dist = os.path.abspath(a.out) if a.out else os.path.join(ROOT, "dist", *(["tables"] if a.tables else []))
    every = dict(shared, **{TOP + "README.md": os.path.join(ROOT, "README.md")})
    for repo in repos:
        name, files = pack_files(os.path.realpath(repo), a.tables)
        write(os.path.join(dist, f"{name}-{version}.zip"), dict(shared, **files))
        every.update(files)
    if a.all:
        write(os.path.join(dist, f"DoW4Factions-{version}-all.zip"), every)
    if not a.repos:
        write(os.path.join(dist, f"DoW4Factions-{version}.zip"), dict(shared, **{TOP + "README.md": os.path.join(ROOT, "README.md")}))
    print("DLL sha256", hashlib.sha256(open(a.dll, "rb").read()).hexdigest()[:16])


if __name__ == "__main__":
    main()
