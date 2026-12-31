using System;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Data.Recommendations.Conditions;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Recommendations;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// The game's hints ("Build a Chapel Barracks", "Research available"; its code calls them recommendations). Each has
    /// conditions about buildings, build options, upgrades, research and commanders of one faction, by id: "has no
    /// bdg_ork_production1". A pack's slot owns bdg_dke_production1, so that hint came although the building stood, and
    /// others, which want a building to be there, never came. The conditions of a pack's player are read from a copy of the
    /// hint that names the pack's own things, and so is what a click on the hint selects.
    /// </summary>
    internal static class Hints
    {
        /// <summary>[Test] OwnHints: false = as up to 0.6.0.</summary>
        internal static bool On = true;

        sealed class Set
        {
            public readonly Dictionary<string, RecommendationData> Copies = new Dictionary<string, RecommendationData>(StringComparer.Ordinal);
            /// <summary>Hints about something the pack does not have: they get a condition that is never met.</summary>
            public readonly HashSet<string> Never = new HashSet<string>(StringComparer.Ordinal);
        }

        static readonly Dictionary<string, Set> Sets = new Dictionary<string, Set>(StringComparer.Ordinal);
        static int _given, _errors;

        internal static void Install(Harmony h)
        {
            if (!On) return;
            Plugin.Hook(h, typeof(RecommendationSystem), "InitializeRecommendation", typeof(Hints), prefix: nameof(Read));
            Plugin.Hook(h, typeof(KingArt.UI.DataBindingItems.InGameHud.Notifications.IngameRecommendationItemViewModel), "OnClick", typeof(Hints),
                prefix: nameof(Click), postfix: nameof(Clicked));
        }

        /// <summary>Game.SetupBattle prefix (main thread), after the pack's twins exist: the copies for a slot a person plays.</summary>
        internal static void Prepare(Pack pack)
        {
            if (!On || Sets.ContainsKey(pack.Id)) return;
            var set = Sets[pack.Id] = new Set();
            int rewritten = 0;
            try
            {
                var all = new List<RecommendationData>();
                foreach (var kv in RecommendationData.DataByName)
                    if (kv.Value?.SimulationData != null && ((int)kv.Value.SimulationData.Factions & (1 << (int)pack.Donor)) != 0) all.Add(kv.Value);
                foreach (var src in all)
                {
                    var id = src._identifier;
                    var missing = new SortedSet<string>(StringComparer.Ordinal);
                    try
                    {
                        var copy = (RecommendationData)(object)Graph.Runtime(U.Instantiate(src));
                        copy.name = id + pack.Infix.TrimEnd('_');
                        if (src.TriggerConditions != null && copy.TriggerConditions != null && src.TriggerConditions.Pointer == copy.TriggerConditions.Pointer)
                            throw new Exception("its conditions were not copied");
                        var v = new Graph.Visitor { Asset = a => Own(pack, a, missing) };
                        Graph.Walk(copy, v);
                        copy.ModifySimulationData();
                        rewritten += v.Changed;
                        set.Copies[id] = copy;
                        if (missing.Count == 0) continue;
                        set.Never.Add(id);
                        copy.SimulationData.TriggerConditions = Never();
                        Plugin.Note($"hints {pack.Id}: {id} names what the pack does not have ({string.Join(", ", missing)}): it never comes");
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"hints {pack.Id}: {id} stays the donor's: {e.Message}");
                    }
                }

                Plugin.Note($"hints {pack.Id}: {set.Copies.Count} of {all.Count} ask for the pack's own buildings, research and commanders ({rewritten} names), {set.Never.Count} never come");
                if (Plugin.CensusOn) foreach (var kv in set.Copies) Plugin.Note($"hint {pack.Id} {kv.Key}: {Names(kv.Value)}");
            }
            catch (Exception e)
            {
                Plugin.Note($"hints {pack.Id}: {e}");
            }
        }

        /// <summary>The pack's own building, option, upgrade, research, unit or ability for one of the donor's.</summary>
        static U Own(Pack pack, U asset, SortedSet<string> missing)
        {
            if (asset == null) return asset;
            var a = Graph.Runtime(asset);
            string id;
            U own = null;
            switch (a)
            {
                case StructureData s:
                    id = s._identifier;
                    if (Twin(pack, id, out var t) && StructureData.TryGetData(t, out var s1)) own = s1;
                    break;
                case UnitData u:
                    id = u._identifier;
                    if (Twin(pack, id, out t) && UnitData.TryGetData(t, out var u1)) own = u1;
                    break;
                case ConstructionOptionData c:
                    id = c._identifier;
                    if (Twin(pack, id, out t) && ConstructionOptionData.TryGetData(t, out var c1)) own = c1;
                    break;
                case UpgradeData g:
                    id = g._identifier;
                    if (Twin(pack, id, out t) && UpgradeData.TryGetData(t, out var g1)) own = g1;
                    break;
                case ResearchData r:
                    id = r._identifier;
                    if (Twin(pack, id, out t) && ResearchData.TryGetData(t, out var r1)) own = r1;
                    break;
                case StratagemData st:
                    id = st._identifier;
                    if (Twin(pack, id, out t) && StratagemData.TryGetData(t, out var st1)) own = st1;
                    break;
                case AbstractAbilityData ab:
                    id = ab._identifier;
                    if (Twin(pack, id, out t) && AbstractAbilityData.TryGetData(t, out var ab1)) own = ab1;
                    break;
                default:
                    return asset; // other hints, pictures: the same for everybody
            }

            if (own != null) return own;
            if (id != null && id.IndexOf(pack.DonorInfix, StringComparison.Ordinal) >= 0) missing.Add(id);
            return asset;
        }

        static bool Twin(Pack pack, string id, out string twin)
        {
            twin = null;
            return id != null && pack.ToTwin.TryGetValue(id, out twin);
        }

        static Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<AbstractRecommendationConditionSimulationData> Never() =>
            new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<AbstractRecommendationConditionSimulationData>(new AbstractRecommendationConditionSimulationData[]
            {
                new HasStructureRecommendationConditionSimulationData { Identifier = "bdg_none", Comparison = AmountComparison.GreaterThanEqual, Amount = 1 }
            });

        /// <summary>RecommendationSystem.InitializeRecommendation prefix, on the simulation's thread at the battle's first tick, for the
        /// local player's slot only. The hint keeps its own id (its text goes by that): the caller sets it from the original.</summary>
        public static void Read(BattleSlotId __0, ref RecommendationSimulationData __1)
        {
            try
            {
                var pack = Packs.ForSlot((int)__0);
                if (pack == null || __1 == null || !Sets.TryGetValue(pack.Id, out var set) || !set.Copies.TryGetValue(__1.Identifier ?? "", out var copy)) return;
                __1 = copy.SimulationData;
                _given++;
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("hints: " + e);
            }
        }

        /// <summary>
        /// "Commander Incapacitated" is there once per commander, all with the same words, but the game has none for the primarch and
        /// the Tech-Priest: their hint showed its bare key. A pack's player reads the words of the others.
        /// </summary>
        internal static void TextKey(ref string key)
        {
            if (!On || key == null || !key.StartsWith("rec_", StringComparison.Ordinal) || Packs.Local == null) return;
            var tail = key.EndsWith("_plain", StringComparison.Ordinal) ? "_plain" : "";
            if (key == "rec_spm_hero_downed_primarch_lion" + tail) key = "rec_spm_hero_downed_termcptuniq" + tail;
            else if (key == "rec_adm_hero_downed_tchpriestuniq" + tail) key = "rec_adm_hero_downed_tchnoarchuniq" + tail;
        }

        // ---------------------------------------------------------------- a click on the hint (main thread)

        static RecommendationData _lent;
        static KingArt.ListWrapper.RecommendationActionDataList _was;

        /// <summary>The click selects a building, moves the camera there and lights up a button, as the hint's data says: the pack's for this moment.</summary>
        public static void Click(KingArt.UI.DataBindingItems.InGameHud.Notifications.IngameRecommendationItemViewModel __instance)
        {
            try
            {
                Clicked();
                var pack = Packs.Local;
                if (pack == null || !Sets.TryGetValue(pack.Id, out var set)) return;
                var id = __instance.Identifier;
                if (id == null || !set.Copies.TryGetValue(id, out var copy) || !RecommendationData.TryGetData(id, out var src) || src == null) return;
                _was = src.SelectActions;
                _lent = src;
                src.SelectActions = copy.SelectActions;
                if (Plugin.CensusOn) Plugin.Note($"hint {id} clicked");
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("hints: " + e);
            }
        }

        public static void Clicked()
        {
            if (_lent == null) return;
            _lent.SelectActions = _was;
            _lent = null;
        }

        // ---------------------------------------------------------------- test

        static readonly HashSet<string> Seen = new HashSet<string>(StringComparer.Ordinal);
        static readonly List<(string id, float at)> Pictures = new List<(string, float)>();

        internal static void Reset()
        {
            Seen.Clear();
            Clicked();
        }

        /// <summary>Main thread: a picture of each hint, a second after it has come up.</summary>
        internal static void Picture(string id) => Pictures.Add((id, UnityEngine.Time.unscaledTime + 1f));

        internal static void Tick()
        {
            if (Pictures.Count == 0 || UnityEngine.Time.unscaledTime < Pictures[0].at) return;
            var id = Pictures[0].id;
            Pictures.RemoveAt(0);
            PlayerOrders.Say(All(PlayerOrders.TickNow));
            UnityEngine.ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"hint_{id}.png"));
        }

        /// <summary>What a hint's data names, for the log.</summary>
        static string Names(RecommendationData d)
        {
            var ids = new SortedSet<string>(StringComparer.Ordinal);
            Graph.Walk(d.ActivationConditions, new Graph.Visitor { Asset = a => { ids.Add(a.name); return a; } });
            Graph.Walk(d.TriggerConditions, new Graph.Visitor { Asset = a => { ids.Add(a.name); return a; } });
            return string.Join(" ", ids.Where(x => !x.StartsWith("rec_", StringComparison.Ordinal)));
        }

        /// <summary>Simulation thread, once a second (PlayerOrders): the hints that have come up since the last look.</summary>
        internal static string New()
        {
            var rs = Battle.RecommendationSystem;
            if (rs == null || rs._displayed == null) return null;
            for (int i = 0; i < rs._displayed.Count; i++)
                if (Seen.Add(rs._displayed[i])) return rs._displayed[i];
            return null;
        }

        /// <summary>The order "hintclick rec_...": a click on that hint by the player (main thread).</summary>
        internal static void Press(string id) =>
            new KingArt.UI.DataBindingItems.InGameHud.Notifications.IngameRecommendationItemViewModel(id, (BattleSlotId)Lobby.LocalSlot).OnClick();

        /// <summary>The order "hints x": all hints of the player and how they stand.</summary>
        internal static string All(int tick)
        {
            var rs = Battle.RecommendationSystem;
            if (rs == null) return "hints: no system";
            var on = new List<string>();
            var ids = new Il2CppSystem.Collections.Generic.List<string>();
            rs.FillAllRecommendationIds(ids);
            for (int i = 0; i < ids.Count; i++) if (rs.IsRecommendationActive(ids[i])) on.Add(ids[i]);
            var shown = new List<string>();
            for (int i = 0; i < rs._displayed.Count; i++) shown.Add(rs._displayed[i]);
            return $"hints at tick {tick}: on {rs.Enabled}, {ids.Count} for this player ({_given} with the pack's own names); on the screen [{string.Join(" ", shown)}]; active [{string.Join(" ", on)}]";
        }
    }
}
