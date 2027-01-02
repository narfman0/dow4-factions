using System;
using System.Collections.Generic;
using KingArt.Entities.Components;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] DonorWatch): is the donor's own look ever drawn where a pack model belongs? Every object the game hands to
    /// an entity of a pack slot is looked at in each frame, after everything has moved and right before it is drawn: active, and
    /// one of its own meshes neither switched off nor hidden. Each such time is logged with its length, the parts and what the
    /// overlay knew of the object, and how often objects were switched off and on again (left the view and came back), without
    /// which a clean result would say nothing. Pictures of the very frame: debug/donor_*.png, and debug/back_*.png of buildings
    /// that have just come back into view without a fault.
    /// </summary>
    internal static class DonorWatch
    {
        internal static bool On;

        sealed class Item
        {
            public GameObject Go;
            public EntityInfoComponent Info;
            public int Entity = -1, Frames;
            public bool Active, Mapped, Building, Falls;
            public float Since = -1f;
            public string Id = "", What = "";
            public int Collapse;
            public float CollapseAt;
            public float FallUntil = -1f;
            public int FallFrame;
            public string FallBefore;
            public int PodFrames, PodDonor, PodOurs;
            public readonly System.Text.StringBuilder PodAt = new System.Text.StringBuilder();
            public readonly System.Text.StringBuilder Ours = new System.Text.StringBuilder(), Donors = new System.Text.StringBuilder(), Fog = new System.Text.StringBuilder();
        }

        static readonly Dictionary<IntPtr, Item> Items = new Dictionary<IntPtr, Item>();
        static readonly List<IntPtr> Gone = new List<IntPtr>();
        static int _lates, _errors, _notes;
        static int _returns, _returnsB, _returnsLost, _shownB, _shownO, _framesB, _framesO;
        static float _longB, _longO, _next;

        internal static void Add(GameObject go)
        {
            if (!On || go == null || Items.ContainsKey(go.Pointer)) return;
            var info = go.GetComponent<EntityInfoComponent>();
            if (info != null) Items[go.Pointer] = new Item { Go = go, Info = info };
        }

        internal static void Install(HarmonyLib.Harmony h)
        {
            // (its "no context: return" jumps inside the bytes a hook moves: never taken once the game runs, and only a test hooks it)
            var upd = Type.GetType("KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour, KingArt.GameCore.Internal", false);
            if (On && upd != null) Plugin.Hook(h, upd, "LateUpdate", typeof(DonorWatch), postfix: nameof(Late));
        }

        /// <summary>After Overlay.Tick. Looks itself only while the late update has not been seen to work.</summary>
        internal static void Tick()
        {
            if (!On) return;
            if (_lates == 0) Look();
            if (Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 20f;
            Plugin.Note($"donor watch: {Items.Count} objects, came back into view {_returns} (buildings {_returnsB}, of these lost to their player {_returnsLost}), parts hidden again {Overlay.CrewsHidden}, looked before drawing {_lates}; donor shown: " +
                        $"buildings {_shownB} times, {_framesB} frames, longest {_longB:0.00} s; others {_shownO} times, {_framesO} frames, longest {_longO:0.00} s");
        }

        /// <summary>ApplicationUpdateBehaviour.LateUpdate postfix: all of the game's late updates are through.</summary>
        public static void Late()
        {
            if (Lobby.CurrentGame == null || !Packs.AnySlots) return;
            _lates++;
            Look();
        }

        static int _pictures, _backs, _collapses;

        /// <summary>The game's own picture of this frame, when the object is in it and not at its edge.</summary>
        static bool Picture(GameObject go, string name)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            var v = cam.WorldToViewportPoint(go.transform.position);
            if (v.z < 1f || v.x < 0.05f || v.x > 0.95f || v.y < 0.1f || v.y > 0.95f) return false;
            ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, name + ".png"));
            Plugin.Note($"donor watch: picture {name}.png, game frame {Time.frameCount}, the object is at {v.x:0.00} from the left, {1f - v.y:0.00} from the top");
            return true;
        }

        internal static void Clear()
        {
            Items.Clear();
            LastDrawn.Clear();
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
                        Pod(it);
                        Gone.Add(kv.Key);
                        continue;
                    }

                    int e = it.Info.EntityId;
                    if (e != it.Entity)
                    {
                        End(it, now);
                        Pod(it);
                        it.Entity = e;
                        it.Collapse = 0;
                        it.CollapseAt = 0f;
                        it.Active = false;
                        it.Falls = false;
                        it.Id = Overlay.Ident(it.Go, it.Info) ?? "";
                        it.Building = it.Id.StartsWith("bdg_", StringComparison.Ordinal);
                        it.Mapped = e >= 0 && it.Id.Length > 0 && (Packs.ForSlot(Overlay.SlotOf(e)) ?? (Overlay.IsPackBuilding(it.Id) ? Packs.OfKey(it.Id) : null))?.Map.For(it.Id) != null;
                        if (it.Go.activeInHierarchy) it.Active = true;
                    }

                    bool active = it.Go.activeInHierarchy;
                    if (active != it.Falls && it.Go.name.Contains("destruction"))
                    {
                        it.Falls = active;
                        if (active) Swapped(it);
                    }

                    if (it.Building && it.Mapped) Falling(it, active, now);

                    if (!it.Mapped) continue;
                    bool back = active && !it.Active;
                    if (back) _returns++;
                    if (back && it.Building)
                    {
                        _returnsB++;
                        if (Packs.ForSlot(Overlay.SlotOf(e)) == null) _returnsLost++;
                    }

                    it.Active = active;
                    if (!active) Pod(it);
                    if (active && Pods.IsFalling(it.Id))
                    {
                        Parts.Clear();
                        it.PodFrames++;
                        if (Drawn(it.Go)) it.PodDonor++;
                        if (Overlay.Of(it.Go.Pointer) is { } pod && pod.Smr != null && pod.Smr.gameObject.activeInHierarchy && !pod.Smr.forceRenderingOff)
                        {
                            it.PodOurs++;
                            if (it.PodAt.Length < 400) it.PodAt.Append(FormattableString.Invariant($" {pod.Holder.transform.position.y - pod.Root.position.y:0.0}"));
                        }
                    }

                    if (active && it.Building && it.Collapse < 4 && it.Go.name.Contains("destruction"))
                    {
                        // a destroyed building: a picture of the very frame its collapse takes the standing one's place, then three more
                        if (now >= it.CollapseAt && _collapses < 60)
                        {
                            if (Picture(it.Go, $"collapse_{e}_{it.Collapse}_{it.Id}")) _collapses++;
                            it.CollapseAt = now + (it.Collapse++ == 0 ? 0.1f : 0.35f);
                        }
                    }

                    Parts.Clear();
                    if (active && Drawn(it.Go))
                    {
                        if (it.Since < 0f)
                        {
                            it.Since = now;
                            it.Frames = 0;
                            it.What = $"{(back ? "just back in view, " : "")}{Parts.Count} parts [{string.Join(" | ", Parts.GetRange(0, Math.Min(3, Parts.Count)))}], {Overlay.Known(it.Go.Pointer, Parts0)}, slot {Overlay.SlotOf(e)}";
                            if (_pictures < 24 && Picture(it.Go, $"donor_{_pictures:00}_{it.Id}")) _pictures++;
                        }

                        it.Frames++;
                    }
                    else
                    {
                        End(it, now);
                        if (back && it.Building && _backs < 24 && Picture(it.Go, $"back_{_backs:00}_{it.Id}")) _backs++;
                    }
                }
                catch (Exception ex)
                {
                    if (_errors++ < 5) Plugin.Note("donor watch: " + ex.Message);
                }
            }

            foreach (var k in Gone) Items.Remove(k);
        }

        /// <summary>By entity: the game's frame in which our model of a building was last drawn, on whichever object.</summary>
        static readonly Dictionary<int, int> LastDrawn = new Dictionary<int, int>();

        /// <summary>The first half second of a collapse, frame by frame: is our model drawn, are the donor's meshes switched on, is it in fog? One line at the end.</summary>
        static void Falling(Item it, bool active, float now)
        {
            var inst = active ? Overlay.Of(it.Go.Pointer) : null;
            bool ours = inst != null && inst.Smr != null && inst.Smr.enabled && !inst.Smr.forceRenderingOff && inst.Smr.gameObject.activeInHierarchy;
            if (it.FallUntil >= 0f)
            {
                it.Ours.Append(!active ? '-' : ours ? '1' : '0');
                it.Donors.Append(inst == null ? '-' : Overlay.MeshesOn(inst) ? '1' : '0');
                it.Fog.Append(Overlay.InFog(it.Entity));
                if (now >= it.FallUntil || !active)
                {
                    it.FallUntil = -1f;
                    Plugin.Note($"donor watch: {it.Id} e{it.Entity} falls: from game frame {it.FallFrame} on, {it.Ours.Length} frames: our model drawn {it.Ours}, donor's meshes on {it.Donors}, fog {it.Fog}; the standing one: {it.FallBefore}");
                }
            }

            if (ours) LastDrawn[it.Entity] = Time.frameCount;
        }

        /// <summary>A drop pod is through: in how many of its frames the game's own was drawn, in how many ours, and how high above the ground that was.</summary>
        static void Pod(Item it)
        {
            if (it.PodFrames > 0)
                Plugin.Note($"donor watch: pod {it.Id} e{it.Entity}: {it.PodFrames} frames, the game's own drawn in {it.PodDonor}, ours in {it.PodOurs}, its height over the ground in m:{it.PodAt}");
            it.PodFrames = it.PodDonor = it.PodOurs = 0;
            it.PodAt.Clear();
        }

        static int _swaps;

        /// <summary>A collapse has just taken the place of a standing building: what is drawn of the donor in this very frame, and the film picture taken in it.</summary>
        static void Swapped(Item it)
        {
            if (_swaps++ >= 100) return;
            it.FallUntil = Time.unscaledTime + 0.5f;
            it.FallFrame = Time.frameCount;
            it.FallBefore = $"overlay {Overlay.Of(it.Go.Pointer)?.Stood ?? "?"}, last drawn in game frame {(LastDrawn.TryGetValue(it.Entity, out int f) ? f.ToString() : "none")}";
            it.Ours.Clear();
            it.Donors.Clear();
            it.Fog.Clear();
            Parts.Clear();
            bool drawn = Drawn(it.Go);
            int meshes = 0, off = 0, hidden = 0;
            foreach (var r in it.Go.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || (r.TryCast<SkinnedMeshRenderer>() == null && r.TryCast<MeshRenderer>() == null)) continue;
                meshes++;
                if (!r.enabled || !r.gameObject.activeInHierarchy) off++;
                if (r.forceRenderingOff) hidden++;
            }

            Plugin.Note($"donor watch: collapse of {it.Id} e{it.Entity} first there in game frame {Time.frameCount}, {(it.Mapped ? "a pack's" : "NOT a pack's")}, donor {(drawn ? $"DRAWN ({Parts.Count} parts)" : "not drawn")} ({meshes} meshes, {off} switched off by the game, {hidden} hidden by us), " +
                        $"film picture of this frame: {(UnitFilm.LastPictureFrame == Time.frameCount ? UnitFilm.LastPicture : "none")}");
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

            if (_notes++ < 600) Plugin.Note($"donor watch: {it.Id} e{it.Entity} '{(it.Go == null ? "-" : it.Go.name)}' showed the donor for {len:0.00} s, {it.Frames} frames: {it.What}");
        }

        static readonly List<string> Parts = new List<string>();
        static Renderer Parts0;

        static bool Drawn(GameObject go)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>(false))
            {
                if (r == null || !r.enabled || r.forceRenderingOff) continue;
                if (r.TryCast<SkinnedMeshRenderer>() == null && r.TryCast<MeshRenderer>() == null) continue;
                var n = r.gameObject.name;
                if (n == "fac_skin" || n.IndexOf("Invisible", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                if (r.bounds.size.sqrMagnitude <= 0.01f) continue;
                if (Parts.Count == 0) Parts0 = r;
                Parts.Add(SyncMoves.Trail(r.transform));
            }

            return Parts.Count > 0;
        }
    }
}
