using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

namespace DoW4Factions
{
    /// <summary>
    /// Test (order "units words", [Test] UnitLook = words with + between them; docs/swarm-performance.md): what the packs' units cost a frame. The units that stand there are drawn in another way from one
    /// moment to the next; the order "perf" measures. Words, any number of them, each order starting from how the plugin draws units by itself:
    ///   now            as the plugin draws them
    ///   hidden         our models not drawn and not skinned, still posed          stock       the donor's own look instead of our models
    ///   still          not posed any more (and nothing else done for them)        noshadow    they cast none
    ///   onscreen       no skinning and no bounds for models nobody sees (updateWhenOffscreen off, a fixed box round the model), as with [Test] FixedBox
    ///   offscreen      for no unit, as up to 0.9.0
    ///   bones2 bones1  two joints or one a point instead of four                  nomotion    no motion vectors of their own
    ///   level=x        always the level x of models that have it (Levels.cs)      nodonor     the hidden donor's renderers switched off altogether
    ///   box            (log only) is the fixed box of "onscreen" large enough? Compared every frame with the bounds the engine takes from the points themselves (so it is off meanwhile)
    ///   scan           a look through the whole scene every 3 s, as up to 0.9.0   noscan      none, not even at the start
    ///   nolook      the donor's renderers not looked through twice a second
    /// </summary>
    internal static class SwarmPerf
    {
        internal static bool Stock, Still, NoDonor, NoScan, Look, NoLook, Changed;
        static bool _on, _hidden, _noShadow, _onScreen, _offScreen, _noMotion, _box;
        static SkinQuality _bones = SkinQuality.Auto;
        static int _stamp;
        static readonly List<Renderer> Off = new List<Renderer>();

        internal static void Set(string words)
        {
            bool was = Stock;
            Stock = Still = NoDonor = NoScan = Look = NoLook = _hidden = _noShadow = _onScreen = _offScreen = _noMotion = _box = false;
            _bones = SkinQuality.Auto;
            var level = "own";
            foreach (var word in words.Split(new[] { ' ', '+' }, StringSplitOptions.RemoveEmptyEntries))
                switch (word)
                {
                    case "now": break;
                    case "hidden": _hidden = true; break;
                    case "stock": Stock = true; break;
                    case "still": Still = true; break;
                    case "noshadow": _noShadow = true; break;
                    case "onscreen": _onScreen = true; break;
                    case "offscreen": _offScreen = true; break;
                    case "bones2": _bones = SkinQuality.Bone2; break;
                    case "bones1": _bones = SkinQuality.Bone1; break;
                    case "nomotion": _noMotion = true; break;
                    case "box": _box = true; break;
                    case "nodonor": NoDonor = true; break;
                    case "noscan": NoScan = true; break;
                    case "scan": Look = true; break;
                    case "nolook": NoLook = true; break;
                    default:
                        if (word.StartsWith("level=", StringComparison.Ordinal)) level = word.Substring(6);
                        else Plugin.Note("units: no such word: " + word);
                        break;
                }

            foreach (var (name, f) in Fit.OrderBy(x => x.Key))
                Plugin.Note(string.Create(CultureInfo.InvariantCulture, $"units box {name}: {f.Looked} poses looked at, {f.Beyond} stick out of the fixed box, at most {f.Most:0.000} m ({f.Worst}); least room {f.Spare:0.00} m; states {string.Join(" ", f.States.OrderBy(x => x))}"));
            Fit.Clear();
            if (Levels.On) Levels.Force(level);
            foreach (var r in Off) if (r != null) r.enabled = true;
            Off.Clear();
            Changed = Stock != was;   // Overlay.Tick lets go of the models, or makes them again
            _on = true;
            _stamp++;
            Plugin.Note("units: " + words);
        }

        static bool IsBuilding(Instance i) => i.Id != null && i.Id.StartsWith("bdg_", StringComparison.Ordinal);

        /// <summary>Once a frame: models that have not been given the present way yet, new ones too.</summary>
        internal static void Tick(Dictionary<IntPtr, Instance>.ValueCollection drawn, List<Instance> bodies)
        {
            if (!_on) return;
            foreach (var i in drawn) if (i.SwarmStamp != _stamp) Dress(i);
            foreach (var i in bodies) if (i.SwarmStamp != _stamp) Dress(i);
            if (!_box) return;
            foreach (var i in drawn) if (!i.Parked && i.Shown && !IsBuilding(i)) Fits(i);
            foreach (var i in bodies) if (!IsBuilding(i)) Fits(i);
        }

        sealed class Fitting
        {
            public long Looked, Beyond;
            public float Most, Spare = float.MaxValue;
            public string Worst = "none";
            public readonly HashSet<string> States = new HashSet<string>();
        }

        static readonly Dictionary<string, Fitting> Fit = new Dictionary<string, Fitting>();

        /// <summary>How far the points of a pose stick out of the fixed box, in metres of the world.</summary>
        static void Fits(Instance i)
        {
            var r = i.Smr;
            int kind = Overlay.BoxFor(i, 1);
            if (r == null || i.Box > 0) return;
            if (!Fit.TryGetValue(i.Spec.Name, out var f)) Fit[i.Spec.Name] = f = new Fitting();
            var state = i.State + (i.Ghost ? "(body)" : "") + (kind == 0 ? "(measured)" : "");
            f.States.Add(state);
            if (kind == 0 || r.transform.lossyScale.x < 0.01f) return; // (the game shrinks a dying one's object to nothing)
            var real = r.bounds;
            var b = Lod.Room(i.M, kind);
            var m = r.rootBone.localToWorldMatrix;
            // what the engine culls by: the box turned into the world and then squared up again
            var c = m.MultiplyPoint3x4(b.center);
            var e = b.extents;
            var h = new Vector3(Math.Abs(m.m00) * e.x + Math.Abs(m.m01) * e.y + Math.Abs(m.m02) * e.z, Math.Abs(m.m10) * e.x + Math.Abs(m.m11) * e.y + Math.Abs(m.m12) * e.z,
                Math.Abs(m.m20) * e.x + Math.Abs(m.m21) * e.y + Math.Abs(m.m22) * e.z);
            var lo = real.min - (c - h);
            var hi = c + h - real.max;
            float room = Math.Min(Math.Min(lo.x, Math.Min(lo.y, lo.z)), Math.Min(hi.x, Math.Min(hi.y, hi.z)));
            f.Looked++;
            f.Spare = Math.Min(f.Spare, room);
            if (room >= 0f) return;
            f.Beyond++;
            if (-room <= f.Most) return;
            f.Most = -room;
            f.Worst = $"{state} {i.Clip?.Name}{(i.BlendT < 0.2f ? ", blending" : "")}";
        }

        static void Dress(Instance i)
        {
            i.SwarmStamp = _stamp;
            var r = i.Smr;
            if (r == null || IsBuilding(i)) return;
            r.enabled = !_hidden;
            r.shadowCastingMode = _noShadow ? ShadowCastingMode.Off : ShadowCastingMode.On;
            r.quality = _bones;
            r.skinnedMotionVectors = !_noMotion;
            i.Boxed = _onScreen || (!_offScreen && !_box && Overlay.FixedBox(i));
            Overlay.Fence(i);
            if (!NoDonor || i.Ghost) return;
            foreach (var d in i.Hidden) if (d != null && d.enabled) { d.enabled = false; Off.Add(d); }
        }

        /// <summary>"perf" begins: what came before, the looks while the battle was loaded above all, is not part of it.</summary>
        internal static void Begin()
        {
            Overlay.CorpseLooks = Overlay.CorpsesFound = 0;
            Overlay.CorpseFind = Overlay.CorpseLongest = 0;
            Overlay.Scans = 0;
            Overlay.ScanFind = Overlay.ScanLook = 0;
        }

        /// <summary>For the line of "perf".</summary>
        internal static string Count()
        {
            int n = 0, seen = 0, parked = 0, posed = 0;
            long t = 0;
            foreach (var i in Overlay.Drawn)
            {
                if (i.Smr == null || IsBuilding(i)) continue;
                if (i.Parked) { parked++; continue; }
                n++;
                if (!i.Shown) continue;
                posed++;
                if (!i.Seen) continue;
                seen++;
                var m = i.Smr.sharedMesh;
                if (m != null) for (int s = 0; s < m.subMeshCount; s++) t += m.GetIndexCount(s) / 3;
            }

            string scans = "";
            if (Overlay.Scans > 0) scans = string.Create(CultureInfo.InvariantCulture, $"; whole scene looked through {Overlay.Scans}x, {Overlay.ScanObjects} objects, each time {Overlay.ScanFind * 1000.0 / System.Diagnostics.Stopwatch.Frequency / Overlay.Scans:0.0} ms to find them, {Overlay.ScanLook * 1000.0 / System.Diagnostics.Stopwatch.Frequency / Overlay.Scans:0.0} ms to look at them");
            if (Overlay.CorpseLooks > 0) scans += string.Create(CultureInfo.InvariantCulture, $"; corpses looked for {Overlay.CorpseLooks}x, {Overlay.CorpseFind * 1000.0 / System.Diagnostics.Stopwatch.Frequency / Overlay.CorpseLooks:0.0} ms each time, longest {Overlay.CorpseLongest * 1000.0 / System.Diagnostics.Stopwatch.Frequency:0.0}, {Overlay.CorpsesFound} hidden");
            return string.Create(CultureInfo.InvariantCulture, $"units of ours {n}, shown {posed}, on screen {seen} with {t} triangles, switched off by the game {parked}, bodies {Overlay.GhostCount}{scans}");
        }
    }
}
