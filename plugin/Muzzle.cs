using System;
using System.Collections.Generic;
using System.Linq;
using System.Runtime.InteropServices;
using Code.Gameplay.Weapons;
using HarmonyLib;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>mapping.json "muzzle": where one of the donor's guns ends on the pack's model.</summary>
    internal sealed class MuzzleSpot
    {
        public string Bone;     // the donor's effect bone (eff_weapon_neutronlaser)
        public bool Prefix;     // written with a * at the end
        public string Joint;    // the joint of the pack's model that carries the barrel
        public Vector3 At;      // the barrel's end in the units of the model file, as the model was built (before any pose)

        public bool Fits(string bone) => Prefix ? bone.StartsWith(Bone, StringComparison.OrdinalIgnoreCase) : string.Equals(bone, Bone, StringComparison.OrdinalIgnoreCase);
    }

    /// <summary>
    /// Where a shot starts. The game asks a weapon's list of bones on the (hidden) donor (RangedVisualPuppetWeapon.EffectBones) for
    /// the place of the muzzle flash, the shell, the beam and the rocket. For every gun that the pack's mapping.json names under
    /// "muzzle" that list gets a point of ours instead, which sits at the end of the barrel the player sees and goes with it;
    /// it looks where the donor's bone looks. Drawing only: the simulation has numbers of its own for range, hits and damage.
    /// The points hang under the donor's object and stay there when it goes back to the pool: a beam or its flash
    /// may still hang on one. The game's own bones are put back when the model is taken off the donor.
    /// </summary>
    internal static class Muzzle
    {
        /// <summary>[Test] StockMuzzles: false here = the donor's bones stay in use, as before 2026-12-31.</summary>
        internal static bool On = true;
        /// <summary>[Test] MuzzleCheck: measure where every flash, shell and beam of a pack's model starts.</summary>
        internal static bool Check;
        const string Mine = "fac_muzzle_";

        sealed class Guns
        {
            public readonly List<RangedVisualPuppetWeapon> List = new List<RangedVisualPuppetWeapon>();
            public int Stamp;
        }

        internal sealed class Point
        {
            public RangedVisualPuppetWeapon Gun;
            public int Index;
            public Transform Bone, Node, Joint;
            public Vector3 Local;
            public string Key;
            public Vector3 End => Joint.TransformPoint(Local);
        }

        static readonly Dictionary<int, Guns> ByEntity = new Dictionary<int, Guns>();
        static int _stamp, _failures;
        internal static int Moved;
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);

        internal static void Install(Harmony h)
        {
            if (!Packs.All.Any(p => p.Map.Models.Values.Any(m => m.Muzzle.Length > 0))) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(RangedVisualPuppetWeapon), "InitEffectBones"), postfix: new HarmonyMethod(typeof(Muzzle), nameof(BonesFound)));
                Plugin.Note("hooked RangedVisualPuppetWeapon.InitEffectBones (barrel ends)" + (On ? "" : ", StockMuzzles: nothing is moved"));
            }
            catch (Exception e)
            {
                Plugin.Note("barrel ends off, could not hook RangedVisualPuppetWeapon.InitEffectBones: " + e.Message);
                return;
            }

            if (!Check) return;
            foreach (var name in new[] { "TriggerProjectileWeapon", "StartPersistentAttack" }) // flash or shell; a beam or a flame that lasts
                h.Patch(AccessTools.Method(typeof(KingArt.Effects.EffectManager), name), prefix: new HarmonyMethod(typeof(Muzzle), name == "TriggerProjectileWeapon" ? nameof(ShotAt) : nameof(BeamAt)));
        }

        /// <summary>RangedVisualPuppetWeapon.InitEffectBones postfix: a weapon has looked up its bones on a donor object.</summary>
        public static void BonesFound(RangedVisualPuppetWeapon __instance)
        {
            try
            {
                if (!Packs.AnySlots) return;
                var bones = __instance.EffectBones;
                if (bones == null || bones.Count == 0 || bones[0] == null || !Named(bones[0].name)) return;
                int entity = __instance.OwnerEntityId;
                if (!ByEntity.TryGetValue(entity, out var g)) ByEntity[entity] = g = new Guns();
                int id = Id(__instance);
                g.List.RemoveAll(w => w.Pointer == __instance.Pointer || Id(w) == id);
                g.List.Add(__instance);
                g.Stamp = ++_stamp;
            }
            catch (Exception e)
            {
                Fail("bones", e);
            }
        }

        /// <summary>VisualPuppetWeapon.WeaponId, a struct of one number.</summary>
        static int Id(RangedVisualPuppetWeapon w) => Marshal.ReadInt32(w.Pointer, 0x24);

        static readonly Dictionary<string, bool> Names = new Dictionary<string, bool>(StringComparer.Ordinal);

        /// <summary>Does any pack say something about this bone? Most weapons are soldiers' and are left alone at once.</summary>
        static bool Named(string bone)
        {
            if (!Names.TryGetValue(bone, out bool named))
                Names[bone] = named = Packs.All.Any(p => p.Map.Models.Values.Any(m => m.Muzzle.Any(s => s.Fits(bone))));
            return named;
        }

        static void Fail(string where, Exception e)
        {
            if (++_failures <= 5) Plugin.Note($"barrel ends, {where}: {e.Message}");
        }

        /// <summary>Every frame for a model on screen, after its pose is set.</summary>
        internal static void Follow(Instance inst)
        {
            try
            {
                if (!ByEntity.TryGetValue(inst.Entity, out var g)) return;
                if (inst.MuzzleStamp != g.Stamp)
                {
                    Bind(inst, g);
                    inst.MuzzleStamp = g.Stamp;
                }
                else if ((++inst.MuzzleSkip & 7) != 0 && Combat.TryGet(inst.Entity, out var s) && !s.HasTarget && !s.Ranged) return; // nobody to shoot at

                if (inst.Muzzles == null || !On) return;
                foreach (var p in inst.Muzzles)
                {
                    if (p.Node == null || p.Bone == null) continue;
                    p.Node.SetPositionAndRotation(p.End, p.Bone.rotation);
                }
            }
            catch (Exception e)
            {
                Fail(inst.Spec.Name, e);
                Release(inst);
            }
        }

        static void Bind(Instance inst, Guns g)
        {
            Release(inst);
            var l = new List<Point>();
            foreach (var w in g.List)
            {
                var bones = w.EffectBones;
                for (int i = 0; i < bones.Count; i++)
                {
                    var b = bones[i];
                    if (b == null || !b.IsChildOf(inst.Root)) continue;
                    var name = b.name;
                    MuzzleSpot spot = null;
                    foreach (var s in inst.Spec.Muzzle)
                        if (s.Fits(name) && (spot == null || spot.Prefix && (!s.Prefix || s.Bone.Length > spot.Bone.Length))) spot = s;
                    if (spot == null) continue;
                    int j = Array.IndexOf(inst.M.JointNames, spot.Joint);
                    if (j < 0)
                    {
                        if (Told.Add(inst.Key + spot.Joint)) Plugin.Note($"barrel ends {inst.Key}: no joint '{spot.Joint}'");
                        continue;
                    }

                    var p = new Point { Gun = w, Index = i, Bone = b, Joint = inst.Joints[j], Local = inst.M.Bindposes[j].MultiplyPoint3x4(spot.At), Key = $"{inst.Key} {name}" };
                    if (On)
                    {
                        p.Node = inst.Root.Find(Mine + name);
                        if (p.Node == null)
                        {
                            p.Node = new GameObject(Mine + name).transform;
                            p.Node.gameObject.layer = b.gameObject.layer;
                            p.Node.SetParent(inst.Root, false);
                            var r = inst.Root.lossyScale;
                            var c = b.lossyScale;
                            if (r.x > 1e-4f && r.y > 1e-4f && r.z > 1e-4f) p.Node.localScale = new Vector3(c.x / r.x, c.y / r.y, c.z / r.z);
                        }

                        bones[i] = p.Node;
                        Moved++;
                    }

                    l.Add(p);
                }
            }

            inst.Muzzles = l.Count > 0 ? l : null;
            if (Plugin.CensusOn && l.Count > 0 && Told.Add(inst.Key))
                Plugin.Note($"barrel ends {inst.Key}: {string.Join(", ", l.Select(p => $"{p.Bone.name} on {p.Joint.name}"))}");
        }

        /// <summary>The donor gets its own bones back.</summary>
        internal static void Release(Instance inst)
        {
            var l = inst.Muzzles;
            inst.Muzzles = null;
            inst.MuzzleStamp = 0;
            if (l == null || !On) return;
            foreach (var p in l)
                try
                {
                    var bones = p.Gun.EffectBones;
                    if (p.Index < bones.Count && p.Node != null && bones[p.Index] != null && bones[p.Index].Pointer == p.Node.Pointer) bones[p.Index] = p.Bone;
                }
                catch (Exception e)
                {
                    Fail("putting back", e);
                }
        }

        internal static void Forget(int entity) => ByEntity.Remove(entity);

        internal static void Clear()
        {
            Tell();
            ByEntity.Clear();
        }

        // ---------- test: where do the shots start ----------

        sealed class Seen
        {
            public int N;
            public float Sum, Max, Donor;
            public readonly SortedSet<string> Kinds = new SortedSet<string>(StringComparer.Ordinal);
        }

        static readonly SortedDictionary<string, Seen> Shots = new SortedDictionary<string, Seen>(StringComparer.Ordinal);
        static float _next;

        public static void ShotAt(Transform __1, KingArt.Config.WeaponEffectType __5) => Shot(__1, __5.ToString());
        public static void BeamAt(Transform __1) => Shot(__1, "beam");

        static void Shot(Transform from, string kind)
        {
            try
            {
                if (from == null) return;
                foreach (var i in Overlay.All)
                {
                    if (i.Root == null || !from.IsChildOf(i.Root)) continue;
                    var name = from.name;
                    Point p = null;
                    if (i.Muzzles != null)
                        foreach (var x in i.Muzzles)
                            if (x.Bone.Pointer == from.Pointer || x.Node != null && x.Node.Pointer == from.Pointer) { p = x; break; }
                    var key = p != null ? p.Key : $"{i.Key} {name} (not in the table)";
                    if (!Shots.TryGetValue(key, out var s)) Shots[key] = s = new Seen();
                    s.N++;
                    s.Kinds.Add(kind);
                    if (p == null) return;
                    float off = (p.End - from.position).magnitude;
                    s.Sum += off;
                    s.Max = Math.Max(s.Max, off);
                    s.Donor += (p.End - p.Bone.position).magnitude;
                    return;
                }
            }
            catch (Exception e)
            {
                Fail("check", e);
            }
        }

        internal static void Tick()
        {
            if (!Check || Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 30f;
            Tell();
        }

        static void Tell()
        {
            foreach (var kv in Shots)
                Plugin.Note(kv.Key.EndsWith(")")
                    ? $"barrel check {kv.Key}: {kv.Value.N} ({string.Join(", ", kv.Value.Kinds)}) started at the donor's bone"
                    : $"barrel check {kv.Key}: {kv.Value.N} ({string.Join(", ", kv.Value.Kinds)}) started {kv.Value.Sum / kv.Value.N:0.00} m from the barrel's end (at most {kv.Value.Max:0.00}); the donor's bone {kv.Value.Donor / kv.Value.N:0.0} m");
        }
    }
}
