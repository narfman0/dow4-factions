using System;
using System.Collections.Generic;
using System.Text.Json;
using UnityEngine;
using UnityEngine.Playables;

namespace DoW4Factions
{
    /// <summary>
    /// A drop pod of a pack's own, from the sky on. In the game a pod is two objects, one after the other: "deploy_spm_droppod" falls, opens and lets the squad out (2.35 s), then the
    /// building "bdg_..._droppod_..." takes its place. mapping.json names a model for both ("units": "deploy_spm_droppod*" too), and that model has:
    ///
    ///   "drop": { "clip": clip, "at": [[seconds, share], ...], "ground": true }
    ///        clip = how it opens, by seconds since the pod came into sight: share 0 to 1 of the clip, straight lines between the points; the game's pod hits the ground at 0.17 s, the
    ///        squad gets out at 0.85 s. It goes on over the change of objects. Before the first point that share is shown: in the air.
    ///        ground = nothing falls and none of the game's smoke and fire is drawn: it opens where the pod would land (a gate). Without a clip it grows to its size between the first
    ///        point and the last.
    ///
    /// In the air the model hangs on the joint that carries the game's own pod, so it comes down with the trail of fire and into the dust. Looks only.
    /// </summary>
    internal sealed class DropSpec
    {
        public string Clip;
        public bool Ground;
        public float[] T, Share;
        public float End => T[T.Length - 1];

        internal static DropSpec Read(JsonElement v)
        {
            var r = new DropSpec { Clip = v.TryGetProperty("clip", out var c) ? c.GetString() : null, Ground = v.TryGetProperty("ground", out var g) && g.ValueKind == JsonValueKind.True };
            var at = v.GetProperty("at");
            int n = at.GetArrayLength();
            if (n == 0) throw new FormatException("\"drop\": \"at\" is empty");
            r.T = new float[n];
            r.Share = new float[n];
            for (int i = 0; i < n; i++)
            {
                r.T[i] = at[i][0].GetSingle();
                r.Share[i] = at[i][1].GetSingle();
                if (i > 0 && r.T[i] <= r.T[i - 1]) throw new FormatException("\"drop\": the seconds of \"at\" have to rise");
            }

            return r;
        }

        internal float At(float t)
        {
            if (t <= T[0]) return Share[0];
            for (int i = 1; i < T.Length; i++)
                if (t < T[i]) return Share[i - 1] + (Share[i] - Share[i - 1]) * (t - T[i - 1]) / (T[i] - T[i - 1]);
            return Share[Share.Length - 1];
        }
    }

    internal static class Pods
    {
        /// <summary>[Test] PodFalls: false = as up to 0.9.1, the game's own pod falls and ours stands there two seconds later.</summary>
        internal static bool On = true;

        const string Falling = "deploy_";
        // the joint that carries the game's pod down (clip SA_deployment), and how it lies on it once it has landed
        const string Joint = "root_JNT";
        static readonly Vector3 LandedAt = new Vector3(-0.005f, 0.562f, -0.014f);
        static readonly Quaternion LandedTurn = Quaternion.Euler(-3.931f, 14.143f, 3.335f);

        /// <summary>One pod on its way: where, whose, when it came into sight (Overlay time), and how our model stands.</summary>
        internal sealed class Landing
        {
            public int Entity, Slot;
            public ModelSpec Spec;
            public Vector3 At;
            public Quaternion Turn;
            public float Start;
            public PlayableDirector Clock;
            public int Pictures;
        }

        static readonly List<Landing> Landings = new List<Landing>();

        static bool _loaded;

        internal static void Reset()
        {
            Landings.Clear();
            _loaded = false;
        }

        /// <summary>The pods of the packs that play are loaded as a battle starts: a model is usually loaded when it is first seen, which takes longer than a pod falls.</summary>
        internal static void Load()
        {
            if (_loaded || !On || !Packs.AnySlots) return;
            _loaded = true;
            foreach (var p in Packs.All)
            {
                if (p.Slots.Count == 0) continue;
                foreach (var s in new List<ModelSpec>(p.Map.Models.Values))
                {
                    if (s.Drop == null) continue;
                    var at = System.Diagnostics.Stopwatch.StartNew();
                    var m = p.Map.Loaded(s.Name);
                    Plugin.Note($"pod: {p.Id}/{s.Name} {(m == null ? "is not built" : $"ready in {at.ElapsedMilliseconds} ms")}");
                }
            }
        }

        /// <summary>The object that falls, not the building that stands there afterwards.</summary>
        internal static bool Falls(Instance inst) => IsFalling(inst.Id) && inst.Spec.Drop != null;

        internal static bool IsFalling(string id) => id != null && id.StartsWith(Falling, StringComparison.Ordinal);

        /// <summary>The game's fire, smoke and dust stay around it: only its meshes are hidden.</summary>
        internal static bool KeepsSmoke(Instance inst) => Falls(inst) && !inst.Spec.Drop.Ground;

        /// <summary>An overlay has just been made: of a falling pod, or of the building a pod has turned into.</summary>
        internal static void Made(Instance inst)
        {
            var d = inst.Spec.Drop;
            if (d == null) return;
            var body = inst.Holder.transform;
            if (Falls(inst))
            {
                var l = new Landing { Entity = inst.Entity, Slot = inst.Slot, Spec = inst.Spec, At = inst.Root.position, Start = Overlay.Now, Clock = inst.Donor.GetComponent<PlayableDirector>() };
                l.Turn = body.rotation;
                var joint = d.Ground ? null : inst.Root.Find(Joint);
                if (joint != null)
                {
                    // where it has landed it stands as it stands on the building: upright, in the middle
                    var back = Quaternion.Inverse(LandedTurn);
                    body.SetParent(joint, false);
                    body.localPosition = back * (new Vector3(0f, inst.Spec.Lift, 0f) - LandedAt);
                    body.localRotation = back * Quaternion.Euler(0f, Stages.Yaw(inst), 0f);
                }

                Landings.RemoveAll(x => Overlay.Now - x.Start > 20f);
                Landings.Add(l);
                inst.Landing = l;
                inst.Holder.SetActive(false);       // the joint gets its place in the sky later in this frame: shown from the next one on
                inst.Shown = false;
                inst.NextVis = Overlay.Now + 0.001f;
                Plugin.Note($"pod: {inst.Spec.Name} e{inst.Entity} slot {inst.Slot} {(d.Ground ? "opens on the ground" : joint != null ? "falls on the game's joint" : "has no joint to fall on")} at {inst.Root.position}, game's clock {(l.Clock == null ? "none" : l.Clock.time.ToString("0.00"))}");
                return;
            }

            foreach (var l in Landings)
            {
                var off = l.At - inst.Root.position;
                float t = Overlay.Now - l.Start;
                if (l.Slot != inst.Slot || t > 5f || !ReferenceEquals(l.Spec, inst.Spec) || off.x * off.x + off.z * off.z > 1f) continue;
                inst.Landing = l;
                float turned = Quaternion.Angle(l.Turn, body.rotation);
                body.rotation = l.Turn;
                Landings.Remove(l);
                Plugin.Note(FormattableString.Invariant($"pod: {inst.Spec.Name} e{l.Entity} is now {inst.Id} e{inst.Entity}, {t:0.00} s after it came, {l.Pictures} pictures, {off.magnitude:0.00} m off, turned by {turned:0} degrees"));
                return;
            }
        }

        /// <summary>A pod in the air is drawn whether or not the game has its own meshes switched on already.</summary>
        internal static bool Always(Instance inst) => Falls(inst);

        /// <summary>Clip and time while a pod comes down and opens; null = the usual way.</summary>
        internal static Clip Pose(Instance inst, out float t)
        {
            t = 0f;
            var l = inst.Landing;
            var d = inst.Spec.Drop;
            if (Falls(inst) && l.Clock != null && l.Clock.time > 0.0) l.Start = Overlay.Now - (float)l.Clock.time;
            l.Pictures++;
            float s = Overlay.Now - l.Start;
            if (s > d.End && !Falls(inst)) inst.Landing = null;
            var clip = d.Clip != null && inst.M.Clips.TryGetValue(d.Clip, out var c) ? c : null;
            float share = d.At(s);
            if (clip != null)
            {
                t = share * clip.Length;
                return clip;
            }

            if (!d.Ground) return null;
            float size = (inst.M.Height > 0.01f ? inst.Height / inst.M.Height : 1f) * Mathf.Max(0.01f, share * share * (3f - 2f * share));
            inst.Holder.transform.localScale = new Vector3(size, size, size);
            return null;
        }
    }
}
