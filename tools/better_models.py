#!/usr/bin/env python3
"""Better models for a faction pack, made from games you own on Steam. Each faction repository has a better_models.py
that runs this for its own pack; the pack's own models stay the default and nothing is downloaded but Python packages.

    better_models.py <pack repo>             find the games through Steam, convert, put the models into DoW4
    better_models.py <pack repo> --remove    take them out again: the pack's own models are back
    better_models.py <pack repo> --check     say what was found and what would be made, change nothing

    --yes               do not ask (you confirm that you own the game and DLC named, and have read its licence)
    --build-only        convert into <pack repo>/out/override/models, leave DoW4 alone
    --force             replace override files in DoW4 that this script did not put there
    --maxtex N          largest colour picture side (default 2048; 1024 needs about a quarter of the graphics memory)
    --steam DIR, --battlesector DIR, --sm2 DIR, --sm2-tools DIR, --dow4 DIR    where to look, when Steam is not found
    --no-sm2            leave Space Marine 2 out
    --no-venv           use this Python as it is (needs UnityPy, numpy and Pillow)

Sources: Warhammer 40,000: Battlesector (tools/battlesector.json says which unit stands in for which model) and
Warhammer 40,000: Space Marine 2 (tools/sm2.json; needs its free Mod Tools and the .NET 8 SDK as well). One of them is
enough; a model both can make comes from Space Marine 2.
Steam does not record on disk which DLC you own, and that game installs every faction's files, so the script asks.
Neither licence allows copying or reusing the game's content: running this is your
decision, and what it makes must not be passed on. The script never starts a game.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
BATTLESECTOR, DOW4, SM2, SM2_TOOLS = "1295500", "2272360", "2183900", "3856330"
NEEDS = {"texture2ddecoder": "texture2ddecoder", "UnityPy": "UnityPy==1.25.4", "numpy": "numpy", "PIL": "Pillow"}
MANIFEST = "_better_models.json"  # beside the overrides: the files this script put there, with their checksums


def read_json(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(re.sub(r"^\s*//.*$", "", f.read(), flags=re.M))


# ------------------------------------------------------------------------------------------------ Steam
def parse_vdf(text):
    """Valve's text format -> nested dicts (keys in lower case)"""
    root = {}
    stack, key = [root], None
    for m in re.finditer(r'"((?:[^"\\]|\\.)*)"|([{}])', text):
        if m.group(2) == "{":
            new = {}
            stack[-1][key] = new
            stack.append(new)
            key = None
        elif m.group(2) == "}":
            if len(stack) > 1:
                stack.pop()
            key = None
        else:
            s = re.sub(r"\\(.)", r"\1", m.group(1))
            if key is None:
                key = s.lower()
            else:
                stack[-1][key], key = s, None
    return root


def read_vdf(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return parse_vdf(f.read())
    except OSError:
        return {}


def steam_roots(given=None):
    if given:
        return [os.path.expanduser(given)]
    out = []
    if os.name == "nt":
        import winreg
        for hive, key, name in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam", "SteamPath"),
                                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam", "InstallPath")):
            try:
                with winreg.OpenKey(hive, key) as k:
                    out.append(winreg.QueryValueEx(k, name)[0])
            except OSError:
                pass
        out.append(r"C:\Program Files (x86)\Steam")
    else:
        out = [os.path.expanduser(p) for p in ("~/.local/share/Steam", "~/.steam/steam", "~/.steam/root",
                                               "~/.var/app/com.valvesoftware.Steam/.local/share/Steam")]
    seen = []
    for p in out:
        r = os.path.realpath(p)
        if os.path.isdir(os.path.join(r, "steamapps")) and r not in seen:
            seen.append(r)
    return seen


def libraries(roots):
    out = []
    for root in roots:
        folders = read_vdf(os.path.join(root, "steamapps", "libraryfolders.vdf")).get("libraryfolders", {})
        for p in [root] + [v["path"] for v in folders.values() if isinstance(v, dict) and v.get("path")]:
            r = os.path.realpath(p)
            if os.path.isdir(os.path.join(r, "steamapps")) and r not in out:
                out.append(r)
    return out


def find_app(libs, appid):
    """-> (folder or None, state): state is "installed", "installing" or "missing" """
    state = "missing"
    for lib in libs:
        app = read_vdf(os.path.join(lib, "steamapps", f"appmanifest_{appid}.acf")).get("appstate")
        if not app:
            continue
        folder = os.path.join(lib, "steamapps", "common", app.get("installdir", ""))
        flags = app.get("stateflags", "0")
        if flags.isdigit() and int(flags) & 4 and os.path.isdir(folder):
            return folder, "installed"
        state = "installing"
    return None, state


def open_url(url):
    if os.name == "nt":
        os.startfile(url)
        return True
    for cmd in (["xdg-open", url], ["steam", url]):
        if shutil.which(cmd[0]):
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return True
    return False


# ------------------------------------------------------------------------------------------------ DoW4
def plugin_folders(game, pack, table):
    """Where the overrides of this pack go: every installed plugin that reads them."""
    out = []
    for sub in ("", "DawnOfWar4", os.path.join("DawnOfWar4", "DawnOfWar4")):
        plugins = os.path.join(game, sub, "BepInEx", "plugins")
        if not os.path.isdir(plugins):
            continue
        for d in [os.path.join(plugins, "DoW4Factions", "packs", pack)] + \
                 [os.path.join(plugins, n) for n in table.get("standalone", [])]:
            if os.path.isdir(d):
                out.append(os.path.join(d, "models", "override"))
    return out


def checksum(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def read_manifest(folder):
    try:
        return read_json(os.path.join(folder, MANIFEST))["files"]
    except (OSError, ValueError, KeyError):
        return {}


def remove(folder):
    """Delete what this script put there and nobody changed since. -> (removed, kept)"""
    gone, kept = 0, []
    for name, was in read_manifest(folder).items():
        path = os.path.join(folder, os.path.basename(name))
        if not os.path.exists(path):
            continue
        if checksum(path) == was:
            os.remove(path)
            gone += 1
        else:
            kept.append(name)
    if os.path.exists(os.path.join(folder, MANIFEST)):
        os.remove(os.path.join(folder, MANIFEST))
    return gone, kept


def install(src, folder, models, force=False):
    """Copy the overrides of `models`; the player's own overrides stay unless force. -> (copied, left alone)"""
    os.makedirs(folder, exist_ok=True)
    files, left, done = read_manifest(folder), [], 0
    for m in models:
        names = [m + ".tyrm", m + ".json"]
        own = [n for n in names if os.path.exists(os.path.join(folder, n))
               and files.get(n) != checksum(os.path.join(folder, n))]
        if own and not force:
            left.append(m)
            continue
        for n in names:
            at = os.path.join(folder, n)
            if os.path.exists(os.path.join(src, n)):
                shutil.copyfile(os.path.join(src, n), at + ".part")
                os.replace(at + ".part", at)
                files[n] = checksum(at)
            else:
                if os.path.exists(at):
                    os.remove(at)
                files.pop(n, None)
        done += 1
        with open(os.path.join(folder, MANIFEST), "w", encoding="utf-8") as f:
            json.dump({"_comment": "Files better_models.py put here; --remove deletes exactly these.", "files": files}, f, indent=1)
    return done, left


# ------------------------------------------------------------------------------------------------ Python packages
def python_with_packages(no_venv):
    if all(importlib.util.find_spec(m) for m in NEEDS):
        return sys.executable
    if no_venv:
        sys.exit("this Python lacks: " + ", ".join(p for m, p in NEEDS.items() if not importlib.util.find_spec(m)))
    base = os.environ.get("LOCALAPPDATA") if os.name == "nt" else os.environ.get("XDG_CACHE_HOME")
    env = os.path.join(base or os.path.expanduser("~/.cache"), "dow4-factions", "venv")
    py = os.path.join(env, "Scripts", "python.exe") if os.name == "nt" else os.path.join(env, "bin", "python")
    test = [py, "-c", "import " + ", ".join(NEEDS)]
    if not os.path.exists(py) or subprocess.run(test, capture_output=True).returncode:
        print(f"Setting up the Python packages the converter needs, in {env} ...", flush=True)
        if subprocess.run([sys.executable, "-m", "venv", env]).returncode or \
           subprocess.run([py, "-m", "pip", "install", "--quiet", "--disable-pip-version-check"] + list(NEEDS.values())).returncode or \
           subprocess.run(test).returncode:
            sys.exit("could not set the packages up; install them yourself (pip install UnityPy numpy Pillow texture2ddecoder) and use --no-venv")
    return py


# ------------------------------------------------------------------------------------------------ main
def ask(question, a):
    if a.yes:
        return True
    if not sys.stdin.isatty():
        sys.exit("no one to ask here: run it in a terminal, or add --yes")
    return input(question + " [y/N] ").strip().lower() in ("y", "yes")


def get_battlesector(a, libs):
    if a.battlesector:
        return os.path.expanduser(a.battlesector)
    folder, state = find_app(libs, BATTLESECTOR)
    if folder or a.check:
        return folder
    if state == "missing":
        print("Warhammer 40,000: Battlesector is not installed in Steam on this computer.")
        # never part of --yes: a 27 GB download is asked for by itself
        if not sys.stdin.isatty() or input("If you own it, open Steam's install window now (about 27 GB)? [y/N] ").strip().lower() not in ("y", "yes"):
            return None
        if not open_url(f"steam://install/{BATTLESECTOR}"):
            print("Could not open Steam; install the game there and run this again.")
            return None
    print("Waiting for Steam to finish installing it (Ctrl+C stops waiting; run this again later) ...", flush=True)
    try:
        while True:
            time.sleep(10)
            folder, state = find_app(libraries(steam_roots(a.steam)), BATTLESECTOR)
            if folder:
                return folder
    except KeyboardInterrupt:
        print()
        return None


def get_sm2(a, libs, table):
    """-> (game folder, Mod Tools folder), or None and why not. Never offers the 100 GB download."""
    if not table or a.no_sm2:
        return None, None
    game = os.path.expanduser(a.sm2) if a.sm2 else find_app(libs, SM2)[0]
    tools = os.path.expanduser(a.sm2_tools) if a.sm2_tools else find_app(libs, SM2_TOOLS)[0]
    if not game:
        return None, "not installed"
    if not tools:
        return None, f"its Mod Tools are missing (free with the game: steam://install/{SM2_TOOLS})"
    dotnet = shutil.which("dotnet") or os.path.expanduser("~/.dotnet/dotnet")
    try:
        sdks = subprocess.run([dotnet, "--list-sdks"], capture_output=True, text=True).stdout
    except OSError:
        sdks = ""
    if not any(int(m) >= 8 for m in re.findall(r"^(\d+)\.", sdks, re.M)):
        return None, "the .NET 8 SDK is missing (https://dotnet.microsoft.com/download/dotnet/8.0)"
    return (game, tools), None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    for k in ("remove", "check", "yes", "build-only", "force", "no-venv", "no-sm2"):
        ap.add_argument("--" + k, action="store_true")
    ap.add_argument("--maxtex", type=int, default=2048)
    for k in ("steam", "battlesector", "sm2", "sm2-tools", "dow4"):
        ap.add_argument("--" + k)
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read_json(os.path.join(repo, "pack", "pack.json"))
    pid, name = pack["id"], pack.get("name", pack["id"])
    table = read_json(os.path.join(HERE, "battlesector.json")).get(pid)
    marine = read_json(os.path.join(HERE, "sm2.json")).get(pid)
    if not isinstance(table, dict) and not isinstance(marine, dict):
        print(f"{name}: no better models known yet. The pack's own models stay.")
        return 0

    libs = libraries(steam_roots(a.steam))
    if not libs and not (a.dow4 or a.battlesector or a.sm2):
        sys.exit("Steam was not found; give its folder with --steam")
    dow4 = os.path.expanduser(a.dow4) if a.dow4 else find_app(libs, DOW4)[0]
    targets = plugin_folders(dow4, pid, table or marine) if dow4 else []

    if a.remove:
        if not targets:
            print(f"{name}: not installed in Dawn of War IV, nothing to remove.")
        for t in targets:
            gone, kept = remove(t)
            print(f"{t}: {gone} files removed" + (f"; changed since and kept: {', '.join(kept)}" if kept else ""))
        return 0

    second, why = get_sm2(a, libs, marine)
    dlc = table.get("dlc") if table else None
    what = "Warhammer 40,000: Battlesector" + (f" and its DLC \"{dlc['name']}\"" if dlc else "")
    game = None
    if table and not (second and set(table["models"]) <= set(marine["models"])):
        # with Space Marine 2 at hand Battlesector is a bonus: use it when it is there, do not push its download
        game = find_app(libs, BATTLESECTOR)[0] if second and not a.battlesector else get_battlesector(a, libs)
    if marine:
        print(f"{name}: {len(marine['models'])} better models are possible from Warhammer 40,000: Space Marine 2.")
        print(f"  Space Marine 2:  {second[0] if second else why or 'left out'}")
    if table:
        print(f"{name}: {len(table['models'])} better models are possible from {what}.")
        print(f"  Battlesector:    {game or 'not installed'}")
    print(f"  Dawn of War IV:  {dow4 or 'not found'}")
    for t in targets:
        print(f"  goes to:         {t}")
    if dow4 and not targets:
        print(f"  the {name} pack is not installed there yet (BepInEx/plugins/DoW4Factions/packs/{pid})")
    if a.check:
        if marine:
            print("  Space Marine 2 models: " + ", ".join(marine["models"]))
        if table:
            print("  Battlesector models:   " + ", ".join(table["models"]))
        return 0
    if not game and not second:
        print("The pack's own models stay; nothing was changed.")
        return 0
    if not a.build_only and not targets:
        sys.exit("Install the plugin and the pack first, or use --build-only to only convert the models.")
    print("\nThe models are made from your own copy, for this computer only: do not pass them on. The games' licences\n"
          "do not allow copying or reusing their content (Battlesector: End Users Agreement.pdf, section 3.4).")
    if second and not ask("Do you own Warhammer 40,000: Space Marine 2, and do you want to use it?", a):
        second = None
    if game and dlc:
        print(f"Battlesector installs the files of every DLC, bought or not. Go on only if you own \"{dlc['name']}\"\n"
              f"(https://store.steampowered.com/app/{dlc['app']}).")
    if game and not ask(f"Do you own {what}, and do you want to use it?", a):
        game = None
    if not game and not second:
        print("Nothing was changed.")
        return 0

    py = python_with_packages(a.no_venv)
    out = os.path.join(repo, "out", "override", "models")
    jobs = []
    if second:
        jobs.append(("pack_sm2.py", second[0], list(marine["models"])))
    if game:
        rest = [m for m in table["models"] if not second or m not in marine["models"]]
        jobs.append(("pack_battlesector.py", game, rest))
    env = dict(os.environ, SM2_TOOLS=second[1]) if second else None
    made = []
    for script, folder, models in jobs:
        if not models:
            continue
        r = subprocess.run([py, os.path.join(HERE, script), repo, folder] + models + ["--maxtex", str(a.maxtex), "--drop-glb"], env=env)
        if r.returncode:
            sys.exit("Not every model could be made (see above); Dawn of War IV was not changed.")
        made += [m for m in models if os.path.exists(os.path.join(out, m + ".tyrm"))]
    if a.build_only:
        print(f"{len(made)} models are in {out}")
        return 0
    for t in targets:
        done, left = install(out, t, made, a.force)
        print(f"{done} models installed in {t}")
        if left:
            print(f"  left alone, you have your own there (--force replaces them): {', '.join(left)}")
    print("Start the game again to see them. --remove brings the pack's own models back.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
