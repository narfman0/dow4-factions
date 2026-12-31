using System;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// The Army Painter's stage while a pack is chosen there: the donor's preview model is hidden and the pack's model stands
    /// in its place, in the colours of the scheme that is shown or being edited.
    /// </summary>
    internal static class Preview
    {
        static Instance _inst;
        static GameObject _go;
        static Material[] _mats;
        static Texture2D _pic;
        static string _colours = "";
        static float _nextColours, _nextHide;
        static int _errors, _faction = -1;
        static IntPtr _asked;
        static float _wrongSince = -1f;
        static float _dist, _least, _focus, _frameFrom, _frameUntil;
        static readonly System.Collections.Generic.List<Light> Lights = new System.Collections.Generic.List<Light>();
        static readonly System.Collections.Generic.List<UnityEngine.Rendering.HighDefinition.DecalProjector> Decals = new System.Collections.Generic.List<UnityEngine.Rendering.HighDefinition.DecalProjector>();

        /// <summary>What the model takes up as it stands: height over the ground, width across the picture, depth into it, and the
        /// same as a box on the screen. From the posed mesh: the renderer's own bounds are far too large for some models.</summary>
        internal static bool Measure(out float high, out float wide, out float deep, out Vector4 screen)
        {
            high = wide = deep = 0f;
            screen = default;
            var cam = Camera.main;
            if (_inst == null || _inst.Smr == null || cam == null) return false;
            var mesh = new Mesh();
            try
            {
                _inst.Smr.BakeMesh(mesh, true);
                var v = mesh.vertices;
                if (v == null || v.Length == 0) return false;
                var m = _inst.Smr.transform.localToWorldMatrix;
                Vector3 right = cam.transform.right, fwd = cam.transform.forward;
                fwd.y = 0f;
                fwd.Normalize();
                float ground = _go.transform.position.y;
                float r0 = 1e9f, r1 = -1e9f, f0 = 1e9f, f1 = -1e9f, top = -1e9f, x0 = 9f, x1 = -9f, y0 = 9f, y1 = -9f;
                int step = Math.Max(1, v.Length / 1500);
                for (int i = 0; i < v.Length; i += step)
                {
                    var w = m.MultiplyPoint3x4(v[i]);
                    float r = Vector3.Dot(w, right), f = Vector3.Dot(w, fwd);
                    r0 = Math.Min(r0, r); r1 = Math.Max(r1, r); f0 = Math.Min(f0, f); f1 = Math.Max(f1, f);
                    top = Math.Max(top, w.y);
                    var s = cam.WorldToViewportPoint(w);
                    x0 = Math.Min(x0, s.x); x1 = Math.Max(x1, s.x); y0 = Math.Min(y0, s.y); y1 = Math.Max(y1, s.y);
                }

                high = top - ground;
                wide = r1 - r0;
                deep = f1 - f0;
                screen = new Vector4(x0, x1, y0, y1);
                return high > 0.05f && high < 200f && wide < 200f;
            }
            finally
            {
                UnityEngine.Object.Destroy(mesh);
            }
        }

        /// <summary>
        /// The game frames a model when it loads another puppet. All models of a pack stand on one donor puppet, so it never does
        /// and the distance of the first would stay: frame it here, in the proportions the game's own configs have (a 2.3 m ranger
        /// 14.6 m away, a tank 25-32 m, buildings 36-98 m).
        /// </summary>
        static void Frame(Assets.Code.ArmyPainter.ArmyPainterSceneManager sm, KingArt.Data.ArmyPainterArchetypeConfig c, float now)
        {
            if (_frameFrom > 0f && now >= _frameFrom)
            {
                _frameFrom = 0f;
                if (!Measure(out var h, out var w, out var d, out _)) return;
                bool bld = _inst.Spec.Name.StartsWith("bld_", StringComparison.OrdinalIgnoreCase);
                _dist = Math.Max(bld ? 36f : 14f, Math.Max(h * (bld ? 4.6f : 5.2f), w * (bld ? 3.1f : 3.6f)) + d * 0.3f);
                if (bld) _dist = Math.Min(_dist, 125f);
                _least = _dist * (bld ? 0.45f : 0.7f);
                _focus = h * 0.55f;
                if (c != null)
                {
                    c.CameraDistance = _dist;
                    c.MinDistance = _least;
                    c.FocalPointHeight = _focus;
                }

                _frameUntil = now + 1.2f;   // a puppet just loaded is framed by the game once more, after its black screen
                Plugin.Note(FormattableString.Invariant($"painter: {_inst.Spec.Name} is {h:0.0} high {w:0.0} wide {d:0.0} deep: seen from {_dist:0} m"));
                sm.ResetZoomRange();
            }
            else if (_frameUntil <= 0f || now > _frameUntil || Math.Abs(sm._currentCameraDistance - _dist) < 0.05f && Math.Abs(sm._focalPointHeight - _focus) < 0.01f) return;

            sm._puppetMinDistance = _least;
            sm._focalPointHeight = _focus;
            sm.ApplyFraming(sm.GetCurrentFocalCenter(), _dist, sm._currentYawDeg, sm._currentFramingOffsetDeg);
        }

        /// <summary>Lamps and light patches of the hidden donor (a headquarters' red lights on the ground).</summary>
        static void LightsOff()
        {
            foreach (var l in _go.GetComponentsInChildren<Light>(true))
                if (l != null && l.enabled)
                {
                    l.enabled = false;
                    Lights.Add(l);
                }

            foreach (var d in _go.GetComponentsInChildren<UnityEngine.Rendering.HighDefinition.DecalProjector>(true))
                if (d != null && d.enabled)
                {
                    d.enabled = false;
                    Decals.Add(d);
                }
        }

        static void LightsOn()
        {
            foreach (var l in Lights)
                if (l != null) l.enabled = true;
            foreach (var d in Decals)
                if (d != null) d.enabled = true;
            Lights.Clear();
            Decals.Clear();
        }

        internal static Renderer Body => _inst == null ? null : _inst.Smr;
        internal static string Now => _inst == null ? "-" : _inst.Spec.Name + " " + _colours;

        static void DropPaint()
        {
            if (_mats != null && _inst != null)
                for (int i = 0; i < _mats.Length; i++)
                    if (_mats[i] != null && _mats[i].Pointer != _inst.M.Materials[i].Pointer) UnityEngine.Object.Destroy(_mats[i]);
            if (_pic != null) UnityEngine.Object.Destroy(_pic);
            _mats = null;
            _pic = null;
        }

        static void End()
        {
            if (_inst == null) return;
            DropPaint();
            LightsOn();
            _frameFrom = _frameUntil = 0f;
            if (_go != null) Overlay.StandEnd(_inst);
            _inst = null;
            _go = null;
            _colours = "";
        }

        static void Follow(Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel vm, Pack p)
        {
            // a faction opens on the first scheme by name: go to the one the army wears
            if (_faction != (int)p.Enum && !vm.InEditMode)
            {
                _faction = (int)p.Enum;
                var id = Painter.ActiveId(vm.ArmyPainterSchemeService, p);
                var row = vm.GetSchemeViewModel(id);
                if (row != null && vm.SelectedPreset?.SchemeData?.Identifier != id) vm.SelectedPreset = row;
            }

            // the scheme a pack's are built on is a donor's: not a name to show
            if (vm.ParentSchemeName != p.Name) vm.ParentSchemeName = p.Name;

            // All models of a pack stand on the same donor puppet, so the game sees no new model to load when another one
            // is picked, and keeps the old camera distance too: ask for it.
            KingArt.Data.ArmyPainterArchetypeConfig want = null;
            if (vm.SelectedModel == null || !vm._currentConfigDataDictionary.TryGetValue(vm.SelectedModel, out want) || want == null) return;
            var have = vm.CurrentArchetypeConfig;
            if (have != null && have.Pointer == want.Pointer)
            {
                _wrongSince = -1f;
                _asked = IntPtr.Zero;
                return;
            }

            var now = Time.realtimeSinceStartup;
            if (_wrongSince < 0f) _wrongSince = now;
            if (now < _wrongSince + 0.15f || _asked == want.Pointer) return;
            _asked = want.Pointer;
            vm._previewModelTask = vm.RefreshSubModel(true);
        }

        internal static void Tick(float dt)
        {
            if (Painter.Vm == null || _errors > 5) return;
            try
            {
                var vm = Painter.Vm;
                var model = Lobby.CurrentGame != null ? null : vm.ArmyPainterSceneManager?.Model;
                var t = model == null ? null : model.transform;
                if (t == null)
                {
                    End();
                    return;
                }

                var p = Packs.ForFaction(vm.CurrentFaction);
                if (p != null) Follow(vm, p);
                else _faction = -1;
                var spec = p == null ? null : Painter.SpecOf(vm.CurrentArchetypeConfig);
                if (spec != null) spec = p.Map.Loaded(spec.Name);
                var go = t.gameObject;
                if (_inst != null && (_go == null || _go.Pointer != go.Pointer || !ReferenceEquals(_inst.Spec, spec))) End();
                if (spec == null) return;
                if (_inst == null)
                {
                    _go = go;
                    _inst = Overlay.Stand(go, spec);
                    _nextColours = 0f;
                    _frameFrom = Time.realtimeSinceStartup + 0.1f;   // once it has its pose
                    Plugin.Note($"painter: {p.Id}/{spec.Name} stands on the stage, height {_inst.Height:0.0}");
                }

                var now = Time.realtimeSinceStartup;
                bool hide = now >= _nextHide;
                if (hide) _nextHide = now + 0.25f;
                if (hide) LightsOff();
                Overlay.StandTick(_inst, dt, hide);
                Frame(vm.ArmyPainterSceneManager, vm.CurrentArchetypeConfig, now);
                if (now < _nextColours) return;
                _nextColours = now + 0.12f;
                var d = vm._workingScheme;
                if (d == null) return;
                var c = Painter.ColoursOf(d);
                var hex = Paint.Hex(c);
                if (hex == _colours) return;
                var mats = Paint.Live(_inst.Spec, p, c, out var pic);
                _inst.Smr.sharedMaterials = mats ?? _inst.M.Materials;
                DropPaint();
                _mats = mats;
                _pic = pic;
                _colours = hex;
            }
            catch (Exception e)
            {
                _errors++;
                Plugin.Note("painter: preview: " + e);
            }
        }
    }
}
