using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace DoW4Factions
{
    /// <summary>
    /// Test pictures without the flat blue and red shapes: the game draws units behind scenery through walls ("Outline..." custom
    /// passes), and its idea of "behind" counts scenery that a low test camera does not even show. Render() switches those passes
    /// off for one picture of a test camera only; the game's own picture keeps them. [Test] FilmOutline=true = as the game draws it.
    /// </summary>
    internal static class OutlineOff
    {
        internal static bool Keep;
        static readonly List<CustomPassVolume> Volumes = new List<CustomPassVolume>();
        static float _next = -1f;
        static bool _told;

        internal static void Render(Camera cam)
        {
            if (Keep) { cam.Render(); return; }
            var off = new List<CustomPass>();
            try
            {
                if (Time.unscaledTime >= _next)
                {
                    _next = Time.unscaledTime + 5f;
                    Volumes.Clear();
                    foreach (var v in UnityEngine.Object.FindObjectsOfType<CustomPassVolume>(false))
                        if (v != null && v.name.StartsWith("Outline", StringComparison.Ordinal)) Volumes.Add(v);
                    if (!_told) { _told = true; Plugin.Note("test pictures: " + Volumes.Count + " outline volumes are off while they are drawn"); }
                }
                foreach (var v in Volumes)
                {
                    if (v == null) continue;
                    for (int i = 0; i < v.customPasses.Count; i++)
                    {
                        var p = v.customPasses[i];
                        if (p != null && p.enabled) { p.enabled = false; off.Add(p); }
                    }
                }
                cam.Render();
            }
            finally
            {
                foreach (var p in off) p.enabled = true;
            }
        }
    }
}
