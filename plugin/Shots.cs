using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Text.RegularExpressions;
using Code.Gameplay.Weapons;
using HarmonyLib;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using KingArt.Audio;
using KingArt.BattleLib.Combat;
using KingArt.Config;
using KingArt.Data;
using KingArt.VFX;
using KingArt.VisualWeapon;
using UnityEngine;
using UnityEngine.AddressableAssets;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>One line of effects.json "shots".</summary>
    internal sealed class ShotRule
    {
        public string Text;
        /// <summary>Which guns: the game's weapon id or the name of its look (weapon_bolter_rifle), with * and ?.</summary>
        public Regex[] Guns;
        /// <summary>The weapon of the game whose shot, flash, hit and sound it takes; null = keeps its own (only the colour changes).</summary>
        public string Like;
        /// <summary>false: no muzzle flash, no shells thrown out.</summary>
        public bool Flash = true;
        /// <summary>Weapon ids for the flash, the hit and the sound when they are not to come from Like.</summary>
        public string FlashOf, HitOf, SoundOf;
        public bool OwnSound, OwnHit;
        public EffectColour.Tone Colour;
        public float Speed;
        /// <summary>The hit so many times as large.</summary>
        public float HitSize = 1f;
        /// <summary>The light its bolts, beams, flashes and hits throw, so many times the game's; 0 = none. Each light costs time, and a squad fires many bolts.</summary>
        public float Light = 1f;
        /// <summary>A single shot shown as a beam: how long it stands, seconds.</summary>
        public float BeamMin, BeamMax;
        /// <summary>A gun that fires one shot at a time: so many are drawn for each, so many seconds apart. Drawing only: what hits and when is the game's.</summary>
        public int Burst;
        public float BurstGap;
        public int Used;
    }

    /// <summary>
    /// What the shots of a pack's units look and sound like (effects.json "shots", docs/effects-plan.md).
    ///
    /// The game draws a gun through a VisualPuppetWeapon, made per model from the WeaponData of its unit: from there come the flash, the shot, the
    /// beam and the hit (VisualRangeWeapon). Here it is handed a copy of that WeaponData that names another weapon's look. The simulation never
    /// sees the copy: it has its own object, made from the same data before, so range, damage and timing cannot change, no matter whether
    /// this is switched on, and an ability finds its gun as before. The sound is asked for by the gun's number (CombatSoundModule.TryGetWeaponData)
    /// and gets the same copy. Stock factions keep the game's own objects.
    /// </summary>
    internal static class Shots
    {
        internal static bool On = true;

        static readonly Dictionary<(IntPtr weapon, string pack), WeaponData> Copies = new Dictionary<(IntPtr, string), WeaponData>();
        static readonly Dictionary<int, WeaponSharedData> Sounds = new Dictionary<int, WeaponSharedData>();
        static readonly Dictionary<string, VisualWeaponProjectile> Looks = new Dictionary<string, VisualWeaponProjectile>(StringComparer.Ordinal);
        static readonly Dictionary<string, WeaponSharedData> ByLook = new Dictionary<string, WeaponSharedData>(StringComparer.Ordinal);
        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);
        static int _errors, _changed, _heard;

        internal static Regex Glob(string g) => new Regex("^" + Regex.Escape(g).Replace("\\*", ".*").Replace("\\?", ".") + "$", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant);

        internal static List<ShotRule> Load(JsonElement l)
        {
            var r = new List<ShotRule>();
            foreach (var x in l.EnumerateArray())
            {
                var s = new ShotRule { Text = x.GetRawText() };
                foreach (var p in x.EnumerateObject())
                    switch (p.Name)
                    {
                        case "gun":
                            s.Guns = (p.Value.ValueKind == JsonValueKind.Array ? p.Value.EnumerateArray().Select(y => y.GetString()) : new[] { p.Value.GetString() }).Select(Glob).ToArray();
                            break;
                        case "like": s.Like = p.Value.GetString(); break;
                        case "flash":
                            if (p.Value.ValueKind == JsonValueKind.False) s.Flash = false;
                            else s.FlashOf = p.Value.GetString();
                            break;
                        case "hit":
                            if (p.Value.ValueKind == JsonValueKind.False) s.OwnHit = true;
                            else s.HitOf = p.Value.GetString();
                            break;
                        case "sound":
                            if (p.Value.ValueKind == JsonValueKind.False) s.OwnSound = true;
                            else s.SoundOf = p.Value.GetString();
                            break;
                        case "colour": s.Colour = EffectColour.Parse(p.Value.GetString()); break;
                        case "hitSize": s.HitSize = p.Value.GetSingle(); break;
                        case "light": s.Light = p.Value.GetSingle(); break;
                        case "speed": s.Speed = p.Value.GetSingle(); break;
                        case "beam":
                            s.BeamMin = p.Value[0].GetSingle();
                            s.BeamMax = p.Value[1].GetSingle();
                            break;
                        case "burst":
                            s.Burst = p.Value[0].GetInt32();
                            s.BurstGap = p.Value[1].GetSingle();
                            break;
                        case "note": break;
                        default: throw new Exception($"shots: not known: {p.Name}");
                    }

                if (s.Guns == null) throw new Exception("shots: a line without \"gun\"");
                r.Add(s);
            }

            return r;
        }

        public static void Install(Harmony h)
        {
            if (!On)
            {
                Plugin.Note("shots: the game's own (OwnEffects off)");
                return;
            }

            if (!Packs.All.Exists(p => p.Effects.Shots.Count > 0) && !EffectTest.Asked) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(VisualPuppetWeaponFactory), "CreateVisualWeapon"), prefix: new HarmonyMethod(typeof(Shots), nameof(Making)), postfix: new HarmonyMethod(typeof(Shots), nameof(Made)));
                Plugin.Note("hooked VisualPuppetWeaponFactory.CreateVisualWeapon (shots)");
            }
            catch (Exception e)
            {
                On = false;
                Plugin.Note("shots: the game's own, could not hook VisualPuppetWeaponFactory.CreateVisualWeapon: " + e.Message);
                return;
            }

            try
            {
                h.Patch(AccessTools.Method(typeof(CombatSoundModule), "TryGetWeaponData"), postfix: new HarmonyMethod(typeof(Shots), nameof(Hearing)));
                Plugin.Note("hooked CombatSoundModule.TryGetWeaponData (sound of the shots)");
            }
            catch (Exception e)
            {
                Plugin.Note("shots: the donor's sounds, could not hook CombatSoundModule.TryGetWeaponData: " + e.Message);
            }
        }

        /// <summary>VisualPuppetWeaponFactory.CreateVisualWeapon prefix: the game makes what draws one gun of one model.</summary>
        public static void Making(ref WeaponData __0, VisualPuppetWeaponCreationOptions __1)
        {
            try
            {
                if (__0 == null || __1 == null) return;
                int gun = (int)__1.WeaponId;
                Sounds.Remove(gun);
                if (!On || !Packs.AnySlots) return;
                var pack = Packs.ForSlot(Overlay.SlotOf(__1.OwnerEntityId));
                if (pack == null || pack.Effects.Shots.Count == 0) return;
                var key = (__0.Pointer, pack.Id);
                if (!Copies.TryGetValue(key, out var copy)) Copies[key] = copy = Copy(__0, pack);
                if (copy == null) return;
                __0 = copy;
                Sounds[gun] = copy.WeaponSharedData;
                _changed++;
            }
            catch (Exception e)
            {
                Fail("making a gun", e);
            }
        }

        /// <summary>CombatSoundModule.TryGetWeaponData postfix.</summary>
        public static void Hearing(WeaponModelId __0, ref WeaponSharedData __1)
        {
            if (Sounds.Count == 0 || !Sounds.TryGetValue((int)__0, out var ours)) return;
            __1 = ours;
            _heard++;
        }

        // ------------------------------------------------------------------------------------------ bursts

        sealed class Gun
        {
            public Code.Gameplay.Weapons.RangedVisualPuppetWeapon Weapon;
            public Code.Gameplay.Weapons.Modules.SimpleVisualWeaponFireControlModule Fire;
            public ShotRule Rule;
            public float Seen, Next;
            public int Left;
        }

        /// <summary>Gun number -> a gun whose rule has a "burst".</summary>
        static readonly Dictionary<int, Gun> Bursts = new Dictionary<int, Gun>();
        static readonly Dictionary<IntPtr, ShotRule> BurstRules = new Dictionary<IntPtr, ShotRule>();
        static readonly List<int> Gone = new List<int>();
        static int _volleys, _extra;

        /// <summary>VisualPuppetWeaponFactory.CreateVisualWeapon postfix.</summary>
        public static void Made(WeaponData __0, VisualPuppetWeaponCreationOptions __1, VisualPuppetWeapon __result)
        {
            if (BurstRules.Count == 0 || __0 == null || __1 == null) return;
            try
            {
                int gun = (int)__1.WeaponId;
                Bursts.Remove(gun);
                if (!BurstRules.TryGetValue(__0.Pointer, out var rule)) return;
                var w = __result?.TryCast<Code.Gameplay.Weapons.RangedVisualPuppetWeapon>();
                var f = w?.FireControlModule?.TryCast<Code.Gameplay.Weapons.Modules.SimpleVisualWeaponFireControlModule>();
                if (f == null)
                {
                    if (Told.Add("burst " + rule.Text)) Plugin.Note($"shots: no burst for {__0.WeaponSharedData?._identifier}: its fire control is another kind ({w?.FireControlModule?.ToString() ?? "none"})");
                    return;
                }

                Bursts[gun] = new Gun { Weapon = w, Fire = f, Rule = rule, Seen = f.LastShotTime };
            }
            catch (Exception e)
            {
                Fail("a gun for bursts", e);
            }
        }

        /// <summary>Once a frame: whoever has fired since the last look fires the rest of his burst, in the picture.</summary>
        internal static void Tick()
        {
            if (Bursts.Count == 0) return;
            float now = Time.time;
            foreach (var kv in Bursts)
            {
                var g = kv.Value;
                try
                {
                    float last = g.Fire.LastShotTime;
                    if (g.Left == 0)
                    {
                        if (last == g.Seen) continue;
                        g.Seen = last;
                        g.Left = g.Rule.Burst - 1;
                        g.Next = now + g.Rule.BurstGap;
                        _volleys++;
                        continue;
                    }

                    if (now < g.Next) continue;
                    if (now > g.Next + 1f) g.Left = 0;          // it was out of the picture meanwhile
                    else
                    {
                        g.Weapon.ShootManually(0);
                        _extra++;
                        g.Left--;
                        g.Next += g.Rule.BurstGap;
                    }

                    g.Seen = g.Fire.LastShotTime;
                }
                catch (Exception e)
                {
                    Gone.Add(kv.Key);
                    Fail("a burst", e);
                }
            }

            foreach (int k in Gone) Bursts.Remove(k);
            Gone.Clear();
        }

        static void Fail(string where, Exception e)
        {
            if (++_errors <= 8) Plugin.Note($"shots, {where}: {e}");
        }

        /// <summary>The donor's id of a gun: a pack's own copies (Units.CloneShared) are named after the pack's unit.</summary>
        static string DonorId(WeaponSharedData ws)
        {
            var id = ws._identifier ?? "";
            return Units.WeaponAlias.TryGetValue(id, out var d) ? d : id;
        }

        static WeaponData Copy(WeaponData w, Pack pack)
        {
            var ws = w.WeaponSharedData;
            var look = w.VisualRangeWeapon;
            if (ws == null || look == null) return null;
            string id = DonorId(ws), name = look.name;
            var rule = pack.Effects.Shots.Find(r => r.Guns.Any(g => g.IsMatch(id) || g.IsMatch(name) || g.IsMatch(ws._identifier ?? "")));
            if (rule == null)
            {
                if (Told.Add(pack.Id + id)) Plugin.Note($"shots {pack.Id}: {id} ({name}) stays as it is");
                return null;
            }

            WeaponSharedData like = null;
            if (rule.Like != null && (like = Weapon(rule.Like)) == null)
            {
                if (Told.Add(pack.Id + rule.Like)) Plugin.Note($"shots {pack.Id}: the game has no gun {rule.Like}");
                return null;
            }

            bool lasts = VisualPuppetWeaponFactory.IsPersistentWeapon(ws, SimulationType.Visual | SimulationType.Logical);
            var from = like?.VisualWeapon ?? look;
            bool beam = from.TryCast<VisualWeaponBeam>() != null;
            if (lasts && !beam)
            {
                if (Told.Add(pack.Id + id)) Plugin.Note($"shots {pack.Id}: {id} fires without a break and {rule.Like} does not: left as it is");
                return null;
            }

            var v = Look(rule, from, look);
            var s = (WeaponSharedData)Graph.Runtime(U.Instantiate(ws));
            s.hideFlags = HideFlags.HideAndDontSave;
            s.name = ws.name;
            s.SimulationData = ws.SimulationData;   // the same numbers, not a copy of them
            s.VisualWeapon = v;
            if (beam && !lasts || beam && ws.ForceVisualizeAsPersistent)
            {
                s.ForceVisualizeAsPersistent = true;
                bool own = ws.ForceVisualizeAsPersistent;
                s.FakePersistentAttackDurationMin = rule.BeamMax > 0f ? rule.BeamMin : own ? ws.FakePersistentAttackDurationMin : 0.35f;
                s.FakePersistentAttackDurationMax = rule.BeamMax > 0f ? rule.BeamMax : own ? ws.FakePersistentAttackDurationMax : 0.45f;
            }
            else if (!beam) s.ForceVisualizeAsPersistent = false;

            var heard = rule.OwnSound ? null : rule.SoundOf != null ? Weapon(rule.SoundOf) : like;
            string sound = "its own sound";
            if (heard?.SFXAssignment != null && ws.SFXAssignment != null)
            {
                s.SFXAssignment = Sound(heard.SFXAssignment, ws.SFXAssignment);
                s.SFXLoopLifetime = heard.SFXLoopLifetime;
                s.ForceLifetimeLooping = heard.ForceLifetimeLooping;
                s.SpawnSfxForEachBarrel = heard.SpawnSfxForEachBarrel;
                sound = heard.SFXAssignment.name;
            }

            var c = w.MemberwiseClone().Cast<WeaponData>();
            c.WeaponSharedData = s;
            c.VisualRangeWeapon = v;
            rule.Used++;
            if (rule.Burst > 1) BurstRules[c.Pointer] = rule;
            Plugin.Note($"shots {pack.Id}: {id} ({name}) now looks like {(rule.Like ?? "itself")} ({from.name}{(beam ? $", beam {s.FakePersistentAttackDurationMin:0.##}-{s.FakePersistentAttackDurationMax:0.##} s" : "")}{(rule.Flash ? "" : ", no flash")}{(rule.Colour != null ? ", " + rule.Colour.Key : "")}{(rule.HitSize != 1f ? $", hit {rule.HitSize:0.##} times the size" : "")}), {sound}");
            return c;
        }

        /// <summary>A gun of the game by its id, or by the name of its look (weapon_plasma_gun).</summary>
        internal static WeaponSharedData Weapon(string id)
        {
            if (WeaponSharedData.TryGetData(id, out var w) && w != null) return w;
            if (ByLook.Count == 0)
                foreach (var kv in WeaponSharedData.DataByName)
                {
                    var n = kv.Value?.VisualWeapon?.name;
                    if (n != null && !Packs.IsTwinPrefix(kv.Key, "wpn") && !ByLook.ContainsKey(n)) ByLook[n] = kv.Value;
                }

            return ByLook.TryGetValue(id, out w) ? w : null;
        }

        internal static VisualWeaponProjectile Look(ShotRule rule, VisualWeaponProjectile from, VisualWeaponProjectile was)
        {
            var key = rule.Text + "|" + from.Pointer + "|" + was.Pointer;
            if (Looks.TryGetValue(key, out var had)) return had;
            var v = Wear(from, rule.Colour, rule.Flash, rule.FlashOf == null ? null : Weapon(rule.FlashOf)?.VisualWeapon,
                rule.OwnHit ? was : rule.HitOf == null ? null : Weapon(rule.HitOf)?.VisualWeapon, rule.HitSize, rule.Light);
            if (rule.Speed > 0f) v.ProjectileVelocity = (int)rule.Speed;
            // how hard it hits what it hits (loose objects, the jolt of the man) belongs to the gun, not to its look
            v.destructionForce = was.destructionForce;
            v.destructionRange = was.destructionRange;
            v.DestructibleForceScale = was.DestructibleForceScale;
            v.WeaponHitStrength = was.WeaponHitStrength;
            v.TargetUnitCenter = was.TargetUnitCenter;
            v.BarrelsFocusFire = was.BarrelsFocusFire;
            v.CameraShakeConfig = was.CameraShakeConfig;
            return Looks[key] = v;
        }

        /// <summary>A copy of a look: other colour, without a flash, with another gun's flash or hit.</summary>
        internal static VisualWeaponProjectile Wear(VisualWeaponProjectile from, EffectColour.Tone tone, bool flash, VisualWeaponProjectile flashOf, VisualWeaponProjectile hitOf, float hitSize = 1f, float light = 1f)
        {
            var shine = light == 1f ? null : EffectColour.Form.Parse(FormattableString.Invariant($"light={light}"));
            var hit = light == 1f ? EffectColour.Form.Scale(hitSize) : EffectColour.Form.Parse(FormattableString.Invariant($"size={hitSize} speed={hitSize} light={light}"));
            var v = ((U)Graph.Runtime(U.Instantiate(from))).Cast<VisualWeaponProjectile>();
            v.hideFlags = HideFlags.HideAndDontSave;
            v.name = from.name;
            v._shurikenWeaponEffectConfigs = null;
            v._visualEffectWeaponEffects = null;
            v.ShurikenWeaponEffectConfigs = Parts(from.ShurikenWeaponEffectConfigs, flashOf?.ShurikenWeaponEffectConfigs, flash, tone, shine);
            v.VFXGraphWeaponEffectConfigs = Parts(from.VFXGraphWeaponEffectConfigs, flashOf?.VFXGraphWeaponEffectConfigs, flash, tone, shine);
            if (hitOf != null)
            {
                v.ShurikenImpactEffectsAssignments = hitOf.ShurikenImpactEffectsAssignments;
                v.VisualEffectImpactAssignments = hitOf.VisualEffectImpactAssignments;
                v.AdditionalImpactAssignments = hitOf.AdditionalImpactAssignments;
                v.DecalImpactAssignments = hitOf.DecalImpactAssignments;
                v.DecalVFXAssignments = hitOf.DecalVFXAssignments;
                v.ImpactSFXAssignment = hitOf.ImpactSFXAssignment;
            }

            if (tone != null || hit != null)
            {
                v.ShurikenImpactEffectsAssignments = Hit(v.ShurikenImpactEffectsAssignments, tone, hit);
                v.VisualEffectImpactAssignments = Hit(v.VisualEffectImpactAssignments, tone, hit);
                v.AdditionalImpactAssignments = Hit(v.AdditionalImpactAssignments, tone, hit);
            }

            Ready(v);
            return v;
        }

        static bool IsFlash(WeaponEffectType t) => t == WeaponEffectType.MuzzleFlash || t == WeaponEffectType.ShellEjection || t == WeaponEffectType.ClipEjection;

        static Il2CppReferenceArray<WeaponEffectConfig> Parts(Il2CppReferenceArray<WeaponEffectConfig> l, Il2CppReferenceArray<WeaponEffectConfig> flashes, bool flash, EffectColour.Tone tone, EffectColour.Form form)
        {
            var r = new List<WeaponEffectConfig>();
            void Take(Il2CppReferenceArray<WeaponEffectConfig> from, Func<WeaponEffectType, bool> wanted)
            {
                if (from == null) return;
                foreach (var e in from)
                    if (e != null && wanted(e.WeaponEffectType))
                        r.Add(new WeaponEffectConfig { WeaponEffectType = e.WeaponEffectType, EffectReference = EffectColour.Of(e.EffectReference, tone, form) });
            }

            // the look of a flamer is its "muzzle flash": it is all there is of it, and stays
            bool only = l != null && l.Length > 0 && !l.Any(e => e != null && e.WeaponEffectType == WeaponEffectType.Projectile);
            Take(l, t => only || !IsFlash(t) || (flash && flashes == null));
            if (flash && flashes != null) Take(flashes, IsFlash);
            return new Il2CppReferenceArray<WeaponEffectConfig>(r.ToArray());
        }

        internal static ImpactVFXAssignment Hit(ImpactVFXAssignment a, EffectColour.Tone tone, EffectColour.Form size)
        {
            if (a == null) return null;
            var r = ((U)Graph.Runtime(U.Instantiate(a))).Cast<ImpactVFXAssignment>();
            r.hideFlags = HideFlags.HideAndDontSave;
            var l = new List<ImpactMaterialAssignment>();
            foreach (var m in a.ImpactAssignments)
            {
                if (m == null) continue;
                var n = new ImpactMaterialAssignment { MaterialType = m.MaterialType, AssetReference = EffectColour.Of(m.AssetReference, tone, size), DynamicDecalReference = m.DynamicDecalReference };
                if (m.RandomAssetReferences != null) n.RandomAssetReferences = new Il2CppReferenceArray<AssetReferenceGameObject>(m.RandomAssetReferences.Select(x => EffectColour.Of(x, tone, size)).ToArray());
                l.Add(n);
            }

            r.ImpactAssignments = new Il2CppReferenceArray<ImpactMaterialAssignment>(l.ToArray());
            return r;
        }

        /// <summary>The game fills its pools for the guns it knows of while the battle loads; those of ours are made here, a few of each, so that the first volley does not wait for them.</summary>
        static void Ready(AbstractVisualWeapon v)
        {
            try
            {
                var em = KingArt.Dow.Pool.ModelInstanceVfxController.EffectManager;
                foreach (var l in new[] { v.ShurikenWeaponEffectConfigs, v.VFXGraphWeaponEffectConfigs })
                    if (l != null)
                        foreach (var e in l)
                            if (e?.EffectReference != null && !string.IsNullOrEmpty(e.EffectReference.m_AssetGUID)) em.PreLoadVisualEffect(e.EffectReference, 6, -1);
            }
            catch (Exception e)
            {
                Fail("filling the pool", e);
            }
        }

        /// <summary>A gun can ask for the n-th sound of its own list (bursts): the borrowed list is made as long.</summary>
        static WeaponSFXAssignment Sound(WeaponSFXAssignment a, WeaponSFXAssignment was)
        {
            int want = was.ShootCollections?.Count ?? 0, have = a.ShootCollections?.Count ?? 0;
            if (have == 0 || have >= want) return a;
            var r = ((U)Graph.Runtime(U.Instantiate(a))).Cast<WeaponSFXAssignment>();
            r.hideFlags = HideFlags.HideAndDontSave;
            r.name = a.name;
            for (int i = have; i < want; i++) r.ShootCollections.Add(r.ShootCollections[i % have]);
            return r;
        }

        internal static void Clear()
        {
            if (_changed > 0) Plugin.Note("shots: " + Status());
            Sounds.Clear();
            Copies.Clear();
            Bursts.Clear();
            BurstRules.Clear();
            _volleys = _extra = 0;
        }

        internal static string Status() => _changed == 0 ? "shots -" : $"shots: {_changed} guns drawn as others, sound asked {_heard}, {(_volleys == 0 ? "" : $"bursts {_volleys} with {_extra} more shots drawn, ")}{EffectColour.Status()}, errors {_errors}";
    }
}
