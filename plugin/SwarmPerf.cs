using System;
using System.Collections.Generic;
using System.Globalization;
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
    ///   onscreen       no skinning and no bounds for models nobody sees (updateWhenOffscreen off, a fixed box round the model)
    ///   bones2 bones1  two joints or one a point instead of four                  nomotion    no motion vectors of their own
    ///   level=x        always the level x of models that have it (Levels.cs)      nodonor     the hidden donor's renderers switched off altogether
    ///   box            (log only) is the fixed box of "onscreen" large enough? Compared every frame with the bounds the engine takes from the points themselves
    ///   noscan         no look through the whole scene every 3 s                  nolook      the donor's renderers not looked through twice a second
    /// </summary>
    internal static class SwarmPerf
    {
        internal static bool Stock, Still, NoDonor, NoScan, NoLook, Changed;
        static bool _on, _hidden, _noShadow, _onScreen, _noMotion, _box;
        static SkinQuality _bones = SkinQuality.Auto;
        static int _stamp;
        static readonly List<Renderer> Off = new List<Renderer>();

        internal static void Set(string words)
        {
            bool was = Stock;
            Stock = Still = NoDonor = NoScan = NoLook = _hidden = _noShadow = _onScreen = _noMotion = _box = false;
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
                    case "bones2": _bones = SkinQuality.Bone2; break;
                    case "bones1": _bones = SkinQuality.Bone1; break;
                    case "nomotion": _noMotion = true; break;
                    case "box": _box = true; break;
                    case "nodonor": NoDonor = true; break;
                    case "noscan": NoScan = true; break;
                    case "nolook": NoLook = true; break;
                    default:
                        if (word.StartsWith("level=", StringComparison.Ordinal)) level = word.Substring(6);
                        else Plugin.Note("units: no such word: " + word);
                        break;
                }

            if (_looked > 0) Plugin.Note(string.Create(CultureInfo.InvariantCulture, $"units box: {_looked} poses looked at, {_beyond} stick out of the fixed box, at most {_most:0.000} m ({_worst}); least room {_spare:0.000} m"));
            _looked = _beyond = 0;
            _most = 0f;
            _spare = float.MaxValue;
            _worst = "none";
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

        static long _looked, _beyond;
        static float _most, _spare = float.MaxValue;
        static string _worst = "none";

        /// <summary>The model's rest pose with its own length to spare on every side: a Hormagaunt's leaps carry him 2 m out of the box that does for buildings (Lod.Box).</summary>
        static Bounds Roomy(TyrModel m)
        {
            var b = new Bounds((m.BMin + m.BMax) * 0.5f, m.BMax - m.BMin);
            b.Expand(2f * Math.Max(b.size.x, Math.Max(b.size.y, b.size.z)));
            return b;
        }

        /// <summary>How far the points of a pose stick out of the fixed box, in metres of the world.</summary>
        static void Fits(Instance i)
        {
            var r = i.Smr;
            if (r == null || !r.updateWhenOffscreen) return;
            var real = r.bounds;
            var b = Roomy(i.M);
            var m = r.rootBone.localToWorldMatrix;
            // what the engine culls by: the box turned into the world and then squared up again
            var c = m.MultiplyPoint3x4(b.center);
            var e = b.extents;
            var h = new Vector3(Math.Abs(m.m00) * e.x + Math.Abs(m.m01) * e.y + Math.Abs(m.m02) * e.z, Math.Abs(m.m10) * e.x + Math.Abs(m.m11) * e.y + Math.Abs(m.m12) * e.z,
                Math.Abs(m.m20) * e.x + Math.Abs(m.m21) * e.y + Math.Abs(m.m22) * e.z);
            var lo = real.min - (c - h);
            var hi = c + h - real.max;
            float room = Math.Min(Math.Min(lo.x, Math.Min(lo.y, lo.z)), Math.Min(hi.x, Math.Min(hi.y, hi.z)));
            _looked++;
            _spare = Math.Min(_spare, room);
            if (room >= 0f) return;
            _beyond++;
            if (-room <= _most) return;
            _most = -room;
            _worst = $"{i.Spec.Name} {i.State}{(i.Ghost ? " (body)" : "")}";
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
            r.updateWhenOffscreen = !_onScreen;
            if (_onScreen) r.localBounds = Roomy(i.M);
            if (!NoDonor || i.Ghost) return;
            foreach (var d in i.Hidden) if (d != null && d.enabled) { d.enabled = false; Off.Add(d); }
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
            Overlay.Scans = 0;
            Overlay.ScanFind = Overlay.ScanLook = 0;
            return string.Create(CultureInfo.InvariantCulture, $"units of ours {n}, shown {posed}, on screen {seen} with {t} triangles, switched off by the game {parked}, bodies {Overlay.GhostCount}{scans}");
        }
    }
}
