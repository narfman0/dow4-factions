using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using HarmonyLib;
using KingArt.BattleLib.Combat;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Public.Control.Actions;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// Upgrades that put another model into a squad: a big shoota for one Shoota Boy, a power sword for the sergeant. Such an
    /// upgrade names the model it puts in and, mostly, the models it may take out. The squads of a pack are made of copies with
    /// ids of their own (Units.Apply), so an upgrade twin that still named the game's models found nobody to replace, and the game
    /// greyed it out. Here the lists get the pack's copies, and the model put in becomes a copy with the squad's numbers.
    /// A squad without numbers of its own keeps the game's models, and so do its upgrades.
    /// </summary>
    internal static class Wargear
    {
        /// <summary>[Test] StockWargear: leave the upgrades as they were, to see the fault.</summary>
        internal static bool Off;

        /// <summary>[Test] SwapBodies: what an upgrade replaced falls over dead, as before 2026-12-30.</summary>
        internal static bool Bodies;

        /// <summary>Models and vehicles an upgrade took out of their unit. They are gone, not dead: Overlay must not let them fall over.</summary>
        static readonly ConcurrentDictionary<int, bool> Taken = new ConcurrentDictionary<int, bool>();

        internal static void Install(Harmony h)
        {
            try
            {
                h.Patch(AccessTools.Method(typeof(AbstractReplaceModelInUnitAction), "ReplaceModel"), prefix: new HarmonyMethod(typeof(Wargear), nameof(OnReplace)));
            }
            catch (Exception e)
            {
                Plugin.Note("wargear: could not hook the model swap, swapped models will die on the spot: " + e.Message);
            }

            if (Bodies) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(UnitSystem), "RemoveMember", new[] { typeof(int), typeof(EntityRemovalType) }), prefix: new HarmonyMethod(typeof(Wargear), nameof(OnRemove)));
            }
            catch (Exception e)
            {
                Plugin.Note("wargear: could not hook the removal of unit members, replaced vehicles will die on the spot: " + e.Message);
            }
        }

        /// <summary>Simulation thread, before the model is taken out.</summary>
        public static void OnReplace(int __0) => Taken[__0] = true;

        /// <summary>
        /// Simulation thread, before a member leaves the battle for good. Every upgrade that puts something else in its place ends
        /// here: "Replace" for a commander's or walker's new weapon (the game makes a new vehicle) and for a squad's new model,
        /// "Converted" where the whole unit becomes another one (dreadnoughts, tanks, some squads). Real deaths are "FatalDamage".
        /// </summary>
        public static void OnRemove(int __0, EntityRemovalType __1)
        {
            if (__1 == EntityRemovalType.Replace || __1 == EntityRemovalType.Converted) Taken[__0] = true;
        }

        internal static bool TookOut(int entity) => Taken.ContainsKey(entity);
        internal static void Forget() => Taken.Clear();

        /// <summary>One "put this model in" of an upgrade twin.</summary>
        sealed class Swap
        {
            public UpgradeData Upgrade;
            public ReplaceModelInUnitActionConfigData One;
            public ReplaceModelsInUnitActionConfigData Many;
            public string In;
            public readonly List<ModelData> Listed = new List<ModelData>();
            public readonly List<Squad> Users = new List<Squad>();

            public ModelData Model
            {
                get => One != null ? One.ModelData : Many.ReplacementModel;
                set
                {
                    if (One != null) One.ModelData = value;
                    else Many.ReplacementModel = value;
                }
            }
        }

        sealed class Squad
        {
            public UnitData Unit;
            public Units.Spec Spec;
            public readonly List<ModelData> Models = new List<ModelData>();
            public readonly HashSet<IntPtr> Offers = new HashSet<IntPtr>();
            /// <summary>The game's models that can stand in it: those it comes with and those its upgrades put in.</summary>
            public readonly HashSet<string> Reach = new HashSet<string>(StringComparer.Ordinal);
            public bool LastStand => Unit._identifier.EndsWith("_tls", StringComparison.Ordinal) || Unit._identifier.Contains("_tls_");
        }

        static string SourceOf(string model) => Units.SquadCopy.TryGetValue(model, out var d) ? d : model;

        static IEnumerable<string> OffersOf(UnitData u)
        {
            foreach (var sys in Units.Find<UpgradeSlotsData>(u.UnitySystemData))
            {
                if (sys.UpgradeSlots?._list == null) continue;
                foreach (var slot in sys.UpgradeSlots._list)
                    if (slot?.AvailableUpgradeOptions?._list != null)
                        foreach (var o in slot.AvailableUpgradeOptions._list)
                            if (o?.Upgrade?._identifier != null) yield return o.Upgrade._identifier;
            }
        }

        /// <summary>Between the rewrite of the twins and their registration (Hive.Prepare).</summary>
        internal static void Fix(Pack pack, List<(UnitData unit, Units.Spec spec)> units, List<(UpgradeData src, UpgradeData twin)> upgrades)
        {
            if (Off)
            {
                Plugin.Note($"wargear {pack.Id}: upgrades left as they were (test)");
                return;
            }

            try
            {
                Rewrite(pack, units, upgrades);
            }
            catch (Exception e)
            {
                Plugin.Note($"wargear {pack.Id}: failed: {e}");
            }

            try
            {
                Vehicles(pack, units, upgrades);
            }
            catch (Exception e)
            {
                Plugin.Note($"wargear {pack.Id}: vehicles failed: {e}");
            }
        }

        /// <summary>Weapons an ability that comes with the upgrade fires or switches off by id: they stay the game's own.</summary>
        static void KeepGuns(UpgradeData twin, HashSet<IntPtr> keep)
        {
            foreach (var x in twin.UpgradeEffects._list)
            {
                var ability = x?.TryCast<AssignAbilityActionConfigData>()?.Ability;
                if (ability == null) continue;
                Graph.Walk(ability, new Graph.Visitor
                {
                    Asset = a =>
                    {
                        if (a != null && a.TryCast<WeaponSharedData>() != null) keep.Add(a.Pointer);
                        return a;
                    },
                    MaxDepth = 12
                });
            }
        }

        /// <summary>
        /// A commander is a vehicle to the game, and each of his weapons is another vehicle an upgrade puts in his place, the one he starts
        /// with too. With the game's vehicle in it the numbers of units.json were gone the moment he stood on the field. The upgrade gets
        /// a copy with the unit's numbers; a unit without numbers of its own keeps the game's.
        /// </summary>
        static void Vehicles(Pack pack, List<(UnitData unit, Units.Spec spec)> units, List<(UpgradeData src, UpgradeData twin)> upgrades)
        {
            var made = new Dictionary<string, VehicleData>(StringComparer.Ordinal);
            var stock = Numbers(new Units.Spec());
            var all = units.Where(x => x.unit.Vehicles.Count > 0)
                .Select(x => (x.unit, spec: x.spec ?? new Units.Spec(), ids: new HashSet<string>(OffersOf(x.unit), StringComparer.Ordinal), hero: pack.HeroById.ContainsKey(x.unit._identifier))).ToList();
            if (all.All(x => Numbers(x.spec) == stock)) return;
            int n = 0;
            foreach (var (src, twin) in upgrades)
            {
                if (twin.UpgradeEffects?._list == null) continue;
                var users = all.Where(x => x.ids.Contains(twin._identifier)).ToList();
                // the commander himself decides: the game's template and campaign variants of him list the same weapons, and nobody fields them
                if (users.Any(x => x.hero)) users.RemoveAll(x => !x.hero);
                if (users.All(x => Numbers(x.spec) == stock)) continue;
                var donors = new HashSet<IntPtr>();
                foreach (var x in src.UpgradeEffects._list)
                    if (x != null) donors.Add(x.Pointer);
                foreach (var x in twin.UpgradeEffects._list)
                {
                    var a = x?.TryCast<ReplaceVehicleInUnitActionConfigData>();
                    var b = a == null ? x?.TryCast<ReplaceVehicleEnableDisableSubMeshesActionConfigData>() : null;
                    var now = a != null ? a.Vehicle : b?.Vehicle;
                    if (now == null) continue;
                    var (unit, spec, _, _) = users[0];
                    // two units of the pack with different numbers on one upgrade: there is only one vehicle in it
                    if (donors.Contains(x.Pointer) || users.Any(q => Numbers(q.spec) != Numbers(spec)))
                    {
                        Plugin.Note($"wargear {pack.Id}: {twin._identifier} serves units with other numbers too, or shares its effects with the donor's: {now._identifier} stays the game's");
                        continue;
                    }

                    var key = now._identifier + " " + Numbers(spec);
                    if (!made.TryGetValue(key, out var v))
                    {
                        var keep = new HashSet<IntPtr>();
                        KeepGuns(twin, keep);
                        var stem = now._identifier;
                        foreach (var p in new[] { "vehicle_", "md_" })
                            if (stem.StartsWith(p, StringComparison.Ordinal)) stem = stem.Substring(p.Length);
                        if (stem.StartsWith(pack.DonorWord + "_", StringComparison.Ordinal)) stem = stem.Substring(pack.DonorWord.Length + 1);
                        var id = "md" + pack.Infix + "wg_" + stem;
                        while (Units.ModelAlias.ContainsKey(id)) id += "_b";
                        var first = unit.Vehicles[0].Vehicle?._identifier;
                        bool own = first != null && Units.ModelAlias.TryGetValue(first, out var of) && of == now._identifier;
                        made[key] = v = Units.CopyWargearVehicle(pack, spec, now, id, keep, !own);
                    }

                    if (a != null) a.Vehicle = v;
                    else b.Vehicle = v;
                    n++;
                }
            }

            if (n > 0) Plugin.Note($"wargear {pack.Id}: {n} upgrades put another vehicle into a unit with numbers of its own: {made.Count} vehicles copied for them");
        }

        static void Rewrite(Pack pack, List<(UnitData unit, Units.Spec spec)> units, List<(UpgradeData src, UpgradeData twin)> upgrades)
        {
            var swaps = new List<Swap>();
            var keep = new HashSet<IntPtr>();
            foreach (var (src, twin) in upgrades)
            {
                if (twin.UpgradeEffects?._list == null) continue;
                var donors = new HashSet<IntPtr>();
                foreach (var x in src.UpgradeEffects._list)
                    if (x != null) donors.Add(x.Pointer);
                int had = swaps.Count;
                foreach (var x in twin.UpgradeEffects._list)
                {
                    var one = x?.TryCast<ReplaceModelInUnitActionConfigData>();
                    var many = one == null ? x?.TryCast<ReplaceModelsInUnitActionConfigData>() : null;
                    if (one == null && many == null) continue;
                    if (donors.Contains(x.Pointer))
                    {
                        Plugin.Note($"wargear {pack.Id}: {twin._identifier} shares its effects with the donor's: left");
                        continue;
                    }

                    var s = new Swap { Upgrade = twin, One = one, Many = many };
                    if (s.Model == null) continue;
                    s.In = s.Model._identifier;
                    var l = one != null ? one.ReplaceableModelDatas : many.AffectedModels;
                    for (int i = 0; l != null && i < l.Count; i++)
                        if (l[i] != null) s.Listed.Add(l[i]);
                    swaps.Add(s);
                }

                if (swaps.Count == had) continue;
                // an ability that comes with the model fires or switches off a weapon by its id (the sergeants' plasma pistol)
                KeepGuns(twin, keep);
            }

            if (swaps.Count == 0) return;
            var byId = swaps.ToLookup(s => s.Upgrade._identifier);
            var squads = new List<Squad>();
            foreach (var (unit, spec) in units)
            {
                var q = new Squad { Unit = unit, Spec = spec };
                for (int i = 0; i < unit.Models.Count; i++)
                    if (unit.Models[i]?.Model != null)
                    {
                        q.Models.Add(unit.Models[i].Model);
                        q.Reach.Add(SourceOf(unit.Models[i].Model._identifier));
                    }

                if (q.Models.Count == 0) continue;
                var mine = OffersOf(unit).Distinct().SelectMany(id => byId[id]).ToList();
                if (mine.Count == 0) continue;
                squads.Add(q);
                // what one upgrade puts in the next one may take out
                for (bool more = true; more;)
                {
                    more = false;
                    foreach (var s in mine)
                    {
                        if (s.Users.Contains(q) || (s.Listed.Count > 0 && !s.Listed.Any(m => q.Reach.Contains(m._identifier)))) continue;
                        s.Users.Add(q);
                        q.Reach.Add(s.In);
                        more = true;
                    }
                }
            }

            // the models put in. Squads of one kind have the same numbers; where they do not, the first unit's count
            var made = new Dictionary<string, ModelData>(StringComparer.Ordinal);
            var copies = new Dictionary<string, List<ModelData>>(StringComparer.Ordinal);
            var stock = new HashSet<string>(StringComparer.Ordinal);
            void Copy(string of, ModelData m)
            {
                if (!copies.TryGetValue(of, out var l)) copies[of] = l = new List<ModelData>();
                if (!l.Any(x => x.Pointer == m.Pointer)) l.Add(m);
            }

            foreach (var q in squads)
                foreach (var m in q.Models)
                {
                    var of = SourceOf(m._identifier);
                    if (of == m._identifier) stock.Add(of);
                    else Copy(of, m);
                }

            foreach (var s in swaps)
            {
                var users = s.Users.Where(q => !q.LastStand).ToList();
                if (users.Count == 0) users = s.Users;
                if (users.Count == 0) continue;
                var kinds = users.Select(q => Numbers(q.Spec)).Distinct().ToList();
                if (kinds.Count > 1) Plugin.Note($"wargear {pack.Id}: {s.Upgrade._identifier} is offered by squads with different numbers [{string.Join("; ", users.Select(q => q.Unit._identifier + " " + Numbers(q.Spec)))}]: {s.In} gets the first one's");
                var spec = users[0].Spec;
                if (spec == null)
                {
                    stock.Add(s.In);
                    continue;
                }

                // an extra unit's own copy of the upgrade ("bought"): its man is named after it, so that mapping.json can give him a figure of his own
                var mine = s.Users.Find(q => q.Spec != null && q.Spec.Bought.ContainsValue(s.Upgrade._identifier)) != null ? "md" + s.Upgrade._identifier.Substring(3) : null;
                var key = mine ?? s.In + " " + kinds[0];
                if (!made.TryGetValue(key, out var m))
                {
                    var stem = s.In.StartsWith("md_", StringComparison.Ordinal) ? s.In.Substring(3) : s.In;
                    if (stem.StartsWith(pack.DonorWord + "_", StringComparison.Ordinal)) stem = stem.Substring(pack.DonorWord.Length + 1);
                    var id = mine ?? "md" + pack.Infix + "wg_" + stem;
                    while (Units.SquadCopy.ContainsKey(id)) id += "_b";
                    made[key] = m = Units.CopyWargear(pack, spec, s.Model, id, keep);
                }

                s.Model = m;
                Copy(s.In, m);
            }

            int lists = 0;
            foreach (var s in swaps)
            {
                if (s.Listed.Count == 0) continue;
                var now = new Il2CppSystem.Collections.Generic.List<ModelData>();
                foreach (var m in s.Listed)
                {
                    bool own = copies.TryGetValue(m._identifier, out var l);
                    if (own)
                        foreach (var x in l) now.Add(x);
                    // the game's model stays where a squad of the pack is made of it, or where no squad has it or a copy
                    if (!own || stock.Contains(m._identifier)) now.Add(m);
                }

                if (s.One != null) s.One.ReplaceableModelDatas = now;
                else s.Many.AffectedModels = now;
                lists++;
            }

            Plugin.Note($"wargear {pack.Id}: {swaps.Select(s => s.Upgrade._identifier).Distinct().Count()} upgrades put a model into a squad: {made.Count} models copied for them, {lists} lists of models to take out rewritten, {squads.Count} squads offer them");
        }

        static string Numbers(Units.Spec s) => s == null ? "the game's" : $"hp {s.Hp} speed {s.Speed} damage {s.Damage} ap {s.Ap} aoc {s.Aoc} tag {s.Tag} concealed {s.Concealed}{Fighting.Describe(s)}";

        /// <summary>
        /// After registration: what the simulation holds now. debug/wargear_[pack].tsv for tools/pack_check.py ("model=model it is a
        /// copy of"), and one line that says how many lists still name a game's model that the squads have a copy of.
        /// </summary>
        internal static void Report(Pack pack, List<UnitData> units, List<string> upgrades)
        {
            try
            {
                var lines = new List<string>();
                var lists = new List<(string upgrade, string put, List<string> takes)>();
                foreach (var id in upgrades)
                {
                    if (!UpgradeData.TryGetData(id, out var g) || g?.SimulationData == null) continue;
                    var effects = new SortedDictionary<string, (string put, List<string> takes)>(StringComparer.Ordinal);
                    Graph.Walk(g.SimulationData, new Graph.Visitor
                    {
                        Seen = (path, s) =>
                        {
                            int dot = path.LastIndexOf('.');
                            var field = path.Substring(dot + 1);
                            bool put = field == "ReplacementModelIdentifier";
                            if (!put && !field.StartsWith("AffectedModelIdentifiers", StringComparison.Ordinal)) return;
                            var at = path.Substring(0, dot);
                            if (!effects.TryGetValue(at, out var e)) e = ("", new List<string>());
                            if (put) e.put = s;
                            else e.takes.Add(s);
                            effects[at] = e;
                        },
                        MaxDepth = 12
                    });
                    foreach (var kv in effects)
                    {
                        lists.Add((id, kv.Value.put, kv.Value.takes));
                        lines.Add($"upgrade\t{id}\t{kv.Key.TrimStart('.')}\t{Pair(kv.Value.put)}\t{string.Join(",", kv.Value.takes.Select(Pair))}");
                    }
                }

                var names = new HashSet<string>(lists.Select(x => x.upgrade), StringComparer.Ordinal);
                var stale = new SortedSet<string>(StringComparer.Ordinal);
                foreach (var u in units)
                {
                    var offers = OffersOf(u).Distinct().Where(names.Contains).ToList();
                    var squad = new List<string>();
                    for (int i = 0; i < u.Models.Count; i++)
                        if (u.Models[i]?.Model != null && !squad.Contains(u.Models[i].Model._identifier)) squad.Add(u.Models[i].Model._identifier);
                    if (offers.Count == 0 || squad.Count == 0) continue;
                    lines.Add($"squad\t{u._identifier}\t{string.Join(",", squad.Select(Pair))}\t{string.Join(",", offers)}");
                    foreach (var (upgrade, _, takes) in lists)
                        if (offers.Contains(upgrade))
                            foreach (var m in squad)
                                if (SourceOf(m) != m && takes.Contains(SourceOf(m)) && !takes.Contains(m)) stale.Add(upgrade);
                }

                Plugin.Note($"wargear {pack.Id}: after registration {lists.Count} model swaps in {names.Count} upgrades, {stale.Count} upgrades look for a game's model where the squad has a copy{(stale.Count > 0 ? ": " + string.Join(" ", stale) : "")}");
                if (Plugin.CensusOn) File.WriteAllLines(Path.Combine(Plugin.DebugDir, "wargear_" + pack.Id + ".tsv"), lines);
            }
            catch (Exception e)
            {
                Plugin.Note($"wargear {pack.Id}: not read back: {e.Message}");
            }
        }

        static string Pair(string model) => model + "=" + SourceOf(model);
    }
}
