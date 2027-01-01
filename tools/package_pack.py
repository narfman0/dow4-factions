#!/usr/bin/env python3
"""The release zips: dist/DoW4<Name>-<version>.zip per faction and dist/DoW4Factions-<version>.zip, the plugin alone.

    package_pack.py [--tables] [--all] [--split] [--out DIR] [--dll FILE] [pack repo ...]

Default repos: every sibling pack; the plugin alone (to update it without the art) is packed then too. A faction's zip unpacks into the game folder (next
to DawnOfWar4.exe) and holds BepInEx/plugins/DoW4Factions/: the shared plugin and its packs, with their models, unit
pictures, icons, voices and HUD pictures (owner's decision, 2026-12-27; where they come from: CREDITS.md). Several can be
unpacked over each other: the plugin in them is the same file and each pack has its own folder.

Never packed: stand-ins made from other games by better_models.py (the "override" folders). The Tyranids are the exception: their art is the
Retribution conversion in out/override and nothing else (tools/retribution.py art() checks it); an incomplete one or a withdrawn file stops the packing.
A sculpt without "ship" in tools/dow2.json is left out, with everything that is said about it; its unit is then sold nowhere.
--all also makes DoW4Factions-<version>-all.zip with every pack: one file to test them together, not for a release (GitHub
takes less than 2 GiB a file).
--tables leaves the art out: dist/tables/, to test what the plugin does without models.

--split makes the Nexus set: the faction zips hold their pack folder only, without the plugin, which players get from its own page; the plugin
alone is packed as ever. A short README takes the place of the repository's (that one tells how to install the GitHub zip).
Every pack folder carries needs-plugin.txt, the plugin version it was packed with (plugin/NeedsPlugin.cs warns when the plugin is older).

First tools/text_check.py runs over every pack: a text that still names the donor's things stops the packing (needs the text dump of a dow4-mods
checkout beside this one; without it that is said and not checked).

Nothing is rebuilt: the DLL is the one in build/ (or --dll), so what was tested is what is packed.
"""
import argparse
import glob
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import zipfile

import retribution
import text_check

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "BepInEx/plugins/DoW4Factions/"
STORED = (".png", ".ogg", ".tyrm", ".paint")  # packed already
ART = {"models": (".tyrm", ".paint"), "cards": (".png",), "audio": (".ogg", ".json"), "hud": (".png",)}
VERSION = re.search(r"<Version>(.*?)</Version>", Path(ROOT, "plugin", "DoW4Factions.csproj").read_text(encoding="utf-8")).group(1)
GITHUB = 2 ** 31  # a release file has to be smaller


def pack_files(repo, tables):
    """-> pack id, zip name part, {name in the zip: file}"""
    pack = json.loads(re.sub(r"^\s*//.*$", "", Path(repo, "pack", "pack.json").read_text(encoding="utf-8"), flags=re.M))
    name = "DoW4Tyranids" if pack["id"] in retribution.PACKS else "DoW4" + "".join(w.capitalize() for w in os.path.basename(repo).split("-")[1:])
    inside = f"{TOP}packs/{pack['id']}/"
    files = {inside + "README.md": os.path.join(repo, "README.md"), inside + "needs-plugin.txt": VERSION.encode()}
    credits = os.path.join(repo, "CREDITS.md")
    files[inside + "CREDITS.md"] = credits if os.path.isfile(credits) else os.path.join(ROOT, "docs", "pack-credits.md")
    for p in glob.glob(os.path.join(repo, "pack", "*.json")):
        if os.path.basename(p) not in ("sources.json", "paint.json"):  # only the art tools read them
            files[inside + os.path.basename(p)] = p
    for p in glob.glob(os.path.join(repo, "pack", "icons", "*.png")):  # our own drawings, in the repository like the tables
        files[inside + "icons/" + os.path.basename(p)] = p
    if pack["id"] in retribution.PACKS:
        files.update({inside + n: b for n, b in retribution.texts(repo).items()})
    if tables:
        return name, files
    if pack["id"] in retribution.PACKS:  # never from out/models and the like: an old checkout still has the withdrawn art there
        try:
            files.update({inside + n: p for n, p in retribution.art(repo).items()})
        except (OSError, ValueError) as e:
            sys.exit(f"{name}: {e}")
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


SPLIT_README = """# {name} for Dawn of War IV

A faction pack for the DoW4 Factions plugin. This download holds the faction only: without the plugin (version {version} or newer) nothing shows up in the game.

1. Install the DoW4 BepInEx Pack and start the game once.
2. Install DoW4 Factions, version {version} or newer.
3. Unpack this zip into the game folder, next to DawnOfWar4.exe. It adds BepInEx/plugins/DoW4Factions/packs/{id}/.
4. Pick {name} in the skirmish lobby's faction list.

To uninstall, delete BepInEx/plugins/DoW4Factions/packs/{id}/.

Who made the art and voices: CREDITS.md. Source: https://github.com/narfman0/{repo}
"""


def check_texts(repos, dump):
    """stops when a pack still shows its donor's words"""
    if not dump:
        print("texts NOT checked for the donor's words: no dow4-mods/dumps/build-*/texts.tsv beside this checkout")
        return
    texts, bad = text_check.read_texts(dump), []
    for repo in repos:
        p = text_check.Pack(os.path.realpath(repo))
        bad += [f"  {p.id} {kind} {key} | {text[:120]!r}" for kind, key, text, _ in text_check.check(p, texts)]
        bad += [f"  {p.id} resource {p.res} is called {word} in borrowed texts" for word in p.split]
    if bad:
        sys.exit("\n".join([f"{len(bad)} texts still have the donor's words (tools/text_check.py --list):"] + bad))
    print(f"texts of {len(repos)} packs: none with the donor's words")


def split_files(repo, files):
    """a pack's files for a zip without the plugin: its own README text and always a CREDITS.md"""
    inside = next(n for n in files if n.endswith("/pack.json"))[:-len("pack.json")]
    pack = json.loads(re.sub(r"^\s*//.*$", "", Path(files[inside + "pack.json"]).read_text(encoding="utf-8"), flags=re.M))
    if pack["id"] in retribution.PACKS:
        return files  # the repository's README says what to delete before an upgrade
    files[inside + "README.md"] = SPLIT_README.format(name=pack["name"], id=pack["id"], repo=os.path.basename(repo), version=VERSION).encode()
    return files


def write(out, files):
    """files: {name in the zip: path of a file, or its content as bytes}"""
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in sorted(files):
            how = zipfile.ZIP_STORED if n.endswith(STORED) else zipfile.ZIP_DEFLATED
            if isinstance(files[n], bytes):
                z.writestr(n, files[n], how)
            else:
                z.write(files[n], n, how)
    size = os.path.getsize(out)
    print(f"{out}: {size / 1e6:.1f} MB, {len(files)} files" + (", TOO LARGE for a GitHub release" if size >= GITHUB else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repos", nargs="*")
    ap.add_argument("--tables", action="store_true")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--split", action="store_true")
    ap.add_argument("--out", help="folder for the zips instead of dist/")
    ap.add_argument("--dll", default=os.path.join(ROOT, "build", "DoW4Factions", "DoW4Factions.dll"))
    a = ap.parse_args()
    version = VERSION
    if f'Version = "{version}"' not in Path(ROOT, "plugin", "Plugin.cs").read_text(encoding="utf-8"):
        sys.exit("DoW4Factions.csproj and Plugin.Version in Plugin.cs name different versions: bump both")
    repos = a.repos or sorted(os.path.dirname(os.path.dirname(p)) for p in glob.glob(os.path.join(ROOT, "..", "dow4-*", "pack", "pack.json"))
                              if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(p)), ".git")))  # not a git worktree
    check_texts(repos, text_check.default_texts())
    shared = {TOP + "DoW4Factions.dll": a.dll,
              TOP + "NVorbis.dll": os.path.join(ROOT, "build", "DoW4Factions", "NVorbis.dll"),
              TOP + "NVorbis-LICENSE.txt": os.path.join(ROOT, "docs", "licenses", "NVorbis-LICENSE.txt"),
              TOP + "LICENSE": os.path.join(ROOT, "LICENSE"), TOP + "CREDITS.md": os.path.join(ROOT, "CREDITS.md")}
    dist = os.path.abspath(a.out) if a.out else os.path.join(ROOT, "dist", *(["tables"] if a.tables else ["nexus"] if a.split else []))
    every = dict(shared, **{TOP + "README.md": os.path.join(ROOT, "README.md")})
    for repo in repos:
        name, files = pack_files(os.path.realpath(repo), a.tables)
        write(os.path.join(dist, f"{name}-{version}.zip"), split_files(repo, dict(files)) if a.split else dict(shared, **files))
        every.update(files)
    if a.all:
        write(os.path.join(dist, f"DoW4Factions-{version}-all.zip"), every)
    if not a.repos:
        write(os.path.join(dist, f"DoW4Factions-{version}.zip"), dict(shared, **{TOP + "README.md": os.path.join(ROOT, "README.md")}))
    print("DLL sha256", hashlib.sha256(Path(a.dll).read_bytes()).hexdigest()[:16])


if __name__ == "__main__":
    main()