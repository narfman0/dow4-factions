using System;
using System.Collections.Generic;
using System.Globalization;
using System.Runtime.InteropServices;
using System.Text;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.AI;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.AI.Skirmish.Purchase;
using KingArt.BattleLib.Resources;
using IL = Il2CppSystem.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// A computer player that waits for a building must not stop buying everything else.
    ///
    /// The game's PurchaseScheduler lets the one agent with the highest utility act per round. On rules with builders (Mechanicus, so the Guard
    /// and the Tau) a building agent does not buy: it files a request, and the money goes when a builder has reached the site. A builder without
    /// a safe path (BuildAssignment.Update: HasSafePath) stands still, the request is filed again every round, the agent keeps the highest
    /// utility, and nothing else is bought for minutes, however much money there is. Enemies in the base are enough for that.
    /// So once a building that could be paid has been waited for longer than Limit, every second round goes to the other agents. The rounds in
    /// between keep the request alive. As long as the money for the building is missing nothing changes: saving for it is the game's intention.
    /// Pack slots only; the game's own factions keep their behaviour.
    /// </summary>
    internal static class AiPatience
    {
        /// <summary>Ticks (16 a second) a payable building may hold everything up. [Test] AiPatience, 0 = for ever, as the game does it.</summary>
        internal static int Limit = 240;
        internal static int Waits, Rounds;

        sealed class Wait
        {
            public string Id;
            public int Since, Said, Turn;
        }

        static readonly Dictionary<int, Wait> Waiting = new Dictionary<int, Wait>();
        static readonly Dictionary<int, SkirmishAIPlanner> Planners = new Dictionary<int, SkirmishAIPlanner>();
        static IL.List<ResourceCost> _calc;
        static int _errors;

        internal static void Reset()
        {
            Waiting.Clear();
            Planners.Clear();
            Waits = Rounds = 0;
        }

        internal static void Seen(int slot, SkirmishAIPlanner planner) => Planners[slot] = planner;

        /// <summary>A building of a slot stands: what it waited for, if it was this one.</summary>
        internal static void Placed(int slot, string id)
        {
            if (Waiting.TryGetValue(slot, out var w) && (w.Id == id || (Packs.ToDonor.TryGetValue(id, out var d) && w.Id == d))) Waiting.Remove(slot);
        }

        /// <summary>
        /// What a building agent wants most. PurchaseAgent._bestOption (0x20) is a struct with a text in it, which the interop layer hands out as a
        /// copy: utility 0x20, plot 0x24, structure option 0x38 (AbstractBuildingAgent.ExecuteBestPurchase reads it the same way).
        /// </summary>
        static PurchaseScheduler.StructureOption Wanted(AbstractBuildingAgent a)
        {
            if (BitConverter.Int32BitsToSingle(Marshal.ReadInt32(a.Pointer, 0x20)) < 0f) return null;
            int plot = Marshal.ReadInt32(a.Pointer, 0x24), option = Marshal.ReadInt32(a.Pointer, 0x38);
            var plots = a._plotOptions;
            if (plots == null || plot < 0 || plot >= plots.Count) return null;
            var options = plots[plot]?.StructureOptions;
            return options == null || option < 0 || option >= options.Count ? null : options[option];
        }

        /// <summary>PurchaseScheduler.TryChooseBestAgent prefix: the utilities are fresh, nobody has been chosen yet.</summary>
        public static void Choosing(PurchaseScheduler __instance)
        {
            try
            {
                var bb = __instance?._blackboard;
                if (bb == null || !Hive.Ready) return;
                int slot = (int)bb.BattleSlotId;
                var pack = Packs.ForSlot(slot);
                if (pack == null) return;
                var agents = __instance._agents;
                IPurchaseAgent best = null;
                float top = -1f;
                for (int i = 0; i < agents.Count; i++)
                {
                    float u = agents[i].UtilityValue;
                    if (u > top) { top = u; best = agents[i]; }
                }

                var building = top < 0.1f ? null : best.TryCast<AbstractBuildingAgent>();
                var want = building == null ? null : Wanted(building);
                if (want == null || !PurchaseScheduler.CanPayResources(want.Costs, bb, _calc ??= new IL.List<ResourceCost>()))
                {
                    Waiting.Remove(slot);
                    return;
                }

                int tick = Battle.Instance.CurrentTick;
                if (!Waiting.TryGetValue(slot, out var w)) Waiting[slot] = w = new Wait { Since = tick, Said = int.MinValue };
                w.Id = want.StructureIdentifier;
                int waited = tick - w.Since;
                if (waited < (Limit > 0 ? Limit : 240)) return;
                if (tick - (long)w.Said > 960)
                {
                    if (w.Said == int.MinValue) Waits++;
                    w.Said = tick;
                    Ai.Say($"ai waits: slot {slot} {pack.Id} tick {tick} has the money for {w.Id} at {F(want.Position.X)},{F(want.Position.Y)} since {waited / 16} s, utility {F(top)}; " +
                           $"{(Limit > 0 ? "the others may buy meanwhile" : "nothing else is bought (AiPatience=0)")}; builders: {Try(() => Builders(slot))}");
                }

                if (Limit <= 0 || w.Turn++ % 2 != 0) return;
                Rounds++;
                for (int i = 0; i < agents.Count; i++)
                    if (agents[i].TryCast<AbstractBuildingAgent>() != null) agents[i].UtilityValue = 0f;
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Ai.Say("ai: waiting for a building: " + e);
            }
        }

        static string F(float v) => v.ToString("0.##", CultureInfo.InvariantCulture);
        static string Try(Func<string> f) { try { return f(); } catch (Exception e) { return "?(" + e.Message + ")"; } }

        /// <summary>Where the slot's builders are and whether they have a safe way (test log).</summary>
        static string Builders(int slot)
        {
            if (!Planners.TryGetValue(slot, out var p)) return "?";
            var sb = new StringBuilder();
            var pool = p._buildTaskForces;
            var l = pool._activeList;
            for (int i = 0; i < l.Count; i++)
            {
                var f = pool[l[i]];
                if (f?.Units == null || f.Units.Count == 0) continue;
                int e = f.Units[0];
                SimRead.At(e, out var x, out var y);
                sb.Append(sb.Length > 0 ? "; " : "").Append($"{SimRead.Name(e)} at {F(x)},{F(y)} {(f.HasBuildTarget ? $"for {F(f.TargetPosition.X)},{F(f.TargetPosition.Y)}, safe path of {f.SafePath?.Count ?? -1} steps" : "without a site")}");
            }

            return sb.Length == 0 ? "none" : sb.ToString();
        }
    }
}
