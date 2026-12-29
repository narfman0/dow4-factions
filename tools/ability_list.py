#!/usr/bin/env python3
"""The stock game's abilities as a table: what a pack's unit could be given (docs/abilities-plan.md, units.json "abilities").

    tools/ability_list.py [--data <sim_data.json>] [--match <regex>] [--md | --raw]

Reads the extracted data of the dow4-balance repo (private/sim_data.json, made by its tools/extract.py from the game's
files). The words in the "does" column are put together from the numbers and action names, no text of the game is used.
--raw prints all of an ability's data, --md (default) the table. Abilities of the Last Stand (tls) and of single
campaign missions are left out.
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
STAT = {
    "AllDamage": "damage dealt", "IncomingDamageMultiplier": "damage taken", "MotionSpeed": "speed", "FiringRate": "attack rate",
    "ArmorPenetration": "armour penetration", "Armor": "armour", "InvulnerabilitySave": "invulnerable save",
    "InvulnerabilityModifier": "invulnerable save", "XpAccumulationMultiplier": "experience", "HealSpeedMultiplier": "healing",
    "HealAmountMultiplier": "healing", "MaxHealth": "health", "AttackRange": "attack range", "MaxRange": "weapon range",
    "VisionRange": "sight", "AggroWeight": "how much enemies aim at it", "WaaaghGenerationMultiplier": "Waaagh! income",
    "CommandPointsGrantMultiplier": "command points", "MeleeDamageTakenMultiplier": "melee damage taken",
    "RangedDamageTaken": "ranged damage taken", "AccuracyMultiplier": "accuracy", "RetreatDamageModifier": "damage to retreating enemies",
    "InvisibleRange": "stealth (unseen beyond)", "ConcealedRange": "stealth (concealed beyond)", "AnimationSpeed": "animation speed",
    "AbilityCooldownSpeedMultiplier": "cooldown speed", "BuildTimeMultiplier": "build time",
    "ExecutionDamageThresholdModifier": "health below which it hits harder", "ExecutionDamageMultiplier": "damage to weak targets",
    "ArmorOfContemptMultiplierPerKill": "Armour of Contempt per kill", "ArmorOfContemptMultiplierPerModelKill": "Armour of Contempt per model",
    "AttachmentDamageSplit": "share of damage passed to the attached squad", "Damage": "damage dealt",
    "DamageRelativeModifier": "damage dealt", "InvulnerabilitySavePenetration": "save penetration", "MaxAbilityCharges": "ability charges",
}


def num(x):
    return f"{x:g}" if isinstance(x, (int, float)) else str(x)


def walk(o, f):
    if isinstance(o, dict):
        f(o)
        for v in o.values():
            walk(v, f)
    elif isinstance(o, list):
        for v in o:
            walk(v, f)


def buff_text(d, bid):
    b = d["buffs"].get(bid)
    if not b:
        return ""
    out = []
    for x in b.get("Buffs", []):
        stats = x.get("Stat")
        for s in stats if isinstance(stats, list) else [stats]:
            if s not in STAT:
                continue
            if x.get("RelativeModifier"):
                out.append(f"{x['RelativeModifier'] * 100:+.0f} % {STAT[s]}")
            elif x.get("AbsoluteModifier"):
                out.append(f"{STAT[s]} {x['AbsoluteModifier']:+g}")
    common = b.get("Common") or {}
    if "NonStacking" in (common.get("Flags") or []):
        out.append("once only")
    return ", ".join(out)


HAND = {
    "abi_adm_datasmith_protocol_switch": "switches the attached Kastelans between their two protocols",
    "abi_adm_tchnoarchuniq_infoslaveskull": "sends a skull that uncovers the fog and hidden units",
    "abi_adm_skimarshaluniq_hero_reinforcement": "heals the leader and brings members back",
    "abi_com_general_vehicle_reinforcement": "heals by itself out of combat",
    "abi_nec_chronomancuniq_emergencyholo": "invulnerable for a time instead of falling",
    "abi_spm_chaplainuniq_boost_delaydeath": "invulnerable for a time before falling",
    "abi_nec_spyder_buoy_construction": "builds a pylon, the unit is used up",
    "abi_nec_tristalker_weapon_mode_toggle": "switches between two weapon profiles",
    "abi_imp_commander_global_antiork_buff_new": "bonus against Orks (campaign)",
    "abi_nec_chronomancuniq_spawn_canoptek": "makes a Canoptek unit, a better one at a higher level",
    "abi_nec_monolith_stand_still": "holds the Monolith in place",
    "abi_nec_skorpekhlduniq_emergencytp": "teleports home at low health",
    "abi_nec_voiddragonmax_weakened_passive": "part of the Void Dragon",
    "abi_ork_bbosssquiguniq_damagereduction": "less damage from vehicles for Beast Snaggas, Squighogs and Bomb Squigs",
    "abi_spm_chflibruniq_attach_buff": "resists psychic attacks and status effects",
    "abi_spm_chflibruniq_attach_buff_defensive": "part of the Librarian, not read further",
    "abi_spm_phoboscptuniq_bomb_plant": "plants a hidden mine",
    "abi_spm_termcptuniq_aoc_hiddenactive": "part of the Captain, not read further",
    "abi_spm_termcptuniq_cannon_attack_switch_toggle": "stands still, more ranged damage, until switched off",
    "abi_spm_termcptuniq_emergencyreserve": "teleports to the reserve after a time",
    "abi_spm_general_grenade_throw": "throws a grenade, frag or krak by target",
    "abi_spm_termcptuniq_aoc_onhit_new": "Armour of Contempt for melee hits",
}


def does(d, a):
    if "matterabsorption" in a["_id"]:
        return "drains vehicles nearby and heals by it"
    if a["_id"] in HAND:
        return HAND[a["_id"]]
    if a["_id"].endswith("attach_character"):
        return "joins a squad"
    if "_retreat" in a["_id"] and a.get("$class", "").startswith("Retreat"):
        return "runs back to a production building"
    if a.get("$class", "").startswith("TriggerWeapon"):
        return "fires a special weapon of its unit once"
    if a.get("$class", "").startswith("Charge") and not a.get("SelfDestructOnCharge"):
        return "runs at the target and hits it"
    out = []
    if a.get("MultipleComponentBasedBuffData"):
        out.append(buff_text(d, a["MultipleComponentBasedBuffData"]))
    if a.get("AidBehaviour"):
        per = f"{num(a.get('AidAmount', 0))} per {num(a.get('AidPeriod', 0))} s"
        out.append({"RestoreHealth": f"heals {per}", "SpawnModels": f"brings lost members back, one per {num(a.get('SpawnInterval', 0))} s"}
                   .get(a["AidBehaviour"], a["AidBehaviour"]))
    if a.get("SelfDestructOnCharge"):
        out.append("runs at the target and blows up")

    def see(o):
        t = (o.get("$type") or "").replace("ActionConfigData", "")
        if t == "CreateBuff":
            who = {"Own": "own units", "Enemies": "enemies"}.get(o.get("BuffBattleSlotTarget"), "")
            for_ = f" {num(o['BuffDuration'])} s" if 0 < o.get("BuffDuration", 0) < 1e6 else ""
            out.append(f"{who}{for_}: {buff_text(d, o.get('MultipleComponentBasedBuffData'))}".strip())
        elif t == "CreateAreaOfEffect":
            e = d["areas"].get(o.get("AoeData")) or {}
            e = {k.lower(): v for k, v in e.items()}
            out.append(f"area damage {num(e.get('blastdamage', '?'))}, radius {num(e.get('impactradius', '?'))}" +
                       (f", vehicles stopped {num(e.get('disableduration'))} s" if e.get("disablesvehicles") else ""))
        elif t in ("SpawnProjectile", "SpawnProjectilesRandomly"):
            p = {k.lower(): v for k, v in (d["projectiles"].get(o.get("Projectile")) or {}).items()}
            hit, blast = p.get("impactdamage") or 0, p.get("blastdamage") or 0
            out.append(f"projectile: {num(hit)} on the target, {num(blast)} around it")
        elif t in ("SpawnUnit", "SpawnUnitWithAbility"):
            out.append(f"makes {o.get('UnitData')}")
        elif t == "HealUnit":
            out.append(f"heals {num(o.get('Amount', 0))}")
        elif t == "DamageTarget":
            out.append(f"{num(o.get('Damage', 0))} damage" + (" to itself" if a.get("TargetType") == "Self" and a.get("MultipleComponentBasedBuffData") else ""))
        elif t == "SetUnitUncontrollable" and o.get("Uncontrollable"):
            out.append("not controllable meanwhile")
        elif t == "SetUnitInvulnerable" and o.get("Invulnerable"):
            out.append("invulnerable meanwhile")
        elif t == "CreateShieldingArea":
            out.append("dome that stops ranged fire")
        elif t == "CreateForce":
            out.append("throws enemies back")
        elif t == "RefillArmorOfContempt":
            out.append("refills Armour of Contempt")
        elif t == "MoveAbilityStepData":
            out.append("teleports" if o.get("Teleport") else "moves there")
    walk({k: v for k, v in a.items() if k != "MultipleComponentBasedBuffData"}, see)
    seen = []
    for x in out:
        if x and x not in seen:
            seen.append(x)
    return "; ".join(seen)


def give(a, cls):
    """What a unit needs to be given this ability."""
    if cls.startswith("TriggerWeapon"):
        return "its weapon"
    if a.get("ApplicationTarget") == "OnlyAttached" or "attach_character" in a["_id"]:
        return "an attached squad"
    if cls.startswith("Retreat") or re.search(r"reinforcement|retreat$", a["_id"]):
        return "has it"
    return "nothing"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--data", default=os.path.join(HERE, "..", "..", "dow4-balance", "private", "sim_data.json"))
    ap.add_argument("--match", default="")
    ap.add_argument("--raw", action="store_true")
    ap.add_argument("--md", action="store_true")
    o = ap.parse_args()
    d = json.load(open(o.data))
    rows = {}
    for k, a in sorted(d["abilities"].items()):
        if not a or not k.startswith("abi_") or re.search(r"tls|_c\d\dm\d\d|TEST|_dummy|campaign", k) or not re.search(o.match, k):
            continue
        if o.raw:
            print(k, json.dumps(a, indent=1))
            continue
        a = dict(a, _id=k)
        cls = a.get("$class", "").replace("AbilityData", "")
        reach = a.get("Radius") or a.get("Range")
        n = [f"cd {num(a['Cooldown'])}" if a.get("Cooldown") else "", f"reach {num(reach)}" if reach else "",
             f"lasts {num(a.get('Duration') or a.get('ActiveDuration'))}" if (a.get("Duration") or a.get("ActiveDuration") or -1) > 0 else ""]
        rows.setdefault(k.split("_")[1], []).append(
            f"| `{k}` | {cls}{'' if a.get('Execution') == 'Active' else ', passive'} | {does(d, a) or '-'} | {', '.join(x for x in n if x) or '-'} | "
            f"{a.get('AutoAbilityInfo') or '-'} | {give(a, a.get('$class', ''))} |")
    title = {"adm": "Adeptus Mechanicus", "com": "Shared", "imp": "Astra Militarum (campaign)", "nec": "Necrons", "ork": "Orks", "spm": "Space Marines"}
    for f, r in rows.items():
        print(f"\n### {title.get(f, f)} ({len(r)})\n\n| Ability | Kind | Does | Numbers | Computer player | Needs |\n|---|---|---|---|---|---|")
        print("\n".join(r))


if __name__ == "__main__":
    main()
