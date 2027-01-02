using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Production;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// A building that shows that it is at work. mapping.json, all optional, clips of its model:
    ///
    ///   "stages": { "work": clip, "make": clip, "study": clip, "pace": [n, m] }
    ///        work = a loop while a unit is being made; make = shown by how far that unit is; study = a loop while it is upgraded or researches something;
    ///        pace = so many times as fast goes its idle clip meanwhile (fans): while making, while studying
    ///
    /// Each lays only the joints it moves over the idle pose, as a door does (Doors.cs). Steam, sparks and light belong to the same states: effects.json "work" (Extras.cs).
    /// Making goes before studying when a building does both. OwnEffects = false turns all of it off. A model without these clips looks as before.
    ///
    /// Only looks: the simulation is read on its own thread, four times a second, and never changed.
    /// </summary>
    internal static class Work
    {
        const int Every = 4;            // ticks between two looks
        const float Warm = 1.2f;        // seconds until a loop is fully laid over the idle pose, or gone again
        const float Spin = 1.5f;        // the idle clip's speed changes by so much a second

        struct State
        {
            /// <summary>How far it is, 0 to 1; below 0 = nothing of the kind.</summary>
            public float Make, Study;
            /// <summary>Seconds until what it makes is finished, by how far it got since the last look.</summary>
            public float Left;
        }

        sealed class Look
        {
            public float Make = -1f, Work, Study, Pace = 1f, At = -9f;
        }

        static readonly ConcurrentDictionary<int, byte> Asked = new ConcurrentDictionary<int, byte>();
        static readonly ConcurrentDictionary<int, State> Now = new ConcurrentDictionary<int, State>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly Dictionary<int, float> Makes = new Dictionary<int, float>();
        static readonly Dictionary<int, Look> Looks = new Dictionary<int, Look>();
        static readonly Dictionary<Clip, bool[]> Moved = new Dictionary<Clip, bool[]>();
        static float[] _pose = Array.Empty<float>();
        static int _errors;
        static long _simTicks, _drawTicks;
        static int _looks, _poses, _frames;
        static float _told;

        static bool On => Shots.On;

        internal static void Install(Harmony h)
        {
            int n = 0;
            foreach (var p in Packs.All)
            {
                foreach (var m in p.Map.Models.Values)
                    if (m.Stages is { Works: true }) n++;
                if (p.Effects.Extras.Exists(r => r.Kind == ExtraRule.Kinds.Work)) n++;
            }

            if (n == 0 || !On) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process"), postfix: new HarmonyMethod(typeof(Work), nameof(EachTick)));
                Plugin.Note($"work: {n} models and tables that show what a building does");
            }
            catch (Exception e)
            {
                Plugin.Note("work: no hook, buildings only stand: " + e.Message);
            }
        }

        internal static void Reset()
        {
            Asked.Clear();
            Now.Clear();
            Looks.Clear();
        }

        // ---- simulation thread

        public static void EachTick()
        {
            if (Asked.IsEmpty || Battle.Instance.CurrentTick % Every != 1) return;
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            try
            {
                Makes.Clear();
                var ps = Battle.ProductionSystem;
                var ids = ps._productionProgress._activeList;
                for (int i = 0; i < ids.Count; i++)
                {
                    if (!ps.TryGetActiveProductionProgressModel(ids[i], out var m) || m == null || !Asked.ContainsKey(m.ProducerEntityId)) continue;
                    // what waits behind it in the queue stands at 0
                    float at = Math.Clamp(m._ProductionProgress_k__BackingField / (float)Math.Max(1, m.ProductionTime), 0f, 1f);
                    if (!Makes.TryGetValue(m.ProducerEntityId, out float had) || at > had) Makes[m.ProducerEntityId] = at;
                }

                foreach (int e in Asked.Keys)
                {
                    if (!SimRead.Alive(e))
                    {
                        Asked.TryRemove(e, out _);
                        Now.TryRemove(e, out _);
                        continue;
                    }

                    var n = new State { Make = Makes.TryGetValue(e, out float at) ? at : -1f, Study = Studies(e), Left = float.MaxValue };
                    if (Now.TryGetValue(e, out var old) && old.Make >= 0f && n.Make > old.Make) n.Left = (1f - n.Make) / (n.Make - old.Make) * Every / 16f;
                    if (Plugin.CensusOn && (!Now.TryGetValue(e, out var was) || was.Make < 0f != n.Make < 0f || was.Study < 0f != n.Study < 0f))
                        Notes.Enqueue(FormattableString.Invariant($"work, tick {Battle.Instance.CurrentTick}: {SimRead.Name(e)} makes {n.Make:0.00}, studies {n.Study:0.00} (below 0 = nothing)"));
                    Now[e] = n;
                }
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Notes.Enqueue("work FAILED: " + x);
            }

            _simTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            _looks++;
        }

        /// <summary>Simulation thread: seconds until the building has finished what it makes (Doors.cs).</summary>
        internal static float Left(int e) => Now.TryGetValue(e, out var s) ? s.Left : float.MaxValue;

        static float Studies(int e)
        {
            var us = Battle.UpgradeSystem;
            if (us._entityIdToUpgradeProgressIds.TryGetValue(e, out var ul) && ul != null && ul.Count > 0)
            {
                var m = us.GetUpgradeProgressModel(ul[0]);
                if (m != null) return Math.Clamp(m.Progress / Math.Max(0.01f, m.UpgradeTime), 0f, 1f);
            }

            var rs = Battle.ResearchSystem;
            if (rs.EntityIdToResearchProgressIds.TryGetValue(e, out var rl) && rl != null && rl.Count > 0 && rs.TryGetResearchProgressModel(rl[0], out var r) && r != null)
                return Math.Clamp(r.Progress / Math.Max(0.01f, r.ResearchTime), 0f, 1f);
            return -1f;
        }

        // ---- main thread

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var s)) Plugin.Note(s);
            if (!Plugin.CensusOn) return;
            _frames++;
            if (Overlay.Now - _told < 20f) return;
            _told = Overlay.Now;
            double ms = 1000.0 / System.Diagnostics.Stopwatch.Frequency;
            if (_poses > 0) Plugin.Note(FormattableString.Invariant($"work: {(float)_poses / _frames:0.0} buildings posed a frame, {_drawTicks * ms / _frames:0.0000} ms a frame; looked at the simulation {_looks} times, {_simTicks * ms / Math.Max(_looks, 1):0.0000} ms each"));
            _simTicks = _drawTicks = 0;
            _looks = _poses = _frames = 0;
        }

        /// <summary>For the effects: is this building making or studying something? Asks the simulation from now on.</summary>
        internal static bool Is(int entity, ExtraRule.Whens when)
        {
            if (!On || entity < 0) return false;
            Asked.TryAdd(entity, 0);
            if (!Now.TryGetValue(entity, out var n)) return false;
            return when == ExtraRule.Whens.Make ? n.Make >= 0f : n.Make < 0f && n.Study >= 0f;
        }

        static Clip Of(Instance inst, string name) => name != null && inst.M.Clips.TryGetValue(name, out var c) && c != null && c.Frames > 1 ? c : null;

        static bool Has(Instance inst) => On && inst.Spec.Stages is { Works: true } && inst.Entity >= 0 && inst.Collapse == null && inst.BuildStart < 0f;

        static Look Follow(Instance inst)
        {
            Asked.TryAdd(inst.Entity, 0);
            if (!Now.TryGetValue(inst.Entity, out var n)) n = new State { Make = -1f, Study = -1f };
            if (!Looks.TryGetValue(inst.Entity, out var l)) Looks[inst.Entity] = l = new Look();
            float now = Overlay.Now, dt = now - l.At;
            if (dt <= 0f) return l;
            l.At = now;
            bool makes = n.Make >= 0f, studies = !makes && n.Study >= 0f;
            var pace = inst.Spec.Stages.Pace;
            float speed = pace == null ? 1f : makes ? pace[0] : studies ? pace[1] : 1f;
            // not posed for a while (out of view, in fog, a loaded game): it is found as it has to be by now
            if (dt > 0.5f) dt = 1e3f;
            l.Work = Mathf.MoveTowards(l.Work, makes ? 1f : 0f, dt / Warm);
            l.Study = Mathf.MoveTowards(l.Study, studies ? 1f : 0f, dt / Warm);
            l.Pace = Mathf.MoveTowards(l.Pace, speed, dt * Spin);
            // the next one in the queue begins at the bottom, and nothing is left when it is done
            l.Make = !makes ? -1f : l.Make < 0f || n.Make < l.Make - 0.2f ? n.Make : Mathf.MoveTowards(l.Make, n.Make, dt * 0.5f);
            return l;
        }

        /// <summary>How fast its idle clip goes now.</summary>
        internal static float Pace(Instance inst) => Has(inst) && inst.Spec.Stages.Pace != null ? Follow(inst).Pace : 1f;

        /// <summary>Lays what it does over the pose just sampled.</summary>
        internal static void Pose(Instance inst)
        {
            if (!Has(inst)) return;
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            var l = Follow(inst);
            var s = inst.Spec.Stages;
            float t = Overlay.Now + inst.Entity % 97 * 0.37f;       // not all of them in step
            if (l.Work > 0f && Of(inst, s.Work) is { } w) Lay(inst, w, t % w.Length, l.Work);
            if (l.Study > 0f && Of(inst, s.Study) is { } u) Lay(inst, u, t % u.Length, l.Study);
            if (l.Make >= 0f && Of(inst, s.Make) is { } m) Lay(inst, m, l.Make * m.Length, 1f);
            _drawTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            _poses++;
        }

        static void Lay(Instance inst, Clip c, float t, float share)
        {
            int nj = inst.M.JointCount;
            if (!Moved.TryGetValue(c, out var moved))
            {
                moved = new bool[nj];
                int n = 0;
                for (int j = 0; j < nj; j++)
                {
                    for (int f = 0; f < c.Frames && !moved[j]; f++)
                        for (int k = 0; k < 10 && !moved[j]; k++) moved[j] = Math.Abs(c.Data[(f * nj + j) * 10 + k] - inst.M.Rest[j * 10 + k]) > 1e-4f;
                    if (moved[j]) n++;
                }

                Moved[c] = moved;
                Plugin.Note($"work: {inst.Spec.Name}: a clip of {c.Length:0.0} s moves {n} of {nj} joints");
            }

            if (_pose.Length < nj * 10) _pose = new float[nj * 10];
            float at = Mathf.Clamp(t * c.Fps, 0f, c.Frames - 1);
            int a = Math.Min((int)at, c.Frames - 1), b = Math.Min(a + 1, c.Frames - 1);
            float w = at - a;
            for (int j = 0; j < nj; j++)
            {
                if (!moved[j]) continue;
                int p = (a * nj + j) * 10, q = (b * nj + j) * 10, o = j * 10;
                for (int k = 0; k < 10; k++) _pose[k] = Mathf.Lerp(c.Data[p + k], c.Data[q + k], w);
                float dot = 0f, len = 0f;
                for (int k = 3; k < 7; k++) dot += _pose[k] * inst.Pose[o + k];
                for (int k = 0; k < 10; k++) inst.Pose[o + k] = Mathf.Lerp(inst.Pose[o + k], k >= 3 && k < 7 && dot < 0f ? -_pose[k] : _pose[k], share);
                for (int k = 3; k < 7; k++) len += inst.Pose[o + k] * inst.Pose[o + k];
                len = Mathf.Sqrt(Math.Max(len, 1e-9f));
                for (int k = 3; k < 7; k++) inst.Pose[o + k] /= len;
            }
        }
    }
}
