using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using HarmonyLib;
using KingArt.BattleLib.Combat;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>One turning part of a model (mapping.json "aim"): a joint that turns left and right, how far to each
    /// side in degrees (360 = all the way round), and the joints under it that tilt.</summary>
    internal sealed class AimPart
    {
        public string Yaw;
        public float Arc = 360f;
        public float Left = 360f, Right = 360f; // the limit to each side, seen along the model's front; only for a gun with an arc under 180
        public float Down = 30f;    // how far it may tilt down
        public float Front;         // where the gun looks in its zero pose, degrees from the model's front (180 = backwards)
        public string[] Pitch = Array.Empty<string>();
    }

    /// <summary>What the simulation says one entity's weapons were doing at the end of a tick.</summary>
    internal struct WeaponSnap
    {
        public bool Ranged, Melee;  // a ranged / melee weapon of it is attacking
        public int Shots;           // attacks begun since it is watched (counts up)
        public bool HasTarget;
        public int Target;          // entity id, or -1 for a place on the ground
        public float X, Y;          // map position of the target
    }

    /// <summary>
    /// Attack states for models without a VisualPuppetController: commanders, vehicles and buildings. The infantry's
    /// animation layer tells Overlay when a trooper shoots or strikes; these have none, so they stood in their idle clip
    /// through every fight. What their weapons do is read from the simulation (CombatSystem), on its own thread at the end
    /// of each tick, where nothing changes under the reader, and only for the entities that have such an overlay.
    /// The main thread gets a finished table by one reference swap; no lock is held on either side for longer than that.
    /// </summary>
    internal static class Combat
    {
        internal static bool On = true;
        const WeaponState Attacks = WeaponState.Attacking | WeaponState.Bursting | WeaponState.InDuration |
                                    WeaponState.SwipingToLeft | WeaponState.SwipingToRight;

        static readonly HashSet<int> Watched = new HashSet<int>();
        static volatile int[] _watch = Array.Empty<int>();
        static volatile Dictionary<int, WeaponSnap> _now = new Dictionary<int, WeaponSnap>();
        // simulation thread only
        static readonly Dictionary<int, (bool attacking, int shots)> Before = new Dictionary<int, (bool, int)>();
        static Il2CppSystem.Collections.Generic.List<WeaponModelId> _ids;
        static int _failures;
        static readonly HashSet<int> Told = new HashSet<int>();

        internal static void Install(Harmony h)
        {
            if (!On) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(CombatSystem), "FinalizeTick"), postfix: new HarmonyMethod(typeof(Combat), nameof(Tick)));
                Plugin.Note("hooked CombatSystem.FinalizeTick (attack states)");
            }
            catch (Exception e)
            {
                On = false;
                Plugin.Note("attack states off, could not hook CombatSystem.FinalizeTick: " + e.Message);
            }
        }

        internal static void Watch(int entity)
        {
            if (On && Watched.Add(entity)) Publish();
        }

        internal static void Forget(int entity)
        {
            if (Watched.Remove(entity)) Publish();
        }

        static void Publish()
        {
            var a = new int[Watched.Count];
            Watched.CopyTo(a);
            _watch = a;
        }

        internal static bool TryGet(int entity, out WeaponSnap s) => _now.TryGetValue(entity, out s);

        /// <summary>CombatSystem.FinalizeTick postfix (simulation thread, 16 a second).</summary>
        public static void Tick(CombatSystem __instance)
        {
            if (!On || __instance == null) return;
            Extras.Read(__instance);
            Marks.Read();
            var watch = _watch;
            var next = new Dictionary<int, WeaponSnap>(watch.Length);
            try
            {
                if (_ids == null) _ids = new Il2CppSystem.Collections.Generic.List<WeaponModelId>();
                var infos = WeaponModel.TargetInfos;
                _table = infos == null ? IntPtr.Zero : infos.Pointer;
                foreach (var entity in watch)
                {
                    var s = Read(__instance, entity);
                    bool attacking = s.Ranged || s.Melee;
                    Before.TryGetValue(entity, out var b);
                    if (attacking && !b.attacking) b.shots++;
                    Before[entity] = (attacking, b.shots);
                    s.Shots = b.shots;
                    next[entity] = s;
                }

                if (Before.Count > watch.Length + 200)
                {
                    Before.Clear();
                    Keep.Clear();
                }
            }
            catch (Exception e)
            {
                // a battle being torn down may refuse once; a refusal every tick means the game's data changed
                if (++_failures <= 3) Plugin.Note("attack states: " + e.Message);
                if (_failures > 200)
                {
                    On = false;
                    Plugin.Note("attack states off after 200 failed ticks");
                }

                return;
            }

            _now = next;
        }

        /// <summary>
        /// The first of a weapon's current targets. A target is a number into one table of structs for all weapons
        /// (WeaponModel.TargetInfos); the interop layer hands such a struct out as a boxed copy that is collected before
        /// its fields are read, so the three numbers are taken from the table itself: List = items at 0x10, count at 0x18;
        /// array = length at 0x18, items from 0x20; TargetInfo (0x30 long) = entity at 0x10, map x and y at 0x14 and 0x18.
        /// </summary>
        static bool FirstTarget(WeaponModel w, out int entity, out float x, out float y)
        {
            entity = -1;
            x = y = 0f;
            var list = w.CurrentTargets;
            if (list == null) return false;
            var lp = list.Pointer;
            if (Marshal.ReadInt32(lp, 0x18) <= 0) return false;
            var items = Marshal.ReadIntPtr(lp, 0x10);
            if (items == IntPtr.Zero) return false;
            int at = Marshal.ReadInt32(items, 0x20);
            if (_table == IntPtr.Zero || at < 0 || at >= Marshal.ReadInt32(_table, 0x18)) return false;
            var t = _table + 0x20 + at * 0x30;
            entity = Marshal.ReadInt32(t, 0x10);
            x = BitConverter.Int32BitsToSingle(Marshal.ReadInt32(t, 0x14));
            y = BitConverter.Int32BitsToSingle(Marshal.ReadInt32(t, 0x18));
            // a target that is a unit carries no place (NaN)
            if (float.IsNaN(x) || float.IsNaN(y)) x = y = 0f;
            return entity > 0 || x != 0f || y != 0f;
        }

        static IntPtr _table; // WeaponModel.TargetInfos, looked up every tick (it grows)

        static WeaponSnap Read(CombatSystem cs, int entity)
        {
            var s = new WeaponSnap { Target = -1 };
            // a building's or vehicle's weapons hang on itself; a commander's on the model, or on the unit it belongs to
            cs.FillAllWeaponIdsInto(entity, WeaponIterationMode.SelfOnly, _ids, true);
            if (_ids.Count == 0) cs.FillAllWeaponIdsInto(entity, WeaponIterationMode.IncludeMembers, _ids, true);
            int n = _ids.Count;
            bool firstRanged = true, main = false;
            for (int i = 0; i < n; i++)
            {
                var w = cs.GetWeapon(_ids[i]);
                if (w == null) continue;
                var state = w.State;
                bool attacks = (state & Attacks) != 0;
                bool melee = (w.WeaponType & CombatInteractionType.Melee) != 0 && (w.WeaponType & CombatInteractionType.Ranged) == 0;
                if (attacks)
                {
                    if (melee) s.Melee = true;
                    else s.Ranged = true;
                }

                // the first ranged weapon is the main gun; a special one that fires (an ability, a gun wagon's kannon) leads too
                if (!melee)
                {
                    bool ranged = (w.WeaponType & CombatInteractionType.Ranged) != 0;
                    bool lead = ranged ? firstRanged : attacks && (w.WeaponType & CombatInteractionType.Special) != 0;
                    if (FirstTarget(w, out int id, out float x, out float y) && (!s.HasTarget || lead && !main))
                    {
                        s.HasTarget = true;
                        s.Target = id;
                        s.X = x;
                        s.Y = y;
                        main = lead;
                    }

                    if (ranged) firstRanged = false;
                }

                if (Plugin.CensusOn && attacks && Told.Count < 60 && Told.Add(entity))
                    Plugin.Note($"weapons e{entity}: {n}, first attack by '{w.Identifier}' type {w.WeaponType} state {state} owner {w.OwningEntityId}, target {s.Target} at {s.X:0.0},{s.Y:0.0} ({s.HasTarget})");
            }

            Steady(entity, ref s, main);
            return s;
        }

        struct Kept
        {
            public WeaponSnap S;
            public int Left;     // ticks it still counts
            public bool Main;
        }

        static readonly Dictionary<int, Kept> Keep = new Dictionary<int, Kept>(); // simulation thread only
        const int MainTicks = 48, OtherTicks = 24; // 3 and 1.5 seconds

        /// <summary>
        /// Which target the guns turn to. A tank's small guns pick a new man up to 15 times a second; a turret that
        /// followed each of them never came to rest on any. So the main gun leads: its target stands for 3 seconds after
        /// it has none (between two shots), and another gun's target stands for 1.5 before the next one counts.
        /// </summary>
        static void Steady(int entity, ref WeaponSnap s, bool main)
        {
            bool had = Keep.TryGetValue(entity, out var k) && --k.Left >= 0;
            if (s.HasTarget && (main || !had || !k.Main && k.S.Target == s.Target && s.Target > 0))
            {
                Keep[entity] = new Kept { S = s, Left = main ? MainTicks : had ? k.Left : OtherTicks, Main = main };
                return;
            }

            if (!had)
            {
                Keep.Remove(entity);
                return;
            }

            Keep[entity] = k;
            s.HasTarget = true;
            s.Target = k.S.Target;
            s.X = k.S.X;
            s.Y = k.S.Y;
        }

        internal static void Clear()
        {
            Watched.Clear();
            Publish();
            _now = new Dictionary<int, WeaponSnap>();
        }
    }

    /// <summary>The turning parts of one drawn model, bound to its joints: guns follow the target, at a turret's pace, and
    /// go back to the front when there is none.</summary>
    internal sealed class Aim
    {
        const float Speed = 150f;     // degrees a second
        const float Hold = 3f;        // seconds a turret stays on a target it lost
        const float Kick = 0.22f;     // seconds a recoil takes

        sealed class Part
        {
            public int J;
            public int[] P;
            public float Arc, Left, Right, Down, Ahead, Yaw, Pitch;
            public Quaternion Front;       // the joint's own rotation when the gun looks ahead
            public Quaternion[] PFront;
        }

        readonly List<Part> _parts = new List<Part>();
        float _on, _heldUntil = -99f, _kickAt = -99f;
        int _shots = -1;
        Vector3 _target;
        float _heldFrom = -1f;
        int _last;
        bool _told;
        static int _tells;
        public int Parts => _parts.Count;

        /// <summary>null when the model has no turning part.</summary>
        public static Aim For(ModelSpec spec, TyrModel m)
        {
            if (spec.Aim == null || spec.Aim.Length == 0) return null;
            var a = new Aim();
            var front = FrontPose(spec, m);
            foreach (var p in spec.Aim)
            {
                int j = Array.IndexOf(m.JointNames, p.Yaw);
                if (j < 0)
                {
                    Plugin.Note($"aim {spec.Name}: no joint '{p.Yaw}'");
                    continue;
                }

                var part = new Part { J = j, Arc = p.Arc, Left = p.Left, Right = p.Right, Down = p.Down, Ahead = p.Front, Front = Rot(front, j) };
                var pj = new List<int>();
                foreach (var n in p.Pitch)
                {
                    int q = Array.IndexOf(m.JointNames, n);
                    if (q >= 0) pj.Add(q);
                    else Plugin.Note($"aim {spec.Name}: no joint '{n}'");
                }

                part.P = pj.ToArray();
                part.PFront = new Quaternion[part.P.Length];
                for (int k = 0; k < part.P.Length; k++) part.PFront[k] = Rot(front, part.P[k]);
                a._parts.Add(part);
            }

            return a._parts.Count > 0 ? a : null;
        }

        static Quaternion Rot(float[] pose, int j) => new Quaternion(pose[j * 10 + 3], pose[j * 10 + 4], pose[j * 10 + 5], pose[j * 10 + 6]);

        /// <summary>The pose in which the guns look ahead: the start of a firing clip, else of the idle clip, else the bind
        /// pose (idle clips swing the turret about, so the running one cannot be the zero).</summary>
        static float[] FrontPose(ModelSpec spec, TyrModel m)
        {
            foreach (var list in new[] { spec.Fire, spec.Idle })
                foreach (var n in list)
                    if (m.Clips.TryGetValue(n, out var c) && c != null && c.Data.Length >= m.JointCount * 10)
                        return c.Data;
            return m.Rest;
        }

        /// <summary>After the clip's pose is on the joints. `pose` = that pose (local), dt = seconds since the last call.</summary>
        public void Apply(Instance inst, float now, float dt, bool recoil)
        {
            bool have = false;
            if (Combat.TryGet(inst.Entity, out var s))
            {
                if (s.HasTarget && Where(inst, s, out var at))
                {
                    if (s.Target != _last) _heldFrom = -1f; // the check below waits until the guns had time for this one
                    _last = s.Target;
                    _target = at;
                    _heldUntil = now + Hold;
                }

                if (_shots >= 0 && s.Shots != _shots && recoil) _kickAt = now;
                _shots = s.Shots;
            }

            have = now < _heldUntil;
            if (!have) _heldFrom = -1f;
            else if (_heldFrom < 0f) _heldFrom = now;
            // once per model, when the guns have had time to come round: do they look at the target?
            bool tell = Plugin.CensusOn && !_told && have && now - _heldFrom > 1.3f && _tells < 80;
            _on = Mathf.MoveTowards(_on, have ? 1f : 0f, dt * 3f);
            if (_on <= 0f && !have) return; // the clip has the joints to itself
            var hold = inst.Holder.transform;
            var up = hold.up;
            var ahead = hold.forward;
            foreach (var p in _parts)
            {
                var j = inst.Joints[p.J];
                float yaw = 0f, pitch = 0f;
                if (have)
                {
                    var d = _target - j.position;
                    float rise = Vector3.Dot(d, up);
                    var flat = d - up * rise;
                    if (flat.sqrMagnitude > 0.25f)
                    {
                        yaw = Mathf.DeltaAngle(p.Ahead, Vector3.SignedAngle(ahead, flat, up));
                        if (p.Arc < 180f && (yaw > p.Right || yaw < -p.Left)) yaw = 0f; // not this gun's side
                        else pitch = Mathf.Clamp(Mathf.Atan2(rise, flat.magnitude) * Mathf.Rad2Deg, -p.Down, 45f);
                    }
                }

                // a gun with a limited arc goes back through its front, never round the back
                p.Yaw = p.Arc < 180f ? Mathf.MoveTowards(p.Yaw, yaw, Speed * dt) : Mathf.MoveTowardsAngle(p.Yaw, yaw, Speed * dt);
                p.Pitch = Mathf.MoveTowards(p.Pitch, pitch, Speed * 0.5f * dt);
                j.localRotation = Quaternion.Slerp(Rot(inst.Pose, p.J), p.Front, _on);
                j.rotation = Quaternion.AngleAxis(p.Yaw, up) * j.rotation;
                var dir = Quaternion.AngleAxis(p.Yaw + p.Ahead, up) * ahead;
                if (tell)
                {
                    var to = Vector3.ProjectOnPlane(_target - j.position, up);
                    Plugin.Note($"aim check {inst.Spec.Name} e{inst.Entity} '{inst.M.JointNames[p.J]}': target {s.Target} {to.magnitude:0.0} m away, bearing {Vector3.SignedAngle(ahead, to, up):0}, gun {Mathf.DeltaAngle(0f, p.Yaw + p.Ahead):0}, off {Vector3.Angle(dir, to):0} degrees, arc {p.Left:0}/{p.Right:0}, tilt {p.Pitch:0}, shots {s.Shots}");
                }

                var side = Vector3.Cross(up, dir);
                float k = 1f - (now - _kickAt) / Kick;
                for (int i = 0; i < p.P.Length; i++)
                {
                    var q = inst.Joints[p.P[i]];
                    q.localRotation = Quaternion.Slerp(Rot(inst.Pose, p.P[i]), p.PFront[i], _on);
                    q.rotation = Quaternion.AngleAxis(-p.Pitch, side) * q.rotation;
                }

                // no firing clip: the gun jumps back a little with every shot. The joint is put at its own place each
                // time, or the steps would add up
                if (!recoil) continue;
                int r = p.P.Length > 0 ? p.P[0] : p.J;
                var t = inst.Joints[r];
                t.localPosition = new Vector3(inst.Pose[r * 10], inst.Pose[r * 10 + 1], inst.Pose[r * 10 + 2]);
                if (k > 0f) t.position -= dir * (Mathf.Min(0.35f, 0.05f * inst.Height) * k * k);
            }

            if (!tell) return;
            _told = true;
            _tells++;
        }

        static bool Where(Instance inst, in WeaponSnap s, out Vector3 at)
        {
            at = default;
            if (s.Target > 0)
            {
                try
                {
                    if (KingArt.Entities.PuppetFactory.Instance.EntityService.SpatialService.TryGetFloorPosition(s.Target, out at))
                    {
                        at.y += 1f; // the middle of a man
                        return true;
                    }
                }
                catch
                {
                    // the view's services are not ready in a battle's first moments: the simulation's own position does
                }
            }

            if (s.X == 0f && s.Y == 0f) return false;
            at = new Vector3(s.X, inst.Root.position.y + 1f, -s.Y); // map y runs against world z
            return true;
        }
    }
}
