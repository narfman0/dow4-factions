#!/usr/bin/env python3
"""What suits each late army of a pack's computer player: squad upgrades, research and stratagems (docs/ai/README.md).

    tools/ai_late.py <pack repository>...           writes "wargear", "research" and "stratagems" into pack/ai.json
    tools/ai_late.py --show <pack repository>...    only prints them

Worked out from the army lists in that file: how much of the army's worth is in the squads something helps. An upgrade belongs to a squad, a research
helps the squads its data names (tags of the game), a stratagem brings or helps certain squads. Written into the file, not decided in the match, so that
it can be read and changed by hand; run it again after changing the lists.
Needs dow4-balance beside this repository with its private/ files made from your own copy of the game (economy.json, sim_data.json).
"""
import collections, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BAL = os.environ.get("DOW4_BALANCE") or os.path.join(HERE, "../../dow4-balance")

# research: (which squads, how much it does for them). Which = tags (any of them) or parts of unit names; "*" = every squad. What a research does is
# in the game's data; how much one kind counts beside another is a judgement: 10 % health or damage = 1.
TAGS = {
    "res_spm_startingunits_armor_1": ("Set_StarterUnits Set_StarterUnits2", 1.5), "res_spm_conquerspeed_1": ("*", .6), "res_spm_stealth_strength_1": ("Set_VanguardUnits", .8),
    "res_spm_vanguard_armor_1": ("Set_VanguardUnits", 1), "res_spm_productionspeed_prod1": ("~infiltrat ~intercessor ~asintercessor ~infernus", .7),
    "res_spm_advancedprod_damage_1": ("Set_HallOfHeroesUnits", 1.5), "res_spm_aoc_boost_1": ("Type_Infantry Type_HeavyInfantry", .5), "res_spm_production2_productionspeed_terminator": ("~terminator", .7),
    "res_spm_production3_xp_buff_1": ("Set_HallOfHeroesUnits", .4), "res_spm_outrider_meleedamage_1": ("~outrider", 1.5), "res_spm_tank_invulsave_1": ("Set_HeavyVehicles", 1.7),
    "res_spm_vehicle_listeningpost_toughness_1": ("Type_Vehicle Type_Walker Type_Bike", 1), "res_spm_walker_toughness_1": ("Type_Walker", 1.5),
    "res_spm_veterancy_production2_1": ("~outrider ~dreadnought ~gladiator ~repulsor", 1.2),
    "res_spm_veterancy_common_1": ("~infiltrat ~intercessor ~asintercessor ~eliminator ~invictor ~bladeguard ~eradic ~terminator", 1), "res_spm_resistance_meleedamage_1": ("*", .9),
    "res_spm_reservespeed_skipmarker_1": ("*", .2), "res_spm_reserve_slots_1": ("*", .15), "res_spm_redeployment_slots_1": ("*", .1),
    "res_ork_choppa_toughness_1": ("Set_EarlyChoppas", 2), "res_ork_shoota_strength_1": ("Set_EarlyShootas", 2.5), "res_ork_productionspeed_prod1_all_1": ("~choppaboy ~shootaboy ~stormboy ~flashgitz ~meganob ~mekboy", .7),
    "res_ork_unitcostreduction_prod1_advanced_1": ("Set_AdvancedBoyUnits", 2), "res_ork_veterancy_basicboys_1": ("~choppaboy ~shootaboy", 1.2),
    "res_ork_boost_meleedamage_1": ("~choppaboy ~stormboy ~meganob ~beastboy ~squighog ~deffdread", 1.5), "res_ork_boost_waaagh_1": ("*", .5), "res_ork_boost_xp_1": ("*", .3),
    "res_ork_productionspeed_overall_1": ("*", .4), "res_ork_turrets_damage_1": ("*", .1), "res_ork_beastsnaggas_ap_1": ("Set_SquigUnits", 1.5),
    "res_ork_boost_infantry_armor_1": ("Type_Infantry", 1), "res_ork_squigrider_conquerspeed_1": ("Type_Cavalry", .6), "res_ork_unitcostreduction_prod2_1": ("~beastboy ~squighog ~bombsquig ~wurrboy", 2),
    "res_ork_construction_price_reduced_1": ("Set_HeavyVehicles", 1.5), "res_ork_gunwagon_health_1": ("Set_HeavyVehicles", 3), "res_ork_mekvehicles_armor_1": ("Type_Vehicle Type_Walker Type_Flying", 1.5),
    "res_ork_selfheal_vehicle_1": ("Type_Vehicle", 1),
    "res_adm_hq_damage_cult": ("Set_Cult", 1), "res_adm_hq_damage_skitarii": ("Set_Skitarii", 1), "res_adm_production2_electropriest_buff": ("~electropriest", 2.5),
    "res_adm_moremodels_electropriest_upgrade2": ("~electropriest", 1.5), "res_adm_moremodels_kastelan_upgrade1": ("~kastelan", 3), "res_adm_moremodels_kastelan_upgrade2": ("~kastelan", 2.9),
    "res_adm_production2_moremodels_upgrade1": ("Set_Kataphron", 3), "res_adm_production2_moremodels_upgrade2": ("Set_Kataphron", 2.9), "res_adm_veterancy_production2": ("Set_Kataphron ~electropriest ~kastelan", 1),
    "res_adm_garrisoned_buff": ("Type_Infantry", .1), "res_adm_moremodels_sicarian_upgrade1": ("~sicarian", 2.5), "res_adm_moremodels_sicarian_upgrade2": ("~sicarian", 2.4),
    "res_adm_production1_ironstrider_buff": ("~ironstrider", 3), "res_adm_production1_moremodels_upgrade1": ("~skiranger ~skivanguard", 3), "res_adm_production1_moremodels_upgrade2": ("~skiranger ~skivanguard", 2.9),
    "res_adm_selfrepair_vehicle": ("Set_HeavyVehicles", 1), "res_adm_tank_damage": ("Set_HeavyVehicles", 1.5), "res_adm_upkeep_decrease": ("*", 1), "res_adm_selfrepair_basebuilding": ("*", .1),
    "res_adm_datasmith_free_1": ("*", 5), "res_adm_datasmith_free_2": ("*", .15), "res_adm_datasmith_free_3": ("*", .1), "res_adm_fortification_price_reduction": ("*", .35), "res_adm_noovision_range": ("*", .05)}
# stratagems: (which squads they suit, how well). Only the common ones: the others come with a commander of the game's own factions, which no pack has, or
# belong to the campaign. The game's own bombardment or drop is used by the game itself; listed first, it is saved for.
STRAT = {
    "strat_spm_buff_veterancy": ("Set_HallOfHeroesUnits Set_HeavyVehicles", .75), "strat_spm_attack_orbitalbeam": ("~eliminator ~repulsor ~gladiator", 1.1),
    "strat_adm_buff_shroud": ("Type_Infantry Type_HeavyInfantry", 1), "strat_adm_attack_radbombard": ("~skorpius ~katabreach ~katadestroy", 1.3),
    "strat_ork_buff_bannerovercharge": ("~choppaboy ~stormboy ~squighog ~beastboy ~deffdread", 1), "strat_ork_attack_bombsquig": ("~bombsquig ~wurrboy Set_EarlyShootas", 1),
    "strat_ork_attack_rokdrop": ("Set_EarlyChoppas ~meganob", .9)}


def army(a, late, units, base):
    """Share of the army's worth per donor unit: in the phases of this late army, and in the ones before."""
    out = []
    for phases in (range(0, a.get("lateFrom", 4)), range(a.get("lateFrom", 4), 7)):
        c = collections.Counter()
        for i in phases:
            w = dict(a["phases"][i]); w.update(a["late"][late] if i >= a.get("lateFrom", 4) else {}); total = sum(w.values())
            for l, x in w.items():
                for u, n in a["lists"][l]["units"].items():
                    d = base.get(u, u); n = n[0] if isinstance(n, list) else n; c[d] += x / total * n * max(1, units.get(d, {}).get("RatingForSkirmish") or 5)
        t = sum(c.values()); out.append({u: v / t for u, v in c.items()})
    return out


def helped(which, share, tags):
    names = [w[1:] for w in which.split() if w[0] == "~"]; sets = {w for w in which.split() if w[0] != "~"}
    return sum(v for u, v in share.items() if which == "*" or sets & tags[u] or any(re.search(r"_%s(_|rdm|exec|$)" % n, u) or "_" + n in u for n in names))


def lenient(file):
    """A pack's tables may have // lines and commas before a closing bracket, as the plugin reads them."""
    t = re.sub(r"(?m)^\s*//.*$|(?<=[,{\[])\s*//.*$", "", open(file).read()); return json.loads(re.sub(r",(\s*[}\]])", r"\1", t))


def main():
    show = "--show" in sys.argv; E = json.load(open(BAL + "/private/economy.json")); units = json.load(open(BAL + "/private/sim_data.json"))["units"]
    tags = collections.defaultdict(set, {u: set(re.findall(r"(?:Set|Type)_\w+", json.dumps(d))) for u, d in units.items()})
    for repo in [x for x in sys.argv[1:] if x != "--show"]:
        file = repo + "/pack/ai.json"; text = open(file).read(); a = json.loads(text); p = lenient(repo + "/pack/pack.json")
        u = lenient(repo + "/pack/units.json")
        d = {"SpaceMarine": "spm", "Ork": "ork", "AdeptusMechanicus": "adm"}[p["donor"]]; base = {k: v["donor"] for k, v in (u.get("extra") or {}).items()}
        for x in u.get("units", []): base[x["id"]] = x["donor"]
        gone = json.dumps(u.get("drop", [])) + json.dumps(u.get("dropResearch", []))
        ups = {}                                                              # upgrade -> the squads it is for: the ones the game's computer player buys
        for name, ph in E["phases"].items():
            if f"gp_{d}_" in name:
                for x in ph["RequiredUnitUpgrades"] + [y["Option"] for y in ph["OptionalUnitUpgrades"]]: ups[x] = re.sub(r"sgt$", "", x.split("_")[2])
        own = {x.get("by") for x in (u.get("abilities") or {}).values() if isinstance(x, dict)}
        W, R, T = {}, {}, {}
        for late in a["late"]:
            early, share = army(a, late, units, base); both = {k: .35 * early.get(k, 0) + .65 * share.get(k, 0) for k in {**early, **share}}
            # "boy": the Orks' nob is for both kinds of boy; a commander's equipment is left to the game's own order
            v = {x: helped("~choppaboy ~shootaboy" if s == "boy" else "~" + s, share, tags) * (1.5 if x in own else 1) for x, s in ups.items() if "uniq" not in x and x not in gone}
            order = sorted(v, key=lambda x: (-v[x], x)); W[late] = [x for x in order if v[x] >= .05] or [x for x in order if v[x] > 0][:6]
            v = {x: helped(w, both, tags) * k for x, (w, k) in TAGS.items() if f"res_{d}_" in x and x not in gone}
            R[late] = [x for x in sorted(v, key=lambda x: (-v[x], x)) if v[x] >= .03]
            v = {x: helped(w, share, tags) * k for x, (w, k) in STRAT.items() if f"strat_{d}_" in x and x not in gone}
            T[late] = sorted(v, key=lambda x: (-v[x], x))
            if show: print(p["id"], late, "\n  squads", ", ".join(f"{k.split('_')[2]} {100 * x:.0f}" for k, x in sorted(share.items(), key=lambda x: -x[1])[:7]), "\n  wargear", " ".join(x[8:] for x in W[late]), "\n  research", " ".join(x[8:] for x in R[late][:9]), "\n  stratagems", " ".join(x[10:] for x in T[late]))
        if show: continue
        # the three tables stand at the end of the file, the rest is left as it was written
        text = re.sub(r',\s*"wargear": \{.*$', "", text.rstrip()[:-1].rstrip(), flags=re.S)
        for k, v in (("wargear", W), ("research", R), ("stratagems", T)):
            text += f',\n  "{k}": {{\n' + ",\n".join(f"    {json.dumps(l)}: {json.dumps(x)}" for l, x in v.items()) + "\n  }"
        open(file, "w").write(text + "\n}\n"); print(p["id"], "written")


if __name__ == "__main__": main()
