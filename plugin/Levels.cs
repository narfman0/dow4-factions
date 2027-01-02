using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Text.Json;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>One further mesh of a model, shown at another size on the screen than the model's own.</summary>
    internal sealed class Level
    {
        public string Name;
        /// <summary>Share of the screen's height: Above = a denser one, shown while the model is larger than that. Below = a thinner one, shown while it is smaller.</summary>
        public float Above, Below;
        /// <summary>The level's own model file, pictures and colours.</summary>
        public ModelSpec Spec;
    }

    /// <summary>The levels of a model from the nearest to the farthest, its own mesh (Level null) among them.</summary>
    internal sealed class LevelSet
    {
        public Level[] Steps;
        /// <summary>Bounds[i] = the share of the screen's height at which step i gives way to step i + 1.</summary>
        public float[] Bounds;
        public int Own;
    }

    /// <summary>
    /// [General] CloseUpModels (on): other meshes for a pack model that is large or small on the screen. mapping.json, or the .json beside a local stand-in:
    ///
    ///     "levels": {"near": {"above": 0.08}, "far": {"below": 0.015}}
    ///
    /// The files are [model]~near.tyrm and [model]~far.tyrm beside the model's own, each with pictures and a .paint of its own, or without any: then it is drawn with
    /// the model's, army colours included (tools/dow2_native_levels.py). Skeleton, clips and size stay the model's: a level has to be made on the same joints in the
    /// same rest pose, else it is refused (Fit), and one renderer changes its mesh, so the pose cannot jump. The size is the model's height against the screen's,
    /// zoom included. A change to a coarser mesh waits until the model is LevelRules.Slack smaller than where the finer one came, so nothing flickers at the border.
    /// A model without "levels" is drawn as ever.
    /// </summary>
    internal static class Levels
    {
        internal static bool On;

        /// <summary>Test (order "levels"): "" = by size, "own" = always the model's own mesh, else the level of that name.</summary>
        static string _force = "";
        /// <summary>The level a "duo-" film sets against the model's own mesh (order "levels duo:name").</summary>
        static string _duo = "near";

        static Vector3 _eye;
        static float _tan = 0.27f, _filmUntil = -1f;
        static long _took;
        static int _frames, _changes;
        static readonly Dictionary<string, int> Shown = new Dictionary<string, int>(StringComparer.Ordinal);

        internal static List<Level> Read(JsonElement v)
        {
            var l = new List<Level>();
            foreach (var e in v.EnumerateObject())
            {
                var x = new Level { Name = e.Name };
                if (e.Value.TryGetProperty("above", out var a)) x.Above = a.GetSingle();
                if (e.Value.TryGetProperty("below", out var b)) x.Below = b.GetSingle();
                if (x.Above > 0f == x.Below > 0f) throw new InvalidDataException($"level '{e.Name}' needs either \"above\" or \"below\", a share of the screen's height");
                l.Add(x);
            }

            return l;
        }

        /// <summary>Loads the levels of a model that has just been loaded from this file. What is missing or does not fit is left out and noted.</summary>
        internal static void Load(Pack pack, ModelSpec spec)
        {
            spec.LevelSet = null;
            if (!On || spec.Levels == null || spec.Model == null) return;
            var ok = new List<Level>();
            foreach (var l in spec.Levels)
            {
                var path = Path.Combine(Path.GetDirectoryName(spec.Model.FilePath), $"{spec.Name}~{l.Name}.tyrm");
                try
                {
                    if (!File.Exists(path)) throw new FileNotFoundException("no such file");
                    var m = TyrModel.Load(path);
                    Fit(m, spec.Model);
                    if (m.Textures.Count == 0 && m.Subs.Count != spec.Model.Subs.Count) throw new InvalidDataException("no pictures of its own, and another split into parts than the model");
                    m.Build();
                    var s = spec.Copy();
                    s.Model = m;
                    s.LevelSet = null;
                    l.Spec = s;
                    ok.Add(l);
                    Plugin.Note(FormattableString.Invariant($"level {pack.Id}/{spec.Name}~{l.Name}: {Triangles(m)} triangles against {Triangles(spec.Model)}, shown {(l.Above > 0f ? "above" : "below")} {100f * (l.Above + l.Below):0.0} % of the screen's height"));
                }
                catch (Exception e)
                {
                    Plugin.Note($"level {pack.Id}/{spec.Name}~{l.Name} left out: {e.Message}");
                }
            }

            if (ok.Count == 0) return;
            var near = ok.Where(x => x.Above > 0f).OrderByDescending(x => x.Above).ToList();
            var far = ok.Where(x => x.Below > 0f).OrderByDescending(x => x.Below).ToList();
            if (near.Count > 0 && far.Count > 0 && near[near.Count - 1].Above <= far[0].Below)
            {
                Plugin.Note($"level {pack.Id}/{spec.Name}: \"above\" and \"below\" overlap, only the model's own mesh is used");
                return;
            }

            spec.LevelSet = new LevelSet
            {
                Steps = near.Append(null).Concat(far).ToArray(), Own = near.Count,
                Bounds = near.Select(x => x.Above).Concat(far.Select(x => x.Below)).ToArray(),
            };
        }

        static int Triangles(TyrModel m) => m.Subs.Sum(s => s.idx.Length) / 3;

        /// <summary>Puts a level's points on the joints of the model itself, by name: the renderer keeps its bones whatever mesh it shows.</summary>
        static void Fit(TyrModel m, TyrModel to)
        {
            var at = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            for (int i = 0; i < to.JointCount; i++) at[to.JointNames[i]] = i;
            var map = new int[m.JointCount];
            var used = new bool[m.JointCount];
            for (int i = 0; i < m.BoneIdx.Length; i++)
                if (m.BoneW[i] > 1e-4f) used[m.BoneIdx[i]] = true;
            for (int j = 0; j < map.Length; j++)
            {
                if (!at.TryGetValue(m.JointNames[j], out map[j]))
                {
                    if (used[j]) throw new InvalidDataException($"the model has no joint '{m.JointNames[j]}'");
                    continue;
                }

                if (!used[j]) continue;
                float off = 0f;
                for (int k = 0; k < 16; k++) off = Math.Max(off, Math.Abs(m.Bindposes[j][k] - to.Bindposes[map[j]][k]));
                if (off > 0.002f) throw new InvalidDataException(FormattableString.Invariant($"made on another rest pose: joint '{m.JointNames[j]}' is off by {off:0.000}"));
            }

            for (int i = 0; i < m.BoneIdx.Length; i++) m.BoneIdx[i] = m.BoneW[i] > 1e-4f ? (ushort)map[m.BoneIdx[i]] : (ushort)0;
            m.JointNames = to.JointNames;
            m.Parents = to.Parents;
            m.Rest = to.Rest;
            m.Bindposes = to.Bindposes;
        }

        /// <summary>For an overlay just made: every level's materials in the colours of its slot, so that nothing has to be mixed when it comes near.</summary>
        internal static void Ready(Instance inst)
        {
            var set = inst.Spec.LevelSet;
            if (!On || set == null) return;
            try
            {
                var mats = new Material[set.Steps.Length][];
                for (int i = 0; i < mats.Length; i++)
                {
                    var l = set.Steps[i];
                    if (l == null)
                    {
                        mats[i] = inst.Smr.sharedMaterials;
                        continue;
                    }

                    if (l.Spec.Model.Textures.Count == 0)
                    {
                        mats[i] = inst.Smr.sharedMaterials;
                        continue;
                    }

                    l.Spec.Model.UseUnitShader(inst.Donor);
                    mats[i] = Paint.For(l.Spec, Packs.ForSlot(inst.Slot), inst.Slot) ?? l.Spec.Model.Materials;
                }

                inst.Level = set.Own;
                inst.LevelMats = mats;
            }
            catch (Exception e)
            {
                inst.LevelMats = null;
                Plugin.Note($"levels of {inst.Spec.Name}: {e.Message}");
            }
        }

        /// <summary>A film camera is looking: the levels go by what it sees until a moment after its last picture.</summary>
        internal static void Film(Camera c)
        {
            if (!On || c == null) return;
            See(c);
            _filmUntil = Time.unscaledTime + 0.25f;
        }

        static void See(Camera c)
        {
            _eye = c.transform.position;
            _tan = Mathf.Tan(c.fieldOfView * Mathf.Deg2Rad * 0.5f);
        }

        /// <summary>Once a frame, after the poses.</summary>
        internal static void Tick(Camera cam, Dictionary<IntPtr, Instance>.ValueCollection drawn, List<Instance> bodies)
        {
            if (!On) return;
            long t0 = Stopwatch.GetTimestamp();
            if (Time.unscaledTime > _filmUntil && cam != null) See(cam);
            Shown.Clear();
            foreach (var i in drawn) if (i.LevelMats != null && !i.Parked) One(i);
            foreach (var i in bodies) if (i.LevelMats != null) One(i);
            _frames++;
            _took += Stopwatch.GetTimestamp() - t0;
        }

        static void One(Instance inst)
        {
            if (inst.Smr == null || inst.Holder == null) return;
            var set = inst.Spec.LevelSet;
            int now = inst.Level, want = now;
            if (_force.Length > 0)
            {
                want = set.Own;
                for (int i = 0; i < set.Steps.Length; i++) if (set.Steps[i]?.Name == _force) want = i;
            }
            else
            {
                var d = inst.Holder.transform.position - _eye;
                want = LevelRules.Pick(set.Bounds, now, inst.Height / (2f * _tan * Math.Max(0.1f, d.magnitude)));
            }

            if (want != now)
            {
                var l = set.Steps[want];
                inst.Smr.sharedMesh = (l == null ? inst.M : l.Spec.Model).Mesh;
                if (inst.Box > 0) inst.Smr.localBounds = Lod.Room(inst.M, inst.Box);
                inst.Smr.sharedMaterials = inst.LevelMats[want];
                inst.Level = want;
                _changes++;
            }

            var n = set.Steps[want]?.Name ?? "own";
            Shown[n] = Shown.TryGetValue(n, out int c) ? c + 1 : 1;
        }

        /// <summary>A film of both by turns ("duo-"): what the pictures show now; then the other one, which the next frame has on the screen.</summary>
        internal static string Turn(bool last)
        {
            var now = _force;
            _force = last ? "" : now == "own" ? _duo : "own";
            return now;
        }

        internal static void Force(string how)
        {
            Plugin.Note(Report());
            if (how.StartsWith("duo:", StringComparison.Ordinal)) _duo = how.Substring(4);
            else _force = how == "size" ? "" : how;
            Plugin.Note($"levels: {(On ? how : "the switch [General] CloseUpModels is off")}");
        }

        /// <summary>For the status line; empties the counters.</summary>
        internal static string Report()
        {
            if (!On) return "";
            var r = string.Create(CultureInfo.InvariantCulture, $"levels: {string.Join(", ", Shown.OrderBy(x => x.Key).Select(x => $"{x.Key} {x.Value}"))}; {_changes} changes, {_took * 1000.0 / Stopwatch.Frequency / Math.Max(1, _frames):0.000} ms a frame");
            _took = 0;
            _frames = _changes = 0;
            return r;
        }

        /// <summary>How large a model of this height standing at the middle of the camera's view is on the screen, for calibrating "above".</summary>
        internal static string Sizes()
        {
            var b = new List<string>();
            foreach (var i in Overlay.All.Where(x => x.LevelMats != null && !x.Parked && x.Holder != null).Take(400))
                b.Add((i.Height / (2f * _tan * Math.Max(0.1f, (i.Holder.transform.position - _eye).magnitude)) * 100f).ToString("0.0", CultureInfo.InvariantCulture));
            b.Sort((x, y) => float.Parse(x, CultureInfo.InvariantCulture).CompareTo(float.Parse(y, CultureInfo.InvariantCulture)));
            return b.Count == 0 ? "no model with levels" : $"{b.Count} models, % of the screen's height: least {b[0]}, middle {b[b.Count / 2]}, most {b[b.Count - 1]}";
        }
    }
}
