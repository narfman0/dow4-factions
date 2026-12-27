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
                    Plugin.Note($"painter: {p.Id}/{spec.Name} stands on the stage, height {_inst.Height:0.0}");
                }

                var now = Time.realtimeSinceStartup;
                bool hide = now >= _nextHide;
                if (hide) _nextHide = now + 0.25f;
                Overlay.StandTick(_inst, dt, hide);
                if (now < _nextColours) return;
                _nextColours = now + 0.12f;
                var d = vm._workingScheme;
                if (d == null) return;
                var c = Painter.ColoursOf(d);
                var hex = Paint.Hex(c);
                if (hex == _colours) return;
                var mats = Paint.Live(_inst.M, p, c, out var pic);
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
