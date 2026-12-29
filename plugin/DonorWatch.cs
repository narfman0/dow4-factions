using System;
using System.Collections.Generic;
using KingArt.Entities.Components;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] DonorWatch): is the donor's own look ever drawn where a pack model belongs? Every object the game hands to
    /// an entity of a pack slot is looked at in each frame, right before it is drawn: active, and one of its own meshes neither
    /// switched off nor hidden. Each such time is logged with its length, and how often objects were switched off and on again
    /// (left the view and came back), without which a clean result would say nothing.
    /// </summary>
    internal static class DonorWatch
    {
        internal static bool On;

        sealed class Item
        {
            public GameObject Go;
            public EntityInfoComponent Info;
            public int Entity = -1, Frames;
            public bool Active, Mapped, Building;
            public float Since = -1f;
            public string Id = "";
        }

        static readonly Dictionary<IntPtr, Item> Items = new Dictionary<IntPtr, Item>();
        static readonly List<IntPtr> Gone = new List<IntPtr>();
        static bool _installed;
        static int _renders, _errors, _notes;
        static int _returns, _shownB, _shownO, _framesB, _framesO;
        static float _longB, _longO, _next;

        internal static void Add(GameObject go)
        {
            if (!On || go == null || Items.ContainsKey(go.Pointer)) return;
            var info = go.GetComponent<EntityInfoComponent>();
            if (info != null) Items[go.Pointer] = new Item { Go = go, Info = info };
        }

        /// <summary>After Overlay.Tick. Looks itself only while the before-render event has not been seen to work.</summary>
        internal static void Tick()
        {
            if (!On) return;
            if (!_installed)
            {
                _installed = true;
                try
                {
                    Application.add_onBeforeRender((UnityEngine.Events.UnityAction)(Action)Render);
                }
                catch (Exception e)
                {
                    Plugin.Note("donor watch: no before-render event (" + e.Message + "), looking in the update instead");
                }
            }

            if (_renders == 0) Look();
            if (Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 20f;
            Plugin.Note($"donor watch: {Items.Count} objects, came back into view {_returns}, looked before render {_renders}; donor shown: " +
                        $"buildings {_shownB} times, {_framesB} frames, longest {_longB:0.00} s; others {_shownO} times, {_framesO} frames, longest {_longO:0.00} s");
        }

        static void Render()
        {
            _renders++;
            Look();
        }

        internal static void Clear()
        {
            Items.Clear();
        }

        static void Look()
        {
            float now = Time.unscaledTime;
            Gone.Clear();
            foreach (var kv in Items)
            {
                var it = kv.Value;
                try
                {
                    if (it.Go == null || it.Info == null)
                    {
                        End(it, now);
                        Gone.Add(kv.Key);
                        continue;
                    }

                    int e = it.Info.EntityId;
                    if (e != it.Entity)
                    {
                        End(it, now);
                        it.Entity = e;
                        it.Active = false;
                        it.Id = Overlay.Ident(it.Go, it.Info) ?? "";
                        it.Building = it.Id.StartsWith("bdg_", StringComparison.Ordinal);
                        it.Mapped = e >= 0 && it.Id.Length > 0 && Packs.ForSlot(Overlay.SlotOf(e))?.Map.For(it.Id) != null;
                        if (it.Go.activeInHierarchy) it.Active = true;
                    }

                    if (!it.Mapped) continue;
                    bool active = it.Go.activeInHierarchy;
                    if (active && !it.Active) _returns++;
                    it.Active = active;
                    if (active && Drawn(it.Go))
                    {
                        if (it.Since < 0f)
                        {
                            it.Since = now;
                            it.Frames = 0;
                        }

                        it.Frames++;
                    }
                    else End(it, now);
                }
                catch (Exception ex)
                {
                    if (_errors++ < 5) Plugin.Note("donor watch: " + ex.Message);
                }
            }

            foreach (var k in Gone) Items.Remove(k);
        }

        static void End(Item it, float now)
        {
            if (it.Since < 0f) return;
            float len = now - it.Since;
            it.Since = -1f;
            if (it.Building)
            {
                _shownB++;
                _framesB += it.Frames;
                _longB = Math.Max(_longB, len);
            }
            else
            {
                _shownO++;
                _framesO += it.Frames;
                _longO = Math.Max(_longO, len);
            }

            if (_notes++ < 400) Plugin.Note($"donor watch: {it.Id} e{it.Entity} '{(it.Go == null ? "-" : it.Go.name)}' showed the donor for {len:0.00} s, {it.Frames} frames");
        }

        static bool Drawn(GameObject go)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>(false))
            {
                if (r == null || !r.enabled || r.forceRenderingOff) continue;
                if (r.TryCast<SkinnedMeshRenderer>() == null && r.TryCast<MeshRenderer>() == null) continue;
                var n = r.gameObject.name;
                if (n == "fac_skin" || n.IndexOf("Invisible", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                if (r.bounds.size.sqrMagnitude > 0.01f) return true;
            }

            return false;
        }
    }
}
