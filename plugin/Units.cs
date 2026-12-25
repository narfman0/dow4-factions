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
            // combat keys (absent = the donor's value): armour and AP are points added, the others are set
            public int Armor, Ap;
            public float? Invuln, Concealed;
            public bool? Melee;
            public string Tag;
            public float Aoc = 1;

            /// <summary>A stats rule's numbers for one donor unit.</summary>
            public Spec For(string id, string donor)
            {
                var s = (Spec)MemberwiseClone();
                s.Id = id;
                s.Donor = donor;
                s.Card = null;
                return s;
            }
        }

        /// <summary>DamageModelTag names a pack may give as "tag" (None is the game's "not set" and is refused).</summary>
        internal static readonly string[] TagNames = { "LightInfantry", "Infantry", "HeavyInfantry", "LightVehicle", "Vehicle", "HeavyVehicle", "Monster", "Hero", "Structure" };

        /// <summary>Test: no projectile / explosion / combi-weapon copies (bisect switch for the damage scaling).</summary>
        internal static bool NoProjectiles;

        /// <summary>Whole points from -10 to 10 (3 and 3.0 both count).</summary>
        static bool Points(JsonElement v, out int n)
        {
            n = 0;
            if (v.ValueKind != JsonValueKind.Number) return false;
            double d = v.GetDouble();
            if (d != Math.Floor(d) || d < -10 || d > 10) return false;
            n = (int)d;
            return true;
        }

        /// <summary>Multipliers and combat keys of one units.json entry or stats rule; bad values are refused with a note.</summary>
        static void ReadStats(Pack p, string where, JsonElement e, Spec s)
        {
            float F(string k, float d) => e.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetSingle() : d;
            s.Squad = F("squad", 1);
            s.Hp = F("hp", 1);
            s.Speed = F("speed", 1);
            s.Damage = F("damage", 1);
            s.Cost = F("cost", 1);
            s.Time = F("time", 1);
            void Bad(string k, string why) => Plugin.Note($"{p.Id}: units.json {where}: \"{k}\" {why}; ignored");
            if (e.TryGetProperty("armor", out var a))
            {
                if (Points(a, out var ai)) s.Armor = ai;
                else Bad("armor", "must be a whole number of points from -10 to 10");
            }

            if (e.TryGetProperty("ap", out var ap))
            {
                if (Points(ap, out var api)) s.Ap = api;
                else Bad("ap", "must be a whole number of points from -10 to 10");
            }

            if (e.TryGetProperty("invuln", out var iv))
            {
                if (iv.ValueKind == JsonValueKind.Number && iv.GetSingle() >= 0f && iv.GetSingle() <= 1f) s.Invuln = iv.GetSingle();
                else Bad("invuln", "must be a number from 0 to 1");
            }

            if (e.TryGetProperty("concealed", out var c))
            {
                if (c.ValueKind == JsonValueKind.Number && c.GetSingle() >= 0f && c.GetSingle() <= 200f) s.Concealed = c.GetSingle();
                else Bad("concealed", "must be metres from 0 to 200");
            }

            if (e.TryGetProperty("aoc", out var ao))
            {
                if (ao.ValueKind == JsonValueKind.Number && ao.GetSingle() >= 0f && ao.GetSingle() <= 5f) s.Aoc = ao.GetSingle();
                else Bad("aoc", "must be a multiplier from 0 to 5");
            }

            if (e.TryGetProperty("melee", out var m))
            {
                if (m.ValueKind == JsonValueKind.True || m.ValueKind == JsonValueKind.False) s.Melee = m.GetBoolean();
                else Bad("melee", "must be true or false");
            }

            if (e.TryGetProperty("tag", out var t))
            {
                var name = t.ValueKind == JsonValueKind.String ? Array.Find(TagNames, x => string.Equals(x, t.GetString(), StringComparison.OrdinalIgnoreCase)) : null;
                if (name != null) s.Tag = name;
                else Bad("tag", "must be one of " + string.Join(", ", TagNames));
            }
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
                    ReadStats(p, s.Id, e, s);
                    p.Specs.Add(s);
                }

                if (doc.RootElement.TryGetProperty("stats", out var stats))
                {
                    foreach (var e in stats.EnumerateObject())
                    {
                        var rule = new Spec();
                        ReadStats(p, "stats " + e.Name, e.Value, rule);
                        p.StatRules.Add((e.Name, rule));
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

        /// <summary>Clone model/vehicle identifier -> twin unit id (Census reads the live damage model back for it).</summary>
        internal static readonly Dictionary<string, string> ModelToUnit = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        /// <summary>Twin unit id -> the combat values Apply wrote (Census prints them beside what the simulation holds).</summary>
        internal static readonly Dictionary<string, string> Expect = new Dictionary<string, string>(StringComparer.Ordinal);

        /// <summary>Per twin: names and caches of the copies made for it, and the change list for its stats line.</summary>
        sealed class Ctx
        {
            public Pack Pack;
            public Spec Spec;
            public string Short;
            public int K, P;
            public readonly Dictionary<IntPtr, ProjectileData> Projectiles = new Dictionary<IntPtr, ProjectileData>();
            public readonly Dictionary<IntPtr, AdaptiveProjectileData> Adaptive = new Dictionary<IntPtr, AdaptiveProjectileData>();
            public readonly Dictionary<string, string> Explosions = new Dictionary<string, string>(StringComparer.Ordinal);
            public readonly Dictionary<IntPtr, WeaponSharedData> Combi = new Dictionary<IntPtr, WeaponSharedData>();
            public readonly List<string> Log = new List<string>();
            public bool DamageOn => Math.Abs(Spec.Damage - 1f) >= 0.001f;
            public bool WeaponsOn => DamageOn || Spec.Ap != 0;
            public string Name(string kind) => $"{kind}{Pack.Infix}{Short}_{P++}";
        }

        /// <summary>Own numbers for a unit clone (Hive made and renamed it; Hive registers it afterwards).</summary>
        internal static void Apply(Pack pack, Spec spec, UnitData src, UnitData u)
        {
            if (u.SimulationData.Pointer == src.SimulationData.Pointer || u.UnitySystemData.Pointer == src.UnitySystemData.Pointer ||
                (u.Vehicles.Count > 0 && u.Vehicles[0].Pointer == src.Vehicles[0].Pointer) ||
                (u.Models.Count > 0 && u.Models[0].Pointer == src.Models[0].Pointer)) throw new Exception("shallow unit clone");
            var short_ = spec.Id.Substring(("unit" + pack.Infix).Length);
            var md = "md" + pack.Infix + short_;
            var c = new Ctx { Pack = pack, Spec = spec, Short = short_ };
            var log = c.Log;
            int before = 0, after = 0;
            float speed0 = 0, speed1 = 0;
            for (int i = 0; i < u.Vehicles.Count; i++)
            {
                var srcVeh = u.Vehicles[i].Vehicle;
                var v = U.Instantiate(srcVeh);
                if (v.SimulationData.Pointer == srcVeh.SimulationData.Pointer) throw new Exception("shallow vehicle clone");
                v.name = v._identifier = md + (i == 0 ? "" : "_" + i);
                ModelAlias[v._identifier] = srcVeh._identifier;
                ModelToUnit[v._identifier] = spec.Id;
                var vs = v.SimulationData;
                int mh = vs._maxHealth;
                Add(log, v._identifier + " " + ScaleI(vs._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
                vs._maxHealth = mh;
                if (Math.Abs(spec.Aoc - 1f) >= 0.001f)
                {
                    int ac = vs._armourOfContempt;
                    Add(log, v._identifier + " " + ScaleI(vs._skirmishOverrides, "OVERRIDE_KEY_ArmourOfContempt", "armour of contempt", ref ac, spec.Aoc));
                    vs._armourOfContempt = ac;
                }

                speed0 = vs.MotionSpeed;
                vs.MotionSpeed *= spec.Speed;
                speed1 = vs.MotionSpeed;
                Combat(c, v.UnitySystemData, srcVeh.UnitySystemData, v._identifier);
                CloneWeapons(c, v.UnitySystemData);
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
                // A unit can have both: AdeptusMechanicus' Skitarii Marshal is one vehicle (the hero) with an escort
                // of two Vanguard models. Named alike, the escort's entry replaced the hero's in ModelAlias and the
                // hero was drawn as his escort (unit_tau_commander as a fire warrior). The escort gets its own name.
                m.name = m._identifier = md + (u.Vehicles.Count > 0 ? "_escort" : "") + (i == 0 ? "" : "_" + i);
                if (ModelAlias.TryGetValue(m._identifier, out var taken) && !string.Equals(taken, srcM._identifier, StringComparison.OrdinalIgnoreCase))
                    Plugin.Note($"{pack.Id}: {spec.Id}: clone id {m._identifier} already stands for {taken}, now for {srcM._identifier} (two clones under one name are drawn as one model)");
                ModelAlias[m._identifier] = srcM._identifier;
                ModelToUnit[m._identifier] = spec.Id;
                var ms = m.SimulationData;
                int mh = ms._maxHealth;
                Add(log, m._identifier + " " + ScaleI(ms._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
                ms._maxHealth = mh;
                if (Math.Abs(spec.Aoc - 1f) >= 0.001f)
                {
                    int ac = ms._armourOfContempt;
                    Add(log, m._identifier + " " + ScaleI(ms._skirmishOverrides, "OVERRIDE_KEY_ArmourOfContempt", "armour of contempt", ref ac, spec.Aoc));
                    ms._armourOfContempt = ac;
                }

                Combat(c, m.UnitySystemData, srcM.UnitySystemData, m._identifier);
                CloneWeapons(c, m.UnitySystemData);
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

            Combat(c, u.UnitySystemData, src.UnitySystemData, "unit");
            CloneWeapons(c, u.UnitySystemData);
            var s = u.SimulationData;
            var o = s._skirmishOverrides;
            float up = s._requisitionUpkeep, up0 = up;
            if (o != null && o.TryGetFloatOverride("OVERRIDE_KEY_RequisitionUpkeep", out var ou)) up = ou;
            o?.ClearFloatOverride("OVERRIDE_KEY_RequisitionUpkeep");
            s._requisitionUpkeep = up * spec.Cost;
            if (Math.Abs(s._requisitionUpkeep - up0) > 1e-4f) log.Add($"upkeep {up0:0.##}->{s._requisitionUpkeep:0.##}");
            if (before != after) log.Insert(0, $"squad {before}->{after}");
            if (Math.Abs(speed0 - speed1) > 1e-4f) log.Add($"speed {speed0:0.##}->{speed1:0.##}");

            // combat keys on the unit
            if (spec.Armor != 0)
            {
                int a = s._armor;
                Add(log, AddI(o, "OVERRIDE_KEY_Armor", "armor", ref a, spec.Armor, 0, 10));
                s._armor = a;
            }

            if (spec.Invuln.HasValue)
            {
                float iv = s._invulnerabilitySave;
                Add(log, SetF(o, "OVERRIDE_KEY_InvulnerabilitySave", "invuln", ref iv, spec.Invuln.Value));
                s._invulnerabilitySave = iv;
            }

            if (spec.Melee.HasValue && s.IsMeleeSpecialist != spec.Melee.Value)
            {
                log.Add($"melee specialist {s.IsMeleeSpecialist}->{spec.Melee.Value}");
                s.IsMeleeSpecialist = spec.Melee.Value;
            }

            // the skirmish AI weighs units by rating x health ratio: strength ~ total health x damage output, so the
            // rating follows the geometric mean of the two (squad size counts in both)
            double squadF = before > 0 ? (double)after / before : 1.0;
            double rf = squadF * Math.Sqrt(Math.Max(0.0, (double)spec.Hp * spec.Damage));
            if (Math.Abs(rf - 1.0) >= 0.001)
            {
                int r = s._rating;
                Add(log, ScaleI(o, "OVERRIDE_KEY_Rating", "rating", ref r, (float)rf, keepPositive: true));
                s._rating = r;
                if (s.RatingForSkirmish >= 0)
                {
                    int rs0 = s.RatingForSkirmish, rs1 = Math.Max(rs0 > 0 ? 1 : 0, (int)Math.Round(rs0 * rf));
                    s.RatingForSkirmish = rs1;
                    if (rs0 != rs1) log.Add($"skirmish rating {rs0}->{rs1}");
                }
            }

            Plugin.Note($"unit {spec.Id} from {spec.Donor}: models {before} -> {after}, speed {speed0:0.0} -> {speed1:0.0}, weapons cloned {c.K}");
            Plugin.Note($"stats {spec.Id} from {spec.Donor}: " + (log.Count == 0 ? "no change" : string.Join("; ", log)));
            if (spec.Armor != 0 || spec.Invuln.HasValue || spec.Melee.HasValue || spec.Tag != null || spec.Concealed.HasValue || Math.Abs(spec.Aoc - 1f) >= 0.001f)
                Expect[spec.Id] = $"armor {s._armor} invuln {s._invulnerabilitySave:0.##} melee {s.IsMeleeSpecialist}" +
                                  (spec.Tag != null ? " tag " + spec.Tag : "") + (spec.Concealed.HasValue ? $" concealed {spec.Concealed.Value:0.#}" : "") +
                                  (Math.Abs(spec.Aoc - 1f) >= 0.001f ? $" aoc x{spec.Aoc:0.##}" : "");
        }

        static readonly HashSet<string> Probed = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>
        /// Census: for the first puppet of a twin that got combat keys, what the live simulation holds — the unit's damage
        /// model (tag, size, armour, melee specialist, invulnerable save, Armour of Contempt, stealth ranges) and the
        /// registered unit data's skirmish getters — beside what Apply wrote. Main thread, read only, test runs only.
        /// </summary>
        internal static void CombatCensus(string modelId, int entity)
        {
            if (modelId == null || Probed.Count >= 24 || !ModelToUnit.TryGetValue(modelId, out var unit) || !Expect.TryGetValue(unit, out var want)) return;
            if (!Probed.Add(unit)) return;
            try
            {
                var cs = KingArt.BattleLib.Battle.CombatSystem;
                if (cs == null)
                {
                    Plugin.Note($"combat {unit}: no combat system");
                    return;
                }

                KingArt.BattleLib.Combat.DamageModelId id;
                bool ok;
                if (cs.TryGetDamageModelMemberId(entity, out var member))
                {
                    id = cs.GetDamageModelIdForMemberId(member);
                    ok = true;
                }
                else ok = cs.TryGetDamageModelId(entity, out id);

                string data = "";
                if (UnitData.TryGetData(unit, out var ud) && ud?.SimulationData != null)
                {
                    var sd = ud.SimulationData;
                    data = $"; unit data: armor {sd.Armor} invuln {sd.InvulnerabilitySave:0.##} melee {sd.IsMeleeSpecialist} rating {sd.Rating} max aoc {sd.GetMaxArmourOfContempt()}";
                }

                if (!ok || !cs.TryGetDamageModel(id, out var dm) || dm == null)
                {
                    Plugin.Note($"combat {unit} ({modelId}) entity {entity}: no damage model{data}; want {want}");
                    return;
                }

                dm.DetermineVisibilityStatUsage(out float conc, out float inv);
                Plugin.Note($"combat {unit} ({modelId}) entity {entity}: tag {dm.Tag} size {dm.Size} armor {dm.Armor:0.##} melee {dm.IsMeleeSpecialist} " +
                            $"invuln {dm.SyncInvulnerabilitySave:0.##} aoc {(dm.HasArmourOfContempt ? $"max {dm.MaxArmourOfContempt:0} per model kill {dm.ArmorOfContemptMultiplierPerModelKill:0.###}" : "none")} " +
                            $"gains aoc {dm.GainArmourOfContemptPerKill} visibility stats {dm.HasVisibilityStats} concealed {conc:0.#} invisible {inv:0.#} max hp {dm.SyncMaxHealth:0}{data}; want {want}");
            }
            catch (Exception e)
            {
                Plugin.Note($"combat {unit}: read failed: {e.Message}");
            }
        }

        static void Add(List<string> log, string s)
        {
            if (s != null && !s.EndsWith(" ", StringComparison.Ordinal)) log.Add(s);
        }

        /// <summary>Combat system data (damage model tag, stealth ranges, Armour of Contempt per kill) in one of the clone's lists.</summary>
        static void Combat(Ctx c, SystemDataList list, SystemDataList srcList, string where)
        {
            var spec = c.Spec;
            bool aoc = Math.Abs(spec.Aoc - 1f) >= 0.001f;
            if (list == null || (spec.Tag == null && !spec.Concealed.HasValue && !aoc)) return;
            var donor = new HashSet<IntPtr>();
            foreach (var d in Find<KingArt.Data.CombatData>(srcList))
            {
                donor.Add(d.Pointer);
                if (d.SimulationData != null) donor.Add(d.SimulationData.Pointer);
            }

            foreach (var cd in Find<KingArt.Data.CombatData>(list))
            {
                var cs = cd.SimulationData;
                if (cs == null) continue;
                if (donor.Contains(cd.Pointer) || donor.Contains(cs.Pointer))
                {
                    c.Log.Add($"{where} combat data shared with the donor: left alone");
                    continue;
                }

                var parts = new List<string>();
                if (spec.Tag != null)
                {
                    var t0 = cs.Tag;
                    cs.Tag = Enum.Parse<KingArt.BattleLib.Combat.DamageModel.DamageModelTag>(spec.Tag);
                    if (t0 != cs.Tag) parts.Add($"tag {t0}->{cs.Tag}");
                }

                if (spec.Concealed.HasValue)
                {
                    float c0 = cs.ConcealedRange;
                    cs.ConcealedRange = spec.Concealed.Value;
                    if (Math.Abs(c0 - cs.ConcealedRange) > 1e-4f) parts.Add($"concealed {c0:0.#}->{cs.ConcealedRange:0.#} (invisible {cs.InvisibleRange:0.#})");
                }

                if (aoc)
                {
                    float k0 = cs.ArmorOfContemptMultiplierPerModelKill;
                    bool g0 = cs.GainArmorOfContemptPerKill;
                    cs.ArmorOfContemptMultiplierPerModelKill = k0 * spec.Aoc;
                    if (spec.Aoc <= 0f) cs.GainArmorOfContemptPerKill = false;
                    if (Math.Abs(k0 - cs.ArmorOfContemptMultiplierPerModelKill) > 1e-5f) parts.Add($"aoc per kill {k0:0.###}->{cs.ArmorOfContemptMultiplierPerModelKill:0.###}");
                    if (g0 != cs.GainArmorOfContemptPerKill) parts.Add($"gains aoc {g0}->{cs.GainArmorOfContemptPerKill}");
                }

                if (parts.Count > 0) c.Log.Add($"{where} combat: " + string.Join(", ", parts));
            }
        }

        static void CloneWeapons(Ctx c, SystemDataList list)
        {
            if (list == null || !c.WeaponsOn) return;
            foreach (var w in Find<WeaponData>(list))
            {
                var ws = w.WeaponSharedData;
                if (ws == null) continue;
                w.WeaponSharedData = CloneShared(c, ws, $"wpn{c.Pack.Infix}{c.Short}_{c.K++}", 0);
            }
        }

        /// <summary>A twin's copy of a donor weapon: damage (direct, blast, per second) and AP scaled, its projectile,
        /// adaptive projectile and combi weapon copied the same way. Registered here.</summary>
        static WeaponSharedData CloneShared(Ctx c, WeaponSharedData ws, string name, int depth)
        {
            var g = U.Instantiate(ws);
            g.name = g._identifier = name;
            var o = g._skirmishOverrides;
            var parts = new List<string>();
            if (c.DamageOn)
            {
                float mult = c.Spec.Damage;
                float d = g.Damage;
                Add(parts, ScaleF(o, "OVERRIDE_KEY_Damage", "damage", ref d, mult));
                g.Damage = d;
                float b = g.AreaBlastDamage;
                Add(parts, ScaleF(o, "OVERRIDE_KEY_BlastDamage", "blast", ref b, mult));
                g.AreaBlastDamage = b;
                float ps = g.DamagePerSec;
                Add(parts, ScaleF(null, null, "per second", ref ps, mult));
                g.DamagePerSec = ps;
                g.DamageDecreasePerSec *= mult; // same fall-off time
            }

            if (c.Spec.Ap != 0)
            {
                int ap = g.ArmorPenetration;
                Add(parts, AddI(o, "OVERRIDE_KEY_ArmorPenetration", "ap", ref ap, c.Spec.Ap, 0, 99));
                g.ArmorPenetration = ap;
            }

            var ss = g.SimulationData;
            bool ownSim = ss != null && (ws.SimulationData == null || ss.Pointer != ws.SimulationData.Pointer);
            if (!NoProjectiles && ownSim)
            {
                var p0 = g.Projectile;
                if (p0 != null)
                {
                    var p1 = CloneProjectile(c, p0);
                    if (p1.Pointer != p0.Pointer)
                    {
                        g.Projectile = p1;
                        if (ss.ProjectileIdentifier == p0._identifier)
                        {
                            ss.ProjectileIdentifier = p1._identifier;
                            parts.Add("projectile " + p1._identifier);
                        }
                        else parts.Add($"projectile id '{ss.ProjectileIdentifier}' is not {p0._identifier}: left");
                    }
                }

                var a0 = g.AdaptiveProjectile;
                if (a0 != null)
                {
                    var a1 = CloneAdaptive(c, a0);
                    if (a1.Pointer != a0.Pointer)
                    {
                        g.AdaptiveProjectile = a1;
                        if (ss.AdaptiveProjectileIdentifier == a0._identifier)
                        {
                            ss.AdaptiveProjectileIdentifier = a1._identifier;
                            parts.Add("adaptive projectile " + a1._identifier);
                        }
                        else parts.Add($"adaptive projectile id '{ss.AdaptiveProjectileIdentifier}' is not {a0._identifier}: left");
                    }
                }

                var w0 = g.AttachedCombiWeaponSharedData;
                if (w0 != null && depth == 0)
                {
                    if (!c.Combi.TryGetValue(w0.Pointer, out var w1))
                        c.Combi[w0.Pointer] = w1 = CloneShared(c, w0, c.Name("wpc"), 1);
                    g.AttachedCombiWeaponSharedData = w1;
                    if (ss.AttachedCombiWeaponSimulationDataIdentifier == w0._identifier)
                    {
                        ss.AttachedCombiWeaponSimulationDataIdentifier = w1._identifier;
                        parts.Add("combi " + w1._identifier);
                    }
                    else parts.Add($"combi id '{ss.AttachedCombiWeaponSimulationDataIdentifier}' is not {w0._identifier}: left");
                }
            }
            else if (!ownSim) parts.Add("simulation data shared with the donor: projectiles left");

            g.Register();
            c.Log.Add($"{name} ({ws._identifier}): " + (parts.Count == 0 ? "no change" : string.Join(", ", parts)));
            return g;
        }

        static ProjectileData CloneProjectile(Ctx c, ProjectileData p)
        {
            if (c.Projectiles.TryGetValue(p.Pointer, out var done)) return done;
            var q = U.Instantiate(p);
            var s = q.SimulationData;
            if (s == null || p.SimulationData == null || s.Pointer == p.SimulationData.Pointer)
            {
                c.Log.Add($"projectile {p._identifier}: simulation data shared, not scaled");
                return c.Projectiles[p.Pointer] = p;
            }

            q.name = q._identifier = c.Name("prj");
            var o = s._skirmishOverrides;
            var parts = new List<string>();
            if (c.DamageOn)
            {
                float i = s._impactDamage, b = s._blastDamage;
                Add(parts, ScaleF(o, "OVERRIDE_KEY_ImpactDamage", "impact", ref i, c.Spec.Damage));
                Add(parts, ScaleF(o, "OVERRIDE_KEY_BlastDamage", "blast", ref b, c.Spec.Damage));
                s._impactDamage = i;
                s._blastDamage = b;
            }

            if (c.Spec.Ap != 0)
            {
                int ap = s._armorPenetration;
                Add(parts, AddI(o, "OVERRIDE_KEY_ArmorPenetration", "ap", ref ap, c.Spec.Ap, 0, 99));
                s._armorPenetration = ap;
            }

            var ex = s.ExplosionIdentifier;
            if (!string.IsNullOrEmpty(ex))
            {
                var ex1 = CloneExplosion(c, ex);
                if (ex1 != ex)
                {
                    s.ExplosionIdentifier = ex1;
                    parts.Add("explosion " + ex1);
                }
            }

            q.Register();
            c.Log.Add($"{q._identifier} ({p._identifier}): " + (parts.Count == 0 ? "no change" : string.Join(", ", parts)));
            return c.Projectiles[p.Pointer] = q;
        }

        static string CloneExplosion(Ctx c, string id)
        {
            if (c.Explosions.TryGetValue(id, out var done)) return done;
            c.Explosions[id] = id;
            if (!ExplosionData.TryGetData(id, out var e) || e == null)
            {
                c.Log.Add($"explosion {id}: not found, left");
                return id;
            }

            var q = U.Instantiate(e);
            var s = q.SimulationData;
            if (s == null || e.SimulationData == null || s.Pointer == e.SimulationData.Pointer)
            {
                c.Log.Add($"explosion {id}: simulation data shared, not scaled");
                return id;
            }

            q.name = q._identifier = c.Name("exp");
            var parts = new List<string>();
            float mult = c.DamageOn ? c.Spec.Damage : 1f;
            {
                var o = s._skirmishOverrides;
                float i = s._impactDamage, b = s._blastDamage;
                int ap = s._armorPenetration;
                Add(parts, ScaleF(o, "OVERRIDE_KEY_ImpactDamage", "impact", ref i, mult));
                Add(parts, ScaleF(o, "OVERRIDE_KEY_BlastDamage", "blast", ref b, mult));
                if (c.Spec.Ap != 0) Add(parts, AddI(o, "OVERRIDE_KEY_ArmorPenetration", "ap", ref ap, c.Spec.Ap, 0, 99));
                s._impactDamage = i;
                s._blastDamage = b;
                s._armorPenetration = ap;
            }

            var a = s.AreaOfEffect;
            var srcA = e.SimulationData.AreaOfEffect;
            if (a != null && (srcA == null || a.Pointer != srcA.Pointer))
            {
                var o = a._skirmishOverrides;
                float i = a._impactDamage, b = a._blastDamage;
                int ap = a._armorPenetration;
                Add(parts, ScaleF(o, "OVERRIDE_KEY_ImpactDamage", "area impact", ref i, mult));
                Add(parts, ScaleF(o, "OVERRIDE_KEY_BlastDamage", "area blast", ref b, mult));
                if (c.Spec.Ap != 0) Add(parts, AddI(o, "OVERRIDE_KEY_ArmorPenetration", "area ap", ref ap, c.Spec.Ap, 0, 99));
                a._impactDamage = i;
                a._blastDamage = b;
                a._armorPenetration = ap;
            }
            else if (a != null) parts.Add("area effect shared: left");

            q.Register();
            c.Log.Add($"{q._identifier} ({id}): " + (parts.Count == 0 ? "no change" : string.Join(", ", parts)));
            return c.Explosions[id] = q._identifier;
        }

        static AdaptiveProjectileData CloneAdaptive(Ctx c, AdaptiveProjectileData a)
        {
            if (c.Adaptive.TryGetValue(a.Pointer, out var done)) return done;
            var q = U.Instantiate(a);
            q.name = q._identifier = c.Name("apj");
            int n = 0;
            if (q.DefaultProjectile != null)
            {
                q.DefaultProjectile = CloneProjectile(c, q.DefaultProjectile);
                n++;
            }

            var l1 = q.Projectiles;
            if (l1 != null)
                for (int i = 0; i < l1.Count; i++)
                    if (l1[i]?.Projectile != null)
                    {
                        l1[i].Projectile = CloneProjectile(c, l1[i].Projectile);
                        n++;
                    }

            var l2 = q.TagProjectiles;
            if (l2 != null)
                for (int i = 0; i < l2.Count; i++)
                    if (l2[i]?.Projectile != null)
                    {
                        l2[i].Projectile = CloneProjectile(c, l2[i].Projectile);
                        n++;
                    }

            q.Register();
            c.Log.Add($"{q._identifier} ({a._identifier}): {n} projectiles swapped");
            return c.Adaptive[a.Pointer] = q;
        }

        /// <summary>Multiply a float field and its skirmish override (if it has one); a log entry when it changed.</summary>
        static string ScaleF(SkirmishOverrideCollection c, string key, string label, ref float field, float mult)
        {
            string ov = null;
            if (c != null && key != null && c.TryGetFloatOverride(key, out var v))
            {
                c.SetFloatOverride(key, v * mult);
                if (Math.Abs(v * mult - v) > 1e-4f) ov = $" (override {v:0.##}->{v * mult:0.##})";
            }

            float old = field;
            field *= mult;
            return Math.Abs(old - field) <= 1e-4f && ov == null ? null : $"{label} {old:0.##}->{field:0.##}{ov}";
        }

        /// <summary>Multiply an int field and its skirmish override (if it has one); a log entry when it changed.</summary>
        static string ScaleI(SkirmishOverrideCollection c, string key, string label, ref int field, float mult, bool keepPositive = false)
        {
            int R(int x)
            {
                int r = (int)Math.Round(x * mult);
                return keepPositive && x > 0 && r < 1 ? 1 : r;
            }

            string ov = null;
            if (c != null && c.TryGetIntOverride(key, out var v))
            {
                c.SetIntOverride(key, R(v));
                if (R(v) != v) ov = $" (override {v}->{R(v)})";
            }

            int old = field;
            field = R(field);
            return old == field && ov == null ? null : $"{label} {old}->{field}{ov}";
        }

        /// <summary>Add points to an int field and its override (if it has one), clamped; a log entry when it changed.</summary>
        static string AddI(SkirmishOverrideCollection c, string key, string label, ref int field, int delta, int lo, int hi)
        {
            string ov = null;
            if (c != null && c.TryGetIntOverride(key, out var v))
            {
                int nv = Math.Clamp(v + delta, lo, hi);
                c.SetIntOverride(key, nv);
                if (nv != v) ov = $" (override {v}->{nv})";
            }

            int old = field;
            field = Math.Clamp(field + delta, lo, hi);
            return old == field && ov == null ? null : $"{label} {old}->{field}{ov}";
        }

        /// <summary>Set a float field and its override (if it has one); a log entry when it changed.</summary>
        static string SetF(SkirmishOverrideCollection c, string key, string label, ref float field, float value)
        {
            string ov = null;
            if (c != null && c.TryGetFloatOverride(key, out var v))
            {
                c.SetFloatOverride(key, value);
                if (Math.Abs(v - value) > 1e-5f) ov = $" (override {v:0.##}->{value:0.##})";
            }

            float old = field;
            field = value;
            return Math.Abs(old - field) <= 1e-5f && ov == null ? null : $"{label} {old:0.##}->{field:0.##}{ov}";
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
