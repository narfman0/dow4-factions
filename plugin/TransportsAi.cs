using System;
using System.Collections.Generic;
using KingArt.BattleLib;
using KingArt.BattleLib.AI;
using KingArt.BattleLib.AI.Skirmish;
using KingArt.BattleLib.Config.OperatorConfigs;
using KingArt.BattleLib.Entities.Control;
using KingArt.BattleLib.Factions;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// A computer player's transports, from Medium up (docs/transports-plan.md, step 5). The owner's rules: it loads fresh squads at the base, drives to the
    /// front, lets them out about 40 m before the enemy and then fights on as a tank; below 40 % health it lets them out at once; it never loads
    /// commanders or squads that are already fighting. Fresh = with nearly all its health, in no fight, beside the carrier at the base: a new squad, or one
    /// that has come back and was made up again.
    ///
    /// A trip has two parts. Loading: the carrier stands at the base, one or two squads that have just been made walk to it. Driving: to the
    /// enemy nearest to the army in the field, until one is near, it is badly hit, it does not get on or it has taken too long. Then everybody gets
    /// out, and carrier and squads are ordinary units of the computer player again.
    ///
    /// While a trip lasts, the game's own plan does not get its units: they are taken out of the list it is made from (SkirmishAIPlanner.
    /// FindAvailableUnits), as the game itself does with units that cannot take orders. What a trip is, is read off the simulation alone, and who sits
    /// inside is in the reserve's records: a loaded game finds a full carrier and drives on with it.
    /// </summary>
    internal static partial class Transports
    {
        const AIDifficulty FromLevel = AIDifficulty.Medium;
        const float Before = 40f;            // metres to the nearest enemy at which everybody gets out
        const float Low = 0.4f;              // share of the carrier's health below which they get out at once
        const float Whole = 0.9f, Sound = 0.7f;   // health a squad and a carrier need for a trip
        const float Home = 60f;              // metres from a headquarters or production building: at the base
        const float Near = 70f;              // metres a squad may be away from its carrier at the base
        const float Worth = 100f;            // a front nearer than this is no trip
        const int Second = 16;
        const int Wait = 45 * Second;        // a new carrier waits so long for a squad, a third longer when one is being made
        const int Board = 25 * Second;       // time a squad has to get in
        const int Partner = 12 * Second;     // a carrier with room left waits so long for one more
        const int Longest = 150 * Second;    // the whole drive
        const int Stuck = 6 * Second;        // without getting on
        const int Rest = 30 * Second;        // between two trips of one carrier

        sealed class Trip
        {
            public int Slot, Hull, Begun, Left, Moved, Aim = -1, Aimed = -1000;
            public bool Drives, Leaving;
            /// <summary>Squad -> the tick from which it is on its way to the carrier.</summary>
            public readonly SortedDictionary<int, int> Coming = new SortedDictionary<int, int>();
            public Vector2D From, Goal;
        }

        static readonly SortedDictionary<int, Trip> Trips = new SortedDictionary<int, Trip>();
        /// <summary>Unit -> the tick it was first seen in.</summary>
        static readonly Dictionary<int, int> Born = new Dictionary<int, int>();
        static readonly Dictionary<int, int> Resting = new Dictionary<int, int>();
        static readonly HashSet<int> Counted = new HashSet<int>();
        /// <summary>The computer players that plan, by slot: the game's own record of each.</summary>
        static readonly Dictionary<int, Blackboard> Minds = new Dictionary<int, Blackboard>();
        static readonly Dictionary<int, SkirmishAIPlanner> Plans = new Dictionary<int, SkirmishAIPlanner>();
        static volatile HashSet<int> _claimed = new HashSet<int>();
        static int _trips, _carried, _letOut;

        /// <summary>[Test] AiTransports: false = computer players use transports as tanks only.</summary>
        internal static bool AiOn = true;

        static void ResetAi()
        {
            Trips.Clear();
            Born.Clear();
            Resting.Clear();
            Counted.Clear();
            Outside.Clear();
            Minds.Clear();
            Plans.Clear();
            _claimed = new HashSet<int>();
            _trips = _carried = _letOut = 0;
        }

        /// <summary>SkirmishAIPlanner.FindAvailableUnits postfix: units on a trip are not there for the plan. Also tells which slots a computer player plans for.</summary>
        public static void NotForThePlan(SkirmishAIPlanner __instance)
        {
            try
            {
                var bb = __instance?.Blackboard;
                if (bb == null) return;
                Minds[(int)bb.BattleSlotId] = bb;
                Plans[(int)bb.BattleSlotId] = __instance;
                var claimed = _claimed;
                var l = __instance._unitEntityIds;
                if (claimed.Count == 0 || l == null) return;
                for (int i = l.Count - 1; i >= 0; i--)
                    if (claimed.Contains(l[i])) l.RemoveAt(i);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>Does a computer player use the transports of this slot?</summary>
        static bool Drives(int slot) => AiOn && !People.Contains(slot) && Minds.TryGetValue(slot, out var bb) && bb.Difficulty >= FromLevel;

        /// <summary>An altar leaves these alone (Altars.Feed).</summary>
        internal static bool OnTrip(int unit) => _claimed.Contains(unit);

        static bool Sends(int squad, int to) => Trips.TryGetValue(to, out var t) && t.Coming.ContainsKey(squad);

        static void Send(int squad, Way way)
        {
            way.Since = Battle.Instance.CurrentTick;
            Battle.BehaviourSystem.OrderMoveTo(squad, way.To, (KingArt.BattleLib.Navigation.PathGroupId)(-1));
        }

        /// <summary>Who is new. Whoever is there at the first look (a loaded game) is not.</summary>
        static void Births(int slot, List<int> units)
        {
            bool first = Counted.Add(slot);
            int now = Battle.Instance.CurrentTick;
            foreach (int e in units) Born.TryAdd(e, first && now > Second ? -100000 : now);
        }

        static void Claim()
        {
            if (Trips.Count == 0 && _claimed.Count == 0) return;
            var all = new HashSet<int>();
            foreach (var t in Trips.Values)
            {
                all.Add(t.Hull);
                all.UnionWith(t.Coming.Keys);
            }

            _claimed = all;
        }

        static float Part(int e) => Battle.CombatSystem.TryGetDamageModelId(e, out var dm) ? Battle.CombatSystem.GetCurrentHealth(dm) / Math.Max(1f, Battle.CombatSystem.GetMaxHealth(dm)) : 0f;

        static bool Fights(int e) => Battle.CombatSystem.IsInCombat(e, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers);

        // ---- what the slot sees around it, made once per look ----

        sealed class Field
        {
            public readonly List<(float x, float y)> Homes = new List<(float, float)>();
            public readonly List<(int id, float x, float y, float r)> Foes = new List<(int, float, float, float)>();
        }

        static Field Around(int slot)
        {
            var f = new Field();
            foreach (int s in SimRead.Structures(slot))
            {
                var id = SimRead.Id(s);
                if ((id.Contains("_hq") || id.Contains("_production")) && SimRead.At(s, out var x, out var y)) f.Homes.Add((x, y));
            }

            var enemies = new Il2CppSystem.Collections.Generic.List<BattleSlotId>();
            Battle.BattleParticipantSystem.GetEnemiesBattleSlotIds((BattleSlotId)slot, enemies, false, true);
            for (int i = 0; i < enemies.Count; i++)
            {
                if ((int)enemies[i] <= 0) continue;   // neutral and the scenery
                foreach (var l in new[] { SimRead.Units((int)enemies[i]), SimRead.Structures((int)enemies[i]) })
                    foreach (int e in l)
                        if (!Battle.ReserveSystem.IsUnitInReserve(e) && Battle.SpatialSystem.TryGetPositionAndRadius(e, out var p, out float r)) f.Foes.Add((e, p.X, p.Y, r));
            }

            return f;
        }

        static bool AtHome(Field f, float x, float y)
        {
            foreach (var h in f.Homes)
                if ((h.x - x) * (h.x - x) + (h.y - y) * (h.y - y) <= Home * Home) return true;
            return false;
        }

        /// <summary>The enemy nearest to a place, and the metres to its outline.</summary>
        static (int id, float far) NearestFoe(Field f, float x, float y, float r)
        {
            int id = -1;
            float far = 1e9f;
            foreach (var e in f.Foes)
            {
                float d = (float)Math.Sqrt((e.x - x) * (e.x - x) + (e.y - y) * (e.y - y)) - e.r - r;
                if (d < far) { far = d; id = e.id; }
            }

            return (id, far);
        }

        /// <summary>The front: the enemy nearest to one of the slot's squads in the field; with nobody out there the one nearest to the carrier.</summary>
        static int Front(Trip t, Field f, List<int> units)
        {
            int best = -1;
            float near = 1e9f;
            foreach (int e in units)
            {
                if (e == t.Hull || _claimed.Contains(e) || Trips.ContainsKey(e) || !SimRead.At(e, out var x, out var y) || AtHome(f, x, y)) continue;
                var (id, far) = NearestFoe(f, x, y, 0f);
                if (far < near) { near = far; best = id; }
            }

            return best >= 0 || !SimRead.At(t.Hull, out var hx, out var hy) ? best : NearestFoe(f, hx, hy, 0f).id;
        }

        // ---- the trips ----

        static void Carry(int slot, Pack side, List<int> units)
        {
            if (!Drives(slot)) return;
            int now = Battle.Instance.CurrentTick;
            foreach (var t in new List<Trip>(Trips.Values))
                if (t.Slot == slot && (!units.Contains(t.Hull) || !Lives(t.Hull) || KindOf(slot, t.Hull).Room == 0)) Over(t, "the carrier is no more");

            Field f = null;
            foreach (int h in units)
            {
                if (KindOf(slot, h).Room == 0 || !Lives(h) || !HasButton(side, h)) continue;
                int inside = Aboard.TryGetValue(h, out var load) ? load.Squads.Count : 0;
                if (!Trips.TryGetValue(h, out var t))
                {
                    if (inside == 0 && (now % Second != 0 || (Resting.TryGetValue(h, out int until) && now < until) || !Fit(h))) continue;
                    f ??= Around(slot);
                    t = inside > 0 ? new Trip { Slot = slot, Hull = h, Begun = now, Left = now, Moved = now, Drives = true } : Begin(slot, h, f, units, now);
                    if (t == null) continue;
                    Trips[h] = t;
                    if (inside > 0) Note($"computer, slot {slot}: {SimRead.Name(h)} has {inside} squads inside and no trip (a loaded game): it drives on");
                }

                f ??= Around(slot);
                Step(t, f, units, inside, now);
            }
        }

        /// <summary>Sound, in no fight, under no order it has to end first. Asked before anything is looked up around it.</summary>
        static bool Fit(int h) => Part(h) >= Sound && !Fights(h) && !Battle.BehaviourSystem.IsActiveOrderRetreat(h, out _) && Battle.BehaviourSystem.CanGetNewOrder(h);

        /// <summary>A carrier at the base with a squad near it that may ride, or a new one that waits for a squad.</summary>
        static Trip Begin(int slot, int h, Field f, List<int> units, int now)
        {
            if (!SimRead.At(h, out var x, out var y) || !AtHome(f, x, y)) return null;
            var (foe, far) = NearestFoe(f, x, y, 0f);
            if (foe < 0 || far < Worth) return null;
            bool any = units.Exists(e => MayRide(slot, e, h));
            if (!any && !Waits(slot, h, now)) return null;
            Note($"computer, slot {slot} ({Minds[slot].Difficulty}): {SimRead.Name(h)} at {x:0},{y:0} {(any ? "takes squads in" : "is new and waits for a squad")}, room for {KindOf(slot, h).Room}, nearest enemy {far:0} m away");
            return new Trip { Slot = slot, Hull = h, Begun = now, Left = now, Moved = now };
        }

        /// <summary>A computer player buys a squad a minute and sends it off at once: a carrier that did not wait for the next one would hardly ever have a passenger.</summary>
        static bool Waits(int slot, int h, int now) => now - Born[h] < Wait || (now - Born[h] < Wait * 4 / 3 && Making(slot));

        /// <summary>Somebody who could ride is in production.</summary>
        static bool Making(int slot)
        {
            var ps = Battle.ProductionSystem;
            var ids = ps._productionProgress._activeList;
            for (int i = 0; i < ids.Count; i++)
            {
                if (!ps.TryGetActiveProductionProgressModel(ids[i], out var m) || m == null || (int)m.BattleSlotId != slot) continue;
                var s = SpecOf(slot, m.UnitIdentifier);
                if (m.UnitIdentifier != null && (s?.Room ?? 0) == 0 && s?.Boards != false && !m.IsLimitedUnit && !Outside.Contains(m.UnitIdentifier)) return true;
            }

            return false;
        }

        /// <summary>Unit ids seen in this game that no computer player puts into a transport: tanks, walkers, commanders.</summary>
        static readonly HashSet<string> Outside = new HashSet<string>(StringComparer.Ordinal);

        static bool MayRide(int slot, int e, int hull) => Against(slot, e, hull) == null;

        /// <summary>Why a squad does not ride in this carrier; null = it may.</summary>
        static string Against(int slot, int e, int hull)
        {
            var k = KindOf(slot, e);
            if (!k.Boards || k.Leads)
            {
                if (k.Id != null) Outside.Add(k.Id);
                return k.Boards ? "a commander or a man alone" : "never carried";
            }

            if (!Lives(e) || Battle.ReserveSystem.IsUnitInReserve(e)) return "not in the field";
            if (_claimed.Contains(e) || Altars.Calls(e)) return "on its way elsewhere";
            if (Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _) || Battle.UnitSystem.IsAnotherUnitAttached(e, out _, out _)) return "a commander is with it";
            if (Fights(e)) return "fights";
            if (Part(e) < Whole) return $"health {Part(e) * 100:0} %";
            if (Battle.BehaviourSystem.IsActiveOrderRetreat(e, out _)) return "retreats";
            if (!Battle.BehaviourSystem.CanGetNewOrder(e)) return "takes no orders";
            if (Builds(slot, e)) return "builds";
            if (Battle.OrderSystem.HasActiveOrder(e, out var o) && Battle.OrderSystem.GetType(o) == GivenOrderType.Conquer) return "takes a point";
            float gap = Reach(e, hull);
            return gap <= Near ? null : $"{gap:0} m away";
        }

        /// <summary>A builder by trade (the donors have two: Gretchin, Datasmith; the packs' twins end in the same words), or a squad that is building now. Every Ork on foot can build: Blackboard.IsBuilderUnit says yes to all of them.</summary>
        static bool Builds(int slot, int e)
        {
            if (!Minds[slot].IsBuilderUnit(e)) return false;
            if (Battle.OrderSystem.HasActiveOrder(e, out var o) && Battle.OrderSystem.GetType(o) == GivenOrderType.Construct) return true;
            var id = Tail(SimRead.Id(e));
            if (id.StartsWith("gretchin", StringComparison.Ordinal) || id.StartsWith("datasmith", StringComparison.Ordinal)) return true;   // Blackboard.TryGetBuilderUnitIdentifier has no answer in the later phases
            var pool = Plans[slot]._buildTaskForces;
            var l = pool._activeList;
            for (int i = 0; i < l.Count; i++)
            {
                var b = pool[l[i]];
                if (b?.Units != null && b.HasBuildTarget && b.Units.Contains(e)) return true;
            }

            return false;
        }

        /// <summary>"unit_ork_gretchin_blasta_default" -> "gretchin_blasta_default": the same for the donor's unit and the pack's.</summary>
        static string Tail(string id)
        {
            int a = id.IndexOf('_');
            return a < 0 ? id : id.Substring(id.IndexOf('_', a + 1) + 1);
        }

        /// <summary>For the log: the squads of the slot that are about, and what speaks against each.</summary>
        static string Refused(Trip t, List<int> units)
        {
            var l = new List<string>();
            foreach (int e in units)
            {
                if (e == t.Hull || !KindOf(t.Slot, e).Boards || !Lives(e) || Battle.ReserveSystem.IsUnitInReserve(e) || Reach(e, t.Hull) > 2f * Near) continue;
                l.Add($"{SimRead.Name(e)} {Against(t.Slot, e, t.Hull) ?? "may"}");
                if (l.Count == 6) break;
            }

            return l.Count == 0 ? "no squads about" : string.Join(", ", l);
        }

        static void Step(Trip t, Field f, List<int> units, int inside, int now)
        {
            if (!Battle.SpatialSystem.TryGetPositionAndRadius(t.Hull, out var at, out float r)) return;
            var (foe, far) = NearestFoe(f, at.X, at.Y, r);
            float part = Part(t.Hull);
            string At() => $"at {at.X:0},{at.Y:0}, {far:0.0} m before {(foe < 0 ? "nobody" : SimRead.Name(foe))}, health {part * 100:0} %";

            if (t.Leaving)
            {
                if (inside == 0) Over(t, "fights on as a tank");
                else Asked.Add(t.Hull);   // somebody was still climbing in
                return;
            }

            string why = part < Low ? "badly hit" : far <= Before ? "the enemy is near" : null;
            if (!t.Drives && why == null && Fights(t.Hull)) why = "it is attacked";
            if (t.Drives && why == null)
            {
                float dx = at.X - t.From.X, dy = at.Y - t.From.Y;
                if (dx * dx + dy * dy > 9f)
                {
                    t.From = at;
                    t.Moved = now;
                }

                if (now - t.Moved > Stuck) why = "it does not get on";
                else if (now - t.Left > Longest) why = "the drive takes too long";
            }

            if (why != null)
            {
                foreach (int e in t.Coming.Keys) Wants.Remove(e);
                t.Coming.Clear();
                if (inside == 0)
                {
                    Over(t, why + ", nobody inside");
                    return;
                }

                _letOut += inside;
                Note($"computer, slot {t.Slot}: {SimRead.Name(t.Hull)} lets {inside} out: {why}; {At()}, {(now - t.Left) / 16f:0} s on the way");
                Battle.BehaviourSystem.OrderHalt(t.Hull);
                t.Leaving = true;
                Asked.Add(t.Hull);
                return;
            }

            if (!t.Drives) Loading(t, f, units, inside, now, at, far);
            else if (inside == 0) Over(t, "nobody inside any more");
            else Driving(t, f, units, now);
        }

        static void Loading(Trip t, Field f, List<int> units, int inside, int now, Vector2D at, float far)
        {
            foreach (var kv in new List<KeyValuePair<int, int>>(t.Coming))
            {
                int e = kv.Key;
                bool boarded = SimRead.Alive(e) && Battle.ReserveSystem.IsUnitInReserve(e);
                if (boarded) _carried++;
                else if (Lives(e) && now - kv.Value <= Board && !Fights(e) && !Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _) && !Battle.UnitSystem.IsAnotherUnitAttached(e, out _, out _)) continue;
                t.Coming.Remove(e);
                Wants.Remove(e);
                t.Left = now;
                if (!boarded) Note($"computer, slot {t.Slot}: #{e} does not get into {SimRead.Name(t.Hull)}{(Lives(e) ? $": {Reach(e, t.Hull):0.0} m away{(Fights(e) ? ", fights" : "")}" : ": dead")}");
            }

            int room = KindOf(t.Slot, t.Hull).Room;
            while (inside + t.Coming.Count < room)
            {
                int best = -1;
                float near = 1e9f;
                foreach (int e in units)
                {
                    if (t.Coming.ContainsKey(e) || Taken(e) || !MayRide(t.Slot, e, t.Hull)) continue;
                    float d = Reach(e, t.Hull);
                    if (d < near) { near = d; best = e; }
                }

                if (best < 0) break;
                t.Coming[best] = now;
                Send(best, Start(best, t.Hull));
            }

            // while it only waits it makes way for others, as any idle unit; the order the plan gave it before the trip ends here
            if ((t.Coming.Count > 0 || now - t.Begun <= Every) && Battle.BehaviourSystem.TryGetActiveOrder(t.Hull, out var order) && (order == UnitOrderType.Move || order == UnitOrderType.AttackMove)) Battle.BehaviourSystem.OrderHalt(t.Hull);
            if (t.Coming.Count > 0) return;
            if (inside == 0)
            {
                if (!Waits(t.Slot, t.Hull, now)) Over(t, "no squad for it (" + Refused(t, units) + ")");
                return;
            }

            if (inside < room && now - t.Left < Partner && Making(t.Slot)) return;
            _trips++;
            t.Drives = true;
            t.Left = t.Moved = now;
            t.From = at;
            Note($"computer, slot {t.Slot}: {SimRead.Name(t.Hull)} leaves with {inside} of {room} squads, nearest enemy {far:0} m away");
        }

        static bool Taken(int squad)
        {
            foreach (var t in Trips.Values)
                if (t.Coming.ContainsKey(squad)) return true;
            return false;
        }

        static void Driving(Trip t, Field f, List<int> units, int now)
        {
            bool moves = Battle.BehaviourSystem.TryGetActiveOrder(t.Hull, out var order) && order == UnitOrderType.Move;
            if (moves && now - t.Aimed < 2 * Second) return;
            int aim = Front(t, f, units);
            if (aim < 0 || !Battle.SpatialSystem.TryGetPosition(aim, out var goal)) return;   // no enemy left: it stands still and lets them out
            float dx = goal.X - t.Goal.X, dy = goal.Y - t.Goal.Y;
            t.Aimed = now;
            if (moves && aim == t.Aim && dx * dx + dy * dy < 100f) return;
            if (aim != t.Aim) Note($"computer, slot {t.Slot}: {SimRead.Name(t.Hull)} drives to the front, to {SimRead.Name(aim)} at {goal.X:0},{goal.Y:0}");
            t.Aim = aim;
            t.Goal = goal;
            float hx = goal.X - t.From.X, hy = goal.Y - t.From.Y, len = Math.Max(1f, (float)Math.Sqrt(hx * hx + hy * hy));
            Battle.BehaviourSystem.OrderMoveTo(t.Hull, goal, new Vector2D(hx / len, hy / len));
        }

        static void Over(Trip t, string why)
        {
            foreach (int e in t.Coming.Keys) Wants.Remove(e);
            Trips.Remove(t.Hull);
            Resting[t.Hull] = Battle.Instance.CurrentTick + Rest;
            Note($"computer, slot {t.Slot}: trip of {SimRead.Name(t.Hull)} is over: {why}; so far {_trips} trips, {_carried} squads got in, {_letOut} let out, inside now {Inside()}");
        }

        static int Inside()
        {
            int n = 0;
            foreach (var kv in Aboard)
                if (!People.Contains(kv.Value.Slot)) n += kv.Value.Squads.Count;
            return n;
        }
    }
}
