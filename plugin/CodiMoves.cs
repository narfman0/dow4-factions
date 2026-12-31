using System;
using System.Collections.Generic;
using Assets.Code.Gameplay.CombatDirector;
using KingArt.combatdirectordata;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>What the Combat Director has one pack model do right now.</summary>
    internal sealed class CodiPlay
    {
        public Instance Inst;
        public int Frame = -1;      // Time.frameCount of the last update
        public int UId = -1;        // one number per action
        public string Action = "";
        public ActionType Type;
        public float Duration;
        public bool Strike;         // the model hits somebody in it
        public float Since;         // Time.time when it began
        /// <summary>When the donor's blows land, seconds into the action; empty = the data does not say.</summary>
        public float[] Hits = Array.Empty<float>();
        /// <summary>The model's own blows for this action, made when the first one is asked for.</summary>
        public Blow[] Blows;
        /// <summary>Where the blow's effects start, the donor's bone they would start at, and the bones this point stands for.</summary>
        public Transform Point, Bone;
        public List<(string name, Transform bone)> Taken;
        public bool Fresh => Time.frameCount - Frame <= 2;
    }

    /// <summary>One of the model's own melee clips inside an action: from when, how fast, and how far into the clip it starts.</summary>
    internal struct Blow
    {
        public Clip Clip;
        public float At, Rate, From;
        public float End => At + (Clip.Length - From) / Rate;
    }

    /// <summary>
    /// Close combat is staged by the game's Combat Director: while a unit is in it, neither its animation layer nor its
    /// weapons' states say that it strikes (the overlay saw a unit that stands or shuffles). This reads the action the director
    /// plays on the donor, so the overlay can show one of the model's own melee clips for as long as that action takes.
    /// Coarser than the donor's own choreography, but it works on every skeleton: beasts, walkers, vehicles with arms.
    /// It serves where SyncMoves has nothing to show: models that are no humanoids, and with [General] SyncMoves off.
    /// </summary>
    internal static unsafe class CodiMoves
    {
        internal static bool On = true;

        // SyncPuppet: _model 0x28, _sharedState 0x48, in it PlayingAction +0x100 (ActionId: id 0, bucket 8, uid 16; Duration 0xA4)
        const int OModel = 0x28, OAction = 0x48 + 0x100, ODuration = OAction + 0xA4;
        // ActionDataBucket: VfxInfo[] 0xA8, Forces[] 0xB0, each element a list pointer and a count; VfxEffect 0x50 bytes (type 0, start 4,
        // in seconds), ForceInfo 0x28 bytes (start 0, force 4). An array's elements begin at 0x20, its length stands at 0x18.
        const int OVfx = 0xA8, OForces = 0xB0, OItems = 0x20, OLength = 0x18, VfxSize = 0x50, ForceSize = 0x28, OForce = 4;
        /// <summary>[Test] Blows=false: one clip stretched over the whole action, as up to 0.6.0.</summary>
        internal static bool ManyBlows = true;

        sealed class Puppet
        {
            public IntPtr Model;
            public GameObject Go;
        }

        /// <summary>[Test] StrikeEffects=false: the effects of a blow stay on the donor's (hidden) arm.</summary>
        internal static bool MoveEffects = true;
        /// <summary>Words in the names of the donor's bones that strike. Effects on the trunk, the feet or the ground stay where they are.</summary>
        static readonly string[] Arms = { "arm", "hand", "fist", "claw", "weapon", "wrist", "elbow", "finger", "blade", "sword", "hammer" };
        const string Striker = "fac_striker";
        static readonly Dictionary<Clip, int> Fastest = new Dictionary<Clip, int>();
        static readonly Dictionary<(TyrModel, int), Vector3> Tips = new Dictionary<(TyrModel, int), Vector3>();
        internal static int EffectsMoved;

        static readonly Dictionary<IntPtr, Puppet> Puppets = new Dictionary<IntPtr, Puppet>();
        static readonly Dictionary<IntPtr, CodiPlay> Plays = new Dictionary<IntPtr, CodiPlay>(); // by donor GameObject
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static int _errors;
        internal static int Actions, Strikes;

        internal static void Clear()
        {
            Puppets.Clear();
            Plays.Clear();
        }

        /// <summary>SyncPuppet.UpdateFrame postfix (main thread; every model in close combat, stock ones too).</summary>
        public static void Frame(SyncPuppet __instance)
        {
            if (!On) return;
            try
            {
                Look(__instance.Pointer, __instance);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("close combat: " + e.Message);
                if (_errors > 200) On = false;
            }
        }

        static void Look(IntPtr self, SyncPuppet p)
        {
            byte* o = (byte*)self;
            var model = *(IntPtr*)(o + OModel);
            if (!Puppets.TryGetValue(self, out var u)) Puppets[self] = u = new Puppet();
            if (model == IntPtr.Zero)
            {
                u.Model = IntPtr.Zero;
                u.Go = null;
                return;
            }

            if (model != u.Model)
            {
                u.Model = model;
                var t = p._model.transform;
                u.Go = t == null ? null : t.gameObject;
            }

            if (u.Go == null) return;
            var key = u.Go.Pointer;
            var inst = Overlay.Of(key);
            if (inst == null) return;
            if (!Plays.TryGetValue(key, out var play) || !ReferenceEquals(play.Inst, inst)) Plays[key] = play = new CodiPlay { Inst = inst };
            play.Frame = Time.frameCount;
            int uid = *(int*)(o + OAction + 16);
            if (uid == play.UId)
            {
                if (SyncMoves.Mirrors(inst)) return; // its effects are where its own hand is: SyncMoves.MirrorEffects
                if (play.Strike && MoveEffects && ManyBlows) Follow(p, u.Go, play);
                return;
            }

            Give(p, play);
            play.UId = uid;
            play.Action = "";
            play.Type = 0;
            play.Strike = false;
            play.Since = Time.time;
            play.Blows = null;
            play.Hits = Array.Empty<float>();
            play.Duration = *(float*)(o + ODuration);
            int id = *(int*)(o + OAction);
            var bucket = *(IntPtr*)(o + OAction + 8);
            if (bucket == IntPtr.Zero || id < 0) return;
            var b = new ActionDataBucket(bucket);
            play.Type = b.Type;
            play.Action = b.Name[id] ?? "";
            play.Strike = IsStrike(play.Type, play.Action, b.CanDie[id]);
            Actions++;
            if (play.Strike)
            {
                Strikes++;
                play.Hits = HitsOf(bucket, id, play.Duration);
            }

            if (Plugin.CensusOn && Told.Count < 120 && Told.Add(inst.Spec.Name + "/" + play.Action))
                Plugin.Note($"close combat {inst.Spec.Name} e{inst.Entity}: {play.Action} ({play.Type}, {play.Duration:0.00} s){(play.Strike ? " STRIKE, hits at " + (play.Hits.Length == 0 ? "?" : string.Join(" ", Array.ConvertAll(play.Hits, h => h.ToString("0.00")))) : "")}");
        }

        /// <summary>
        /// The effects of a blow (the flash of the Redemptor's fist, the trail of a claw) start at bones of the donor, which nobody sees: beside
        /// a spear that strikes with the other arm they looked like a blow without a hand. The puppet looks those bones up by name each
        /// time; the arms and weapons among them are answered with a point that goes with the end of what strikes on our model.
        /// Only for models that show their own blows: one that is turned limb by limb like the donor (SyncMoves) has its hands where his are.
        /// </summary>
        static void Take(SyncPuppet p, GameObject donor, CodiPlay play)
        {
            play.Taken = new List<(string, Transform)>();
            var bones = p._vfxBones;
            if (bones == null || bones.Count == 0) return;
            var t = donor.transform.Find(Striker);
            if (t == null)
            {
                t = new GameObject(Striker).transform;
                t.SetParent(donor.transform, false);
            }

            foreach (var kv in bones)
                if (kv.Value != null && kv.Value.Pointer != t.Pointer && Array.Exists(Arms, w => kv.Key.Contains(w, StringComparison.OrdinalIgnoreCase))) play.Taken.Add((kv.Key, kv.Value));
            foreach (var (n, bone) in play.Taken)
            {
                play.Bone = bone;
                bones[n] = t;
                EffectsMoved++;
            }

            play.Point = t;
            if (play.Taken.Count > 0 && Plugin.CensusOn && Told.Add(play.Inst.Spec.Name + "/effects")) Plugin.Note($"strike effects {play.Inst.Spec.Name}: {string.Join(", ", play.Taken.ConvertAll(x => x.name))} go with the model's own weapon");
        }

        /// <summary>SyncMoves takes the effects over.</summary>
        internal static void Release(SyncPuppet p, Instance inst)
        {
            if (Plays.TryGetValue(inst.Ptr, out var play) && ReferenceEquals(play.Inst, inst)) Give(p, play);
        }

        /// <summary>The action is over: the donor's bones are his own again.</summary>
        static void Give(SyncPuppet p, CodiPlay play)
        {
            var bones = play.Taken == null || play.Taken.Count == 0 ? null : p._vfxBones;
            if (bones != null)
                foreach (var (n, bone) in play.Taken)
                    if (bone != null && bones.TryGetValue(n, out var now) && now != null && play.Point != null && now.Pointer == play.Point.Pointer) bones[n] = bone;
            play.Taken = null;
            play.Point = null;
        }

        static void Follow(SyncPuppet p, GameObject donor, CodiPlay play)
        {
            if (play.Blows == null || play.Blows.Length == 0 || play.Inst.Joints == null) return;
            if (play.Taken == null) Take(p, donor, play);
            if (play.Point == null) return;
            // an effect of the donor's that none of our blows goes with (a second quick punch) is shown to nobody
            float at = Time.time - play.Since;
            int i = Array.FindIndex(play.Blows, b =>
            {
                float land = b.At + (Lands(play.Inst.M, b.Clip) - b.From) / b.Rate;
                return at > land - 0.5f && at < land + 0.35f;
            });
            if (i < 0)
            {
                play.Point.position = play.Inst.Holder.transform.position + Vector3.down * 300f;
                return;
            }

            int j = Fastest[play.Blows[i].Clip];
            if (play.Inst.Joints[j] == null) return;
            play.Point.position = play.Inst.Joints[j].TransformPoint(Tip(play.Inst.M, j));
            if (play.Bone != null) play.Point.rotation = play.Bone.rotation;
        }

        /// <summary>The far end of what is drawn on a joint, in the joint's own space.</summary>
        static Vector3 Tip(TyrModel m, int j)
        {
            if (Tips.TryGetValue((m, j), out var tip)) return tip;
            tip = Vector3.zero;
            for (int v = 0; m.Pos != null && v < m.Pos.Length; v++)
                for (int k = 0; k < 4; k++)
                {
                    if (m.BoneIdx[v * 4 + k] != j || m.BoneW[v * 4 + k] < 0.6f) continue;
                    var q = m.Bindposes[j].MultiplyPoint3x4(m.Pos[v]);
                    if (q.sqrMagnitude > tip.sqrMagnitude) tip = q;
                }

            return Tips[(m, j)] = tip;
        }

        /// <summary>
        /// When the donor's blows land: what throws bystanders about and makes others flinch has a time of its own in the action. Times
        /// within 0.35 s are one blow, at the time of the strongest among them; of two blows within 0.7 s the stronger one stays (a light push
        /// at 0.53 s stood for the punch at 1.13 s, whose flash then had no blow of ours).
        /// </summary>
        static float[] HitsOf(IntPtr bucket, int id, float duration)
        {
            var at = new List<(float t, float force)>();
            void Read(int list, int size, int start, bool flinch)
            {
                var a = *(IntPtr*)((byte*)bucket + list);
                if (a == IntPtr.Zero || id >= *(int*)((byte*)a + OLength)) return;
                var e = (byte*)a + OItems + id * 16;
                var items = *(IntPtr*)e;
                if (items == IntPtr.Zero) return;
                int n = Math.Min(*(int*)(e + 8), *(int*)((byte*)items + OLength));
                for (int i = 0; i < n && i < 32; i++)
                {
                    var x = (byte*)items + OItems + i * size;
                    if (flinch && *(int*)x != 1) continue; // VfxType.AsReaction
                    float t = *(float*)(x + start), f = flinch ? 30f : *(float*)(x + OForce);
                    if (t > 0.05f && t < duration - 0.05f) at.Add((t, f > 0f && f < 1000f ? f : 1f));
                }
            }

            Read(OForces, ForceSize, 0, false);
            Read(OVfx, VfxSize, 4, true);
            return Hits(at);
        }

        internal static float[] Hits(List<(float t, float force)> at)
        {
            at.Sort((a, b) => a.t.CompareTo(b.t));
            var hits = new List<(float t, float force)>();
            for (int i = 0; i < at.Count;)
            {
                int k = i;
                var best = at[i];
                for (; k < at.Count && at[k].t - at[i].t < 0.35f; k++)
                    if (at[k].force > best.force) best = at[k];
                i = k;
                if (hits.Count > 0 && best.t - hits[^1].t < 0.7f)
                {
                    if (best.force > hits[^1].force) hits[^1] = best;
                }
                else hits.Add(best);
            }

            return hits.ConvertAll(h => h.t).ToArray();
        }

        /// <summary>
        /// The model's own blows for an action, near their natural speed: the donor's long actions are two or three blows and a rest (4 s in
        /// all), and one clip of 1.7 s stretched over them looked like a fight under water. Each clip is laid so that its blow lands when
        /// the donor's does; without known times the action is filled with whole clips.
        /// </summary>
        internal static Blow[] Plan(CodiPlay play, Func<Clip> pick, Func<Clip, float> lands)
        {
            var blows = new List<Blow>();
            float d = play.Duration;
            if (play.Hits.Length == 0)
            {
                var c = pick();
                if (c == null || c.Length < 0.1f) return blows.ToArray();
                int n = d > 0.1f ? Math.Max(1, (int)Math.Round(d / c.Length)) : 1;
                float each = d > 0.1f ? d / n : c.Length;
                for (int i = 0; i < n; i++)
                {
                    if (i > 0) c = pick();
                    blows.Add(new Blow { Clip = c, At = i * each, Rate = Math.Clamp(c.Length / each, 0.85f, 2.2f) });
                }

                return blows.ToArray();
            }

            float free = 0f; // from here on the model may start its next blow
            foreach (float hit in play.Hits)
            {
                var c = pick();
                if (c == null || c.Length < 0.1f) break;
                float into = lands(c), rate = Math.Clamp(play.Hits.Length == 1 ? c.Length / d : 1f, 1f, 1.5f), room = Math.Max(0.1f, hit - free);
                if (into / rate > room) rate = Math.Min(1.6f, into / room);
                float from = Math.Max(0f, into - room * rate);
                blows.Add(new Blow { Clip = c, Rate = rate, From = from, At = hit - (into - from) / rate });
                free = hit + 0.25f;
            }

            return blows.ToArray();
        }

        static readonly Dictionary<Clip, float> Landing = new Dictionary<Clip, float>();

        /// <summary>When a melee clip's blow lands: just after its hand or weapon moves fastest, seconds into the clip.</summary>
        internal static float Lands(TyrModel m, Clip c)
        {
            if (Landing.TryGetValue(c, out float at)) return at;
            int nj = m.JointCount, best = c.Frames / 2;
            var speed = new float[c.Frames];
            var who = new int[c.Frames];
            var was = new System.Numerics.Vector3[nj];
            var pos = new System.Numerics.Vector3[nj];
            var rot = new System.Numerics.Quaternion[nj];
            for (int f = 0; f < c.Frames; f++)
            {
                for (int j = 0; j < nj; j++)
                {
                    int o = (f * nj + j) * 10, p = m.Parents[j];
                    var q = new System.Numerics.Quaternion(c.Data[o + 3], c.Data[o + 4], c.Data[o + 5], c.Data[o + 6]);
                    var v = new System.Numerics.Vector3(c.Data[o], c.Data[o + 1], c.Data[o + 2]);
                    rot[j] = p < 0 ? q : System.Numerics.Quaternion.Normalize(rot[p] * q);
                    pos[j] = p < 0 ? v : pos[p] + System.Numerics.Vector3.Transform(v, rot[p]);
                    if (f == 0) continue;
                    float way = (pos[j] - was[j]).Length();
                    if (way <= speed[f]) continue;
                    speed[f] = way;
                    who[f] = j;
                }

                Array.Copy(pos, was, nj);
            }

            float top = 0f;
            for (int f = 2; f < c.Frames - 2; f++)
            {
                float s = speed[f - 1] + 2f * speed[f] + speed[f + 1];
                if (s <= top) continue;
                top = s;
                best = f;
            }

            Fastest[c] = who[best];
            return Landing[c] = Math.Min(c.Length, (best + 1) / Math.Max(1f, c.Fps));
        }

        /// <summary>
        /// oppA starts an exchange, oppB takes it (docs/sync-kills.md). A clash between two that are already
        /// locked together is a blow from both sides unless this one goes down in it.
        /// </summary>
        internal static bool IsStrike(ActionType type, string name, CanDieType die)
        {
            if (die == CanDieType.Dying) return false;
            if (die == CanDieType.Killing) return true;
            if ((type & (ActionType.GenericAttack | ActionType.SyncParent | ActionType.SyncOptional)) != 0) return true;
            if ((type & ActionType.Coupled) != 0) return name.IndexOf("oppB", StringComparison.Ordinal) < 0 || name.IndexOf("KD", StringComparison.Ordinal) < 0;
            return false;
        }

        /// <summary>The action this model is in, null when it is in none.</summary>
        internal static CodiPlay For(Instance inst) =>
            On && Plays.TryGetValue(inst.Ptr, out var p) && ReferenceEquals(p.Inst, inst) && p.Fresh ? p : null;
    }
}
