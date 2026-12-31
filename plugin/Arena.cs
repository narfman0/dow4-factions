using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using HarmonyLib;
using KingArt.BattleLib.Factions;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] Arena=true): fights between squads of any two factions, many at once and one after another in a single
    /// battle, for balance numbers. No skirmish AI plays; every installed pack's units are made, whoever the slots play.
    /// Input: arena.tsv beside the plugin. Lines: "set key value", "spot x y", "fight id gap unit*n,unit*n unit*n,..."
    /// (tab-separated; the first army goes to slot A on the west side, the second to slot B on the east side).
    /// Output: debug/arena.jsonl (one line per fight) and debug/unitcards.json (numbers and prices of every unit).
    /// "set abilities 1": both sides use their abilities as a computer player's units do (the game's own automatic use, the switch a player
    /// has on an ability's button); without it nobody uses one by hand. "set hands 1": a pack's commander, primarch or avatar uses his own as a person
    /// would, whenever they are ready: on himself while he fights, on an enemy 10 to 45 m away. The game's automatic use casts a
    /// battle cry only with another friendly squad near and never charges without an order.
    /// The simulation's tables are only read and ordered about on its own thread, in front of a tick (see UnitFilm);
    /// spawning and removing are the game's commands and are given from the main thread.
    /// </summary>
    internal static class Arena
    {
        internal static bool On;

        sealed class Fight
        {
            public string Id;
            public float Gap;
            public List<string> A, B;
        }

        sealed class Squad
        {
            public int Id, Side;
            public string Unit;
            public float H0, H1, X, Y;
            public bool Gone;
            public List<string> Hands;   // what a hero uses by hand
        }

        enum Phase { Free, Spawning, Fighting, Clearing }

        sealed class Lane
        {
            public int N;
            public float X, Y;
            public Phase Phase;
            public Fight F;
            public int Since, Look, Order;
            public readonly List<Squad> Squads = new List<Squad>();
            public bool Asked;
        }

        static readonly List<Fight> Fights = new List<Fight>();
        static readonly List<Lane> Lanes = new List<Lane>();
        static readonly ConcurrentQueue<Action> Main = new ConcurrentQueue<Action>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly HashSet<int> Known = new HashSet<int>();
        static readonly Dictionary<string, int> Set = new Dictionary<string, int>
            { ["slotA"] = 1, ["slotB"] = 4, ["timeout"] = 150, ["warmup"] = 10, ["real"] = 0, ["abilities"] = 0, ["hands"] = 0 };
        static int _next, _tick, _done, _errors;
        static bool _loaded, _finished, _cards;
        static volatile bool _live;
        static StreamWriter _out, _trail;
        static Il2CppSystem.Collections.Generic.List<int> _ids;
        static System.Diagnostics.Stopwatch _clock;
        const int PerSecond = 16;

        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        internal static void Install(Harmony h)
        {
            if (!On) return;
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(Arena), nameof(BeforeTick)));
            Plugin.Note("arena: hooked Battle.ComputeTick");
        }

        static void Load()
        {
            _loaded = true;
            foreach (var line in File.ReadAllLines(Path.Combine(Plugin.Dir, "arena.tsv")))
            {
                var c = line.Split('\t');
                if (c[0] == "set") Set[c[1]] = int.Parse(c[2], Inv);
                else if (c[0] == "spot") Lanes.Add(new Lane { N = Lanes.Count, X = float.Parse(c[1], Inv), Y = float.Parse(c[2], Inv) });
                else if (c[0] == "fight") Fights.Add(new Fight { Id = c[1], Gap = float.Parse(c[2], Inv), A = Army(c[3]), B = Army(c[4]) });
            }

            _out = new StreamWriter(Path.Combine(Plugin.DebugDir, "arena.jsonl"), false) { AutoFlush = true };
            // what the arena did last, on disk before the game can die of it
            _trail = new StreamWriter(Path.Combine(Plugin.DebugDir, "arena_trail.txt"), false) { AutoFlush = true };
            Plugin.Note($"arena: {Fights.Count} fights on {Lanes.Count} spots, slots {Set["slotA"]} and {Set["slotB"]}");
        }

        static List<string> Army(string s)
        {
            var r = new List<string>();
            foreach (var part in s.Split(',', StringSplitOptions.RemoveEmptyEntries))
            {
                var p = part.Split('*');
                for (int i = p.Length > 1 ? int.Parse(p[1], Inv) : 1; i > 0; i--) r.Add(p[0].Trim());
            }

            return r;
        }

        /// <summary>Main thread, every frame of a battle.</summary>
        internal static void Tick()
        {
            if (!On) return;
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
            if (!Packs.AnySlots) Abilities.Tick(UnityEngine.Time.deltaTime);   // nobody plays a pack here, so nothing else writes the ability log
            if (!_loaded) Load();
            if (!_cards && _live)
            {
                _cards = true;
                try
                {
                    UnitCards.Write(Path.Combine(Plugin.DebugDir, "unitcards.json"));
                }
                catch (Exception e)
                {
                    Plugin.Note("arena: unit cards failed: " + e);
                }
            }

            while (Main.TryDequeue(out var a))
            {
                try
                {
                    a();
                }
                catch (Exception e)
                {
                    if (_errors++ < 40) Plugin.Note("arena: command refused: " + e.Message);
                }
            }

            if (_finished && _out != null)
            {
                _out.Dispose();
                _out = null;
                Plugin.Note($"arena: all {_done} fights done after {_tick / PerSecond} s of game time");
                // AutoPlay's command folder: ends the run
                try
                {
                    var dir = Path.Combine(BepInEx.Paths.BepInExRootPath, "autoplay", "cmd");
                    Directory.CreateDirectory(dir);
                    File.WriteAllText(Path.Combine(dir, "arena-done.txt"), "quit");
                }
                catch (Exception e)
                {
                    Plugin.Note("arena: could not ask AutoPlay to quit: " + e.Message);
                }
            }
        }

        /// <summary>Simulation thread only.</summary>
        static void Trail(string s) => _trail?.WriteLine(_tick + " " + s);

        /// <summary>Simulation thread, in front of every tick.</summary>
        public static void BeforeTick()
        {
            if (!_loaded || _finished) return;
            _tick++;
            if (_tick % 4 == 0) Trail("tick");
            _live = true;
            _clock ??= System.Diagnostics.Stopwatch.StartNew();
            // "real": no new fight after this many real seconds; the runner starts the rest in another launch
            if (Set["real"] > 0 && _next < Fights.Count && _clock.Elapsed.TotalSeconds > Set["real"])
            {
                Notes.Enqueue($"arena: time is up, {Fights.Count - _next} fights left for another launch");
                _next = Fights.Count;
            }

            if (_tick < Set["warmup"] * PerSecond) return;
            try
            {
                Adopt();
                bool busy = false;
                foreach (var l in Lanes)
                {
                    Step(l);
                    if (l.Phase != Phase.Free) busy = true;
                }

                if (!busy && _next >= Fights.Count) _finished = true;
            }
            catch (Exception e)
            {
                if (_errors++ < 40) Notes.Enqueue("arena: tick failed: " + e);
            }
        }

        /// <summary>Units that are new on the two slots belong to the lane they stand on.</summary>
        static void Adopt()
        {
            bool waiting = false;
            foreach (var l in Lanes) waiting |= l.Phase == Phase.Spawning;
            if (!waiting) return;
            _ids ??= new Il2CppSystem.Collections.Generic.List<int>();
            for (int side = 0; side < 2; side++)
            {
                _ids.Clear();
                KingArt.BattleLib.Battle.UnitSystem.GetBattleSlotUnitsEntityIds((BattleSlotId)Set[side == 0 ? "slotA" : "slotB"], _ids);
                for (int i = 0; i < _ids.Count; i++)
                {
                    int id = _ids[i];
                    if (Known.Contains(id)) continue;
                    if (!KingArt.BattleLib.Battle.SpatialSystem.TryGetPosition(id, out var at)) continue;
                    Lane lane = null;
                    foreach (var l in Lanes)
                        if (l.Phase == Phase.Spawning && Math.Abs(l.X - at.X) < 45f && Math.Abs(l.Y - at.Y) < 45f) lane = l;
                    if (lane == null) continue;
                    if (!Health(id, out float now, out float max) || max <= 0f) continue;
                    Known.Add(id);
                    lane.Squads.Add(new Squad { Id = id, Side = side, Unit = NameOf(id), H0 = max, H1 = now, X = at.X, Y = at.Y });
                }
            }
        }

        static string NameOf(int id)
        {
            return KingArt.BattleLib.Battle.UnitSystem.TryGetUnitInfo(id, out _, out string name) ? name : "?";
        }

        static bool Health(int id, out float now, out float max)
        {
            now = max = 0f;
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            if (!cs.TryGetDamageModelId(id, out var dm)) return false;
            now = cs.GetCurrentHealth(dm);
            max = cs.GetMaxHealth(dm);
            return true;
        }

        static void Step(Lane l)
        {
            int age = _tick - l.Since;
            switch (l.Phase)
            {
                case Phase.Free:
                    if (_next >= Fights.Count) return;
                    l.F = Fights[_next++];
                    l.Squads.Clear();
                    l.Since = _tick;
                    l.Phase = Phase.Spawning;
                    Trail("spawn " + l.N + " " + l.F.Id);
                    Spawn(l, l.F.A, 0);
                    Spawn(l, l.F.B, 1);
                    return;

                case Phase.Spawning:
                    // all there, or five seconds gone (a unit the game refused): fight with what stands
                    if (l.Squads.Count < l.F.A.Count + l.F.B.Count && age < 5 * PerSecond) return;
                    if (age < PerSecond) return;
                    l.Phase = Phase.Fighting;
                    l.Since = _tick;
                    l.Look = l.Order = 0;
                    return;

                case Phase.Fighting:
                    if (_tick >= l.Look)
                    {
                        l.Look = _tick + 4;
                        int a = 0, b = 0;
                        foreach (var s in l.Squads)
                        {
                            if (s.Gone) continue;
                            if (!KingArt.BattleLib.Battle.EntitySystem.ContainsEntity(s.Id) || !Health(s.Id, out float now, out _) || now <= 0f)
                            {
                                s.Gone = true;
                                s.H1 = 0f;
                                Trail("gone " + l.N + " " + s.Id + " " + s.Unit);
                                continue;
                            }

                            s.H1 = now;
                            if (KingArt.BattleLib.Battle.SpatialSystem.TryGetPosition(s.Id, out var at))
                            {
                                s.X = at.X;
                                s.Y = at.Y;
                            }

                            if (s.Side == 0) a++;
                            else b++;
                        }

                        if (a == 0 || b == 0 || age > Set["timeout"] * PerSecond)
                        {
                            Finish(l, a, b, age);
                            return;
                        }
                    }

                    if (Set["hands"] > 0 && _tick % 8 == 0) Hands(l);
                    if (_tick >= l.Order)
                    {
                        l.Order = _tick + 3 * PerSecond;
                        Orders(l, age < 4);
                    }

                    return;

                case Phase.Clearing:
                    if (age >= 3 * PerSecond) l.Phase = Phase.Free;
                    return;
            }
        }

        static void Hands(Lane l)
        {
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            foreach (var s in l.Squads)
            {
                if (s.Gone) continue;
                if (s.Hands == null)
                {
                    s.Hands = new List<string>();
                    foreach (var p in Packs.All)
                    {
                        if (!p.Heroes.Exists(h => h.Id == s.Unit) && !p.Native.Extra.Exists(x => x.Id == s.Unit && x.Limited)) continue;
                        foreach (var v in p.ToTwin.Values)
                            if (v.StartsWith("abi_", StringComparison.Ordinal) && !v.Contains("_general_") && SimRead.Ability(s.Id, v, out _, out _, out _)) s.Hands.Add(v);
                        foreach (var a in p.Abilities)
                            if (a.Own && SimRead.Ability(s.Id, a.Id, out _, out _, out _) && !s.Hands.Contains(a.Id)) s.Hands.Add(a.Id);
                        Notes.Enqueue($"arena: by hand: {s.Unit}: {string.Join(", ", s.Hands)}");
                    }
                }

                foreach (var id in s.Hands)
                {
                    if (!SimRead.Ability(s.Id, id, out var type, out var aid, out var state)) continue;
                    if (state.Execution != KingArt.BattleLib.Abilities.AbilityExecution.Active || !state.Enabled || state.State != KingArt.BattleLib.Abilities.AbilityState.ReadyToExecute) continue;
                    Squad best = null;
                    float bd = 1e9f;
                    foreach (var e in l.Squads)
                    {
                        if (e.Gone || e.Side == s.Side) continue;
                        float d = (e.X - s.X) * (e.X - s.X) + (e.Y - s.Y) * (e.Y - s.Y);
                        if (d < bd) { bd = d; best = e; }
                    }

                    if (best == null) break;
                    float far = (float)Math.Sqrt(bd);
                    var kind = state.TargetType.ToString();
                    bool self = kind == "Self" || kind == "OwnBattleSlot";
                    if (self ? !cs.IsInCombat(s.Id, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers) : far < 10f || far > 45f) continue;
                    var to = self ? new Vectrics.Vector2D(s.X, s.Y) : new Vectrics.Vector2D(best.X, best.Y);
                    var face = far < 0.1f ? new Vectrics.Vector2D(1f, 0f) : new Vectrics.Vector2D((best.X - s.X) / far, (best.Y - s.Y) / far);
                    if (KingArt.BattleLib.Battle.BehaviourSystem.OrderUseAbility(s.Id, type, aid, self ? s.Id : kind == "Free" ? -1 : best.Id, to, face, (KingArt.BattleLib.Navigation.PathGroupId)(-1), false)) break;
                }
            }
        }

        /// <summary>Attack-move on the nearest enemy squad: at the start for all, later for those not fighting.</summary>
        static void Orders(Lane l, bool all)
        {
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            // not when it is spawned: abilities that come with an upgrade are there a moment later
            if (all && Set["abilities"] > 0)
                foreach (var s in l.Squads)
                    KingArt.BattleLib.Battle.AbilitySystem.ToggleAutoExecute(true, s.Id, KingArt.BattleLib.Abilities.AbilityTag.None, false);
            foreach (var s in l.Squads)
            {
                if (s.Gone) continue;
                if (!all && cs.IsInCombat(s.Id, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers)) continue;
                Squad best = null;
                float bd = 1e9f;
                foreach (var e in l.Squads)
                {
                    if (e.Gone || e.Side == s.Side) continue;
                    float d = (e.X - s.X) * (e.X - s.X) + (e.Y - s.Y) * (e.Y - s.Y);
                    if (d < bd) { bd = d; best = e; }
                }

                if (best != null) Trail("order " + l.N + " " + s.Id + " " + s.Unit + " -> " + best.Id);
                if (best != null) KingArt.BattleLib.Battle.BehaviourSystem.OrderAttackMoveTo(s.Id, new Vectrics.Vector2D(best.X, best.Y));
            }
        }

        static void Spawn(Lane l, List<string> army, int side)
        {
            float x = l.X + (side == 0 ? -0.5f : 0.5f) * l.F.Gap;
            for (int i = 0; i < army.Count; i++)
            {
                var unit = army[i];
                // ranks of four, eight metres apart, the later ranks behind
                int row = i / 4, inRow = Math.Min(4, army.Count - row * 4);
                var at = new Vectrics.Vector2D(x + (side == 0 ? -8f : 8f) * row, l.Y + (i % 4 - (inRow - 1) * 0.5f) * 8f);
                float dir = side == 0 ? 0f : (float)Math.PI;
                var slot = (BattleSlotId)Set[side == 0 ? "slotA" : "slotB"];
                Main.Enqueue(() => Lobby.CurrentGame.SpawnUnit(unit, slot, 0, at, dir, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f));
            }
        }

        static void Finish(Lane l, int a, int b, int age)
        {
            var sb = new StringBuilder();
            sb.Append("{\"id\":\"").Append(l.F.Id).Append("\",\"lane\":").Append(l.N).Append(",\"gap\":").Append(l.F.Gap.ToString("0.#", Inv))
              .Append(",\"s\":").Append((age / (float)PerSecond).ToString("0.0", Inv))
              .Append(",\"end\":\"").Append(a == 0 && b == 0 ? "both" : a == 0 ? "B" : b == 0 ? "A" : "time")
              .Append("\",\"want\":[").Append(l.F.A.Count).Append(',').Append(l.F.B.Count).Append(']');
            for (int side = 0; side < 2; side++)
            {
                sb.Append(side == 0 ? ",\"a\":[" : ",\"b\":[");
                bool first = true;
                foreach (var s in l.Squads)
                {
                    if (s.Side != side) continue;
                    if (!first) sb.Append(',');
                    first = false;
                    sb.Append("[\"").Append(s.Unit).Append("\",").Append(s.H0.ToString("0.#", Inv)).Append(',').Append(s.H1.ToString("0.#", Inv)).Append(']');
                }

                sb.Append(']');
            }

            sb.Append('}');
            var line = sb.ToString();
            var left = new List<int>();
            foreach (var s in l.Squads)
                if (!s.Gone) left.Add(s.Id);
            Main.Enqueue(() =>
            {
                _out?.WriteLine(line);
                foreach (var id in left) Lobby.CurrentGame.RemoveUnit(id);
            });
            _done++;
            if (_done % 50 == 0) Notes.Enqueue($"arena: {_done} of {Fights.Count} fights, {_tick / PerSecond} s of game time");
            Trail("finish " + l.N + " " + l.F.Id);
            l.Phase = Phase.Clearing;
            l.Since = _tick;
        }
    }
}
