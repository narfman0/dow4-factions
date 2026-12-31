using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.AI.Skirmish.Purchase;
using KingArt.BattleLib.Config.OperatorConfigs;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Resources;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// A computer player's altar (Altars.cs, docs/avatars-plan.md step 5), from Hard up.
    ///
    /// Building it is the game's own business: the agent that buys production buildings gets the altar as one more thing that may stand on each
    /// building place where the altar's donor may stand (Spots). It wants one (Want) when the building it needs stands, no altar and no avatar
    /// of the slot is there and the army is larger than the phase asks for. An option of this price always loses to the next squad, so the slot saves
    /// for it as for the primarch, after him (Primarch.cs).
    ///
    /// Then it gives squads as a person does (Altars.Feed): only what the army has beyond the phase's least size, so it buys new ones meanwhile.
    /// Runs on the simulation's thread, from the simulation's state alone.
    /// </summary>
    internal static class AltarAi
    {
        /// <summary>[Test] AvatarAI: false = computer players have no altar.</summary>
        internal static bool On = true;
        internal const int FromLevel = (int)AIDifficulty.Hard;
        const int PerSecond = 16;
        const float Patience = 240f, Longest = 300f, Pause = 120f, First = 1.05f;   // seconds; the primarch's 1.1 comes first, everything else is worth 1 at most

        sealed class Player
        {
            public Pack Pack;
            public int Army, Least, Ready, Since, Asked = -1000, Looked = -1;
            public float Wait;
            public bool Wants, Saving;
            public string Why;
        }

        static readonly SortedDictionary<int, Player> BySlot = new SortedDictionary<int, Player>();
        static readonly ConcurrentQueue<string> Lines = new ConcurrentQueue<string>();
        static int _errors;

        static readonly HashSet<IntPtr> SpotsDone = new HashSet<IntPtr>();

        internal static void Reset()
        {
            BySlot.Clear();
            SpotsDone.Clear();
        }

        /// <summary>Game.SetupBattle prefix: a computer player's slot of a pack.</summary>
        internal static void Give(Pack pack, int slot, int level)
        {
            if (pack.Native.Altars.Count == 0) return;
            bool plays = On && level >= FromLevel;
            if (plays) BySlot[slot] = new Player { Pack = pack };
            Plugin.Note($"altar: slot {slot}: computer player, {(level < 0 ? "level unknown" : ((AIDifficulty)level).ToString())}: {(plays ? "may build one" : "none for this slot")}");
        }

        internal static bool Plays(int slot) => BySlot.ContainsKey(slot);

        internal static void Drain()
        {
            while (Lines.TryDequeue(out var l)) Plugin.Note(l);
        }

        static void Fail(Exception e)
        {
            if (_errors++ < 8) Lines.Enqueue("altar ai FAILED: " + e);
        }

        internal static void Install(Harmony h)
        {
            if (!On || !Packs.All.Exists(p => p.Native.Altars.Count > 0)) return;
            h.Patch(AccessTools.Method(typeof(ProductionBuildingAgent), "WantToBuild"), prefix: new HarmonyMethod(typeof(AltarAi), nameof(Want)));
            h.Patch(AccessTools.Method(typeof(ProductionBuildingAgent), "GetOptionUtilityValue"), prefix: new HarmonyMethod(typeof(AltarAi), nameof(Worth)));
            h.Patch(AccessTools.Method(typeof(AbstractBuildingAgent), "Plan"), postfix: new HarmonyMethod(typeof(AltarAi), nameof(Planned)));
            h.Patch(AccessTools.Method(typeof(ProductionBuildingAgent), "NarrowDownOptions"), postfix: new HarmonyMethod(typeof(AltarAi), nameof(Narrowed)));
            Plugin.Note("hooked ProductionBuildingAgent.WantToBuild, GetOptionUtilityValue and NarrowDownOptions, AbstractBuildingAgent.Plan (altars)");
        }

        /// <summary>The slot's building places: wherever the altar's donor may stand, the altar may too.</summary>
        internal static void Spots(PurchaseScheduler ps, Pack pack, int slot)
        {
            if (!Plays(slot) || !Hive.Ready || !SpotsDone.Add(ps.Pointer)) return;
            var plots = ps._productionBuildingAgent?._plotOptions;
            if (plots == null) return;
            foreach (var a in pack.Native.Altars)
            {
                if (!ConstructionOptionData.TryGetData(a.Option, out var option) || option == null) continue;
                if (!pack.ToTwin.TryGetValue(a.Donor, out var twin)) twin = a.Donor;
                var cost = new Il2CppSystem.Collections.Generic.List<ResourceCost>();
                cost.Add(new ResourceCost(ResourceType.Requisition, a.Cost[0]));
                cost.Add(new ResourceCost(ResourceType.Power, a.Cost[1]));
                int n = 0;
                for (int i = 0; i < plots.Count; i++)
                {
                    var l = plots[i]?.StructureOptions;
                    PurchaseScheduler.StructureOption like = null;
                    bool has = false;
                    for (int j = 0; l != null && j < l.Count; j++)
                    {
                        // the pack's ids, or the donor's when this computer player plans in those (Ai.cs)
                        if (l[j]?.StructureIdentifier == twin || l[j]?.StructureIdentifier == a.Donor) like = l[j];
                        if (l[j]?.StructureIdentifier == a.Id) has = true;
                    }

                    if (like == null || has) continue;
                    l.Add(new PurchaseScheduler.StructureOption
                    {
                        ConstructionIdentifier = a.Option, StructureIdentifier = a.Id, Position = like.Position, Rotation = like.Rotation,
                        Costs = new Il2CppSystem.Collections.Generic.IReadOnlyList<ResourceCost>(cost.Pointer)
                    });
                    n++;
                }

                Lines.Enqueue($"altar ai: slot {slot}: {n} of {plots.Count} building places can take {a.Id}");
            }
        }

        static Altar RuleOf(Player p, string structure) => structure == null ? null : p.Pack.Native.Altars.Find(a => a.Id == structure);

        static Player Of(PurchaseAgent<KingArt.BattleLib.Construction.ConstructionOptionId> agent, out Blackboard bb)
        {
            bb = agent?._blackBoard;
            return bb != null && BySlot.TryGetValue((int)bb.BattleSlotId, out var p) ? p : null;
        }

        public static bool Want(ProductionBuildingAgent __instance, PurchaseScheduler.StructureOption __0, ref bool __result)
        {
            if (BySlot.Count == 0) return true;
            try
            {
                var p = Of(__instance, out var bb);
                var a = p == null ? null : RuleOf(p, __0?.StructureIdentifier);
                if (a == null) return true;
                int now = Battle.Instance.CurrentTick;
                if (p.Looked != now)
                {
                    p.Looked = now;
                    Count(p, bb);
                    var why = Not(p, a, (int)bb.BattleSlotId, now);
                    p.Wants = why == null;
                    if (why != p.Why) Lines.Enqueue($"altar ai: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) {(why == null ? "wants" : "does not want")} {a.Id}{(why == null ? "" : ": " + why)}, army {p.Army} of {p.Least}, tick {now}");
                    p.Why = why;
                }

                __result = p.Wants;
                return false;
            }
            catch (Exception e)
            {
                Fail(e);
                return true;
            }
        }

        /// <summary>
        /// ProductionBuildingAgent.NarrowDownOptions postfix. The game keeps only what the phase lists as its next building, and no phase lists an altar: without
        /// this the agent never has a best option for it. While the slot saves, all options go on, and the altar is worth the most of them (Worth).
        /// </summary>
        public static void Narrowed(ProductionBuildingAgent __instance, Il2CppSystem.Collections.Generic.List<PurchaseOption<KingArt.BattleLib.Construction.ConstructionOptionId>> __0,
            Il2CppSystem.Collections.Generic.List<PurchaseOption<KingArt.BattleLib.Construction.ConstructionOptionId>> __1)
        {
            if (BySlot.Count == 0) return;
            try
            {
                var p = Of(__instance, out _);
                if (p == null || !p.Wants || p.Asked != Battle.Instance.CurrentTick) return;
                __1.Clear();
                __1.AddRange(new Il2CppSystem.Collections.Generic.IEnumerable<PurchaseOption<KingArt.BattleLib.Construction.ConstructionOptionId>>(__0.Pointer));
            }
            catch (Exception e)
            {
                Fail(e);
            }
        }

        static void Count(Player p, Blackboard bb)
        {
            p.Army = bb._unitCount;
            p.Least = bb._currentGamePhase?.GetMinimumArmyCount() ?? 99;
        }

        /// <summary>Why not now, null = it wants one.</summary>
        static string Not(Player p, Altar a, int slot, int now)
        {
            if (Altars.Has(slot)) return "it has one";
            if (now < p.Ready) return "not yet again";
            var needs = a.Needs == null ? null : Hive.Translate(slot, a.Needs);
            if (needs != null && !Altars.Stands(slot, needs)) return "no " + needs;
            if (SimRead.Units(slot).Exists(e => SimRead.Id(e) == a.Unit)) return a.Unit + " lives";
            if (Primarch.Saves(slot)) return "it saves for the primarch";
            return p.Army < (p.Saving ? p.Least * 0.6f : p.Least) ? "the army comes first" : null;   // a new phase asks for more squads: no reason to give up what is half saved
        }

        /// <summary>What it is worth, in the place of the game's sum, which knows only the phase's own buildings.</summary>
        public static bool Worth(ProductionBuildingAgent __instance, PurchaseScheduler.StructureOption __0, float __1, ref float __result)
        {
            if (BySlot.Count == 0) return true;
            try
            {
                var p = Of(__instance, out _);
                if (p == null || RuleOf(p, __0?.StructureIdentifier) == null) return true;
                p.Wait = __1;
                bool soon = __1 <= Patience || p.Saving;
                if (soon) p.Asked = Battle.Instance.CurrentTick;
                __result = soon ? 10f : 0f;   // above every other building; how much the agent's best is worth to the slot is Planned's
                return false;
            }
            catch (Exception e)
            {
                Fail(e);
                return true;
            }
        }

        /// <summary>AbstractBuildingAgent.Plan postfix: while the slot saves, nothing else is bought but the primarch.</summary>
        public static void Planned(AbstractBuildingAgent __instance)
        {
            if (BySlot.Count == 0) return;
            try
            {
                var p = Of(__instance, out var bb);
                if (p == null) return;
                Count(p, bb);
                if (__instance.TryCast<ProductionBuildingAgent>() == null) return;
                int now = Battle.Instance.CurrentTick;
                bool saves = p.Asked == now && p.Wants;
                if (saves && !p.Saving) p.Since = now;
                if (saves && now - p.Since > Longest * PerSecond)
                {
                    saves = false;
                    p.Ready = now + (int)(Pause * PerSecond);
                }

                if (saves) new IPurchaseAgent(__instance.Pointer).UtilityValue = First;
                if (saves == p.Saving) return;
                p.Saving = saves;
                Lines.Enqueue($"altar ai: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) {(saves ? "saves" : "no longer saves")} for its altar: about {p.Wait:0} s to go, army {p.Army} of {p.Least}, tick {now}");
            }
            catch (Exception e)
            {
                Fail(e);
            }
        }

        /// <summary>The altar stands or its unit lives: the next one not before a while after that.</summary>
        internal static void Busy(int slot)
        {
            if (BySlot.TryGetValue(slot, out var p)) p.Ready = Battle.Instance.CurrentTick + (int)(Pause * PerSecond);
        }

        /// <summary>How many squads the army can spare.</summary>
        internal static int Spare(int slot) => BySlot.TryGetValue(slot, out var p) ? p.Army - p.Least : 0;
    }
}
