#!/usr/bin/env python3
"""Check a pack's tables against each other and against what the game reported. No art is needed or read.

    pack_check.py <pack repo> [--dump <dump file>] [--twins <twins file>] [--wargear <file>] [--runs <folder of test runs>]

Reports, each with a count and the list:
  1. donor puppets without a model: model identifiers of the donor's units (from a faction data dump, config key
     DumpFaction=<donor>: the "Models[n].ModelDataIdentifier" / "Vehicles[n].VehicleDataIdentifier" lines) and the
     pack's building twins (from its twin list) that no mapping.json "units" key matches. Keys are applied the way
     the plugin applies them (plugin/Mapping.cs): md_/vehicle_ off, exact key first, then the longest prefix key;
     a tls_ identifier also without its tls_; an identifier ending in _wreck only by a key that names it whole.
  2. mapping.json keys that match nothing the donor has (the stem "infernus": the Infernus squad's puppet is
     spm_intercessor_pyreblaster), keys and "cards" entries naming a model that mapping.json does not define,
     models no key uses; models with a "move" clip and no "moveSpeed" (2f): the plugin then takes 3 m/s, and as most run clips are
     made for 4 to 12 the legs race. tools/leg_speed.py measures the value; 3 written out says that it was looked at.
  3. pack.json commanders whose "card" is not a model name (the picture is cards/<model>.png).
  4. voices.json voice sets that tools/pack_audio.py --list does not find (same folders, same environment:
     SPEECH_ROOTS; when that is not set and sets are missing, it says "speech root not set" instead of listing them).
  5. names.json "prefixes" that match no twin id of the pack (twin list twins_<id>.tsv of a Census run).
  6. units.json values the plugin refuses or ignores: multipliers that are not positive numbers (or far outside
     0.5-2.0), combat keys out of range or of the wrong type (armor/ap whole points -10..10, invuln 0..1, concealed
     0..200 m, aoc 0..5, melee true/false, tag a DamageModelTag name, stealth, style, silent), unknown keys, unit ids
     without the pack infix; the tables "abilities", "leaders", "dropUnits", "dropResearch" and "ownUpgrades".
  7. pack.json "resource" (the pack's own income rule for its donor's faction resource, docs/resources.md): wrong
     types, unknown keys and entity kinds, amounts that are no number >= 0 or suspiciously large, "perStructure"
     stems that no building twin of the pack starts with, a rule that switches the donor's income off and earns nothing.
  8. upgrades that put another model into a squad (a big shoota, a sergeant's power sword), as the simulation holds them
     (wargear_<id>.tsv of a Census run, plugin/Wargear.cs): lists that still name the game's model where the pack's
     squad is made of a copy of it (the game finds nobody to replace and greys the upgrade out), and upgrades that put
     the game's own model into such a squad.
  9. units whose buttons need more than the five places of the WARGEAR row in the unit panel (docs/unit-panel.md): the game's own slots
     (tools/panel_slots.json) with the ones units.json adds and takes away, bought or not. The plugin draws such a row smaller; more
     than ten places are a fault, the rest gets no button.
The dump and the twin list are looked up as out/runs/*/factions/dump_<Donor>.txt and twins_<id>.tsv, newest
first, under --runs, this repository and a sibling dow4-factions checkout; a check whose file is missing says so
and is skipped. Always exits 0: this is a report, not a gate.
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hud_names  # noqa: E402
import pack_audio  # noqa: E402
import panel_places  # noqa: E402

WORD = {"SpaceMarine": "spm", "Ork": "ork", "Necron": "nec", "AdeptusMechanicus": "adm", "ImperialGuard": "imp"}


def load_jsonc(path):
    return json.loads(re.sub(r"^\s*//.*$", "", open(path, encoding="utf-8").read(), flags=re.M))


class Keys:
    """The "units" table of a mapping.json, asked the way plugin/Mapping.cs asks it."""

    def __init__(self, units):
        self.exact = {k.lower(): v for k, v in units.items() if not k.endswith("*")}
        self.prefixes = sorted(((k.rstrip("*").lower(), v, k) for k, v in units.items() if k.endswith("*")),
                               key=lambda x: -len(x[0]))

    def candidates(self, ident):
        """[(model, key)] best first for an identifier that has its md_/vehicle_ prefix off already."""
        low, out = ident.lower(), []
        if low in self.exact:
            out.append((self.exact[low], ident))
        wreck = low.endswith("_wreck")
        for p, model, key in self.prefixes:
            if low.startswith(p) and not (wreck and len(p) != len(low)):
                out.append((model, key))
        return out

    @staticmethod
    def strip(ident):
        if ident.lower().startswith("md_"):
            ident = ident[3:]
        if ident.lower().startswith("vehicle_"):
            ident = ident[8:]
        return ident

    def resolve(self, ident):
        ident = self.strip(ident)
        out = self.candidates(ident)
        if ident.lower().startswith("tls_"):
            out += self.candidates(self.strip(ident[4:]))
        return out


def newest(roots, pattern):
    hits = [f for r in roots for f in glob.glob(os.path.join(r, "*", "factions", pattern))]
    return max(hits, key=os.path.getmtime) if hits else None


def read_dump(path, word):
    """({model identifier: [unit ids using it]}, [structure ids]) for the donor's own units and buildings (twins of
    other packs, which a dump made with packs loaded also lists, are left out)."""
    models, structures, unit = {}, [], None
    infix = f"_{word}_"
    for line in open(path, encoding="utf-8", errors="replace"):
        line = line.rstrip("\r\n")
        if line.startswith("## "):
            m = re.match(r"## unit.* (\S+) \(UnitData\)$", line)
            unit = m.group(1) if m and infix in m.group(1) else None
            m = re.match(r"## structure (\S+) \(StructureData\)$", line)
            if m and infix in m.group(1):
                structures.append(m.group(1))
            continue
        if unit is None:
            continue
        m = re.match(r"\s+\.SimulationData\.(?:Models|Vehicles)\[\d+\]\.(?:ModelDataIdentifier|VehicleDataIdentifier) = (\S+)", line)
        if m:
            models.setdefault(m.group(1), [])
            if unit not in models[m.group(1)]:
                models[m.group(1)].append(unit)
    return models, structures


def wargear_problems(path):
    """(problems, number of model swaps, number of squads that are offered one) from a wargear_<id>.tsv. Models are written
    "id=model it is a copy of"; an uncopied one names itself."""
    def pairs(text):
        return [tuple(x.split("=", 1)) for x in text.split(",") if "=" in x]

    swaps, squads = {}, []
    for line in open(path, encoding="utf-8", errors="replace"):
        f = line.rstrip("\r\n").split("\t")
        if f[0] == "upgrade" and len(f) == 5:
            swaps.setdefault(f[1], []).append((f[2], pairs(f[3]), pairs(f[4])))
        elif f[0] == "squad" and len(f) == 4:
            squads.append((f[1], pairs(f[2]), f[3].split(",")))
    out = []
    for unit, models, offers in squads:
        for g in offers:
            for effect, put, takes in swaps.get(g, []):
                ids, of = {i for i, _d in takes}, {d for _i, d in takes}
                hit = [(i, d) for i, d in models if d in of or not takes]
                for i, d in hit:
                    if takes and i not in ids:
                        out.append(f"{g} {effect}: looks for {d}, {unit} has {i}")
                if any(i != d for i, d in hit) and not unit.endswith("_tls"):
                    out += [f"{g} {effect}: puts the game's own {i} into {unit}" for i, d in put if i == d]
    return sorted(set(out)), sum(len(x) for x in swaps.values()), len(squads)


def read_twins(path):
    """[(kind, donor id, twin id)]."""
    rows = []
    for line in open(path, encoding="utf-8", errors="replace"):
        parts = line.rstrip("\r\n").split("\t")
        if len(parts) == 3:
            rows.append(tuple(parts))
    return rows


def side_show(units):
    """Units nobody fields in a skirmish: test dummies and Last Stand copies."""
    return all(re.search(r"dummy|_tls($|_)|^tls_|targetdummy|_test", u, re.I) for u in units)


# units.json keys the plugin reads (plugin/Units.cs ReadStats): multipliers, then combat keys with their ranges
MULTIPLIERS = ("squad", "hp", "speed", "damage", "cost", "time", "spacing")
# plugin/Units.cs SignNames: the sign over a squad and on its card
SIGNS = ("LightMelee", "HeavyMelee", "LightRanged", "HeavyRanged", "Sniper", "Psychic", "ArmorPen", "EnergyBlast", "Flame", "Rocket", "Shell", "Throwable", "Jump", "Mobility")
TAGS = ("LightInfantry", "Infantry", "HeavyInfantry", "LightVehicle", "Vehicle", "HeavyVehicle", "Monster", "Hero", "Structure")


# units.json "own" (plugin/Own.cs): the pack's own numbers in place of the donor's
OWN_NUMBERS = ("hp", "contempt", "speed", "turn", "armor", "invuln", "vision", "shootRange", "meleeRange", "attackRange", "retreatTime", "retreatSpeed", "downedAt", "rating")
OWN_WEAPON = ("damage", "ap", "invulnAp", "minRange", "maxRange", "optimalRange", "cooldown", "blast")
OWN_LISTS = {"orders": "abi_", "abilities": "abi_", "slots": "upg_"}
OWN_WHOLE = ("hp", "contempt", "armor", "rating", "ap")


def own_problems(where, own):
    if not isinstance(own, dict):
        return [f"{where} must be an object"]
    out = []

    def number(w, k, v):
        if not isinstance(v, (int, float)) or isinstance(v, bool):
            out.append(f"{w} {k} {v!r} must be a number")
        elif k in OWN_WHOLE and v != int(v):
            out.append(f"{w} {k} {v!r} must be a whole number")
        elif k == "hp" and v <= 0:
            out.append(f"{w} {k} {v!r} must be above 0")

    for k, v in own.items():
        if k.startswith("_"):
            continue
        if k in OWN_NUMBERS:
            number(where, k, v)
        elif k in OWN_LISTS:
            if not (isinstance(v, list) and all(isinstance(x, str) and x.startswith(OWN_LISTS[k]) for x in v)):
                out.append(f"{where} {k} {v!r} must be a list of donor ids ({OWN_LISTS[k]}...)")
        elif k == "weapons" and isinstance(v, dict):
            for gun, n in v.items():
                if not gun.startswith("wpn_") or not isinstance(n, dict):
                    out.append(f"{where} weapons {gun}: a donor weapon id (wpn_...) with an object of numbers")
                    continue
                for x, y in n.items():
                    if x in OWN_WEAPON:
                        number(f"{where} weapons {gun}", x, y)
                    else:
                        out.append(f"{where} weapons {gun}: unknown key {x!r}")
        else:
            out.append(f"{where}: unknown key {k!r}")
    return out


def stat_problems(where, entry, extra=()):
    """Problems of one units.json entry or stats rule, as the plugin would refuse or ignore them."""
    out = []
    is_num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    for k, v in entry.items():
        if k.startswith("_") or k.startswith("//") or k in extra:
            continue
        if k in MULTIPLIERS:
            if not is_num(v) or v <= 0:
                out.append(f"{where}: {k} {v!r} must be a positive number (a multiplier)")
            elif not 0.25 <= v <= 4:
                out.append(f"{where}: {k} {v!r} is far outside 0.5-2.0 (allowed, but check it)")
        elif k in ("armor", "ap"):
            if not (is_num(v) and float(v).is_integer() and -10 <= v <= 10):
                out.append(f"{where}: {k} {v!r} must be whole points from -10 to 10 (added to the donor's)")
        elif k == "invuln":
            if not (is_num(v) and 0 <= v <= 1):
                out.append(f"{where}: invuln {v!r} must be a number from 0 to 1")
        elif k == "concealed":
            if not (is_num(v) and 0 <= v <= 200):
                out.append(f"{where}: concealed {v!r} must be metres from 0 to 200")
        elif k == "aoc":
            if not (is_num(v) and 0 <= v <= 5):
                out.append(f"{where}: aoc {v!r} must be a multiplier from 0 to 5")
        elif k == "melee":
            if not isinstance(v, bool):
                out.append(f"{where}: melee {v!r} must be true or false")
        elif k == "tag":
            if not (isinstance(v, str) and v.lower() in {t.lower() for t in TAGS}):
                out.append(f"{where}: tag {v!r} is not one of {', '.join(TAGS)}")
        elif k == "population":
            if not (isinstance(v, int) and is_num(v) and v >= 0):
                out.append(f"{where}: population {v!r} must be a whole number, 0 or more")
        elif k == "upkeep":
            if not (is_num(v) and v >= 0) and not (isinstance(v, list) and len(v) == 2 and all(is_num(x) and x >= 0 for x in v)):
                out.append(f"{where}: upkeep {v!r} must be requisition per minute or [requisition, power]")
        elif k == "limit":
            if v != 1 or isinstance(v, bool):
                out.append(f"{where}: limit {v!r} must be 1")
        elif k == "transport":
            n = v.get("squads") if isinstance(v, dict) else None
            if not (isinstance(n, int) and is_num(n) and n >= 1):
                out.append(f'{where}: transport {v!r} must be {{"squads": a whole number, 1 or more}}')
        elif k == "icon":
            pairs = v.items() if isinstance(v, dict) else [("*", v)]
            if not v or not all((a == "*" or a in SIGNS) and b in SIGNS for a, b in pairs):
                out.append(f"{where}: icon {v!r} must be one of {', '.join(SIGNS)}, or {{the donor's: ours}}")
        elif k == "boards":
            if not isinstance(v, bool):
                out.append(f"{where}: boards {v!r} must be true or false")
        elif k == "stealth":
            if not isinstance(v, bool) and not (isinstance(v, list) and len(v) == 2 and all(is_num(x) and 0 < x <= 200 for x in v)):
                out.append(f"{where}: stealth {v!r} must be true, false or [invisible, concealed] in metres")
            elif "concealed" in entry:
                out.append(f"{where}: stealth and concealed together: concealed overrules the second range (drop one)")
        elif k == "style":
            if v not in ("melee", "ranged"):
                out.append(f"{where}: style {v!r} must be 'melee' or 'ranged'")
        elif k == "silent":
            if not isinstance(v, bool) and not (isinstance(v, list) and v and all(isinstance(x, str) and x.startswith("wpn_") for x in v)):
                out.append(f"{where}: silent {v!r} must be true or a list of donor weapon ids (wpn_...)")
            elif v and entry.get("style") == "ranged" and v is True:
                out.append(f"{where}: silent true and style 'ranged': the squad keeps its distance and never fires")
        elif k == "own":
            out += own_problems(f"{where}: own", v)
        elif k in ("sweep", "fall"):
            need, may = (("radius", "damage"), ("every", "ap", "buildings", "heavy")) if k == "sweep" else (("radius", "seconds", "damage"), ("ap",))
            if not (isinstance(v, dict) and all(is_num(v.get(x)) and v[x] > 0 for x in need) and all(x in need + may and is_num(y) for x, y in v.items()) and v.get("every", 1.5) >= 0.25):
                out.append(f"{where}: {k} {v!r} must be an object of numbers: {', '.join(need)}, and if wanted {', '.join(may)}")
        else:
            out.append(f"{where}: unknown key {k!r} (the plugin ignores it)")
    return out


# units.json "abilities" (plugin/Abilities.cs): key -> what its value must be
ABILITY_NUMBERS = ("cooldown", "duration", "radius", "range", "amount", "period", "refill")


def ability_problems(doc, pid, names=None):
    """Problems of units.json "abilities". names = the pack's names.json, to find own abilities nobody named."""
    out = []
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)  # noqa: E731
    texts = lambda v: isinstance(v, list) and all(isinstance(x, str) for x in v)  # noqa: E731
    named = (names or {}).get("names", {})
    for k, e in doc.get("abilities", {}).items():
        if k.startswith("_"):
            continue
        own, w = k.startswith(f"abi_{pid}_"), f"abilities {k}"
        if not k.startswith("abi_"):
            out.append(f"{w}: an ability id starts with abi_")
        if own and "like" not in e:
            out.append(f"{w}: an ability of the pack's own needs \"like\"")
        if own and not e.get("give"):
            out.append(f"{w}: no unit gets it (\"give\")")
        for f, v in e.items():
            if f in ABILITY_NUMBERS:
                ok = num(v) and v >= 0
            elif f == "damage":
                ok = num(v) and v > 0
            elif f == "charges":
                ok = isinstance(v, int) and not isinstance(v, bool) and v >= 0
            elif f in ("like", "auto", "icon", "by", "calls"):
                ok = isinstance(v, str)
            elif f in ("give", "take", "without"):
                ok = texts(v)
            elif f in ("stack", "fallen", "smoke"):
                ok = isinstance(v, bool)
            elif f == "buff":
                ok = isinstance(v, dict) and all(num(x) for x in v.values())
            elif f == "hit":
                ok = isinstance(v, dict) and bool(v) and all(x in ("damage", "ap", "radius") and num(y) and y >= 0 for x, y in v.items())
            elif f == "with":
                ok = isinstance(v, list) and all(isinstance(x, list) and len(x) == 3 and texts(x[:2]) and num(x[2]) for x in v)
            elif f == "_comment":
                ok = True
            else:
                out.append(f"{w}: unknown key {f!r} (the plugin skips the whole entry)")
                continue
            if not ok:
                out.append(f"{w}: bad value for {f}: {v!r}")
        if "by" in e:
            if not own:
                out.append(f"{w}: \"by\" is for abilities of the pack's own (the plugin skips the whole entry)")
            if names is not None:
                out += [f"{w}: no text upg_{k[4:]}_{t} in names.json (the copy of {e['by']})" for t in ("name", "description") if f"upg_{k[4:]}_{t}" not in named]
        key = "tooltip_abi_" + (k[4:] if own else pid + "_" + k.split("_", 2)[-1]) + "_"
        if names is not None and (own or "like" in e):
            out += [f"{w}: no text {key}{t} in names.json" for t in ("title", "content") if key + t not in named]
    return out


# what a leader entry can use of the unit numbers: the figure is one model, not a squad
LEADER_STATS = ("hp", "speed", "damage", "ap", "aoc", "tag", "silent")


def leader_problems(doc, pid, names=None, keys=None):
    """Problems of units.json "leaders" (plugin/Leaders.cs). names = names.json, keys = the "units" table of mapping.json."""
    out, seen = [], set()
    named = (names or {}).get("names", {})
    for prefix, e in doc.get("leaders", {}).items():
        if prefix.startswith("_"):
            continue
        w = f"leaders {prefix}"
        fig = e.get("figure") if isinstance(e, dict) else None
        if not (isinstance(fig, str) and re.fullmatch(r"[a-z0-9_]+", fig)):
            out.append(f"{w}: \"figure\" must be lower-case letters, digits and _ (the plugin skips the entry)")
            continue
        if fig in seen:
            out.append(f"{w}: the figure {fig} stands in another entry already (the plugin skips this one)")
        seen.add(fig)
        out += [f"{w}: {k} does nothing for a leader" for k in e if k not in LEADER_STATS and k != "figure" and not k.startswith("_")]
        out += stat_problems(w, {k: v for k, v in e.items() if k in LEADER_STATS})
        if names is not None:
            out += [f"{w}: no text upg_{pid}_{fig}_{t} in names.json" for t in ("name", "description") if f"upg_{pid}_{fig}_{t}" not in named]
        if keys is not None and f"{pid}_{fig}" not in {k.lower() for k in keys}:
            out.append(f"{w}: no key {pid}_{fig} in mapping.json: he looks like the leader he stands for")
    return out


def list_problems(doc, word):
    """units.json "dropUnits", "dropResearch" and "ownUpgrades": lists of the game's ids."""
    out = []
    for key, start in (("dropUnits", "unit_"), ("dropAiCompositions", "comp_"), ("dropAiUpgrades", "upg_"), ("dropResearch", "res_"), ("ownUpgrades", "upg_")):
        v = doc.get(key, [])
        if not (isinstance(v, list) and all(isinstance(x, str) for x in v)):
            out.append(f"{key}: must be a list of ids")
            continue
        for x in v:
            if not x.startswith(start):
                out.append(f"{key}: {x} is not a {start}... id")
            elif key == "dropResearch" and word != "?" and not x.startswith(f"res_{word}_"):
                out.append(f"{key}: {x} is not a research of the donor (res_{word}_...)")
            elif key == "ownUpgrades" and x.startswith(f"upg_{word}_"):
                out.append(f"{key}: {x} is the donor's own, it has a twin anyway")
    return out


def units_problems(doc, pid):
    """Every problem of a units.json document (see stat_problems), plus ids that do not carry the pack's infix."""
    out = []
    for i, e in enumerate(doc.get("units", [])):
        uid = e.get("id", f"#{i}")
        if not str(uid).startswith(f"unit_{pid}_"):
            out.append(f"{uid}: id must start with unit_{pid}_ (the plugin skips it)")
        if "donor" not in e:
            out.append(f"{uid}: no donor")
        out += stat_problems(uid, e, extra=("id", "donor", "card"))
    for prefix, rule in doc.get("stats", {}).items():
        if isinstance(rule, dict):
            out += stat_problems(f"stats {prefix}", rule)
        else:
            out.append(f"stats {prefix}: must be an object")
    for uid, e in doc.get("extra", {}).items():
        out += stat_problems(f"extra {uid}", e, extra=("donor", "card", "cardFrom", "equipment", "bought"))
    for i, e in enumerate(doc.get("offers", [])):
        w = f"offers #{i} {e.get('unit', '')}".rstrip()
        out += [f"{w}: unknown key {k!r}" for k in e if k not in ("at", "like", "unit", "price", "time", "needs", "marks", "rating") and not k.startswith("_")]
        out += [f"{w}: {k} {e.get(k)!r} must be an id" for k in ("at", "like", "unit") if not (isinstance(e.get(k), str) and e[k])]
        if "needs" in e and not re.fullmatch(r"bdg_[a-z]+_\w+_s\d+", str(e["needs"])):
            out.append(f"{w}: needs {e['needs']!r} must be the whole donor id of one building (bdg_spm_production3_s2)")
        if not isinstance(e.get("marks", False), bool):
            out.append(f"{w}: marks {e['marks']!r} must be true or false")
        if "rating" in e and not (isinstance(e["rating"], int) and 0 < e["rating"] <= 100):
            out.append(f"{w}: rating {e['rating']!r} must be a whole number from 1 to 100")
        p = e.get("price")
        if p is not None and not (isinstance(p, list) and len(p) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 for x in p)):
            out.append(f"{w}: price {p!r} must be [requisition, power]")
    for uid, e in doc.get("altars", {}).items():
        w = f"altars {uid}"
        if not re.fullmatch(rf"bdg_{pid}_\w+_s\d+", uid):
            out.append(f"{w}: the id must look like bdg_{pid}_<name>_s1")
        out += [f"{w}: unknown key {k!r}" for k in e if k not in ("donor", "needs", "price", "time", "unit", "full", "bell") and not k.startswith("_")]
        out += [f"{w}: {k} {e.get(k)!r} must be the whole donor id of one building (bdg_spm_production3_s2)"
                for k in ("donor", "needs") if (k == "donor" or k in e) and not re.fullmatch(r"bdg_[a-z]+_\w+_s\d+", str(e.get(k)))]
        if e.get("unit") not in doc.get("extra", {}):
            out.append(f"{w}: unit {e.get('unit')!r} must be one of \"extra\"")
        p = e.get("price")
        if not (isinstance(p, list) and len(p) == 2 and all(isinstance(x, (int, float)) and not isinstance(x, bool) and x >= 0 for x in p)):
            out.append(f"{w}: price {p!r} must be [requisition, power]")
        if not (isinstance(e.get("full"), int) and not isinstance(e["full"], bool) and e["full"] >= 1):
            out.append(f"{w}: full {e.get('full')!r} must be a whole number above 0")
        out += [f"{w}: {k} {e[k]!r} must be a number above 0" for k in ("time", "bell")
                if k in e and not (isinstance(e[k], (int, float)) and not isinstance(e[k], bool) and e[k] > 0)]
    b = doc.get("buildings", {})
    for k, v in b.items():
        if k in ("hp", "cost", "time"):
            if not isinstance(v, (int, float)) or isinstance(v, bool) or v <= 0:
                out.append(f"buildings: {k} {v!r} must be a positive number")
        elif not k.startswith("_"):
            out.append(f"buildings: unknown key {k!r}")
    return out


def section(title, items, note=""):
    print(f"\n{title}: {len(items)}" + (f"  ({note})" if note else ""))
    for i in items:
        print("   ", i)


# pack.json "resource" (plugin/Resource.cs): the donor's faction resource under the pack's name and income rule
RESOURCE_KINDS = ("model", "vehicle", "structure", "manable", "hero")
RESOURCE_DONORS = {"Ork": "Waaagh", "SpaceMarine": "command points", "AdeptusMechanicus": "command points"}


def stem_of(ident):
    """'bdg_dke_listeningpost_s2' -> 'listeningpost_s2' (a tls_ in front ignored), as plugin/Resource.cs StemOf."""
    if ident.startswith("tls_"):
        ident = ident[4:]
    if not ident.startswith("bdg_"):
        return None
    rest = ident[4:].split("_", 1)
    return rest[1] if len(rest) == 2 and rest[1] else None


def meter_problems(repo, pack):
    """The meter's word: seven letters in pack.json, and their pictures wherever this pack's art is built."""
    word = (pack.get("hud") or {}).get("word", "")
    if len(word) != len(hud_names.SLOTS):
        return [f'pack.json "hud" has no "word" of {len(hud_names.SLOTS)} letters: {word!r}']
    out = os.path.join(repo, "out", "override") if pack.get("localArt") else os.path.join(repo, "out")
    if not os.path.isdir(os.path.join(out, "models")):  # tables only: nothing is built here
        return []
    folder = os.path.join(out, "hud") if pack.get("localArt") else os.path.join(out, "hud", pack["id"])
    have = {n[:-4] for n in os.listdir(folder) if n.endswith(".png")} if os.path.isdir(folder) else set()
    missing = sorted(hud_names.NEEDED - have)
    return [f"{len(missing)} pictures missing in {os.path.relpath(folder, repo)} (tools/make_hud.py), e.g. {missing[0]}"] if missing else []


def resource_problems(block, donor, structures=None):
    """Problems of a pack.json "resource" block, as the plugin would refuse, ignore or misread them.
    structures: the pack's building twin ids (None = not known, the stems are then not checked)."""
    out = []
    num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0  # noqa: E731
    if not isinstance(block, dict):
        return ['"resource" must be an object']
    if donor not in RESOURCE_DONORS:
        out.append(f"donor {donor} has no faction resource the plugin rules ({', '.join(RESOURCE_DONORS)}): the block is ignored")
    waaagh = RESOURCE_DONORS.get(donor) == "Waaagh"
    big = 10 if waaagh else 2  # one event worth more than this is probably a slip: the Waaagh meter runs 0-70, a stratagem costs a few command points

    def amount(where, v, limit=big):
        if not num(v):
            out.append(f"{where}: {v!r} must be a number >= 0 (the plugin reads it as 0)")
        elif v > limit:
            out.append(f"{where}: {v!r} is a lot of {RESOURCE_DONORS.get(donor, 'the resource')} at once (allowed, but check it)")

    income = None
    for k, v in block.items():
        if k.startswith("_"):
            continue
        if k == "name":
            if not isinstance(v, str) or not v.strip():
                out.append(f"name {v!r} must be a text")
        elif k == "blurb":
            if not isinstance(v, str):
                out.append(f"blurb {v!r} must be a text")
        elif k == "donorIncome":
            if not isinstance(v, bool):
                out.append(f"donorIncome {v!r} must be true or false (the plugin reads it as true)")
        elif k == "income":
            income = v
        else:
            out.append(f"unknown key {k!r} (the plugin ignores it)")
    if "name" not in block:
        out.append("no name: the meter keeps the donor's word")
    earns = False
    if income is not None and not isinstance(income, dict):
        out.append("income must be an object")
        income = None
    for k, v in (income or {}).items():
        if k.startswith("_"):
            continue
        if k in ("kill", "loss"):
            if not isinstance(v, dict):
                out.append(f"income.{k} must be an object")
                continue
            for kind, n in v.items():
                if kind not in RESOURCE_KINDS:
                    out.append(f"income.{k}.{kind}: unknown kind (one of {', '.join(RESOURCE_KINDS)})")
                else:
                    amount(f"income.{k}.{kind}", n)
                    earns |= num(n) and n > 0
        elif k == "time":
            if not isinstance(v, dict):
                out.append("income.time must be an object")
                continue
            for tk, tv in v.items():
                if tk.startswith("_"):
                    continue
                if tk == "perMinute":
                    amount("income.time.perMinute", tv, big * 2)
                    earns |= num(tv) and tv > 0
                elif tk == "perStructure":
                    if not isinstance(tv, dict):
                        out.append("income.time.perStructure must be an object")
                        continue
                    stems = [s for s in (stem_of(t) for t in structures or []) if s]
                    for stem, n in tv.items():
                        if stem.startswith("_") or stem.startswith("<"):
                            continue
                        amount(f"income.time.perStructure.{stem}", n)
                        earns |= num(n) and n > 0
                        if structures is not None and not any(s.startswith(stem.lower()) for s in stems):
                            out.append(f"income.time.perStructure.{stem}: no building twin's stem starts with it "
                                       f"(a stem is the id after bdg_<pack>_, e.g. {', '.join(sorted({s.split('_')[0] for s in stems})[:8])})")
                else:
                    out.append(f"income.time.{tk}: unknown key")
        elif k == "damage":
            if not isinstance(v, dict):
                out.append("income.damage must be an object ({\"per1000\": n})")
                continue
            for dk, dv in v.items():
                if dk == "per1000":
                    amount("income.damage.per1000", dv)
                    earns |= num(dv) and dv > 0
                elif not dk.startswith("_"):
                    out.append(f"income.damage.{dk}: unknown key")
        elif k == "capture":
            amount("income.capture", v)
            earns |= num(v) and v > 0
        else:
            out.append(f"income.{k}: unknown key (kill, loss, time, damage, capture)")
    if block.get("donorIncome") is False and not earns:
        out.append("donorIncome is false and the rule earns nothing: the slot only gets what the donor's data grants (a banner, an ability)")
    return out


def main():
    argv = sys.argv[1:]
    opt = {}
    for k in ("--dump", "--twins", "--wargear", "--runs"):
        if k in argv:
            i = argv.index(k)
            opt[k] = os.path.expanduser(argv[i + 1])
            del argv[i:i + 2]
    if not argv:
        sys.exit(__doc__)
    repo = os.path.abspath(os.path.expanduser(argv[0]))
    pd = os.path.join(repo, "pack")
    pack = load_jsonc(os.path.join(pd, "pack.json"))
    pid, donor = pack["id"], pack["donor"]
    word = WORD.get(donor, "?")
    mapping = load_jsonc(os.path.join(pd, "mapping.json")) if os.path.exists(os.path.join(pd, "mapping.json")) else {}
    models, units = mapping.get("models", {}), mapping.get("units", {})
    keys = Keys(units)
    roots = [opt["--runs"]] if "--runs" in opt else []
    roots += [os.path.join(HERE, "..", "out", "runs"), os.path.join(HERE, "..", "..", "dow4-factions", "out", "runs")]
    dump = opt.get("--dump") or newest(roots, f"dump_{donor}.txt")
    twins_file = opt.get("--twins") or newest(roots, f"twins_{pid}.tsv")
    print(f"pack {pid} ({pack.get('name')}) on {donor}: {len(models)} models, {len(units)} keys")
    print(f"  donor dump: {os.path.relpath(dump) if dump else 'none found (run the game once with DumpFaction=' + donor + ')'}")
    print(f"  twin list:  {os.path.relpath(twins_file) if twins_file else 'none found (run the game once with Census=true and the pack in a slot)'}")
    summary = {}
    used_keys = set()

    # 1. donor puppets without a model
    donor_models, donor_structures = read_dump(dump, word) if dump else ({}, [])
    twins = read_twins(twins_file) if twins_file else []
    structures = sorted(t for kind, _d, t in twins if kind == "structure")
    if not twins_file:  # without a twin list the donor's buildings from the dump, spelled as the pack's twins
        structures = sorted(d.replace(f"_{word}_", f"_{pid}_", 1) for d in donor_structures)
    if dump:
        bare, side, removed = [], [], []
        try:
            cuts = load_jsonc(os.path.join(pd, "units.json")).get("dropUnits", [])
        except (OSError, ValueError):
            cuts = []  # section 6 reports malformed units.json
        if not isinstance(cuts, list):
            cuts = []
        for ident in sorted(donor_models):
            hit = keys.resolve(ident)
            if hit:
                used_keys.add(hit[0][1])
                continue
            us = donor_models[ident]
            line = f"{ident}   <- {', '.join(us[:3])}" + (f" +{len(us) - 3} more" if len(us) > 3 else "")
            # Report explicitly dropped production options separately, never hide a second live default.
            defaults = [u for u in us if u.endswith("_default")]
            if defaults and all(u in cuts for u in defaults):
                removed.append(line)
            else:
                (side if side_show(us) else bare).append(line)
        if removed:
            section("Donor models with all default production options dropped (verify in game)", removed)
        section("1a. donor unit models no key matches", bare, f"of {len(donor_models)} model identifiers in the dump")
        section("1b. the same, used only by test dummies and Last Stand copies", side)
        summary["unit models without key"] = len(bare)
        summary["(dummies/Last Stand)"] = len(side)
    else:
        print("\n1a. donor unit models no key matches: not checked (no donor dump)")
        summary["unit models without key"] = "n/a"
    if structures:
        bare = []
        for t in structures:
            hit = keys.resolve(t)
            if hit:
                used_keys.add(hit[0][1])
            else:
                bare.append(t)
        section("1c. building twins no key matches", bare,
                f"of {len(structures)} structures in the {'twin list' if twins_file else 'donor dump'}")
        summary["buildings without key"] = len(bare)
    else:
        print("\n1c. building twins no key matches: not checked (no twin list and no donor dump)")
        summary["buildings without key"] = "n/a"

    # 2. keys that match nothing, keys to undefined models, unused models
    # what each kind of key can match: donor model ids, donor unit ids (mod_<word>_*), the pack's spelling of both
    # (clone models are md_<pack>_<name>), building twins
    stripped = {Keys.strip(i).lower() for i in donor_models}
    stripped |= {Keys.strip(i[4:]).lower() for i in stripped if i.startswith("tls_")}
    donor_units = {u.lower() for us in donor_models.values() for u in us} | {d.lower() for kind, d, _t in twins if kind == "unit"}
    twin_units = {t.lower() for kind, _d, t in twins if kind == "unit"}
    universe = set(stripped) | donor_units | twin_units | {s.lower() for s in structures}
    universe |= {i.replace(f"{word}_", f"{pid}_", 1) for i in stripped if i.startswith(f"{word}_")}
    universe |= {t[len("unit_"):] for t in twin_units if t.startswith("unit_")}
    # a units.json clone of a vehicle with an escort names the escort's puppets md_<stem>_escort (plugin/Units.cs)
    universe |= {t[len("unit_"):] + "_escort" for t in twin_units if t.startswith("unit_")}
    universe |= {Keys.strip(i[4:]).lower() for i in list(universe) if i.startswith("tls_")}
    upath = os.path.join(pd, "units.json")
    try:
        leaders = load_jsonc(upath).get("leaders", {}) if os.path.exists(upath) else {}
    except ValueError:
        leaders = {}  # said in section 6
    universe |= {f"{pid}_{e['figure']}" for e in leaders.values() if isinstance(e, dict) and isinstance(e.get("figure"), str)}
    dead, dead_mod, unchecked = [], [], 0
    # a drop pod is two objects, the falling one has the same id in every pack (plugin/Pods.cs)
    universe |= {"deploy_spm_droppod", "deploy_spm_droppod_deathwindmissile"}
    pod = [units[k] for k in units if k.lower().startswith(f"bdg_{pid}_droppod")]
    half = [] if not pod or any(k.lower().startswith("deploy_spm_droppod") for k in units) else pod
    section("2e. a drop pod that falls as the game's own and only then becomes the pack's (give \"deploy_spm_droppod*\" the model too)", half)
    summary["pods falling as the game's"] = len(half)
    for key in units:
        k = key.rstrip("*").lower()
        building = k.startswith("bdg_") or k.startswith("tls_bdg_")
        if (building and not structures) or (not building and not dump):
            unchecked += 1
            continue
        hit = any(i.startswith(k) for i in universe) if key.endswith("*") else k in universe
        if hit:
            continue
        (dead_mod if k.startswith(f"mod_{word}_") or k.startswith(f"{pid}_") else dead).append(f"{key} -> {units[key]}")
    section("2a. keys that match no donor model or building", dead,
            f"{unchecked} keys not checked for lack of a dump or twin list" if unchecked else "")
    section(f"2b. secondary keys (mod_{word}_*, {pid}_*) that match nothing", dead_mod,
            "harmless: draft_art.py writes three spellings per donor stem")
    # "none" is the plugin's own model name: the puppet is hidden and nothing is drawn (plugin/Mapping.cs NoneName)
    undefined = sorted({f"{k} -> {v}" for k, v in units.items() if v not in models and str(v).lower() != "none"})
    section("2c. keys naming a model that mapping.json does not define", undefined)
    unused = sorted(m for m in models if m not in set(units.values()))
    section("2d. models no key uses", unused)
    cards = mapping.get("cards", {})
    if cards:
        section('2e. "cards" entries naming a model that mapping.json does not define',
                sorted(f"{k} -> {v}" for k, v in cards.items() if v not in models), f"of {len(cards)} entries")
    walkers = sorted(m for m, v in models.items() if v.get("move") and "moveSpeed" not in v)
    section('2f. models with a move clip and no "moveSpeed" (measure it: tools/leg_speed.py)', walkers, f"of {sum(bool(v.get('move')) for v in models.values())} with one")
    summary["models without moveSpeed"] = len(walkers)
    summary["dead keys"] = len(dead) if (dump or twins_file) else "n/a"
    summary["keys to undefined models"] = len(undefined)
    summary["unused models"] = len(unused)

    # 3. commander cards
    bad = [f"{h.get('id')}: card {h.get('card')!r}" for h in pack.get("heroes", []) if h.get("card") not in models]
    section("3. commanders whose card is not a model name", bad, f"of {len(pack.get('heroes', []))} commanders")
    summary["bad cards"] = len(bad)
    # "primarch": true takes a hero off the lobby's list (Lobby.cs)
    marked = [h.get("id") for h in pack.get("heroes", []) if h.get("primarch") is True]
    bad = [f"{h.get('id')}: \"primarch\" is {h['primarch']!r}, not true or false" for h in pack.get("heroes", []) if not isinstance(h.get("primarch", False), bool)]
    if marked and len(marked) == len(pack["heroes"]):
        bad.append("every hero is a primarch: the lobby has no commander to offer, the plugin does not load the pack")
    section("3b. primarch marks", bad, f"of {len(marked)} marked ({', '.join(marked) or 'none'})")
    summary["bad primarch marks"] = len(bad)

    # 4. voice sets
    vpath, spath = os.path.join(pd, "voices.json"), os.path.join(pd, "sources.json")
    if pack.get("localArt") == "retribution":
        print("\n4. voices: local only; check with pack_dow2_voices.py --check")
        summary["voice sets not found"] = "n/a (local)"
    elif os.path.exists(vpath) and os.path.exists(spath):
        voices, src = load_jsonc(vpath), load_jsonc(spath)
        names = pack_audio.wanted(voices)
        _files, seen = pack_audio.find(src.get("speech", src["race"]), names, names)
        if not seen:
            print(f"\n4. voice sets not found: not checked (no speech folder for {src.get('speech', src['race'])!r} "
                  "under SPEECH_ROOTS / DOWROOT)")
            summary["voice sets not found"] = "n/a"
        elif names - seen and not os.environ.get("SPEECH_ROOTS", "").strip(":"):
            # the base game's speech is only found through SPEECH_ROOTS: without it a missing set says nothing
            print(f"\n4. voice sets not found: not checked, speech root not set ({len(names - seen)} of {len(names)} "
                  "sets are not in the mod's own folders; set SPEECH_ROOTS=<unpacked speech archives> to check them)")
            summary["voice sets not found"] = "n/a (speech root not set)"
        else:
            section("4. voice sets not found", sorted(names - seen), f"of {len(names)} named in voices.json")
            summary["voice sets not found"] = len(names - seen)
        silent = sorted(k for k, v in voices.get("ids", {}).items() if v == [])
        if silent:
            print(f"   silent by an empty list: {' '.join(silent)}")
    else:
        print("\n4. voice sets not found: not checked (no voices.json or sources.json)")
        summary["voice sets not found"] = "n/a"

    # 5. names.json prefixes
    npath = os.path.join(pd, "names.json")
    prefixes = load_jsonc(npath).get("prefixes", {}) if os.path.exists(npath) else {}
    if twins_file:
        # the plugin matches a prefix against "<twin id>_name" and, for abilities, "<twin id>_title"
        named = [t.lower() + s for _k, _d, t in twins for s in ("_name", "_title")]
        # ... and against texts that belong to no item of their own (a buff's tooltip), known from the text dump when there is one
        import text_check
        dump, word = text_check.default_texts(), text_check.INFIX.get(donor)
        for k in text_check.read_texts(dump) if dump and word else ():
            if f"_{word}_" in k and k.endswith(("_name", "_title")):
                named.append(re.sub("^tooltip_", "", k.lower()).replace(f"_{word}_", f"_{pid}_"))
        dead = sorted(f"{p} -> {v}" for p, v in prefixes.items() if not any(n.startswith(p.lower()) for n in named))
        section("5. names.json prefixes that match no twin id", dead, f"of {len(prefixes)} prefixes, {len(twins)} twins")
        summary["dead name prefixes"] = len(dead)
    else:
        print("\n5. names.json prefixes that match no twin id: not checked (no twin list)")
        summary["dead name prefixes"] = "n/a"

    # 6. units.json values
    upath = os.path.join(pd, "units.json")
    if os.path.exists(upath):
        try:
            doc = load_jsonc(upath)
            npath = os.path.join(pd, "names.json")
            texts = load_jsonc(npath) if os.path.exists(npath) else {}
            probs = units_problems(doc, pid) + ability_problems(doc, pid, texts) + leader_problems(doc, pid, texts, units) + list_problems(doc, word)
        except ValueError as e:
            probs = [f"units.json does not parse: {e}"]
        section("6. units.json values the plugin refuses or ignores", probs)
        summary["units.json problems"] = len(probs)
    else:
        print("\n6. units.json values: not checked (no units.json)")
        summary["units.json problems"] = "n/a"

    # 7. pack.json resource block
    if "resource" in pack:
        probs = resource_problems(pack["resource"], donor, structures if structures else None)
        section('7. pack.json "resource" values the plugin refuses, ignores or cannot match', probs,
                "" if structures else "building stems not checked: no twin list and no donor dump")
        summary["resource problems"] = len(probs)
    else:
        print('\n7. pack.json "resource": none (the pack earns and names its donor\'s resource as the donor does)')
        summary["resource problems"] = "n/a"

    # 8. upgrades that put a model into a squad
    wfile = opt.get("--wargear") or newest(roots, f"wargear_{pid}.tsv")
    if wfile:
        probs, n, squads = wargear_problems(wfile)
        section("8. weapon upgrades that still name the game's models", probs, f"of {n} model swaps, {squads} squads offer them; {os.path.relpath(wfile)}")
        summary["upgrades naming stock models"] = len(probs)
    else:
        print("\n8. weapon upgrades that still name the game's models: not checked (no wargear list: run the game once with Census=true and the pack in a slot)")
        summary["upgrades naming stock models"] = "n/a"

    # 9. places in the unit panel
    try:
        rows = panel_places.of_pack(repo)
        wide = panel_places.wide(rows, load_jsonc(npath) if os.path.exists(npath) else {})
        section("9. units with more than five places in the WARGEAR row (drawn smaller)", wide, f"of {len(rows)} units; docs/unit-panel.md")
        summary["units over five places"] = len(wide)
    except ValueError as e:  # said in section 6
        print(f"\n9. units with more than five places in the WARGEAR row: not checked ({e})")
        summary["units over five places"] = "n/a"

    # 10. the Ork meter spells its word with pictures
    if donor == "Ork":
        probs = meter_problems(repo, pack)
        section("10. the resource meter would show the Orks' WAAAGH!", probs)
        summary["meter problems"] = len(probs)

    print(f"\nSUMMARY {pid}: " + ", ".join(f"{k} {v}" for k, v in summary.items()))


if __name__ == "__main__":
    main()