using System;
using System.Collections.Generic;
using System.Linq;
using KingArt.BattleLib.Config;
using ConstructionOptionStatus = KingArt.BattleLib.Production.ConstructionOptionModel.ConstructionOptionStatus;
using IL = Il2CppSystem.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// A scenario gives every battle slot four whitelists that matter here (BattleSlotConfig: Construction, Production,
    /// Research, Upgrades; entries = identifier + status Visible / Hidden / Locked). They list the stock ids only.
    /// What the game does with an id that is not listed (read from its code, docs/ai-ids.md):
    ///   - construction: logs "Could not find Whitelist entry for con_..." and sets the option up as Visible;
    ///   - research: logs an asset error and sets the option up anyway; production: the option takes its default;
    ///   - upgrades: a slot whose list is not empty gets EXACTLY the listed upgrades registered
    ///     (UpgradeSystem..ctor), so a twin structure or unit found none of its upgrades: no listening post stage 2,
    ///     no power generator, no production building tier, no unit upgrade, for the player and the AI alike.
    /// So every pack slot's lists get an entry for each twin whose donor is listed, with the donor's status.
    /// The stratagem list is left alone (stratagems are translated where the slot registers them).
    /// </summary>
    internal static class Whitelists
    {
        internal static bool On = true;
        internal static int Added;

        /// <summary>Construction entries this class gave another status, with the scenario's own (the scenario object outlives the battle).</summary>
        static readonly List<(ConstructionWhitelistEntry entry, ConstructionOptionStatus was)> Changed = new List<(ConstructionWhitelistEntry, ConstructionOptionStatus)>();

        /// <summary>Before every battle, multiplayer too: the base faction's buildings are back in its build menu.</summary>
        internal static void Restore()
        {
            foreach (var (entry, was) in Changed)
            {
                try
                {
                    entry.Status = was;
                }
                catch (Exception e)
                {
                    Plugin.Note("whitelists: a construction entry could not be put back: " + e.Message);
                }
            }

            Changed.Clear();
        }

        static void Set(ConstructionWhitelistEntry entry, ConstructionOptionStatus status)
        {
            if (entry.Status == status) return;
            Changed.Add((entry, entry.Status));
            entry.Status = status;
        }

        /// <summary>
        /// The build menu shows every option of the slot's faction that is not Hidden, and a twin's faction is its donor's:
        /// without this a pack's player sees each building twice (the pack's and the donor's), and a player of the donor
        /// faction sees the pack's buildings among his own. So on the pack's slot the donors of its twins are hidden, on
        /// every other slot the twins. Lookups by id do not ask for the status, the AI finds its options as before.
        /// </summary>
        static void BuildMenu(BattleSlotConfig cfg, int id, Pack own)
        {
            try
            {
                var l = cfg.ConstructionWhitelist;
                if (l == null) return;
                var at = new Dictionary<string, ConstructionWhitelistEntry>(StringComparer.Ordinal);
                for (int i = 0; i < l.Count; i++)
                    if (l[i]?.Identifier != null) at[l[i].Identifier] = l[i];
                int donors = 0, twins = 0;
                foreach (var pack in Packs.All)
                {
                    if (!pack.Prepared) continue;
                    foreach (var kv in new List<KeyValuePair<string, ConstructionWhitelistEntry>>(at))
                    {
                        if (!pack.ToTwin.TryGetValue(kv.Key, out var twin) || !at.TryGetValue(twin, out var te)) continue;
                        if (pack == own)
                        {
                            Set(kv.Value, ConstructionOptionStatus.Hidden);
                            donors++;
                        }
                        else
                        {
                            Set(te, ConstructionOptionStatus.Hidden);
                            twins++;
                        }
                    }
                }

                if (donors + twins > 0) Plugin.Note($"whitelists: slot {id} ({own?.Id ?? "stock"}) build menu: {donors} buildings of the base faction and {twins} of other packs hidden");
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} build menu: {e.Message}");
            }
        }

        /// <summary>Game.SetupBattle prefix, after the pack slots are known and their twins exist.</summary>
        internal static void Apply(ScenarioConfig scenario)
        {
            if (!On)
            {
                Plugin.Note("whitelists: left as the scenario has them (Whitelists=false): pack slots get no upgrades where the scenario lists upgrades");
                return;
            }

            try
            {
                IL.List<BattleSlotConfig> slots = scenario?.BattleSlotsConfig?.BattleSlotConfigs;
                if (slots == null)
                {
                    Plugin.Note("whitelists: the scenario has no slot list");
                    return;
                }

                for (int i = 0; i < slots.Count; i++)
                {
                    var cfg = slots[i];
                    if (cfg == null) continue;
                    int id = (int)cfg.BattleSlotId;
                    if (id <= 0) continue;
                    var own = Packs.ForSlot(id);
                    // construction entries for every pack in use on every player slot: the game sets every construction
                    // option of a slot's faction up for it, twins included, and warns about each one it does not find
                    // (a stock slot of the donor faction too). BuildMenu then hides them there.
                    int others = 0;
                    foreach (var pack in Packs.All)
                    {
                        if (!pack.Prepared || pack == own) continue;
                        try
                        {
                            var l = cfg.ConstructionWhitelist;
                            foreach (var (twin, at) in Missing(pack, l, (x, k) => x[k]?.Identifier))
                            {
                                l.Add(new ConstructionWhitelistEntry(twin, l[at].Status));
                                others++;
                            }
                        }
                        catch (Exception e)
                        {
                            Plugin.Note($"whitelists: slot {id} construction ({pack.Id}): {e.Message}");
                        }
                    }

                    Added += others;
                    Altars.Whitelist(cfg, id, own, Set);
                    if (own == null)
                    {
                        if (others > 0) Plugin.Note($"whitelists: slot {id} (stock): {others} construction entries for the twins of prepared packs");
                        // the arena's units belong to stock slots: without the entries no unit of a pack has the upgrades it starts with
                        // (a primarch's aura, Roar and Charge, a squad's own abilities)
                        if (Arena.On || LangTest.EveryPack)
                            foreach (var pack in Packs.All)
                                if (pack.Prepared) One(cfg, id, pack);
                        BuildMenu(cfg, id, null);
                        continue;
                    }

                    One(cfg, id, own);
                    BuildMenu(cfg, id, own);
                }
            }
            catch (Exception e)
            {
                Plugin.Note("whitelists: failed: " + e);
            }
        }

        static void One(BattleSlotConfig cfg, int id, Pack pack)
        {
            int c = 0, p = 0, r = 0, u = 0;
            int cn = 0, pn = 0, rn = 0, un = 0, retired = 0;
            try
            {
                var l = cfg.ConstructionWhitelist;
                cn = l == null ? -1 : l.Count;
                foreach (var (twin, at) in Missing(pack, l, (x, k) => x[k]?.Identifier))
                {
                    l.Add(new ConstructionWhitelistEntry(twin, l[at].Status));
                    c++;
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} construction: {e.Message}");
            }

            try
            {
                var l = cfg.ProductionWhitelist;
                pn = l == null ? -1 : l.Count;
                foreach (var (twin, at) in Missing(pack, l, (x, k) => x[k]?.Identifier))
                {
                    // a unit the pack retired (units.json "dropUnits"): a stratagem that drops a random squad leaves out what is not on this list
                    if (pack.Native.DropUnits.Exists(x => pack.ToTwin.TryGetValue(x, out var gone) && gone == twin))
                    {
                        retired++;
                        continue;
                    }

                    l.Add(new ProductionWhitelistEntry(twin, l[at].Status));
                    p++;
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} production: {e.Message}");
            }

            try
            {
                var l = cfg.ResearchWhitelist;
                rn = l == null ? -1 : l.Count;
                foreach (var (twin, at) in Missing(pack, l, (x, k) => x[k]?.Identifier))
                {
                    l.Add(new ResearchWhitelistEntry(twin, l[at].Status));
                    r++;
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} research: {e.Message}");
            }

            try
            {
                var l = cfg.UpgradesWhitelist;
                un = l == null ? -1 : l.Count;
                foreach (var (twin, at) in Missing(pack, l, (x, k) => x[k]?.Identifier))
                {
                    l.Add(new UpgradesWhitelistEntry(twin, l[at].Status));
                    u++;
                }

                // the upgrades that bring abilities of the pack's own (Abilities.cs) have no donor to stand in the list
                if (un > 0)
                    foreach (var rule in pack.Abilities)
                    {
                        if (rule.Carrier == null) continue;
                        bool there = false;
                        for (int i = 0; i < l.Count && !there; i++) there = l[i]?.Identifier == rule.CarrierId;
                        if (there) continue;
                        // a copy of a donor's upgrade is as free or locked as that one
                        UpgradesWhitelistEntry like = null;
                        for (int i = 0; rule.By != null && i < l.Count && like == null; i++) like = l[i]?.Identifier == rule.By ? l[i] : null;
                        if (rule.By != null && like == null) continue;
                        l.Add(new UpgradesWhitelistEntry(rule.CarrierId, like == null ? default : like.Status));
                        u++;
                    }

                // and a squad leader's own copy of his upgrade, an extra unit's of its weapon's, as free as what it was made from
                if (un > 0)
                    foreach (var (of, own) in pack.LeaderUpgrades.Select(x => (x.Of, x.Upgrade._identifier)).Concat(pack.EquipmentUpgrades))
                    {
                        UpgradesWhitelistEntry like = null;
                        bool there = false;
                        for (int i = 0; i < l.Count; i++)
                        {
                            if (l[i]?.Identifier == of) like = l[i];
                            if (l[i]?.Identifier == own) there = true;
                        }

                        if (there || like == null) continue;
                        l.Add(new UpgradesWhitelistEntry(own, like.Status));
                        u++;
                    }
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} upgrades: {e.Message}");
            }

            Added += c + p + r + u;
            Plugin.Note($"whitelists: slot {id} ({pack.Id}): the scenario lists {cn} constructions, {pn} units, {rn} research, {un} upgrades; " +
                        $"added for the pack's twins: {c} constructions, {p} units, {r} research, {u} upgrades" +
                        (retired > 0 ? $"; {retired} retired units left out" : "") +
                        (un == 0 ? " (no upgrade list: the game registers every upgrade of the faction, twins included)" : ""));
        }

        /// <summary>The pack's twins of listed donor ids that are not listed themselves, each with the index of its donor's entry.</summary>
        static List<(string twin, int at)> Missing<T>(Pack pack, IL.List<T> list, Func<IL.List<T>, int, string> idOf)
        {
            var res = new List<(string, int)>();
            if (list == null) return res;
            var have = new HashSet<string>(StringComparer.Ordinal);
            var ids = new string[list.Count];
            for (int i = 0; i < ids.Length; i++)
            {
                ids[i] = idOf(list, i);
                if (ids[i] != null) have.Add(ids[i]);
            }

            for (int i = 0; i < ids.Length; i++)
                if (ids[i] != null && pack.ToTwin.TryGetValue(ids[i], out var twin) && have.Add(twin))
                    res.Add((twin, i));
            return res;
        }
    }
}
