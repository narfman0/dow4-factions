using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using HarmonyLib;
using KingArt.BattleLib.Factions;
using KingArt.Data;
using KingArt.ListWrapper;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// A pack's faction as data: every unit, structure, construction option, upgrade, research, stratagem and ability
    /// of the donor faction gets a twin with its own identifier (donor infix -> pack infix, or the units.json id).
    /// Inside the twins every donor identifier and asset reference that has a twin is rewritten, so a pack's builder
    /// builds the pack's buildings that produce the pack's units and research the pack's upgrades. Nothing of the donor
    /// changes. Pack slots are kept on their ids by translating at the few places where the game picks an identifier
    /// for a slot (starting structures and units, scripted spawns, the skirmish AI). The rules underneath stay the
    /// donor's (faction value, resource broker).
    /// </summary>
    internal static class Hive
    {
        internal static bool Ready;
        internal static bool Trace, NoAbilities;
        /// <summary>Test: kinds of data that get no twins (unit, structure, construction, upgrade, research, stratagem, ability).</summary>
        internal static readonly HashSet<string> Skip = new HashSet<string>();
        static int _traced;

        static void T(string what)
        {
            if (Trace && _traced++ < 6000) Plugin.Note("hive trace: " + what);
        }

        internal static int Units_, Structures, Constructions, Upgrades, Researches, Stratagems, Abilities, Rewritten, SpawnsTranslated, ArgsTranslated;

        /// <summary>The id a slot uses for an id asked in anybody's terms (donor id, or any pack's twin).</summary>
        internal static string Translate(int slot, string id)
        {
            if (id == null || !Ready || Arena.On) return id; // the arena spawns every pack's units for stock slots
            bool ours = Packs.ToDonor.TryGetValue(id, out var donor);
            if (!ours) donor = id;
            var p = Packs.ForSlot(slot);
            if (p != null && p.ToTwin.TryGetValue(donor, out var t)) return t;
            return ours ? donor : id;
        }

        class Item
        {
            public string Kind, Donor, Twin;
            public U Src, Clone;
            /// <summary>The donor's own object (Src is another faction's for a "useUpgrades" entry).</summary>
            public U Of;
            /// <summary>units.json "extra": a second copy of a donor unit; no id is translated to it.</summary>
            public Units.Spec Extra;
            /// <summary>units.json "abilities": the rule this ability copy follows.</summary>
            public AbilityRule Rule;
            /// <summary>units.json "ownUpgrades": another faction's upgrade.</summary>
            public bool Foreign;
            /// <summary>units.json "altars": a building of the pack's own, or its construction option (Altars.cs).</summary>
            public Altar Altar;
            /// <summary>[Test] OwnUnit: made from a file of ours, no copy of the donor (OwnData.cs).</summary>
            public bool File;
            /// <summary>Something the donor does not have: no donor id or object stands for it.</summary>
            public bool Added => Altar != null || Extra != null || (Rule != null && Rule.Own);
        }

        /// <summary>Game.SetupBattle prefix, once per pack and launch (the twins stay registered).</summary>
        public static void Prepare(Pack pack)
        {
            if (pack.Prepared) return;
            Own.TestDrift();
            var stock = Fingerprint.Names();
            Make(pack);
            Fingerprint.Learn(pack, stock);
        }

        static void Make(Pack pack)
        {
            pack.Prepared = true;
            var sw = Stopwatch.StartNew();
            var items = new List<Item>();
            var twinOf = new Dictionary<IntPtr, U>();
            int u0 = Units_, s0 = Structures, c0 = Constructions, g0 = Upgrades, r0 = Researches, st0 = Stratagems, a0 = Abilities;
            int op0 = Units.OptionsPriced, lo0 = Units.LinksOk, lb0 = Units.LinksBad;
            try
            {
                void Add(string kind, string id, U src)
                {
                    if (id == null || src == null || Skip.Contains(kind) || pack.ToTwin.ContainsKey(id) || Packs.ToDonor.ContainsKey(id)) return;
                    var t = pack.TwinId(id);
                    if (t == null || t == id) return;
                    var item = new Item { Kind = kind, Donor = id, Twin = t, Src = src, Of = src };
                    if (kind == "upgrade") item.Src = Native.UpgradeFor(pack, id) ?? src;
                    if (kind == "ability")
                    {
                        item.Rule = DoW4Factions.Abilities.RuleFor(pack, id);
                        item.Src = DoW4Factions.Abilities.Source(pack, item.Rule) ?? src;
                    }

                    items.Add(item);
                    pack.ToTwin[id] = t;
                    Packs.ToDonor[t] = id;
                }

                foreach (var kv in UnitData.DataByName)
                    if (kv.Value?.SimulationData != null && kv.Value.SimulationData.Faction == pack.Donor)
                        Add("unit", kv.Key, kv.Value);
                foreach (var kv in StructureData.DataByName)
                    if (kv.Value?.SimulationData != null && kv.Value.SimulationData.Faction == pack.Donor)
                        Add("structure", kv.Key, kv.Value);
                foreach (var kv in ConstructionOptionData.DataByName)
                    if (kv.Value?.SimulationData != null && kv.Value.SimulationData.Faction == pack.Donor)
                        Add("construction", kv.Key, kv.Value);
                foreach (var kv in UpgradeData.DataByName)
                    if (kv.Value?.SimulationData != null && kv.Value.SimulationData.Faction == pack.Donor)
                        Add("upgrade", kv.Key, kv.Value);
                foreach (var kv in ResearchData.DataByName)
                    if (kv.Key != null && kv.Key.IndexOf(pack.DonorInfix, StringComparison.Ordinal) >= 0)
                        Add("research", kv.Key, kv.Value);
                foreach (var kv in StratagemData.DataByName)
                    if (kv.Key != null && kv.Key.StartsWith("strat" + pack.DonorInfix, StringComparison.Ordinal))
                        Add("stratagem", kv.Key, kv.Value);
                if (!NoAbilities)
                    foreach (var kv in AbstractAbilityData.DataByName)
                        if (kv.Key != null && kv.Key.IndexOf(pack.DonorInfix, StringComparison.Ordinal) >= 0 && !kv.Key.StartsWith("tls", StringComparison.Ordinal))
                            Add("ability", kv.Key, kv.Value);
            }
            catch (Exception e)
            {
                Plugin.Note($"hive {pack.Id}: collecting failed: {e}");
                return;
            }

            foreach (var id in pack.Native.OwnUpgrades)
            {
                var t = DoW4Factions.Native.OwnId(pack, id);
                if (pack.ToTwin.ContainsKey(id)) Plugin.Note($"hive {pack.Id}: {id} has a twin anyway, \"ownUpgrades\" does nothing for it");
                else if (t == null || Packs.ToDonor.ContainsKey(t) || !UpgradeData.TryGetData(id, out var g) || g == null) Plugin.Note($"hive {pack.Id}: no own copy of {id}: {(t == null ? "not an upgrade id" : Packs.ToDonor.ContainsKey(t) ? t + " exists already" : "the game has none")}");
                else
                {
                    items.Add(new Item { Kind = "upgrade", Donor = id, Twin = t, Src = g, Of = g, Foreign = true });
                    pack.ToTwin[id] = t;
                    Packs.ToDonor[t] = id;
                    Plugin.Note($"hive {pack.Id}: {t} is the pack's own copy of {id}");
                }
            }

            foreach (var x in pack.Native.Extra)
            {
                if (UnitData.TryGetData(x.Donor, out var from) && from != null) items.Add(new Item { Kind = "unit", Donor = x.Donor, Twin = x.Id, Src = from, Of = from, Extra = x });
                else
                {
                    Plugin.Note($"hive {pack.Id}: extra unit {x.Id}: the game has no {x.Donor}");
                    continue;
                }

                foreach (var (of, own) in x.Bought)
                {
                    if (!pack.ToTwin.ContainsKey(of) || !UpgradeData.TryGetData(of, out var bought) || bought == null) Plugin.Note($"hive {pack.Id}: {x.Id} cannot buy {own}: the donor has no {of}");
                    else items.Add(new Item { Kind = "upgrade", Donor = of, Twin = own, Src = bought, Of = bought, Extra = x });
                }

                if (x.Equipment == null) continue;
                var shown = DoW4Factions.Native.Loadout(from)?.PreInstalledUpgradeData;
                if (shown == null) Plugin.Note($"hive {pack.Id}: {x.Donor} shows no weapon in its panel, \"equipment\" of {x.Id} does nothing");
                else items.Add(new Item { Kind = "upgrade", Donor = shown._identifier, Twin = x.Equipment, Src = shown, Of = shown, Extra = x });
            }

            foreach (var a in pack.Native.Altars)
            {
                var (of, option) = a.Donors(pack);
                if (of == null) continue;
                items.Add(new Item { Kind = "structure", Donor = a.Donor, Twin = a.Id, Src = of, Of = of, Altar = a });
                items.Add(new Item { Kind = "construction", Donor = option._identifier, Twin = a.Option, Src = option, Of = option, Altar = a });
            }

            if (!NoAbilities && !Skip.Contains("ability"))
                foreach (var r in pack.Abilities)
                {
                    if (!r.Own)
                    {
                        if (!pack.ToTwin.ContainsKey(r.Id) && !r.Id.StartsWith("abi_com_", StringComparison.Ordinal)) Plugin.Note($"abilities {pack.Id}: the donor has no ability {r.Id}");
                        continue;
                    }

                    var from = DoW4Factions.Abilities.Source(pack, r);
                    if (from == null) continue;
                    items.Add(new Item { Kind = "ability", Donor = r.Like, Twin = r.Id, Src = from, Of = from, Rule = r });
                    if (r.By == null) continue;
                    // after its ability, in the list and so in every step below
                    if (UpgradeData.TryGetData(r.By, out var by) && by != null) items.Add(new Item { Kind = "upgrade", Donor = r.By, Twin = r.CarrierId, Src = by, Of = by, Rule = r });
                    else Plugin.Note($"abilities {pack.Id}: {r.Id}: the game has no upgrade {r.By}");
                }

            Native.MakeModels(pack);

            // 1. copies
            foreach (var it in items)
            {
                try
                {
                    if (Trace) Plugin.Note($"hive trace: copy {it.Kind} {it.Donor}");
                    if (it.Kind == "unit" && !it.Added && OwnData.For(pack, it.Donor, it.Twin))
                    {
                        it.File = true;
                        continue;
                    }

                    // Instantiate hands back a plain Object proxy: re-wrap as the real class so the type switches work
                    it.Clone = (U)Graph.Runtime(U.Instantiate(it.Src));
                    it.Clone.name = it.Twin;
                    switch (it.Clone)
                    {
                        case UnitData u:
                            u._identifier = it.Twin;
                            if (it.Extra != null) u.SimulationData.Faction = pack.Donor;   // the donor of an extra unit may be another faction's
                            var spec = it.Extra ?? pack.SpecForDonor(it.Donor);
                            if (spec != null) Units.Apply(pack, spec, (UnitData)it.Src, u);
                            break;
                        case StructureData s:
                            s._identifier = it.Twin;
                            break;
                        case ConstructionOptionData c:
                            c._identifier = it.Twin;
                            break;
                        case UpgradeData g:
                            g._identifier = it.Twin;
                            if (it.Foreign) g.SimulationData.Faction = pack.Donor;
                            if (it.Rule != null) DoW4Factions.Abilities.SetBy(it.Rule, g);
                            Native.SetUpgrade(pack, it.Donor, (UpgradeData)it.Of, g);
                            Units.PriceUpgrade(pack, it.Donor, (UpgradeData)it.Src, g);
                            break;
                        case ResearchData r:
                            r._identifier = it.Twin;
                            break;
                        case StratagemData st:
                            st._identifier = it.Twin;
                            break;
                        case AbstractAbilityData ab:
                            ab._identifier = it.Twin;
                            Names.OwnTooltip(pack, ab);
                            if (it.Rule != null)
                            {
                                if (it.Rule.Copies) DoW4Factions.Abilities.Apply(pack, it.Rule, (AbstractAbilityData)it.Src, ab);
                                it.Rule.Made = ab;
                                if (it.Rule.Own && it.Rule.By == null) DoW4Factions.Abilities.MakeCarrier(pack, it.Rule);
                            }

                            break;
                    }

                    // an ability of the pack's own has its picture under its own id, and its button shows the upgrade's
                    Icons.Apply(pack, (it.Rule != null && it.Rule.Own && it.Kind == "ability") || (it.Kind == "upgrade" && pack.Icons.ContainsKey(it.Twin)) ? it.Twin : it.Donor, it.Clone);
                    if (it.Rule?.Carrier != null && it.Rule.By == null) it.Rule.Carrier.Icon = it.Rule.Made.Icon;
                    if (!it.Added) twinOf[it.Of.Pointer] = it.Clone;
                }
                catch (Exception e)
                {
                    Plugin.Note($"hive {pack.Id}: {it.Kind} {it.Twin} not copied: {e.Message}");
                    it.Clone = null;
                }
            }

            // what it names are copies of step 1; every building that names the donor's unit gets it in step 2
            foreach (var it in items)
                if (it.File && (it.Clone = OwnData.Make(pack, id => items.Find(x => x.Clone != null && x.Twin == id)?.Clone)) != null) twinOf[it.Of.Pointer] = it.Clone;

            // 2. identifiers and references inside the copies
            foreach (var kv in pack.Native.Swap) twinOf[kv.Key] = kv.Value;
            var v = new Graph.Visitor
            {
                Text = s => pack.ToTwin.TryGetValue(s, out var t) || pack.Native.SwapIds.TryGetValue(s, out t) ? t : s,
                Asset = a => a != null && twinOf.TryGetValue(a.Pointer, out var c) ? c : a,
                MaxDepth = 12
            };
            // commanders whose donor no building of the donor's faction builds (the primarch is a campaign unit)
            var offered = new HashSet<string>(StringComparer.Ordinal);
            var heroUnits = new Dictionary<string, UnitData>(StringComparer.Ordinal);
            foreach (var it in items)
            {
                if (it.Src is StructureData from)
                    foreach (var b in Units.Find<UnitBuildOptionData>(from.UnitySystemData))
                        offered.Add(OptionUnit(b) ?? "");
                if (it.Clone is UnitData hu && pack.HeroById.ContainsKey(it.Twin)) heroUnits[it.Twin] = hu;
            }

            var missing = pack.Heroes.Where(h => !offered.Contains(h.Donor) && heroUnits.ContainsKey(h.Id)).ToList();
            int shared = 0;
            foreach (var it in items)
            {
                if (it.Clone == null) continue;
                try
                {
                    if (Trace) Plugin.Note($"hive trace: walk {it.Kind} {it.Twin}");
                    v.Visited.Clear();
                    int changed = v.Changed;
                    Graph.Walk((Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)(object)it.Clone, v);
                    if (it.File)
                    {
                        Plugin.Note($"own data: {v.Changed - changed} ids of the donor's found in {it.Twin}");
                        continue;
                    }

                    if (it.Altar != null) it.Altar.Make(pack, it.Clone, id => items.Find(x => x.Clone != null && (x.Twin == id || (!x.Added && x.Donor == id)))?.Clone);
                    else if (it.Clone is StructureData made)
                    {
                        OfferHeroes(pack, (StructureData)it.Src, made, v, missing, heroUnits);
                        OfferUnits(pack, it.Donor, (StructureData)it.Src, made, v, items);
                    }

                    if (it.Rule?.Calls != null && it.Clone is AbstractAbilityData)
                        DoW4Factions.Abilities.SetCalled(pack, it.Rule, items.Find(x => x.Clone is UnitData && (x.Twin == it.Rule.Calls || (x.Extra == null && x.Donor == it.Rule.Calls)))?.Clone as UnitData);
                    if (it.Kind == "unit" && it.Extra?.Equipment != null && items.Find(x => x.Kind == "upgrade" && x.Extra == it.Extra && x.Twin == it.Extra.Equipment)?.Clone is UpgradeData own &&
                        DoW4Factions.Native.Loadout((UnitData)it.Clone) is { } gun)
                    {
                        gun.PreInstalledUpgradeData = own;
                        pack.EquipmentUpgrades.Add((items.Find(x => x.Clone == own).Donor, own._identifier));
                        Plugin.Note($"hive {pack.Id}: {it.Twin} shows its weapon as {own._identifier}");
                    }

                    if (it.Kind == "unit" && it.Extra?.Bought.Count > 0)
                        Native.BuyOwn(pack, (UnitData)it.Clone, items.Where(x => x.Kind == "upgrade" && x.Extra == it.Extra && x.Twin != it.Extra.Equipment && x.Clone != null)
                            .Select(x => (x.Donor, (UpgradeData)x.Clone)).ToList());
                    if (it.Clone is UnitData unit)
                        (it.Extra ?? pack.SpecForDonor(it.Donor))?.Own?.Fit(pack, unit, id => items.Find(x => !x.Added && x.Clone != null && x.Donor == id)?.Clone);
                    shared += FixUp(pack, it);
                }
                catch (Exception e)
                {
                    Plugin.Note($"hive {pack.Id}: {it.Kind} {it.Twin} rewrite failed: {e.Message}");
                }
            }

            if (items.Exists(x => x.File && x.Clone != null)) OwnData.Price(items.Select(x => x.Clone).OfType<StructureData>());
            Wargear.Fix(pack, items.Where(x => x.Clone is UnitData).Select(x => ((UnitData)x.Clone, x.Extra ?? pack.SpecForDonor(x.Donor))).ToList(),
                items.Where(x => x.Clone is UpgradeData).Select(x => ((UpgradeData)x.Src, (UpgradeData)x.Clone)).ToList());
            Leaders.Fix(pack, items.Where(x => x.Clone is UnitData).Select(x => ((UnitData)x.Clone, x.Donor, x.Extra ?? pack.SpecForDonor(x.Donor))).ToList());
            Native.CheckResearch(pack, items.Where(x => x.Clone is ResearchData).Select(x => (ResearchData)x.Clone).ToList());
            Rewritten += v.Changed;
            // stats lines now: units first (step 1), then the structure twins' build options (step 2) added their price and time
            Units.FlushStats();
            Plugin.Note($"hive {pack.Id}: build options priced {Units.OptionsPriced - op0}; projectile links read back after registration: " +
                        $"{Units.LinksOk - lo0} linked, {Units.LinksBad - lb0} not linked");

            // 3. register; abilities with a rule before the units that name them
            Leaders.Register(pack);
            foreach (var it in items.OrderBy(x => x.Rule == null))
            {
                if (it.Clone == null) continue;
                if (Trace) Plugin.Note($"hive trace: register {it.Kind} {it.Twin}");
                try
                {
                    switch (it.Clone)
                    {
                        case UnitData u:
                            u.Register();
                            Units_++;
                            break;
                        case StructureData s:
                            Teleporter.Fit(pack, s);
                            s.Register();
                            Structures++;
                            break;
                        case ConstructionOptionData c:
                            c.Register();
                            Constructions++;
                            break;
                        case UpgradeData g:
                            g.Register();
                            Upgrades++;
                            break;
                        case ResearchData r:
                            r.Register();
                            Researches++;
                            break;
                        case StratagemData st:
                            DoW4Factions.Stratagems.Forces(st);
                            Smoke.Stratagem(pack, st);
                            st.Register();
                            Stratagems++;
                            break;
                        case AbstractAbilityData ab:
                            ab.Register();
                            if (it.Rule != null && it.Rule.By == null) it.Rule.Carrier?.Register();   // a "by" copy is an entry of its own
                            Abilities++;
                            break;
                    }
                }
                catch (Exception e)
                {
                    Plugin.Note($"hive {pack.Id}: {it.Kind} {it.Twin} not registered: {e.Message}");
                }
            }

            RepairUpgrades(pack, items);
            Wargear.Report(pack, items.Where(x => x.Clone is UnitData).Select(x => (UnitData)x.Clone).ToList(), items.Where(x => x.Clone is UpgradeData).Select(x => x.Twin).ToList());
            PanelRow.Census(pack, items.Where(x => x.Clone is UnitData).Select(x => (x.Donor, (UnitData)x.Clone)));

            // drop the twins that did not make it
            Units.ReadBackPrices();
            int dropped = 0;
            foreach (var it in items)
            {
                if (it.Clone != null && Registered(it))
                {
                    if (it.Extra != null && it.Kind == "unit") pack.ExtraUnits.Add((it.Donor, it.Twin));
                    else if (it.Added) continue;
                    else if (it.Kind == "unit") pack.TwinUnits.Add((it.Donor, it.Twin));
                    else if (it.Kind == "structure") pack.TwinStructures.Add((it.Donor, it.Twin));
                    else if (it.Kind == "upgrade") pack.TwinUpgrades.Add(it.Twin);
                    continue;
                }

                dropped++;
                if (it.Added) continue;
                pack.ToTwin.Remove(it.Donor);
                Packs.ToDonor.Remove(it.Twin);
            }

            Ready = Packs.ToDonor.Count > 0;
            foreach (var it in items.Where(x => !x.Added))
                foreach (var suffix in new[] { "_name", "_description", "_role" })
                    pack.Alias(it.Donor + suffix, it.Twin + suffix);
            Names.ForgetFallbacks();
            Plugin.Note($"hive {pack.Id}: {Units_ - u0} units, {Structures - s0} structures, {Constructions - c0} construction options, {Upgrades - g0} upgrades, " +
                        $"{Researches - r0} research, {Stratagems - st0} stratagems, {Abilities - a0} abilities, {dropped} dropped; " +
                        $"{v.Changed} ids/references rewritten, {shared} shared sub-objects, {sw.ElapsedMilliseconds} ms");
            if (Plugin.CensusOn)
            {
                var list = new List<string>();
                foreach (var it in items)
                    if (it.Clone != null) list.Add(it.Kind + "\t" + it.Donor + "\t" + it.Twin);
                list.Sort(StringComparer.Ordinal);
                try
                {
                    System.IO.File.WriteAllLines(System.IO.Path.Combine(Plugin.DebugDir, "twins_" + pack.Id + ".tsv"), list);
                }
                catch
                {
                }
            }
        }

        /// <summary>
        /// Registering an upgrade makes the game fill the simulation's effects again from the authoring objects (the UnitData an
        /// effect names), so an id rewritten in step 2 can be a donor id again: the upgraded unit then is the donor's, with the
        /// donor's stats and name. Looked for and put right in the twin's own registered data; never in objects the donor uses.
        /// </summary>
        static void RepairUpgrades(Pack pack, List<Item> items)
        {
            int ups = 0, ids = 0, sharedUps = 0;
            string first = null;
            foreach (var it in items)
            {
                if (it.Kind != "upgrade" || it.Clone == null) continue;
                try
                {
                    if (!UpgradeData.TryGetData(it.Twin, out var reg) || reg?.SimulationData == null) continue;
                    var own = new Graph.Visitor { MaxDepth = 12 };
                    Graph.Walk(reg.SimulationData, own);
                    var donor = new Graph.Visitor { MaxDepth = 12 };
                    var src = ((UpgradeData)it.Src).SimulationData;
                    if (src != null) Graph.Walk(src, donor);
                    if (own.Visited.Overlaps(donor.Visited))
                    {
                        sharedUps++;
                        continue;
                    }

                    var fix = new Graph.Visitor
                    {
                        MaxDepth = 12,
                        Text = s => pack.ToTwin.TryGetValue(s, out var t) || pack.Native.SwapIds.TryGetValue(s, out t) ? t : s,
                        Seen = (path, s) => { if (first == null && pack.ToTwin.ContainsKey(s)) first = it.Twin + path + " = " + s; }
                    };
                    Graph.Walk(reg.SimulationData, fix);
                    if (fix.Changed == 0) continue;
                    ups++;
                    ids += fix.Changed;
                }
                catch (Exception e)
                {
                    Plugin.Note($"hive {pack.Id}: upgrade {it.Twin} not checked after registration: {e.Message}");
                }
            }

            Plugin.Note($"hive {pack.Id}: after registration {ups} upgrades named donor ids again, {ids} put right{(first != null ? " (first: " + first + ")" : "")}, {sharedUps} share data with the donor and were left");
        }

        static bool Registered(Item it)
        {
            switch (it.Kind)
            {
                case "unit": return UnitData.TryGetData(it.Twin, out _);
                case "structure": return StructureData.TryGetData(it.Twin, out _);
                case "construction": return ConstructionOptionData.TryGetData(it.Twin, out _);
                case "upgrade": return UpgradeData.TryGetData(it.Twin, out _);
                case "research": return ResearchData.TryGetData(it.Twin, out _);
                case "stratagem": return StratagemData.TryGetData(it.Twin, out _);
                case "ability": return AbstractAbilityData.TryGetData(it.Twin, out _);
            }

            return false;
        }

        // On the rewritten clone only, before Register creates the simulation's production options.
        static void DropUnits(Pack pack, StructureData s)
        {
            var list = s.UnitySystemData?._list;
            if (list == null || pack.Native.DropUnits.Count == 0) return;
            for (int i = list.Count - 1; i >= 0; --i)
            {
                var option = list[i]?.TryCast<UnitBuildOptionData>();
                if (option == null) continue;
                var id = OptionUnit(option);
                if (id == null || !pack.Native.DropUnits.Exists(x => x == id || (pack.ToTwin.TryGetValue(x, out var twin) && id == twin))) continue;
                list.RemoveAt(i);
                Plugin.Note($"native {pack.Id}: {s._identifier} no longer offers {id}");
            }
        }

        static string OptionUnit(UnitBuildOptionData b) => b.Unit != null ? b.Unit._identifier : b.SimulationData?.UnitIdentifier;

        /// <summary>
        /// A commander no building offers could be picked in the lobby but never be made, by a player or the AI. So every
        /// building twin that makes another commander of the pack gets a build option for him too: a copy of that
        /// commander's (conditions, price, time; units.json `cost` and `time` of his own come on top), renamed to him.
        /// </summary>
        static void OfferHeroes(Pack pack, StructureData src, StructureData s, Graph.Visitor rewrite, List<Hero> missing, Dictionary<string, UnitData> units)
        {
            if (missing.Count == 0 || s.UnitySystemData?._list == null) return;
            var like = Units.Find<UnitBuildOptionData>(s.UnitySystemData).FirstOrDefault(b => OptionUnit(b) is string id && pack.HeroById.ContainsKey(id));
            if (like == null) return;
            string likeId = OptionUnit(like);
            foreach (var hero in missing)
            {
                if (pack.Native.Offers.Exists(o => o.Unit == hero.Id)) continue; // units.json "offers" sells him, at a price of his own
                var spare = (StructureData)Graph.Runtime(U.Instantiate(src));
                rewrite.Visited.Clear();
                Graph.Walk((Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)(object)spare, rewrite);
                foreach (var item in spare.UnitySystemData._list)
                {
                    var option = item?.TryCast<UnitBuildOptionData>();
                    if (option == null || OptionUnit(option) != likeId) continue;
                    var from = option.Unit;
                    Graph.Walk(option, new Graph.Visitor
                    {
                        Text = x => x == likeId ? hero.Id : x,
                        Asset = x => x != null && from != null && x.Pointer == from.Pointer ? units[hero.Id] : x,
                        MaxDepth = 12
                    });
                    option.Unit = units[hero.Id];
                    if (option.SimulationData != null) option.SimulationData.UnitIdentifier = hero.Id;
                    s.UnitySystemData._list.Add(item);
                    Plugin.Note($"hive {pack.Id}: {s._identifier} makes {hero.Id} too, like {likeId} (no building of {pack.Donor} makes {hero.Donor})");
                    break;
                }
            }
        }

        /// <summary>units.json "offers": a build option for one more unit, copied from the option of a unit the building makes already.</summary>
        static void OfferUnits(Pack pack, string donorId, StructureData src, StructureData s, Graph.Visitor rewrite, List<Item> items)
        {
            if (s.UnitySystemData?._list == null) return;
            foreach (var offer in pack.Native.Offers)
            {
                if (!donorId.StartsWith(offer.Structure, StringComparison.Ordinal)) continue;
                var unit = items.FirstOrDefault(x => x.Kind == "unit" && x.Clone != null && (x.Twin == offer.Unit || (x.Extra == null && x.Donor == offer.Unit)));
                if (unit == null || !pack.ToTwin.TryGetValue(offer.Like, out var likeId))
                {
                    Plugin.Note($"hive {pack.Id}: {s._identifier} cannot offer {offer.Unit}: {(unit == null ? "no such unit" : offer.Like + " has no twin")}");
                    continue;
                }

                var data = (UnitData)unit.Clone;
                if (offer.Marks)
                {
                    var tags = Native.JoinTags(items.FirstOrDefault(x => x.Kind == "unit" && x.Extra == null && x.Donor == offer.Like)?.Src as UnitData, data, true);
                    if (tags.Count > 0) Plugin.Note($"hive {pack.Id}: {unit.Twin} takes the marks of {likeId}: {string.Join(", ", tags)}");
                }

                // a unit no building of the game makes can lack its base unit ("" on the flamer squad): the paid squad then never comes out,
                // because ProductionSystem.FinishProduction throws on every tick and takes the rest of the tick with it. The game's own units without a base name themselves.
                if (string.IsNullOrEmpty(data.BaseUnitIdentifier))
                {
                    data.BaseUnitIdentifier = unit.Twin;
                    if (data.SimulationData != null) data.SimulationData.BaseUnitIdentifier = unit.Twin;
                    Plugin.Note($"hive {pack.Id}: {unit.Twin} had no base unit, it is its own now");
                }

                if (offer.Rating > 0 && data.SimulationData != null)
                {
                    int r = data.SimulationData._rating;
                    Units.SetI(data.SimulationData._skirmishOverrides, "OVERRIDE_KEY_Rating", "rating", ref r, offer.Rating);
                    data.SimulationData._rating = r;
                    Plugin.Note($"hive {pack.Id}: {unit.Twin} is worth {data.SimulationData.Rating} to a computer player");
                }

                var spare = (StructureData)Graph.Runtime(U.Instantiate(src));
                rewrite.Visited.Clear();
                Graph.Walk((Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)(object)spare, rewrite);
                bool done = false;
                foreach (var item in spare.UnitySystemData._list)
                {
                    var option = item?.TryCast<UnitBuildOptionData>();
                    if (option == null || OptionUnit(option) != likeId) continue;
                    var from = option.Unit;
                    Graph.Walk(option, new Graph.Visitor
                    {
                        Text = x => x == likeId ? unit.Twin : x,
                        Asset = x => x != null && from != null && x.Pointer == from.Pointer ? data : x,
                        MaxDepth = 12
                    });
                    option.Unit = data;
                    option.Id = Guid.NewGuid().ToString();
                    var sim = option.SimulationData;
                    if (sim != null)
                    {
                        sim.UnitIdentifier = unit.Twin;
                        Units.SetPrice(sim, offer.Price, offer.Time);
                    }

                    if (offer.Needs != null) Need(pack, s, option, offer.Needs, items);
                    s.UnitySystemData._list.Add(item);
                    done = true;
                    break;
                }

                Plugin.Note($"hive {pack.Id}: {s._identifier} {(done ? "makes" : "has no option of " + likeId + " to copy for")} {unit.Twin}");
            }
        }

        /// <summary>
        /// An offer's "needs": the game's own condition HasStructure on the build option, counting finished buildings of that very id
        /// (an upgraded production building is a building of its own, ..._s2). The button is shown all the time then, grey while he
        /// cannot be bought: with the reason in the tooltip while the building is missing, without one while the hero is in the army already.
        /// </summary>
        static void Need(Pack pack, StructureData s, UnitBuildOptionData option, string donor, List<Item> items)
        {
            var needed = items.FirstOrDefault(x => x.Kind == "structure" && x.Clone != null && x.Donor == donor);
            if (needed == null)
            {
                Plugin.Note($"hive {pack.Id}: {option.UnitIdentifier} needs {donor}, which is no building of the pack: sold without it");
                return;
            }

            string key = "condition" + pack.Infix + "needs_" + needed.Twin;
            Names.Compose(pack, key, "Requires an upgraded {0}", needed.Twin, "production building");
            option.HideIfConditionsFail = false;
            var conditions = option.Conditions ??= new ConditionDataList();
            foreach (var item in conditions._list)
                if (item?.TryCast<IsHeroUnspawnedConditionData>() is { } once)
                    once.DisplayInToolTip = false;   // the game has no text for it, only an empty line

            conditions.Add(new HasStructureConditionData
            {
                Id = Guid.NewGuid().ToString(), DisplayInToolTip = true, OnlyDisplayTooltipWhenConditionFail = true, LocaOverride = key, Structure = (StructureData)needed.Clone,
                SimulationData = new KingArt.BattleLib.Data.Conditions.HasStructureConditionSimulationData { StructureIdentifier = needed.Twin, Amount = 1 }
            });
            Plugin.Note($"hive {pack.Id}: {option.UnitIdentifier} from {s._identifier} needs {needed.Twin} (\"{pack.Names[key]}\")");
        }

        /// <summary>Per-kind touches after the rewrite; returns how many system-data items are still shared with the donor (should be 0).</summary>
        static int FixUp(Pack pack, Item it)
        {
            int shared = 0;
            switch (it.Clone)
            {
                case UnitData u:
                {
                    var src = (UnitData)it.Src;
                    u.SpawnlordTags?.Clear(); // tag spawns pick donor ids; pack slots get translated
                    shared += Shared(src.UnitySystemData, u.UnitySystemData);
                    DropCampaign(pack, u);
                    DoW4Factions.Abilities.Link(pack, it.Donor, u);
                    Native.DropUpgrades(pack, it.Donor, u);
                    if (it.Extra == null) Native.SetLook(pack, it.Donor, u);
                    else Native.SetCards(pack, it.Extra, u);
                    var spec = it.Extra ?? pack.SpecForDonor(it.Donor);
                    // a commander's card is the one pack.json names (the lobby shows it too): by its donor's name alone Abaddon got the daemon prince's
                    var hero = it.Extra == null ? pack.Heroes.Find(h => h.Donor == it.Donor)?.Card : null;
                    var card = spec?.Card ?? hero ?? pack.Map.ModelForText(it.Donor.ToLowerInvariant());
                    if (!Cards.Has(pack, card)) card = null;
                    foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
                    {
                        if (card != null)
                        {
                            ui.CardSquareIdentifier = pack.CardPrefix + card;
                            ui.CardIdentifier = pack.CardPrefix + (Cards.Has(pack, "cut/" + card) ? TallCard.Prefix : "") + card;
                            ui.CutOutImageIdentifier = Cards.CutKey(pack, card);
                        }

                        ui.LocaKeyNameOverride = ui.LocaKeyDescriptionOverride = ui.LocaKeyRoleOverride = it.Twin;
                        ui._cachedLocaKeyName = ui._cachedLocaKeyDescription = ui._cachedLocaKeyRole = null;
                        ui.SubFactionOverrides?.Clear();
                        Units.SetSign(spec, it.Twin, ui);
                    }

                    break;
                }
                case ConstructionOptionData c:
                {
                    // the twin's own StructureIdentifier is empty until Register fills it from the preview structure
                    var built = ((ConstructionOptionData)it.Src).SimulationData?.StructureIdentifier;
                    if (built != null && pack.ToTwin.TryGetValue(built, out var tb)) built = tb;
                    var model = pack.Map.NameFor(built);
                    if (it.Altar != null) built = it.Altar.Id;
                    model = it.Altar != null ? pack.Map.NameFor(built) : model;
                    if (it.Altar == null && Icons.ForBuilding(pack, it.Donor) is string drawn)
                    {
                        c.CardIdentifier = drawn;
                        c.SubFactionOverrides?.Clear();
                    }
                    else if (built != null && Cards.Has(pack, model))
                    {
                        c.CardIdentifier = pack.CardPrefix + model;
                        c.SubFactionOverrides?.Clear();   // Space Marines: another picture per chapter
                    }
                    else Plugin.Note($"hive {pack.Id}: {it.Twin} keeps the donor's picture in the build menu ({built} -> {model ?? "no model"}, no card)");
                    if (it.Altar != null) it.Altar.Price(c);
                    else Units.ScaleConstruction(pack, (ConstructionOptionData)it.Src, c);
                    break;
                }
                case StructureData s:
                {
                    var src = (StructureData)it.Src;
                    s.SpawnlordTags = null;
                    shared += Shared(src.UnitySystemData, s.UnitySystemData);
                    DropUnits(pack, s);
                    Native.DropResearch(pack, s);
                    Units.ScaleStructure(pack, src, s);
                    if (it.Altar != null) it.Altar.Speed(src, s);
                    else try
                    {
                        Units.ScaleBuildOptions(pack, src, s);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"hive {pack.Id}: build option prices of {it.Twin} failed: {e.Message}");
                    }

                    Units.LimitOptions(pack, s);
                    var model = pack.Map.NameFor(it.Twin);
                    if (!Cards.Has(pack, model)) model = null;
                    foreach (var ui in Units.Find<UIEntityData>(s.UnitySystemData))
                    {
                        if (model != null) ui.CardIdentifier = ui.CardSquareIdentifier = pack.CardPrefix + model;
                        ui.LocaKeyNameOverride = ui.LocaKeyDescriptionOverride = ui.LocaKeyRoleOverride = it.Twin;
                        ui._cachedLocaKeyName = ui._cachedLocaKeyDescription = ui._cachedLocaKeyRole = null;
                        ui.SubFactionOverrides?.Clear();
                    }

                    break;
                }
            }

            return shared;
        }

        static readonly System.Text.RegularExpressions.Regex Mission = new System.Text.RegularExpressions.Regex(@"_c\d\dm\d\d_");

        /// <summary>
        /// An ability made for one campaign mission (its id names it: abi_spm_primarch_c04m14_boost_allies) stayed on the
        /// donor's skirmish unit. A twin does not get it. What it does is logged once, from the game's own data.
        /// </summary>
        static void DropCampaign(Pack pack, UnitData u)
        {
            var list = u.UnitySystemData?._list;
            if (list == null) return;
            for (int i = list.Count - 1; i >= 0; i--)
            {
                var link = list[i]?.TryCast<AbilityLinkData>();
                var id = link?.Ability?._identifier;
                if (id == null || !Mission.IsMatch(id)) continue;
                if (Plugin.CensusOn)
                {
                    var what = new List<string>();
                    Graph.Walk(link.Ability, new Graph.Visitor { Seen = (p, x) => { if (x.Length > 0) what.Add(p + "=" + x); }, Value = (p, x) => what.Add(p + "=" + x), MaxDepth = 12 });
                    Plugin.Note($"hive {pack.Id}: {id}: {string.Join(" ", what)}");
                }

                list.RemoveAt(i);
                Plugin.Note($"hive {pack.Id}: {u._identifier} goes without {id} (made for a campaign mission)");
            }
        }

        static int Shared(KingArt.ListWrapper.SystemDataList a, KingArt.ListWrapper.SystemDataList b)
        {
            if (a == null || b == null) return 0;
            if (a.Pointer == b.Pointer) return 1000;
            int n = 0;
            var pa = new HashSet<IntPtr>();
            foreach (var x in a._list)
                if (x != null)
                    pa.Add(x.Pointer);
            foreach (var x in b._list)
                if (x != null && pa.Contains(x.Pointer))
                    n++;
            return n;
        }

        // ---- slot translation at the spawn points ----

        static int _slotPatched, _stratLogged;

        public static void Install(Harmony h)
        {
            Pre(h, AccessTools.Method(typeof(KingArt.BattleLib.Control.Actions.AbstractSpawnStructureAction), "SpawnStructure", new[] { typeof(string) }),
                nameof(SpawnStructure));
            var su = AccessTools.TypeByName("KingArt.BattleLib.Util.SpawnUtil");
            if (su != null)
                foreach (var m in AccessTools.GetDeclaredMethods(su))
                {
                    var ps = m.GetParameters();
                    if (m.Name == "SpawnStructure" && ps.Length > 2 && ps[1].ParameterType == typeof(BattleSlotId) && ps[2].ParameterType == typeof(string))
                        Pre(h, m, nameof(SpawnUtilStructure));
                }

            foreach (var t in new[]
                     {
                         typeof(KingArt.BattleLib.Control.Actions.SpawnUnitAction), typeof(KingArt.BattleLib.Control.Actions.SpawnUnitByTagAction),
                         typeof(KingArt.BattleLib.Control.Actions.SpawnUnitInTransitAction), typeof(KingArt.BattleLib.Control.Actions.SpawnUnitWithModelAction)
                     })
            {
                var m = AccessTools.DeclaredMethod(t, "Execute");
                if (m != null) Pre(h, m, nameof(SpawnUnit));
            }

            // Lookups by identifier for a slot (the AI and scripts ask in donor ids). Each gets a typed prefix
            // (BattleSlotId __i, ref string __j): HarmonyX writes `object[] __args` back for by-ref parameters only, so
            // the prefix these methods had until batch 7 (SlotArgs, __args[i] = twin) never changed what the game
            // looked up. [Test] SlotLookups picks which of them translate: construction (default) = the three
            // ConstructionSystem lookups the AI's building agents use; all; off. The others count what they are asked.
            foreach (var t in new[]
                     {
                         typeof(KingArt.BattleLib.Construction.ConstructionSystem), typeof(KingArt.BattleLib.Production.ProductionSystem),
                         typeof(KingArt.BattleLib.Upgrades.UpgradeSystem), typeof(KingArt.BattleLib.Research.ResearchSystem),
                         typeof(KingArt.BattleLib.Stratagem.StratagemSystem)
                     })
            {
                foreach (var m in AccessTools.GetDeclaredMethods(t))
                {
                    if (m.IsAbstract || m.ContainsGenericParameters) continue;
                    var ps = m.GetParameters();
                    int slot = -1;
                    var strs = new List<int>();
                    for (int i = 0; i < ps.Length; i++)
                    {
                        if (ps[i].ParameterType == typeof(BattleSlotId)) slot = i;
                        if (ps[i].ParameterType == typeof(string)) strs.Add(i);
                    }

                    if (slot < 0 || strs.Count == 0) continue;
                    if (m.Name.StartsWith("<", StringComparison.Ordinal) || m.Name.StartsWith("Register", StringComparison.Ordinal)) continue;
                    bool construction = t == typeof(KingArt.BattleLib.Construction.ConstructionSystem) && ConstructionLookups.Contains(m.Name);
                    var look = new Look
                    {
                        Name = t.Name.Replace("System", "") + "." + m.Name,
                        Construction = construction,
                        Active = Lookups == "all" || (Lookups == "construction" && construction)
                    };
                    bool hooked = true;
                    foreach (var j in strs)
                    {
                        var pre = typeof(Hive).GetMethod("L" + slot + j, System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static);
                        if (pre == null)
                        {
                            Plugin.Note($"hive: no prefix for {t.Name}.{m.Name} (slot at {slot}, id at {j}): looked up as asked");
                            hooked = false;
                            continue;
                        }

                        try
                        {
                            h.Patch(m, prefix: new HarmonyMethod(pre));
                        }
                        catch (Exception e)
                        {
                            Plugin.Note($"could not hook {t.Name}.{m.Name}: {e.Message}");
                            hooked = false;
                        }
                    }

                    if (!hooked) continue;
                    Looks[m] = look;
                    LooksBySignature[Signature(m)] = look;
                    _slotPatched++;
                    if (look.Active) _slotActive++;
                }
            }

            Pre(h, AccessTools.Method(typeof(KingArt.BattleLib.Stratagem.StratagemSystem), "RegisterStratagem"), nameof(RegisterStratagem));
            DoW4Factions.Stratagems.Install(h);
            Plugin.Note($"hive: {_slotPatched} slot lookups hooked, {_slotActive} translate a donor id to the slot's own (SlotLookups={Lookups})");
        }

        /// <summary>StratagemSystem.RegisterStratagem prefix (after the slot's whitelist check): pack slots get the twin. Its id in the slot's table: Stratagems.cs.</summary>
        public static void RegisterStratagem(ref string __0, BattleSlotId __1)
        {
            var n = Translate((int)__1, __0);
            if (n != __0 && _stratLogged++ < 12) Plugin.Note($"hive: stratagem {__0} for slot {(int)__1} -> {n}");
            T($"RegisterStratagem {__0} slot {(int)__1} -> {n}");
            __0 = n;
        }

        static void Pre(Harmony h, System.Reflection.MethodBase m, string prefix, bool quiet = false)
        {
            if (m == null) return;
            try
            {
                h.Patch(m, prefix: new HarmonyMethod(typeof(Hive), prefix));
                if (!quiet) Plugin.Note($"hooked {m.DeclaringType?.Name}.{m.Name}");
            }
            catch (Exception e)
            {
                Plugin.Note($"could not hook {m.DeclaringType?.Name}.{m.Name}: {e.Message}");
            }
        }

        public static void SpawnStructure(KingArt.BattleLib.Control.Actions.AbstractSpawnStructureAction __instance, ref string __0)
        {
            if (!Ready || __0 == null) return;
            try
            {
                var n = Translate((int)__instance._battleSlotId, __0);
                T($"SpawnStructure action {__0} slot {(int)__instance._battleSlotId} -> {n}");
                if (n != __0)
                {
                    __0 = n;
                    SpawnsTranslated++;
                    var sa = __instance.TryCast<KingArt.BattleLib.Control.Actions.SpawnStructureAction>();
                    if (sa != null) sa._identifier = n; // keeps the action (and spawn logs) truthful
                }
            }
            catch
            {
            }
        }

        public static void SpawnUtilStructure(BattleSlotId __1, ref string __2)
        {
            if (!Ready || __2 == null) return;
            var n = Translate((int)__1, __2);
            T($"SpawnUtil.SpawnStructure {__2} slot {(int)__1} -> {n}");
            if (n != __2)
            {
                __2 = n;
                SpawnsTranslated++;
            }
        }

        public static void SpawnUnit(KingArt.BattleLib.Control.Actions.SpawnUnitAction __instance)
        {
            if (!Ready) return;
            try
            {
                var id = __instance.Identifier;
                if (id == null) return;
                var n = Translate((int)__instance.BattleSlotId, id);
                T($"SpawnUnit action {__instance.GetIl2CppType().Name} {id} slot {(int)__instance.BattleSlotId} -> {n}");
                if (n != id)
                {
                    __instance.Identifier = n;
                    SpawnsTranslated++;
                }
            }
            catch
            {
            }
        }

        // ---- lookups by identifier for a slot ----

        /// <summary>[Test] SlotLookups: construction | all | off.</summary>
        internal static string Lookups = "construction";

        static readonly HashSet<string> ConstructionLookups = new HashSet<string>
            { "GetConstructionOptionByIdentifier", "TryGetConstructionOptionByIdentifier", "TryGetConstructionOptionId" };

        sealed class Look
        {
            public string Name;
            public bool Active, Construction;
            public int Translated, AsAsked;
        }

        static readonly Dictionary<System.Reflection.MethodBase, Look> Looks = new Dictionary<System.Reflection.MethodBase, Look>();
        static readonly Dictionary<string, Look> LooksBySignature = new Dictionary<string, Look>();

        static string Signature(System.Reflection.MethodBase m) => m.DeclaringType?.FullName + "::" + m;
        /// <summary>(slot, twin id) -> 1: the slot has a construction option for it; -n: asked n times, not there (given up after 5).</summary>
        static readonly Dictionary<(int, string), int> OptionThere = new Dictionary<(int, string), int>();
        static int _slotActive, _optionLines;
        [ThreadStatic] static bool _inLook;

        /// <summary>Game.SetupBattle prefix: a new battle has new option tables.</summary>
        internal static void ResetLookups()
        {
            OptionThere.Clear();
            _optionLines = 0;
            foreach (var l in LooksBySignature.Values) l.Translated = l.AsAsked = 0;
        }

        public static void L01(System.Reflection.MethodBase __originalMethod, BattleSlotId __0, ref string __1) => Lookup(__originalMethod, (int)__0, ref __1);
        public static void L02(System.Reflection.MethodBase __originalMethod, BattleSlotId __0, ref string __2) => Lookup(__originalMethod, (int)__0, ref __2);
        public static void L10(System.Reflection.MethodBase __originalMethod, BattleSlotId __1, ref string __0) => Lookup(__originalMethod, (int)__1, ref __0);
        public static void L12(System.Reflection.MethodBase __originalMethod, BattleSlotId __1, ref string __2) => Lookup(__originalMethod, (int)__1, ref __2);
        public static void L14(System.Reflection.MethodBase __originalMethod, BattleSlotId __1, ref string __4) => Lookup(__originalMethod, (int)__1, ref __4);
        public static void L21(System.Reflection.MethodBase __originalMethod, BattleSlotId __2, ref string __1) => Lookup(__originalMethod, (int)__2, ref __1);
        public static void L41(System.Reflection.MethodBase __originalMethod, BattleSlotId __4, ref string __1) => Lookup(__originalMethod, (int)__4, ref __1);
        public static void L43(System.Reflection.MethodBase __originalMethod, BattleSlotId __4, ref string __3) => Lookup(__originalMethod, (int)__4, ref __3);

        static void Lookup(System.Reflection.MethodBase m, int slot, ref string id)
        {
            if (!Ready || id == null || _inLook) return;
            try
            {
                var n = Translate(slot, id);
                if (ReferenceEquals(n, id) || n == id) return;
                if (!Looks.TryGetValue(m, out var look))
                {
                    // Harmony's __originalMethod need not be the object reflection gave Install: find it by signature once
                    if (m == null || !LooksBySignature.TryGetValue(Signature(m), out look)) return;
                    Looks[m] = look;
                }

                if (!look.Active || (look.Construction && !HasOption(slot, n, id)))
                {
                    look.AsAsked++;
                    return;
                }

                T($"{look.Name} slot {slot}: {id} -> {n}");
                id = n;
                look.Translated++;
                ArgsTranslated++;
            }
            catch
            {
            }
        }

        /// <summary>
        /// A construction lookup is only turned to the twin when the slot has that option (a slot gets the options of
        /// its faction; a twin's faction is the donor's, so it should). Asked once per slot and id, through the
        /// game's own lookup with the prefixes standing aside.
        /// </summary>
        static bool HasOption(int slot, string twin, string asked)
        {
            OptionThere.TryGetValue((slot, twin), out var known);
            if (known == 1) return true;
            if (known <= -5) return false;
            bool there = false;
            string what;
            _inLook = true;
            try
            {
                var cs = KingArt.BattleLib.Battle.ConstructionSystem;
                if (cs == null) return false; // no battle yet: asked again next time
                there = cs.TryGetConstructionOptionByIdentifier((BattleSlotId)slot, twin, out var mine) && mine != null;
                what = there ? $"{mine.Identifier} status {mine.Status}" : "none";
                if (cs.TryGetConstructionOptionByIdentifier((BattleSlotId)slot, asked, out var donors) && donors != null)
                    what += $"; asked for {asked}: {donors.Identifier} status {donors.Status}";
            }
            catch (Exception e)
            {
                if (_optionLines++ < 60) Plugin.Note($"hive: slot {slot} construction option for {twin} could not be asked ({e.GetType().Name}: {e.Message}); looked up as asked");
                return false;
            }
            finally
            {
                _inLook = false;
            }

            OptionThere[(slot, twin)] = there ? 1 : known - 1;
            if (_optionLines++ < 60)
                Plugin.Note($"hive: slot {slot} construction option for {twin}: {what}" + (there ? "" : "; looked up as asked"));
            return there;
        }

        /// <summary>Census: per lookup, how often a donor id was turned into the slot's own and how often it was left as asked.</summary>
        internal static string LookupReport()
        {
            var a = new List<string>();
            var b = new List<string>();
            foreach (var l in LooksBySignature.Values)
            {
                if (l.Translated > 0) a.Add($"{l.Name} {l.Translated}");
                if (l.AsAsked > 0) b.Add($"{l.Name} {l.AsAsked}");
            }

            a.Sort(StringComparer.Ordinal);
            b.Sort(StringComparer.Ordinal);
            return $"hive lookups (SlotLookups={Lookups}): donor id turned into the slot's own [{string.Join(", ", a)}]; donor id on a pack slot left as asked [{string.Join(", ", b)}]";
        }
    }
}