using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] GroupShot = "model,model,..."): one picture of several models of the spawn slot together (a commander, a
    /// unit and a building), taken from headings on an arc in front of them: debug/group_NN_[heading].png, 1920x1080.
    /// They come from SpawnUnits and SpawnStructures; the slot has no skirmish AI, so they stay where they are put.
    /// Map x = world x, map y = - world z; heading 0 = the camera stands south (at larger map y).
    /// </summary>
    internal static class GroupShot
    {
        internal static string[] Models = Array.Empty<string>();
        internal static float First = 14f, Every = 2.5f, Distance = 1f, Pitch = 16f, Heading;
        internal static bool On => Models.Length > 0;
        static readonly float[] Headings = { 0f, -8f, 8f, -16f, 16f, 0f, -8f, 8f };
        static int _n;
        static float _next;
        static bool _looked;
        static GameObject _go;
        static Camera _cam;
        static RenderTexture _rt;

        internal static void Reset()
        {
            _n = 0;
            _next = 0f;
            _looked = false;
        }

        internal static void Tick(float t)
        {
            if (!On || _n >= Headings.Length) return;
            if (!_looked && SpawnTest.UnitPositions.Count > 0)
            {
                // the game only makes puppets for what its own camera sees
                _looked = true;
                SpawnTest.Look(SpawnTest.UnitPositions[0].x, SpawnTest.UnitPositions[0].y);
            }

            if (t < First || t < _next) return;
            _next = t + Every;
            try
            {
                Shoot();
            }
            catch (Exception e)
            {
                Plugin.Note("group shot failed: " + e);
                _n = Headings.Length;
            }
        }

        static void Shoot()
        {
            var seen = new List<Instance>();
            var missing = new List<string>();
            foreach (var m in Models)
            {
                int had = seen.Count;
                foreach (var i in Overlay.All)
                    if (i.Slot == SpawnTest.Slot && i.Holder != null && i.Shown && !i.Ghost && i.Spec.Name == m) seen.Add(i);
                if (seen.Count == had) missing.Add(m);
            }

            float heading = Heading + Headings[_n++];
            if (seen.Count == 0)
            {
                Plugin.Note("group shot: none of the models is drawn");
                return;
            }

            var name = $"group_{_n:00}_{heading:+0;-0;0}";
            var file = Take(seen, heading, Distance, Pitch, name);
            Plugin.Note($"group shot {file}{(missing.Count > 0 ? "; NOT DRAWN: " + string.Join(" ", missing) : "")}");
        }

        /// <summary>One picture of these models together from a heading: debug/[name].png. Returns what it shows, for the log.</summary>
        internal static string Take(List<Instance> seen, float heading, float distance, float pitch, string name)
        {
            // the middle and the width of the group as the camera sees it
            var dir = Quaternion.Euler(0f, heading, 0f) * Vector3.back;
            var right = Vector3.Cross(Vector3.up, -dir);
            float x0 = 1e9f, x1 = -1e9f, top = 0f, floor = 1e9f, near = -1e9f;
            foreach (var i in seen)
            {
                var p = i.Holder.transform.position;
                float half = i.Height * 0.55f, x = Vector3.Dot(p, right);
                x0 = Math.Min(x0, x - half);
                x1 = Math.Max(x1, x + half);
                float up = Math.Max(0f, i.M.BMin.y * i.Height / Math.Max(0.01f, i.M.Height));   // some flyers are modelled in the air
                floor = Math.Min(floor, p.y + up);
                top = Math.Max(top, p.y + up + i.Height);
                near = Math.Max(near, Vector3.Dot(p, dir));
            }

            if (_cam == null)
            {
                _go = new GameObject("fac_group_cam");
                UnityEngine.Object.DontDestroyOnLoad(_go);
                _cam = _go.AddComponent<Camera>();
                _cam.enabled = false;
                _cam.fieldOfView = 30f;
                _cam.nearClipPlane = 0.1f;
                _cam.farClipPlane = 800f;
                _rt = new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32) { hideFlags = HideFlags.DontUnloadUnusedAsset };
                _rt.Create();
                _cam.targetTexture = _rt;
                Overlay.SharpPhotoCamera(_go);
            }

            if (Camera.main != null) _cam.cullingMask = Camera.main.cullingMask;
            float tan = Mathf.Tan(15f * Mathf.Deg2Rad);
            float dist = Math.Max((x1 - x0) * 0.5f / (tan * 16f / 9f), (top - floor) * 0.5f / tan) * 1.08f * distance;
            var mid = right * ((x0 + x1) * 0.5f) + dir * near;
            mid.y = floor + (top - floor) * 0.42f;
            var back = Quaternion.AngleAxis(pitch, right) * dir;
            if (back.y < 0f) back = Quaternion.AngleAxis(-pitch, right) * dir;
            _cam.transform.position = mid + back * dist;
            _cam.transform.LookAt(mid);

            // decals draw as white quads in a camera of our own
            var off = new List<Behaviour>();
            foreach (var d in UnityEngine.Object.FindObjectsOfType<UnityEngine.Rendering.HighDefinition.DecalProjector>())
                if (d != null && d.enabled) { d.enabled = false; off.Add(d); }
            var meshes = new List<Renderer>();
            foreach (var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>())
            {
                if (r == null || !r.enabled) continue;
                var m = r.sharedMaterial;
                if (m == null || m.shader == null || m.shader.name.IndexOf("Decal", StringComparison.OrdinalIgnoreCase) < 0) continue;
                r.enabled = false;
                meshes.Add(r);
            }

            try
            {
                OutlineOff.Render(_cam);
            }
            finally
            {
                foreach (var d in off) if (d != null) d.enabled = true;
                foreach (var r in meshes) if (r != null) r.enabled = true;
            }

            var prev = RenderTexture.active;
            RenderTexture.active = _rt;
            var tex = new Texture2D(1920, 1080, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, 1920, 1080), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            var png = ImageConversion.EncodeToPNG(tex);
            UnityEngine.Object.Destroy(tex);
            var file = name + ".png";
            File.WriteAllBytes(Path.Combine(Plugin.DebugDir, file), png);
            var parts = new List<string>();
            foreach (var i in seen) parts.Add($"{i.Spec.Name} {i.Holder.transform.position} h {i.Height:0.0} faces {(i.Root != null ? i.Root : i.Holder.transform).eulerAngles.y:0}");
            return $"{file}: {string.Join(", ", parts)}; camera {dist:0} m away";
        }
    }
}
