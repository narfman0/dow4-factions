using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Runtime.InteropServices;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.AI;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.Control;
using KingArt.BattleLib.Control.Actions;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Research;
using KingArt.BattleLib.Stratagem;
using Vectrics;
using IL = Il2CppSystem.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// Research and stratagems that suit the late army a pack's computer player has drawn (ai.json "research" and "stratagems").
    ///
    /// Research: ResearchAgent.FindNextOption starts, in every building, the first thing on the building's list that can be started. Research costs
    /// time only, one at a time per building, so the order is all there is to choose. The list of each building (EntityResearch) of a pack's
    /// computer player is put into the plan's order; what the plan does not name follows in the game's order.
    ///
    /// Stratagems: the game's computer player knows one bombardment or drop per faction and leaves the others alone. Here it uses the ones
    /// the plan lists for its army, the first ones first: one further down only when enough is left for those above it that are ready.
    /// From medium up; the two easy levels use what the game has them use. The bombardment itself stays the game's.
    /// Everything runs on the simulation thread from the battle's own state, without random numbers: all machines of a match do the same.
    /// </summary>
    internal static class AiLate
    {
        /// <summary>[Test] AiLateChoices: false = research and stratagems as the game chooses them.</summary>
        internal static bool On = true;
        internal static int Sorted, Used;

        const int Every = 32, Between = 320;
        const float Fight = 45f;

        /// <summary>Building -> how many things it had to research when its list was last looked at.</summary>
        static readonly Dictionary<int, int> Seen = new Dictionary<int, int>();
        static readonly Dictionary<int, int> Next = new Dictionary<int, int>(), Free = new Dictionary<int, int>();
        static int _errors;

        internal static void Reset()
        {
            Seen.Clear();
            Next.Clear();
            Free.Clear();
            Sorted = Used = 0;
        }

        static string F(float v) => v.ToString("0.#", CultureInfo.InvariantCulture);

        static void Fail(string what, Exception e)
        {
            if (_errors++ < 10) Ai.Say($"ai: {what}: {e}");
        }

        // ---- research ----

        /// <summary>ResearchSystem.StartResearch postfix (Census): what is researched, by whom and when.</summary>
        public static void Started(ResearchSystem __instance, BattleSlotId __0, int __1, ResearchOptionId __2)
        {
            try
            {
                int slot = (int)__0;
                Ai.Say($"ai research: slot {slot} {Packs.ForSlot(slot)?.Id ?? "stock"} tick {Battle.Instance.CurrentTick} {__instance.GetResearchOption(__0, __2)?.Identifier} in {SimRead.Id(__1)}");
            }
            catch (Exception e)
            {
                Fail("research log", e);
            }
        }

        /// <summary>Before the slot plans: every building of it whose list is new or has changed. (EntityResearch.AddOption is inlined in the game, a hook on it is never called.)</summary>
        static void Sort(int slot, Pack pack, List<string> order)
        {
            if (order == null || order.Count == 0) return;
            var sys = Battle.ResearchSystem;
            var at = new IL.List<int>();
            sys.GetResearchProviders((BattleSlotId)slot, at);
            for (int k = 0; k < at.Count; k++)
            {
                if (!sys._entityIdToResearchId.TryGetValue(at[k], out var rid)) continue;
                var r = sys._entityResearch[rid];
                var list = r?.ResearchOptions;
                if (list == null) continue;
                int n = list.Count;
                if (Seen.TryGetValue(at[k], out var was) && was == n) continue;
                Seen[at[k]] = n;
                // a list of (option, condition), two whole numbers each: moved as they are
                var items = Marshal.ReadIntPtr(list.Pointer, 0x10);
                var have = new List<(long raw, string id, int rank)>();
                for (int i = 0; i < n; i++)
                {
                    long raw = Marshal.ReadInt64(items, 0x20 + i * 8);
                    var id = Battle.ResearchSystem.GetResearchOption(r.BattleSlotId, (ResearchOptionId)(int)(raw & 0xffffffff))?.Identifier;
                    int rank = order.IndexOf(id);
                    have.Add((raw, id, rank < 0 ? 1000 : rank));
                }

                var want = have.OrderBy(x => x.rank).ToList();   // stable: the rest keeps the game's order
                if (want.SequenceEqual(have)) continue;
                for (int i = 0; i < n; i++) Marshal.WriteInt64(items, 0x20 + i * 8, want[i].raw);
                Sorted++;
                Ai.Say($"ai {pack.Id} slot {slot}: research of {SimRead.Name(r.EntityId)} in the plan's order: {string.Join(", ", want.Select(x => x.id))}");
            }
        }

        // ---- stratagems ----

        enum Kind { Area, Army, Squad, Strike }

        /// <summary>
        /// What each stratagem is for, by the donor's id. Area: on own squads that fight side by side. Army: while much of the army fights. Squad: on the
        /// strongest squad that fights. Strike: on enemies close together. Only the common ones that the game's computer player leaves alone: it uses one
        /// bombardment or drop by itself. The others come with a commander of the game's own factions, which no pack has, or place a building.
        /// </summary>
        static readonly Dictionary<string, (Kind kind, float radius)> Kinds = new Dictionary<string, (Kind, float)>(StringComparer.Ordinal)
        {
            ["strat_adm_buff_shroud"] = (Kind.Area, 20f), ["strat_ork_buff_bannerovercharge"] = (Kind.Army, 0f),
            ["strat_spm_buff_veterancy"] = (Kind.Squad, 0f), ["strat_ork_attack_bombsquig"] = (Kind.Strike, 22f)
        };

        internal static bool Known(string donor) => Kinds.ContainsKey(donor) || donor.Contains("_attack_");

        struct Squad
        {
            public int Id;
            public float X, Y;
        }

        static float Far(Squad a, Squad b) => (float)Math.Sqrt((a.X - b.X) * (a.X - b.X) + (a.Y - b.Y) * (a.Y - b.Y));

        static List<Squad> Squads(int slot)
        {
            var r = new List<Squad>();
            foreach (int e in SimRead.Units(slot))
                if (SimRead.Alive(e) && SimRead.At(e, out var x, out var y)) r.Add(new Squad { Id = e, X = x, Y = y });
            return r;
        }

        static float Health(int e) => Battle.CombatSystem.TryGetDamageModelId(e, out var dm) ? Battle.CombatSystem.GetCurrentHealth(dm) : 0f;

        /// <summary>The one of these with the most others around it, itself included (the first of equals).</summary>
        static (Squad at, int n) Middle(List<Squad> l, float radius)
        {
            var best = (at: default(Squad), n: 0);
            foreach (var a in l)
            {
                int n = l.Count(b => Far(a, b) <= radius);
                if (n > best.n) best = (a, n);
            }

            return best;
        }

        static bool Pay(Stratagem s, Dictionary<int, float> left, bool take)
        {
            var l = s.ResourceCosts;
            for (int i = 0; l != null && i < l.Count; i++)
            {
                int t = (int)l[i].TypeOfResource;
                if (!left.TryGetValue(t, out var have)) left[t] = have = Battle.ResourceSystem.GetResource(s.BattleSlotId, l[i].TypeOfResource);
                if (have < l[i].Amount) return false;
                if (take) left[t] = have - l[i].Amount;
            }

            return true;
        }

        static void Use(Stratagem s, Kind kind, int target, float x, float y, float dx, float dy, string why)
        {
            var list = new IL.List<StratagemTargetInfo>();
            list.Add(new StratagemTargetInfo(-1, target, new Vector2D(x, y), new Vector2D(dx, dy), -1));
            var action = new TriggerStratagemAction(s.BattleSlotId, s.Identifier, list, false, false);
            Battle.Instance._actions.Add(action.Cast<IAction>());
            Used++;
            int slot = (int)s.BattleSlotId;
            Ai.Say($"ai stratagem: slot {slot} {Packs.ForSlot(slot)?.Id} tick {Battle.Instance.CurrentTick} {s.Identifier} ({kind}) at {F(x)},{F(y)}{(target >= 0 ? " on " + SimRead.Name(target) : "")}: {why}");
        }

        /// <summary>SkirmishAIPlanner.Plan prefix, a pack's computer player: a few times a second, most of them nothing to do.</summary>
        internal static void Plan(Blackboard bb, int slot, Pack pack)
        {
            if (!On || pack.AiPlan == null) return;
            try
            {
                int late = AiPlan.Draw(pack, slot);
                if (late < 0) return;
                Sort(slot, pack, pack.AiPlan.Research(pack, late));
                if ((int)bb.Difficulty < 2) return;
                int tick = Battle.Instance.CurrentTick;
                if (Next.TryGetValue(slot, out var next) && tick < next) return;
                Next[slot] = tick + Every;
                if (Free.TryGetValue(slot, out var free) && tick < free) return;
                if (Stratagem(slot, pack.AiPlan.Stratagems(late))) Free[slot] = tick + Between;
            }
            catch (Exception e)
            {
                Fail("the late army's choices", e);
            }
        }

        static bool Stratagem(int slot, List<string> order)
        {
            if (order == null || order.Count == 0) return false;
            var sys = Battle.StratagemSystem;
            var ids = new IL.List<StratagemId>();
            sys.FillBattleSlotStratagemsInto((BattleSlotId)slot, ids);
            var have = new Dictionary<string, Stratagem>(StringComparer.Ordinal);
            for (int i = 0; i < ids.Count; i++)
            {
                var s = sys.GetStratagem(ids[i]);
                if (s?.Identifier != null) have[Packs.ToDonor.TryGetValue(s.Identifier, out var d) ? d : s.Identifier] = s;
            }

            List<Squad> own = null, foes = null, fighting = null;
            var left = new Dictionary<int, float>();
            foreach (var id in order)
            {
                if (!have.TryGetValue(id, out var s) || s.State != StratagemState.ReadyToExecute) continue;
                bool can = Pay(s, left, false);
                if (can && Kinds.TryGetValue(id, out var k) && sys.CanExecuteStratagem(s.StratagemId))
                {
                    if (own == null)
                    {
                        own = Squads(slot);
                        foes = new List<Squad>();
                        var enemies = new IL.List<BattleSlotId>();
                        Battle.BattleParticipantSystem.GetEnemiesBattleSlotIds((BattleSlotId)slot, enemies, false, true);
                        for (int o = 0; o < enemies.Count; o++)
                            if ((int)enemies[o] > 0) foes.AddRange(Squads((int)enemies[o]));   // 0 and below: neutral and the scenery
                        fighting = own.Where(a => foes.Exists(b => Far(a, b) <= Fight)).ToList();
                    }

                    if (Fits(s, k.kind, k.radius, own, foes, fighting)) return true;
                }

                // not now: what it costs is kept back from the ones further down
                Pay(s, left, true);
                if (!can) foreach (var t in left.Keys.ToList()) left[t] = 0f;
            }

            return false;
        }

        static bool Fits(Stratagem s, Kind kind, float radius, List<Squad> own, List<Squad> foes, List<Squad> fighting)
        {
            switch (kind)
            {
                case Kind.Army:
                    if (fighting.Count < 4 || fighting.Count * 2 < own.Count) return false;
                    Use(s, kind, -1, fighting[0].X, fighting[0].Y, 0f, 1f, $"{fighting.Count} of {own.Count} squads fight");
                    return true;
                case Kind.Area:
                {
                    var (at, n) = Middle(fighting, radius * 0.8f);
                    if (n < 3) return false;
                    Use(s, kind, -1, at.X, at.Y, 0f, 1f, $"{n} squads fight side by side");
                    return true;
                }

                case Kind.Squad:
                {
                    if (fighting.Count < 2) return false;
                    var at = fighting.OrderByDescending(a => Health(a.Id)).ThenBy(a => a.Id).First();
                    Use(s, kind, at.Id, at.X, at.Y, 0f, 1f, $"the toughest of {fighting.Count} squads that fight");
                    return true;
                }

                case Kind.Strike:
                {
                    var near = foes.Where(b => fighting.Exists(a => Far(a, b) <= Fight)).ToList();
                    var (at, n) = Middle(near, radius);
                    if (n < 3) return false;
                    var from = fighting.OrderBy(a => Far(a, at)).First();
                    float d = Math.Max(1f, Far(from, at));
                    Use(s, kind, -1, at.X, at.Y, (at.X - from.X) / d, (at.Y - from.Y) / d, $"{n} enemy squads close together");
                    return true;
                }
            }

            return false;
        }
    }
}
