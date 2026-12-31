using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.AI.Skirmish.Purchase;
using KingArt.BattleLib.Config.OperatorConfigs;

namespace DoW4Factions
{
    /// <summary>
    /// The primarch of a computer player (pack.json "primarch": true, docs/avatars-plan.md). From Medium up he is on the slot's hero list,
    /// which makes his build option work; the two easy levels do not get him.
    ///
    /// The game's HeroAgent keeps one hero, the first of that list, and does nothing while he is on the field. So whenever it has no
    /// use for its turn (the commander lives, is being built, or his cooldown runs) it is asked about the primarch instead, with the
    /// same checks. After his fall the phase's own hero cooldown counts for him too.
    ///
    /// What the game buys next is the option worth most, and an option is worth less the longer the slot has to save for it (half at
    /// 40 s, a tenth at 180 s). So a hero of this price always lost to the next squad, which then spent the money. Hence the slot saves
    /// (Planned): with an army of at least the size the phase asks for, and him within three minutes' net income, he comes first
    /// and nothing else is bought until he is, for four minutes at most.
    /// Runs on the simulation's thread, from the simulation's state alone: every machine of an online match decides the same.
    /// </summary>
    internal static class Primarch
    {
        /// <summary>[Test] PrimarchAI: false = computer players have none, as before.</summary>
        internal static bool AI = true;
        internal const int FromLevel = (int)AIDifficulty.Medium;

        internal sealed class Him
        {
            public string Id;
            public int Ready;       // battle tick from which he may be bought (again)
            public int Since;       // the tick the slot began to save for him
            public bool Had, Wanted, Saving, Asked;
        }

        internal sealed class Turn
        {
            public string Hero;
            public float Timer;
            public Him Of;
        }

        static readonly Dictionary<int, Him> BySlot = new Dictionary<int, Him>();
        static readonly ConcurrentQueue<string> Lines = new ConcurrentQueue<string>();
        static int _errors;

        internal static void Install(Harmony h)
        {
            if (!AI || !Packs.All.Exists(p => p.Commanders.Count < p.Heroes.Count)) return;
            var m = AccessTools.Method(typeof(HeroAgent), "TrySetBestOption");
            h.Patch(m, prefix: new HarmonyMethod(typeof(Primarch), nameof(Before)) { priority = Priority.First },
                postfix: new HarmonyMethod(typeof(Primarch), nameof(After)) { priority = Priority.Last });
            h.Patch(AccessTools.Method(typeof(HeroAgent), "Plan"), postfix: new HarmonyMethod(typeof(Primarch), nameof(Planned)));
            Plugin.Note("hooked HeroAgent.TrySetBestOption and Plan (primarch)");
        }

        /// <summary>Game.SetupBattle prefix: a new battle.</summary>
        internal static void Reset() => BySlot.Clear();

        /// <summary>Game.SetupBattle prefix: this computer player may buy him.</summary>
        internal static void Give(int slot, string id) => BySlot[slot] = new Him { Id = id };

        /// <summary>Does this slot put money aside for him just now?</summary>
        internal static bool Saves(int slot) => BySlot.TryGetValue(slot, out var him) && him.Saving;

        /// <summary>Main thread: write what the simulation's thread queued.</summary>
        internal static void Drain()
        {
            while (Lines.TryDequeue(out var l)) Plugin.Note(l);
        }

        public static void Before(HeroAgent __instance, out Turn __state)
        {
            __state = null;
            try
            {
                if (BySlot.Count == 0) return;
                var bb = __instance._blackBoard;
                if (bb == null || !BySlot.TryGetValue((int)bb.BattleSlotId, out var him)) return;
                him.Asked = false;
                int now = Battle.Instance.CurrentTick;
                if (bb.OwnsUnit(him.Id, true))
                {
                    if (!him.Had) Lines.Enqueue($"primarch: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) has {him.Id} on the field or in production, tick {now}");
                    him.Had = true;
                    him.Wanted = him.Saving = false;
                    him.Ready = now + Cooldown(bb);
                    return;
                }

                if (him.Had) Lines.Enqueue($"primarch: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) has lost {him.Id}, tick {now}; he can be bought again from tick {him.Ready}");
                him.Had = false;
                if (now < him.Ready) return;
                var hero = __instance._heroToSpawn;
                // the commander comes first
                if (hero != null && __instance._timer <= 0f && !bb.OwnsUnit(hero, true)) return;
                __state = new Turn { Hero = hero, Timer = __instance._timer, Of = him };
                __instance._heroToSpawn = him.Id;
                __instance._timer = 0f;
            }
            catch (Exception e)
            {
                Fail(e);
            }
        }

        public static void After(HeroAgent __instance, bool __result, Turn __state)
        {
            if (__state == null) return;
            try
            {
                __instance._heroToSpawn = __state.Hero;
                __instance._timer = __state.Timer;
                __state.Of.Asked = __result;
            }
            catch (Exception e)
            {
                Fail(e);
            }
        }

        /// <summary>HeroAgent.Plan postfix: how much he is worth to the slot is settled by now; first of all when the slot saves for him.</summary>
        public static void Planned(HeroAgent __instance)
        {
            if (BySlot.Count == 0) return;
            try
            {
                var bb = __instance._blackBoard;
                if (bb == null || !BySlot.TryGetValue((int)bb.BattleSlotId, out var him) || !him.Asked) return;
                him.Asked = false;
                var agent = new IPurchaseAgent(__instance.Pointer);
                float worth = agent.UtilityValue;
                int now = Battle.Instance.CurrentTick;
                float wait = Wait(worth);
                if (!him.Wanted) Lines.Enqueue($"primarch: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) can buy {him.Id}, about {wait:0} s to go, tick {now}");
                him.Wanted = true;
                var phase = bb._currentGamePhase;
                // the wait is reckoned from the income of one tick and jumps: once begun, only a shrunken army or the time ends it
                bool saves = phase != null && (him.Saving || wait <= Patience) && bb._unitCount + bb._unitCountInProduction >= phase.GetMinimumArmyCount();
                if (saves && !him.Saving) him.Since = now;
                if (saves && now - him.Since > Longest * PerSecond)
                {
                    saves = false;
                    him.Ready = now + (int)(Pause * PerSecond);
                }

                if (saves) agent.UtilityValue = First;
                if (saves == him.Saving) return;
                him.Saving = saves;
                Lines.Enqueue($"primarch: slot {(int)bb.BattleSlotId} (computer, {bb.Difficulty}) {(saves ? "saves" : "no longer saves")} for {him.Id}: " +
                              $"about {wait:0} s to go, army {bb._unitCount}+{bb._unitCountInProduction} of {(phase == null ? 0 : phase.GetMinimumArmyCount())}, tick {now}");
            }
            catch (Exception e)
            {
                Fail(e);
            }
        }

        const float Patience = 180f, Longest = 240f, Pause = 120f, First = 1.1f;   // seconds; no other option is worth more than 1

        /// <summary>Seconds until the slot can pay, read back from what the option is worth (AbstractUnitAgent.ChooseBestProducer).</summary>
        static float Wait(float worth) =>
            worth <= 0f ? float.PositiveInfinity
            : worth >= 1f ? 0f
            : AIPurchaseSettings.UnitsTimeToAffordHalfUtility * (float)Math.Pow(1.0 / ((double)worth * worth) - 1.0, 1.0 / AIPurchaseSettings.UnitsTimeToAffordFlatness);

        /// <summary>The phase's cooldown between two heroes, in ticks.</summary>
        static int Cooldown(Blackboard bb) => (int)Math.Ceiling(bb.HeroPurchaseCooldown * PerSecond);

        const int PerSecond = 16;

        static void Fail(Exception e)
        {
            if (_errors++ < 5) Lines.Enqueue("primarch: " + e);
        }
    }
}
