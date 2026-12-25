using System;
using System.Collections.Generic;
using KingArt.BattleLib.Config;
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
                    // (a stock slot of the donor faction too). An entry changes nothing but the warning there.
                    int others = 0;
                    foreach (var pack in Packs.All)
                    {
                        if (!pack.Prepared || pack == own || pack.Slots.Count == 0) continue;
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
                    if (own == null)
                    {
                        if (others > 0) Plugin.Note($"whitelists: slot {id} (stock): {others} construction entries for the twins of packs in this battle (silences the game's warning, nothing else)");
                        continue;
                    }

                    One(cfg, id, own);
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
            int cn = 0, pn = 0, rn = 0, un = 0;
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
            }
            catch (Exception e)
            {
                Plugin.Note($"whitelists: slot {id} upgrades: {e.Message}");
            }

            Added += c + p + r + u;
            Plugin.Note($"whitelists: slot {id} ({pack.Id}): the scenario lists {cn} constructions, {pn} units, {rn} research, {un} upgrades; " +
                        $"added for the pack's twins: {c} constructions, {p} units, {r} research, {u} upgrades" +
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
