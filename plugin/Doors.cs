using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using Assets.Code.Gameplay.StructureTransit;
using HarmonyLib;
using KingArt.BattleLib;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// A building whose door opens for what it has made. mapping.json:
    ///
    ///   "stages": { "door": clip, "lift": seconds, "early": seconds }     door: from shut (first frame) to open (last); closing is the same clip backwards
    ///        lift: where the game lifts a vehicle up in the middle of the building first (a clip of the unit's own, 2.5 to 5 s, in which it stands on
    ///        the spot), the door stays shut until only so many seconds of that are left. Without it the door opens at once
    ///        early: the door begins to open so many seconds before the unit is finished: for a gate close to where the units are seen first, or a roof that has
    ///        to be out of the way of a tall walker. Needs a clip for "make" or "work", since Work.cs reads the progress
    ///
    /// The game lets every new squad and vehicle start in the middle of its building and walk out along a route of the donor's (StructureTransitSystem,
    /// "TransitPath" and "ExitPosition" of the structure). Our closed models stood in the way: soldiers walked through the gate. The door is open as long as
    /// the game has somebody on that route and shuts behind the last one. Only the joints the clip moves are posed, over whatever else plays. A model
    /// without the clip looks as before.
    ///
    /// Only looks: the simulation is read on its own thread and never changed.
    /// </summary>
    internal static class Doors
    {
        const int Every = 2;            // ticks between two looks: 1/8 s
        const int Hold = 20;            // ticks a door opened early stays open for a unit that is not on its way yet

        static readonly ConcurrentDictionary<int, (float lift, float early)> Asked = new ConcurrentDictionary<int, (float, float)>();      // "lift" below 0 = none
        static readonly Dictionary<int, int> Early = new Dictionary<int, int>();                              // building -> tick at which it was opened early
        static readonly ConcurrentDictionary<int, bool> Open = new ConcurrentDictionary<int, bool>();
        static readonly ConcurrentDictionary<int, bool> Lifts = new ConcurrentDictionary<int, bool>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly Dictionary<int, (float part, float at)> Shown = new Dictionary<int, (float, float)>();
        static readonly Dictionary<Clip, bool[]> Moved = new Dictionary<Clip, bool[]>();
        static int _errors, _watch;
        static long _simTicks, _drawTicks;      // what it costs: reading the simulation, posing (log of a test run)
        static int _looks, _poses, _frames;
        static float _told;

        internal static void Install(Harmony h)
        {
            int n = 0;
            foreach (var p in Packs.All)
                foreach (var m in p.Map.Models.Values)
                    if (m.Stages?.Door != null) n++;
            if (n == 0) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process"), postfix: new HarmonyMethod(typeof(Doors), nameof(EachTick)));
                Plugin.Note($"doors: {n} models with a door");
            }
            catch (Exception e)
            {
                Plugin.Note("doors: no hook, they stay shut: " + e.Message);
            }
        }

        internal static void Reset()
        {
            Asked.Clear();
            lock (Early) Early.Clear();
            Open.Clear();
            Lifts.Clear();
            Ways.Clear();
            Shown.Clear();
            Since.Clear();
            _watch = 0;
        }

        // ---- simulation thread

        public static void EachTick()
        {
            if (Asked.IsEmpty || Battle.Instance.CurrentTick % Every != 0) return;
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            try
            {
                foreach (var (e, (lift, early)) in Asked)
                {
                    bool there = SimRead.Alive(e);
                    bool open = there && Battle.StructureTransitSystem.HasStructureOngoingTransit(e);
                    if (lift >= 0f)
                    {
                        bool up = open && !Arrived(e, lift);
                        Lifts[e] = up;
                        open &= !up;
                    }

                    if (there && !open && early > 0f)
                        lock (Early)
                        {
                            int now = Battle.Instance.CurrentTick;
                            if (Work.Left(e) <= early) Early[e] = now;
                            open = Early.TryGetValue(e, out int t) && now >= t && now - t < Hold;
                        }

                    if (Plugin.CensusOn && open != (Open.TryGetValue(e, out bool was) && was)) Notes.Enqueue($"doors, tick {Battle.Instance.CurrentTick}: {(there ? SimRead.Name(e) : "#" + e)} {(open ? "opens" : "shuts")}");
                    Open[e] = open;
                    if (there) continue;
                    Asked.TryRemove(e, out _);
                    Open.TryRemove(e, out _);
                    Lifts.TryRemove(e, out _);
                }
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Notes.Enqueue("doors FAILED: " + x);
            }

            _simTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            _looks++;
        }

        /// <summary>Is anybody on his way out of this building who is not on the lift any more, or nearly?</summary>
        static bool Arrived(int building, float lead)
        {
            var sys = Battle.StructureTransitSystem?.TryCast<StructureTransitSystem>();
            if (sys == null) return true;
            var ids = sys._transitPuppetSimStates._activeList;
            for (int i = 0; i < ids.Count; i++)
            {
                var s = sys._transitPuppetSimStates[ids[i]].SharedState;
                if (s.StartAnimationDuration - s.StartAnimationPassedTime > lead) continue;
                if (sys._traversableStructures[s.StructureId] is { } hall && hall.EntityId == building) return true;
            }

            return false;
        }

        /// <summary>Test ("exits"): the models whose place in the picture is to be told, by entity: the building, and its way out in the world.</summary>
        static readonly ConcurrentDictionary<int, (int building, float x, float z, int tick)> Ways = new ConcurrentDictionary<int, (int, float, float, int)>();

        /// <summary>Main thread: how high above the building's ground it is drawn, and where.</summary>
        static void Drawn()
        {
            if (Ways.IsEmpty) return;
            foreach (var i in Overlay.All)
            {
                if (i.Holder == null || i.Root == null || !Ways.TryRemove(i.Entity, out var w)) continue;
                foreach (var b in Overlay.All)
                {
                    if (b.Entity != w.building || b.Root == null) continue;
                    var d = i.Holder.transform.position - b.Root.position;
                    Plugin.Note(string.Create(CultureInfo.InvariantCulture, $"drawn, tick {w.tick}: {i.Spec.Name} #{i.Entity} in {b.Id}: {d.x * w.x + d.z * w.z:0.0} out, {d.x * w.z - d.z * w.x:0.0} beside, {d.y:0.00} up{(i.Shown ? "" : ", not shown")}"));
                    break;
                }
            }
        }

        /// <summary>Test (PlayerOrders "exits"): where the models on their way out are, until this tick.</summary>
        internal static void Watch(int until) => _watch = until;

        internal static void WatchTick(int tick)
        {
            if (tick >= _watch || tick % 4 != 0) return;
            try
            {
                var sys = Battle.StructureTransitSystem?.TryCast<StructureTransitSystem>();
                if (sys == null) return;
                var ids = sys._transitPuppetSimStates._activeList;
                for (int i = 0; i < ids.Count; i++)
                {
                    var s = sys._transitPuppetSimStates[ids[i]].SharedState;
                    var hall = sys._traversableStructures[s.StructureId];
                    if (hall == null || !SimRead.At(hall.EntityId, out float x, out float y) || !Battle.StructureSystem.IsStructure(hall.EntityId, out var sid)) continue;
                    var ex = Battle.StructureSystem.GetStructureExitPosition(sid);
                    var at = s.Spatial.Position;
                    float dx = ex.X - x, dy = ex.Y - y, d = (float)Math.Sqrt(dx * dx + dy * dy);
                    if (d < 0.1f) { dx = 0f; dy = -1f; } else { dx /= d; dy /= d; }
                    float ax = at.X - x, ay = at.Y - y;
                    if (s.IsSpawnedVisually) Ways[s.EntityId] = (hall.EntityId, dx, -dy, tick);        // (the map's y is the world's -z)
                    Notes.Enqueue(string.Create(CultureInfo.InvariantCulture,
                        $"exits, tick {tick}: {SimRead.Name(hall.EntityId)} exit {d:0.0}; unit {s.UnitEntityId} {s.PuppetIdentifier} #{s.EntityId}: {ax * dx + ay * dy:0.0} out, {ax * dy - ay * dx:0.0} beside; {(s.IsSpawnedVisually ? "" : "not yet there; ")}run {s.RunSpeed:0.0}, own clip {s.StartAnimationPassedTime:0.0}/{s.StartAnimationDuration:0.0}{(s.IsThunderhawkDeployment ? ", by gunship" : "")}"));
                }
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Notes.Enqueue("exits FAILED: " + x);
            }
        }

        // ---- main thread

        static readonly Dictionary<int, float> Since = new Dictionary<int, float>();

        /// <summary>Seconds since its door began to open, -1 when it is shut or closing (Extras.cs). Called four times a second for what is in view.</summary>
        internal static float OpenFor(int entity)
        {
            if (!Open.TryGetValue(entity, out bool open) || !open)
            {
                Since.Remove(entity);
                return -1f;
            }

            if (!Since.TryGetValue(entity, out float t)) Since[entity] = t = Overlay.Now;
            return Overlay.Now - t;
        }

        /// <summary>Is something coming up on its lift, behind the door that is still shut?</summary>
        internal static bool Lifting(int entity) => Lifts.TryGetValue(entity, out bool up) && up;

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var s)) Plugin.Note(s);
            Drawn();
            if (!Plugin.CensusOn) return;
            _frames++;
            if (Overlay.Now - _told < 20f) return;
            _told = Overlay.Now;
            double ms = 1000.0 / System.Diagnostics.Stopwatch.Frequency;
            if (_poses > 0) Plugin.Note(string.Create(CultureInfo.InvariantCulture, $"doors: {(float)_poses / _frames:0.0} buildings posed a frame, {_drawTicks * ms / _frames:0.0000} ms a frame; looked at the simulation {_looks} times, {_simTicks * ms / Math.Max(_looks, 1):0.0000} ms each"));
            _simTicks = _drawTicks = 0;
            _looks = _poses = _frames = 0;
        }

        /// <summary>Lays the door's joints over the pose just sampled. True when they stand otherwise than in the pose shown last.</summary>
        internal static bool Pose(Instance inst)
        {
            var name = inst.Spec.Stages?.Door;
            if (name == null || inst.Collapse != null || inst.BuildStart >= 0f || !inst.M.Clips.TryGetValue(name, out var c) || c == null || c.Frames < 2) return false;
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            Asked.TryAdd(inst.Entity, (inst.Spec.Stages.Lift, inst.Spec.Stages.Early));
            float want = Open.TryGetValue(inst.Entity, out bool open) && open ? 1f : 0f, now = Overlay.Now;
            // not posed for a while (out of view, in fog): it is found as it has to be by now
            float part = Shown.TryGetValue(inst.Entity, out var s) && now - s.at < 0.5f ? Mathf.MoveTowards(s.part, want, (now - s.at) / Math.Max(0.1f, c.Length)) : want;
            Shown[inst.Entity] = (part, now);

            int nj = inst.M.JointCount;
            if (!Moved.TryGetValue(c, out var moved))
            {
                moved = new bool[nj];
                for (int f = 1; f < c.Frames; f++)
                    for (int j = 0; j < nj; j++)
                        for (int k = 0; k < 7 && !moved[j]; k++) moved[j] = Math.Abs(c.Data[j * 10 + k] - c.Data[(f * nj + j) * 10 + k]) > 1e-4f;
                Moved[c] = moved;
            }

            float at = part * (c.Frames - 1);
            int a = Math.Min((int)at, c.Frames - 1), b = Math.Min(a + 1, c.Frames - 1);
            float w = at - a;
            for (int j = 0; j < nj; j++)
            {
                if (!moved[j]) continue;
                int p = (a * nj + j) * 10, q = (b * nj + j) * 10, o = j * 10;
                float dot = 0f, len = 0f;
                for (int k = 3; k < 7; k++) dot += c.Data[p + k] * c.Data[q + k];
                for (int k = 0; k < 10; k++) inst.Pose[o + k] = c.Data[p + k] * (1f - w) + c.Data[q + k] * (k >= 3 && k < 7 && dot < 0f ? -w : w);
                for (int k = 3; k < 7; k++) len += inst.Pose[o + k] * inst.Pose[o + k];
                len = Mathf.Sqrt(Math.Max(len, 1e-9f));
                for (int k = 3; k < 7; k++) inst.Pose[o + k] /= len;
            }

            bool other = part != inst.Door;
            inst.Door = part;
            _drawTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            _poses++;
            return other;
        }
    }
}
