using System;
using System.Collections.Generic;
using KingArt.Entities.Components;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] JumpWatch): what the game does with jump troops, its own ones too. Of every object with such a squad's name the height of the
    /// hips over the ground is read once a frame; the log gets each jump (seconds in the air, height, metres covered) and, from the start of a
    /// jump until 2.5 s after it, every change of the clip in the object's own animator with the hips' height at that moment. So a jump that ends early says
    /// what took its place, and whether the game's own Assault Intercessors do the same. Needs no pack in the battle.
    /// </summary>
    internal static unsafe class JumpWatch
    {
        internal static bool On;
        static readonly string[] Words = { "asintjumppack", "stormboy" };
        // ModelInstance._animator, WrappedAnimator._currentlyPlayedClipInstanceId (as in SyncMoves)
        const int OAnimator = 0x50, OClipId = 0x50;

        sealed class Item
        {
            public KingArt.Dow.Pool.ModelInstance Model;
            public GameObject Go;
            public EntityInfoComponent Info;
            public Transform Hips;
            public int Entity = -1, Clip;
            public bool Up;
            public float Since, Until = -1f, Top, Last, Stand = 1.4f;
            public Vector3 From;
            public string Clips = "";
        }

        static readonly Dictionary<IntPtr, Item> Items = new Dictionary<IntPtr, Item>();
        static readonly List<IntPtr> Gone = new List<IntPtr>();
        static int _notes, _errors;

        internal static void Add(KingArt.Dow.Pool.ModelInstance model, GameObject go)
        {
            if (Items.ContainsKey(go.Pointer)) return;
            if (!Array.Exists(Words, w => go.name.Contains(w, StringComparison.Ordinal))) return;
            var info = go.GetComponent<EntityInfoComponent>();
            if (info == null) return;
            foreach (var t in go.GetComponentsInChildren<Transform>(true))
                if (t.name == "root_JNT")
                {
                    Items[go.Pointer] = new Item { Model = model, Go = go, Info = info, Hips = t, Stand = go.name.Contains("stormboy", StringComparison.Ordinal) ? 0.9f : 1.42f };
                    return;
                }
        }

        static void Note(string s)
        {
            if (_notes++ < 3000) Plugin.Note("jump watch: " + s);
        }

        internal static void Tick()
        {
            if (!On) return;
            float now = Time.time;
            Gone.Clear();
            foreach (var kv in Items)
            {
                var it = kv.Value;
                try
                {
                    if (it.Go == null || it.Hips == null)
                    {
                        Gone.Add(kv.Key);
                        continue;
                    }

                    int e = it.Info.EntityId;
                    bool there = e >= 0 && it.Go.activeInHierarchy;
                    var at = it.Go.transform.position;
                    float over = there ? it.Hips.position.y - at.y - it.Stand : 0f;
                    string who = $"{it.Go.name} e{it.Entity}";
                    if (it.Up && (!there || e != it.Entity))
                    {
                        Note($"{who} GONE in the air after {now - it.Since:0.00} s at {it.Last:0.0} m: object {(it.Go.activeInHierarchy ? "now of e" + e : "switched off")}; clips {it.Clips}");
                        it.Up = false;
                        it.Until = -1f;
                    }

                    it.Entity = e;
                    if (!there) continue;
                    var wa = *(IntPtr*)((byte*)it.Model.Pointer + OAnimator);
                    int clip = wa == IntPtr.Zero ? 0 : *(int*)((byte*)wa + OClipId);
                    bool changed = clip != it.Clip;
                    it.Clip = clip;
                    string name = "";
                    if (changed && (it.Up || now < it.Until || over > 0.8f)) name = clip == 0 ? "none" : Resources.InstanceIDToObject(clip)?.name ?? "?";
                    if (!it.Up && over > 0.8f)
                    {
                        it.Up = true;
                        it.Since = now;
                        it.Top = 0f;
                        it.From = at;
                        if (name == "" && clip != 0) name = Resources.InstanceIDToObject(clip)?.name ?? "?";
                        it.Clips = name;
                        Note($"{who} slot {Overlay.SlotOf(e)} up, clip {name}");
                    }
                    else if (name != "")
                    {
                        it.Clips += " > " + name;
                        Note($"{who} {(it.Up ? $"{now - it.Since:0.00} s in the air" : "on the ground")}, hips {over:0.0} m up (last frame {it.Last:0.0}): clip now {name}");
                    }

                    if (it.Up)
                    {
                        it.Top = Math.Max(it.Top, over);
                        if (over <= 0.35f)
                        {
                            it.Up = false;
                            it.Until = now + 2.5f;
                            Note($"{who} DOWN after {now - it.Since:0.00} s, top {it.Top:0.0} m, {(at - it.From).magnitude:0.0} m on, in the frame before {it.Last:0.0} m up; clips {it.Clips}");
                        }
                    }

                    it.Last = over;
                }
                catch (Exception x)
                {
                    if (_errors++ < 5) Plugin.Note("jump watch: " + x.Message);
                }
            }

            foreach (var k in Gone) Items.Remove(k);
        }
    }
}
