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
        public bool Strike;
        public int ClipId;
        public AnimationClip Clip;
        public float T, Rate = 1f;
        /// <summary>Frames so far without a clip in the donor's animator.</summary>
        public int Wait;
        public int AimUId = -1;

        // the effects of a mirrored move (SyncMoves.MirrorEffects)
        public List<(string name, Transform bone, Transform point)> Points;
        public int PointsUId = -1;
        public int EffectsUId = -1;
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

        // a model whose skeleton is no humanoid plays clips of its own instead (SyncMoves.Own)
        public OwnKind Kind;
        public int OwnUId = -1, OwnClipId;
        public float OwnLen;
        public bool Own => Baked != null && Baked.Source == null;
        /// <summary>Time in the shown clip: the donor's own time, or that fitted to the model's own clip.</summary>
        public float ShowT
        {
            get
            {
                if (!Own) return T;
                float l = Baked.Clip.Length, f = OwnLen > 0.05f ? Math.Clamp(T / OwnLen, 0f, 1f) : 1f;
                switch (Kind)
                {
                    case OwnKind.Fall: return f * l;
                    case OwnKind.Lie: return l;
                    case OwnKind.GetUp: return (1f - f) * l;
                    default: return 0f;
                }
            }
        }

        /// <summary>The dying model starts here in its clip, goes on at this speed, and blends in when it is another clip.</summary>
        public float DeathT, DeathRate = 1f;
        public bool DeathBlend;
    }

    internal enum OwnKind { None, Fall, Lie, GetUp }

    /// <summary>
    /// Sync kills and the other paired melee moves on pack models. The simulation plays them with pack units already (they
    /// ride a donor unit); this shows them: the donor's clip is sampled on a hidden copy of the donor with its full
    /// skeleton and turned onto the pack model's own skeleton, frame by frame as needed, each frame once per model.
    /// </summary>
    internal static unsafe class SyncMoves
    {
        internal static bool On = true;
        /// <summary>[Test] LeftHanded=false, RightHanded=false: models with that mark (mapping.json "leftHanded", "rightHanded") are turned like the others.</summary>
        internal static bool LeftHanded = true, MirrorRightHanded = true;
        /// <summary>
        /// The donors that strike with the right hand. The others have their blade or fist in the left (assault intercessors, jump packs, terminators,
        /// the captain with the assault cannon) or strike with a rifle in both hands: a model with its blade in the left is right on those as it is
        /// (tools/blade_check.py measures how far its blade travels either way).
        /// </summary>
        internal static readonly string[] RightHanded = { "spm_bladeguard", "spm_termcptuniq_base", "spm_termcptuniq_hammer", "spm_chflibruniq", "spm_primarch" };
        /// <summary>
        /// The donors that strike with the left hand, for models marked "rightHanded". The Intercessor sergeant holds a rifle in both and leads with
        /// the left: the one model with that mark on him cuts better mirrored. Jump packs strike with the left too, but nobody marked rides them.
        /// The Choppa Boy has his choppa in the left, the slugga in the right; the Burna Boy holds his burna in both hands and is not in the list.
        /// </summary>
        internal static readonly string[] LeftStriking = { "spm_asintercessor", "spm_intercessorsgt", "spm_terminator", "spm_termcptuniq_assaultcannon", "ork_choppaboy_choppa" };
        /// <summary>
        /// Moves that stay as they are for left-handed models too. The game turns and moves the unit itself, and that is not mirrored; mostly the
        /// opponent stands before the unit's front when the blade lands, so it lands in the mirror as well. Here he stands well to one side (the first
        /// move: of the Librarian and the captains, the second: of the Bladeguard), and the mirrored blade would land 1.8 to 2.2 m beside him
        /// (tools/mirror_check.py measures all moves of these donors in the game's own clips).
        /// </summary>
        internal static readonly HashSet<string> NotMirrored = new HashSet<string>(StringComparer.Ordinal) { "SE_1vs1_HI_CS21_oppA_var02", "SE_1vs1_CS05_CS06_oppA" };
        /// <summary>
        /// The same for right-handed models, "beginning of the donor's name/move": two donors have moves of one name that go different ways. In these
        /// the opponent stands 15 to 74 degrees to the side; mirrored, the models' own blades land 1.2 to 2.8 m beside him, farther than as they are.
        /// </summary>
        internal static readonly HashSet<string> NotMirroredLeft = new HashSet<string>(StringComparer.Ordinal)
        {
            "spm_asintercessor/SE_1vs1_CS01_HI_oppA", "spm_asintercessor/SE_1vs1_CS01_KDb_oppA",
            "spm_intercessorsgt/SE_1vs1_CS04_HI_oppA_var01", "spm_intercessorsgt/SE_1vs1_CS06_KDc_oppA",
            "ork_choppaboy_choppa/SE_1vs1_CS04_CS01_oppA", "ork_choppaboy_choppa/SE_1vs1_CS04_HI_oppA",
            "ork_choppaboy_choppa/SE_1vs1_HI_CS04_oppA", "ork_choppaboy_choppa/SE_1vs1_HI_CS05_oppA_var01",
        };
        internal static readonly HashSet<string> PackIds = new HashSet<string>(StringComparer.OrdinalIgnoreCase);

        // SyncPuppet: _model 0x28, _sharedState 0x48 (PlayingAction +0x100), _stateFlag 0x3C8. ModelInstance: _animator 0x50.
        // WrappedAnimator: _currentlyPlayedClipInstanceId 0x50. Read raw: the interop getters box the whole state struct.
        // _currentlyPlayedPlayable 0x58 (its handle; zero until the animator plays its first clip).
        const int OModel = 0x28, OAction = 0x48 + 0x100, OFlag = 0x3C8, OAnimator = 0x50, OClipId = 0x50, OPlayable = 0x58, OId = 0x48 + 0x4C, OTarget = 0x48 + 0x2CC;

        sealed class Puppet
        {
            public IntPtr Model;
            public GameObject Go;
            public SyncPlay Play;
        }

        static readonly Dictionary<IntPtr, Puppet> Puppets = new Dictionary<IntPtr, Puppet>();
        static readonly Dictionary<IntPtr, SyncPlay> Plays = new Dictionary<IntPtr, SyncPlay>(); // by donor GameObject
        static int _deathNotes, _changeNotes, _faults, _waitNotes;
        /// <summary>Frames in which a donor in a paired move had no clip loaded yet, on how many figures, and the longest such wait.</summary>
        internal static int WaitFrames, Waits, LongestWait;
        static readonly Dictionary<string, int> Faults = new Dictionary<string, int>(StringComparer.Ordinal);

        /// <summary>Each kind of fault is said three times: one that comes every frame does not use up the lines of the others.</summary>
        static void Fault(string where, Exception e, bool whole = false)
        {
            _faults++;
            var kind = where + "/" + e.GetType().Name + "/" + e.Message;
            if (Faults.Count > 60 && !Faults.ContainsKey(kind)) return;
            Faults.TryGetValue(kind, out int n);
            Faults[kind] = n + 1;
            if (n < 3) Plugin.Note($"sync {where}: {(whole ? e.ToString() : e.Message)}{(n == 2 ? " (not said again)" : "")}");
        }
        internal static int Shown, Deaths, FramesBaked;
        static long _bakeTicks, _hookTicks, _bakeSeen;
        static int _hookCalls, _frames, _slow;
        static float _time, _worst;

        /// <summary>Census: once a frame, for the frame times in the status line.</summary>
        internal static void Clock(float dt)
        {
            _frames++;
            _time += dt;
            _worst = Math.Max(_worst, dt);
            if (dt > 1f / 30f) _slow++;
        }

        /// <summary>Frame time of the game since the last call, and what this file took of it.</summary>
        internal static string Pace()
        {
            if (_frames == 0) return "";
            double ms = 1000.0 / System.Diagnostics.Stopwatch.Frequency / _frames;
            var s = $"pace: {_frames} frames, {_time * 1000f / _frames:0.0} ms each ({_frames / Math.Max(_time, 1e-3f):0} fps), worst {_worst * 1000f:0} ms, {_slow} under 30 fps; melee puppets {(float)_hookCalls / _frames:0.0} a frame, following them {_hookTicks * ms:0.000} ms a frame, new poses {(_bakeTicks - _bakeSeen) * ms:0.000} ms a frame; pack models {Overlay.Count}";
            _bakeSeen = _bakeTicks;
            _hookTicks = 0;
            _hookCalls = _frames = _slow = 0;
            _time = _worst = 0f;
            return s;
        }

        internal static string Status() =>
            $"sync moves {Shown} own {OwnShown} waits {Waits} ({WaitFrames} frames, longest {LongestWait}) faults {_faults} deaths {Deaths} (corpses stopped {CorpsesStopped}, fragments {FragmentsStopped}, limbs {LimbsStopped}, debris {Felled.PieceCount}) fell on the corpse object {Felled.Fell} (bodies {Felled.Bodies}, {Felled.Early} of them before their entity was gone; no body {Felled.Bodiless}; not seen {Felled.Unseen}; out of the ground's layer {Felled.Relayered}; heroes down {Felled.Downed}) rigs {Rigs.Count} (travel taken off up to {Travel():0.0} m) clips {Baked.Count} mirrored {MirroredShown}, effects {EffectsMirrored}, frames {FramesBaked} ({(FramesBaked > 0 ? _bakeTicks * 1000.0 / System.Diagnostics.Stopwatch.Frequency / FramesBaked : 0):0.00} ms each)";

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
            _scope = 0;
            EffectsBack();
            long t0 = System.Diagnostics.Stopwatch.GetTimestamp();
            try
            {
                Look(__instance.Pointer, __instance);
            }
            catch (Exception e)
            {
                Fault("moves", e, true);
            }

            _hookTicks += System.Diagnostics.Stopwatch.GetTimestamp() - t0;
            _hookCalls++;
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
                    GiveBack(p, u.Play);
                    u.Play.Switched = true;
                    u.Play.Corpse = u.Go;
                    u.Play.SwitchAt = t.position;
                    HideCorpse(u.Play);
                }
                else if (u.Play != null && !u.Play.Switched) u.Play = null;
            }

            if (u.Go == null) return;
            if (RealModel.Wanted.Length > 0) RealModel.Paired(self, u.Go, (*(int*)(o + OFlag) & 1) != 0);
            if (Plugin.CensusOn) ById[*(int*)(o + OId)] = u;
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
                play.Strike = false;
                if (bucket != IntPtr.Zero && id >= 0)
                {
                    var b = new ActionDataBucket(bucket);
                    play.Action = b.Name[id];
                    play.Die = b.CanDie[id];
                    play.Strike = CodiMoves.IsStrike(b.Type, play.Action, play.Die);
                    if (play.Die == CanDieType.Killing || play.Die == CanDieType.Dying || SyncFilm.Of.Count > 0) SyncFilm.Offer(play);
                }
            }

            ReadClip(model, p, play);
            if (play.Points != null || (play.Baked != null && play.Baked.Mirrored)) MirrorEffects(o, p, play, u.Go.transform);
            if (Plugin.CensusOn && play.Strike) Aim(o, play);
        }

        // ActionDataBucket.VfxInfo 0xA8 as in CodiMoves: per action its list of VfxEffect, 0x50 bytes each.
        const int OVfx = 0xA8, OItems = 0x20, OLength = 0x18, VfxSize = 0x50;
        internal static int EffectsMirrored, MirroredShown;

        /// <summary>
        /// The effects of a mirrored move (the flash of a fist, the sparks where a blade meets armour) go to the other side as well: a bone they
        /// hang on gives way to a point that stands where the bone would in the mirror, and EffectsBegin turns their places round.
        /// </summary>
        static void MirrorEffects(byte* o, SyncPuppet p, SyncPlay play, Transform unit)
        {
            bool want = play.Baked != null && play.Baked.Mirrored;
            var bones = p._vfxBones;
            if (bones == null) return;
            if (!want)
            {
                GiveBack(p, play);
                return;
            }

            if (play.Points == null || play.PointsUId != play.ActionUId)
            {
                play.PointsUId = play.ActionUId;
                CodiMoves.Release(p, play.Inst);
                play.Points ??= new List<(string, Transform, Transform)>();
                var found = new List<(string, Transform)>();
                foreach (var kv in bones)
                    if (kv.Value != null && !kv.Value.name.StartsWith("fac_", StringComparison.Ordinal)) found.Add((kv.Key, kv.Value));
                foreach (var (n, bone) in found)
                {
                    play.Points.RemoveAll(x => x.name == n);
                    var point = unit.Find("fac_mirror_" + n);
                    if (point == null)
                    {
                        point = new GameObject("fac_mirror_" + n).transform;
                        point.SetParent(unit, false);
                    }

                    play.Points.Add((n, bone, point));
                    bones[n] = point;
                }

                if (Plugin.CensusOn && found.Count > 0 && OwnNoted.Add(play.Inst.Spec.Name + "/mirror")) Plugin.Note($"{(play.Inst.Spec.LeftHanded ? "left" : "right")}-handed: effects of {play.Inst.Spec.Name} mirrored, bones {string.Join(", ", found.ConvertAll(x => x.Item1))}");
            }

            foreach (var (_, bone, point) in play.Points)
                if (bone != null && point != null) Reflect(unit, bone.position, bone.rotation, point);
        }

        // The game reads where an effect stands from the move's own data, shared by all who play it. While a mirrored puppet is updated those
        // numbers are the mirrored ones; right after they are the game's again. Position x at 0x18, rotation y and z at 0x28 and 0x2C.
        static IntPtr _turned;

        static void TurnEffects(IntPtr items)
        {
            int n = *(int*)((byte*)items + OLength);
            for (int i = 0; i < n; i++)
            {
                byte* e = (byte*)items + OItems + i * VfxSize;
                *(float*)(e + 0x18) *= -1f;
                *(float*)(e + 0x28) *= -1f;
                *(float*)(e + 0x2C) *= -1f;
            }
        }

        static void EffectsBack()
        {
            if (_turned == IntPtr.Zero) return;
            TurnEffects(_turned);
            _turned = IntPtr.Zero;
        }

        /// <summary>Before the puppet's update: its move's effects, if it is shown mirrored.</summary>
        static void EffectsBegin(IntPtr self)
        {
            EffectsBack(); // an update that broke off
            if (!Puppets.TryGetValue(self, out var u) || u.Play == null || u.Play.Points == null) return;
            byte* o = (byte*)self;
            if (*(int*)(o + OAction + 16) != u.Play.PointsUId) return;
            int id = *(int*)(o + OAction);
            var bucket = *(IntPtr*)(o + OAction + 8);
            var all = bucket == IntPtr.Zero ? IntPtr.Zero : *(IntPtr*)((byte*)bucket + OVfx);
            if (all == IntPtr.Zero || id < 0 || id >= *(int*)((byte*)all + OLength)) return;
            var items = *(IntPtr*)((byte*)all + OItems + id * 16);
            if (items == IntPtr.Zero || *(int*)((byte*)items + OLength) <= 0) return;
            TurnEffects(items);
            _turned = items;
            if (u.Play.EffectsUId != u.Play.PointsUId) EffectsMirrored += *(int*)((byte*)items + OLength);
            u.Play.EffectsUId = u.Play.PointsUId;
        }

        /// <summary>Is a mirrored move shown on this model right now?</summary>
        internal static bool Mirrors(Instance inst) => inst.Hand == 1 && Plays.TryGetValue(inst.Ptr, out var p) && ReferenceEquals(p.Inst, inst) && p.Points != null;

        /// <summary>The donor's bones are his own again.</summary>
        static void GiveBack(SyncPuppet p, SyncPlay play)
        {
            var bones = play.Points == null ? null : p._vfxBones;
            if (bones != null)
                foreach (var (n, bone, point) in play.Points)
                    if (bone != null && point != null && bones.TryGetValue(n, out var now) && now != null && now.Pointer == point.Pointer) bones[n] = bone;
            play.Points = null;
        }

        static void Reflect(Transform unit, UnityEngine.Vector3 at, UnityEngine.Quaternion rot, Transform to)
        {
            var inv = UnityEngine.Quaternion.Inverse(unit.rotation);
            var v = inv * (at - unit.position);
            var q = inv * rot;
            to.SetPositionAndRotation(unit.position + unit.rotation * new UnityEngine.Vector3(-v.x, v.y, v.z), unit.rotation * new UnityEngine.Quaternion(q.x, -q.y, -q.z, q.w));
        }

        static readonly Dictionary<int, Puppet> ById = new Dictionary<int, Puppet>();
        static int _aimNotes;

        /// <summary>Census: where the unit's opponent stands when its blow lands, seen from the unit's own front (docs/sync-kills.md).</summary>
        static void Aim(byte* o, SyncPlay play)
        {
            var c = CodiMoves.For(play.Inst);
            if (c == null || c.UId != play.ActionUId || play.AimUId == play.ActionUId || c.Hits.Length == 0 || Time.time - c.Since < c.Hits[0]) return;
            play.AimUId = play.ActionUId;
            if (_aimNotes++ > 400 || !ById.TryGetValue(*(int*)(o + OTarget), out var foe) || foe.Go == null) return;
            var t = foe.Go.transform.position - play.At;
            var v = UnityEngine.Quaternion.Inverse(play.Rot) * new UnityEngine.Vector3(t.x, 0f, t.z);
            Plugin.Note($"aim {play.Inst.Spec.Name} {play.Action} at {c.Hits[0]:0.00} s: opponent {v.magnitude:0.0} m off, {Math.Atan2(v.x, v.z) * 57.3:0} degrees from its front");
        }

        /// <summary>Which clip the puppet's model (the donor, later its corpse) plays, and how far it is.</summary>
        static void ReadClip(IntPtr model, SyncPuppet p, SyncPlay play)
        {
            var wa = *(IntPtr*)((byte*)model + OAnimator);
            if (wa == IntPtr.Zero) return;
            if (*(IntPtr*)((byte*)wa + OPlayable) == IntPtr.Zero)
            {
                // the donor came into the move before its first clip was loaded: asking for its time is an error. What is shown
                // stays (the move's last pose, or what the model did by itself) and the next frame looks again.
                WaitFrames++;
                if (play.Wait++ == 0) Waits++;
                LongestWait = Math.Max(LongestWait, play.Wait);
                return;
            }

            if (play.Wait > 0)
            {
                if (Plugin.CensusOn && _waitNotes++ < 40)
                    Plugin.Note($"sync wait {play.Inst.Spec.Name} e{play.Inst.Entity}: no clip loaded for {play.Wait} frames, {play.Action} ({play.Die}), {(play.Switched ? "on its corpse" : play.Inst.State.ToString())}, shown meanwhile {(play.Baked == null ? "its own clip " + play.Inst.Clip?.Name : "the pose of the move before")}");
                play.Wait = 0;
            }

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

        /// <summary>Units of every kind: squads, commanders and walkers have such moves, buildings are only hit in them.</summary>
        static bool Wants(Instance inst) => On && inst.M != null && inst.BuildStart < 0f && !inst.Id.StartsWith("bdg_", StringComparison.Ordinal)
                                            && (PackIds.Contains("all") || PackIds.Contains(Packs.ForSlot(inst.Slot)?.Id ?? ""));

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
            return play.Baked = Bake(inst, play.Clip, play.ClipId) ?? Own(inst, play);
        }

        // ---------- models without a humanoid skeleton: clips of their own ----------
        static readonly Dictionary<Clip, BakedClip> OwnClips = new Dictionary<Clip, BakedClip>();
        static readonly Dictionary<(int avatar, int clip), (bool start, bool end)> Downs = new Dictionary<(int, int), (bool, bool)>();
        static readonly HashSet<string> OwnNoted = new HashSet<string>(StringComparer.Ordinal);
        internal static int OwnShown;

        /// <summary>
        /// The model falls when the donor is knocked down, lies while it lies and gets up with it; place and travel come from
        /// the unit as always. Null for all else: CodiMoves times its strikes, or it stands, turns or walks.
        /// </summary>
        static BakedClip Own(Instance inst, SyncPlay play)
        {
            if (play.OwnUId == play.ActionUId && play.OwnClipId == play.ClipId) return play.Kind == OwnKind.None ? null : play.Baked;
            play.OwnUId = play.ActionUId;
            play.OwnClipId = play.ClipId;
            play.OwnLen = play.Clip.length;
            var (d0, d1) = Down(inst, play);
            var kind = d0 && d1 ? OwnKind.Lie : d1 ? OwnKind.Fall : d0 ? OwnKind.GetUp : OwnKind.None;
            BakedClip b = null;
            if (kind != OwnKind.None)
            {
                b = OwnClip(inst);
                if (b == null) kind = OwnKind.None;
                else OwnShown++;
            }

            play.Kind = kind;
            if (Plugin.CensusOn && OwnNoted.Count < 80 && OwnNoted.Add(inst.Spec.Name + "/" + kind))
                Plugin.Note($"sync own {inst.Spec.Name}: {kind} for {play.Action} ({play.OwnLen:0.00}s) with {(b == null ? "-" : b.Clip.Name)}");
            return b;
        }

        /// <summary>One of the model's own die clips, null when it has none.</summary>
        static BakedClip OwnClip(Instance inst)
        {
            if (inst.Spec.Die.Length == 0) return null;
            var c = Overlay.Pick(inst, Anim.Die);
            if (c == null || c.Length < 0.05f) return null;
            if (!OwnClips.TryGetValue(c, out var b)) OwnClips[c] = b = new BakedClip { Clip = c };
            return b;
        }

        /// <summary>Does the donor lie at the start and at the end of its clip? Read off its skeleton, by the name where that is not known.</summary>
        static (bool, bool) Down(Instance inst, SyncPlay play)
        {
            if (inst.DonorAvatar == 0) inst.DonorAvatar = RigOf(inst.Donor.GetComponentInChildren<Animator>(true));
            if (inst.DonorAvatar != -1 && Rigs.TryGetValue(inst.DonorAvatar, out var rig) && rig != null)
            {
                var key = (inst.DonorAvatar, play.ClipId);
                if (!Downs.TryGetValue(key, out var d)) Downs[key] = d = (rig.Lying(play.Clip, 0f), rig.Lying(play.Clip, play.Clip.length));
                return d;
            }

            var a = play.Action;
            if (a.Contains("KDb_idle") || a.Contains("KDc_idle")) return (true, true);
            if (a.Contains("KDb_TOhostile") || a.Contains("KDc_TOhostile")) return (true, false);
            var w = a.Split('_');
            int i = Array.FindIndex(w, x => x.Length == 4 && x[1] == 'v' && x[2] == 's');
            if (i < 0 || i + 2 >= w.Length || a.Contains("_oppA")) return (false, false); // oppA: the attacker; KD in its name is its victim's
            bool to = Array.Exists(w, x => x.StartsWith("TOKD", StringComparison.Ordinal)), other = !to && Array.Exists(w, x => x.StartsWith("TO", StringComparison.Ordinal));
            return (w[i + 1].StartsWith("KD", StringComparison.Ordinal), to || (!other && w[i + 2].StartsWith("KD", StringComparison.Ordinal)));
        }

        /// <summary>The move this model died in, when it did: its clip goes on on the ghost. Asked once, at release.</summary>
        internal static SyncPlay TakeDeath(Instance inst, bool entityAlive)
        {
            if (!Plays.TryGetValue(inst.Ptr, out var play) || !ReferenceEquals(play.Inst, inst)) return null;
            Plays.Remove(inst.Ptr);
            bool dead = play.Switched || !entityAlive;
            // killed while it lay on the ground, in whatever move: it stays down (a "die" clip starts standing)
            bool down = dead && play.Baked != null && (play.Own ? play.Kind == OwnKind.Lie || (play.Kind == OwnKind.Fall && play.T > play.OwnLen * 0.6f) : play.Baked.Lying(play.T));
            bool own = play.Baked == null && dead && inst.Spec.Die.Length > 0; // a fallback model that stood or walked just now
            bool take = dead && (play.Baked != null || own) && Time.frameCount - play.Frame <= 15 && (play.Switched || play.Die == CanDieType.Dying || down);
            if (Plugin.CensusOn && (dead || play.Switched) && _deathNotes++ < 60)
                Plugin.Note($"sync death {inst.Spec.Name} e{inst.Entity}: {(take ? "taken" : "not taken")}, {play.Action} ({play.Die}) at {play.T:0.00} of {(play.Baked == null ? 0f : play.Baked.Clip.Length):0.00}s, last seen {Time.frameCount - play.Frame} frames ago, corpse {(play.Corpse == null ? "none" : play.Corpse.name)}");
            if (!take) return null;
            play.DeathT = play.T;
            if (play.Own || play.Baked == null)
            {
                if (play.Own && (play.Kind == OwnKind.Fall || play.Kind == OwnKind.Lie))
                {
                    play.DeathT = play.ShowT;
                    if (play.Kind == OwnKind.Fall && play.OwnLen > 0.05f) play.DeathRate = Math.Clamp(play.Baked.Clip.Length / play.OwnLen, 0.5f, 3f);
                }
                else
                {
                    var die = OwnClip(inst);
                    if (die == null) return null;
                    play.Baked = die;
                    play.Kind = OwnKind.Fall;
                    play.DeathT = 0f;
                    play.DeathBlend = true;
                }
            }

            Deaths++;
            return play;
        }

        internal static void Forget(Instance inst)
        {
            if (Plays.TryGetValue(inst.Ptr, out var play) && ReferenceEquals(play.Inst, inst)) Plays.Remove(inst.Ptr);
        }

        // ---------- what the game leaves of the donor ----------
        static readonly List<(SyncPlay play, float until)> Fallen = new List<(SyncPlay, float)>();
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

            if (_scope != 0) return _scope > 0;
            for (int i = Fallen.Count - 1; i >= 0; i--)
            {
                if (Time.time > Fallen[i].until) Fallen.RemoveAt(i);
                else if (Near(Fallen[i].play)) return true;
            }

            foreach (var p in Plays.Values)
                if (p.Die == CanDieType.Dying && p.Fresh && Near(p)) return true;
            return Overlay.DeadNear(at, radius) || Overlay.NearestAt(at) < 0.1f; // the very place of one of ours
        }

        // The game drops what is left of a unit from its puppet's own code: while that runs it is known whose it is.
        // (SyncPuppet.Destroy starts with a short jump and cannot be hooked: TrySpawnCorpse, which it calls, is.)
        static int _scope, _outer; // 1 = one of ours, -1 = not, 0 = not known
        internal static int Scoped => _scope;
        const int OSyncEntity = 0x70, OReactionEntity = 0x60;

        /// <summary>SyncPuppet.UpdateFrame prefix (its postfix is Frame).</summary>
        public static void SyncBegin(SyncPuppet __instance)
        {
            Scope(__instance);
            EffectsBegin(__instance.Pointer);
        }

        static void Scope(SyncPuppet p) => _scope = Overlay.Ours(*(int*)((byte*)p.Pointer + OSyncEntity)) ? 1 : -1;

        /// <summary>SyncPuppet.TrySpawnCorpse, called from its UpdateFrame and from its Destroy.</summary>
        public static void CorpseBegin(SyncPuppet __instance)
        {
            _outer = _scope;
            Scope(__instance);
        }

        public static void CorpseEnd() => _scope = _outer;

        /// <summary>ReactionVisualPuppet.SpawnCorpse and SetupAnimatedCorpseSpectacle: deaths outside a paired move.</summary>
        public static void ReactionBegin(Assets.Code.Gameplay.Puppet.ReactionVisualPuppet __instance) => _scope = Overlay.Ours(*(int*)((byte*)__instance.Pointer + OReactionEntity)) ? 1 : -1;
        public static void ReactionEnd() => _scope = 0;

        /// <summary>SetupAnimatedCorpseSpectacle prefix: the killed soldier's puppet has just taken its corpse object.</summary>
        public static void SpectacleBegin(Assets.Code.Gameplay.Puppet.ReactionVisualPuppet __instance)
        {
            ReactionBegin(__instance);
            if (_scope <= 0) return;
            try
            {
                Felled.Took(__instance);
            }
            catch (Exception e)
            {
                Fault("corpse object", e);
            }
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
                Fault("corpse", e);
                return true;
            }
        }

        /// <summary>VisualPuppetCorpseHelper.SpawnFragments prefix: no limbs of the donor fly off our model.
        /// The method opens with "no list: return", a jump inside the bytes the detour moves: taken, it lands in garbage and the
        /// game dies without a message. So a call without a list must never reach the original.</summary>
        public static bool Fragments(Il2CppSystem.Collections.Generic.List<GameObject> fragments, Pose pose)
        {
            if (fragments == null) return false;
            try
            {
                bool ours = OurDeath(pose.position, 1.2f);
                if (Plugin.CensusOn && Overlay.NearestAt(pose.position) < 6f && _fragmentNotes++ < 60) Plugin.Note($"sync fragments: ours {ours} (scope {_scope}), at {pose.position.ToString("F2")}, {Overlay.Nearest(pose.position)}");
                if (!ours) return true;
                FragmentsStopped++;
                return false;
            }
            catch (Exception e)
            {
                Fault("fragments", e);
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
                if (Felled.Corpse(Body(t).gameObject.Pointer))
                {
                    LimbsStopped++;
                    return false;
                }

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
                Fault("limb", e);
            }

            return true;
        }

        /// <summary>VisualPuppetCorpseHelper.SpawnDebris prefix (armour pieces and weapons, pooled): whose are they? By the body the
        /// piece comes from: its hand may be 2 m from where the body stands. While the game makes the piece, Felled.PieceHidden keeps
        /// it out of the picture: it is drawn by the entity renderer, switching its renderers off does nothing.</summary>
        public static void DebrisBegin(Transform root)
        {
            Felled.Piece = Felled.KeptOut = 0;
            try
            {
                var body = root == null ? null : Body(root);
                bool ours = body != null && (OurDeath(body.position, 1.2f) || Overlay.Of(body.gameObject.Pointer) != null);
                Felled.Piece = ours ? 1 : -1;
            }
            catch (Exception e)
            {
                Fault("debris", e);
            }
        }

        /// <summary>SpawnDebris postfix: unseen from our models, seen again for the next user.</summary>
        public static void Debris(GameObject __result, Transform root)
        {
            bool ours = Felled.Piece > 0;
            int kept = Felled.KeptOut;
            Felled.Piece = Felled.KeptOut = 0;
            try
            {
                if (__result == null) return;
                var body = root == null ? null : Body(root);
                if (Plugin.CensusOn && body != null && Overlay.NearestAt(body.position) < 6f && _debrisNotes++ < 240)
                    Plugin.Note($"sync debris {__result.name}: ours {ours} (scope {_scope}, kept out of the entity renderer {kept}x), body {body.name} at {body.position.ToString("F2")}, {Overlay.Nearest(body.position)}");
                // a piece used again for us may have been made visible in between: always set it when it is ours
                if (!Felled.Mark(__result, ours)) return;
                foreach (var x in __result.GetComponentsInChildren<Renderer>(true)) x.forceRenderingOff = ours;
            }
            catch (Exception e)
            {
                Fault("debris", e);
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
            if (!play.Own && play.Switched && play.Fresh && play.Clip != null && play.Corpse != null && play.ClipId != play.CorpseClipId)
            {
                play.CorpseClipId = play.ClipId;
                var an = play.Corpse.GetComponentInChildren<Animator>(true);
                var b = an == null ? null : Bake(play.Inst, play.Clip, play.ClipId, RigOf(an));
                if (Plugin.CensusOn && _corpseNotes++ < 40)
                    Plugin.Note($"sync corpse clip {g.Spec.Name} e{g.Entity}: {play.Clip.name} at {play.T:0.00} of {play.Clip.length:0.00}s, {(b == null ? "NOT shown" : "shown")}");
                if (b != null) play.CorpseBaked = b;
            }

            if (play.CorpseBaked == null)
            {
                g.T = Math.Min(g.T + dt * (play.Own ? play.DeathRate : play.Rate), g.Sync.Clip.Length);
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
            ById.Clear();
            Plays.Clear();
            Baked.Clear();
            OwnClips.Clear();
            Downs.Clear();
            Turns.Clear();
            Fallen.Clear();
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
        static readonly Dictionary<(int avatar, int clip, string model, float height, bool mirrored), BakedClip> Baked = new Dictionary<(int, int, string, float, bool), BakedClip>();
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

        /// <summary>
        /// Is this figure shown the donor's moves in a mirror? When its blade is in one hand and the donor strikes with the other. Asked first
        /// while the donor is there (his name says who he is; the corpse that takes his place has another), and kept.
        /// </summary>
        static bool Mirrored(Instance inst)
        {
            bool left = LeftHanded && inst.Spec.LeftHanded;
            if (!left && !(MirrorRightHanded && inst.Spec.RightHanded)) return false;
            if (inst.Hand == 0 && inst.Donor != null)
            {
                var n = inst.Donor.name;
                inst.HandDonor = Array.Find(left ? RightHanded : LeftStriking, x => n.StartsWith(x, StringComparison.Ordinal));
                inst.Hand = inst.HandDonor != null ? 1 : -1;
            }

            return inst.Hand == 1;
        }

        /// <summary>A move that is not mirrored for a model whose others are.</summary>
        static bool Stays(Instance inst, string clip) => inst.Spec.LeftHanded ? NotMirrored.Contains(clip) : NotMirroredLeft.Contains(inst.HandDonor + "/" + clip);

        static BakedClip Bake(Instance inst, AnimationClip clip, int clipId)
        {
            if (inst.DonorAvatar == 0) inst.DonorAvatar = RigOf(inst.Donor.GetComponentInChildren<Animator>(true));
            return Bake(inst, clip, clipId, inst.DonorAvatar);
        }

        static BakedClip Bake(Instance inst, AnimationClip clip, int clipId, int avatar)
        {
            if (avatar == -1 || !Rigs.TryGetValue(avatar, out var rig) || rig == null) return null;
            var key = (avatar, clipId, inst.Key ?? inst.Spec.Name, inst.Height, Mirrored(inst) && !Stays(inst, clip.name));
            if (Baked.TryGetValue(key, out var b)) return b;
            Shown++;
            float len = clip.length;
            int nj = inst.M.JointCount, frames = Math.Max(2, (int)Math.Ceiling(len * 30f) + 1);
            var mk = (key.Item1, key.Item3, key.Item4);
            if (!Turns.TryGetValue(mk, out var map)) Turns[mk] = map = Turn.For(inst, rig);
            b = new BakedClip
            {
                Mirrored = key.Item5,
                Source = clip, Rig = rig, Map = map, Done = new bool[frames],
                Clip = new Clip { Name = clip.name, Fps = 30f, Frames = frames, Loop = clip.isLooping, Data = new float[frames * nj * 10] },
            };
            if (b.Map == null) b = null;
            else if (b.Mirrored) MirroredShown++;
            Baked[key] = b;
            return b;
        }

        /// <summary>[Test] PoseLog: one line per pose with a checksum of its numbers, so that two versions can be compared (tools/pose_compare.py).</summary>
        internal static bool PoseLog;
        static System.IO.StreamWriter _poses;

        static void LogPose(BakedClip b, int i)
        {
            _poses ??= new System.IO.StreamWriter(System.IO.Path.Combine(Plugin.DebugDir, "poses.tsv")) { AutoFlush = true };
            var bytes = MemoryMarshal.AsBytes(new ReadOnlySpan<float>(b.Clip.Data, i * b.Map.Joints * 10, b.Map.Joints * 10));
            uint h = 2166136261;
            foreach (byte x in bytes) h = (h ^ x) * 16777619;
            _poses.WriteLine($"{b.Map.Name}\t{b.Rig.Root.name}\t{b.Clip.Name}\t{i}\t{h:x8}");
        }

        internal sealed class BakedClip
        {
            public Clip Clip;
            public AnimationClip Source;
            public DonorRig Rig;
            public Turn Map;
            /// <summary>Shown mirrored left to right: for a model that holds its weapon in the other hand than the donor strikes with.</summary>
            public bool Mirrored;
            public bool[] Done;

            /// <summary>Are the hips below half their standing height at this time?</summary>
            public bool Lying(float t)
            {
                return Rig.Lying(Source, Math.Clamp(t, 0f, Source.length));
            }

            /// <summary>Makes sure the two frames around a time are there.</summary>
            public void Need(float t)
            {
                if (Source == null) return; // a clip of the model's own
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
                Map.Write(Rig, Clip.Data, i * Map.Joints * 10, Mirrored);
                if (PoseLog) LogPose(this, i);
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

            public bool Lying(AnimationClip clip, float t)
            {
                Pose(clip, t);
                return Hip.Y < Pos0[Skeleton.Pelvis].Y * 0.5f;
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
            /// <summary>The model and its size, for PoseLog.</summary>
            public string Name;
            int[] _parents, _role;
            /// <summary>What a joint moves with (its parent, but see Loose) and the order to go through them.</summary>
            int[] _with, _order;
            string[] _names;
            Quaternion[] _bind, _pre, _bindLocal, _rot;
            /// <summary>The same for a donor that lies on the ground: a hunched back is straight then, a tail lies as in the die clip.</summary>
            Quaternion[] _preLie, _localLie;
            Vector3[] _bindPos, _local, _pos;
            float[] _rest;
            Quaternion _invYaw;
            float _hip;
            int _pelvis;
            bool[] _lies;

            public static Turn For(Instance inst, DonorRig rig)
            {
                var m = inst.M;
                var role = Skeleton.For(m);
                if (role == null) return null;
                int nj = m.JointCount;
                var t = new Turn
                {
                    Name = $"{inst.Spec.Name}\t{inst.Height:0.000}", Joints = nj, _names = m.JointNames, _parents = m.Parents, _role = role, _rest = m.Rest, _bind = new Quaternion[nj], _pre = new Quaternion[nj], _bindLocal = new Quaternion[nj],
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
                bool posed = t.Reference(inst, at);
                Vector3 P(int r) => Vector3.Transform(t._bindPos[at[r]], yaw);
                Vector3 Flat(Vector3 v) => new Vector3(v.X, 0f, v.Z);
                // (an idle pose faces the front already, one hip forward)
                var turn = posed ? Quaternion.Identity : Between(Flat(P(Skeleton.LThigh) - P(Skeleton.RThigh)), Flat(rig.Pos0[Skeleton.LThigh] - rig.Pos0[Skeleton.RThigh]));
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

                // a hunched trunk, hips included, is laid down as one piece (joint by joint it tears round bodies)
                float hunch = 0f;
                var straight = turn;
                foreach (int top in new[] { Skeleton.Neck, 3, Skeleton.Head, 2, 1 })
                {
                    if (at[top] < 0) continue;
                    var own = Vector3.Transform(P(top) - P(Skeleton.Pelvis), turn);
                    var don = rig.Pos0[top] - rig.Pos0[Skeleton.Pelvis];
                    if (own.Length() > 1e-4f && don.Length() > 1e-4f)
                    {
                        var q = Between(own, don);
                        hunch = 2f * (float)Math.Acos(Math.Min(1f, Math.Abs(q.W))) * 57.3f;
                        straight = q * turn;
                    }

                    break;
                }

                for (int j = 0; j < nj; j++)
                {
                    int p = m.Parents[j], r = role[j];
                    var ip = p >= 0 ? Quaternion.Conjugate(t._bind[p]) : Quaternion.Identity;
                    t._bindLocal[j] = ip * t._bind[j];
                    t._local[j] = p >= 0 ? Vector3.Transform(t._bindPos[j] - t._bindPos[p], ip) : t._bindPos[j];
                    // object space rotation = donor now * pre
                    if (r >= 0 && r <= Skeleton.Head) (t._preLie ??= new Quaternion[nj])[j] = Quaternion.Conjugate(rig.Rot0[r]) * straight * yaw * t._bind[j];
                    if (r >= 0) t._pre[j] = Quaternion.Conjugate(rig.Rot0[r]) * align[r] * yaw * t._bind[j];
                }

                if (hunch < 25f) t._preLie = null; // a straight back needs none of it
                t.Extra(inst);
                t.Loose(inst, at);
                t.Tails(at);
                float Leg(Func<int, Vector3> q) => (q(Skeleton.LThigh) - q(Skeleton.LCalf)).Length() + (at[Skeleton.LFoot] < 0 ? 0f : (q(Skeleton.LCalf) - q(Skeleton.LFoot)).Length());
                float ratio = s * Leg(P) / Leg(r => rig.Pos0[r]);
                t._hip = ratio / s;
                t._pelvis = at[Skeleton.Pelvis];
                Plugin.Note($"sync moves: {inst.Spec.Name} on {rig.Root.name}: scale {s:0.000}, leg ratio {ratio:0.00}, back bent by {hunch:0} degrees, first turned by {2f * Math.Acos(Math.Min(1f, Math.Abs(turn.W))) * 57.3f:0} degrees");
                return t;
            }

            /// <summary>
            /// The assembled body all turns start from: the bind pose, unless that is no body. Some stand-ins were skinned part
            /// by part in different places (their joints exist twice, "..__bind24"): the first idle frame serves for those.
            /// (tools/sync_check.py measures all models for tears.)
            /// </summary>
            bool Reference(Instance inst, int[] at)
            {
                var m = inst.M;
                if (inst.Spec.Idle.Length == 0 || !m.Clips.TryGetValue(inst.Spec.Idle[0], out var idle)) return false;
                var rest = new Clip { Fps = 30f, Frames = 1, Data = m.Rest };
                int off = 0;
                foreach (int j in at)
                {
                    if (j < 0) continue;
                    var (q, p) = At(rest, j);
                    if ((p - _bindPos[j]).Length() > 0.02f * m.Height || Math.Abs(Quaternion.Dot(q, _bind[j])) < 0.9976f) off++; // 8 degrees
                }

                if (off == 0) return false;
                for (int j = 0; j < Joints; j++) (_bind[j], _bindPos[j]) = At(idle, j);
                Plugin.Note($"sync moves: {inst.Spec.Name}: {off} joints stand elsewhere than their bind pose says, turned from the idle pose instead");
                return true;
            }

            /// <summary>What no donor bone moves (fingers, a second pair of arms, a tail) is held as in the idle clip, not as in the bind pose.</summary>
            void Extra(Instance inst)
            {
                _lies = new bool[Joints];
                if (inst.Spec.Idle.Length == 0 || !inst.M.Clips.TryGetValue(inst.Spec.Idle[0], out var idle)) return;
                Clip die = null;
                foreach (var n in inst.Spec.Die)
                    if (die == null && inst.M.Clips.TryGetValue(n, out var dc) && dc != null && dc.Frames > 1) die = dc;
                var carries = new bool[Joints]; // has a mapped joint further out: part of the measured limb
                for (int j = 0; j < Joints; j++)
                    if (_role[j] >= 0)
                        for (int a = _parents[j]; a >= 0; a = _parents[a]) carries[a] = true;
                for (int j = 0; j < Joints; j++)
                {
                    if (_role[j] >= 0 || carries[j] || _parents[j] < 0) continue;
                    int o = j * 10;
                    if (Math.Abs(idle.Data[o + 7] - 1f) > 0.02f || Math.Abs(_rest[o + 7] - 1f) > 0.02f) continue;
                    _bindLocal[j] = Quaternion.Normalize(new Quaternion(idle.Data[o + 3], idle.Data[o + 4], idle.Data[o + 5], idle.Data[o + 6]));
                    _local[j] = new Vector3(idle.Data[o], idle.Data[o + 1], idle.Data[o + 2]);
                    if (die == null) continue;
                    int e = (die.Frames - 1) * Joints * 10 + o;
                    (_localLie ??= (Quaternion[])_bindLocal.Clone())[j] = Quaternion.Normalize(new Quaternion(die.Data[e + 3], die.Data[e + 4], die.Data[e + 5], die.Data[e + 6]));
                    _lies[j] = true;
                }
            }

            /// <summary>
            /// Parts that hang on the skeleton's root beside the hips (skirts, capes, on some models the spine or a staff)
            /// are moved by the model's own clips, not by the hips. Here they go with the hips, a weapon with the hand that
            /// holds it (Holder).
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
                    int hand = _role[j] < 0 ? Holder(inst, at, j) : -1;
                    if (hand >= 0 && m.Clips.TryGetValue(inst.Spec.Idle[0], out var idle))
                    {
                        w = hand;
                        (q, p) = At(idle, j);
                        (wq, wp) = At(idle, w);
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

            /// <summary>On the ground a tail trails along the body, away from the head: as held in the idle clip it would stand up from a body on its belly.</summary>
            void Tails(int[] at)
            {
                int top = -1;
                foreach (int r in new[] { Skeleton.Neck, 3, Skeleton.Head, 2, 1 })
                    if (top < 0) top = at[r];
                if (top < 0) return;
                var m = _names;
                bool Tail(int j) => j >= 0 && m[j].IndexOf("tail", StringComparison.OrdinalIgnoreCase) >= 0;
                for (int j = 0; j < Joints; j++)
                {
                    if (!Tail(j) || Tail(_with[j]) || _with[j] < 0 || _role[j] >= 0) continue;
                    // its tip, in the space of what it hangs on
                    var rot = new Dictionary<int, Quaternion> { [j] = _bindLocal[j] };
                    var pos = new Dictionary<int, Vector3> { [j] = Vector3.Zero };
                    var tip = Vector3.Zero;
                    for (int k = j + 1; k < Joints; k++)
                    {
                        if (!Tail(k) || !rot.TryGetValue(_with[k], out var pr)) continue;
                        rot[k] = pr * _bindLocal[k];
                        pos[k] = pos[_with[k]] + Vector3.Transform(_local[k], pr);
                        if (pos[k].Length() > tip.Length()) tip = pos[k];
                    }

                    var along = Vector3.Transform(_bindPos[at[Skeleton.Pelvis]] - _bindPos[top], Quaternion.Conjugate(_bind[_with[j]]));
                    if (tip.Length() < 1e-3f || along.Length() < 1e-3f) continue;
                    (_localLie ??= (Quaternion[])_bindLocal.Clone())[j] = Quaternion.Normalize(Between(tip, along) * _bindLocal[j]);
                    _lies[j] = true;
                    foreach (int k in rot.Keys)
                        if (k != j) _lies[k] = false;
                }
            }

            /// <summary>
            /// The hand that holds a loose part, -1 when it hangs on the hips. Measured in the model's own clips: what hangs on
            /// the hips stays within 6 % of the model's height of its place there (a cape), a held weapon wanders by 25 %.
            /// </summary>
            int Holder(Instance inst, int[] at, int j)
            {
                if (inst.Spec.Idle.Length == 0) return -1;
                var frames = new List<Clip>();
                foreach (var names in new[] { inst.Spec.Idle, inst.Spec.Melee })
                    for (int n = 0; n < Math.Min(2, names.Length); n++)
                        if (inst.M.Clips.TryGetValue(names[n], out var c) && c != null)
                            for (int k = 0; k < 6; k++)
                            {
                                int f = (c.Frames - 1) * k / 5;
                                var one = new float[Joints * 10];
                                Array.Copy(c.Data, f * Joints * 10, one, 0, one.Length);
                                frames.Add(new Clip { Fps = 30f, Frames = 1, Data = one });
                            }

                float Spread(int to)
                {
                    var sum = Vector3.Zero;
                    float sq = 0f;
                    foreach (var f in frames)
                    {
                        var (q, p) = At(f, j);
                        var (hq, hp) = At(f, to);
                        var v = Vector3.Transform(p - hp, Quaternion.Conjugate(hq));
                        sum += v;
                        sq += v.LengthSquared();
                    }

                    sum /= frames.Count;
                    return (float)Math.Sqrt(Math.Max(0f, sq / frames.Count - sum.LengthSquared()));
                }

                if (frames.Count == 0 || Spread(at[Skeleton.Pelvis]) < 0.1f * inst.M.Height) return -1;
                int best = -1;
                float least = float.MaxValue; // the nearer one on average: some change hands in the middle of a blow
                foreach (int r in new[] { Skeleton.LHand, Skeleton.RHand })
                {
                    if (at[r] < 0) continue;
                    float x = 0f;
                    foreach (var f in frames) x += (At(f, j).Item2 - At(f, at[r]).Item2).Length();
                    if (x >= least) continue;
                    least = x;
                    best = at[r];
                }

                return best;
            }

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

            /// <summary>A rotation seen in a mirror that stands along the body, from front to back.</summary>
            internal static Quaternion Flip(Quaternion q) => new Quaternion(q.X, -q.Y, -q.Z, q.W);

            /// <summary>
            /// How a donor bone is turned now. Mirrored: what the bone of the other side has turned since the rest pose, seen in the mirror, on
            /// top of this side's own rest (a rest pose is the same left and right, its bones' axes need not be).
            /// </summary>
            static Quaternion Now(DonorRig rig, int r, bool mirrored)
            {
                if (!mirrored) return rig.Rot[r];
                int o = r <= Skeleton.Head ? r : r < 14 ? r + 8 : r - 8;
                return Flip(rig.Rot[o] * Quaternion.Conjugate(rig.Rot0[o])) * rig.Rot0[r];
            }

            public void Write(DonorRig rig, float[] d, int at, bool mirrored)
            {
                // how far down the donor is: 0 = on its feet (its hips above 3/4 of their standing height), 1 = on the ground
                float lie = Math.Clamp((0.75f - rig.Hip.Y / rig.Pos0[Skeleton.Pelvis].Y) / 0.35f, 0f, 1f);
                foreach (int j in _order)
                {
                    int w = _with[j], r = _role[j];
                    var pre = _pre[j];
                    if (lie > 0f && _preLie != null && r >= 0 && r <= Skeleton.Head) pre = Quaternion.Slerp(pre, _preLie[j], lie);
                    var local = lie > 0f && _lies[j] ? Quaternion.Slerp(_bindLocal[j], _localLie[j], lie) : _bindLocal[j];
                    _rot[j] = r >= 0 ? Quaternion.Normalize(_invYaw * Now(rig, r, mirrored) * pre) : w >= 0 ? Quaternion.Normalize(_rot[w] * local) : _bind[j];
                    _pos[j] = w >= 0 ? _pos[w] + Vector3.Transform(_local[j], _rot[w]) : _local[j];
                }

                var hip = mirrored ? new Vector3(-rig.Hip.X, rig.Hip.Y, rig.Hip.Z) : rig.Hip;
                var shift = Vector3.Transform(hip * _hip, _invYaw) - _pos[_pelvis];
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
            // 3ds Max Biped (Ultimate Apocalypse) with arms of other names: Possessed (claw and tentacle), Blue Horror
            ("bip01 pelvis,bip01 spine,bip01 spine1,bip01 spine2,bip01 neck,bone_mutant_head,bip01 l clavicle,bone_tentacle_l01,bone_tentacle_l02,bone_tentacle_l03,bip01 l thigh,bip01 l calf,bip01 l foot,bip01 l toe0,"
                + "bip01 r clavicle,bone_upperclaw_r,bone_lowerclaw_r,bone_clawhand_r,bip01 r thigh,bip01 r calf,bip01 r foot,bip01 r toe0").Split(','),
            Sides("bip01 pelvis,bip01 spine,bip01 spine1,bip01 spine2,bip01 neck,bip01 head", ",bone_#_upperarm,bone_#_forearm,bone_#_hand,bip01 # thigh,bip01 # calf,bip01 # foot,bip01 # toe0", "l", "r"),
            // 3ds Max Biped, plain; then with the hips on the root (Pathfinder)
            Sides("bip01 pelvis,bip01 spine,bip01 spine1,bip01 spine2,bip01 neck,bip01 head",
                "bip01 # clavicle,bip01 # upperarm,bip01 # forearm,bip01 # hand,bip01 # thigh,bip01 # calf,bip01 # foot,bip01 # toe0", "l", "r"),
            Sides("bip01,bip01 spine,bip01 spine1,bip01 spine2,bip01 neck,bip01 head", "bip01 # clavicle,bip01 # upperarm,bip01 # forearm,bip01 # hand,bip01 # thigh,bip01 # calf,bip01 # foot,bip01 # toe0", "l", "r"),
            // Dark Eldar Slave; Haemonculus and Wrack
            Sides("ts_pelvis,ts_spine_1,,ts_spine_2,ts_neck,ts_head", "ts_shoulder_#,ts_upperarm_#,ts_lowerarm_#,ts_hand_#,ts_upperleg_#,ts_lowerleg_#,ts_foot_#,ts_toe_#", "l", "r"),
            Sides("hmc_pelvis,hmc_spine_1,,hmc_spine_2,hmc_neck,hmc_head", "hmc_shoulder_#,hmc_upperarm_#,hmc_lowerarm_#,hmc_hand_#,hmc_upperleg_#,hmc_lowerleg_#,hmc_foot_#,hmc_toe_#", "l", "r"),
            // Tyranid Warrior
            Sides("warrior_pelvis,warrior_spine 01,,warrior_spine 02,warrior_neck,warrior_head", ",warrior_armmain# 01,warrior_armmain# 02,warrior_armmain# 03,warrior_leg# 01,warrior_leg# 02,warrior_leg# foot,", "l", "r"),
            // Dawn of War II's Tyranid Warrior: of its two pairs of arms the upper one with the talons fights, the other holds the gun
            Sides("bip01 pelvis,bip01 spine,bip01 spine1,bip01 spine3,bip01 neck,bip01 head", "bip01 u# clavicle,bip01 u# upperarm,bip01 u# lowerarm,bip01 u# hand,bip01 # thigh,bip01 # calf,bip01 # foot,bip01 # toe0", "l", "r"),
            // the Seraphim Superior stand-in
            Sides("ads_zph_rootshjnt,ads_zph_spine1_m,ads_zph_spine1part1_m,ads_zph_spine_02shjnt,ads_zph_neck_m,ads_zph_head_m",
                "ads_zph_scapula_#,ads_zph_shoulder_#,ads_zph_elbow_#,ads_zph_wrist_#,ads_zph_hip_#,ads_zph_knee_#,ads_zph_ankle_#,ads_zph_toes_#", "l", "r"),
            // Dawn of War III Eldar
            Sides("root_m,spine1_m,,chest_m,neck_m,head_m", "scapula_#,shoulder_#,elbow_#,wrist_#,hip_#,knee_#,ankle_#,toes_#", "l", "r"),
            // Space Marine 2 (walkers and birds are kept out in For)
            Sides("centre,backdown,backmiddle,backup,neck,head", "clavicle#,arm1#,arm2#,hand#,leg1#,leg2#,foot1#,foot2#", "l", "r"),
            // print kits rigged by this project (docs/chaos-legions-plan.md)
            Sides("pelvis,spine,,chest,neck,head", ",uarm#,farm#,hand#,thigh#,calf#,foot#,", "l", "r"),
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

                bool ok = true;
                foreach (var r in Must) ok &= have[r];
                // these names are also those of a Helbrute without hands and of a Lord of Change with a neck of five bones
                if (f[Pelvis] == "centre") ok &= have[Neck] && have[LHand] && have[RHand];
                // and these also those of the Lictor, the Carnifex and the Hive Tyrant, who fight with clips of their own
                if (f[LForearm] == "bip01 ul lowerarm") ok &= Array.Exists(m.JointNames, n => n.Equals("bip01 ven chain01", StringComparison.OrdinalIgnoreCase));
                if (!ok) continue;
                role = got;
                break;
            }

            role ??= ShJnt(m);
            if (role != null && !Stands(m, role)) role = null;
            Known[m] = role;
            return role;
        }

        static readonly System.Text.RegularExpressions.Regex
            Limb = new System.Text.RegularExpressions.Regex(@"_(l|r|left|right)_?(top_?arms(?:_melee)?|upperarms|big_arm|frontarms|mid_arms|arms?)_(clavicle|shoulder|elbow1?|wrist)shjnt$"),
            Leg = new System.Text.RegularExpressions.Regex(@"_(l|r|left|right)_?legs?_(hip|knee1?|ankle|ball)shjnt$"),
            Trunk = new System.Text.RegularExpressions.Regex(@"_spine_(top|\d\d|\d\d_\d\d)shjnt$");
        // of several pairs of arms the first of these fights
        static readonly string[] Pairs = { "toparms", "top_arms_melee", "upperarms", "big_arm", "frontarms", "mid_arms", "arms", "arm" };

        /// <summary>The Battlesector and Space Marine 2 stand-ins: "&lt;model&gt;_l_arms_ElbowSHJnt", one scheme with a different prefix on each.</summary>
        static int[] ShJnt(TyrModel m)
        {
            int nj = m.JointCount;
            var n = new string[nj];
            for (int j = 0; j < nj; j++) n[j] = "_" + m.JointNames[j].Substring(m.JointNames[j].LastIndexOf(':') + 1).ToLowerInvariant();
            int root = Array.FindIndex(n, x => x.EndsWith("_rootshjnt", StringComparison.Ordinal));
            if (root < 0) return null;
            var role = new int[nj];
            Array.Fill(role, -1);
            var have = new bool[Roles];
            void Set(int j, int r)
            {
                if (j < 0 || have[r] || role[j] >= 0) return;
                role[j] = r;
                have[r] = true;
            }

            Set(root, Pelvis);
            int pair = Array.FindIndex(Pairs, p => Array.Exists(n, x => Limb.Match(x) is var k && k.Success && k.Groups[2].Value == p));
            var spine = new List<int>();
            for (int j = 0; j < nj; j++)
            {
                var a = Limb.Match(n[j]);
                if (a.Success && a.Groups[2].Value == Pairs[pair])
                    Set(j, (a.Groups[1].Value[0] == 'l' ? 6 : 14) + (a.Groups[3].Value[0] switch { 'c' => 0, 's' => 1, 'e' => 2, _ => 3 }));
                var l = Leg.Match(n[j]);
                if (l.Success) Set(j, (l.Groups[1].Value[0] == 'l' ? 10 : 18) + (l.Groups[2].Value[0] switch { 'h' => 0, 'k' => 1, 'a' => 2, _ => 3 }));
                if (Trunk.IsMatch(n[j])) spine.Add(j);
            }

            if (spine.Count > 0) Set(spine[0], 1);
            if (spine.Count > 1) Set(spine[^1], 3);
            if (spine.Count > 2) Set(spine[spine.Count / 2], 2);
            int Named(params string[] ends)
            {
                foreach (var e in ends)
                {
                    int j = Array.FindIndex(n, x => x.EndsWith(e, StringComparison.Ordinal));
                    if (j >= 0) return j;
                }

                return -1;
            }

            Set(Named("_neck_01_01shjnt", "_neck_auxshjnt"), Neck);
            Set(Named("_head_auxshjnt", "_head_01_01shjnt", "_neck_01_02shjnt"), Head);
            foreach (var r in Must)
                if (!have[r]) return null;
            return role;
        }

        /// <summary>
        /// A person on its own two feet? A rider, a tank's crew or something on a disc has the bones too, but only the
        /// figure on top would be thrown about; and a walker on spider legs has its knees above its hips.
        /// </summary>
        static bool Stands(TyrModel m, int[] role)
        {
            var at = new int[Roles];
            Array.Fill(at, -1);
            var ys = new float[m.JointCount];
            for (int j = 0; j < m.JointCount; j++)
            {
                if (role[j] >= 0) at[role[j]] = j;
                var b = m.Bindposes[j];
                ys[j] = -(b.m01 * b.m03 + b.m11 * b.m13 + b.m21 * b.m23) / Math.Max(1e-6f, b.m01 * b.m01 + b.m11 * b.m11 + b.m21 * b.m21);
            }

            var sorted = (float[])ys.Clone();
            Array.Sort(sorted);
            float h = sorted[(int)((sorted.Length - 1) * 0.98f)] - Math.Min(0f, sorted[0]);
            bool feet = at[LFoot] >= 0;
            float low = Math.Min(ys[at[feet ? LFoot : LCalf]], ys[at[feet ? RFoot : LCalf + 8]]);
            // a second set of hips: the mount it sits on
            bool mount = Array.Exists(m.JointNames, n => n.StartsWith("bip02 pelvis", StringComparison.OrdinalIgnoreCase) || n == "DISC");
            bool ok = !mount && h > 0.01f && ys[at[LThigh]] - ys[at[LCalf]] > 0.04f * h && low < (feet ? 0.3f : 0.45f) * h && ys[at[Pelvis]] - low > 0.1f * h;
            if (!ok) Plugin.Note($"sync moves: {m.Name}: a humanoid that does not stand on its feet (lowest foot {low / h:0.00}, knee {(ys[at[LThigh]] - ys[at[LCalf]]) / h:0.00} below the hip, of its height{(mount ? ", a mount" : "")}): it plays its own clips");
            return ok;
        }

        // hips, thighs, calves and upper arms it must have; the rest is bridged
        static readonly int[] Must = { 0, 7, 10, 11, 15, 18, 19 };
    }
}
