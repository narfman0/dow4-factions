using System;
using System.Collections.Generic;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] EffectWatch = metres): during a UnitFilm every particle effect that starts within that distance of the filmed
    /// unit is named in the log with the time in the scene and its place in the scene tree, so that a flash seen in a film
    /// can be given to its owner. Slow (it asks for every effect in the scene): test use only.
    /// </summary>
    internal static class EffectWatch
    {
        internal static float Radius;
        static readonly HashSet<int> Playing = new HashSet<int>();
        static float _next;
        static int _notes;

        internal static void Tick(float scene, Vector3 at)
        {
            if (Radius <= 0f || Time.unscaledTime < _next || _notes > 3000) return;
            _next = Time.unscaledTime + 0.05f;
            foreach (var p in UnityEngine.Object.FindObjectsOfType<ParticleSystem>())
                if (p != null) See(scene, at, p.transform, p.GetInstanceID(), p.isPlaying && p.particleCount > 0, "particles", p.particleCount);
            foreach (var v in UnityEngine.Object.FindObjectsOfType<UnityEngine.VFX.VisualEffect>())
                if (v != null) See(scene, at, v.transform, v.GetInstanceID(), v.enabled && v.aliveParticleCount > 0, "vfx " + v.visualEffectAsset?.name, v.aliveParticleCount);
        }

        static void See(float scene, Vector3 at, Transform t, int id, bool on, string kind, int count)
        {
            if (!on)
            {
                Playing.Remove(id);
                return;
            }

            float d = Vector3.Distance(t.position, at);
            if (d > Radius || !Playing.Add(id)) return;
            var path = t.name;
            int n = 0;
            for (var u = t.parent; u != null && n < 6; u = u.parent, n++) path = u.name + "/" + path;
            _notes++;
            Plugin.Note($"effect starts {scene:0.00}s {d:0.0} m away: {kind} x{count} at {t.position}: {path}");
        }
    }
}
