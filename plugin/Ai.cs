using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Text;
using HarmonyLib;
using KingArt.BattleLib.AI;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.AI.Skirmish.Purchase;
using KingArt.BattleLib.AI.Skirmish.Stratagems;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Data.SkirmishAI;
using KingArt.BattleLib.Data.SkirmishAI.Compositions;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Resources;
using IL = Il2CppSystem.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// The skirmish AI of a pack slot thinks in the pack's own ids (docs/ai-ids.md). Everything the AI reads from the
    /// battle is in twin ids already (its entities, their build, upgrade and research options, the messages); what it
    /// reads from data is the donor's. So the data is given to it remapped:
    ///   - the build order: every GamePhase object of a pack slot's blackboard gets a copy of its GamePhaseSimulationData
    ///     with all ids swapped for the pack's twins, and the army compositions it names get registered twin copies;
    ///   - the base template's build spots (PurchaseScheduler plot options: construction and structure ids);
    ///   - the per-unit AI settings (twin keys added to the shared table);
    ///   - the id constants compiled into the AI (relay, stele, fortification exclude list, stratagem lists).
    /// A pack whose copies cannot be built or do not read back stays on the donor's ids with the books filed under
    /// both (the design before this one); [Test] AiPhases=false forces that for every pack.
    /// </summary>
    internal static class Ai
    {
        internal const int Undecided = 0, Twin = 1, DonorIds = 2;
        internal static bool Phases = true, BooksAlways;
        /// <summary>[Test] switches of batch 7 (AiBuildConfirm, AiProducers, AiDesiredCounts, AiUpgrades): true = the fix.</summary>
        internal static bool Confirm = true, Producers = true, DesiredCounts = true, Upgrades = true;
        internal static int PhasesSwapped, PlotsMapped, Purchases, Heals, SitesSeen, SitesAsAsked, SitesOtherId, SitesUnmatched, UpgradeIds;

        const string Relay = "bdg_adm_pylon_s1", Stele = "bdg_nec_production1_s1";

        static readonly ConcurrentQueue<string> Lines = new ConcurrentQueue<string>();
        static readonly HashSet<IntPtr> SchedulersDone = new HashSet<IntPtr>();
        static readonly HashSet<IntPtr> PlannersDone = new HashSet<IntPtr>();
        static readonly HashSet<(IntPtr, int)> SettingsDone = new HashSet<(IntPtr, int)>();
        static readonly Dictionary<int, long> NextCensus = new Dictionary<int, long>();
        static readonly Dictionary<int, List<string>> Bought = new Dictionary<int, List<string>>();
        static readonly Dictionary<int, int> BoughtCount = new Dictionary<int, int>();
        static readonly Dictionary<int, int> ControlSlot = new Dictionary<int, int>();
        static int _errors;

        static void Say(string line) => Lines.Enqueue(line);

        static void Fail(string where, Exception e)
        {
            if (_errors++ < 30) Say($"ai: {where} failed: {e.GetType().Name}: {e.Message}");
        }

        /// <summary>Main thread: write what the hooks (simulation thread) queued.</summary>
        internal static void Drain()
        {
            while (Lines.TryDequeue(out var l)) Plugin.Note(l);
        }

        /// <summary>Does this pack's AI read its books with donor ids (so every entry is filed under the donor id too)?</summary>
        internal static bool BooksUnderDonorIds(Pack pack) => BooksAlways || !Phases || pack.AiMode == DonorIds;

        /// <summary>Game.SetupBattle prefix: a new battle, new AI objects.</summary>
        internal static void Reset()
        {
            SitesSeen = SitesAsAsked = SitesOtherId = SitesUnmatched = UpgradeIds = 0;
            SchedulersDone.Clear();
            PlannersDone.Clear();
            NextCensus.Clear();
            Bought.Clear();
            BoughtCount.Clear();
            ControlSlot.Clear();
            Drain();
        }

        public static void Install(Harmony h)
        {
            Post(h, AccessTools.Method(typeof(Blackboard), "SetupGamePhases"), nameof(PhasesSetUp));
            Post(h, AccessTools.Method(typeof(PurchaseScheduler), "SetupTemplate"), nameof(TemplateSetUp));
            Pre(h, AccessTools.Method(typeof(SkirmishAIPlanner), "Plan"), nameof(PlannerPlan));
            Pre(h, AccessTools.Method(typeof(NoosphereNetworkAgent), "WantToBuild"), nameof(WantRelay));
            Pre(h, AccessTools.Method(typeof(SteeleAgent), "WantToBuild"), nameof(WantStele));
            Pre(h, AccessTools.Method(typeof(TemplateStructureSolver), "QueryLegalStatus"), nameof(LegalStatus));
            if (Optional) Pre(h, AccessTools.Method(typeof(UnitUpgradeAgent), "SetOptionalUpgrade"), nameof(OptionalUpgrades));
            if (Plugin.CensusOn) Pre(h, AccessTools.Method(typeof(PurchaseScheduler), "ExecuteBestPurchase"), nameof(Purchase));
            if (Plugin.CensusOn) Post(h, AccessTools.Method(typeof(HeroAgent), "TrySetBestOption"), nameof(HeroAsked));
            if (Confirm || Plugin.CensusOn)
            {
                Pre(h, AccessTools.Method(typeof(ConstructionScheduler), "HandleStructureSpawned"), nameof(SiteSpawning));
                Post(h, AccessTools.Method(typeof(ConstructionScheduler), "HandleStructureSpawned"), nameof(SiteSpawned));
            }

            Plugin.Note($"ai: pack slots plan in {(Phases ? "their own ids (remapped phase data; AiPhases=false = the donor's ids)" : "the donor's ids (AiPhases=false)")}" +
                        $"{(BooksAlways ? ", books filed under donor ids too (AiBooks)" : "")}");
        }

        static readonly Dictionary<int, (string text, int asked)> HeroSaid = new Dictionary<int, (string, int)>();

        /// <summary>Census: why an AI slot buys its commander or not. The game's order (HeroAgent.TrySetBestOption): the
        /// phase wants one, the cooldown is over, the slot does not own one yet, a building can make it.</summary>
        public static void HeroAsked(HeroAgent __instance, bool __result)
        {
            try
            {
                var bb = __instance._blackBoard;
                int slot = (int)bb.BattleSlotId;
                var hero = __instance._heroToSpawn;
                var options = new IL.List<KingArt.BattleLib.Production.ProductionOptionId>();
                bool wants = bb.ShouldPurchaseHero, owns = hero != null && bb.OwnsUnit(hero, true), can = hero != null && __instance.CanProduceUnit(hero, options);
                var text = $"hero {hero ?? "none"}: phase wants one {wants}, cooldown {(__instance._timer > 0 ? "running" : "over")}, already owned {owns}, can be made {can} ({options.Count} producers), chosen {__result}";
                HeroSaid.TryGetValue(slot, out var last);
                HeroSaid[slot] = (text, last.asked + 1);
                if (text != last.text) Plugin.Note($"ai slot {slot} ({Packs.ForSlot(slot)?.Id ?? "stock"}): {text}; asked {last.asked + 1} times");
                if (wants && !owns && !can && last.asked % 200 == 0) Plugin.Note($"ai slot {slot} ({Packs.ForSlot(slot)?.Id ?? "stock"}): {HeroOptions(bb, slot, hero)}");
            }
            catch (Exception e)
            {
                if (HeroSaid.TryAdd(-1, (null, 0))) Plugin.Note("hero trace: " + e);
            }
        }

        /// <summary>Does this pack's AI hold donor ids in its phase data (the fallback mode)?</summary>
        /// <summary>A condition's type and its plain fields (texts, numbers, switches).</summary>
        internal static string Describe(Il2CppSystem.Object data)
        {
            if (data == null) return "null";
            // through the typed fields: a number read with FieldInfo.GetValue comes out as garbage
            var sb = new StringBuilder(data.GetIl2CppType().Name);
            void Add(string path, object value) => sb.Append($" {path.TrimStart('.')}={value}");
            Graph.Walk(data, new Graph.Visitor { Seen = Add, Value = Add, MaxDepth = 3 });
            return sb.ToString();
        }

        /// <summary>Census: every production option of a slot's buildings, and what keeps the commander's from being used.</summary>
        static string HeroOptions(Blackboard bb, int slot, string hero)
        {
            var ps = KingArt.BattleLib.Battle.ProductionSystem;
            var found = new IL.List<KingArt.BattleLib.Production.ProductionOptionId>();
            bb.FindProductionOptions(hero, found);
            var sb = new StringBuilder($"{hero}: {found.Count} options found");
            for (int i = 0; i < found.Count; i++)
            {
                var m = ps.GetProductionOption(found[i]);
                sb.Append($" [{m.Identifier} status {m.Status} locked {m.LockedReason} condition {KingArt.BattleLib.Battle.ConditionSystem.IsConditionValid(m.ConditionsModelId)} allowed {Blackboard.AllowedToProduceUnit(m, bb.BattleSlotId)}]");
                var cm = KingArt.BattleLib.Battle.ConditionSystem.GetConditionsModel(m.ConditionsModelId);
                for (int c = 0; cm?.Conditions != null && c < cm.Conditions.Length; c++) sb.Append($" {{{(cm.Conditions[c].IsValid ? "ok" : "FAILS")} {Describe(cm.Conditions[c].Condition)}}}");
            }

            var all = new SortedSet<string>(StringComparer.Ordinal);
            foreach (var kv in ps._entityIdToProducerId)
            {
                var p = ps.GetProductionProvider(kv.Value);
                if (p == null || (int)p._battleSlotId != slot) continue;
                var l = new IL.List<KingArt.BattleLib.Production.ProductionOptionId>();
                ps.GetAvailableProductionOptionsFill(kv.Value, l);
                for (int i = 0; i < l.Count; i++) { var m = ps.GetProductionOption(l[i]); all.Add($"{m.Identifier}:{m.Status}"); }
            }

            return sb.Append($"; the slot's buildings offer {all.Count}: {string.Join(" ", all)}").ToString();
        }

        internal static bool DonorMode(Pack pack) => !Phases || pack.AiMode != Twin;

        static void Pre(Harmony h, MethodBase m, string name) => Patch(h, m, name, true);
        static void Post(Harmony h, MethodBase m, string name) => Patch(h, m, name, false);

        static void Patch(Harmony h, MethodBase m, string name, bool prefix)
        {
            try
            {
                if (m == null) throw new Exception("method not found");
                var hm = new HarmonyMethod(typeof(Ai), name);
                if (prefix) h.Patch(m, prefix: hm);
                else h.Patch(m, postfix: hm);
                Plugin.Note($"hooked {m.DeclaringType?.Name}.{m.Name} (ai)");
            }
            catch (Exception e)
            {
                Plugin.Note($"could not hook {name}: {e.Message}");
            }
        }

        // ---- the pack's copies ----

        sealed class Tally
        {
            public int Mapped, Kept;
            public readonly SortedSet<string> Unmapped = new SortedSet<string>(StringComparer.Ordinal);
        }

        static string Map(Pack pack, string id, Tally t)
        {
            if (id == null) return null;
            if (pack.ToTwin.TryGetValue(id, out var twin))
            {
                t.Mapped++;
                return twin;
            }

            t.Kept++;
            if (id.IndexOf(pack.DonorInfix, StringComparison.Ordinal) >= 0) t.Unmapped.Add(id);
            return id;
        }

        static readonly Dictionary<Type, PropertyInfo[]> FieldCache = new Dictionary<Type, PropertyInfo[]>();

        /// <summary>Copy every field of a plain simulation data object (interop: a field is a read/write property).</summary>
        static void CopyFields(object src, object dst, Type t)
        {
            if (!FieldCache.TryGetValue(t, out var props))
            {
                props = t.GetProperties(BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly)
                    .Where(p => p.CanRead && p.CanWrite && p.GetIndexParameters().Length == 0).ToArray();
                FieldCache[t] = props;
            }

            foreach (var p in props) p.SetValue(dst, p.GetValue(src));
        }

        static IL.List<string> MapList(Pack pack, IL.List<string> src, Tally t)
        {
            if (src == null) return null;
            var r = new IL.List<string>();
            for (int i = 0; i < src.Count; i++)
            {
                r.Add(Map(pack, src[i], t));
                foreach (var own in Copies(pack, src[i])) r.Add(own);
            }

            return r;
        }

        /// <summary>The pack's own copies of a donor upgrade (units.json "abilities", "by", and "leaders"): wanted wherever that one is.</summary>
        static IEnumerable<string> Copies(Pack pack, string donor)
        {
            foreach (var r in pack.Abilities)
                if (r.By != null && r.By == donor && r.Carrier != null) yield return r.CarrierId;
            foreach (var c in pack.LeaderUpgrades)
                if (c.Donor == donor) yield return c.Upgrade._identifier;
        }

        static IL.Dictionary<string, int> MapCounts(Pack pack, IL.Dictionary<string, int> src, Tally t)
        {
            if (src == null) return null;
            var r = new IL.Dictionary<string, int>();
            foreach (var kv in src) r[Map(pack, kv.Key, t)] = kv.Value;
            return r;
        }

        /// <summary>A registered copy of an army composition with the pack's unit ids; its id (the donor's when it cannot be made).</summary>
        static string Composition(Pack pack, string id, Tally t)
        {
            if (id == null) return null;
            if (pack.AiCompositions.TryGetValue(id, out var have)) return have;
            if (!CompositionSimulationData.TryGetEntry(id, out var src) || src == null)
            {
                // a name the donor's AI cannot resolve either: left as it is
                t.Kept++;
                if (id.Length > 0) t.Unmapped.Add("composition " + id);
                pack.AiCompositions[id] = id;
                return id;
            }

            // the donor's word swapped for the pack's, else the pack's id appended (never Pack.TwinId: that one is for units)
            int at = id.IndexOf(pack.DonorInfix, StringComparison.Ordinal);
            var twinId = at < 0 ? id + "_" + pack.Id : id.Substring(0, at) + pack.Infix + id.Substring(at + pack.DonorInfix.Length);
            if (!CompositionSimulationData.TryGetEntry(twinId, out var made) || made == null)
            {
                made = new CompositionSimulationData();
                CopyFields(src, made, typeof(CompositionSimulationData));
                try { made.SystemData = src.SystemData; } catch { }
                var items = new IL.List<CompositionItem>();
                var want = new List<string>();
                var from = src.CompositionItems;
                for (int i = 0; from != null && i < from.Count; i++)
                {
                    var it = from[i];
                    var unit = Map(pack, it.UnitIdentifier, t);
                    want.Add(unit);
                    items.Add(new CompositionItem(unit, it.Count, it.Priority));
                }

                made.CompositionItems = items;
                made.Register(twinId);
                // read it back as the AI will: by id, item by item
                if (!CompositionSimulationData.TryGetEntry(twinId, out var back) || back == null) throw new Exception("composition " + twinId + " is not registered after Register");
                var got = back.CompositionItems;
                if (got == null || got.Count != want.Count) throw new Exception($"composition {twinId} reads back {(got == null ? -1 : got.Count)} items, wanted {want.Count}");
                // the numbers first: if the items did not arrive as they were sent, the text field is not safe to read
                for (int i = 0; i < want.Count; i++)
                    if (got[i].Count != from[i].Count || got[i].Priority != from[i].Priority)
                        throw new Exception($"composition {twinId} item {i} reads back x{got[i].Count} priority {got[i].Priority}, wanted x{from[i].Count} priority {from[i].Priority}");
                for (int i = 0; i < want.Count; i++)
                    if (got[i].UnitIdentifier != want[i])
                        throw new Exception($"composition {twinId} item {i} reads back {got[i].UnitIdentifier}, wanted {want[i]}");
            }

            pack.AiCompositions[id] = twinId;
            return twinId;
        }

        static IL.List<CompositionSet> MapSets(Pack pack, IL.List<CompositionSet> src, Tally t)
        {
            if (src == null) return null;
            var r = new IL.List<CompositionSet>();
            var want = new List<string>();
            for (int i = 0; i < src.Count; i++)
            {
                var id = Composition(pack, src[i].Identifier, t);
                want.Add(id);
                r.Add(new CompositionSet(id, src[i].RandomWeight));
            }

            for (int i = 0; i < want.Count; i++)
                if (Math.Abs(r[i].RandomWeight - src[i].RandomWeight) > 0.0001f)
                    throw new Exception($"composition set {i} reads back weight {r[i].RandomWeight}, wanted {src[i].RandomWeight}");
            for (int i = 0; i < want.Count; i++)
                if (r[i].Identifier != want[i])
                    throw new Exception($"composition set {i} reads back {r[i].Identifier}, wanted {want[i]}");
            return r;
        }

        static IL.List<PrioritizedOption<string>> MapOptions(Pack pack, IL.List<PrioritizedOption<string>> src, Tally t)
        {
            if (src == null) return null;
            var r = new IL.List<PrioritizedOption<string>>();
            var want = new List<string>();
            for (int i = 0; i < src.Count; i++)
            {
                var id = Map(pack, src[i].Option, t);
                want.Add(id);
                r.Add(new PrioritizedOption<string>(id, src[i].Priority));
            }

            for (int i = 0; i < want.Count; i++)
                if (r[i].Priority != src[i].Priority)
                    throw new Exception($"optional upgrade {i} reads back priority {r[i].Priority}, wanted {src[i].Priority}");
            for (int i = 0; i < want.Count; i++)
                if (r[i].Option != want[i])
                    throw new Exception($"optional upgrade {i} reads back {r[i].Option}, wanted {want[i]}");
            return r;
        }

        static int _canary;

        /// <summary>
        /// CompositionItem, CompositionSet and PrioritizedOption are structs with a text field; the interop layer hands
        /// them out as boxed objects. Before any copy is built: put one with known numbers into a list and read the
        /// numbers back, then the text. Throws when they do not come back (the pack then stays on donor ids).
        /// </summary>
        static void Canary()
        {
            if (_canary == 1) return;
            if (_canary == 2) throw new Exception("struct items do not survive a list (checked earlier)");
            _canary = 2;
            var l = new IL.List<CompositionItem>();
            l.Add(new CompositionItem("unit_canary_a", 7, 9));
            l.Add(new CompositionItem("unit_canary_b", 3, 5));
            if (l.Count != 2 || l[0].Count != 7 || l[0].Priority != 9 || l[1].Count != 3 || l[1].Priority != 5)
                throw new Exception($"a CompositionItem put into a list reads back x{l[0].Count} priority {l[0].Priority}");
            if (l[0].UnitIdentifier != "unit_canary_a" || l[1].UnitIdentifier != "unit_canary_b") throw new Exception("a CompositionItem's text does not read back from a list");
            var s = new IL.List<CompositionSet>();
            s.Add(new CompositionSet("comp_canary", 0.625f));
            if (s.Count != 1 || Math.Abs(s[0].RandomWeight - 0.625f) > 0.0001f) throw new Exception($"a CompositionSet put into a list reads back weight {s[0].RandomWeight}");
            if (s[0].Identifier != "comp_canary") throw new Exception("a CompositionSet's text does not read back from a list");
            var o = new IL.List<PrioritizedOption<string>>();
            o.Add(new PrioritizedOption<string>("upg_canary", 11));
            if (o.Count != 1 || o[0].Priority != 11) throw new Exception($"a PrioritizedOption put into a list reads back priority {o[0].Priority}");
            if (o[0].Option != "upg_canary") throw new Exception("a PrioritizedOption's text does not read back from a list");
            _canary = 1;
        }

        /// <summary>The pack's copy of one phase of the donor's build order (made once per launch).</summary>
        static GamePhaseSimulationData PhaseCopy(Pack pack, GamePhaseSimulationData src)
        {
            if (pack.AiPhaseCopies.TryGetValue(src.Pointer, out var have)) return have;
            Canary();
            var t = new Tally();
            var c = new GamePhaseSimulationData();
            CopyFields(src, c, typeof(GamePhaseSimulationData));
            try { c.SystemData = src.SystemData; } catch { }
            // the copy answers to the donor phase's name (it is never registered: the phase objects hold it directly)
            try { c.SetIdentifier(src.Identifier, false); } catch { }
            c.BuilderUnitIdentifier = Map(pack, src.BuilderUnitIdentifier, t);
            c.UnitWhitelist = MapList(pack, src.UnitWhitelist, t);
            c.ReserveUnitWhitelist = MapList(pack, src.ReserveUnitWhitelist, t);
            c.DesiredProductionStructures = MapList(pack, src.DesiredProductionStructures, t);
            c.DesiredBuildingUpgrades = MapList(pack, src.DesiredBuildingUpgrades, t);
            c.DesiredUnitsToResurrect = MapList(pack, src.DesiredUnitsToResurrect, t);
            c.RequiredUnitUpgrades = MapList(pack, src.RequiredUnitUpgrades, t);
            c.ProductionStructureToDesiredCount = MapCounts(pack, src.ProductionStructureToDesiredCount, t);
            c.FortificationToDesiredCount = MapCounts(pack, src.FortificationToDesiredCount, t);
            c.ArmyCompositions = MapSets(pack, src.ArmyCompositions, t);
            c.ReserveCompositions = MapSets(pack, src.ReserveCompositions, t);
            c.OptionalUnitUpgrades = MapOptions(pack, src.OptionalUnitUpgrades, t);
            // read back what the phase getters hand out
            if (c.DesiredArmyCount != src.DesiredArmyCount || c.MinimumArmyCount != src.MinimumArmyCount || Count(c.UnitWhitelist) != Count(src.UnitWhitelist) ||
                Count(c.DesiredProductionStructures) != Count(src.DesiredProductionStructures) || Count(c.DesiredBuildingUpgrades) != Count(src.DesiredBuildingUpgrades) ||
                c.TargetIncome?.Pointer != src.TargetIncome?.Pointer || c.DifficultySettings?.Pointer != src.DifficultySettings?.Pointer)
                throw new Exception("phase copy of " + src.Identifier + " does not read back like its source");
            pack.AiPhaseCopies[src.Pointer] = c;
            pack.AiPhaseCopyPointers.Add(c.Pointer);
            Say($"ai {pack.Id}: phase data {src.Identifier}: {t.Mapped} ids now the pack's, {t.Kept} kept" +
                (t.Unmapped.Count > 0 ? $"; donor ids WITHOUT a twin: {string.Join(", ", t.Unmapped)}" : "") +
                (Plugin.CensusOn ? $"; army {c.MinimumArmyCount}-{c.DesiredArmyCount}, units [{Join(c.UnitWhitelist)}], structures [{Join(c.DesiredProductionStructures)}], " +
                                   $"building upgrades [{Join(c.DesiredBuildingUpgrades)}], unit upgrades [{Join(c.RequiredUnitUpgrades)}]" : ""));
            return c;
        }

        static int Count(IL.List<string> l) => l == null ? -1 : l.Count;

        static string Join(IL.List<string> l, int max = 40)
        {
            if (l == null) return "";
            var sb = new StringBuilder();
            for (int i = 0; i < l.Count && i < max; i++) sb.Append(i > 0 ? ", " : "").Append(l[i]);
            if (l.Count > max) sb.Append(", ...");
            return sb.ToString();
        }

        /// <summary>Game.SetupBattle prefix, after the pack's twins exist (main thread): decide how the pack's AI reads ids.</summary>
        internal static void Prepare(Pack pack)
        {
            try
            {
                UnitSettings(pack, null);
                if (!Phases)
                {
                    pack.AiMode = DonorIds;
                    return;
                }

                if (pack.AiMode != Undecided) return;
                if (!GamePhaseSetupSimulationData.TryGetEntry("GamePhaseSetupDefault", out var setup) || setup?.GamePhasesPerFaction == null ||
                    !setup.GamePhasesPerFaction.TryGetValue(pack.Donor, out var byType) || byType == null)
                {
                    Plugin.Note($"ai {pack.Id}: no default phase setup for {pack.Donor} to copy now; copies are made when its AI starts");
                    return;
                }

                int n = 0;
                // by key, not by enumeration: the lookup is what the game itself uses on this table
                for (int i = 0; i < 16; i++)
                {
                    if (!byType.TryGetValue((GamePhaseType)i, out var data) || data == null) continue;
                    PhaseCopy(pack, data);
                    n++;
                }

                if (n == 0) throw new Exception("the default phase setup lists no phase for " + pack.Donor);

                pack.AiMode = Twin;
                Drain();
                Plugin.Note($"ai {pack.Id}: {n} phases of the {pack.Donor} build order copied with the pack's ids, {pack.AiCompositions.Count} army compositions registered as copies");
            }
            catch (Exception e)
            {
                pack.AiMode = DonorIds;
                Drain();
                Plugin.Note($"ai {pack.Id}: the phase data could not be copied ({e.GetType().Name}: {e.Message}); this pack's AI stays on the donor's ids, books filed under both");
            }
        }

        /// <summary>Twin keys in the per-unit AI settings (fight to death, behaviour utility): the AI asks with the entity's id.</summary>
        static void UnitSettings(Pack pack, UnitSettingsSimulationData us)
        {
            try
            {
                if (us == null && !UnitSettingsSimulationData.TryGetEntry("SkirmishAI_UnitSettings_default", out us)) return;
                var d = us?.IdentifierToUnitSettings;
                if (d == null) return;
                int added = 0;
                foreach (var (donor, twin) in pack.TwinUnits)
                {
                    if (!d.ContainsKey(donor) || d.ContainsKey(twin)) continue;
                    d[twin] = d[donor];
                    added++;
                }

                if (added > 0) Say($"ai {pack.Id}: unit settings {us.Identifier}: {added} units of the pack share their donor's entry ({d.Count} entries)");
            }
            catch (Exception e)
            {
                Fail("unit settings of " + pack.Id, e);
            }
        }

        static Pack PackOf(Blackboard bb)
        {
            if (bb == null || !Hive.Ready) return null;
            return Packs.ForSlot((int)bb.BattleSlotId);
        }

        /// <summary>Give every phase object of a pack slot's blackboard the pack's copy of its data. Returns how many it swapped.</summary>
        static int SwapPhases(Blackboard bb, Pack pack)
        {
            if (!Phases || pack.AiMode == DonorIds) return 0;
            var phases = bb._gamePhases;
            if (phases == null || phases.Count == 0) return 0;
            try
            {
                var todo = new List<(GamePhase phase, GamePhaseSimulationData copy)>();
                for (int i = 0; i < phases.Count; i++)
                {
                    var gp = phases[i]?.TryCast<GamePhase>();
                    var cfg = gp?._config;
                    if (cfg == null || pack.AiPhaseCopyPointers.Contains(cfg.Pointer)) continue;
                    todo.Add((gp, PhaseCopy(pack, cfg)));
                }

                foreach (var (phase, copy) in todo) phase._config = copy;
                pack.AiMode = Twin;
                PhasesSwapped += todo.Count;
                return todo.Count;
            }
            catch (Exception e)
            {
                if (pack.AiMode == Undecided)
                {
                    pack.AiMode = DonorIds;
                    Say($"ai {pack.Id}: slot {(int)bb.BattleSlotId}: the phase data could not be copied ({e.GetType().Name}: {e.Message}); this pack's AI stays on the donor's ids, books filed under both");
                }
                else if (_errors++ < 30)
                    Say($"ai {pack.Id}: slot {(int)bb.BattleSlotId}: ERROR: a phase of this slot could not be given the pack's copy ({e.GetType().Name}: {e.Message}); its AI reads donor ids there");

                return 0;
            }
        }

        /// <summary>Blackboard.SetupGamePhases postfix (Initialize and Deserialize): before the books are filled and the first phase starts.</summary>
        public static void PhasesSetUp(Blackboard __instance)
        {
            try
            {
                var pack = PackOf(__instance);
                if (pack == null) return;
                int n = SwapPhases(__instance, pack);
                if (n > 0) Say($"ai {pack.Id} slot {(int)__instance.BattleSlotId}: {n} phases read the pack's copy of the build order");
            }
            catch (Exception e)
            {
                Fail("phase setup", e);
            }
        }

        /// <summary>The base template's build spots of a pack slot, in the pack's ids; the fortification agent's exclude list too.</summary>
        static void FixScheduler(PurchaseScheduler ps, Pack pack)
        {
            int slot = (int)ps._blackboard.BattleSlotId;
            int options = 0, mapped = 0, plots = 0;
            var seen = new HashSet<IntPtr>();
            foreach (var agent in new AbstractBuildingAgent[] { ps._productionBuildingAgent, ps._fortificationAgent, ps._steeleAgent, ps._noosphereNetworkAgent })
            {
                var list = agent?._plotOptions;
                if (list == null) continue;
                for (int i = 0; i < list.Count; i++)
                {
                    var plot = list[i];
                    if (plot == null || !seen.Add(plot.Pointer)) continue;
                    plots++;
                    var sos = plot.StructureOptions;
                    for (int j = 0; sos != null && j < sos.Count; j++)
                    {
                        var so = sos[j];
                        if (so == null) continue;
                        options++;
                        var s = so.StructureIdentifier;
                        var c = so.ConstructionIdentifier;
                        if (s != null && pack.ToTwin.TryGetValue(s, out var ts))
                        {
                            so.StructureIdentifier = ts;
                            mapped++;
                        }

                        if (c != null && pack.ToTwin.TryGetValue(c, out var tc)) so.ConstructionIdentifier = tc;
                    }
                }
            }

            int excluded = 0;
            var ex = ps._fortificationAgent?._excludeList;
            if (ex != null)
            {
                int n = ex.Count;
                for (int i = 0; i < n; i++)
                {
                    var id = ex[i];
                    if (id != null && pack.ToTwin.TryGetValue(id, out var twin) && !ex.Contains(twin))
                    {
                        ex.Add(twin);
                        excluded++;
                    }
                }
            }

            PlotsMapped += mapped;
            Say($"ai {pack.Id} slot {slot}: build spots: {plots} plots, {options} structure options, {mapped} now name the pack's structures; fortification exclude list +{excluded}");
        }

        /// <summary>PurchaseScheduler.SetupTemplate postfix (planner constructor, after a load, SetupBaseTemplate).</summary>
        public static void TemplateSetUp(PurchaseScheduler __instance)
        {
            try
            {
                var pack = PackOf(__instance?._blackboard);
                if (pack == null || !Phases || pack.AiMode != Twin) return;
                FixScheduler(__instance, pack);
                SchedulersDone.Add(__instance.Pointer);
            }
            catch (Exception e)
            {
                Fail("build spots", e);
            }
        }

        /// <summary>The stratagem agents look their compiled-in ids up in the slot's own table: add the pack's ids.</summary>
        static void FixStratagems(SkirmishAIPlanner planner, Pack pack, int slot)
        {
            var agents = planner._stratagemPlanner?._stratagemAgents;
            if (agents == null) return;
            int added = 0;
            for (int i = 0; i < agents.Count; i++)
            {
                var a = agents[i];
                if (a == null) continue;
                var list = a.TryCast<BombardmentStratagemAgent>()?._whitelist ?? a.TryCast<DropStratagemAgent>()?._whitelist;
                if (list == null) continue;
                int n = list.Count;
                for (int j = 0; j < n; j++)
                {
                    var id = list[j];
                    if (id != null && pack.ToTwin.TryGetValue(id, out var twin) && !list.Contains(twin))
                    {
                        list.Add(twin);
                        added++;
                    }
                }
            }

            if (added > 0) Say($"ai {pack.Id} slot {slot}: stratagem agents know {added} of the pack's stratagem ids");
        }

        /// <summary>SkirmishAIPlanner.Plan prefix: make sure this planner's data is the pack's (cheap once done), and the census line.</summary>
        public static void PlannerPlan(SkirmishAIPlanner __instance)
        {
            try
            {
                if (!Hive.Ready) return;
                var bb = __instance._blackboard;
                if (bb == null) return;
                int slot = (int)bb.BattleSlotId;
                var pack = Packs.ForSlot(slot);
                if (pack != null)
                {
                    // phases first: a phase list made again (load) or made before the hook could act
                    int n = SwapPhases(bb, pack);
                    if (n > 0)
                    {
                        Heals++;
                        // the unit and upgrade agents re-read the phase lists when this number changes
                        bb.GamePhaseRevision = bb.GamePhaseRevision + 1;
                        Say($"ai {pack.Id} slot {slot}: {n} phases switched to the pack's copy at planning time (agents told to re-read)");
                    }

                    var ps = __instance._purchaseScheduler;
                    if (Phases && pack.AiMode == Twin && ps != null && SchedulersDone.Add(ps.Pointer)) FixScheduler(ps, pack);
                    if (PlannersDone.Add(__instance.Pointer))
                    {
                        FixStratagems(__instance, pack, slot);
                        if (Upgrades && DonorMode(pack)) BridgeUpgradeLists(bb, pack, slot);
                        Say($"ai {pack.Id} slot {slot}: planning in {(pack.AiMode == Twin ? "the pack's ids" : "the donor's ids (books under both)")}, difficulty {bb.Difficulty}");
                        if (Plugin.CensusOn) UpgradesRegistered(pack, slot);
                    }

                    var us = bb._unitSettings;
                    if (us != null && SettingsDone.Add((us.Pointer, Packs.All.IndexOf(pack)))) UnitSettings(pack, us);
                }

                if (Plugin.CensusOn) Census(__instance, bb, slot, pack);
            }
            catch (Exception e)
            {
                Fail("planner hook", e);
            }
        }

        /// <summary>Census: how many of the pack's upgrades the slot can buy at all (the scenario's upgrade whitelist decides, Whitelists.cs).</summary>
        static void UpgradesRegistered(Pack pack, int slot)
        {
            try
            {
                var us = KingArt.BattleLib.Battle.UpgradeSystem;
                if (us == null) return;
                int reg = 0;
                string missing = null;
                foreach (var id in pack.TwinUpgrades)
                {
                    if (us.TryGetUpgradeOptionId((BattleSlotId)slot, id, out _)) reg++;
                    else if (missing == null) missing = id;
                }

                Say($"ai {pack.Id} slot {slot}: {reg} of {pack.TwinUpgrades.Count} upgrades of the pack are registered for the slot" +
                    (missing != null ? $" (first one missing: {missing}; a slot only gets the upgrades its scenario whitelist names)" : ""));
            }
            catch (Exception e)
            {
                Fail("upgrade count", e);
            }
        }

        // ---- the build scheduler and the upgrade agents (batch 7) ----

        static readonly string[] RequestStates = { "Unconfirmed", "Pending", "InProgress", "Fulfilled" };
        [ThreadStatic] static bool _inSite;
        [ThreadStatic] static int _siteBefore;

        /// <summary>
        /// ConstructionScheduler._requests (0x18) is a List of 48-byte ConstructionRequest structs (option id 0x4, placed
        /// structure entity 0x20, state 0x24, removed ticks 0x28): read straight from the list's array, the interop
        /// layer hands such structs out boxed. Returns per request (option id, entity, state).
        /// </summary>
        static List<(int option, int entity, int state)> Requests(ConstructionScheduler s)
        {
            var r = new List<(int, int, int)>();
            if (s == null || s.Pointer == IntPtr.Zero) return r;
            var list = System.Runtime.InteropServices.Marshal.ReadIntPtr(s.Pointer, 0x18);
            if (list == IntPtr.Zero) return r;
            var items = System.Runtime.InteropServices.Marshal.ReadIntPtr(list, 0x10);
            int n = System.Runtime.InteropServices.Marshal.ReadInt32(list, 0x18);
            if (items == IntPtr.Zero || n <= 0 || n > 4096) return r;
            long cap = System.Runtime.InteropServices.Marshal.ReadInt64(items, 0x18);
            if (n > cap) return r;
            for (int i = 0; i < n; i++)
            {
                int o = 0x20 + i * 48;
                r.Add((System.Runtime.InteropServices.Marshal.ReadInt32(items, o + 0x4), System.Runtime.InteropServices.Marshal.ReadInt32(items, o + 0x20),
                    System.Runtime.InteropServices.Marshal.ReadInt32(items, o + 0x24)));
            }

            return r;
        }

        static int Placed(ConstructionScheduler s, int entity)
        {
            int n = 0;
            foreach (var q in Requests(s))
                if (q.entity == entity && q.state >= 2) n++;
            return n;
        }

        public static void SiteSpawning(ConstructionScheduler __instance, KingArt.BattleLib.Messages.Public.StructureSpawnedMessage __0)
        {
            try
            {
                if (_inSite || !Hive.Ready || __0 == null) return;
                var bb = __instance._blackboard;
                if (bb == null || (int)__0.BattleSlotId != (int)bb.BattleSlotId || Packs.ForSlot((int)bb.BattleSlotId) == null) return;
                _siteBefore = Placed(__instance, __0.EntityId);
            }
            catch
            {
            }
        }

        /// <summary>
        /// ConstructionScheduler.HandleStructureSpawned confirms a build request (Pending -> InProgress, so the builders
        /// are kept on it) when the spawned structure's identifier equals the StructureIdentifier of the request's
        /// construction option and the position matches. On a pack slot the structure is the twin; the option is the
        /// donor's whenever the AI got it by a donor id. So the spawn is announced a second time under the other id.
        /// </summary>
        public static void SiteSpawned(ConstructionScheduler __instance, KingArt.BattleLib.Messages.Public.StructureSpawnedMessage __0)
        {
            try
            {
                if (_inSite || !Hive.Ready || __0 == null) return;
                var bb = __instance._blackboard;
                if (bb == null) return;
                int slot = (int)bb.BattleSlotId;
                if ((int)__0.BattleSlotId != slot) return;
                var pack = Packs.ForSlot(slot);
                if (pack == null) return;
                var id = __0.Identifier;
                if (id == null) return;
                int entity = __0.EntityId;
                int pending = 0;
                foreach (var q in Requests(__instance))
                    if (q.state == 1 || q.state == 0) pending++;
                string how;
                if (Placed(__instance, entity) > _siteBefore)
                {
                    SitesAsAsked++;
                    how = "confirmed a build request";
                }
                else
                {
                    string other = Packs.ToDonor.TryGetValue(id, out var d) ? d : pack.ToTwin.TryGetValue(id, out var t) ? t : null;
                    if (!Confirm || other == null || other == id)
                    {
                        if (pending > 0) SitesUnmatched++;
                        how = $"no build request confirmed ({pending} waiting)" + (Confirm ? "" : ", AiBuildConfirm=false");
                    }
                    else
                    {
                        _inSite = true;
                        try
                        {
                            __0.Identifier = other;
                            __instance.HandleStructureSpawned(__0);
                        }
                        finally
                        {
                            __0.Identifier = id;
                            _inSite = false;
                        }

                        if (Placed(__instance, entity) > _siteBefore)
                        {
                            SitesOtherId++;
                            how = $"confirmed a build request when announced as {other}";
                        }
                        else
                        {
                            if (pending > 0) SitesUnmatched++;
                            how = $"no build request confirmed, also not as {other} ({pending} waiting)";
                        }
                    }
                }

                // slots whose AI builds without builders never file a request: nothing to say there
                if ((pending > 0 || how[0] == 'c') && SitesSeen++ < 40)
                    Say($"ai {pack.Id} slot {slot}: structure {id} entity {entity} spawned as {__0.Phase}: {how}");
            }
            catch (Exception e)
            {
                Fail("build site", e);
            }
        }

        /// <summary>
        /// Fallback mode (the pack's AI plans in donor ids). BuildingUpgradeAgent.ChooseBestOption walks the phase's
        /// DesiredBuildingUpgrades in order and takes the first id that TryFindOption finds among the slot's upgrade
        /// options (compared with the option's identifier, inline); WantToUpgrade looks an option's id up in the same
        /// list; UnitUpgradeAgent does the same with RequiredUnitUpgrades. The options of a pack slot carry the pack's
        /// ids, the lists the donor's, and TryFindOption cannot be hooked (its out parameter is a struct with a text
        /// field). So the pack's ids are appended to those two lists of the phases this blackboard uses. The lists are
        /// the donor faction's own data: a stock slot walks past the appended ids (it has no option of that name), the
        /// donor's entries stay first and in order.
        /// </summary>
        static void BridgeUpgradeLists(Blackboard bb, Pack pack, int slot)
        {
            var phases = bb._gamePhases;
            if (phases == null) return;
            int added = 0, seen = 0;
            for (int i = 0; i < phases.Count; i++)
            {
                var cfg = phases[i]?.TryCast<GamePhase>()?._config;
                if (cfg == null) continue;
                seen++;
                added += AddTwins(cfg.DesiredBuildingUpgrades, pack) + AddTwins(cfg.RequiredUnitUpgrades, pack);
            }

            UpgradeIds += added;
            if (added > 0) bb.GamePhaseRevision = bb.GamePhaseRevision + 1;
            Say($"ai {pack.Id} slot {slot}: {added} upgrade ids of the pack appended to the building-upgrade and required-unit-upgrade lists of {seen} phases " +
                "(the upgrade agents compare those lists with the slot's options; 0 = already there from an earlier battle)");
        }

        /// <summary>[Test] AiOptionalUpgrades.</summary>
        internal static bool Optional;

        static readonly HashSet<string> OptionalSaid = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>
        /// UnitUpgradeAgent.SetOptionalUpgrade prefix (HandleNewGamePhase, which fills the list, is compiled into Plan). A phase has two lists of unit upgrades: the required ones (above) and the
        /// optional ones, with priorities, a commander's equipment among them. The agent sorts the phase's optional list
        /// into an object of its own; for a pack slot that object gets the same list again in the pack's ids, so the donor's data
        /// stays. Only for packs with abilities of their own (units.json "abilities"): without this their computer player never
        /// buys the equipment that brings them. The items are structs with a text field, which the interop layer cannot put into a
        /// list (Canary): they are read and written as what they are, 16 bytes: the text, the priority.
        /// </summary>
        public static void OptionalUpgrades(UnitUpgradeAgent __instance)
        {
            try
            {
                var bb = __instance._blackBoard;
                var pack = bb == null ? null : Packs.ForSlot((int)bb.BattleSlotId);
                if (pack == null || pack.Abilities.Count + pack.LeaderUpgrades.Count == 0) return;
                var own = __instance._optionalUpgrades;
                var from = own?._options;
                if (from == null) return;
                IntPtr items = Marshal.ReadIntPtr(from.Pointer, 0x10);
                int n = Marshal.ReadInt32(from.Pointer, 0x18);
                if (items == IntPtr.Zero || n <= 0) return;
                var want = new List<(string id, int priority)>();
                bool changed = false;
                for (int i = 0; i < n; i++)
                {
                    var text = Marshal.ReadIntPtr(items, 0x20 + i * 16);
                    var id = text == IntPtr.Zero ? null : Il2CppInterop.Runtime.IL2CPP.Il2CppStringToManaged(text);
                    int priority = Marshal.ReadInt32(items, 0x28 + i * 16);
                    if (id == null) continue;
                    if (pack.ToTwin.TryGetValue(id, out var twin))
                    {
                        want.Add((twin, priority));
                        foreach (var copy in Copies(pack, id)) want.Add((copy, priority));
                        changed = true;
                    }
                    else want.Add((id, priority));
                }

                if (!changed) return;
                var type = Il2CppInterop.Runtime.IL2CPP.il2cpp_object_get_class(items);
                var array = Il2CppInterop.Runtime.IL2CPP.il2cpp_array_new(Il2CppInterop.Runtime.IL2CPP.il2cpp_class_get_element_class(type), (ulong)want.Count);
                var list = Il2CppInterop.Runtime.IL2CPP.il2cpp_object_new(Il2CppInterop.Runtime.IL2CPP.il2cpp_object_get_class(from.Pointer));
                Il2CppInterop.Runtime.IL2CPP.il2cpp_gc_wbarrier_set_field(list, list + 0x10, array);
                for (int i = 0; i < want.Count; i++)
                {
                    Il2CppInterop.Runtime.IL2CPP.il2cpp_gc_wbarrier_set_field(array, array + 0x20 + i * 16, Il2CppInterop.Runtime.IL2CPP.ManagedStringToIl2Cpp(want[i].id));
                    Marshal.WriteInt32(array, 0x28 + i * 16, want[i].priority);
                }

                Marshal.WriteInt32(list, 0x18, want.Count);
                own.SetOptions(new IL.List<PrioritizedOption<string>>(list));

                // read back what the agent holds now
                var now = own._options;
                var sb = new StringBuilder();
                int m = Marshal.ReadInt32(now.Pointer, 0x18);
                items = Marshal.ReadIntPtr(now.Pointer, 0x10);
                for (int i = 0; i < m; i++)
                    sb.Append(i == 0 ? "" : ", ").Append(Il2CppInterop.Runtime.IL2CPP.Il2CppStringToManaged(Marshal.ReadIntPtr(items, 0x20 + i * 16))).Append(' ').Append(Marshal.ReadInt32(items, 0x28 + i * 16));
                var line = $"ai {pack.Id} slot {(int)bb.BattleSlotId}: optional unit upgrades in the pack's ids: {n} -> {m} [{sb}]";
                if (OptionalSaid.Add(line)) Say(line);
            }
            catch (Exception e)
            {
                Fail("optional upgrades", e);
            }
        }

        static int AddTwins(IL.List<string> list, Pack pack)
        {
            if (list == null) return 0;
            int n = list.Count, added = 0;
            for (int j = 0; j < n; j++)
            {
                var id = list[j];
                if (id == null || !pack.ToTwin.TryGetValue(id, out var twin) || list.Contains(twin)) continue;
                list.Add(twin);
                added++;
                foreach (var own in Copies(pack, id))
                {
                    list.Add(own);
                    added++;
                }
            }

            return added;
        }

        static string RequestReport(SkirmishAIPlanner planner)
        {
            var rs = Requests(planner._constructionScheduler);
            var c = new int[4];
            foreach (var q in rs)
                if (q.state >= 0 && q.state < 4) c[q.state]++;
            var parts = new List<string>();
            for (int i = 0; i < 4; i++)
                if (c[i] > 0) parts.Add(RequestStates[i] + " " + c[i]);
            return rs.Count + (parts.Count > 0 ? " (" + string.Join(", ", parts) + ")" : "");
        }

        static string CanProduce(Blackboard bb)
        {
            var l = bb.UnitWhitelist;
            if (l == null) return "";
            var sb = new StringBuilder();
            for (int i = 0; i < l.Count && i < 12; i++)
            {
                var id = l[i];
                bool option = bb.FindAnyProductionOption(id, out _, out _);
                bool allowed = bb.AllowedToProduceUnit(id);
                sb.Append(i > 0 ? ", " : "").Append(id).Append(option ? ": option yes" : ": option no").Append(allowed ? ", allowed yes" : ", allowed no");
            }

            return sb.ToString();
        }

        // ---- the id constants compiled into the AI ----

        /// <summary>NoosphereNetworkAgent.WantToBuild is `option.StructureIdentifier == "bdg_adm_pylon_s1"`: a twin of the relay counts.</summary>
        public static bool WantRelay(PurchaseScheduler.StructureOption __0, ref bool __result)
        {
            try
            {
                var id = __0?.StructureIdentifier;
                if (id == null || !Hive.Ready || !Packs.ToDonor.TryGetValue(id, out var donor)) return true;
                __result = donor == Relay;
                return false;
            }
            catch
            {
                return true;
            }
        }

        /// <summary>SteeleAgent.WantToBuild is `option.StructureIdentifier == "bdg_nec_production1_s1"`.</summary>
        public static bool WantStele(PurchaseScheduler.StructureOption __0, ref bool __result)
        {
            try
            {
                var id = __0?.StructureIdentifier;
                if (id == null || !Hive.Ready || !Packs.ToDonor.TryGetValue(id, out var donor)) return true;
                __result = donor == Stele;
                return false;
            }
            catch
            {
                return true;
            }
        }

        /// <summary>TemplateStructureSolver.QueryLegalStatus: its placement rules name donor structures (the relay), so it is asked in donor ids.</summary>
        public static void LegalStatus(ref string __1)
        {
            try
            {
                if (__1 != null && Hive.Ready && Packs.ToDonor.TryGetValue(__1, out var donor)) __1 = donor;
            }
            catch
            {
            }
        }

        // ---- census ----

        /// <summary>PurchaseScheduler.ExecuteBestPurchase prefix (Census): what the AI of a watched slot orders.</summary>
        public static void Purchase(PurchaseScheduler __instance, IPurchaseAgent __0)
        {
            try
            {
                var bb = __instance?._blackboard;
                if (bb == null || __0 == null) return;
                int slot = (int)bb.BattleSlotId;
                if (!Watched(slot, bb)) return;
                string what;
                try { what = __0.BestOptionDescription; } catch { what = "?"; }
                string agent;
                try { agent = __0.Cast<Il2CppSystem.Object>().GetIl2CppType().Name; } catch { agent = "agent"; }
                if (!Bought.TryGetValue(slot, out var l)) Bought[slot] = l = new List<string>();
                l.Add(agent.Replace("Agent", "") + ": " + what);
                if (l.Count > 12) l.RemoveAt(0);
                BoughtCount[slot] = (BoughtCount.TryGetValue(slot, out var c) ? c : 0) + 1;
                Purchases++;
            }
            catch (Exception e)
            {
                Fail("purchase log", e);
            }
        }

        /// <summary>Pack slots, and per donor faction of a pack in this battle the first stock AI slot seen (the control).</summary>
        static bool Watched(int slot, Blackboard bb)
        {
            if (Packs.ForSlot(slot) != null) return true;
            int f = (int)bb.Faction;
            bool donor = false;
            foreach (var p in Packs.All)
                if (p.Slots.Count > 0 && (int)p.Donor == f) donor = true;
            if (!donor) return false;
            if (!ControlSlot.TryGetValue(f, out var c)) ControlSlot[f] = c = slot;
            return c == slot;
        }

        static string Counts(IL.Dictionary<string, int> d)
        {
            if (d == null) return "";
            var l = new List<string>();
            foreach (var kv in d)
                if (kv.Value != 0) l.Add(kv.Key + ": " + kv.Value);
            l.Sort(StringComparer.Ordinal);
            return string.Join(", ", l);
        }

        static string Try(Func<string> f)
        {
            try { return f(); } catch (Exception e) { return "?(" + e.GetType().Name + ")"; }
        }

        static void Census(SkirmishAIPlanner planner, Blackboard bb, int slot, Pack pack)
        {
            if (!Watched(slot, bb)) return;
            long now = System.Diagnostics.Stopwatch.GetTimestamp();
            if (NextCensus.TryGetValue(slot, out var next) && now < next) return;
            // the first line 20 s after the planner's first plan, then one a minute
            NextCensus[slot] = now + System.Diagnostics.Stopwatch.Frequency * (next == 0 ? 20 : 60);
            if (next == 0) return;
            string who = pack != null ? pack.Id : "stock " + bb.Faction;
            var sb = new StringBuilder();
            sb.Append($"ai {who} slot {slot}: phase {Try(() => bb._currentGamePhaseIndex + " " + bb._currentGamePhase?.DEBUG_Name)}");
            sb.Append($", army {Try(() => bb.UnitCount + " units rating " + bb.ArmyRating + " (phase wants " + bb.MinimumArmyCount + "-" + bb.DesiredArmyCount + ")")}");
            sb.Append($", income req {Try(() => Income(bb, ResourceType.Requisition))} power {Try(() => Income(bb, ResourceType.Power))} (now/required/target)");
            if (bb.Faction == Faction.AdeptusMechanicus)
                sb.Append($", noosphere {Try(() => bb.GetNoosphereLevel() + "/" + bb.RequiredNoosphereLevel + "/" + bb.TargetNoosphereLevel)}" +
                          $" (highest reached {Try(() => KingArt.BattleLib.Battle.NoosphereNetworkSystem.GetHighestNoosphereNetworkLevelAchieved((BattleSlotId)slot).ToString())})");
            sb.Append($", owns structures {{{Try(() => Counts(bb._ownedStructureIdentifiers))}}}");
            sb.Append($", units {{{Try(() => Counts(bb._ownedUnitIdentifiers))}}}");
            sb.Append($", production buildings {Try(() => bb.GetOwnedProductionBuildingCount() + " (" + bb.GetOwnUpgradedProductionBuildingCount() + " upgraded)")}");
            sb.Append($", resource points {Try(() => bb.GetCapturedResourcePointCount(ResourceType.Requisition) + " req " + bb.GetCapturedResourcePointCount(ResourceType.Power) + " power, " + bb.GetUpgradedResourcePointsCount() + " upgraded")}");
            sb.Append($", wants structures [{Try(() => Join(bb.DesiredProductionStructures))}]");
            sb.Append($", building upgrades wanted [{Try(() => Join(bb.DesiredBuildingUpgrades))}]");
            sb.Append($", unit upgrades wanted [{Try(() => Join(bb.UnitUpgradesWhitelist, 12))}] x{Try(() => bb.DesiredUnitUpgradeCount.ToString())}");
            sb.Append($", unit whitelist [{Try(() => Join(bb.UnitWhitelist))}]");
            sb.Append($", can produce [{Try(() => CanProduce(bb))}]");
            sb.Append($", build requests {Try(() => RequestReport(planner))}");
            if (pack != null)
                sb.Append($", build sites confirmed {SitesAsAsked} as asked + {SitesOtherId} under the other id, {SitesUnmatched} not");
            sb.Append($", purchases {(BoughtCount.TryGetValue(slot, out var bc) ? bc : 0)}, last [{(Bought.TryGetValue(slot, out var l) ? string.Join("; ", l) : "")}]");
            Say(sb.ToString());
        }

        static string Income(Blackboard bb, ResourceType t) =>
            $"{bb.GetPreTaxAndUpkeepIncomeAmount(t):0}/{bb.GetRequiredIncomeAmount(t):0}/{bb.GetTargetIncomeAmount(t):0}";
    }
}
