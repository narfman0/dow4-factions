#!/usr/bin/env python3
"""Better models (and voices) for a faction pack, made from games you own on Steam. Each faction repository has a better_models.py
that runs this for its own pack; the pack's own models stay the default and nothing is downloaded but Python packages.

    better_models.py <pack repo>             find the games through Steam, convert, put the models into DoW4
    better_models.py <pack repo> --remove    take them out again: the pack's own models are back
    better_models.py <pack repo> --check     say what was found and what would be made, change nothing

    --yes               do not ask (you confirm that you own the game and DLC named, and have read its licence)
    --build-only        convert into <pack repo>/out/override/models, leave DoW4 alone
    --force             replace override files in DoW4 that this script did not put there
    --maxtex N          largest colour picture side (default 2048; 1024 needs about a quarter of the graphics memory)
    --without KEY       leave a game out: sm2, battlesector, dow3 or dow2 (may be given more than once)
    --first KEY         prefer this game where several can make a model
    --no-voices         models only (Dawn of War II: Retribution brings voices too, for the packs in tools/dow2_voices.json)
    --steam DIR, --battlesector DIR, --dow3 DIR, --dow2 DIR, --sm2 DIR, --sm2-tools DIR, --dow4 DIR    where to look, when
                        Steam is not found by itself
    --no-venv           use this Python as it is (needs the packages in NEEDS)

Sources, each with a table that says which unit stands in for which model: Space Marine 2 (tools/sm2.json; needs its free
Mod Tools and the .NET 8 SDK too), Warhammer 40,000: Battlesector (tools/battlesector.json), Dawn of War III
(tools/dow3.json) and Dawn of War II: Retribution (tools/dow2.json, with voices: tools/dow2_voices.json). One is enough; a model that several can make comes from the first of them in this order.
Steam does not record on disk which DLC you own, and Battlesector installs every faction's files, so the script asks. No
licence of these games (Space Marine 2: its EULA in Steam; Battlesector: End Users Agreement.pdf, section 3.4; Dawn of War
III: https://store.steampowered.com/eula/285190_eula_1, 6(e); Dawn of War II: https://store.steampowered.com/eula/15620_eula_0,
Modding Terms 2 and 3(c)) allows copying or reusing the content: running this is your
decision, and what it makes must not be passed on. The script never starts a game.
"""
import argparse
import glob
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
BATTLESECTOR, DOW2, DOW3, DOW4 = "1295500", "56400", "285190", "2272360"
SM2, SM2_TOOLS = "2183900", "3856330"
SOURCES = [  # in this order: a model comes from the first game that is there and has it
    {"key": "sm2", "app": SM2, "name": "Warhammer 40,000: Space Marine 2", "size": "100 GB", "licence": "its EULA in Steam"},
    {"key": "battlesector", "app": BATTLESECTOR, "name": "Warhammer 40,000: Battlesector", "size": "27 GB",
     "licence": "End Users Agreement.pdf in its folder, section 3.4"},
    {"key": "dow3", "app": DOW3, "name": "Warhammer 40,000: Dawn of War III", "size": "31 GB",
     "licence": "https://store.steampowered.com/eula/285190_eula_1, 6(e)"},
    {"key": "dow2", "app": DOW2, "name": "Warhammer 40,000: Dawn of War II: Retribution", "size": "6 GB",
     "licence": "https://store.steampowered.com/eula/15620_eula_0, Modding Terms 2 and 3(c)"},
]
NEEDS = {"texture2ddecoder": "texture2ddecoder", "UnityPy": "UnityPy==1.25.4", "numpy": "numpy", "PIL": "Pillow>=11.2"}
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
def needs(folder):
    """needs-plugin.txt of an installed pack as numbers, () without one"""
    try:
        with open(os.path.join(folder, "needs-plugin.txt")) as f:
            return tuple(int(n) for n in f.read().strip().split("."))
    except (OSError, ValueError):
        return ()


def plugin_folders(game, pack, every=False):
    """Where the overrides of this pack go: into the installed pack, a faction zip's folder (DoW4Eldar/packs/eld) or DoW4Factions/packs/eld.
    There twice: the one with the higher needs-plugin.txt, which the plugin uses (plugin/PackFolders.cs). every: all there are, to take overrides out:
    the plugin also uses those in DoW4Factions/packs/eld when the pack lies elsewhere and has none."""
    out = []
    for sub in ("", "DawnOfWar4", os.path.join("DawnOfWar4", "DawnOfWar4")):
        plugins = os.path.join(game, sub, "BepInEx", "plugins")
        if not os.path.isdir(plugins):
            continue
        there = [d for d in sorted(glob.glob(os.path.join(glob.escape(plugins), "*", "packs", pack))) if every or os.path.isfile(os.path.join(d, "pack.json"))]
        best = max(map(needs, there), default=None)
        out += [os.path.join(d, "models", "override") for d in there if every or needs(d) == best]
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


def voices_folder(models):
    """.../packs/<id>/models/override -> .../packs/<id>/audio/override"""
    return os.path.join(os.path.dirname(os.path.dirname(models)), "audio", "override")


def install_voices(src, folder, force=False):
    """The whole folder is this script's or the player's own (no manifest in it): his stays unless force. -> done?"""
    if os.path.isdir(folder) and os.listdir(folder) and not os.path.exists(os.path.join(folder, MANIFEST)) and not force:
        return False
    shutil.rmtree(folder + ".part", ignore_errors=True)
    shutil.copytree(src, folder + ".part")
    with open(os.path.join(folder + ".part", MANIFEST), "w", encoding="utf-8") as f:
        json.dump({"_comment": "better_models.py made this folder; --remove deletes it."}, f)
    shutil.rmtree(folder, ignore_errors=True)
    os.replace(folder + ".part", folder)
    return True


def remove_voices(folder):
    if not os.path.exists(os.path.join(folder, MANIFEST)):
        return False
    shutil.rmtree(folder)
    return True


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
            sys.exit("could not set the packages up; install them yourself (pip install UnityPy numpy Pillow) and use --no-venv")
    return py


# ------------------------------------------------------------------------------------------------ main
def ask(question, a):
    if a.yes:
        return True
    if not sys.stdin.isatty():
        sys.exit("no one to ask here: run it in a terminal, or add --yes")
    return input(question + " [y/N] ").strip().lower() in ("y", "yes")


def get_game(a, libs, source):
    if getattr(a, source["key"]):
        return os.path.expanduser(getattr(a, source["key"]))
    folder, state = find_app(libs, source["app"])
    if folder or a.check:
        return folder
    if state == "missing":
        print(f"{source['name']} is not installed in Steam on this computer.")
        # never part of --yes: a download of this size is asked for by itself
        if not sys.stdin.isatty() or input(f"If you own it, open Steam's install window now (about {source['size']})? [y/N] ").strip().lower() not in ("y", "yes"):
            return None
        if not open_url(f"steam://install/{source['app']}"):
            print("Could not open Steam; install the game there and run this again.")
            return None
    print("Waiting for Steam to finish installing it (Ctrl+C stops waiting; run this again later) ...", flush=True)
    try:
        while True:
            time.sleep(10)
            folder, state = find_app(libraries(steam_roots(a.steam)), source["app"])
            if folder:
                return folder
    except KeyboardInterrupt:
        print()
        return None


def missing_for_sm2(a, libs):
    """Space Marine 2 needs more than the game. -> (its Mod Tools folder, None) or (None, what is missing)"""
    tools = os.path.expanduser(a.sm2_tools) if a.sm2_tools else find_app(libs, SM2_TOOLS)[0]
    if not tools:
        return None, f"its Mod Tools are missing (free with the game: steam://install/{SM2_TOOLS})"
    try:
        sdks = subprocess.run([shutil.which("dotnet") or os.path.expanduser("~/.dotnet/dotnet"), "--list-sdks"],
                              capture_output=True, text=True).stdout
    except OSError:
        sdks = ""
    if not any(int(m) >= 8 for m in re.findall(r"^(\d+)\.", sdks, re.M)):
        return None, "the .NET 8 SDK is missing (https://dotnet.microsoft.com/download/dotnet/8.0)"
    return tools, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    for k in ("remove", "check", "yes", "build-only", "force", "no-venv", "no-voices"):
        ap.add_argument("--" + k, action="store_true")
    ap.add_argument("--maxtex", type=int, default=2048)
    ap.add_argument("--without", action="append", default=[], choices=[s["key"] for s in SOURCES])
    ap.add_argument("--first", choices=[s["key"] for s in SOURCES])
    for k in ("steam", "battlesector", "dow3", "dow2", "sm2", "sm2-tools", "dow4"):
        ap.add_argument("--" + k)
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    pack = read_json(os.path.join(repo, "pack", "pack.json"))
    pid, name = pack["id"], pack.get("name", pack["id"])
    local = pack.get("localArt") == "retribution"
    if local and (a.no_voices or 'dow2' in a.without or a.first not in (None, 'dow2')):
        sys.exit('This pack needs the complete Retribution conversion, including voices.')
    found = []
    for source in sorted(SOURCES, key=lambda s: s["key"] != a.first):
        if local and source['key'] != 'dow2':
            continue
        table = read_json(os.path.join(HERE, source["key"] + ".json")).get(pid)
        if isinstance(table, dict) and source["key"] not in a.without:
            found.append((source, table))
    if not found:
        print(f"{name}: no better models known yet. The pack's own models stay.")
        return 0

    speaks = not a.no_voices and isinstance(read_json(os.path.join(HERE, "dow2_voices.json")).get(pid), dict)

    libs = libraries(steam_roots(a.steam))
    if not libs and not (a.dow4 or any(getattr(a, s["key"]) for s, _ in found)):
        sys.exit("Steam was not found; give its folder with --steam")
    dow4 = os.path.expanduser(a.dow4) if a.dow4 else find_app(libs, DOW4)[0]
    targets = plugin_folders(dow4, pid, every=a.remove and not local) if dow4 else []

    if local:
        import retribution
        from pathlib import Path
        roots = [Path(t).parents[1] for t in targets]
        try:
            if a.remove:
                if not any((r/k).exists() for r in roots for k in retribution.KINDS):
                    print(f'{name}: no art installed in Dawn of War IV, nothing to remove.')
                    return 0
                for root in roots:
                    if ask(f'Archive all art under {root}, including overrides, and disable this pack?', a):
                        retribution.install(root, None, True)
                return 0
            if not a.build_only:  # before minutes of converting, not after
                for root in roots:
                    retribution.ready(root, a.force)
        except (OSError, ValueError) as e:
            if not a.check:
                sys.exit(str(e))
            print(f'  Not ready: {e}')
    if a.remove:
        if not targets:
            print(f"{name}: not installed in Dawn of War IV, nothing to remove.")
        for t in targets:
            gone, kept = remove(t)
            print(f"{t}: {gone} files removed" + (f"; changed since and kept: {', '.join(kept)}" if kept else ""))
            if remove_voices(voices_folder(t)):
                print(f"{voices_folder(t)}: voices removed")
        return 0

    plan, tools, taken = [], None, set()  # plan: source, table, game folder, the models it makes
    for source, table in found:
        given = getattr(a, source["key"])
        game, why = os.path.expanduser(given) if given else find_app(libs, source["app"])[0], "not installed"
        if game and source["key"] == "sm2":
            tools, why = missing_for_sm2(a, libs)
            game = game if tools else None
        if not game and not a.check and source is found[-1][0] and not plan:
            game = get_game(a, libs, source)  # nothing else to work with: offer to install it
        models = [m for m in table["models"] if m not in taken]
        print(f"{name}: {len(table['models'])} better models are possible from {source['name']}: {game or why}")
        if game and models:
            plan.append((source, table, game, models))
            taken.update(models)
    print(f"  Dawn of War IV:  {dow4 or 'not found'}")
    for t in targets:
        print(f"  goes to:         {t}")
    if dow4 and not targets:
        print(f"  the {name} pack is not installed there yet (no BepInEx/plugins/*/packs/{pid})")
    if a.check:
        ready = {s["key"]: models for s, _, _, models in plan}
        for source, table in found:
            print(f"  {'from' if source['key'] in ready else 'possible from'} {source['name']}: "
                  + ", ".join(ready.get(source["key"], table["models"]))
                  + (", and the voices" if speaks and source["key"] == "dow2" else ""))
        return 0
    if not plan:
        if local:
            sys.exit("Install Retribution first or set --dow2 DIR.")
        print("The pack's own models stay; nothing was changed.")
        return 0
    if local and not dow4:
        sys.exit("Dawn of War IV was not found: the resource meter is drawn from its interface pictures. Give its folder with --dow4 DIR.")
    if not a.build_only and not targets:
        sys.exit("Install the plugin and the pack first, or use --build-only to only convert the models.")
    print("\nThe models are made from your own copies, for this computer only: do not pass them on. The licences of these\n"
          "games do not allow copying or reusing their content:")
    for source, *_ in plan:
        print(f"  {source['name']}: {source['licence']}")
    agreed = []
    for source, table, game, models in plan:
        dlc = table.get("dlc")
        if dlc:
            print(f"{source['name']} installs the files of every DLC, bought or not. Go on only if you own \"{dlc['name']}\"\n"
                  f"(https://store.steampowered.com/app/{dlc['app']}).")
        own = source["name"] + (f" and its DLC \"{dlc['name']}\"" if dlc else "")
        if ask(f"Do you own {own}, and do you want {len(models)} models{' and the voices' if speaks and source['key'] == 'dow2' else ''} from it?", a):
            agreed.append((source, game, models))
    if not agreed:
        print("Nothing was changed.")
        return 0

    py = python_with_packages(a.no_venv)
    if local:
        try:
            return retribution.build(Path(repo), agreed[0][1], dow4, py, a.maxtex, [] if a.build_only else roots, a.force)
        except (ValueError, OSError, subprocess.CalledProcessError) as error:
            sys.exit(str(error))
    out = os.path.join(repo, "out", "override", "models")
    env = dict(os.environ, SM2_TOOLS=tools) if tools else None
    made = []
    for source, game, models in agreed:
        r = subprocess.run([py, os.path.join(HERE, f"pack_{source['key']}.py"), repo, game] + models
                           + ["--maxtex", str(a.maxtex), "--drop-glb"], env=env)
        if r.returncode:
            sys.exit("Not every model could be made (see above); Dawn of War IV was not changed.")
        made += [m for m in models if os.path.exists(os.path.join(out, m + ".tyrm"))]
    voices = None
    for source, game, _ in agreed:
        if speaks and source["key"] == "dow2":
            voices = os.path.join(repo, "out", "override", "audio")
            subprocess.run([py, os.path.join(HERE, "pack_dow2_voices.py"), repo, game])
            if not os.path.exists(os.path.join(voices, "index.json")):
                sys.exit("The voices could not be made (see above); Dawn of War IV was not changed.")
    if a.build_only:
        print(f"{len(made)} models are in {out}")
        return 0
    for t in targets:
        done, left = install(out, t, made, a.force)
        print(f"{done} models installed in {t}")
        if left:
            print(f"  left alone, you have your own there (--force replaces them): {', '.join(left)}")
        if voices and install_voices(voices, voices_folder(t), a.force):
            print(f"voices installed in {voices_folder(t)} (they need a plugin newer than 0.5.0)")
        elif voices:
            print("  voices left alone, you have your own in audio/override (--force replaces them)")
    print("Start the game again to see them. --remove brings the pack's own models back.")
    return 0


if __name__ == "__main__":
    sys.exit(main())