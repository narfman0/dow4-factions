using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// units.json "leaders": a squad's leader gets a figure of his own. The game has one leader upgrade for several squads (the Nob
    /// of Shoota Boyz and Choppa Boyz), and it puts the same model into each.
    ///
    ///   "leaders": { "unit_ork_choppaboy": { "figure": "bloodreaper", "hp": 1.2 } }      key: donor unit id prefix, the longest counts
    ///
    /// Every upgrade that adds a model to such a squad is offered as a copy upg_[id]_[figure], which adds a copy md_[id]_[figure] of
    /// that model; price and ability stay. mapping.json draws it by the key "[id]_[figure]", names.json names the upgrade.
    /// The numbers are multipliers on the game's leader. Without "speed" he walks as fast as his squad.
    /// </summary>
    internal sealed class Leader
    {
        public string Prefix, Figure;
        public Units.Spec Stats;
        public bool OwnSpeed;
        /// <summary>Donor leader model -> the figure.</summary>
        public ModelData Model;
        public string From;
    }

    internal static class Leaders
    {
        /// <summary>One copied upgrade.</summary>
        internal sealed class Copy
        {
            /// <summary>The donor's upgrade, for the computer player's shopping lists.</summary>
            public string Donor;
            /// <summary>What the squad offered before: the pack's twin, or an ability's copy of it.</summary>
            public string Of;
            public Leader Leader;
            public UpgradeData Upgrade;
        }

        internal static void Read(Pack p, JsonElement root)
        {
            if (!root.TryGetProperty("leaders", out var t) || t.ValueKind != JsonValueKind.Object) return;
            foreach (var e in t.EnumerateObject())
            {
                if (e.Name.StartsWith("_", StringComparison.Ordinal)) continue;
                try
                {
                    var figure = e.Value.GetProperty("figure").GetString();
                    if (string.IsNullOrEmpty(figure) || figure.Any(c => !(c >= 'a' && c <= 'z') && !char.IsDigit(c) && c != '_')) throw new Exception("\"figure\" must be lower-case letters, digits and _");
                    if (p.Leaders.Exists(x => x.Figure == figure)) throw new Exception($"the figure {figure} stands in another entry already");
                    var l = new Leader { Prefix = e.Name, Figure = figure, Stats = new Units.Spec { Id = "unit" + p.Infix + figure }, OwnSpeed = e.Value.TryGetProperty("speed", out _) };
                    Units.ReadStats(p, "leaders " + e.Name, e.Value, l.Stats);
                    p.Leaders.Add(l);
                }
                catch (Exception x)
                {
                    Plugin.Note($"{p.Id}: units.json \"leaders\" {e.Name}: {x.Message}; skipped");
                }
            }

            p.Leaders.Sort((a, b) => b.Prefix.Length.CompareTo(a.Prefix.Length));
        }

        /// <summary>Between the rewrite of the twins and their registration (Hive.Prepare).</summary>
        internal static void Fix(Pack pack, List<(UnitData unit, string donor, Units.Spec spec)> units)
        {
            if (pack.Leaders.Count == 0) return;
            foreach (var (unit, donor, spec) in units)
            {
                var l = pack.Leaders.Find(x => donor.StartsWith(x.Prefix, StringComparison.Ordinal) || unit._identifier.StartsWith(x.Prefix, StringComparison.Ordinal));
                if (l == null) continue;
                try
                {
                    int offered = 0, filled = 0, stands = 0;
                    UpgradeData Own(UpgradeData g, ref int n)
                    {
                        var c = g == null ? null : CopyOf(pack, l, spec, g);
                        if (c != null) n++;
                        return c ?? g;
                    }

                    foreach (var sys in Units.Find<UpgradeSlotsData>(unit.UnitySystemData))
                    {
                        if (sys.UpgradeSlots?._list == null) continue;
                        foreach (var slot in sys.UpgradeSlots._list)
                        {
                            if (slot == null) continue;
                            slot.PreInstalledUpgradeData = Own(slot.PreInstalledUpgradeData, ref filled);
                            var o = slot.AvailableUpgradeOptions?._list;
                            for (int k = 0; o != null && k < o.Count; k++)
                                if (o[k] != null) o[k].Upgrade = Own(o[k].Upgrade, ref offered);
                        }
                    }

                    // the states of a squad that come with their leader
                    for (int i = 0; l.Model != null && i < unit.Models.Count; i++)
                    {
                        var id = unit.Models[i]?.Model?._identifier;
                        if (id == null || (id != l.From && !(Units.SquadCopy.TryGetValue(id, out var of) && of == l.From))) continue;
                        unit.Models[i].Model = l.Model;
                        stands++;
                    }

                    Plugin.Note($"leaders {pack.Id}: {unit._identifier}: {l.Figure} {(offered + filled == 0 ? "not used, none of its upgrades adds a model" : $"by {offered} offered and {filled} filled upgrades, {stands} in the squad")}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"leaders {pack.Id}: {unit._identifier} keeps the game's leader: {e.Message}");
                }
            }
        }

        static UpgradeData CopyOf(Pack pack, Leader l, Units.Spec squad, UpgradeData g)
        {
            if (g.UpgradeEffects?._list == null) return null;
            var made = pack.LeaderUpgrades.Find(x => x.Leader == l && (x.Upgrade.Pointer == g.Pointer || x.Of == g._identifier));
            if (made != null) return made.Upgrade;
            bool adds = false;
            foreach (var x in g.UpgradeEffects._list)
                if (x?.TryCast<AddModelToUnitActionConfigData>()?.ModelData != null) adds = true;
            if (!adds) return null;
            int n = pack.LeaderUpgrades.Count(x => x.Leader == l);
            var id = "upg" + pack.Infix + l.Figure + (n == 0 ? "" : "_" + (n + 1));
            if (UpgradeData.TryGetData(id, out var other) && other != null) throw new Exception($"there is an upgrade {id} already");
            var c = (UpgradeData)Graph.Runtime(U.Instantiate(g));
            if (c.SimulationData.Pointer == g.SimulationData.Pointer) throw new Exception("shallow upgrade copy");
            c.name = c._identifier = id;
            foreach (var x in c.UpgradeEffects._list)
            {
                var add = x?.TryCast<AddModelToUnitActionConfigData>();
                if (add?.ModelData == null) continue;
                if (l.Model == null)
                {
                    if (!l.OwnSpeed && squad != null) l.Stats.Speed = squad.Speed;
                    l.From = add.ModelData._identifier;
                    l.Model = Units.CopyWargear(pack, l.Stats, add.ModelData, "md" + pack.Infix + l.Figure, null, false);
                }
                else if (add.ModelData._identifier != l.From) throw new Exception($"{g._identifier} adds {add.ModelData._identifier}, the figure stands for {l.From}");
                add.ModelData = l.Model;
                if (add.SimulationData != null) add.SimulationData.ModelIdentifier = l.Model._identifier;
            }

            Icons.Apply(pack, id, c);
            var donor = pack.Abilities.Find(r => r.Carrier != null && r.Carrier.Pointer == g.Pointer)?.By ?? (Packs.ToDonor.TryGetValue(g._identifier, out var d) ? d : g._identifier);
            pack.LeaderUpgrades.Add(new Copy { Donor = donor, Of = g._identifier, Leader = l, Upgrade = c });
            Plugin.Note($"leaders {pack.Id}: {id} from {g._identifier}: adds {l.Model._identifier} in the place of {l.From}");
            return c;
        }

        /// <summary>Before the units that offer them. Registering fills the ids in again from the game's objects, see Hive.RepairUpgrades.</summary>
        internal static void Register(Pack pack)
        {
            foreach (var c in pack.LeaderUpgrades)
            {
                c.Upgrade.Register();
                if (!UpgradeData.TryGetData(c.Upgrade._identifier, out var reg) || reg?.SimulationData == null)
                {
                    Plugin.Note($"leaders {pack.Id}: {c.Upgrade._identifier} did not register");
                    continue;
                }

                var fix = new Graph.Visitor { MaxDepth = 12, Text = s => pack.ToTwin.TryGetValue(s, out var t) ? t : s };
                Graph.Walk(reg.SimulationData, fix);
                if (fix.Changed > 0) Plugin.Note($"leaders {pack.Id}: {c.Upgrade._identifier}: {fix.Changed} ids put right after registration");
            }
        }
    }
}
