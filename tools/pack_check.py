#!/usr/bin/env python3
"""Check a pack's tables against each other and against what the game reported. No art is needed or read.

    pack_check.py <pack repo> [--dump <dump file>] [--twins <twins file>] [--runs <folder of test runs>]

Reports, each with a count and the list:
  1. donor puppets without a model: model identifiers of the donor's units (from a faction data dump, config key
     DumpFaction=<donor>: the "Models[n].ModelDataIdentifier" / "Vehicles[n].VehicleDataIdentifier" lines) and the
     pack's building twins (from its twin list) that no mapping.json "units" key matches. Keys are applied the way
     the plugin applies them (plugin/Mapping.cs): md_/vehicle_ off, exact key first, then the longest prefix key;
     a tls_ identifier also without its tls_; an identifier ending in _wreck only by a key that names it whole.
  2. mapping.json keys that match nothing the donor has (the stem "infernus": the Infernus squad's puppet is
     spm_intercessor_pyreblaster), keys and "cards" entries naming a model that mapping.json does not define,
     models no key uses.
  3. pack.json commanders whose "card" is not a model name (the picture is cards/<model>.png).
  4. voices.json voice sets that tools/pack_audio.py --list does not find (same folders, same environment:
     SPEECH_ROOTS; when that is not set and sets are missing, it says "speech root not set" instead of listing them).
  5. names.json "prefixes" that match no twin id of the pack (twin list twins_<id>.tsv of a Census run).
  6. units.json values the plugin refuses or ignores: multipliers that are not positive numbers (or far outside
     0.5-2.0), combat keys out of range or of the wrong type (armor/ap whole points -10..10, invuln 0..1, concealed
     0..200 m, aoc 0..5, melee true/false, tag a DamageModelTag name), unknown keys, unit ids without the pack infix.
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
import pack_audio  # noqa: E402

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
MULTIPLIERS = ("squad", "hp", "speed", "damage", "cost", "time")
TAGS = ("LightInfantry", "Infantry", "HeavyInfantry", "LightVehicle", "Vehicle", "HeavyVehicle", "Monster", "Hero", "Structure")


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
        else:
            out.append(f"{where}: unknown key {k!r} (the plugin ignores it)")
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


def main():
    argv = sys.argv[1:]
    opt = {}
    for k in ("--dump", "--twins", "--runs"):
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
        bare, side = [], []
        for ident in sorted(donor_models):
            hit = keys.resolve(ident)
            if hit:
                used_keys.add(hit[0][1])
                continue
            us = donor_models[ident]
            line = f"{ident}   <- {', '.join(us[:3])}" + (f" +{len(us) - 3} more" if len(us) > 3 else "")
            (side if side_show(us) else bare).append(line)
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
    dead, dead_mod, unchecked = [], [], 0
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
    summary["dead keys"] = len(dead) if (dump or twins_file) else "n/a"
    summary["keys to undefined models"] = len(undefined)
    summary["unused models"] = len(unused)

    # 3. commander cards
    bad = [f"{h.get('id')}: card {h.get('card')!r}" for h in pack.get("heroes", []) if h.get("card") not in models]
    section("3. commanders whose card is not a model name", bad, f"of {len(pack.get('heroes', []))} commanders")
    summary["bad cards"] = len(bad)

    # 4. voice sets
    vpath, spath = os.path.join(pd, "voices.json"), os.path.join(pd, "sources.json")
    if os.path.exists(vpath) and os.path.exists(spath):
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
            probs = units_problems(load_jsonc(upath), pid)
        except ValueError as e:
            probs = [f"units.json does not parse: {e}"]
        section("6. units.json values the plugin refuses or ignores", probs)
        summary["units.json problems"] = len(probs)
    else:
        print("\n6. units.json values: not checked (no units.json)")
        summary["units.json problems"] = "n/a"

    print(f"\nSUMMARY {pid}: " + ", ".join(f"{k} {v}" for k, v in summary.items()))


if __name__ == "__main__":
    main()
