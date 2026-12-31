using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>Test ([Test] SyncFilm = number of films): films killing and dying moves of pack units from the side, debug/film_NN_fff.jpg.</summary>
    internal static class SyncFilm
    {
        internal static int Max;
        internal static bool DeathsOnly;
        /// <summary>[Test] SyncFilmOf: model names; every blow of these in a paired move is filmed, and nothing else.</summary>
        internal static readonly HashSet<string> Of = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        internal static float Step = 1f / 15f, Length = 3.2f;
        static readonly Dictionary<string, int> Seen = new Dictionary<string, int>();
        static SyncPlay _subject;
        static Instance _inst;
        static int _n, _f;
        static float _t, _next, _rest;
        static int _kills, _deaths;
        static bool _dies;
        internal static bool Busy => _subject != null;
        static Vector3 _dir;
        static GameObject _go;
        static Camera _cam;
        static RenderTexture _rt;

        internal static void Offer(SyncPlay p)
        {
            if (_subject != null || _n >= Max || _rest > 0f || p.Inst == null || !p.Inst.Shown || p.Inst.Root == null) return;
            bool dies = p.Die == KingArt.combatdirectordata.CanDieType.Dying;
            if (Of.Count > 0)
            {
                if (dies || !p.Strike || !Of.Contains(p.Inst.Spec.Name)) return;
                // three of a kind are enough: "1vs1" and "1vs2" are real pairs, the rest are swings at nobody in particular
                var kind = p.Inst.Spec.Name + "/" + p.Action;
                Seen.TryGetValue(kind, out int seen);
                if (seen >= (p.Action.Contains("vs") ? 3 : 1)) return;
                Seen[kind] = seen + 1;
            }
            else if (DeathsOnly ? !dies : dies ? _deaths >= (Max + 1) / 2 : _kills >= Max / 2) return;
            _dies = dies;
            if (dies) _deaths++;
            else _kills++;
            _subject = p;
            _inst = p.Inst;
            _n++;
            _f = 0;
            _t = _next = 0f;
            var r = _inst.Root;
            _dir = ((_n & 1) == 0 ? r.right : -r.right) + r.forward * 0.35f;
            _dir.y = 0f;
            _dir = _dir.normalized;
            Plugin.Note($"film {_n:00}: {_inst.Spec.Name} e{_inst.Entity} {p.Action} ({p.Die})");
        }

        /// <summary>A unit has just died in a move. This goes before a film of one that may die but is still alive.</summary>
        internal static void Died(SyncPlay p)
        {
            if (_deaths >= Max || p.Inst?.Holder == null || Of.Count > 0) return;
            if (_subject != null)
            {
                if (ReferenceEquals(_subject, p) || _inst.Ghost || !_dies) return; // a film of a kill is finished first
                foreach (var f in Directory.GetFiles(Plugin.DebugDir, $"film_{_n:00}_*.jpg")) File.Delete(f);
                _n--;
                _deaths--;
            }
            else if (_n >= Max) return;

            _subject = p;
            _inst = p.Inst;
            _dies = true;
            _deaths++;
            _n++;
            _f = 0;
            _t = _next = 0f;
            _dir = p.Rot * new Vector3((_n & 1) == 0 ? 1f : -1f, 0f, 0.35f);
            _dir.y = 0f;
            _dir = _dir.normalized;
            Plugin.Note($"film {_n:00}: {_inst.Spec.Name} e{_inst.Entity} {p.Action} (dead)");
        }

        internal static void Tick(float dt)
        {
            _rest -= dt;
            if (_subject == null) return;
            try
            {
                _t += dt;
                if (_t > Length || _inst.Holder == null)
                {
                    // a "dying" move only says that the model may die in it: without a death the film is thrown away
                    if (_dies && !_inst.Ghost)
                    {
                        foreach (var f in Directory.GetFiles(Plugin.DebugDir, $"film_{_n:00}_*.jpg")) File.Delete(f);
                        _n--;
                        _deaths--;
                    }

                    _subject = null;
                    _rest = _dies ? 0.2f : 2f;
                    return;
                }

                if (_t < _next) return;
                _next += Step;
                Shoot();
            }
            catch (Exception e)
            {
                Plugin.Note("film failed: " + e);
                _subject = null;
                Max = 0;
            }
        }

        static void Shoot()
        {
            if (_cam == null)
            {
                _go = new GameObject("fac_film_cam");
                UnityEngine.Object.DontDestroyOnLoad(_go);
                _cam = _go.AddComponent<Camera>();
                _cam.enabled = false;
                _cam.fieldOfView = 32f;
                _cam.nearClipPlane = 0.1f;
                _cam.farClipPlane = 600f;
                _rt = new RenderTexture(960, 600, 24, RenderTextureFormat.ARGB32);
                _rt.Create();
                _cam.targetTexture = _rt;
                Overlay.SharpPhotoCamera(_go);
            }

            if (Camera.main != null) _cam.cullingMask = Camera.main.cullingMask;
            float big = Math.Max(1f, _inst.Height / 3.5f); // a tall one fills the picture otherwise
            var at = _inst.Holder.transform.position + Vector3.up * 1.1f * big;
            _cam.transform.position = at + (_dir * 7.5f + Vector3.up * 2.4f) * big;
            _cam.transform.LookAt(at);
            OutlineOff.Render(_cam);
            var pj = _inst.Joints[0].position;
            var hp = _inst.Holder.transform.position;
            Plugin.Note($"film {_n:00}/{_f:000} t {(_inst.Ghost ? _inst.T : _subject.T):0.00} of {(_inst.Sync == null ? "-" : _inst.Sync.Clip.Name)}: donor {(_inst.Root == null ? "-" : _inst.Root.position.ToString("F2"))} holder {hp.ToString("F2")} body off {new Vector2(pj.x - hp.x, pj.z - hp.z).magnitude:0.00}, cam at {_cam.transform.position.ToString("F1")}{(_inst.Ghost ? $", ghost, corpse {(_subject.Corpse == null ? "-" : _subject.Corpse.transform.position.ToString("F2"))} fresh {_subject.Fresh}" : "")}");
            var prev = RenderTexture.active;
            RenderTexture.active = _rt;
            var tex = new Texture2D(_rt.width, _rt.height, TextureFormat.RGB24, false);
            tex.ReadPixels(new Rect(0, 0, _rt.width, _rt.height), 0, 0);
            tex.Apply();
            RenderTexture.active = prev;
            File.WriteAllBytes(Path.Combine(Plugin.DebugDir, $"film_{_n:00}_{_inst.Spec.Name}_{_f++:000}.jpg"), ImageConversion.EncodeToJPG(tex, 88));
            UnityEngine.Object.Destroy(tex);
        }
    }
}
