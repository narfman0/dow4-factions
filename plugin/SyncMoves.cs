using System;
using System.Collections.Generic;
using System.Numerics;
using System.Runtime.InteropServices;
using Assets.Code.Gameplay.CombatDirector;
using Il2CppInterop.Runtime;
using KingArt.combatdirectordata;
using UnityEngine;
using Quaternion = System.Numerics.Quaternion;
using Vector3 = System.Numerics.Vector3;

namespace DoW4Factions
{
    /// <summary>What the Combat Director is playing on one pack model (docs/sync-kills.md).</summary>
    internal sealed class SyncPlay
    {
        public Instance Inst;
        public int Frame = -1;          // Time.frameCount of the last update
        public int ActionUId = -1;
        public string Action = "";
        public CanDieType Die;
        public int ClipId;
        public AnimationClip Clip;
        public float T, Rate = 1f;
        /// <summary>The game replaced the donor by its animated corpse: our model goes on with the move on that object.</summary>
        public GameObject Corpse;
        public bool Switched;
        /// <summary>The move last shown (kept: the donor object can go before or after its puppet).</summary>
        public SyncMoves.BakedClip Baked;
        /// <summary>The corpse's own clip (most dying moves have one: it may be flung far), null while it is not known.</summary>
        public SyncMoves.BakedClip CorpseBaked;
        public int CorpseClipId;
        public readonly List<Renderer> CorpseHidden = new List<Renderer>();
        public UnityEngine.Vector3 SwitchAt;
        /// <summary>Where the unit stood last while it was in the fight. When we hear of the death the donor is back in the
        /// game's pool: at 0,0,0 and scaled to nothing, with our model still on it.</summary>
        public UnityEngine.Vector3 At, Scale = UnityEngine.Vector3.one;
        public UnityEngine.Quaternion Rot = UnityEngine.Quaternion.identity;
        public bool Fresh => Time.frameCount - Frame <= 2;
    }

    /// <summary>
    /// Sync kills and the other paired melee moves on pack models. The simulation plays them with pack units already (they
    /// ride a donor unit); this shows them: the donor's clip is sampled on a hidden copy of the donor with its full
    /// skeleton and turned onto the pack model's own skeleton, frame by frame as needed, each frame once per model.
    /// </summary>
    internal static unsafe class SyncMoves
    {
        internal static bool On = true;
        internal static readonly HashSet<string> PackIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        // SyncPuppet: _model 0x28, _sharedState 0x48 (PlayingAction +0x100), _stateFlag 0x3C8. ModelInstance: _animator 0x50.
        // WrappedAnimator: _currentlyPlayedClipInstanceId 0x50. Read raw: the interop getters box the whole state struct.
        const int OModel = 0x28, OAction = 0x48 + 0x100, OFlag = 0x3C8, OAnimator = 0x50, OClipId = 0x50;

        sealed class Puppet
        {
            public IntPtr Model;
            public GameObject Go;
            public SyncPlay Play;
        }

        static readonly Dictionary<IntPtr, Puppet> Puppets = new Dictionary<IntPtr, Puppet>();
        static readonly Dictionary<IntPtr, SyncPlay> Plays = new Dictionary<IntPtr, SyncPlay>(); // by donor GameObject
        static int _errors, _deathNotes, _changeNotes;
        internal static int Shown, Deaths, FramesBaked;
        static long _bakeTicks;

        internal static string Status() =>
            $"sync moves {Shown} deaths {Deaths} (corpses stopped {CorpsesStopped}, fragments {FragmentsStopped}, limbs {LimbsStopped}, debris {DebrisHidden.Count}) rigs {Rigs.Count} (travel taken off up to {Travel():0.0} m) clips {Baked.Count} frames {FramesBaked} ({(FramesBaked > 0 ? _bakeTicks * 1000.0 / System.Diagnostics.Stopwatch.Frequency / FramesBaked : 0):0.00} ms each)";

        static float Travel()
        {
            float m = 0f;
            foreach (var r in Rigs.Values)
                if (r != null) m = Math.Max(m, r.MaxTravel);
            return m;
        }

        /// <summary>SyncPuppet.UpdateFrame postfix (main thread, every puppet in a melee encounter, stock ones too).</summary>
        public static void Frame(SyncPuppet __instance)
        {
            try
            {
                Look(__instance.Pointer, __instance);
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("sync moves: " + e);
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
                u.Play = null;
                return;
            }

            if (model != u.Model)
            {
                u.Model = model;
                var t = p._model.transform;
                u.Go = t == null ? null : t.gameObject;
                if (Plugin.CensusOn && u.Play != null && _changeNotes++ < 40)
                    Plugin.Note($"sync puppet of {u.Play.Inst.Spec.Name} e{u.Play.Inst.Entity}: model now {(u.Go == null ? "none" : u.Go.name)}, flags {*(int*)(o + OFlag)}, in {u.Play.Action} ({u.Play.Die}) at {u.Play.T:0.00}");
                // the corpse takes the donor's place in the same puppet
                if (u.Play != null && (*(int*)(o + OFlag) & 1) != 0 && u.Go != null && !u.Play.Switched)
                {
                    u.Play.Switched = true;
                    u.Play.Corpse = u.Go;
                    u.Play.SwitchAt = t.position;
                    HideCorpse(u.Play);
                }
                else if (u.Play != null && !u.Play.Switched) u.Play = null;
            }

            if (u.Go == null) return;
            var play = u.Play;
            if (play != null && play.Switched)
            {
                play.Frame = Time.frameCount;
                ReadClip(model, p, play);
                return;
            }

            if (play == null)
            {
                var inst = Overlay.Of(u.Go.Pointer);
                if (inst == null || !Wants(inst)) return;
                play = u.Play = new SyncPlay { Inst = inst };
                Plays[u.Go.Pointer] = play;
            }
            else if (!ReferenceEquals(Overlay.Of(u.Go.Pointer), play.Inst))
            {
                u.Play = null; // the pooled model went to another entity
                return;
            }

            play.Frame = Time.frameCount;
            var gt = u.Go.transform;
            var gs = gt.lossyScale;
            if (gs.x > 0.01f && gt.position.sqrMagnitude > 0.01f)
            {
                play.At = gt.position;
                play.Rot = gt.rotation;
                play.Scale = gs;
            }

            int uid = *(int*)(o + OAction + 16);
            if (uid != play.ActionUId)
            {
                play.ActionUId = uid;
                int id = *(int*)(o + OAction);
                var bucket = *(IntPtr*)(o + OAction + 8);
                play.Action = "";
                play.Die = CanDieType.None;
                if (bucket != IntPtr.Zero && id >= 0)
                {
                    var b = new ActionDataBucket(bucket);
                    play.Action = b.Name[id];
                    play.Die = b.CanDie[id];
                    if (play.Die == CanDieType.Killing || play.Die == CanDieType.Dying) SyncFilm.Offer(play);
                }
            }

            ReadClip(model, p, play);
        }

        /// <summary>Which clip the puppet's model (the donor, later its corpse) plays, and how far it is.</summary>
        static void ReadClip(IntPtr model, SyncPuppet p, SyncPlay play)
        {
            var wa = *(IntPtr*)((byte*)model + OAnimator);
            if (wa == IntPtr.Zero) return;
            int clip = *(int*)((byte*)wa + OClipId);
            float now = (float)p._model.Animator.GetTime();
            if (clip != play.ClipId)
            {
                play.ClipId = clip;
                play.Clip = clip == 0 ? null : Resources.InstanceIDToObject(clip)?.TryCast<AnimationClip>();
                play.Rate = 1f;
            }
            else
            {
                float dt = Time.deltaTime;
                if (dt > 1e-4f && now > play.T) play.Rate = play.Rate * 0.8f + Math.Clamp((now - play.T) / dt, 0.3f, 3f) * 0.2f;
            }

            play.T = now;
        }

        static bool Wants(Instance inst) => On && inst.Vpc != null && PackIds.Contains(Packs.ForSlot(inst.Slot)?.Id ?? "") && Skeleton.For(inst.M) != null;

        /// <summary>The move to show on this model now, null when it is not in one (or its skeleton is not known).</summary>
        internal static BakedClip For(Instance inst, out SyncPlay play)
        {
            if (!Plays.TryGetValue(inst.Ptr, out play)) return null;
            if (!ReferenceEquals(play.Inst, inst))
            {
                Plays.Remove(inst.Ptr);
                return null;
            }

            // the frame of the hand-over: the donor object may still be there
            if (play.Switched) return play.Baked;
            if (!play.Fresh || play.Clip == null) return null;
            return play.Baked = Bake(inst, play.Clip, play.ClipId);
        }

        /// <summary>The move this model died in, when it did: its clip goes on on the ghost. Asked once, at release.</summary>
        internal static SyncPlay TakeDeath(Instance inst, bool entityAlive)
        {
            if (!Plays.TryGetValue(inst.Ptr, out var play) || !ReferenceEquals(play.Inst, inst)) return null;
            Plays.Remove(inst.Ptr);
            bool dead = play.Switched || !entityAlive;
            // killed while it lay on the ground, in whatever move: it stays down (a "die" clip starts standing)
            bool down = dead && play.Baked != null && play.Baked.Lying(play.T);
            bool take = dead && play.Baked != null && Time.frameCount - play.Frame <= 15 && (play.Switched || play.Die == CanDieType.Dying || down);
            if (Plugin.CensusOn && (dead || play.Switched) && _deathNotes++ < 60)
                Plugin.Note($"sync death {inst.Spec.Name} e{inst.Entity}: {(take ? "taken" : "not taken")}, {play.Action} ({play.Die}) at {play.T:0.00} of {(play.Baked == null ? 0f : play.Baked.Clip.Length):0.00}s, last seen {Time.frameCount - play.Frame} frames ago, corpse {(play.Corpse == null ? "none" : play.Corpse.name)}");
            if (!take) return null;
            Deaths++;
            return play;
        }

        internal static void Forget(Instance inst)
        {
            if (Plays.TryGetValue(inst.Ptr, out var play) && ReferenceEquals(play.Inst, inst)) Plays.Remove(inst.Ptr);
        }

        // ---------- what the game leaves of the donor ----------
        static readonly List<(SyncPlay play, float until)> Fallen = new List<(SyncPlay, float)>();
        static readonly HashSet<IntPtr> DebrisHidden = new HashSet<IntPtr>();
        static int _fragmentNotes;
        internal static int CorpsesStopped, FragmentsStopped, LimbsStopped;

        /// <summary>Did one of our models fall here: in a paired move, just now or in the last seconds, or in any other way?</summary>
        static bool OurDeath(UnityEngine.Vector3 at, float radius)
        {
            bool Near(SyncPlay p)
            {
                float x = p.At.x - at.x, z = p.At.z - at.z;
                return x * x + z * z < radius * radius;
            }

            for (int i = Fallen.Count - 1; i >= 0; i--)
            {
                if (Time.time > Fallen[i].until) Fallen.RemoveAt(i);
                else if (Near(Fallen[i].play)) return true;
            }

            foreach (var p in Plays.Values)
                if (p.Die == CanDieType.Dying && p.Fresh && Near(p)) return true;
            // any other death: the game drops the pieces exactly where the unit stands (a stock unit is never that close)
            return Overlay.NearestAt(at) < 0.3f;
        }

        /// <summary>CorpsesManager.TrySpawn prefix: the donor's final corpse (entities, not GameObjects) is not laid on our model.
        /// "Nothing spawned" is a normal answer there, the game has a chance and a limit for corpses.</summary>
        public static bool CorpseSpawn(UnityEngine.Vector3 position, ref GameObject corpseGameObject, ref bool __result)
        {
            try
            {
                if (!OurDeath(position, 1.2f)) return true;
                CorpsesStopped++;
                corpseGameObject = null;
                __result = false;
                return false;
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("sync corpse: " + e.Message);
                return true;
            }
        }

        /// <summary>VisualPuppetCorpseHelper.SpawnFragments prefix: no limbs of the donor fly off our model.</summary>
        public static bool Fragments(Pose pose)
        {
            try
            {
                bool ours = OurDeath(pose.position, 1.2f);
                if (Plugin.CensusOn && Overlay.NearestAt(pose.position) < 6f && _fragmentNotes++ < 60) Plugin.Note($"sync fragments: ours {ours}, at {pose.position.ToString("F2")}, {Overlay.Nearest(pose.position)}");
                if (!ours) return true;
                FragmentsStopped++;
                return false;
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("sync fragments: " + e.Message);
                return true;
            }
        }

        /// <summary>DestructiblePartsVisibilityHandler.SpawnCorpseFragment prefix: the limbs a corpse loses while its clip plays, a
        /// frame or more after the switch. The handler sits on the corpse, so ours is known by the object, not by the place.</summary>
        public static bool CorpseLimb(KingArt.Destruction.Public.DestructiblePartsVisibilityHandler __instance)
        {
            try
            {
                var t = __instance.transform;
                foreach (var (play, _) in Fallen)
                    if (play.Corpse != null && play.Fresh && t.IsChildOf(play.Corpse.transform))
                    {
                        LimbsStopped++;
                        return false;
                    }

                foreach (var play in Plays.Values)
                    if (play.Switched && play.Corpse != null && play.Fresh && t.IsChildOf(play.Corpse.transform))
                    {
                        LimbsStopped++;
                        return false;
                    }
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("sync limb: " + e.Message);
            }

            return true;
        }

        /// <summary>VisualPuppetCorpseHelper.SpawnDebris postfix (armour pieces, pooled): unseen from our models, seen again for the next user.</summary>
        public static void Debris(GameObject __result, Transform root)
        {
            try
            {
                if (__result == null) return;
                // by the body the piece comes from: its hand may be 2 m from where the body stands
                var body = root == null ? null : Body(root);
                bool ours = body != null && (OurDeath(body.position, 1.2f) || Overlay.Of(body.gameObject.Pointer) != null);
                if (Plugin.CensusOn && body != null && Overlay.NearestAt(body.position) < 6f && _debrisNotes++ < 120)
                    Plugin.Note($"sync debris {__result.name}: ours {ours}, body {(body == null ? "-" : body.name + " at " + body.position.ToString("F2"))}, {Overlay.Nearest(body == null ? default : body.position)}");
                // a piece used again for us may have been made visible in between: always set it when it is ours
                if (ours) DebrisHidden.Add(__result.Pointer);
                else if (!DebrisHidden.Remove(__result.Pointer)) return;
                foreach (var x in __result.GetComponentsInChildren<Renderer>(true)) x.forceRenderingOff = ours;
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("sync debris: " + e.Message);
            }
        }

        static int _debrisNotes;

        /// <summary>The model object a bone belongs to: the first pooled one going up.</summary>
        static Transform Body(Transform t)
        {
            while (t.parent != null && !t.name.EndsWith("(Clone)", StringComparison.Ordinal)) t = t.parent;
            return t;
        }


        internal static string Trail(Transform t)
        {
            var s = t.name;
            for (int i = 0; i < 6 && t.parent != null; i++)
            {
                t = t.parent;
                s = t.name + "/" + s;
            }

            return s;
        }

        /// <summary>Puts a dying model back where the unit fell, at its size (see SyncPlay.At).</summary>
        internal static void StartDeath(Instance g, SyncPlay play)
        {
            var h = g.Holder.transform;
            if (Plugin.CensusOn && _deathNotes++ < 60)
                Plugin.Note($"sync death {g.Spec.Name} e{g.Entity}: holder was at {h.position.ToString("F2")} scale {h.lossyScale.x:0.000}, put to {play.At.ToString("F2")}");
            Fallen.Add((play, Time.time + 8f));
            float s = g.M.Height > 0.01f ? g.Height / g.M.Height : 1f;
            h.localScale = play.Scale * s;
            Place(g, play);
            SyncFilm.Died(play);
        }

        static void Place(Instance g, SyncPlay play) =>
            g.Holder.transform.SetPositionAndRotation(play.At + new UnityEngine.Vector3(0f, g.Spec.Lift * play.Scale.y, 0f), play.Rot * UnityEngine.Quaternion.Euler(0f, g.Spec.Yaw, 0f));

        /// <summary>Keeps a dying model on the game's corpse object while its puppet lives (the object carries the travel).</summary>
        internal static void FollowCorpse(Instance g, SyncPlay play)
        {
            if (play.Corpse == null) return;
            var t = play.Corpse.transform;
            bool there = play.Corpse.activeInHierarchy && t.position.sqrMagnitude > 0.01f;
            if (!there || !play.Fresh)
            {
                // back in the pool: the next user must see it. Left lying: it stays hidden under ours.
                if (!there || (t.position - play.At).sqrMagnitude > 0.25f) EndDeath(play);
                return;
            }

            play.At = t.position;
            play.Rot = t.rotation;
            Place(g, play);
            HideCorpse(play);
            Overlay.DeathAt(play.At);
        }

        /// <summary>The clip and time to show on a dying model: the corpse's own clip once it plays one, else the rest of the move.</summary>
        internal static BakedClip DeathClip(Instance g, SyncPlay play, float dt)
        {
            if (play.Switched && play.Fresh && play.Clip != null && play.Corpse != null && play.ClipId != play.CorpseClipId)
            {
                play.CorpseClipId = play.ClipId;
                var an = play.Corpse.GetComponentInChildren<Animator>(true);
                var b = an == null ? null : Bake(g, play.Clip, play.ClipId, RigOf(an));
                if (Plugin.CensusOn && _corpseNotes++ < 40)
                    Plugin.Note($"sync corpse clip {g.Spec.Name} e{g.Entity}: {play.Clip.name} at {play.T:0.00} of {play.Clip.length:0.00}s, {(b == null ? "NOT shown" : "shown")}");
                if (b != null) play.CorpseBaked = b;
            }

            if (play.CorpseBaked == null)
            {
                g.T = Math.Min(g.T + dt * play.Rate, g.Sync.Clip.Length);
                return g.Sync;
            }

            g.Sync = play.CorpseBaked;
            g.T = play.Fresh ? Math.Min(play.T, g.Sync.Clip.Length) : Math.Min(g.T + dt * play.Rate, g.Sync.Clip.Length);
            return g.Sync;
        }

        static int _corpseNotes;

        static void HideCorpse(SyncPlay play)
        {
            foreach (var r in play.Corpse.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null || r.forceRenderingOff) continue;
                r.forceRenderingOff = true;
                play.CorpseHidden.Add(r);
            }
        }

        /// <summary>The corpse object goes back to the game's pool: it must be visible for the next one that gets it.</summary>
        internal static void EndDeath(SyncPlay play)
        {
            foreach (var r in play.CorpseHidden)
            {
                try
                {
                    if (r != null) r.forceRenderingOff = false;
                }
                catch
                {
                }
            }

            play.CorpseHidden.Clear();
        }

        internal static void Clear()
        {
            Puppets.Clear();
            Plays.Clear();
            Baked.Clear();
            Turns.Clear();
            Fallen.Clear();
            DebrisHidden.Clear();
            foreach (var r in Rigs.Values)
            {
                try
                {
                    if (r?.Root != null) UnityEngine.Object.Destroy(r.Root.gameObject);
                }
                catch
                {
                }
            }

            Rigs.Clear();
        }

        // ---------- clips turned onto a pack skeleton ----------
        static readonly Dictionary<(int avatar, int clip, string model, float height), BakedClip> Baked = new Dictionary<(int, int, string, float), BakedClip>();
        static readonly Dictionary<(int avatar, string model, float height), Turn> Turns = new Dictionary<(int, string, float), Turn>();
        static readonly Dictionary<int, DonorRig> Rigs = new Dictionary<int, DonorRig>();

        /// <summary>The rig of a model, by its avatar (by its name when it has none); made once.</summary>
        static int RigOf(Animator an)
        {
            if (an == null) return -1;
            int id = an.avatar != null ? an.avatar.GetInstanceID() : an.gameObject.name.GetHashCode();
            if (id == 0 || id == -1) id = 1;
            if (!Rigs.ContainsKey(id)) Rigs[id] = DonorRig.Make(an);
            return id;
        }

        static BakedClip Bake(Instance inst, AnimationClip clip, int clipId)
        {
            if (inst.DonorAvatar == 0) inst.DonorAvatar = RigOf(inst.Donor.GetComponentInChildren<Animator>(true));
            return Bake(inst, clip, clipId, inst.DonorAvatar);
        }

        static BakedClip Bake(Instance inst, AnimationClip clip, int clipId, int avatar)
        {
            if (avatar == -1 || !Rigs.TryGetValue(avatar, out var rig) || rig == null) return null;
            var key = (avatar, clipId, inst.Key ?? inst.Spec.Name, inst.Height);
            if (Baked.TryGetValue(key, out var b)) return b;
            Shown++;
            float len = clip.length;
            int nj = inst.M.JointCount, frames = Math.Max(2, (int)Math.Ceiling(len * 30f) + 1);
            var mk = (key.Item1, key.Item3, key.Item4);
            if (!Turns.TryGetValue(mk, out var map)) Turns[mk] = map = Turn.For(inst, rig);
            b = new BakedClip
            {
                Source = clip, Rig = rig, Map = map, Done = new bool[frames],
                Clip = new Clip { Name = clip.name, Fps = 30f, Frames = frames, Loop = clip.isLooping, Data = new float[frames * nj * 10] },
            };
            if (b.Map == null) b = null;
            Baked[key] = b;
            return b;
        }

        internal sealed class BakedClip
        {
            public Clip Clip;
            public AnimationClip Source;
            public DonorRig Rig;
            public Turn Map;
            public bool[] Done;

            /// <summary>Are the hips below half their standing height at this time?</summary>
            public bool Lying(float t)
            {
                Rig.Pose(Source, Math.Clamp(t, 0f, Source.length));
                return Rig.Hip.Y < Rig.Pos0[Skeleton.Pelvis].Y * 0.5f;
            }

            /// <summary>Makes sure the two frames around a time are there.</summary>
            public void Need(float t)
            {
                int i = (int)Math.Floor(t * Clip.Fps);
                if (Clip.Loop) i = ((i % Clip.Frames) + Clip.Frames) % Clip.Frames;
                i = Math.Clamp(i, 0, Clip.Frames - 1);
                One(i);
                One(i + 1 < Clip.Frames ? i + 1 : Clip.Loop ? 0 : i);
            }

            void One(int i)
            {
                if (Done[i]) return;
                Done[i] = true;
                long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
                Rig.Pose(Source, Math.Min(i / Clip.Fps, Source.length));
                Map.Write(Rig, Clip.Data, i * Map.Joints * 10);
                FramesBaked++;
                _bakeTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            }
        }

        /// <summary>A hidden copy of a donor model with every bone as a Transform. The game's models have theirs optimized away.</summary>
        internal sealed class DonorRig
        {
            public Transform Root;
            public Transform[] Bones; // by Role
            public readonly Quaternion[] Rot0 = new Quaternion[Skeleton.Roles], Rot = new Quaternion[Skeleton.Roles];
            public readonly Vector3[] Pos0 = new Vector3[Skeleton.Roles];
            public Vector3 Hip;
            /// <summary>The bone the clip's travel is on. The game puts the travel on the unit itself, so poses are read relative to it.</summary>
            Transform _travel;
            Quaternion _travelRest = Quaternion.Identity;
            Vector3 _travelPos;
            internal float MaxTravel;

            [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
            delegate void DeoptFn(IntPtr go);

            static DeoptFn _deopt;

            /// <summary>The rig of a live model. A corpse has all its bones as Transforms, so a copy of a live one stands in the
            /// pose it had at that moment, not in its rest pose: then the loaded prefab is copied instead. (The donor's rest pose
            /// will not do: an Ork corpse rests with its arms 33 degrees off the Choppa Boy's.)</summary>
            public static DonorRig Make(Animator live)
            {
                var rig = MakeOf(live.gameObject);
                if (rig == null || rig.Asymmetry() < 0.05f) return rig;
                UnityEngine.Object.Destroy(rig.Root.gameObject);
                var top = live.transform;
                while (top.parent != null && !top.name.EndsWith("(Clone)", StringComparison.Ordinal)) top = top.parent;
                string name = top.name.Replace("(Clone)", "").Trim();
                // Animators, not GameObjects: there are far fewer (going through every object froze the game for 0.7 s)
                long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
                var all = Resources.FindObjectsOfTypeAll(Il2CppType.Of<Animator>());
                foreach (var ob in all)
                {
                    var an = ob?.TryCast<Animator>();
                    if (an == null) continue;
                    var go = an.gameObject;
                    if (go.scene.IsValid() || an.transform.root.name != name) continue;
                    rig = MakeOf(go);
                    if (rig == null) continue;
                    if (rig.Asymmetry() < 0.05f)
                    {
                        Plugin.Note($"sync rig {name}: prefab found among {all.Length} animators in {(System.Diagnostics.Stopwatch.GetTimestamp() - t0) * 1000.0 / System.Diagnostics.Stopwatch.Frequency:0} ms");
                        return rig;
                    }

                    UnityEngine.Object.Destroy(rig.Root.gameObject);
                }

                Plugin.Note($"sync rig {name}: no rest pose found, its clips are not shown");
                return null;
            }

            static DonorRig MakeOf(GameObject live)
            {
                GameObject park = null, copy = null;
                try
                {
                    // stripped from the managed side, still in the engine
                    _deopt ??= IL2CPP.ResolveICall<DeoptFn>("UnityEngine.AnimatorUtility::DeoptimizeTransformHierarchy_Injected");
                    park = new GameObject("fac_sync_park");
                    park.SetActive(false);
                    copy = UnityEngine.Object.Instantiate(live, park.transform);
                    copy.name = "fac_sync_rig_" + live.name;
                    foreach (var c in copy.GetComponentsInChildren<MonoBehaviour>(true))
                        if (c != null) UnityEngine.Object.DestroyImmediate(c);
                    foreach (var t in copy.GetComponentsInChildren<Transform>(true))
                        if (t != null && t.name.StartsWith("fac_", StringComparison.Ordinal) && t != copy.transform) UnityEngine.Object.DestroyImmediate(t.gameObject);
                    _deopt(copy.m_CachedPtr);
                    foreach (var c in copy.GetComponentsInChildren<Renderer>(true)) c.enabled = false;
                    foreach (var c in copy.GetComponentsInChildren<Collider>(true)) c.enabled = false;
                    foreach (var c in copy.GetComponentsInChildren<UnityEngine.VFX.VisualEffect>(true)) c.enabled = false;
                    var rig = new DonorRig { Root = copy.transform, Bones = new Transform[Skeleton.Roles] };
                    var by = new Dictionary<string, Transform>(StringComparer.OrdinalIgnoreCase);
                    int n = 0;
                    foreach (var t in copy.GetComponentsInChildren<Transform>(true))
                    {
                        n++;
                        by.TryAdd(t.name, t);
                    }

                    for (int r = 0; r < Skeleton.Roles; r++)
                        if (!by.TryGetValue(Skeleton.Donor[r], out rig.Bones[r]))
                            foreach (var other in Skeleton.DonorToo[r].Split(','))
                                if (other.Length > 0 && by.TryGetValue(other, out rig.Bones[r])) break;
                    var missing = rig.Missing();
                    if (!by.TryGetValue("ROOT", out rig._travel)) missing = (missing + " ROOT").Trim();
                    copy.transform.SetParent(null, false);
                    copy.transform.SetPositionAndRotation(new UnityEngine.Vector3(0f, -500f, 0f), UnityEngine.Quaternion.identity);
                    // on or off as the live donor had it at this moment: with it on the copy wanders off by itself, with it off
                    // the travel stays on the ROOT bone, where Read takes it off. Always off, so it is always the same.
                    var an = copy.GetComponent<Animator>();
                    bool was = an.applyRootMotion;
                    an.applyRootMotion = false;
                    copy.SetActive(true);
                    if (rig._travel != null)
                    {
                        var lq = rig._travel.rotation; // the copy stands at identity here
                        rig._travelRest = new Quaternion(lq.x, lq.y, lq.z, lq.w);
                        var lp = rig._travel.position - rig.Root.position;
                        rig._travelPos = new Vector3(lp.x, lp.y, lp.z);
                    }

                    if (missing.Length == 0) rig.Read(rig.Rot0, rig.Pos0);
                    Plugin.Note($"sync rig {live.name}: {n} bones" + (missing.Length > 0 ? ", no " + missing + ": its moves are not shown" : $", rest pose left/right off by {rig.Asymmetry():0.000} m, root motion was {was}"));
                    if (missing.Length == 0) return rig;
                    UnityEngine.Object.Destroy(copy);
                    return null;
                }
                catch (Exception e)
                {
                    Plugin.Note("sync rig failed: " + e);
                    if (copy != null) UnityEngine.Object.Destroy(copy);
                    return null;
                }
                finally
                {
                    if (park != null) UnityEngine.Object.Destroy(park);
                }
            }

            string Missing()
            {
                var l = new List<string>();
                for (int r = 0; r < Skeleton.Roles; r++)
                    if (Bones[r] == null) l.Add(Skeleton.Donor[r]);
                return string.Join(" ", l);
            }

            /// <summary>A rest pose is mirrored; a leftover animation pose is not.</summary>
            float Asymmetry()
            {
                float worst = 0f;
                foreach (var (l, r) in new[] { (Skeleton.LForearm, Skeleton.RForearm), (Skeleton.LFoot, Skeleton.RFoot) })
                    worst = Math.Max(worst, new Vector3(Pos0[l].X + Pos0[r].X, Pos0[l].Y - Pos0[r].Y, Pos0[l].Z - Pos0[r].Z).Length());
                return worst;
            }

            void Read(Quaternion[] rot, Vector3[] pos)
            {
                var rp = _travel.position;
                var rq = _travel.rotation;
                var inv = _travelRest * Quaternion.Conjugate(new Quaternion(rq.x, rq.y, rq.z, rq.w));
                MaxTravel = Math.Max(MaxTravel, (rp - Root.position).magnitude);
                for (int r = 0; r < Skeleton.Roles; r++)
                {
                    var q = Bones[r].rotation;
                    rot[r] = inv * new Quaternion(q.x, q.y, q.z, q.w);
                    if (pos == null && r != Skeleton.Pelvis) continue;
                    var p = Bones[r].position;
                    var v = Vector3.Transform(new Vector3(p.x - rp.x, p.y - rp.y, p.z - rp.z), inv) + _travelPos;
                    if (pos != null) pos[r] = v;
                    if (r == Skeleton.Pelvis) Hip = v;
                }
            }

            public void Pose(AnimationClip clip, float t)
            {
                clip.SampleAnimation(Root.gameObject, t);
                Read(Rot, null);
            }
        }

        /// <summary>
        /// Turns donor poses into local joint poses of one pack model at one size: the model's bind pose is first turned
        /// limb by limb to point like the donor's, then each bone takes the donor bone's rotation change since its rest
        /// pose. Lengths stay the model's own; the hips move by the leg length ratio. The travel is the GameObject's.
        /// </summary>
        internal sealed class Turn
        {
            public int Joints;
            int[] _parents, _role;
            /// <summary>What a joint moves with (its parent, but see Loose) and the order to go through them.</summary>
            int[] _with, _order;
            Quaternion[] _bind, _pre, _bindLocal, _rot;
            Vector3[] _bindPos, _local, _pos;
            float[] _rest;
            Quaternion _invYaw;
            float _hip;
            int _pelvis;

            public static Turn For(Instance inst, DonorRig rig)
            {
                var m = inst.M;
                var role = Skeleton.For(m);
                if (role == null) return null;
                int nj = m.JointCount;
                var t = new Turn
                {
                    Joints = nj, _parents = m.Parents, _role = role, _rest = m.Rest, _bind = new Quaternion[nj], _pre = new Quaternion[nj], _bindLocal = new Quaternion[nj],
                    _rot = new Quaternion[nj], _bindPos = new Vector3[nj], _local = new Vector3[nj], _pos = new Vector3[nj],
                };
                for (int j = 0; j < nj; j++)
                    if (!Bind(m.Bindposes[j], out t._bind[j], out t._bindPos[j]))
                    {
                        Plugin.Note($"sync moves: {inst.Spec.Name}: joint {m.JointNames[j]} has a scaled bind pose, its moves are not shown");
                        return null;
                    }

                var yq = UnityEngine.Quaternion.Euler(0f, inst.Spec.Yaw, 0f);
                var yaw = new Quaternion(yq.x, yq.y, yq.z, yq.w);
                t._invYaw = Quaternion.Conjugate(yaw);
                float s = m.Height > 0.01f ? inst.Height / m.Height : 1f;
                var at = new int[Skeleton.Roles];
                Array.Fill(at, -1);
                for (int j = 0; j < nj; j++)
                    if (role[j] >= 0) at[role[j]] = j;
                Vector3 P(int r) => Vector3.Transform(t._bindPos[at[r]], yaw);
                Vector3 Flat(Vector3 v) => new Vector3(v.X, 0f, v.Z);
                var turn = Between(Flat(P(Skeleton.LThigh) - P(Skeleton.RThigh)), Flat(rig.Pos0[Skeleton.LThigh] - rig.Pos0[Skeleton.RThigh]));
                var align = new Quaternion[Skeleton.Roles];
                for (int r = 0; r < Skeleton.Roles; r++)
                {
                    align[r] = turn;
                    int next = Skeleton.Next[r];
                    if (at[r] < 0) continue;
                    if (next >= 0 && at[next] >= 0)
                        align[r] = Between(Vector3.Transform(P(next) - P(r), turn), rig.Pos0[next] - rig.Pos0[r]) * turn;
                    else if (Skeleton.Like[r] >= 0 && at[Skeleton.Like[r]] >= 0) align[r] = align[Skeleton.Like[r]]; // hand as forearm, toe as foot
                }

                for (int j = 0; j < nj; j++)
                {
                    int p = m.Parents[j], r = role[j];
                    var ip = p >= 0 ? Quaternion.Conjugate(t._bind[p]) : Quaternion.Identity;
                    t._bindLocal[j] = ip * t._bind[j];
                    t._local[j] = p >= 0 ? Vector3.Transform(t._bindPos[j] - t._bindPos[p], ip) : t._bindPos[j];
                    // object space rotation = donor now * pre
                    if (r >= 0) t._pre[j] = Quaternion.Conjugate(rig.Rot0[r]) * align[r] * yaw * t._bind[j];
                }

                t.Loose(inst, at);
                float Leg(Func<int, Vector3> q) => (q(Skeleton.LThigh) - q(Skeleton.LCalf)).Length() + (q(Skeleton.LCalf) - q(Skeleton.LFoot)).Length();
                float ratio = s * Leg(P) / Leg(r => rig.Pos0[r]);
                t._hip = ratio / s;
                t._pelvis = at[Skeleton.Pelvis];
                Plugin.Note($"sync moves: {inst.Spec.Name} on {rig.Root.name}: scale {s:0.000}, leg ratio {ratio:0.00}, first turned by {2f * Math.Acos(Math.Min(1f, Math.Abs(turn.W))) * 57.3f:0} degrees");
                return t;
            }

            /// <summary>
            /// Parts that hang on the skeleton's root beside the hips (skirts, capes, on some models the spine or a staff)
            /// are moved by the model's own clips, not by the hips. Here they go with the hips, a weapon with the hand that
            /// holds it in the idle clip.
            /// </summary>
            void Loose(Instance inst, int[] at)
            {
                var m = inst.M;
                int nj = Joints, pelvis = at[Skeleton.Pelvis];
                var above = new HashSet<int> { -1 };
                for (int a = _parents[pelvis]; a >= 0; a = _parents[a]) above.Add(a);
                _with = (int[])_parents.Clone();
                var said = new List<string>();
                for (int j = 0; j < nj; j++)
                {
                    if (j == pelvis || above.Contains(j) || !above.Contains(_parents[j])) continue;
                    int w = pelvis;
                    var (q, p) = (_bind[j], _bindPos[j]);
                    var (wq, wp) = (_bind[w], _bindPos[w]);
                    var n = m.JointNames[j];
                    if (_role[j] < 0 && Array.Exists(Held, h => n.IndexOf(h, StringComparison.OrdinalIgnoreCase) >= 0) && inst.Spec.Idle.Length > 0 && m.Clips.TryGetValue(inst.Spec.Idle[0], out var idle))
                    {
                        var (iq, ip) = At(idle, j);
                        float best = 0.6f;
                        foreach (int r in new[] { Skeleton.LHand, Skeleton.RHand })
                        {
                            if (at[r] < 0) continue;
                            var (hq, hp) = At(idle, at[r]);
                            if ((hp - ip).Length() >= best) continue;
                            best = (hp - ip).Length();
                            (w, q, p, wq, wp) = (at[r], iq, ip, hq, hp);
                        }
                    }

                    _with[j] = w;
                    var inv = Quaternion.Conjugate(wq);
                    _bindLocal[j] = inv * q;
                    _local[j] = Vector3.Transform(p - wp, inv);
                    said.Add(n + " > " + m.JointNames[w]);
                }

                var order = new List<int>(nj);
                var done = new bool[nj];
                void Add(int j)
                {
                    if (j < 0 || done[j]) return;
                    done[j] = true;
                    Add(_with[j]);
                    order.Add(j);
                }

                for (int j = 0; j < nj; j++) Add(j);
                _order = order.ToArray();
                if (said.Count > 0) Plugin.Note($"sync moves: {inst.Spec.Name}: loose parts {string.Join(", ", said)}");
            }

            static readonly string[] Held = { "staff", "glaive", "sword", "weapon", "axe", "blade", "spear", "mace", "hammer", "gun" };

            /// <summary>A joint in model space in the first frame of a clip.</summary>
            (Quaternion, Vector3) At(Clip c, int j)
            {
                var q = Quaternion.Identity;
                var p = Vector3.Zero;
                for (; j >= 0; j = _parents[j])
                {
                    int o = j * 10;
                    var lq = Quaternion.Normalize(new Quaternion(c.Data[o + 3], c.Data[o + 4], c.Data[o + 5], c.Data[o + 6]));
                    p = new Vector3(c.Data[o], c.Data[o + 1], c.Data[o + 2]) + Vector3.Transform(p, lq);
                    q = lq * q;
                }

                return (q, p);
            }

            public void Write(DonorRig rig, float[] d, int at)
            {
                foreach (int j in _order)
                {
                    int w = _with[j], r = _role[j];
                    _rot[j] = r >= 0 ? Quaternion.Normalize(_invYaw * rig.Rot[r] * _pre[j]) : w >= 0 ? Quaternion.Normalize(_rot[w] * _bindLocal[j]) : _bind[j];
                    _pos[j] = w >= 0 ? _pos[w] + Vector3.Transform(_local[j], _rot[w]) : _local[j];
                }

                var shift = Vector3.Transform(rig.Hip * _hip, _invYaw) - _pos[_pelvis];
                for (int j = 0; j < Joints; j++)
                {
                    int p = _parents[j], o = at + j * 10;
                    var inv = p >= 0 ? Quaternion.Conjugate(_rot[p]) : Quaternion.Identity;
                    var q = inv * _rot[j];
                    var v = p < 0 ? _pos[j] + shift : _with[j] == p ? _local[j] : Vector3.Transform(_pos[j] - _pos[p], inv);
                    d[o] = v.X; d[o + 1] = v.Y; d[o + 2] = v.Z;
                    d[o + 3] = q.X; d[o + 4] = q.Y; d[o + 5] = q.Z; d[o + 6] = q.W;
                    d[o + 7] = _rest[j * 10 + 7]; d[o + 8] = _rest[j * 10 + 8]; d[o + 9] = _rest[j * 10 + 9];
                }
            }

            /// <summary>Joint place and rotation in model space from its bind pose matrix (the inverse of a rigid one).</summary>
            static bool Bind(UnityEngine.Matrix4x4 m, out Quaternion q, out Vector3 p)
            {
                // the rows of the matrix are the columns of its inverse; System.Numerics wants the basis vectors as rows
                var x = new Vector3(m.m00, m.m01, m.m02);
                var y = new Vector3(m.m10, m.m11, m.m12);
                var z = new Vector3(m.m20, m.m21, m.m22);
                q = Quaternion.Identity;
                p = default;
                if (Math.Abs(x.Length() - 1f) > 0.02f || Math.Abs(y.Length() - 1f) > 0.02f || Math.Abs(z.Length() - 1f) > 0.02f) return false;
                if (Vector3.Dot(Vector3.Cross(x, y), z) < 0f) return false;
                q = Quaternion.Normalize(Quaternion.CreateFromRotationMatrix(new System.Numerics.Matrix4x4(x.X, x.Y, x.Z, 0f, y.X, y.Y, y.Z, 0f, z.X, z.Y, z.Z, 0f, 0f, 0f, 0f, 1f)));
                p = -(x * m.m03 + y * m.m13 + z * m.m23);
                return true;
            }

            static Quaternion Between(Vector3 a, Vector3 b)
            {
                a = Vector3.Normalize(a);
                b = Vector3.Normalize(b);
                float c = Vector3.Dot(a, b);
                if (c < -0.9999f) return Quaternion.CreateFromAxisAngle(Vector3.Normalize(Vector3.Cross(a, Math.Abs(a.Y) < 0.9f ? Vector3.UnitY : Vector3.UnitX)), (float)Math.PI);
                var v = Vector3.Cross(a, b);
                return Quaternion.Normalize(new Quaternion(v.X, v.Y, v.Z, 1f + c));
            }
        }
    }

    /// <summary>Which joint of a pack model is which body part, for the skeleton families the models come from.</summary>
    internal static class Skeleton
    {
        internal const int Pelvis = 0, Neck = 4, Head = 5, LThigh = 10, LCalf = 11, LFoot = 12, LForearm = 8, LHand = 9, RForearm = 16, RHand = 17, RThigh = 18, RFoot = 20, Roles = 22;

        /// <summary>Donor bones by role: pelvis, spine 1-3, neck, head, then left and right clavicle, upper arm, forearm, hand, thigh, calf, foot, toe.</summary>
        internal static readonly string[] Donor =
        {
            "Hip_JNT", "spline01_JNT", "spline02_JNT", "spline03_JNT", "neck_JNT", "head_JNT",
            "L_shoulder_JNT", "L_arm_JNT", "L_elbow_JNT", "L_hand_JNT", "L_leg_JNT", "L_knee_JNT", "L_ankle_JNT", "L_toe_JNT",
            "R_shoulder_JNT", "R_arm_JNT", "R_elbow_JNT", "R_hand_JNT", "R_leg_JNT", "R_knee_JNT", "R_ankle_JNT", "R_toe_JNT",
        };

        /// <summary>Other names for the same: the Sicarians (stilt legs, a blade or claw for a hand).</summary>
        internal static readonly string[] DonorToo =
        {
            "", "spine01_JNT", "spine02_JNT", "spine03_JNT", "", "",
            "", "", "", "L_bladehand_JNT,L_clawhand_JNT", "", "", "", "L_foot_JNT",
            "", "", "", "R_bladehand_JNT,R_clawhand_JNT", "", "", "", "R_foot_JNT",
        };

        /// <summary>The bone a limb bone points to; -1 = no direction of its own (trunk, hand, toe).</summary>
        internal static readonly int[] Next = { -1, -1, -1, -1, -1, -1, 7, 8, 9, -1, 11, 12, 13, -1, 15, 16, 17, -1, 19, 20, 21, -1 };
        internal static readonly int[] Like = { -1, -1, -1, -1, -1, -1, -1, -1, -1, 8, -1, -1, -1, 12, -1, -1, -1, 16, -1, -1, -1, 20 };

        static readonly string[][] Families =
        {
            // 3ds Max Biped (Ultimate Apocalypse)
            Sides("bip01 pelvis,bip01 spine,bip01 spine1,bip01 spine2,bip01 neck,bip01 head",
                "bip01 # clavicle,bip01 # upperarm,bip01 # forearm,bip01 # hand,bip01 # thigh,bip01 # calf,bip01 # foot,bip01 # toe0", "l", "r"),
            // Dawn of War III Eldar
            Sides("root_m,spine1_m,,chest_m,neck_m,head_m", "scapula_#,shoulder_#,elbow_#,wrist_#,hip_#,knee_#,ankle_#,toes_#", "l", "r"),
            // the Guardian stand-in
            Sides("spine1_lorespelvis,spine1_loresspine1,spine1_loresspine2,spine1_loresspine3,head1_neck,head1_head",
                "#arm1_hiresclavical,#arm1_hiresupperarm,#arm1_hireslowerarm,#arm1_hireshand,#leg1_loresupperleg,#leg1_loreslowerleg,#leg1_loresfoot,#leg1_lorestoe", "left", "right"),
        };

        static string[] Sides(string trunk, string limbs, string l, string r) =>
            (trunk + "," + limbs.Replace("#", l) + "," + limbs.Replace("#", r)).Split(',');

        static readonly Dictionary<TyrModel, int[]> Known = new Dictionary<TyrModel, int[]>();

        /// <summary>Role per joint (-1 = follows its parent), null when the model is no humanoid of a known family.</summary>
        internal static int[] For(TyrModel m)
        {
            if (m == null) return null;
            if (Known.TryGetValue(m, out var role)) return role;
            foreach (var f in Families)
            {
                var got = new int[m.JointCount];
                var have = new bool[Roles];
                for (int j = 0; j < got.Length; j++)
                {
                    got[j] = Array.FindIndex(f, n => n.Length > 0 && n.Equals(m.JointNames[j], StringComparison.OrdinalIgnoreCase));
                    if (got[j] >= 0) have[got[j]] = true;
                }

                // hips, thighs, calves, feet, upper arms and forearms it must have; a missing neck, clavicle or toe is bridged
                bool ok = true;
                foreach (var r in new[] { 0, 7, 8, 10, 11, 12, 15, 16, 18, 19, 20 }) ok &= have[r];
                if (!ok) continue;
                role = got;
                break;
            }

            Known[m] = role;
            return role;
        }
    }
}
