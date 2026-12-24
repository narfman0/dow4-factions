using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using HarmonyLib;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Data.Overrides;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Resources;
using KingArt.Data;
using KingArt.ListWrapper;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// A pack's own units: twins of donor units (units.json) with their own identifiers and numbers.
    /// The skirmish AI keeps thinking in donor ids: its lookups are translated per slot (Hive.Translate).
    /// </summary>
    internal static class Units
    {
        internal class Spec
        {
            public string Id, Donor, Card;
            public float Squad = 1, Hp = 1, Speed = 1, Damage = 1, Cost = 1, Time = 1;
        }

        internal static int BuildingsScaled;
        /// <summary>Clone model/vehicle identifier -> donor's (the overlay mapping is keyed by donor models).</summary>
        internal static readonly Dictionary<string, string> ModelAlias = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        internal static int AiMapped, TagMapped, BbMapped;

        public static void Load(Pack p)
        {
            var path = Path.Combine(p.Dir, "units.json");
            if (!File.Exists(path)) return;
            try
            {
                using var doc = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions { AllowTrailingCommas = true, CommentHandling = JsonCommentHandling.Skip });
                if (doc.RootElement.TryGetProperty("buildings", out var bl))
                {
                    if (bl.TryGetProperty("hp", out var v1)) p.BuildingHp = v1.GetSingle();
                    if (bl.TryGetProperty("cost", out var v2)) p.BuildingCost = v2.GetSingle();
                    if (bl.TryGetProperty("time", out var v3)) p.BuildingTime = v3.GetSingle();
                }

                var prefix = "unit" + p.Infix;
                foreach (var e in doc.RootElement.GetProperty("units").EnumerateArray())
                {
                    var s = new Spec { Id = e.GetProperty("id").GetString(), Donor = e.GetProperty("donor").GetString() };
                    if (!s.Id.StartsWith(prefix, StringComparison.Ordinal))
                    {
                        Plugin.Note($"{p.Id}: unit id {s.Id} must start with {prefix}; skipped");
                        continue;
                    }

                    if (e.TryGetProperty("card", out var c)) s.Card = c.GetString();
                    float F(string k, float d) => e.TryGetProperty(k, out var v) ? v.GetSingle() : d;
                    s.Squad = F("squad", 1);
                    s.Hp = F("hp", 1);
                    s.Speed = F("speed", 1);
                    s.Damage = F("damage", 1);
                    s.Cost = F("cost", 1);
                    s.Time = F("time", 1);
                    p.Specs.Add(s);
                }

                if (doc.RootElement.TryGetProperty("stats", out var stats))
                {
                    foreach (var e in stats.EnumerateObject())
                    {
                        float G(string k) => e.Value.TryGetProperty(k, out var v) ? v.GetSingle() : 1f;
                        p.StatRules.Add((e.Name, new Spec { Squad = G("squad"), Hp = G("hp"), Speed = G("speed"), Damage = G("damage"), Cost = G("cost"), Time = G("time") }));
                    }

                    p.StatRules.Sort((a, b) => b.prefix.Length.CompareTo(a.prefix.Length));
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"{p.Id}: units.json unreadable: {e.Message}");
            }
        }

        public static void Install(Harmony h)
        {
            var agent = typeof(KingArt.BattleLib.AI.Skirmish.Purchase.AbstractUnitAgent);
            foreach (var m in AccessTools.GetDeclaredMethods(agent))
            {
                if ((m.Name == "CanProduceUnit" || m.Name == "CanProduceUnit_Constructions") && m.GetParameters().Length > 0 &&
                    m.GetParameters()[0].ParameterType == typeof(string) && !m.IsStatic)
                    Patch(h, m, nameof(AgentAlias));
            }

            // the AI plans in donor ids: every blackboard question about a unit id is asked in the slot's own ids
            var bb = typeof(KingArt.BattleLib.AI.Skirmish.Blackboard);
            var first = new HashSet<string> { "AllowedToProduceUnit", "FindAnyProductionOption", "FindAnyReserveProductionOption", "FindProductionOptions",
                "OwnsUnit", "PostConsideredUnitProduction", "PostPlannedUnitProduction",
                "OwnsStructure", "GetDesiredStructureCount", "HasConsideredProductionDependants", "HasPlannedProductionDependants",
                "TryGetDesiredFortificationCount", "TryGetDesiredStructureCount" };
            var second = new HashSet<string> { "CanStructureProduceUnit", "CanUpgradedBuildingProduceUnit" };
            foreach (var m in AccessTools.GetDeclaredMethods(bb))
            {
                if (m.IsStatic) continue;
                var ps = m.GetParameters();
                if (first.Contains(m.Name) && ps.Length >= 1 && ps[0].ParameterType == typeof(string)) Patch(h, m, nameof(BlackboardAlias1));
                if (second.Contains(m.Name) && ps.Length >= 2 && ps[1].ParameterType == typeof(string)) Patch(h, m, nameof(BlackboardAlias2));
            }

            var cua = typeof(KingArt.BattleLib.AI.Skirmish.Purchase.CombatUnitAgent);
            var sc = AccessTools.Method(cua, "ShouldConsiderUnit");
            if (sc != null) Patch(h, sc, nameof(AgentAlias));

            var util = AccessTools.TypeByName("KingArt.BattleLib.Util.BattlePlanUtil");
            var tagList = util == null ? null : AccessTools.Method(util, "GetSpawnUnitByTagIdentifierList");
            if (tagList != null)
            {
                try
                {
                    h.Patch(tagList, postfix: new HarmonyMethod(typeof(Units), nameof(TagListPostfix)));
                    Plugin.Note("hooked BattlePlanUtil.GetSpawnUnitByTagIdentifierList");
                }
                catch (Exception e)
                {
                    Plugin.Note("could not hook tag list: " + e.Message);
                }
            }
        }

        static void Patch(Harmony h, System.Reflection.MethodBase m, string prefix)
        {
            try
            {
                h.Patch(m, prefix: new HarmonyMethod(typeof(Units), prefix));
            }
            catch (Exception e)
            {
                Plugin.Note($"could not hook {m?.Name}: {e.Message}");
            }
        }

        internal static IEnumerable<T> Find<T>(SystemDataList data) where T : Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase
        {
            if (data == null || data._list == null) yield break;
            foreach (var item in data._list)
            {
                var o = item?.TryCast<T>();
                if (o != null) yield return o;
            }
        }

        /// <summary>Own numbers for a unit clone (Hive made and renamed it; Hive registers it afterwards).</summary>
        internal static void Apply(Pack pack, Spec spec, UnitData src, UnitData u)
        {
            if (u.SimulationData.Pointer == src.SimulationData.Pointer || u.UnitySystemData.Pointer == src.UnitySystemData.Pointer ||
                (u.Vehicles.Count > 0 && u.Vehicles[0].Pointer == src.Vehicles[0].Pointer) ||
                (u.Models.Count > 0 && u.Models[0].Pointer == src.Models[0].Pointer)) throw new Exception("shallow unit clone");
            var short_ = spec.Id.Substring(("unit" + pack.Infix).Length);
            var md = "md" + pack.Infix + short_;
            int k = 0, before = 0, after = 0;
            float speed0 = 0, speed1 = 0;
            for (int i = 0; i < u.Vehicles.Count; i++)
            {
                var srcVeh = u.Vehicles[i].Vehicle;
                var v = U.Instantiate(srcVeh);
                if (v.SimulationData.Pointer == srcVeh.SimulationData.Pointer) throw new Exception("shallow vehicle clone");
                v.name = v._identifier = md + (i == 0 ? "" : "_" + i);
                ModelAlias[v._identifier] = srcVeh._identifier;
                var vs = v.SimulationData;
                int mh = vs._maxHealth;
                ScaleInt(vs._skirmishOverrides, "OVERRIDE_KEY_Health", ref mh, spec.Hp);
                vs._maxHealth = mh;
                speed0 = vs.MotionSpeed;
                vs.MotionSpeed *= spec.Speed;
                speed1 = vs.MotionSpeed;
                k += CloneWeapons(pack, v.UnitySystemData, short_, ref k, spec.Damage);
                v.Register();
                u.Vehicles[i].Vehicle = v;
                before += u.Vehicles[i].Amount;
                if (u.Vehicles[i].Amount > 1) u.Vehicles[i].Amount = Math.Max(1, (int)Math.Round(u.Vehicles[i].Amount * spec.Squad));
                after += u.Vehicles[i].Amount;
            }

            for (int i = 0; i < u.Models.Count; i++)
            {
                var srcM = u.Models[i].Model;
                var m = U.Instantiate(srcM);
                if (m.SimulationData.Pointer == srcM.SimulationData.Pointer) throw new Exception("shallow model clone");
                m.name = m._identifier = md + (i == 0 ? "" : "_" + i);
                ModelAlias[m._identifier] = srcM._identifier;
                var ms = m.SimulationData;
                int mh = ms._maxHealth;
                ScaleInt(ms._skirmishOverrides, "OVERRIDE_KEY_Health", ref mh, spec.Hp);
                ms._maxHealth = mh;
                k += CloneWeapons(pack, m.UnitySystemData, short_, ref k, spec.Damage);
                m.Register();
                // speeds are filled in by registration
                speed0 = ms.RunSpeed;
                ms.RunSpeed *= spec.Speed;
                ms.ChargeSpeed *= spec.Speed;
                ms.CombatSpeed *= spec.Speed;
                speed1 = ms.RunSpeed;
                u.Models[i].Model = m;
                before += u.Models[i].Amount;
                if (u.Models[i].Amount > 1) u.Models[i].Amount = Math.Max(1, (int)Math.Round(u.Models[i].Amount * spec.Squad));
                after += u.Models[i].Amount;
            }

            k += CloneWeapons(pack, u.UnitySystemData, short_, ref k, spec.Damage);
            var s = u.SimulationData;
            float up = s._requisitionUpkeep;
            if (s._skirmishOverrides != null && s._skirmishOverrides.TryGetFloatOverride("OVERRIDE_KEY_RequisitionUpkeep", out var o)) up = o;
            s._skirmishOverrides?.ClearFloatOverride("OVERRIDE_KEY_RequisitionUpkeep");
            s._requisitionUpkeep = up * spec.Cost;
            Plugin.Note($"unit {spec.Id} from {spec.Donor}: models {before} -> {after}, speed {speed0:0.0} -> {speed1:0.0}, weapons cloned {k}");
        }

        static int CloneWeapons(Pack pack, SystemDataList list, string short_, ref int k, float mult)
        {
            if (list == null || Math.Abs(mult - 1f) < 0.001f) return 0;
            int n = 0;
            foreach (var w in Find<WeaponData>(list))
            {
                var ws = w.WeaponSharedData;
                if (ws == null) continue;
                var g = U.Instantiate(ws);
                g.name = g._identifier = $"wpn{pack.Infix}{short_}_{k + n}";
                float dmg = g.Damage;
                ScaleFloat(g._skirmishOverrides, "OVERRIDE_KEY_Damage", ref dmg, mult);
                g.Damage = dmg;
                g.Register();
                w.WeaponSharedData = g;
                n++;
            }

            return n;
        }

        static void ScaleInt(SkirmishOverrideCollection c, string key, ref int field, float mult)
        {
            if (c != null && c.TryGetIntOverride(key, out var v)) c.SetIntOverride(key, (int)Math.Round(v * mult));
            field = (int)Math.Round(field * mult);
        }

        static void ScaleFloat(SkirmishOverrideCollection c, string key, ref float field, float mult)
        {
            if (c != null && c.TryGetFloatOverride(key, out var v)) c.SetFloatOverride(key, v * mult);
            field *= mult;
        }

        /// <summary>Structure twin: phase health and construction points (never on objects shared with the donor original).</summary>
        internal static void ScaleStructure(Pack pack, StructureData src, StructureData s)
        {
            if (Math.Abs(pack.BuildingHp - 1f) < 0.001f && Math.Abs(pack.BuildingTime - 1f) < 0.001f) return;
            var sim = s.SimulationData;
            if (sim == null || src.SimulationData == null || sim.Pointer == src.SimulationData.Pointer) return;
            var phases = sim.StructureSimPhases;
            var srcPhases = src.SimulationData.StructureSimPhases;
            if (phases == null || (srcPhases != null && phases.Pointer == srcPhases.Pointer)) return;
            for (int i = 0; i < phases.Count; i++)
            {
                var ph = phases[i];
                if (ph == null || (srcPhases != null && i < srcPhases.Count && srcPhases[i] != null && ph.Pointer == srcPhases[i].Pointer)) continue;
                int hp = ph._maxHealth;
                ScaleInt(ph._skirmishOverrides, "OVERRIDE_KEY_Health", ref hp, pack.BuildingHp);
                ph._maxHealth = hp;
                var site = ph.TryCast<ConstructionSitePhaseSimulationData>();
                if (site != null) site.MaxConstructionPoints *= pack.BuildingTime;
            }

            BuildingsScaled++;
        }

        internal static void ScaleConstruction(Pack pack, ConstructionOptionData src, ConstructionOptionData c)
        {
            var sim = c.SimulationData;
            if (sim == null || src.SimulationData == null || sim.Pointer == src.SimulationData.Pointer || Math.Abs(pack.BuildingCost - 1f) < 0.001f) return;
            var o = sim._skirmishOverrides;
            if (o != null && o.TryGetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", out var oc) && oc != null)
                o.SetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", ScaleCost(oc, pack.BuildingCost));
            if (sim._buildCost != null) sim._buildCost = ScaleCost(sim._buildCost, pack.BuildingCost);
            sim._cachedCombinedBuildCost = null;
        }

        static ResourceCost[] ScaleCost(ResourceCost[] cost, float mult)
        {
            if (cost == null) return null;
            var r = new ResourceCost[cost.Length];
            for (int i = 0; i < cost.Length; i++) r[i] = new ResourceCost(cost[i].TypeOfResource, (float)Math.Round(cost[i].Amount * mult));
            return r;
        }

        public static void AgentAlias(KingArt.BattleLib.AI.Skirmish.Purchase.AbstractUnitAgent __instance, ref string __0)
        {
            try
            {
                if (!Hive.Ready || __0 == null) return;
                var bb = __instance._blackBoard;
                if (bb == null) return;
                var n = Hive.Translate((int)bb.BattleSlotId, __0);
                if (!ReferenceEquals(n, __0))
                {
                    __0 = n;
                    AiMapped++;
                }
            }
            catch
            {
            }
        }

        public static void BlackboardAlias1(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, ref string __0)
        {
            try
            {
                if (!Hive.Ready || __0 == null) return;
                var n = Hive.Translate((int)__instance.BattleSlotId, __0);
                if (!ReferenceEquals(n, __0)) BbMapped++;
                __0 = n;
            }
            catch
            {
            }
        }

        public static void BlackboardAlias2(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, ref string __1)
        {
            try
            {
                if (!Hive.Ready || __1 == null) return;
                __1 = Hive.Translate((int)__instance.BattleSlotId, __1);
            }
            catch
            {
            }
        }

        /// <summary>Starting units chosen by tag: pack slots get their twins, others never do.</summary>
        public static void TagListPostfix(BattleSlotId __2, Il2CppSystem.Collections.Generic.List<string> __result)
        {
            try
            {
                if (__result == null || !Hive.Ready) return;
                for (int i = 0; i < __result.Count; i++)
                {
                    var n = Hive.Translate((int)__2, __result[i]);
                    if (Hive.Trace) Plugin.Note($"hive trace: tag list slot {(int)__2}: {__result[i]} -> {n}");
                    if (!ReferenceEquals(n, __result[i]))
                    {
                        __result[i] = n;
                        TagMapped++;
                    }
                }
            }
            catch
            {
            }
        }
    }
}
