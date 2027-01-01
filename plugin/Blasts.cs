using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using System.Text.RegularExpressions;
using HarmonyLib;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using KingArt.BattleLib.Messages.Public;
using KingArt.Config;
using KingArt.Data;
using KingArt.Destruction;
using KingArt.Entities;
using KingArt.VFX;
using UnityEngine;
using UnityEngine.AddressableAssets;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>One line of effects.json "flying" or "blasts".</summary>
    internal sealed class BlastRule
    {
        /// <summary>The game's id of the thing: prjctl_ork_meganob_rokkit; for a blast that of its explosion or area (aoe_prjctl_ork_meganob_rokkit, expl_ork_deffdread_destruction). * and ? allowed.</summary>
        public Regex[] What;
        /// <summary>Another of the same kind whose look (and sound, for a blast) it takes; or one effect of the game by its asset id.</summary>
        public string Like, Effect;
        public EffectColour.Tone Colour;
        public EffectColour.Form Form;

        internal static List<BlastRule> Load(JsonElement l, string kind)
        {
            var r = new List<BlastRule>();
            foreach (var x in l.EnumerateArray())
            {
                var b = new BlastRule();
                foreach (var p in x.EnumerateObject())
                    switch (p.Name)
                    {
                        case "what": b.What = (p.Value.ValueKind == JsonValueKind.Array ? p.Value.EnumerateArray().Select(y => y.GetString()) : new[] { p.Value.GetString() }).Select(Shots.Glob).ToArray(); break;
                        case "like": b.Like = p.Value.GetString(); break;
                        case "effect": b.Effect = p.Value.GetString(); break;
                        case "colour": b.Colour = EffectColour.Parse(p.Value.GetString()); break;
                        case "size": b.Form = EffectColour.Form.Scale(p.Value.GetSingle()); break;
                        case "form": b.Form = EffectColour.Form.Parse(p.Value.GetString()); break;
                        case "note": break;
                        default: throw new Exception($"{kind}: not known: {p.Name}");
                    }

                if (b.What == null) throw new Exception($"{kind}: a line without \"what\"");
                r.Add(b);
            }

            return r;
        }
    }

    /// <summary>
    /// What a pack's rockets, shells and grenades look like on their way (effects.json "flying"), and what explodes where they land and where a vehicle dies ("blasts";
    /// docs/effects-plan.md). Both are drawn from the data object the drawing code is handed; here it gets a copy with another picture. The simulation has its own numbers, made
    /// from the game's object, and never sees the copy.
    /// </summary>
    internal static class Blasts
    {
        static readonly Dictionary<(IntPtr, string), ProjectileData> Flying = new Dictionary<(IntPtr, string), ProjectileData>();
        static readonly Dictionary<(IntPtr, string), AreaEffectData> Landing = new Dictionary<(IntPtr, string), AreaEffectData>();
        static int _flew, _burst, _errors;

        public static void Install(Harmony h)
        {
            if (!Shots.On || !Packs.All.Exists(p => p.Effects.Flying.Count + p.Effects.Blasts.Count > 0)) return;
            foreach (var (type, name, by) in new[] { (typeof(PuppetFactory), "GetProjectilePuppet", nameof(Starting)), (typeof(DestructionManager), "HandledAreaEffectMessage", nameof(Bursting)) })
                try
                {
                    h.Patch(AccessTools.Method(type, name), prefix: new HarmonyMethod(typeof(Blasts), by));
                    Plugin.Note($"hooked {type.Name}.{name} (blasts)");
                }
                catch (Exception e)
                {
                    Plugin.Note($"blasts: the game's own, could not hook {type.Name}.{name}: {e.Message}");
                }
        }

        /// <summary>The donor's id: a pack's copies are named after its own units, and the explosion of a projectile after the projectile.</summary>
        static string Donor(string id)
        {
            var s = id ?? "";
            var before = "";
            while (true)
            {
                if (Units.WeaponAlias.TryGetValue(s, out var d)) return before + d;
                if (!s.StartsWith("aoe_", StringComparison.Ordinal)) return id ?? "";
                before += "aoe_";
                s = s.Substring(4);
            }
        }

        static BlastRule Find(List<BlastRule> l, string id, string donor) => l.Find(r => r.What.Any(w => w.IsMatch(donor) || w.IsMatch(id)));

        /// <summary>PuppetFactory.GetProjectilePuppet prefix: a rocket, shell or grenade gets its picture.</summary>
        public static void Starting(int __0, ref ProjectileData __1)
        {
            try
            {
                if (__1 == null || !Shots.On || !Packs.AnySlots) return;
                var pack = Packs.ForSlot(Overlay.SlotOf(__0));
                if (pack == null || pack.Effects.Flying.Count == 0) return;
                var key = (__1.Pointer, pack.Id);
                if (!Flying.TryGetValue(key, out var ours)) Flying[key] = ours = Fly(__1, pack);
                if (ours == null) return;
                __1 = ours;
                _flew++;
            }
            catch (Exception e)
            {
                Fail("on its way", e);
            }
        }

        static ProjectileData Fly(ProjectileData p, Pack pack)
        {
            string id = p._identifier ?? "", donor = Donor(id);
            var rule = Find(pack.Effects.Flying, id, donor);
            if (rule == null)
            {
                Plugin.Note($"flying {pack.Id}: {donor} stays as it is");
                return null;
            }

            var look = p.PuppetPrefab;
            if (rule.Effect != null) look = new AssetReferenceGameObject(rule.Effect);
            else if (rule.Like != null)
            {
                if (!ProjectileData.TryGetData(rule.Like, out var like) || like == null)
                {
                    Plugin.Note($"flying {pack.Id}: the game has no {rule.Like}");
                    return null;
                }

                look = like.PuppetPrefab;
            }

            var c = (ProjectileData)Graph.Runtime(U.Instantiate(p));
            c.hideFlags = HideFlags.HideAndDontSave;
            c.name = p.name;
            c.SimulationData = p.SimulationData;
            c.PuppetPrefab = EffectColour.Of(look, rule.Colour, rule.Form);
            Plugin.Note($"flying {pack.Id}: {donor} now looks like {rule.Like ?? rule.Effect ?? "itself"}{(rule.Colour != null ? ", " + rule.Colour.Key : "")}{(rule.Form != null ? ", " + rule.Form.Key : "")}");
            return c;
        }

        /// <summary>DestructionManager.HandledAreaEffectMessage prefix: something explodes, or an area effect of a weapon or ability starts.</summary>
        public static void Bursting(AreaEffectCreatedMessage __0, ref AreaEffectData __1)
        {
            try
            {
                if (__0 == null || __1 == null || !Shots.On || !Packs.AnySlots) return;
                var pack = Packs.ForSlot((int)__0.OwnerBattleSlotId);
                if (pack == null || pack.Effects.Blasts.Count == 0) return;
                var key = (__1.Pointer, pack.Id);
                if (!Landing.TryGetValue(key, out var ours)) Landing[key] = ours = Burst(__1, pack);
                if (ours == null) return;
                __1 = ours;
                _burst++;
            }
            catch (Exception e)
            {
                Fail("a blast", e);
            }
        }

        static AreaEffectData Burst(AreaEffectData a, Pack pack)
        {
            string id = a._identifier ?? "", donor = Donor(id);
            var rule = Find(pack.Effects.Blasts, id, donor);
            if (rule == null)
            {
                Plugin.Note($"blasts {pack.Id}: {donor} stays as it is ({a.ImpactEffect?.name ?? "no effect"})");
                return null;
            }

            var from = a.ImpactEffect;
            var c = (AreaEffectData)Graph.Runtime(U.Instantiate(a));
            c.hideFlags = HideFlags.HideAndDontSave;
            c.name = a.name;
            c.SimulationData = a.SimulationData;
            if (rule.Like != null)
            {
                if (!AreaEffectData.TryGetData(rule.Like, out var like) || like == null)
                {
                    Plugin.Note($"blasts {pack.Id}: the game has no {rule.Like}");
                    return null;
                }

                from = like.ImpactEffect;
                c.ImpactSFX = like.ImpactSFX;
                c.DecalVFXAssignments = like.DecalVFXAssignments;
            }

            if (rule.Effect != null && from != null)
            {
                from = ((U)Graph.Runtime(U.Instantiate(from))).Cast<ImpactVFXAssignment>();
                from.hideFlags = HideFlags.HideAndDontSave;
                from.ImpactAssignments = new Il2CppReferenceArray<ImpactMaterialAssignment>(from.ImpactAssignments.Where(m => m != null).Select(m => new ImpactMaterialAssignment { MaterialType = m.MaterialType, AssetReference = new AssetReferenceGameObject(rule.Effect) }).ToArray());
            }

            c.ImpactEffect = rule.Colour == null && rule.Form == null ? from : Shots.Hit(from, rule.Colour, rule.Form);
            Plugin.Note($"blasts {pack.Id}: {donor} ({a.ImpactEffect?.name}) now looks like {rule.Like ?? rule.Effect ?? "itself"}{(rule.Colour != null ? ", " + rule.Colour.Key : "")}{(rule.Form != null ? ", " + rule.Form.Key : "")}");
            return c;
        }

        static void Fail(string where, Exception e)
        {
            if (++_errors <= 8) Plugin.Note($"blasts, {where}: {e}");
        }

        internal static void Clear()
        {
            if (_flew + _burst > 0) Plugin.Note("blasts: " + Status());
            Flying.Clear();
            Landing.Clear();
        }

        internal static string Status() => _flew + _burst == 0 ? "blasts -" : $"blasts: {_flew} things flew and {_burst} burst in a look of their own, errors {_errors}";
    }
}
