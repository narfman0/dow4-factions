#!/usr/bin/env python3
"""The Nexus Mods set: one folder per page with zip, description (BBCode), short text, settings and pictures, and START-HERE.html with copy buttons.

    nexus_pages.py <folder of package_pack.py --split> <out folder> [--notes notes.json] [--changelog changelog.json] [--without tyranids,...]

Unit, building and commander names, colours and pictures come from the pack repositories (README tables, pack.json, schemes.json, docs/); what no table
says stands in PAGES below. notes.json: {page: [lines]} shown in START-HERE.html only (reminders for the uploader), "*" = on top of the page.
changelog.json: {zip name without version: [lines]}, for the page's changelog of this version. --without: factions that get no page.
"""
import argparse
import hashlib
import html
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WS = os.path.dirname(ROOT)
VERSION = re.search(r"<Version>(.*?)</Version>", open(os.path.join(ROOT, "plugin", "DoW4Factions.csproj")).read()).group(1)
BEPINEX = "https://www.nexusmods.com/warhammer40000dawnofwariv/mods/2"
RULES = {"SpaceMarine": "Space Marine", "Ork": "Ork", "AdeptusMechanicus": "Adeptus Mechanicus"}
SUMMARY_MAX = 350

UA = "[b]Ultimate Apocalypse[/b] mod team, with their permission: {} ([url=https://www.moddb.com/mods/ultimate-apocalypse-mod]ModDB[/url])"
RELIC = "[b]Relic Entertainment[/b] (Dawn of War, Dark Crusade and Soulstorm, Soulstorm with Iron Lore): {}"
DAEMONS = "[b]Chaos Daemons mod[/b] team, as carried by Ultimate Apocalypse: {}"
HUDPICS = "Interface pictures: made from Dawn of War IV's own"
LEGION_UA = [UA.format("most models and animations, voices"), DAEMONS.format("daemon models and voices"), RELIC.format("some models and voices")]
CC = "[url=https://creativecommons.org/licenses/by-nc-sa/{0}/]CC BY-NC-SA {0}[/url]"

PAGES = {
    "votann": {
        "intro": "The Leagues of Votann as a faction of their own: slow, tough and expensive, and paid for the ground they hold.",
        "summary": "Adds the Leagues of Votann to skirmish, for you or the AI: five commanders, Hearthkyn, Beserks, Hearthguard, Steeljacks, Sagitaurs and the Hekaton Land Fortress, with own models, buildings, voices and interface colours. Needs the DoW4 Factions plugin.",
        "credits": ["[b]The Exotic Greeble[/b] ([url=https://ko-fi.com/theexoticgreeble]Ko-fi[/url]): the 3D-print sculpts most units are made from; thinned, coloured, rigged and animated for this mod",
                    UA.format("skeletons and most infantry and commander animations"),
                    "The Ironkin Steeljacks and all buildings are this project's own",
                    "Voices: this project's own lines, spoken by [url=https://github.com/QwenLM/Qwen3-TTS]Qwen3-TTS[/url]. No actor was recorded or imitated"],
        "ai": "The voices are synthetic (Qwen3-TTS).",
        "known": ["There is no advisor voice.", "The Iron-master's Field Repair does nothing while he has joined a squad."]},
    "tyranids": {
        "intro": "The swarm as a faction of its own: big, frail broods that live on what they kill.",
        "summary": "Adds the Tyranids to skirmish, for you or the AI: Hive Tyrant, Broodlord, Swarmlord and Neurothrope, 15 kinds of creatures from Rippers to the Norn, own abilities and icons, a Biomass meter, living buildings, voices and a purple interface. Needs the DoW4 Factions plugin.",
        "units": ["Termagants", "Hormagaunts", "Rippers", "Genestealers", "Tyranid Warriors", "Gargoyles", "Raveners", "Zoanthropes", "Lictor", "Biovore", "Spore Mines", "Harpy", "Trygon", "Carnifex", "Old One Eye", "Norn"],
        "buildings": ["Hive Node", "Spawning Pool", "Brood Nest", "Hive Cyst", "Evolution Chamber", "Ripper Burrow", "Synapse Spire", "Capillary Tower", "Bio-Artillery Node", "Regeneration Sac", "Trygon Tunnel"],
        "extra": ["Among the abilities: Synaptic Web, Leaping Assault, Burrow, Mind Lance, Battering Charge, Birth Spore Mines.",
                  ],
        "resource": "fills from enemies killed (soldiers, vehicles, buildings, heroes) and from nothing else.",
        "credits": ["[b]Tyranid Mod[/b] team, v0.5b3: most units, and voices ([url=https://www.moddb.com/mods/tyranid-mod]ModDB[/url])", UA.format("the other models, unit pictures and voices, except the sculpts below"),
                    "[b]VOD[/b]: the 3D-print sculpts of the Zoanthrope / Neurothrope, Swarmlord and Old One Eye", "[b]Kaitech[/b]: the 3D-print sculpt of the Norn",
                    HUDPICS],
        "known": ["Weapon and impact sounds and effects are still Ork.", "Synaptic Surge works, but shows no effect on your units.",
                  "Do you still have the old standalone plugin (BepInEx/plugins/DoW4Tyranids)? Delete it first, the two clash."]},
    "eldar": {
        "intro": "The craftworlds as a faction of their own: guided by seers, supplied through the webway.",
        "summary": "Adds the Eldar to skirmish, for you or the AI: Farseer, Autarch, Warlock and the Avatar of Khaine, Guardians and six Aspects, Wraithguard and Wraithlord, jetbikes and grav-tanks, with own models, buildings, voices and eight craftworld colours. Needs the DoW4 Factions plugin.",
        "credits": [UA.format("most models and animations, many voices"), RELIC.format("three units and many of the voices")],
        "known": ["Some objective texts still name a Space Marine building (\"Build a Thunderhawk Relay\")."]},
    "dark-eldar": {
        "intro": "Raiders from Commorragh as a faction of their own: every kill feeds them.",
        "summary": "Adds the Dark Eldar to skirmish, for you or the AI: Archon, Succubus, Haemonculus and Beastmaster, Kabalites, Wyches, Incubi, Scourges, Mandrakes, Talos and Raiders, with own models, buildings, voices and eight kabal colours. Needs the DoW4 Factions plugin.",
        "credits": [RELIC.format("14 units and many of the voices"), UA.format("the other models, animations and voices"), HUDPICS],
        "known": []},
    "sisters": {
        "intro": "The Adepta Sororitas as a faction of their own: their faith grows with every Sister who falls.",
        "summary": "Adds the Sisters of Battle to skirmish, for you or the AI: Canoness, Confessor, Living Saint and Palatine, Battle Sisters, Seraphim, Repentia, Retributors, Penitent Engines, Immolator and Exorcist, with own models, buildings, voices and eight order colours. Needs the DoW4 Factions plugin.",
        "credits": [UA.format("models and animations, some voices"), RELIC.format("many of the voices")], "known": []},
    "inquisition": {
        "intro": "The Ordo Malleus and its Grey Knights as a faction of their own, paid for heroes, vehicles and monsters destroyed.",
        "summary": "Adds the Inquisition to skirmish, for you or the AI: Grand Master, Inquisitor Lord, Librarian and Brother-Captain, Grey Knights, Purifiers, Interceptors, Terminators, Storm Troopers and the Dreadknight, with own models, buildings, voices and eight colour schemes. Needs the DoW4 Factions plugin.",
        "credits": [UA.format("models, animations and voices"), RELIC.format("one unit")], "known": []},
    "daemons": {
        "intro": "The daemons of all four gods as a faction of their own: every death on the field earns favour, their own as well.",
        "summary": "Adds the Chaos Daemons to skirmish, for you or the AI: Bloodthirster, Lord of Change and two Heralds, Bloodletters, Pink Horrors, Plaguebearers, Flesh Hounds, Fiends, Soul Grinder and Brass Scorpion, with own models, buildings, voices and eight colour schemes. Needs the DoW4 Factions plugin.",
        "skip": ["Target Dummy"],
        "credits": [DAEMONS.format("most models and voices"), UA.format("the other models and animations"), HUDPICS],
        "known": ["One building, the Star Gateway, has not been seen standing in the game."]},
    "world-eaters": {
        "intro": "Khorne's legion as a faction of its own: every death pays the Blood Tithe, their own as well.",
        "summary": "Adds the World Eaters to skirmish, for you or the AI: Jakhals, Berzerkers, Red Butchers, Bloodcrushers and Blood Slaughterers, four commanders, and Angron to buy in the match, with own models, buildings, voices and nine colour schemes. Needs the DoW4 Factions plugin.",
        "credits": LEGION_UA + ["Angron is Ultimate Apocalypse's own model"], "known": []},
    "death-guard": {
        "intro": "Nurgle's legion as a faction of its own: its contagion spreads with time and with every point held.",
        "summary": "Adds the Death Guard to skirmish, for you or the AI: Poxwalkers, Plague Marines, Blightlord Terminators, Plaguebearers, Blight Drones and the Plague Hulk, four commanders, and Mortarion to buy in the match, with own models, buildings, voices and nine colour schemes. Needs the DoW4 Factions plugin.",
        "credits": LEGION_UA + ["[b]loveofthegame[/b]: the 3D-print sculpt of Mortarion, \"Smelly moth man\" ([url=https://cults3d.com/en/3d-model/game/smelly-moth-man]Cults3D[/url]); reduced, coloured, rigged and animated for this mod"], "known": []},
    "thousand-sons": {
        "intro": "Tzeentch's legion as a faction of its own: power gathered by time and study.",
        "summary": "Adds the Thousand Sons to skirmish, for you or the AI: Rubric Marines, Scarab Occult Terminators, Cabal Sorcerers, Pink Horrors and Screamers, four commanders, and Magnus the Red to buy in the match, with own models, buildings, voices and nine colour schemes. Needs the DoW4 Factions plugin.",
        "credits": LEGION_UA + ["[b]SebTheis[/b]: the 3D-print sculpt of Magnus, \"Offering to the Emperor for 1000th follower milestone (28mm)\" ([url=https://www.thingiverse.com/thing:3102374]Thingiverse[/url]), " + CC.format("3.0") +
                                "; put together without its base, reduced, coloured, rigged and animated for this mod. The changed model and his pictures are under the same licence"], "known": []},
    "emperors-children": {
        "intro": "Slaanesh's legion as a faction of its own: it feeds on every kill and every place taken.",
        "summary": "Adds the Emperor's Children to skirmish, for you or the AI: Noise Marines, Blastmasters, Flawless Blades, Tormentors, Daemonettes and Fiends, four commanders, and Fulgrim to buy in the match, with own models, buildings, voices and nine colour schemes. Needs the DoW4 Factions plugin.",
        "credits": LEGION_UA + ["[b]terxpl[/b]: the 3D-print sculpt of Fulgrim, \"Snakey prince full of grim\" ([url=https://cults3d.com/en/3d-model/game/snakey-prince-full-of-grim]Cults3D[/url]); reduced, coloured, rigged and animated for this mod"], "known": []},
    "custodes": {
        "intro": "The Ten Thousand and the Sisters of Silence as a faction of their own: few, tough and expensive.",
        "summary": "Adds the Adeptus Custodes to skirmish, for you or the AI: Trajann Valoris and four more commanders, Custodian Guard, Wardens, Allarus, Venatari, jetbikes, Sisters of Silence, Dreadnoughts and grav-tanks, with own models, buildings, voices and seven shield host colours. Needs the DoW4 Factions plugin.",
        "credits": [UA.format("skeletons, animations, voices, and the models the buildings were remade from")], "sculpts": True,
        "known": ["On lower difficulties the computer player builds very little: pick Very Hard for a Custodes opponent."]},
    "tau": {
        "intro": "A T'au cadre as a faction of its own: every building in its drone network adds to the Greater Good.",
        "summary": "Adds the Tau Empire to skirmish, for you or the AI: Commander and Ethereal, Fire Warriors, Pathfinders, Kroot, Vespid, Crisis and Broadside suits, Hammerhead, Sky Ray and Riptide, with own models, buildings, voices and eight sept colours. Needs the DoW4 Factions plugin.",
        "credits": [RELIC.format("12 units and many of the voices"), UA.format("the other models, animations and voices")], "known": ["Two commanders only."]},
    "chaos": {
        "intro": "The Black Legion and its allies as a faction of its own: glory for every kill and every point taken.",
        "summary": "Adds the Chaos Space Marines to skirmish, for you or the AI: Berzerkers, Plague Marines, Noise Marines, Possessed, Havocs, Terminators, Defiler and Land Raider, four commanders, and Abaddon to buy in the match, with own models, buildings, voices and nine legion colours. Needs the DoW4 Factions plugin.",
        "credits": [UA.format("most models and animations, many voices"), RELIC.format("seven units and many of the voices"), "[b]Alexander Domenech Muñoz[/b]: the 3D-print sculpt of Abaddon; reduced, coloured, rigged and animated for this mod"], "known": []},
    "guard": {
        "intro": "The game ships Cadians, Sentinels and the Rogal Dorn for its campaign, but no Guard to play. This pack makes a faction of them and adds what was missing.",
        "summary": "Adds the Imperial Guard to skirmish, for you or the AI: the game's own Cadians, Sentinels and Rogal Dorn, joined by Kasrkin, Ogryns, Rough Riders, Leman Russ tanks, Hydra, Basilisk, Chimera and Baneblade, with own buildings, voices and eight regiment colours. Needs the DoW4 Factions plugin.",
        "units": ["Cadian Shock Troops", "Cadian Infantry Platoon", "Cadian Castellan", "Commissar", "Kasrkin", "Heavy Weapons Teams", "Ogryns", "Rough Riders", "Scout Sentinel", "Armoured Sentinels", "Chimera", "Leman Russ, Vanquisher and Hydra", "Basilisk", "Rogal Dorn Battle Tank", "Baneblade", "Techpriest Enginseer"],
        "credits": ["[b]KING Art Games[/b]: Cadians, Sentinels, Rogal Dorn and Castellan are Dawn of War IV's own, shown from your own game files; the download holds no copy of them", UA.format("the other models and unit pictures"),
                    RELIC.format("some models, and the voices of those units")],
        "known": ["The Chimera carries nobody yet.", "The Rogal Dorn's big cannon fires only as an ability; that is how the game made it.", "Computer players do not field the Castellan, the Commissar, the Chimera or the Basilisk.", "Two commanders only."]},
}
ORDER = list(PAGES)

AI = ("[b]AI disclosure[/b]\nThe plugin code, data tables, conversion tools, the remodelled buildings and this page's text were made mostly with an AI assistant (Claude), directed by me. "
      "{}The pictures are screenshots from the game.")
FAN = "[size=2]Unofficial fan project for non-commercial use, not affiliated with or endorsed by Games Workshop, KING Art Games or Relic Entertainment.[/size]"
TESTED = "Tested on Linux (Proton), game Patch 2 (build 27447005), mostly in matches between computer players. It should behave the same on Windows, but I have not run it there."


def jsonc(p):
    return json.loads(re.sub(r"^\s*//.*$", "", open(p).read(), flags=re.M))


def table(readme, title):
    m = re.search(rf"\n## {title}\n(.*?)(?=\n## |\n\*\*|\Z)", readme, re.S)
    return [x.split("|")[1].strip() for x in m.group(1).splitlines() if x.startswith("|")][2:] if m else []


def uniq(x):
    return list(dict.fromkeys(x))


def lst(items):
    return "[list]\n" + "\n".join(f"[*]{x}" for x in items) + "\n[/list]"


def sculpts(repo):
    """the sculpt table of a pack's CREDITS.md as list lines"""
    link = lambda s: re.sub(r"\[([^]]+)\]\((https?://[^)]+)\)", r"[url=\2]\1[/url]", s)
    out = []
    for line in open(os.path.join(repo, "CREDITS.md")):
        c = [x.strip() for x in line.strip().strip("|").split("|")]
        if line.startswith("|") and len(c) == 4 and c[0] not in ("Unit", "---"):
            out.append(f"{c[0]}: {link(c[1])}; by {link(c[2])}; licence: {link(c[3])}")
    return out


def faction(key):
    """-> name, description, summary, [(picture, caption)]"""
    d, repo = PAGES[key], os.path.join(WS, "dow4-" + key)
    pack, readme = jsonc(os.path.join(repo, "pack", "pack.json")), open(os.path.join(repo, "README.md")).read()
    name, rules, pid = pack["name"], RULES[pack["donor"]], pack["id"]
    blurb = lambda h: re.sub(r"\s*\([^)]*rules\)\.?$", "", h.get("blurb") or "").rstrip(".")
    heroes = [f"[b]{h['name']}[/b]: {blurb(h)}" for h in pack["heroes"] if not h.get("primarch")]
    prim = [h for h in pack["heroes"] if h.get("primarch")]
    known_names = {h["name"] for h in pack["heroes"]} | set(d.get("skip", []))
    units = d.get("units") or [u for u in uniq(table(readme, "Units")) if u not in known_names]
    builds = d.get("buildings") or uniq(table(readme, "Buildings"))
    schemes = uniq(s["name"] for s in jsonc(os.path.join(repo, "pack", "schemes.json")))
    res = pack["resource"]
    has = [f"[b]{name} in the lobby's faction list[/b], for you and for computer players, beside any other faction pack in the same match.",
           "[b]Own models, animations, unit cards and voices[/b], and the interface in the faction's colours.",
           "[b]Abilities that fit the faction[/b] for its units and commanders, with names, texts and icons of their own. They are built from abilities the game already has, so effects and sounds are the game's.",
           f"[b]{res['name']}[/b], a resource of its own: " + (d.get("resource") or res["blurb"][0].lower() + res["blurb"][1:])] + d.get("extra", []) + [
           f"[b]{len(schemes)} colour schemes:[/b] {', '.join(schemes)}. The game's Army Painter lists the faction too, so you can make your own.",
           f"Underneath it plays on the {rules} rules: the same shape of tech tree, research and weapons, with the faction's own numbers for squad size, health, speed, damage and cost."]
    t = [f"[size=5][b]{name}: a playable faction[/b][/size]", d["intro"], "",
         f"[b]Needs the DoW4 Factions plugin, version {VERSION} or newer.[/b] This download is the faction only; without the plugin nothing shows up in the game. Both are listed under Requirements.", "",
         "[size=4][b]What you get[/b][/size]", lst(has), "[size=4][b]Commanders[/b][/size]", lst(heroes)]
    if prim:
        h = prim[0]
        s, o = ("She", "her") if key == "eldar" else ("He", "him")
        t += [f"[b]{h['name']}[/b] ({blurb(h)}) is not on the lobby's list. You buy {o} at your headquarters during the match, for 1200 requisition and 150 power, once you own the upgraded third production building, and field {o} beside your commander. "
              f"{s} takes 20 population and 90 requisition a minute. Computer players from Medium up buy {o} too, when they get far enough.", ""]
    t += ["[size=4][b]Units[/b][/size]", ", ".join(units) + ".", "", "[size=4][b]Buildings[/b][/size]", ", ".join(builds) + ".", "", "[size=4][b]Install[/b][/size]",
          f"[list=1]\n[*]Install the [url={BEPINEX}]DoW4 BepInEx Pack[/url] and start the game once.\n[*]Install [b]DoW4 Factions[/b].\n[*]Unpack this zip into the game folder, next to DawnOfWar4.exe. "
          f"It adds BepInEx/plugins/DoW4Factions/packs/{pid}/.\n[*]Pick {name} in the skirmish lobby.\n[/list]",
          "Linux/Proton: the BepInEx pack needs the launch option WINEDLLOVERRIDES=\"winhttp=n,b\" %command%", f"To uninstall, delete BepInEx/plugins/DoW4Factions/packs/{pid}/.", "",
          "[size=4][b]Good to know[/b][/size]", TESTED]
    known = list(d["known"])
    known += ["No vehicle carries squads yet.",
              "Muzzle flashes of infantry sit where the stock unit's gun would be; vehicles fire from their own barrels.",
              "Balance is a first pass. Running it beside factions made with the DoW4 ModKit has not been tested.",
              "Private multiplayer lobbies are experimental and nobody has played a match in one yet. Read the plugin's page first."]
    t += [lst(x.strip() for x in known if x.strip()), "Reports are very welcome.", "", "[size=4][b]Credits[/b][/size]", lst(d["credits"])]
    if d.get("sculpts"):
        t += ["[b]Units: fan sculpts made for 3D printing[/b], coloured, thinned, rigged and animated for this mod. \"Not found\" means that neither the file nor a page I could open names it. If one is yours, tell me and I will credit it properly or take it out.", lst(sculpts(repo))]
    t += ["Everything here stays its makers' property. If something of yours is in here and you want it credited differently or taken out, leave a comment and it will be done.",
          f"Data tables and source: https://github.com/narfman0/dow4-{key}", "", AI.format(d["ai"] + " " if "ai" in d else ""), "", FAN]
    shots = [(c, p) for c, p in re.findall(r"!\[([^]]*)\]\((docs/[^)]+\.jpg)\)", readme) if "angron-optional" not in p and "better_models" not in p and "biomass" not in p]
    first = [(f"{name} in the game", "docs/base.jpg")] + ([("Tyranid interface in a battle", "docs/hud.jpg")] if key == "tyranids" else [(f"{name} fighting in a test match", "docs/match.jpg")])
    pics = first + [s for s in shots if "/units/" in s[1]][:10] + [s for s in shots if "/buildings/" in s[1]][:4]
    return name, "\n".join(t), d["summary"], [(c, os.path.join(repo, p)) for c, p in pics]


def plugin(names):
    t = [f"[size=5][b]DoW4 Factions: the plugin behind {len(names)} new factions[/b][/size]",
         "A BepInEx plugin that adds whole factions to Dawn of War IV skirmish. [b]By itself it adds none:[/b] install it once, then as many of the faction packs as you like. Each pack is a download of its own, and an update of this plugin serves them all.", "",
         "[size=4][b]The factions[/b][/size]", ", ".join(names) + ".", "They are listed on this page under Requirements, \"Mods requiring this file\".", "",
         "[size=4][b]What the plugin does[/b][/size]",
         lst(["Every installed pack is an entry of its own in the lobby's faction list, for you and for computer players. Several can fight in the same match, beside the stock factions, which stay as they are.",
              "Each has its own commanders, units, buildings, names, numbers, models, animations, unit cards, voices, colour schemes, interface colours and faction resource.",
              "Units walk, fight, turn their guns, fall and take part in sync kills with their own animations.", "The game's Army Painter lists the factions: recolour them and save schemes of your own.",
              "Computer players build a base and an army with them.", "If a pack asks for a newer plugin than you have, the lobby tells you.", "No game files are changed."]),
         "[size=4][b]Install[/b][/size]",
         f"[list=1]\n[*]Install the [url={BEPINEX}]DoW4 BepInEx Pack[/url] (the stock BepInEx does not work with this game) and start the game once.\n[*]Unpack this zip into the game folder, next to DawnOfWar4.exe. It adds BepInEx/plugins/DoW4Factions/.\n"
         "[*]Install one or more factions the same way.\n[*]Start a skirmish and pick one in the faction list.\n[/list]",
         "Updating: unpack over the old version. Linux/Proton: the BepInEx pack needs the launch option WINEDLLOVERRIDES=\"winhttp=n,b\" %command%",
         "Did you take a faction from GitHub before? Those zips bring their own copy of this plugin: unpack this one last. An old BepInEx/plugins/DoW4Tyranids folder has to go.",
         "To uninstall, delete BepInEx/plugins/DoW4Factions/ (this removes the factions too).", "", "[size=4][b]Good to know[/b][/size]", TESTED,
         lst(["The factions play on the rules of a stock faction (Space Marines, Orks or Adeptus Mechanicus): the same shape of tech tree, research and weapons, with their own numbers.",
              "Balance is a first pass. Skirmish battles with factions in them can be saved and loaded.", "Campaign, Last Stand, matchmaking and public lobbies are left alone.",
              "It is not built on the DoW4 ModKit and has not been tried beside factions made with it. If another mod already uses a faction number, the packs move to a free one.",
              "A game update can break it until the plugin is updated."]),
         "[size=4][b]Multiplayer: experimental[/b][/size]",
         "Packs can be picked in [b]private[/b] lobbies only. Nobody has played an online match with them yet, so expect it to go out of sync and end at any time. Play only with people who agreed to it. Everybody needs the same version of this plugin and of each pack played; the plugins compare them and warn. "
         "Compare the code too, it stands behind the faction's name, like Eldar [4F2A]. Everybody should restart the game first. To switch it off: Packs = false under [Multiplayer] in BepInEx/config/narfman0.dow4.factions.cfg.", "",
         "[size=4][b]Make your own[/b][/size]", "A faction is a folder of JSON tables, models, pictures and sounds. Format, source code and tools: https://github.com/narfman0/dow4-factions", "",
         "[size=4][b]Credits[/b][/size]", lst(["This download holds code only, and [url=https://github.com/NVorbis/NVorbis]NVorbis[/url] (MIT) to play the voices. Who made the art of a faction stands on that faction's page.",
                                               "[b]ToasterOven0714[/b]: the DoW4 BepInEx Pack, and the DoW4 ModKit, whose one-folder-per-pack idea this follows",
                                               "[url=https://github.com/amorgun/blender_dow]blender_dow[/url] by amorgun and [url=https://github.com/SamboyCoding/Cpp2IL]Cpp2IL[/url]: tools used to make it"]),
         "MIT licence.", "", AI.format("").replace("the remodelled buildings", "the factions' buildings"), "", FAN]
    return "\n".join(t)


def collage(out, names):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(next(p for p in ("/usr/share/fonts/open-sans/OpenSans-Bold.ttf", "/usr/share/fonts/google-noto/NotoSans-Bold.ttf", "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf",
                                               "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans-Bold.ttf", "/usr/share/fonts/liberation-sans/LiberationSans-Bold.ttf") if os.path.exists(p)), 26)
    w, h = 640, 360
    im = Image.new("RGB", (w * 3, h * ((len(names) + 2) // 3)))
    d = ImageDraw.Draw(im)
    for i, key in enumerate(ORDER):
        p = Image.open(os.path.join(WS, "dow4-" + key, "docs", "base.jpg")).convert("RGB")
        s = max(w / p.width, h / p.height)
        p = p.resize((round(p.width * s), round(p.height * s)), Image.LANCZOS)
        x, y = i % 3 * w, i // 3 * h
        im.paste(p.crop(((p.width - w) // 2, (p.height - h) // 2, (p.width + w) // 2, (p.height + h) // 2)), (x, y))
        d.rectangle((x, y + h - 42, x + w, y + h), fill=(12, 12, 14))
        d.text((x + 14, y + h - 39), names[i], font=font, fill=(240, 236, 226))
    im.save(out, quality=88)


CSS = """body{font:15px/1.5 system-ui,sans-serif;max-width:1050px;margin:24px auto;padding:0 16px;color:#1c1c1e;background:#fafaf8}h1{margin:0 0 4px}h2{margin:44px 0 6px;border-top:2px solid #ccc;padding-top:18px}
button{font:inherit;padding:4px 12px;margin:0 6px 6px 0;cursor:pointer}button.ok{background:#bfe5bf}table{border-collapse:collapse;margin:8px 0}td,th{border:1px solid #ccc;padding:4px 9px;text-align:left;vertical-align:top}
textarea{width:100%;height:210px;font:12px/1.4 monospace;box-sizing:border-box}.note{background:#fff3cd;border-left:4px solid #d9a400;padding:8px 12px;margin:8px 0}.pics img{height:84px;margin:0 4px 4px 0}
@media(prefers-color-scheme:dark){body{background:#1b1b1d;color:#e6e4df}.note{background:#3a3010}td,th{border-color:#444}a{color:#8ab4f8}}"""
JS = """function cp(b,id){const t=document.getElementById(id);const done=()=>{b.classList.add('ok')};if(t.select){t.focus();t.select()}
let ok=false;try{ok=document.execCommand('copy')}catch(e){}if(ok)done();else navigator.clipboard.writeText(t.value).then(done)}"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("zips")
    ap.add_argument("out")
    ap.add_argument("--notes")
    ap.add_argument("--changelog")
    ap.add_argument("--without", default="")
    a = ap.parse_args()
    notes = json.load(open(a.notes)) if a.notes else {}
    changes = json.load(open(a.changelog)) if a.changelog else {}
    ORDER[:] = [k for k in ORDER if k not in a.without.split(",")]
    pages, facts = [], {k: faction(k) for k in ORDER}
    names = [facts[k][0] for k in ORDER]
    if os.path.exists(a.out):
        shutil.rmtree(a.out)
    os.makedirs(a.out)
    col = os.path.join(a.out, "collage.jpg")
    collage(col, names)
    psum = (f"The plugin behind {len(names)} new skirmish factions, from Eldar and Tau to Custodes and Votann. Install it once, then add the factions you want: each is a download of its own. "
            "By itself it adds no faction. Models, voices, colours, computer players and the Army Painter included.")
    pages.append(("DoW4 Factions", "DoW4Factions", "DoW4 Factions", plugin(names), psum, [("The factions", col)], ["DoW4 BepInEx Pack (mod 2)"]))
    for k in ORDER:
        n, desc, summ, pics = facts[k]
        pages.append((n, "DoW4" + "".join(w.capitalize() for w in k.split("-")), f"{n} Faction", desc, summ, pics, ["DoW4 BepInEx Pack (mod 2)", "DoW4 Factions"]))
    H = [f"<!doctype html><meta charset=utf-8><title>Nexus uploads {VERSION}</title><style>{CSS}</style><script>{JS}</script><h1>DoW4 Factions on Nexus, version {VERSION}</h1>"]
    H += [f"<div class=note>{x}</div>" for x in notes.get("*", [])]
    H.append("<table><tr><th>#<th>Page<th>Zip<th>MB</tr>")
    body = []
    for i, (n, z, title, desc, summ, pics, req) in enumerate(pages):
        if len(summ) > SUMMARY_MAX:
            sys.exit(f"{n}: summary has {len(summ)} characters, Nexus takes {SUMMARY_MAX}")
        folder = f"{i:02d} {n}"
        os.makedirs(os.path.join(a.out, folder, "pictures"))
        zn = f"{z}-{VERSION}.zip"
        zp = os.path.join(a.out, folder, zn)
        shutil.copy2(os.path.join(a.zips, zn), zp)
        sha = hashlib.sha256(open(zp, "rb").read()).hexdigest()
        ai = ["AI-Generated Content", "AI Media (the page text)"]
        settings = [("Name", title), ("Version", VERSION), ("Category", "Customisation"), ("Tags", "Gameplay, AI-Generated Content"), ("File name", f"{z} {VERSION}"), ("Requirements", ", ".join(req)), ("AI tags", ", ".join(ai)),
                    ("Permissions", "Others may not reuse or convert the assets; AI training and forks: no" if i else "MIT code: reuse with credit is fine"),
                    ("Donation Points", "off: parts of the art are non-commercial" if i else "your choice"), ("Main file", zn), ("SHA-256", sha)]
        open(os.path.join(a.out, folder, "description.txt"), "w").write(desc + "\n")
        open(os.path.join(a.out, folder, "summary.txt"), "w").write(summ + "\n")
        log = "\n".join(changes.get(z, []))
        if log:
            open(os.path.join(a.out, folder, "changelog.txt"), "w").write(log + "\n")
        open(os.path.join(a.out, folder, "settings.txt"), "w").write("\n".join(f"{k}: {v}" for k, v in settings) + "\n")
        img = []
        for j, (cap, p) in enumerate(pics):
            f = f"{j + 1:02d} {re.sub(r'[^\w ,()-]', '', cap)[:70].strip()}.jpg"
            shutil.copy2(p, os.path.join(a.out, folder, "pictures", f))
            img.append(f'<a href="{html.escape(folder + "/pictures/" + f)}"><img loading=lazy title="{html.escape(cap)}" src="{html.escape(folder + "/pictures/" + f)}"></a>')
        mb = os.path.getsize(zp) / 1e6
        H.append(f'<tr><td>{i}<td><a href="#p{i}">{html.escape(n)}</a><td>{zn}<td>{mb:.1f}</tr>')
        body.append(f'<h2 id=p{i}>{i}. {html.escape(n)}</h2>' + "".join(f"<div class=note>{x}</div>" for x in notes.get(z, [])) +
                    f'<button onclick="cp(this,\'n{i}\')">Copy name</button><button onclick="cp(this,\'s{i}\')">Copy short text</button><button onclick="cp(this,\'d{i}\')">Copy description</button>' + (f'<button onclick="cp(this,\'c{i}\')">Copy changelog</button>' if log else "") +
                    f'<div><textarea id=n{i} style="height:28px">{html.escape(title)}</textarea><textarea id=s{i} style="height:62px">{html.escape(summ)}</textarea><textarea id=d{i}>{html.escape(desc)}</textarea>' + (f'<textarea id=c{i} style="height:110px">{html.escape(log)}</textarea>' if log else "") + '</div>'
                    "<table>" + "".join(f"<tr><th>{k}<td>{html.escape(v)}</tr>" for k, v in settings) + f'</table><div class=pics>{"".join(img)}</div>')
    os.remove(col)
    H.append("</table>")
    open(os.path.join(a.out, "START-HERE.html"), "w").write("\n".join(H + body))
    print(f"{a.out}: {len(pages)} pages")


if __name__ == "__main__":
    main()
