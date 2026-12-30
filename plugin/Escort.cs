using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using Assets.Code.Gameplay;
using Assets.Code.Gameplay.Puppet;
using Assets.Code.Gameplay.RunAndGun;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Combat;
using KingArt.BattleLib.Util;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// units.json "spacing": room for a commander who is a vehicle with models beside him (the Skitarii Marshal, the only such unit) and
    /// is drawn bigger than a man. The game packs the models of a squad at rest around its middle without a look at the vehicle:
    ///
    ///   when the squad appears      a ring of 1.2 m around him: that ring is widened (SpawnUtil)
    ///   when the squad closes up    ConsolidateGroup gives every model a place by the other models alone, so in a squad he has joined
    ///                               one of them could end up inside him: a place too near him is moved to the nearest free one, and a
    ///                               squad that already stands still with a model inside him closes up once more
    ///
    /// Walking stays the donor's. So does the squad's own spacing (BodyToSpacing): a larger one was tried and trails the escort 5 to 7 m
    /// behind him, slows him down and keeps him out of narrow corners (docs/requests.md).
    /// </summary>
    internal static class Escort
    {
        /// <summary>[Test] StockEscort: only the ring is widened, as in the first version of 2026-12-30.</summary>
        internal static bool Off;

        /// <summary>Escort model id -> how many times wider its ring is. Filled while the units are copied, read by the simulation.</summary>
        static readonly Dictionary<string, float> Ring = new Dictionary<string, float>(StringComparer.Ordinal);
        /// <summary>Commander's unit id -> metres from his middle that belong to him when the squad stands.</summary>
        static readonly Dictionary<string, float> Room = new Dictionary<string, float>(StringComparer.Ordinal);

        const float PerTimes = 0.95f;    // metres of room per "spacing": 2.2 gives 2.1 m
        const float Inside = 0.8f;       // nearer than this share of it: the squad closes up again
        static int _errors, _moved;
        /// <summary>What the simulation thread has to say, written down by the main one.</summary>
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();

        internal static void Tell()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
        }

        internal static void Add(string unit, string model, float times, List<string> log)
        {
            Ring[model] = times;
            Room[unit] = PerTimes * times;
            log.Add($"{model} appears x{times:0.##} farther from him, at rest nobody within {PerTimes * times:0.0} m");
        }

        internal static void Install(Harmony h)
        {
            Hook(h, typeof(SpawnUtil), "GetAverageModelSpawnParameters", null, nameof(Widen), "escorts appear inside their commander");
            if (!Off) Hook(h, typeof(RunAndGunSystem), "ConsolidateGroup", nameof(Before), nameof(After), "a model can rest inside its commander");
        }

        static void Hook(Harmony h, Type type, string method, string before, string after, string without)
        {
            try
            {
                h.Patch(AccessTools.Method(type, method), before == null ? null : new HarmonyMethod(typeof(Escort), before), new HarmonyMethod(typeof(Escort), after));
                Plugin.Note($"hooked {type.Name}.{method} (escorts)");
            }
            catch (Exception e)
            {
                Plugin.Note($"escort: could not hook {type.Name}.{method}, {without}: {e.Message}");
            }
        }

        /// <summary>Simulation: the average spacing of the models about to appear.</summary>
        public static void Widen(Il2CppSystem.Collections.Generic.List<string> __0, ref float __2)
        {
            if (Ring.Count > 0 && __0 != null && __0.Count > 0 && Ring.TryGetValue(__0[0], out float times)) __2 *= times;
        }

        // ------------------------------------------------------------------------------------------ at rest
        // Simulation thread, once a tick for every squad. Only numbers of the battle go in and only + - * / and square roots are used,
        // so every client of an online match gets the same places.

        static readonly Il2CppSystem.Collections.Generic.List<int> Vehicles = new Il2CppSystem.Collections.Generic.List<int>();
        static readonly List<(PuppetState state, Vector2D at, Vector2D goal, State doing)> Men = new List<(PuppetState, Vector2D, Vector2D, State)>();

        /// <summary>The squad's models and where the commander stands, if one with "spacing" leads it or has joined it. By his own ability the squad
        /// joins him (it is his squad then); put into it by a script he joins the squad.</summary>
        static bool Read(RunAndGunSystem system, PuppetGroup squad, out Vector2D him, out float room)
        {
            him = default;
            room = 0f;
            if (Room.Count == 0 || squad == null) return false;
            var units = Battle.UnitSystem;
            int commander = squad.EntityId;
            if (!units.TryGetUnitInfo(commander, out _, out string id) || !Room.TryGetValue(id, out room))
                if (!units.IsAnotherUnitAttached(squad.EntityId, out commander, out _) || !units.TryGetUnitInfo(commander, out _, out id) || !Room.TryGetValue(id, out room))
                    return false;
            Vehicles.Clear();
            units.GetAliveVehicleEntityIds(commander, Vehicles, UnitAttachmentTargeting.MainOnly);
            if (Vehicles.Count == 0 || !Battle.SpatialSystem.TryGetPosition(Vehicles[0], out him)) return false;

            Look(system, squad);
            return true;
        }

        static void Look(RunAndGunSystem system, PuppetGroup squad)
        {
            Men.Clear();
            for (int i = 0; i < squad.Count; i++)
            {
                var state = system._states[squad[i]];
                if (state == null) continue;
                var shared = state.SharedState;
                Men.Add((state, shared.Position, state.Escape, shared.State));
            }
        }

        // from Before to After of the same call
        static bool _his;
        static Vector2D _him;
        static float _room;

        /// <summary>
        /// The game lets a standing squad close up when its models press against each other; the vehicle is not among them. A model inside
        /// him counts as such a press. Everything else the game asks (no path, no melee, nobody on his way) stays its own decision.
        /// </summary>
        public static void Before(RunAndGunSystem __instance, PuppetGroup __0)
        {
            _his = false;
            try
            {
                if (!Read(__instance, __0, out _him, out _room)) return;
                _his = true;
                foreach (var m in Men)
                    if (m.doing == State.Standing && Apart(m.at, _him) < Inside * _room)
                    {
                        if (__0.ContactStress < 1f) __0.ContactStress = 1f;
                        return;
                    }
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Notes.Enqueue("escort: " + e);
            }
        }

        /// <summary>The places just given out, or still being walked to: none of them inside him.</summary>
        public static void After(RunAndGunSystem __instance, PuppetGroup __0)
        {
            if (!_his) return;
            try
            {
                var him = _him;
                float room = _room;
                Look(__instance, __0);
                for (int i = 0; i < Men.Count; i++)
                {
                    var m = Men[i];
                    if (m.doing != State.Consolidating || Apart(m.goal, him) >= room - 0.01f) continue;
                    var to = Beside(i, him, room);
                    m.state.Escape = to;
                    Men[i] = (m.state, m.at, to, m.doing);
                    if (_moved++ < 40) Notes.Enqueue(FormattableString.Invariant($"escort: squad #{__0.EntityId}: a place {Apart(m.goal, him):0.00} m from the commander moved to {Apart(to, him):0.00} m"));
                }
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Notes.Enqueue("escort: " + e);
            }
        }

        /// <summary>The free place around him nearest to the one the game chose: walkable, and clear of the others' places.</summary>
        static Vector2D Beside(int who, Vector2D him, float room)
        {
            var goal = Men[who].goal;
            float dx = goal.X - him.X, dy = goal.Y - him.Y, d = (float)Math.Sqrt(dx * dx + dy * dy);
            if (d < 0.01f) { dx = 1f; dy = 0f; d = 1f; }
            dx /= d;
            dy /= d;
            var first = new Vector2D(him.X + dx * room, him.Y + dy * room);
            foreach (float gap in Gaps)
            {
                float best = float.MaxValue;
                var at = first;
                for (int ring = 0; ring < 3; ring++)
                {
                    float far = room + ring * 0.8f, x = dx, y = dy;
                    for (int turn = 0; turn < 18; turn++)
                    {
                        var p = new Vector2D(him.X + x * far, him.Y + y * far);
                        float way = Apart(p, goal);
                        if (way < best && Free(who, p, gap) && Battle.NavigationSystem.IsLegalPosition(p)) { best = way; at = p; }
                        float nx = x * Cos20 - y * Sin20;
                        y = x * Sin20 + y * Cos20;
                        x = nx;
                    }
                }

                if (best < float.MaxValue) return at;
            }

            return first;
        }

        static readonly float[] Gaps = { 1.9f, 1.4f, 1f };    // the game's own pack stands about 2 m apart
        const float Cos20 = 0.93969262f, Sin20 = 0.34202014f;

        static bool Free(int who, Vector2D p, float gap)
        {
            for (int i = 0; i < Men.Count; i++)
                if (i != who && Apart(Men[i].doing == State.Consolidating ? Men[i].goal : Men[i].at, p) < gap) return false;
            return true;
        }

        static float Apart(Vector2D a, Vector2D b)
        {
            float x = a.X - b.X, y = a.Y - b.Y;
            return (float)Math.Sqrt(x * x + y * y);
        }
    }
}
