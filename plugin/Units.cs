using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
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
            public string Id, Donor, Card, CardFrom;
            /// <summary>"equipment" of an extra unit: the id of its own copy of the upgrade that shows its weapon in the panel, so that it has its own name and icon.</summary>
            public string Equipment;
            /// <summary>"bought" of an extra unit: upgrades it buys as copies of its own, donor upgrade id -> own id. Else it shares those of the
            /// donor's squad, and with them that squad's figure and numbers for the man who carries the new weapon.</summary>
            public readonly Dictionary<string, string> Bought = new Dictionary<string, string>(StringComparer.Ordinal);
            public float Squad = 1, Hp = 1, Speed = 1, Damage = 1, Cost = 1, Time = 1;
            // combat keys (absent = the donor's value): armour and AP are points added, the others are set
            public int Armor, Ap;
            public float? Invuln, Concealed;
            public bool? Melee;
            public string Tag;
            public float Aoc = 1;
            /// <summary>"spacing": how much room a commander who is a vehicle with an escort gets in his squad (Escort.cs).</summary>
            public float Spacing = 1;
            /// <summary>Population the unit takes; requisition and power it costs per minute (then `cost` leaves the upkeep alone).</summary>
            public int? Population;
            public float[] Upkeep;
            /// <summary>One at a time: a second one cannot be bought while one lives or is being built.</summary>
            public bool Limited;
            /// <summary>"transport": how many squads it carries (Transports.cs). "boards": false = it is never carried itself.</summary>
            public int Room;
            public bool? Boards;
            /// <summary>"icon": the sign over the squad and on its card (HeavyMelee). Key = the donor's sign it stands for, "*" = whatever the donor has.</summary>
            public Dictionary<string, string> Icon;
            /// <summary>Fighting.cs. Stealth: null = the donor's, empty = none, else the invisible and the concealed range.</summary>
            public float[] Stealth;
            public KingArt.BattleLib.Combat.CombatStyle? Style;
            /// <summary>Weapons that never fire: donor id prefixes, or "*" alone.</summary>
            public string[] Silent;
            /// <summary>"sweep" and "fall" (Giants.cs).</summary>
            public Giant Giant;
            /// <summary>"own": numbers in place of the donor's, and what he can do (Own.cs).</summary>
            public Own Own;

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

        /// <summary>The game's signs for what a unit is good at (UIEntityData.MainIcon without "IngameHUDAtlas$$Generic_Icon_").</summary>
        internal static readonly string[] SignNames = { "LightMelee", "HeavyMelee", "LightRanged", "HeavyRanged", "Sniper", "Psychic", "ArmorPen", "EnergyBlast", "Flame", "Rocket", "Shell", "Throwable", "Jump", "Mobility" };
        const string Sign = "IngameHUDAtlas$$Generic_Icon_";

        /// <summary>A fresh twin's sign by its "icon" key; every sign is in the log of a census run.</summary>
        internal static void SetSign(Spec spec, string twin, KingArt.Data.UIEntityData ui)
        {
            var was = ui.MainIcon;
            var k = was != null && was.StartsWith(Sign, StringComparison.Ordinal) ? was.Substring(Sign.Length) : was;
            string to = null;
            if (spec?.Icon != null && (k == null || !spec.Icon.TryGetValue(k, out to))) spec.Icon.TryGetValue("*", out to);
            if (to != null && to != k) ui.MainIcon = Sign + to;
            else to = null;
            if (to != null || (Plugin.CensusOn && twin.StartsWith("unit_", StringComparison.Ordinal))) Plugin.Note($"sign {twin}: {k ?? "none"}{(to == null ? "" : " -> " + to)}");
        }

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
        internal static void ReadStats(Pack p, string where, JsonElement e, Spec s)
        {
            void Bad(string k, string why) => Plugin.Note($"{p.Id}: units.json {where}: \"{k}\" {why}; ignored");
            float F(string k, float d)
            {
                if (!e.TryGetProperty(k, out var v)) return d;
                if (v.ValueKind == JsonValueKind.Number && v.GetSingle() > 0f) return v.GetSingle();
                Bad(k, "must be a positive number (a multiplier)");
                return d;
            }

            s.Squad = F("squad", 1);
            s.Hp = F("hp", 1);
            s.Speed = F("speed", 1);
            s.Damage = F("damage", 1);
            s.Cost = F("cost", 1);
            s.Time = F("time", 1);
            s.Spacing = F("spacing", 1);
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

            if (e.TryGetProperty("population", out var po))
            {
                if (po.ValueKind == JsonValueKind.Number && po.TryGetInt32(out var pn) && pn >= 0) s.Population = pn;
                else Bad("population", "must be a whole number, 0 or more");
            }

            if (e.TryGetProperty("upkeep", out var uk))
            {
                bool Fine(JsonElement x) => x.ValueKind == JsonValueKind.Number && x.GetSingle() >= 0f;
                if (Fine(uk)) s.Upkeep = new[] { uk.GetSingle() };
                else if (uk.ValueKind == JsonValueKind.Array && uk.GetArrayLength() == 2 && Fine(uk[0]) && Fine(uk[1])) s.Upkeep = new[] { uk[0].GetSingle(), uk[1].GetSingle() };
                else Bad("upkeep", "must be requisition per minute, or [requisition, power]");
            }

            if (e.TryGetProperty("limit", out var li))
            {
                if (li.ValueKind == JsonValueKind.Number && li.TryGetInt32(out var ln) && ln == 1) s.Limited = true;
                else Bad("limit", "must be 1 (the game's own condition knows no other)");
            }

            if (e.TryGetProperty("transport", out var tr))
            {
                if (tr.ValueKind == JsonValueKind.Object && tr.TryGetProperty("squads", out var sq) && sq.ValueKind == JsonValueKind.Number && sq.TryGetInt32(out var room) && room > 0) s.Room = room;
                else Bad("transport", "must be { \"squads\": a whole number, 1 or more }");
            }

            if (e.TryGetProperty("boards", out var bo))
            {
                if (bo.ValueKind == JsonValueKind.True || bo.ValueKind == JsonValueKind.False) s.Boards = bo.GetBoolean();
                else Bad("boards", "must be true or false");
            }

            if (e.TryGetProperty("icon", out var ic))
            {
                var d = new Dictionary<string, string>(StringComparer.Ordinal);
                if (ic.ValueKind == JsonValueKind.String) d["*"] = ic.GetString();
                else if (ic.ValueKind == JsonValueKind.Object)
                    foreach (var x in ic.EnumerateObject()) d[x.Name] = x.Value.ValueKind == JsonValueKind.String ? x.Value.GetString() : null;
                if (d.Count > 0 && d.All(x => (x.Key == "*" || SignNames.Contains(x.Key)) && SignNames.Contains(x.Value))) s.Icon = d;
                else Bad("icon", "must be one of " + string.Join(", ", SignNames) + ", or { \"the donor's\": \"ours\" }");
            }

            Fighting.Read(e, s, Bad);
            s.Giant = Giant.Read(e, Bad);
            s.Own = Own.Read(e, Bad);
        }

        internal static int BuildingsScaled;
        /// <summary>Clone model/vehicle identifier -> donor's (the overlay mapping is keyed by donor models).</summary>
        internal static readonly Dictionary<string, string> ModelAlias = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        /// <summary>A twin's copy of a gun -> the donor's (Shots.cs: effects.json names the game's guns).</summary>
        internal static readonly Dictionary<string, string> WeaponAlias = new Dictionary<string, string>(StringComparer.Ordinal);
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

                DoW4Factions.Native.Read(p, doc.RootElement);
                DoW4Factions.Abilities.Read(p, doc.RootElement);
                DoW4Factions.Leaders.Read(p, doc.RootElement);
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

                if (doc.RootElement.TryGetProperty("teleporters", out var gates) && gates.ValueKind == JsonValueKind.Array)
                    foreach (var e in gates.EnumerateArray()) p.Teleporters.Add(e.GetString());

                if (doc.RootElement.TryGetProperty("upgrades", out var upgrades))
                {
                    foreach (var e in upgrades.EnumerateObject())
                    {
                        var rule = new Spec();
                        ReadStats(p, "upgrades " + e.Name, e.Value, rule);
                        p.UpgradeRules.Add((e.Name, rule));
                    }

                    p.UpgradeRules.Sort((a, b) => b.prefix.Length.CompareTo(a.prefix.Length));
                }

                Transports.AddRule(p);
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
            // these three read the current phase's tables, which hold donor ids while the pack's AI plans in donor ids
            var counts = new HashSet<string> { "GetDesiredStructureCount", "TryGetDesiredFortificationCount", "TryGetDesiredStructureCount" };
            foreach (var m in AccessTools.GetDeclaredMethods(bb))
            {
                if (m.IsStatic) continue;
                var ps = m.GetParameters();
                if (first.Contains(m.Name) && ps.Length >= 1 && ps[0].ParameterType == typeof(string))
                    Patch(h, m, Ai.DesiredCounts && counts.Contains(m.Name) ? nameof(BlackboardPhaseId) : nameof(BlackboardAlias1));
                if (second.Contains(m.Name) && ps.Length >= 2 && ps[1].ParameterType == typeof(string)) Patch(h, m, nameof(BlackboardAlias2));
                // CanStructureProduceUnit(structure id, unit id) reads the structure's data and compares its production
                // options' unit ids: both ids in the slot's own ids, or a donor building is asked for a pack unit
                if (Ai.Producers && m.Name == "CanStructureProduceUnit" && ps.Length >= 2 && ps[0].ParameterType == typeof(string)) Patch(h, m, nameof(BlackboardAlias1));
            }

            // The blackboard's own books (owned units and structures by id, upgrade conversions) are filled from the
            // entities, so on a pack slot they hold twin ids. The buying agents do not ask the blackboard: they read
            // those tables themselves with the donor ids they plan in (ProductionBuildingAgent.ComputeUtilityValue:
            // _ownedStructureIdentifiers[option id]), always found 0 and bought the same building again and again
            // (49 barracks in one match). Every entry of a pack slot is kept under the donor's id as well.
            foreach (var m in AccessTools.GetDeclaredMethods(bb))
            {
                if (m.IsStatic) continue;
                var ps = m.GetParameters();
                bool one = ps.Length == 1 && ps[0].ParameterType == typeof(string);
                if (one && m.Name == "AddToOwnedStructuresIdentifiers") PatchPost(h, m, nameof(BookStructureAdd));
                if (one && m.Name == "RemoveFromOwnedStructureIdentifiers") PatchPost(h, m, nameof(BookStructureRemove));
                if (one && m.Name == "AddToOwnedUnitIdentifiers") PatchPost(h, m, nameof(BookUnitAdd));
                if (one && m.Name == "RemoveFromOwnedUnitIdentifiers") PatchPost(h, m, nameof(BookUnitRemove));
                if (m.Name == "AddToConversions" && ps.Length == 3) PatchPost(h, m, nameof(BookConversionAdd));
                if (m.Name == "RemoveFromConversions" && ps.Length == 2) PatchPost(h, m, nameof(BookConversionRemove));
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

            // Census: which projectiles pack slots really fire (proof that twins use their own copies)
            if (Plugin.CensusOn)
            {
                var ps = AccessTools.TypeByName("Assets.Code.Gameplay.Projectiles.ProjectileSystem");
                System.Reflection.MethodInfo create = null;
                if (ps != null)
                    foreach (var m in AccessTools.GetDeclaredMethods(ps))
                    {
                        var pa = m.GetParameters();
                        if (m.Name == "CreateProjectile" && !m.IsStatic && pa.Length > 3 && pa[2].ParameterType == typeof(string) &&
                            pa[3].ParameterType == typeof(BattleSlotId) && pa[1].ParameterType != typeof(string))
                            create = m;
                    }

                if (create == null) Plugin.Note("census: ProjectileSystem.CreateProjectile not found, projectile fire not logged");
                else
                    try
                    {
                        h.Patch(create, prefix: new HarmonyMethod(typeof(Units), nameof(FiredPrefix)));
                        Plugin.Note("census: hooked ProjectileSystem.CreateProjectile (first fire of each projectile by a pack slot is logged)");
                    }
                    catch (Exception e)
                    {
                        Plugin.Note("census: could not hook ProjectileSystem.CreateProjectile: " + e.Message);
                    }
            }
        }

        static readonly System.Collections.Concurrent.ConcurrentDictionary<string, int> Fired = new System.Collections.Concurrent.ConcurrentDictionary<string, int>();
        static readonly System.Collections.Concurrent.ConcurrentQueue<string> FiredLines = new System.Collections.Concurrent.ConcurrentQueue<string>();

        /// <summary>Census: the first time a pack slot fires each projectile id (copy `prj_...` or donor `prjctl_...`).</summary>
        public static void FiredPrefix(string __2, BattleSlotId __3, string __12)
        {
            try
            {
                if (__2 == null || !Hive.Ready) return;
                var pack = Packs.ForSlot((int)__3);
                if (pack == null) return;
                if (Fired.TryAdd(pack.Id + " " + __2, 1))
                    FiredLines.Enqueue($"census fire: slot {(int)__3} ({pack.Id}) fired projectile {__2} from weapon {__12 ?? "?"}" +
                                       (__2.StartsWith("prj" + pack.Infix, StringComparison.Ordinal) ? " (the twin's own copy)" : " (a donor projectile)"));
            }
            catch
            {
            }
        }

        /// <summary>Main thread: write the census fire lines queued by <see cref="FiredPrefix"/>.</summary>
        internal static void DrainFired()
        {
            while (FiredLines.TryDequeue(out var l)) Plugin.Note(l);
        }

        static void PatchPost(Harmony h, System.Reflection.MethodBase m, string postfix)
        {
            try
            {
                h.Patch(m, postfix: new HarmonyMethod(typeof(Units), postfix));
                Plugin.Note("hooked Blackboard." + m.Name + " (books also under donor ids)");
            }
            catch (Exception e)
            {
                Plugin.Note($"could not hook {m?.Name}: {e.Message}");
            }
        }

        [ThreadStatic] static bool _inBook;
        internal static int Booked;

        /// <summary>The donor id a pack slot's blackboard should also file a twin id under; null when there is none.</summary>
        static string BookDonor(KingArt.BattleLib.AI.Skirmish.Blackboard bb, string id)
        {
            if (_inBook || !Hive.Ready || id == null || bb == null) return null;
            var pack = Packs.ForSlot((int)bb.BattleSlotId);
            // only a pack whose AI still plans in donor ids needs the second entry (Ai.cs); for the others it would be a
            // phantom unit or building in every list the AI makes from its books
            if (pack == null || !Ai.BooksUnderDonorIds(pack)) return null;
            return Packs.ToDonor.TryGetValue(id, out var donor) && donor != id ? donor : null;
        }

        public static void BookStructureAdd(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, string __0)
        {
            try
            {
                var d = BookDonor(__instance, __0);
                if (d == null) return;
                _inBook = true;
                __instance.AddToOwnedStructuresIdentifiers(d);
                Booked++;
            }
            catch { }
            finally { _inBook = false; }
        }

        public static void BookStructureRemove(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, string __0)
        {
            try
            {
                var d = BookDonor(__instance, __0);
                if (d == null) return;
                _inBook = true;
                __instance.RemoveFromOwnedStructureIdentifiers(d);
            }
            catch { }
            finally { _inBook = false; }
        }

        public static void BookUnitAdd(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, string __0)
        {
            try
            {
                var d = BookDonor(__instance, __0);
                if (d == null) return;
                _inBook = true;
                __instance.AddToOwnedUnitIdentifiers(d);
                Booked++;
            }
            catch { }
            finally { _inBook = false; }
        }

        public static void BookUnitRemove(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, string __0)
        {
            try
            {
                var d = BookDonor(__instance, __0);
                if (d == null) return;
                _inBook = true;
                __instance.RemoveFromOwnedUnitIdentifiers(d);
            }
            catch { }
            finally { _inBook = false; }
        }

        public static void BookConversionAdd(KingArt.BattleLib.AI.Skirmish.Blackboard __instance,
            Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.AI.Skirmish.Blackboard.EntityConversion> __0, string __1, string __2)
        {
            try
            {
                var d1 = BookDonor(__instance, __1);
                var d2 = BookDonor(__instance, __2);
                if (d1 == null && d2 == null) return;
                _inBook = true;
                __instance.AddToConversions(__0, d1 ?? __1, d2 ?? __2);
            }
            catch { }
            finally { _inBook = false; }
        }

        public static void BookConversionRemove(KingArt.BattleLib.AI.Skirmish.Blackboard __instance,
            Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.AI.Skirmish.Blackboard.EntityConversion> __0, string __1)
        {
            try
            {
                var d = BookDonor(__instance, __1);
                if (d == null) return;
                _inBook = true;
                __instance.RemoveFromConversions(__0, d);
            }
            catch { }
            finally { _inBook = false; }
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
            public readonly Dictionary<IntPtr, WeaponSharedData> Combi = new Dictionary<IntPtr, WeaponSharedData>();
            /// <summary>Donor weapon -> this twin's first copy of it (for links between sibling weapons).</summary>
            public readonly Dictionary<IntPtr, WeaponSharedData> Weapons = new Dictionary<IntPtr, WeaponSharedData>();
            public readonly List<string> Log = new List<string>();
            public bool DamageOn => Math.Abs(Spec.Damage - 1f) >= 0.001f;
            public bool WeaponsOn => DamageOn || Spec.Ap != 0 || Spec.Own?.Weapons.Count > 0;
            /// <summary>The figure is a commander's escort: the numbers of "own" are the commander's.</summary>
            public bool Escort;
            /// <summary>Weapons that are not copied (null = all are).</summary>
            public HashSet<IntPtr> Keep;
            /// <summary>A model that joins by an upgrade: "silent": true does not mean its guns.</summary>
            public bool Bought;
            /// <summary>The name of the one copy made with this (CopyProjectile).</summary>
            public string Fixed;
            public string Name(string kind) => Fixed ?? $"{kind}{Pack.Infix}{Short}_{P++}";
        }

        /// <summary>A registered copy of a stock vehicle under another id, with a rule's numbers (Native.cs).</summary>
        internal static VehicleData CopyVehicle(Pack pack, Spec spec, VehicleData src, string id)
        {
            var c = new Ctx { Pack = pack, Spec = spec, Short = id.Substring(("md" + pack.Infix).Length) };
            var v = U.Instantiate(src);
            if (v.SimulationData.Pointer == src.SimulationData.Pointer) throw new Exception("shallow vehicle clone");
            v.name = v._identifier = id;
            ModelAlias[id] = src._identifier;
            var vs = v.SimulationData;
            int mh = vs._maxHealth;
            Add(c.Log, ScaleI(vs._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
            vs._maxHealth = mh;
            vs.MotionSpeed *= spec.Speed;
            CloneWeapons(c, v.UnitySystemData);
            v.Register();
            Plugin.Note($"native {id} from {src._identifier}: {string.Join("; ", c.Log)}, speed x{spec.Speed:0.##}, weapons cloned {c.K}");
            return v;
        }

        /// <summary>A registered copy of a stock infantry model under another id, with a rule's numbers (Native.cs).</summary>
        internal static ModelData CopyModel(Pack pack, Spec spec, ModelData src, string id)
        {
            var c = new Ctx { Pack = pack, Spec = spec, Short = id.Substring(("md" + pack.Infix).Length) };
            var m = U.Instantiate(src);
            if (m.SimulationData.Pointer == src.SimulationData.Pointer) throw new Exception("shallow model clone");
            m.name = m._identifier = id;
            ModelAlias[id] = src._identifier;
            var ms = m.SimulationData;
            int mh = ms._maxHealth;
            Add(c.Log, ScaleI(ms._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
            ms._maxHealth = mh;
            Fighting.Silence(spec, m.UnitySystemData, src.UnitySystemData, id, false, c.Log);
            CloneWeapons(c, m.UnitySystemData);
            m.Register();
            ms.RunSpeed *= spec.Speed;
            ms.ChargeSpeed *= spec.Speed;
            ms.CombatSpeed *= spec.Speed;
            Plugin.Note($"native {id} from {src._identifier}: {string.Join("; ", c.Log)}, speed x{spec.Speed:0.##}, weapons cloned {c.K}");
            return m;
        }

        /// <summary>The copies made for a pack's squads: model id -> id of the model copied. An upgrade that looks for a model has to
        /// look for these (Wargear.cs).</summary>
        internal static readonly Dictionary<string, string> SquadCopy = new Dictionary<string, string>(StringComparer.Ordinal);

        /// <summary>A registered copy of an infantry model with a unit's own numbers.</summary>
        static ModelData ScaledModel(Ctx c, ModelData srcM, string id, out float speed0, out float speed1)
        {
            var spec = c.Spec;
            var log = c.Log;
            var m = U.Instantiate(srcM);
            if (m.SimulationData.Pointer == srcM.SimulationData.Pointer) throw new Exception("shallow model clone");
            m.name = m._identifier = id;
            if (ModelAlias.TryGetValue(id, out var taken) && !string.Equals(taken, srcM._identifier, StringComparison.OrdinalIgnoreCase))
                Plugin.Note($"{c.Pack.Id}: {spec.Id}: clone id {id} already stands for {taken}, now for {srcM._identifier} (two clones under one name are drawn as one model)");
            ModelAlias[id] = SquadCopy[id] = srcM._identifier;
            ModelToUnit[id] = spec.Id;
            var ms = m.SimulationData;
            if (!c.Escort) spec.Own?.Of(ms, log);
            int mh = ms._maxHealth;
            Add(log, id + " " + ScaleI(ms._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
            ms._maxHealth = mh;
            if (Math.Abs(spec.Aoc - 1f) >= 0.001f)
            {
                int ac = ms._armourOfContempt;
                Add(log, id + " " + ScaleI(ms._skirmishOverrides, "OVERRIDE_KEY_ArmourOfContempt", "armour of contempt", ref ac, spec.Aoc));
                ms._armourOfContempt = ac;
            }

            Combat(c, m.UnitySystemData, srcM.UnitySystemData, id);
            Fighting.Silence(spec, m.UnitySystemData, srcM.UnitySystemData, id, c.Bought, log);
            CloneWeapons(c, m.UnitySystemData);
            m.Register();
            // speeds are filled in by registration
            if (!c.Escort) spec.Own?.Speed(ms, log);
            speed0 = ms.RunSpeed;
            ms.RunSpeed *= spec.Speed;
            ms.ChargeSpeed *= spec.Speed;
            ms.CombatSpeed *= spec.Speed;
            speed1 = ms.RunSpeed;
            return m;
        }

        /// <summary>The copy of a model that an upgrade puts into a squad, with the squad's numbers (Wargear.cs). keep: weapons an
        /// ability names; they stay the game's own, else the ability finds none.</summary>
        internal static ModelData CopyWargear(Pack pack, Spec spec, ModelData src, string id, HashSet<IntPtr> keep, bool bought = true)
        {
            var c = new Ctx { Pack = pack, Spec = spec, Short = id.Substring(("md" + pack.Infix).Length), Keep = keep, Bought = bought };
            var m = ScaledModel(c, src, id, out float s0, out float s1);
            if (Math.Abs(s0 - s1) > 1e-4f) c.Log.Add($"speed {s0:0.##}->{s1:0.##}");
            Plugin.Note($"wargear {id} from {src._identifier}, numbers of {spec.Id}: {string.Join("; ", c.Log)}");
            return m;
        }

        /// <summary>A registered copy of a vehicle (tanks, walkers, and every commander) with a unit's own numbers.</summary>
        static VehicleData ScaledVehicle(Ctx c, VehicleData srcVeh, string id, out float speed0, out float speed1)
        {
            var spec = c.Spec;
            var log = c.Log;
            var v = U.Instantiate(srcVeh);
            if (v.SimulationData.Pointer == srcVeh.SimulationData.Pointer) throw new Exception("shallow vehicle clone");
            v.name = v._identifier = id;
            ModelAlias[id] = srcVeh._identifier;
            ModelToUnit[id] = spec.Id;
            var vs = v.SimulationData;
            spec.Own?.Of(vs, log);
            int mh = vs._maxHealth;
            Add(log, id + " " + ScaleI(vs._skirmishOverrides, "OVERRIDE_KEY_Health", "hp", ref mh, spec.Hp));
            vs._maxHealth = mh;
            if (Math.Abs(spec.Aoc - 1f) >= 0.001f)
            {
                int ac = vs._armourOfContempt;
                Add(log, id + " " + ScaleI(vs._skirmishOverrides, "OVERRIDE_KEY_ArmourOfContempt", "armour of contempt", ref ac, spec.Aoc));
                vs._armourOfContempt = ac;
            }

            speed0 = vs.MotionSpeed;
            vs.MotionSpeed *= spec.Speed;
            speed1 = vs.MotionSpeed;
            Combat(c, v.UnitySystemData, srcVeh.UnitySystemData, id);
            Fighting.Silence(spec, v.UnitySystemData, srcVeh.UnitySystemData, id, c.Bought, log);
            CloneWeapons(c, v.UnitySystemData);
            Ring(c.Pack, v, srcVeh, log);
            v.Register();
            return v;
        }

        /// <summary>The copy of a vehicle that a weapon upgrade puts in place of the unit's own, with the unit's numbers (Wargear.cs).</summary>
        internal static VehicleData CopyWargearVehicle(Pack pack, Spec spec, VehicleData src, string id, HashSet<IntPtr> keep, bool bought)
        {
            var c = new Ctx { Pack = pack, Spec = spec, Short = id.Substring(("md" + pack.Infix).Length), Keep = keep, Bought = bought };
            var v = ScaledVehicle(c, src, id, out float s0, out float s1);
            if (Math.Abs(s0 - s1) > 1e-4f) c.Log.Add($"speed {s0:0.##}->{s1:0.##}");
            Plugin.Note($"wargear {id} from {src._identifier}, numbers of {spec.Id}: {string.Join("; ", c.Log)}");
            return v;
        }

        /// <summary>mapping.json "ring": the selection ring of a hull that covers the donor's. Only what the player sees; the simulation knows no ring.</summary>
        static void Ring(Pack pack, VehicleData v, VehicleData src, List<string> log)
        {
            var name = pack.Map.ModelNameFor(v._identifier) ?? pack.Map.ModelNameFor(src._identifier);
            if (name == null || !pack.Map.Models.TryGetValue(name, out var spec) || Math.Abs(spec.Ring - 1f) < 0.001f) return;
            // without dimensions of its own the ring takes the footprint
            float w = v.CustomCircleDimensions ? v.HoveredWidth : v.SimulationData.BodyWidth, h = v.CustomCircleDimensions ? v.HoveredHeight : v.SimulationData.BodyLength;
            v.CustomCircleDimensions = true;
            v.HoveredWidth = w * spec.Ring;
            v.HoveredHeight = h * spec.Ring;
            Add(log, $"{v._identifier} selection ring {w:0.##} x {h:0.##} -> {v.HoveredWidth:0.##} x {v.HoveredHeight:0.##}");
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
            Giants.Make(spec.Id, spec.Giant, log);
            int before = 0, after = 0;
            float speed0 = 0, speed1 = 0;
            for (int i = 0; i < u.Vehicles.Count; i++)
            {
                var srcVeh = pack.Native.Swapped(u.Vehicles[i].Vehicle);
                var v = ScaledVehicle(c, srcVeh, md + (i == 0 ? "" : "_" + i), out speed0, out speed1);
                u.Vehicles[i].Vehicle = v;
                before += u.Vehicles[i].Amount;
                if (u.Vehicles[i].Amount > 1) u.Vehicles[i].Amount = Math.Max(1, (int)Math.Round(u.Vehicles[i].Amount * spec.Squad));
                after += u.Vehicles[i].Amount;
            }

            c.Escort = u.Vehicles.Count > 0;
            for (int i = 0; i < u.Models.Count; i++)
            {
                // A unit can have both: AdeptusMechanicus' Skitarii Marshal is one vehicle (the hero) with an escort
                // of two Vanguard models. Named alike, the escort's entry replaced the hero's in ModelAlias and the
                // hero was drawn as his escort (unit_tau_commander as a fire warrior). The escort gets its own name.
                u.Models[i].Model = ScaledModel(c, pack.Native.Swapped(u.Models[i].Model), md + (u.Vehicles.Count > 0 ? "_escort" : "") + (i == 0 ? "" : "_" + i), out speed0, out speed1);
                if (Math.Abs(spec.Spacing - 1f) >= 0.001f)
                {
                    if (u.Vehicles.Count > 0) Escort.Add(spec.Id, u.Models[i].Model._identifier, spec.Spacing, log);
                    else log.Add("\"spacing\" is for a vehicle with an escort; it does nothing here");
                }

                before += u.Models[i].Amount;
                if (u.Models[i].Amount > 1) u.Models[i].Amount = Math.Max(1, (int)Math.Round(u.Models[i].Amount * spec.Squad));
                after += u.Models[i].Amount;
            }

            Combat(c, u.UnitySystemData, src.UnitySystemData, "unit");
            Fighting.Panel(pack, spec, u, log);
            Fighting.Style(spec, u, log);
            CloneWeapons(c, u.UnitySystemData);
            var s = u.SimulationData;
            var o = s._skirmishOverrides;
            spec.Own?.Of(s, log);
            float up = s._requisitionUpkeep, up0 = up;
            if (o != null && o.TryGetFloatOverride("OVERRIDE_KEY_RequisitionUpkeep", out var ou)) up = ou;
            o?.ClearFloatOverride("OVERRIDE_KEY_RequisitionUpkeep");
            s._requisitionUpkeep = spec.Upkeep != null ? spec.Upkeep[0] : up * spec.Cost;
            if (Math.Abs(s._requisitionUpkeep - up0) > 1e-4f) log.Add($"upkeep {up0:0.##}->{s._requisitionUpkeep:0.##}");
            if (spec.Upkeep?.Length == 2)
            {
                float pw = s._powerUpkeep;
                Add(log, SetF(o, "OVERRIDE_KEY_PowerUpkeep", "power upkeep", ref pw, spec.Upkeep[1]));
                s._powerUpkeep = pw;
            }

            if (spec.Population.HasValue) SetPopulation(u, src, spec.Population.Value, log);
            if (before != after)
            {
                log.Insert(0, $"squad {before}->{after}");
                Add(log, Cover.Fit(src, u, after));
            }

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
            // the stats line waits for the structure twins: their build options carry this unit's price and build time
            PendingStats[spec.Id] = (spec, log);
            if (spec.Armor != 0 || spec.Invuln.HasValue || spec.Melee.HasValue || spec.Tag != null || spec.Concealed.HasValue || Math.Abs(spec.Aoc - 1f) >= 0.001f || Fighting.Describe(spec) != "")
                Expect[spec.Id] = $"armor {s._armor} invuln {s._invulnerabilitySave:0.##} melee {s.IsMeleeSpecialist}" +
                                  (spec.Tag != null ? " tag " + spec.Tag : "") + (spec.Concealed.HasValue ? $" concealed {spec.Concealed.Value:0.#}" : "") +
                                  (Math.Abs(spec.Aoc - 1f) >= 0.001f ? $" aoc x{spec.Aoc:0.##}" : "") + Fighting.Describe(spec);
        }

        /// <summary>The population a unit takes: a system data entry of the unit, which the stock commanders do not have.</summary>
        static void SetPopulation(UnitData u, UnitData src, int amount, List<string> log)
        {
            var own = Find<PopulationCostOptionData>(u.UnitySystemData).FirstOrDefault();
            if (own == null)
            {
                own = new PopulationCostOptionData { Id = Guid.NewGuid().ToString(), SimulationData = new PopulationCostSimulationData() };
                u.UnitySystemData._list.Add(own.Cast<IAbstractSystemData>());
                log.Add($"population none->{amount}");
            }
            else
            {
                if (Find<PopulationCostOptionData>(src.UnitySystemData).Any(x => x.SimulationData.Pointer == own.SimulationData.Pointer)) throw new Exception("shallow population clone");
                log.Add($"population {own.SimulationData.Amount}->{amount}");
            }

            own.SimulationData._amount = amount;
            if (own.SimulationData._skirmishOverrides?.TryGetIntOverride("OVERRIDE_KEY_PopulationCost", out _) == true)
                own.SimulationData._skirmishOverrides.SetIntOverride("OVERRIDE_KEY_PopulationCost", amount);
        }

        /// <summary>
        /// units.json `limit`: 1. Every build option of such a unit gets the game's own condition IsLimitedUnitSpawnable (the Necron
        /// headquarters has it): it enters the unit in LimitedUnitSystem, which counts what lives and what is being built, and
        /// fails while there is one. Units with the same group name share one limit; the name is also what the tooltip shows
        /// ("Build limit: 1"), so each unit gets a "1" with its own number of blanks behind it.
        /// </summary>
        internal static void LimitOptions(Pack pack, StructureData s)
        {
            bool Limited(UnitData unit) => unit != null &&
                (pack.Native.Extra.Find(x => x.Id == unit._identifier) ?? (Packs.ToDonor.TryGetValue(unit._identifier, out var d) ? pack.SpecForDonor(d) : null))?.Limited == true;

            void Limit(UnitData unit, ConditionDataList conditions)
            {
                int n = pack.LimitedUnits.IndexOf(unit._identifier);
                if (n < 0)
                {
                    n = pack.LimitedUnits.Count;
                    pack.LimitedUnits.Add(unit._identifier);
                }

                conditions.Add(new IsLimitedUnitSpawnableConditionData
                {
                    Id = Guid.NewGuid().ToString(), DisplayInToolTip = true, LocaOverride = "", Unit = unit,
                    SimulationData = new KingArt.BattleLib.Data.Conditions.IsLimitedUnitSpawnableSimulationData { UnitIdentifier = unit._identifier, LimitedUnitGroupName = "1" + new string(' ', n + 1) }
                });
                Plugin.Note($"limit {unit._identifier}: one at a time from {s._identifier}");
            }

            foreach (var b in Find<UnitBuildOptionData>(s.UnitySystemData))
                if (Limited(b.Unit)) Limit(b.Unit, b.Conditions ??= new ConditionDataList());
            foreach (var b in Find<ReserveBuildOptionData>(s.UnitySystemData))
                if (Limited(b.ReserveUnit)) Limit(b.ReserveUnit, b.Conditions ??= new ConditionDataList());
        }

        static readonly HashSet<string> Probed = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>Twin unit id -> its spec and stats change list, until <see cref="FlushStats"/> writes the line.</summary>
        static readonly Dictionary<string, (Spec spec, List<string> log)> PendingStats = new Dictionary<string, (Spec, List<string>)>(StringComparer.Ordinal);
        /// <summary>Twin unit id -> build option notes ("price ...", "build time ...") with how many options got each.</summary>
        static readonly Dictionary<string, Dictionary<string, int>> OptionNotes = new Dictionary<string, Dictionary<string, int>>(StringComparer.Ordinal);
        /// <summary>Build option simulation objects already priced (one object may be listed twice).</summary>
        static readonly HashSet<IntPtr> Priced = new HashSet<IntPtr>();
        internal static int OptionsPriced;

        /// <summary>First priced unit build option per twin, read back through the game's getters after registration.</summary>
        static readonly List<(string twin, string building, UnitBuildOptionSimulationData sim)> ReadBack = new List<(string, string, UnitBuildOptionSimulationData)>();

        /// <summary>Hive.Prepare after registration: what the game's own BuildCost / BuildTime getters (overrides included) give.</summary>
        internal static void ReadBackPrices()
        {
            foreach (var (twin, building, sim) in ReadBack)
            {
                try
                {
                    Plugin.Note($"price read back {twin} in {building}: {Cost(sim.BuildCost)}, build time {sim.BuildTime:0.##} s");
                    sim._cachedCombinedBuildCost = null; // the getter caches; let the battle evaluate it itself
                }
                catch (Exception e)
                {
                    Plugin.Note($"price read back {twin}: failed: {e.Message}");
                }
            }

            ReadBack.Clear();
        }

        /// <summary>Hive.Prepare after the structure twins: one `stats` line per twin, build option price and time included.</summary>
        internal static void FlushStats()
        {
            foreach (var kv in PendingStats)
            {
                var (spec, log) = kv.Value;
                bool wanted = Math.Abs(spec.Cost - 1f) >= 0.001f || Math.Abs(spec.Time - 1f) >= 0.001f;
                if (OptionNotes.TryGetValue(kv.Key, out var notes))
                    foreach (var n in notes)
                        log.Add(n.Value > 1 ? $"{n.Key} ({n.Value} build options)" : n.Key);
                else if (wanted) log.Add($"cost x{spec.Cost:0.##} time x{spec.Time:0.##}: no build option of a pack building makes this unit");
                Plugin.Note($"stats {spec.Id} from {spec.Donor}: " + (log.Count == 0 ? "no change" : string.Join("; ", log)));
            }

            PendingStats.Clear();
            OptionNotes.Clear();
        }

        static void Note(string unit, string what)
        {
            if (what == null) return;
            if (!OptionNotes.TryGetValue(unit, out var d)) OptionNotes[unit] = d = new Dictionary<string, int>(StringComparer.Ordinal);
            d[what] = d.TryGetValue(what, out var n) ? n + 1 : 1;
        }

        static string Cost(ResourceCost[] cost)
        {
            if (cost == null || cost.Length == 0) return "free";
            var parts = new List<string>();
            foreach (var r in cost) parts.Add($"{r.Amount:0.##} {r.TypeOfResource}");
            return string.Join(" + ", parts);
        }

        /// <summary>Spec of the pack twin a build option names (its UnitData field is the twin after the Hive rewrite).</summary>
        static Spec SpecForOption(Pack pack, UnitData unit, string simId, out string twin)
        {
            twin = unit != null ? unit._identifier : simId;
            if (twin == null || !Packs.ToDonor.TryGetValue(twin, out var donor) || !pack.ToTwin.TryGetValue(donor, out var t) || t != twin) return null;
            var spec = pack.SpecForDonor(donor);
            if (spec == null || (Math.Abs(spec.Cost - 1f) < 0.001f && Math.Abs(spec.Time - 1f) < 0.001f)) return null;
            return spec;
        }

        /// <summary>Purchase price (`_buildCost` + `OVERRIDE_KEY_ResourceCost`, every resource, whole numbers) and build time
        /// (`_buildTime` + `OVERRIDE_KEY_Duration`) of one unit or reserve build option.</summary>
        static void Price(Spec spec, string twin, SkirmishOverrideCollection o, ref ResourceCost[] cost, ref float time, ref ResourceCost[] cached)
        {
            if (Math.Abs(spec.Cost - 1f) >= 0.001f)
            {
                string ov = null;
                if (o != null && o.TryGetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", out var oc) && oc != null)
                {
                    var n = ScaleCost(oc, spec.Cost);
                    o.SetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", n);
                    ov = $" (override {Cost(oc)} -> {Cost(n)})";
                }

                var c0 = cost;
                cost = ScaleCost(c0, spec.Cost);
                cached = null;
                Note(twin, $"price {Cost(c0)} -> {Cost(cost)}{ov}");
            }

            if (Math.Abs(spec.Time - 1f) >= 0.001f)
                Note(twin, ScaleF(o, "OVERRIDE_KEY_Duration", "build time", ref time, spec.Time));
        }

        /// <summary>A build option's own price (requisition, power) and time instead of the copied one's; the skirmish overrides go.</summary>
        internal static void SetPrice(UnitBuildOptionSimulationData sim, float[] price, float time)
        {
            var o = sim._skirmishOverrides;
            if (price != null && price.Length > 0)
            {
                var c = new List<ResourceCost>();
                for (int i = 0; i < price.Length && i < 2; i++) c.Add(new ResourceCost { TypeOfResource = (ResourceType)i, Amount = price[i] });
                sim._buildCost = c.ToArray();
                if (o != null && o.TryGetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", out _)) o.SetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", c.ToArray());
                sim._cachedCombinedBuildCost = null;
            }

            if (time <= 0f) return;
            o?.ClearFloatOverride("OVERRIDE_KEY_Duration");
            sim._buildTime = time;
        }

        /// <summary>Upgrade twin: price and time by the pack's "upgrades" rule, in the clone's own data only.</summary>
        internal static void PriceUpgrade(Pack pack, string donor, KingArt.Data.UpgradeData src, KingArt.Data.UpgradeData g)
        {
            Spec spec = null;
            foreach (var (prefix, rule) in pack.UpgradeRules)
                if (donor.StartsWith(prefix, StringComparison.Ordinal)) { spec = rule; break; }
            var sim = g.SimulationData;
            if (spec == null || sim == null) return;
            if (src.SimulationData != null && src.SimulationData.Pointer == sim.Pointer)
            {
                Plugin.Note($"upgrade {g._identifier}: data shared with the donor, price left");
                return;
            }

            ResourceCost[] cost = sim._upgradeCost, cached = sim._cachedCombinedUpgradeCosts;
            float time = sim._upgradeTime, t0 = time;
            var c0 = Cost(cost);
            Price(spec, g._identifier, sim._skirmishOverrides, ref cost, ref time, ref cached);
            sim._upgradeCost = cost;
            sim._upgradeTime = time;
            sim._cachedCombinedUpgradeCosts = cached;
            Plugin.Note($"upgrade {g._identifier}: price {c0} -> {Cost(cost)}, time {t0:0.#} -> {time:0.#} s; in effect {Cost(sim.UpgradeCost)}, {sim.UpgradeTime:0.#} s");
        }

        /// <summary>
        /// Structure twin: purchase price and build time of every pack unit it builds (units.json `cost` / `time`), in the
        /// clone's own build option objects (never the donor's). Runs after the Hive rewrite, before registration.
        /// </summary>
        internal static void ScaleBuildOptions(Pack pack, StructureData src, StructureData s)
        {
            if (s?.UnitySystemData == null) return;
            var donor = new HashSet<IntPtr>();
            foreach (var b in Find<UnitBuildOptionData>(src?.UnitySystemData))
                if (b.SimulationData != null)
                    donor.Add(b.SimulationData.Pointer);
            foreach (var b in Find<ReserveBuildOptionData>(src?.UnitySystemData))
                if (b.SimulationData != null)
                    donor.Add(b.SimulationData.Pointer);
            foreach (var b in Find<UnitRestorationOptionData>(src?.UnitySystemData))
                if (b.SimulationData != null)
                    donor.Add(b.SimulationData.Pointer);

            foreach (var b in Find<UnitBuildOptionData>(s.UnitySystemData))
            {
                var sim = b.SimulationData;
                if (sim == null) continue;
                var spec = SpecForOption(pack, b.Unit, sim.UnitIdentifier, out var twin);
                if (spec == null) continue;
                if (donor.Contains(sim.Pointer))
                {
                    Note(twin, $"build option in {s._identifier} shared with the donor: price and time left");
                    continue;
                }

                if (!Priced.Add(sim.Pointer)) continue;
                ResourceCost[] cost = sim._buildCost, cached = sim._cachedCombinedBuildCost;
                float time = sim._buildTime;
                Price(spec, twin, sim._skirmishOverrides, ref cost, ref time, ref cached);
                sim._buildCost = cost;
                sim._buildTime = time;
                sim._cachedCombinedBuildCost = cached;
                if (!ReadBack.Exists(x => x.twin == twin)) ReadBack.Add((twin, s._identifier, sim));
                OptionsPriced++;
            }

            foreach (var b in Find<ReserveBuildOptionData>(s.UnitySystemData))
            {
                var sim = b.SimulationData;
                if (sim == null) continue;
                var spec = SpecForOption(pack, b.ReserveUnit, sim.UnitIdentifier, out var twin);
                if (spec == null || donor.Contains(sim.Pointer) || !Priced.Add(sim.Pointer)) continue;
                ResourceCost[] cost = sim._buildCost, cached = sim._cachedCombinedBuildCost;
                float time = sim._buildTime;
                Price(spec, twin, sim._skirmishOverrides, ref cost, ref time, ref cached);
                sim._buildCost = cost;
                sim._buildTime = time;
                sim._cachedCombinedBuildCost = cached;
                OptionsPriced++;
            }

            foreach (var b in Find<UnitRestorationOptionData>(s.UnitySystemData))
            {
                var sim = b.SimulationData;
                if (sim == null) continue;
                var spec = SpecForOption(pack, b.Unit, sim.UnitIdentifier, out var twin);
                if (spec == null || Math.Abs(spec.Time - 1f) < 0.001f || donor.Contains(sim.Pointer) || !Priced.Add(sim.Pointer)) continue;
                float t = sim.RestorationTime;
                Note(twin, ScaleF(null, null, "restoration time", ref t, spec.Time));
                sim.RestorationTime = t;
                OptionsPriced++;
            }
        }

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
                            $"gains aoc {dm.GainArmourOfContemptPerKill} visibility stats {dm.HasVisibilityStats} concealed {conc:0.#} invisible {inv:0.#} max hp {dm.SyncMaxHealth:0}{data}; want {want}" +
                            (KingArt.BattleLib.Battle.UnitSystem.TryGetUnit(entity, out int squad) ? "; " + Fighting.Live(squad) : ""));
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
            if (list == null || (spec.Tag == null && !spec.Concealed.HasValue && !aoc && spec.Stealth == null)) return;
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

                Fighting.Ranges(spec, cs, where == "unit", parts);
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

        static HashSet<IntPtr> _abilityGuns;

        /// <summary>
        /// The weapons an ability fires once (Fragstorm, Oppressor cannon, overcharged plasma), and those they aim with. The ability
        /// looks for its weapon by id among those of its unit, so a copy under another id is a button that does nothing.
        /// They keep the game's damage: "damage" and "ap" of a unit are for the guns it fires by itself.
        /// </summary>
        static HashSet<IntPtr> AbilityGuns()
        {
            if (_abilityGuns != null) return _abilityGuns;
            var set = new HashSet<IntPtr>();
            foreach (var kv in AbstractAbilityData.DataByName)
                for (var w = kv.Value?.TryCast<TriggerWeaponAbilityData>()?.Weapon; w != null && set.Add(w.Pointer);)
                    w = w.SharedAimBoneWeaponSharedData;
            return _abilityGuns = set;
        }

        static void CloneWeapons(Ctx c, SystemDataList list)
        {
            if (list == null || !c.WeaponsOn) return;
            var donors = new List<WeaponSharedData>();
            var copies = new List<WeaponSharedData>();
            foreach (var w in Find<WeaponData>(list))
            {
                var ws = w.WeaponSharedData;
                if (ws == null) continue;
                if ((c.Keep != null && c.Keep.Contains(ws.Pointer)) || AbilityGuns().Contains(ws.Pointer))
                {
                    c.Log.Add($"{ws._identifier}: an ability names it, not copied");
                    continue;
                }

                var g = CloneShared(c, ws, $"wpn{c.Pack.Infix}{c.Short}_{c.K++}", 0);
                w.WeaponSharedData = g;
                donors.Add(ws);
                copies.Add(g);
                if (!c.Weapons.ContainsKey(ws.Pointer)) c.Weapons[ws.Pointer] = g;
            }

            // A weapon can aim with a sibling's bone (AdeptusMechanicus' Skorpius: cannon and artillery mode). The game
            // looks the sibling up by id among the weapons of the same entity; a copy still naming the donor's weapon
            // finds none ("failed to find its SharedAimBoneWeapon"), the weapon's view then throws and the battle is
            // disposed. Point each copy at the copy of its sibling.
            for (int i = 0; i < copies.Count; i++)
            {
                var g = copies[i];
                var a0 = g.SharedAimBoneWeaponSharedData;
                if (a0 == null) continue;
                if (!c.Weapons.TryGetValue(a0.Pointer, out var a1))
                {
                    c.Log.Add($"{g._identifier}: aims with {a0._identifier}, which this unit has no copy of: left");
                    continue;
                }

                g.SharedAimBoneWeaponSharedData = a1;
                var ss = g.SimulationData;
                var ds = donors[i].SimulationData;
                if (ss != null && (ds == null || ss.Pointer != ds.Pointer))
                {
                    ss.SharedAimBoneWeaponIdentifier = a1._identifier;
                    c.Log.Add($"{g._identifier}: aims with {a1._identifier} (was {a0._identifier})");
                }
                else c.Log.Add($"{g._identifier}: aims with {a0._identifier}, simulation data shared with the donor: left");
            }
        }

        /// <summary>A twin's copy of a donor weapon: damage (direct, blast, per second) and AP scaled, its projectile,
        /// adaptive projectile and combi weapon copied the same way. Registered here.</summary>
        static WeaponSharedData CloneShared(Ctx c, WeaponSharedData ws, string name, int depth)
        {
            var g = U.Instantiate(ws);
            g.name = g._identifier = name;
            WeaponAlias[name] = ws._identifier;
            var o = g._skirmishOverrides;
            var parts = new List<string>();
            c.Spec.Own?.Of(ws._identifier, g, parts);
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

            // The link to a projectile, adaptive projectile or combi weapon is the object field on the weapon asset
            // (WeaponSharedData.Projectile / AdaptiveProjectile / AttachedCombiWeaponSharedData). Register() runs
            // WeaponSharedData.ModifySimulationData, which writes the simulation's ProjectileIdentifier /
            // AdaptiveProjectileIdentifier / AttachedCombiWeaponSimulationDataIdentifier from those fields' _identifier;
            // until then a copy's simulation strings are empty. So: swap the object fields, register, then read back.
            var ss = g.SimulationData;
            bool ownSim = ss != null && (ws.SimulationData == null || ss.Pointer != ws.SimulationData.Pointer);
            ProjectileData p1 = null;
            AdaptiveProjectileData a1 = null;
            WeaponSharedData w1 = null;
            if (!NoProjectiles && ownSim)
            {
                var p0 = g.Projectile;
                if (p0 != null)
                {
                    p1 = CloneProjectile(c, p0);
                    if (p1.Pointer != p0.Pointer) g.Projectile = p1;
                    else p1 = null;
                }

                var a0 = g.AdaptiveProjectile;
                if (a0 != null)
                {
                    a1 = CloneAdaptive(c, a0);
                    if (a1.Pointer != a0.Pointer) g.AdaptiveProjectile = a1;
                    else a1 = null;
                }

                var w0 = g.AttachedCombiWeaponSharedData;
                if (w0 != null && depth == 0)
                {
                    if (!c.Combi.TryGetValue(w0.Pointer, out w1))
                        c.Combi[w0.Pointer] = w1 = CloneShared(c, w0, c.Name("wpc"), 1);
                    g.AttachedCombiWeaponSharedData = w1;
                }
            }
            else if (!ownSim) parts.Add("simulation data shared with the donor: projectiles left");

            g.Register();
            var sr = g.SimulationData;
            if (p1 != null) parts.Add(Linked("projectile", p1._identifier, sr?.ProjectileIdentifier));
            if (a1 != null) parts.Add(Linked("adaptive projectile", a1._identifier, sr?.AdaptiveProjectileIdentifier));
            if (w1 != null) parts.Add(Linked("combi", w1._identifier, sr?.AttachedCombiWeaponSimulationDataIdentifier));
            c.Log.Add($"{name} ({ws._identifier}): " + (parts.Count == 0 ? "no change" : string.Join(", ", parts)));
            return g;
        }

        /// <summary>What a registered weapon's simulation names against the copy it should name.</summary>
        static string Linked(string what, string copy, string simId)
        {
            if (simId == copy)
            {
                LinksOk++;
                return $"{what} {copy} linked";
            }

            LinksBad++;
            return $"{what} {copy} NOT linked (simulation names '{simId}')";
        }

        /// <summary>Weapon -> copy links read back after registration (factions.log `projectile links` line).</summary>
        internal static int LinksOk, LinksBad;

        /// <summary>A registered copy of a stock projectile under a name of the caller's, its damage scaled (Abilities.cs).</summary>
        internal static ProjectileData CopyProjectile(Pack pack, ProjectileData p, string name, float damage, List<string> log)
        {
            var c = new Ctx { Pack = pack, Spec = new Spec { Damage = damage }, Short = "", Fixed = name };
            var q = CloneProjectile(c, p);
            log.AddRange(c.Log);
            return q;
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
            WeaponAlias[q._identifier] = p._identifier;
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

            // the explosion is not ours to copy: ProjectileData.ModifySimulationData (run by Register) builds a fresh
            // ExplosionData "aoe_<projectile id>" from this projectile's simulation numbers (CreateExplosionData,
            // TransferSkirmishOverridesToExplosionData) and names it in ExplosionIdentifier
            q.Register();
            var s2 = q.SimulationData ?? s;
            var ex = s2.ExplosionIdentifier;
            if (string.IsNullOrEmpty(ex)) parts.Add("no explosion");
            else if (ExplosionData.TryGetData(ex, out var e) && e?.SimulationData != null)
                parts.Add($"explosion {ex} impact {e.SimulationData._impactDamage:0.##} blast {e.SimulationData._blastDamage:0.##} ap {e.SimulationData._armorPenetration}");
            else parts.Add($"explosion {ex} not registered");
            var kinds = SystemKinds(q.UnitySystemData);
            if (kinds != null) parts.Add("system data " + kinds);
            c.Log.Add($"{q._identifier} ({p._identifier}): " + string.Join(", ", parts));
            return c.Projectiles[p.Pointer] = q;
        }

        /// <summary>Class names of a system data list (what else a projectile carries that the damage keys may not reach).</summary>
        static string SystemKinds(SystemDataList list)
        {
            if (list == null || list._list == null || list._list.Count == 0) return null;
            var names = new List<string>();
            foreach (var item in list._list)
                if (item != null)
                    names.Add(item.TryCast<Il2CppSystem.Object>()?.GetIl2CppType().Name ?? "?");
            return names.Count == 0 ? null : string.Join("/", names);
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
            // AdaptiveProjectileData.ModifySimulationData fills the simulation's projectile objects from the fields above
            int linked = 0, total = 0;
            try
            {
                var mine = new HashSet<IntPtr>();
                foreach (var kv in c.Projectiles)
                    if (kv.Value?.SimulationData != null && kv.Value.Pointer != kv.Key)
                        mine.Add(kv.Value.SimulationData.Pointer);
                var sim = q.SimulationData;
                void Count(ProjectileSimulationData ps)
                {
                    if (ps == null) return;
                    total++;
                    if (mine.Contains(ps.Pointer)) linked++;
                }

                Count(sim?.DefaultProjectile);
                if (sim?.ProjectilesByTargetSize != null)
                    foreach (var kv in sim.ProjectilesByTargetSize)
                        Count(kv.Value);
                if (sim?.ProjectilesByTargetTag != null)
                    foreach (var kv in sim.ProjectilesByTargetTag)
                        Count(kv.Value);
            }
            catch (Exception e)
            {
                c.Log.Add($"{q._identifier}: read back failed: {e.Message}");
            }

            c.Log.Add($"{q._identifier} ({a._identifier}): {n} projectiles swapped, {linked} of {total} in its simulation are copies");
            return c.Adaptive[a.Pointer] = q;
        }

        /// <summary>Multiply a float field and its skirmish override (if it has one); a log entry when it changed.</summary>
        internal static string ScaleF(SkirmishOverrideCollection c, string key, string label, ref float field, float mult)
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

        internal static string SetI(SkirmishOverrideCollection c, string key, string label, ref int field, int value)
        {
            if (c != null && c.TryGetIntOverride(key, out _)) c.SetIntOverride(key, value);
            int old = field;
            field = value;
            return old == value ? null : $"{label} {old}->{value}";
        }

        /// <summary>Set a float field and its override (if it has one); a log entry when it changed.</summary>
        internal static string SetF(SkirmishOverrideCollection c, string key, string label, ref float field, float value)
        {
            string ov = null;
            if (c != null && key != null && c.TryGetFloatOverride(key, out var v))  // null: a number the game has no override for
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

        /// <summary>An id looked up in the current phase's tables: the pack's id when the phase data is the pack's copy, else the donor's.</summary>
        public static void BlackboardPhaseId(KingArt.BattleLib.AI.Skirmish.Blackboard __instance, ref string __0)
        {
            try
            {
                if (!Hive.Ready || __0 == null) return;
                int slot = (int)__instance.BattleSlotId;
                var pack = Packs.ForSlot(slot);
                if (pack == null) return;
                string n = Ai.DonorMode(pack) ? (Packs.ToDonor.TryGetValue(__0, out var donor) ? donor : __0) : Hive.Translate(slot, __0);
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
