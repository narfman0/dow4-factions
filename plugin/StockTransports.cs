using System;
using System.Collections.Generic;
using KingArt.BattleLib.BattlePlan;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Upgrades;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// Transports of the game's own factions ([General] StockTransports): the Space Marines' Repulsor Executioner carries one squad, the Orks'
    /// Gunwagon two. Transports.cs does the work, as for a pack; here is only what a pack gets from its tables and its twins.
    ///
    /// A pack's units are copies under ids of their own, so a button can be put on them for good. These are the game's units, which every other
    /// battle uses too: the button's place is put into the simulation's list of their upgrade slots when a battle begins and taken out again
    /// before the next one, along with the ability and the upgrade behind it. A battle in which this does not count finds the game's data as it
    /// was: an online match without packs (every client has to have the same data), campaign, crusade, Last Stand.
    ///
    /// Each side is a Pack that is in no list: the ability rules, prices and tables are written for packs.
    /// </summary>
    internal static class StockTransports
    {
        /// <summary>[General] StockTransports. Units in a saved game that have the button keep it, whatever this says.</summary>
        internal static bool On = true;
        /// <summary>[Test] StockTransportsFirst: everything is put in and taken out once before the battle: does that leave a trace?</summary>
        internal static bool TestFirst;

        static readonly List<Pack> Sides = new List<Pack>
        {
            Side("stockspm", Faction.SpaceMarine, "_spm_", new[] { ("unit_spm_repulsorexec", 1) }, new[] { "unit_spm_outrider" }),
            // cavalry and beasts, the game calls some of them infantry; the Bomb Squigs too
            Side("stockork", Faction.Ork, "_ork_", new[] { ("unit_ork_gunwagon", 2) }, new[] { "unit_ork_squighogboy", "unit_ork_bbosssquiguniq", "unit_ork_alphasquiguniq", "unit_ork_deffkopta", "unit_ork_bombsquig", "unit_ork_wurrboyjaw" }),
        };

        static Pack Side(string id, Faction faction, string infix, (string prefix, int squads)[] carry, string[] never)
        {
            var p = new Pack { Id = id, Name = faction.ToString(), Donor = faction, DonorInfix = infix, Infix = "_" + id + "_", Carries = true };
            foreach (var (prefix, squads) in carry) p.StatRules.Add((prefix, new Units.Spec { Room = squads }));
            foreach (var prefix in never) p.StatRules.Add((prefix, new Units.Spec { Boards = false }));
            Transports.AddRule(p);
            Transports.AddTexts(p);
            return p;
        }

        static readonly Dictionary<int, Pack> BySlot = new Dictionary<int, Pack>();

        /// <summary>The stock side of a slot that plays no pack, in a battle in which this counts.</summary>
        internal static Pack ForSlot(int slot) => BySlot.TryGetValue(slot, out var p) ? p : null;

        internal static bool Any => BySlot.Count > 0;

        /// <summary>The texts of the button.</summary>
        internal static bool Text(string key, out string text)
        {
            text = null;
            if (key.IndexOf("_stock", StringComparison.OrdinalIgnoreCase) < 0) return false;
            foreach (var p in Sides)
                if (p.Names.TryGetValue(key, out text)) return true;
            return false;
        }

        // ------------------------------------------------------------------------------------------ the game's tables

        static readonly List<Action> Undos = new List<Action>();

        /// <summary>Game.SetupBattle, before anything is copied from the game's units: they are the game's again.</summary>
        internal static void Undo()
        {
            BySlot.Clear();
            if (Undos.Count == 0) return;
            for (int i = Undos.Count - 1; i >= 0; i--)
            {
                try
                {
                    Undos[i]();
                }
                catch (Exception e)
                {
                    Plugin.Note("stock transports: could not be taken back: " + e);
                }
            }

            Undos.Clear();
            Plugin.Note("stock transports: the game's units are as they were");
        }

        /// <summary>Is this a skirmish? Its scenario is one and it is not played as part of something else.</summary>
        static bool Skirmish(ScenarioConfig scenario, BattlePlanConfig plan, BattleSetup setup, out string why)
        {
            const ScenarioModes other = ScenarioModes.Campaign | ScenarioModes.Crusade | ScenarioModes.TheLastStand;
            var type = scenario?.ScenarioType ?? ScenarioModes.None;
            var modes = setup?.ScenarioModes ?? ScenarioModes.None;
            bool crusade = plan?.Data?.IsCrusadeMission ?? false;
            why = $"scenario {type}, played as {modes}{(crusade ? ", a crusade's mission" : "")}";
            return (type & ScenarioModes.Skirmish) != 0 && !crusade && ((modes & other) == 0 || (modes & ScenarioModes.Skirmish) != 0);
        }

        /// <summary>
        /// Game.SetupBattle, after the packs are on their slots. Online only in a battle with packs: then every client has this plugin, and
        /// the players' plugins compare this setting (Plugin.TestSettings).
        /// </summary>
        internal static void Begin(ScenarioConfig scenario, BattlePlanConfig plan, BattleSetup setup, bool savegame)
        {
            try
            {
                var slots = setup?.Slots;
                if (TestFirst)
                {
                    TestFirst = false;
                    foreach (var p in Sides) Put(p, true);
                    Undo();
                }

                if (slots == null || (!On && !savegame)) return;
                bool skirmish = Skirmish(scenario, plan, setup, out var why);
                var named = new List<string>();
                for (int i = 0; skirmish && i < slots.Count; i++)
                {
                    var s = slots[i];
                    int id = s == null ? 0 : (int)s.BattleSlotId;
                    if (id < 1 || Packs.ForSlot(id) != null) continue;
                    var side = Sides.Find(p => p.Donor == s.ChosenFaction);
                    if (side == null) continue;
                    BySlot[id] = side;
                    named.Add($"{id} {side.Donor}");
                }

                Plugin.Note($"stock transports: {(On ? "on" : "off, only for units of the saved game that have the button")}; {why}; slots [{string.Join(", ", named)}]");
                if (BySlot.Count == 0) return;
                // both sides in the same order in every battle, so that the tables do not depend on who plays
                foreach (var p in Sides) Put(p, On);
                Allow(scenario);
            }
            catch (Exception e)
            {
                Plugin.Note("stock transports: " + e);
                Undo();
            }
        }

        /// <summary>
        /// A map that lists a slot's upgrades gives it those and no others (Whitelists.cs): the button's upgrade gets an entry on the slots of its
        /// side. The scenario object outlives the battle, so the entries are taken out again too.
        /// </summary>
        static void Allow(ScenarioConfig scenario)
        {
            // as a plain list: the type's own indexer wants a slot's number
            Il2CppSystem.Collections.Generic.List<BattleSlotConfig> slots = scenario?.BattleSlotsConfig?.BattleSlotConfigs;
            var on = new List<string>();
            for (int i = 0; slots != null && i < slots.Count; i++)
            {
                var cfg = slots[i];
                var l = cfg?.UpgradesWhitelist;
                if (l == null || l.Count == 0 || !BySlot.TryGetValue((int)cfg.BattleSlotId, out var p)) continue;
                var entry = new UpgradesWhitelistEntry(p.Abilities[0].CarrierId, default);
                l.Add(entry);
                Undos.Add(() => l.Remove(entry));
                on.Add(((int)cfg.BattleSlotId).ToString());
            }

            Plugin.Note($"stock transports: the map lists the upgrades of slots [{string.Join(", ", on)}]: the button is on their lists");
        }

        static void Put(Pack p, bool onUnits)
        {
            var rule = p.Abilities[0];
            var from = Abilities.Source(p, rule) ?? throw new Exception("no ability to copy for the button");
            var ability = (AbstractAbilityData)Graph.Runtime(U.Instantiate(from));
            ability.name = ability._identifier = rule.Id;
            Abilities.Apply(p, rule, from, ability);
            rule.Made = ability;
            Abilities.MakeCarrier(p, rule);
            rule.Carrier.Icon = ability.Icon;
            var upgrade = rule.Carrier;

            ability.Register();
            var abilitySim = ability.GetSimulationData();
            Undos.Add(() =>
            {
                AbstractAbilityData.DataByName.Remove(rule.Id);
                abilitySim.Unregister();
            });
            upgrade.Register();
            var upgradeSim = upgrade.SimulationData;
            Undos.Add(() =>
            {
                UpgradeData.DataByName.Remove(rule.CarrierId);
                upgradeSim.Unregister();
            });

            var done = new List<string>();
            if (onUnits)
                foreach (var kv in UnitData.DataByName)
                    if (kv.Value != null && p.StatRules.Exists(r => r.rule.Room > 0 && kv.Key.StartsWith(r.prefix, StringComparison.Ordinal)) && Slot(kv.Value, upgrade)) done.Add(kv.Key);
            Plugin.Note($"stock transports: {p.Donor}: button {rule.Id} on [{string.Join(", ", done)}]");
        }

        /// <summary>One more filled place at the end of the unit's upgrade slots, for the simulation and for the panel. False: it has no slots.</summary>
        static bool Slot(UnitData unit, UpgradeData upgrade)
        {
            bool any = false;
            foreach (var d in Units.Find<UpgradeSlotsData>(unit.UnitySystemData))
            {
                var sim = d.SimulationData;
                var view = d.UpgradeSlots?._list;
                var place = Abilities.NewSlot(upgrade);
                if (sim?.UpgradeSlots == null || view == null || place == null) continue;
                var was = sim.UpgradeSlots;
                var more = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<UpgradeSlotSimulationData>(was.Length + 1);
                for (int i = 0; i < was.Length; i++) more[i] = was[i];
                more[was.Length] = new UpgradeSlotSimulationData
                {
                    SlotTag = place.SlotTag,
                    SlotType = place.SlotType,
                    PreInstalledUpgradeIdentifier = upgrade._identifier,
                    IgnoreUpgradeActions = place.IgnoreUpgradeActions,
                    AvailableUpgradeOptions = new Il2CppSystem.Collections.Generic.List<UpgradeOptionSimulationData>()
                };
                sim.UpgradeSlots = more;
                view.Add(place);
                Undos.Add(() =>
                {
                    sim.UpgradeSlots = was;
                    view.Remove(place);
                });
                any = true;
            }

            return any;
        }
    }
}
