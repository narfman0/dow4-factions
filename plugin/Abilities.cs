using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Assets.Code.Data;
using Assets.Code.Data.Buff;
using HarmonyLib;
using KingArt.BattleLib.Data;
using KingArt.Code.Data;
using KingArt.Data;
using KingArt.ListWrapper;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// units.json "abilities": what the units of a pack can do beyond the renamed abilities of their donor. Entries by id:
    ///
    ///   "abi_ork_x": { numbers }                    the pack's twin of that donor ability, with other numbers
    ///   "abi_ork_x": { "like": "abi_spm_y", ... }   the twin is made from another stock ability (any faction); whatever gave
    ///                                               the donor's ability, a unit or an upgrade, gives this one
    ///   "abi_&lt;id&gt;_z": { "like": "abi_nec_y", "give": ["unit_ork_shootaboy"], ... }   an ability of the pack's own, copied from a stock one
    ///
    ///   "give" / "take"   donor unit id prefixes that get it / lose it (every state of a squad is a unit id of its own); an extra unit of
    ///                     the pack by its own id, "take" also where "give" names its donor
    ///   "by"              a donor upgrade that brings an ability: the "give" units are offered a copy of it that brings this ability
    ///                     instead (two squads can share an upgrade and get different abilities from it)
    ///   cooldown, duration, radius, range, amount, period, charges, refill   plain values, in the game's units (refill: seconds for one charge)
    ///   hit               { "damage": 80, "ap": 10, "radius": 18 }: plain values of the circle a charge or a leap hits by itself
    ///   damage            multiplier on the explosions, areas and projectiles the ability makes, and on the hits it deals by itself
    ///   calls             the unit it brings to the field instead of its own: a donor unit id, or one of the pack's
    ///   buff              { "AllDamage": 0.2, ... } values of the stat changes its buff has; 0 takes one out
    ///   with              [["buff_adm_...", "FiringRate", 0.3], ...] stat changes copied from another stock buff
    ///   stack             false: the buff of several units of this kind counts once (areas: only for Armor, IncomingDamageMultiplier,
    ///                     MotionSpeed and the damage stats, the game has no code for the others)
    ///   fallen            true: healing also counts for the squad's fallen members; by itself it ends at what those still standing can hold
    ///   without           ["DamageTarget", ...] actions of the ability that are left out, by the first part of their class name; also
    ///                     those of its steps
    ///   auto              the AutoAbilityInfo that tells the computer player when to use it (docs/abilities-plan.md)
    ///   icon              the button's picture, atlas$$name
    ///
    /// The unit panel draws a button only for an ability that sits in an upgrade slot (a link alone registers the ability and
    /// the computer player uses it, but nobody can click it). So "give" adds a slot that comes filled, the way the
    /// Gorkanaut has its charge, with an upgrade upg_&lt;id&gt;_z that assigns the ability.
    ///
    /// Every object that is changed is a copy under the pack's own id; the stock ability, its buff and its explosions stay.
    /// </summary>
    internal sealed class AbilityRule
    {
        public string Id, Like, Auto, Icon, By, Calls;
        public readonly List<string> Give = new List<string>(), Take = new List<string>();
        public float? Cooldown, Duration, Radius, Range, Amount, Period, Refill;
        /// <summary>"hit": damage, AP and radius, those that are given.</summary>
        public readonly Dictionary<string, float> Hit = new Dictionary<string, float>(StringComparer.Ordinal);
        public int? Charges;
        public bool Stack = true, Fallen, Smoke;
        public readonly HashSet<string> Without = new HashSet<string>(StringComparer.Ordinal);
        public float Damage = 1f;
        public readonly Dictionary<string, float> Buff = new Dictionary<string, float>(StringComparer.OrdinalIgnoreCase);
        public readonly List<(string buff, string stat, float value)> With = new List<(string, string, float)>();
        /// <summary>An ability the donor does not have (its id carries the pack's infix).</summary>
        public bool Own;
        /// <summary>The registered copy, once the pack is prepared.</summary>
        public AbstractAbilityData Made;
        /// <summary>The upgrade that brings an own ability: it fills a slot of its own on every unit that gets it, or with "by" stands in
        /// the place of the donor's upgrade.</summary>
        public UpgradeData Carrier;
        public string CarrierId => "upg_" + (Id.StartsWith("abi_", StringComparison.Ordinal) ? Id.Substring(4) : Id);

        public bool Copies => Own || Like != null || Changes;
        bool Changes => Cooldown != null || Duration != null || Radius != null || Range != null || Amount != null || Period != null || Charges != null || Refill != null || Hit.Count > 0 ||
                        Damage != 1f || Buff.Count + With.Count + Without.Count > 0 || !Stack || Fallen || Auto != null || Icon != null || Calls != null || Smoke;
    }

    internal static class Abilities
    {
        static readonly string[] Keys =
        {
            "like", "give", "take", "by", "cooldown", "duration", "radius", "range", "amount", "period", "charges", "refill", "hit", "damage", "buff", "with", "stack", "fallen", "without", "auto", "icon", "calls", "smoke", "_comment"
        };

        internal static void Read(Pack p, JsonElement root)
        {
            if (!root.TryGetProperty("abilities", out var t) || t.ValueKind != JsonValueKind.Object) return;
            foreach (var e in t.EnumerateObject())
            {
                if (e.Name.StartsWith("_", StringComparison.Ordinal)) continue;
                try
                {
                    var r = new AbilityRule { Id = e.Name, Own = e.Name.StartsWith("abi" + p.Infix, StringComparison.Ordinal) };
                    foreach (var k in e.Value.EnumerateObject())
                        if (Array.IndexOf(Keys, k.Name) < 0) throw new Exception($"unknown key \"{k.Name}\"");
                    string S(string k) => e.Value.TryGetProperty(k, out var v) ? v.GetString() : null;
                    float? F(string k) => e.Value.TryGetProperty(k, out var v) ? v.GetSingle() : (float?)null;
                    void L(string k, List<string> to)
                    {
                        if (!e.Value.TryGetProperty(k, out var v)) return;
                        foreach (var x in v.EnumerateArray()) to.Add(x.GetString());
                    }

                    r.Like = S("like");
                    r.Auto = S("auto");
                    r.Icon = S("icon");
                    r.By = S("by");
                    r.Calls = S("calls");
                    L("give", r.Give);
                    L("take", r.Take);
                    r.Cooldown = F("cooldown");
                    r.Duration = F("duration");
                    r.Radius = F("radius");
                    r.Range = F("range");
                    r.Amount = F("amount");
                    r.Period = F("period");
                    r.Refill = F("refill");
                    r.Damage = F("damage") ?? 1f;
                    if (e.Value.TryGetProperty("hit", out var hi))
                        foreach (var x in hi.EnumerateObject())
                            if (x.Name == "damage" || x.Name == "ap" || x.Name == "radius") r.Hit[x.Name] = x.Value.GetSingle();
                            else throw new Exception($"\"hit\" knows no \"{x.Name}\"");
                    if (e.Value.TryGetProperty("charges", out var ch)) r.Charges = ch.GetInt32();
                    if (e.Value.TryGetProperty("buff", out var b))
                        foreach (var x in b.EnumerateObject()) r.Buff[x.Name] = x.Value.GetSingle();
                    if (e.Value.TryGetProperty("with", out var w))
                        foreach (var x in w.EnumerateArray()) r.With.Add((x[0].GetString(), x[1].GetString(), x[2].GetSingle()));
                    if (e.Value.TryGetProperty("stack", out var st)) r.Stack = st.GetBoolean();
                    if (e.Value.TryGetProperty("fallen", out var fa)) r.Fallen = fa.GetBoolean();
                    if (e.Value.TryGetProperty("smoke", out var sm)) r.Smoke = sm.GetBoolean();
                    if (e.Value.TryGetProperty("without", out var wo))
                        foreach (var x in wo.EnumerateArray()) r.Without.Add(x.GetString());
                    if (r.Own && r.Like == null) throw new Exception("an ability of the pack's own needs \"like\"");
                    if (r.By != null && !r.Own) throw new Exception("\"by\" is for abilities of the pack's own");
                    p.Abilities.Add(r);
                }
                catch (Exception x)
                {
                    Plugin.Note($"{p.Id}: units.json \"abilities\" {e.Name}: {x.Message}; skipped");
                }
            }

            Plugin.Note($"{p.Id}: {p.Abilities.Count} ability rules");
        }

        internal static AbilityRule RuleFor(Pack p, string donorAbility) => p.Abilities.Find(r => !r.Own && r.Id == donorAbility);

        /// <summary>The stock ability a rule's copy is made from, or null.</summary>
        internal static AbstractAbilityData Source(Pack p, AbilityRule r)
        {
            if (r?.Like == null) return null;
            if (AbstractAbilityData.TryGetData(r.Like, out var a) && a != null) return a;
            Plugin.Note($"abilities {p.Id}: no ability {r.Like} in the game, {r.Id} is {(r.Own ? "left out" : "the donor's")}");
            return null;
        }

        /// <summary>A fresh copy of a stock ability gets the rule's numbers. Before it is registered.</summary>
        internal static void Apply(Pack p, AbilityRule r, AbstractAbilityData src, AbstractAbilityData a)
        {
            var log = new List<string>();
            var from = src.GetSimulationData();
            var sim = a.GetSimulationData();
            if (sim == null || from == null || sim.Pointer == from.Pointer) throw new Exception("shallow ability copy");
            var o = sim._skirmishOverrides;
            void Set(float? value, string key, string label, Func<float> get, Action<float> set)
            {
                if (value == null) return;
                float x = get();
                var s = Units.SetF(o, key, label, ref x, value.Value);
                set(x);
                if (s != null) log.Add(s);
            }

            void No(object value, string label)
            {
                if (value != null) log.Add($"{label} does not exist on {a.GetIl2CppType().Name}: ignored");
            }

            Set(r.Cooldown, "OVERRIDE_KEY_Cooldown", "cooldown", () => sim._cooldown, x => sim._cooldown = x);
            if (r.Charges != null)
            {
                log.Add($"charges {sim.MaxCharges}->{r.Charges}");
                sim.MaxCharges = r.Charges.Value;
            }

            Set(r.Refill, null, "refill", () => sim.ChargeRefillCooldown, x => sim.ChargeRefillCooldown = x);
            var buff = sim.TryCast<BuffAbilitySimulationData>();
            var steps = sim.TryCast<MultiStepAbilitySimulationData>();
            var aid = sim.TryCast<AidAbilitySimulationData>();
            if (buff != null)
            {
                Set(r.Duration, "OVERRIDE_KEY_Duration", "duration", () => buff._duration, x => buff._duration = x);
                Set(r.Radius, "OVERRIDE_KEY_Radius", "radius", () => buff._radius, x => buff._radius = x);
            }
            else if (steps != null)
            {
                Set(r.Duration, "OVERRIDE_KEY_Duration", "duration", () => steps._activeDuration, x => steps._activeDuration = x);
                Set(r.Range, "OVERRIDE_KEY_MaxRange", "range", () => steps._range, x => steps._range = x);
            }
            else if (aid != null)
            {
                Set(r.Duration, "OVERRIDE_KEY_Duration", "duration", () => aid._aidMaxDuration, x => aid._aidMaxDuration = x);
                Set(r.Range, "OVERRIDE_KEY_MaxRange", "range", () => aid._range, x => aid._range = x);
                Set(r.Amount, null, "amount", () => aid.AidAmount, x => aid.AidAmount = x);
                Set(r.Period, null, "period", () => aid.AidPeriod, x => aid.AidPeriod = x);
                if (r.Fallen)
                {
                    // Register() fills the simulation's switch from the object, so it is the object's that counts
                    var data = a.TryCast<KingArt.Data.AidAbilityData>();
                    log.Add(data == null ? "fallen: no AidAbilityData, ignored" : $"heals beyond the standing members (limit was {data.LimitAidToModelsHealth})");
                    if (data != null) data.LimitAidToModelsHealth = false;
                }
            }
            else No(r.Duration, "duration");

            if (steps == null && aid == null) No(r.Range, "range");
            if (aid == null)
            {
                No(r.Amount, "amount");
                No(r.Period, "period");
                if (r.Fallen) log.Add("fallen does not exist on this ability: ignored");
            }

            if (r.Auto != null)
            {
                if (Code.Data.Abilities.AutoAbilityInfoData.TryGetData(r.Auto, out var info) && info != null)
                {
                    log.Add($"computer player: {(a.AutoAbilityInfo == null ? "nothing" : a.AutoAbilityInfo._identifier)}->{r.Auto}");
                    a.AutoAbilityInfo = info;
                }
                else log.Add($"no AutoAbilityInfo {r.Auto} in the game: left");
            }

            var icon = r.Icon ?? (string.IsNullOrEmpty(a.Icon) ? IconOf(src) : null);
            if (icon != null) a.Icon = icon;
            var all = new List<ActionDataList> { a.OnRegisterAbilityActions, a.OnRemoveAbilityActions, a.OnStartExecutionActions, a.ExecutingAbilityActions, a.OnCancelExecutionActions, a.OnFinishExecutionActions };
            var phases = r.Without.Count == 0 ? null : a.TryCast<KingArt.Data.MultiStepAbilityData>()?.Steps?._list;
            for (int i = 0; i < (phases?.Count ?? 0); i++) all.Add(phases[i]?.Actions);
            foreach (var actions in all)
            {
                var l = actions?._list;
                if (l == null || r.Without.Count == 0) continue;
                for (int i = l.Count - 1; i >= 0; i--)
                {
                    var kind = l[i]?.GetIl2CppType().Name;
                    if (kind == null || !r.Without.Contains(kind.Replace("ActionConfigData", ""))) continue;
                    l.RemoveAt(i);
                    log.Add("without " + kind);
                }
            }

            if (r.Smoke) log.Add(DoW4Factions.Smoke.Ability(a, r.Duration ?? 0f));
            Assets_(p, r, src, a, log);
            Plugin.Note($"abilities {p.Id}: {a._identifier} from {src._identifier}: {(log.Count == 0 ? "as it is" : string.Join("; ", log))}");
        }

        /// <summary>The buffs, areas and projectiles the ability names: own copies of those the rule changes.</summary>
        static void Assets_(Pack p, AbilityRule r, AbstractAbilityData src, AbstractAbilityData a, List<string> log)
        {
            bool buffs = r.Buff.Count + r.With.Count > 0 || r.Radius != null || !r.Stack, damage = Math.Abs(r.Damage - 1f) > 0.001f;
            if (!buffs && !damage && r.Hit.Count == 0) return;
            var made = new Dictionary<IntPtr, U>();
            int n = 0, hits = 0;
            var short_ = a._identifier.StartsWith("abi_", StringComparison.Ordinal) ? a._identifier.Substring(4) : a._identifier;
            U Copy(U x)
            {
                if (x == null) return x;
                if (made.TryGetValue(x.Pointer, out var done)) return done;
                U c = null;
                var real = Graph.Runtime(x);
                if (buffs && real is MultipleComponentBasedBuffData b) c = CopyBuff(r, b, $"buff_{short_}_{n++}", log);
                else if (damage && real is AreaEffectData e) c = CopyArea(r, e, $"aed_{short_}_{n++}", log);
                else if (damage && real is ProjectileData q) c = Units.CopyProjectile(p, q, $"prj_{short_}_{n++}", r.Damage, log);
                return made[x.Pointer] = c ?? x;
            }

            // a charge or a bite deals its hit in an action of its own, which belongs to the copied ability
            var theirs = new Graph.Visitor { MaxDepth = 12 };
            if (damage || r.Hit.Count > 0) Graph.Walk(src, theirs);
            void Hit(Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase o)
            {
                if ((!damage && r.Hit.Count == 0) || theirs.Visited.Contains(o.Pointer)) return;
                if (o is KingArt.BattleLib.Data.Actions.CreateDamageCircleActionConfigSimulationData c)
                {
                    if (r.Hit.TryGetValue("damage", out var hd)) c.Damage = hd;
                    if (r.Hit.TryGetValue("ap", out var ha)) c.ArmorPenetration = (int)ha;
                    if (r.Hit.TryGetValue("radius", out var hr)) c.Radius = hr;
                    if (r.Hit.Count > 0) log.Add($"hit set: {c.Damage:0.##} damage, AP {c.ArmorPenetration}, {c.Radius:0.##} m");
                    log.Add($"hit {c.Damage:0.##}->{c.Damage * r.Damage:0.##}");
                    c.Damage *= r.Damage;
                    hits++;
                }
                else if (o is KingArt.BattleLib.Data.Actions.DamageTargetActionConfigSimulationData t)
                {
                    log.Add($"hit {t.Damage:0.##}->{t.Damage * r.Damage:0.##}");
                    t.Damage *= r.Damage;
                    hits++;
                }
            }

            Graph.Walk(a, new Graph.Visitor { Asset = Copy, Object = Hit, MaxDepth = 12 });
            if (n + hits == 0) log.Add("nothing in it to change with buff, with, radius or damage");
        }

        /// <summary>"calls": after the ids in the copy are the pack's, before it is registered. unit = that unit's twin (or an extra unit).</summary>
        internal static void SetCalled(Pack p, AbilityRule r, UnitData unit)
        {
            if (unit == null)
            {
                Plugin.Note($"abilities {p.Id}: {r.Id} cannot call {r.Calls}: no such unit; it calls what it did");
                return;
            }

            var was = new List<string>();
            Graph.Walk(r.Made, new Graph.Visitor
            {
                Object = o =>
                {
                    if (!(o is SpawnUnitActionConfigData s)) return;
                    was.Add(s.UnitData?._identifier ?? "nobody");
                    s.UnitData = unit;
                    if (s.SimulationData != null) s.SimulationData.UnitIdentifier = unit._identifier;
                },
                MaxDepth = 12
            });
            Plugin.Note($"abilities {p.Id}: {r.Made._identifier} " + (was.Count == 0 ? "calls nobody, \"calls\" is ignored" : $"calls {unit._identifier} (was {string.Join(", ", was)})"));
        }

        static string Stat(string componentClass) =>
            componentClass.EndsWith("BuffComponentData", StringComparison.Ordinal) ? componentClass.Substring(0, componentClass.Length - "BuffComponentData".Length) : null;

        static string StatOf(ComponentSetData set, out BuffModifierComponentData modifier)
        {
            string stat = null;
            modifier = null;
            for (int i = 0; set?.Components != null && i < set.Components.Length; i++)
            {
                var c = set.Components[i];
                if (c == null) continue;
                var m = c.TryCast<BuffModifierComponentData>();
                if (m != null) modifier = m;
                else stat ??= Stat(c.GetIl2CppType().Name);
            }

            return stat;
        }

        static void SetModifier(BuffModifierComponentData m, string stat, float value, List<string> log)
        {
            var o = m._skirmishOverrides;
            string s;
            if (m._relativeModifier != 0f || (m._absoluteModifier == 0f && m._multiplicativeModifier == 0f))
            {
                float x = m._relativeModifier;
                s = Units.SetF(o, "OVERRIDE_KEY_RelativeBuffModifier", stat + " relative", ref x, value);
                m._relativeModifier = x;
            }
            else if (m._absoluteModifier != 0f)
            {
                float x = m._absoluteModifier;
                s = Units.SetF(o, "OVERRIDE_KEY_AbsoluteBuffModifier", stat + " absolute", ref x, value);
                m._absoluteModifier = x;
            }
            else
            {
                float x = m._multiplicativeModifier;
                s = Units.SetF(o, "OVERRIDE_KEY_MultiplicativeBuffModifier", stat + " multiplicative", ref x, value);
                m._multiplicativeModifier = x;
            }

            if (s != null) log.Add(s);
        }

        static MultipleComponentBasedBuffData CopyBuff(AbilityRule r, MultipleComponentBasedBuffData b, string id, List<string> log)
        {
            var c = (MultipleComponentBasedBuffData)Graph.Runtime(U.Instantiate(b));
            if (c.EachBuffComponents.Pointer == b.EachBuffComponents.Pointer) throw new Exception("shallow buff copy");
            c.name = c._identifier = id;
            log.Add($"{id} from {b._identifier}");
            var sets = c.EachBuffComponents.ComponentSets;
            var open = new HashSet<string>(r.Buff.Keys, StringComparer.OrdinalIgnoreCase);
            for (int i = sets.Count - 1; i >= 0; i--)
            {
                var stat = StatOf(sets[i], out var m);
                if (stat == null || !r.Buff.TryGetValue(stat, out var value)) continue;
                open.Remove(stat);
                if (value == 0f)
                {
                    sets.RemoveAt(i);
                    log.Add($"{stat} taken out");
                }
                else if (m != null) SetModifier(m, stat, value, log);
                else log.Add($"{stat} has no value to set");
            }

            foreach (var x in open) log.Add($"no {x} in {b._identifier}");
            foreach (var (other, stat, value) in r.With)
            {
                if (!MultipleComponentBasedBuffData.TryGetData(other, out var o) || o == null)
                {
                    log.Add($"no buff {other} in the game");
                    continue;
                }

                var spare = (MultipleComponentBasedBuffData)Graph.Runtime(U.Instantiate(o));
                bool found = false;
                for (int i = 0; i < spare.EachBuffComponents.ComponentSets.Count; i++)
                {
                    var set = spare.EachBuffComponents.ComponentSets[i];
                    if (!string.Equals(StatOf(set, out var m), stat, StringComparison.OrdinalIgnoreCase)) continue;
                    if (m != null) SetModifier(m, stat, value, log);
                    sets.Add(set);
                    log.Add($"{stat} added from {other}");
                    found = true;
                    break;
                }

                if (!found) log.Add($"no {stat} in {other}");
            }

            if (!r.Stack && c.CommonComponents?._list != null)
            {
                Assets.Code.Gameplay.Buffs.ComponentData.NonStackingBuffComponentData once = null;
                if (MultipleComponentBasedBuffData.TryGetData("buff_ork_gorkanaut_charge", out var o) && o != null)
                    foreach (var x in ((MultipleComponentBasedBuffData)Graph.Runtime(U.Instantiate(o))).CommonComponents._list)
                    {
                        once = x?.TryCast<Assets.Code.Gameplay.Buffs.ComponentData.NonStackingBuffComponentData>();
                        if (once == null) continue;
                        once.Id = id;
                        c.CommonComponents._list.Add(x);
                        break;
                    }

                log.Add(once != null ? "does not stack" : "no NonStacking part to copy");
                if (once != null) OwnerPart(c, log);
            }

            if (r.Radius != null && c.CommonComponents?._list != null)
                foreach (var x in c.CommonComponents._list)
                {
                    var radius = x?.TryCast<RadiusComponentData>();
                    if (radius == null) continue;
                    float v = radius._radius;
                    var s = Units.SetF(radius._skirmishOverrides, "OVERRIDE_KEY_Radius", "buff radius", ref v, r.Radius.Value);
                    radius._radius = v;
                    if (s != null) log.Add(s);
                }

            c.Register();
            return c;
        }

        /// <summary>
        /// The game's code for buffs that count once passes over a buff marked "processed by its owner" as a whole, unless it changes damage
        /// dealt: a debuff like abi_spm_termcptuniq_offense_debuff with more damage taken then did nothing at all. The stock aura that has both
        /// (buff_adm_skimarshaluniq_aurabuff) carries the mark on its damage part alone, so it is moved there.
        /// </summary>
        static void OwnerPart(MultipleComponentBasedBuffData c, List<string> log)
        {
            var common = c.CommonComponents._list;
            ComponentData mark = null;
            for (int i = common.Count - 1; i >= 0; i--)
            {
                if (common[i]?.TryCast<ProcessBuffByOwnerComponentData>() == null) continue;
                mark = common[i];
                common.RemoveAt(i);
            }

            if (mark == null) return;
            int parts = 0;
            var sets = c.EachBuffComponents.ComponentSets;
            for (int i = 0; i < sets.Count; i++)
            {
                var stat = StatOf(sets[i], out _);
                if (stat == null || !stat.Contains("Damage") || stat.Contains("Incoming") || stat.Contains("Taken")) continue;
                var old = sets[i].Components;
                bool has = false;
                foreach (var x in old) has |= x?.TryCast<ProcessBuffByOwnerComponentData>() != null;
                if (has) continue;
                var more = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<ComponentData>(old.Length + 1);
                for (int k = 0; k < old.Length; k++) more[k] = old[k];
                more[old.Length] = mark;
                sets[i].Components = more;
                parts++;
            }

            log.Add($"owner's mark on {parts} damage parts only");
        }

        static AreaEffectData CopyArea(AbilityRule r, AreaEffectData e, string id, List<string> log)
        {
            var c = (AreaEffectData)Graph.Runtime(U.Instantiate(e));
            var s = c.SimulationData;
            if (s == null || s.Pointer == e.SimulationData.Pointer) throw new Exception("shallow area copy");
            c.name = c._identifier = id;
            log.Add($"{id} from {e._identifier}");
            float b = s._blastDamage;
            var x = Units.ScaleF(s._skirmishOverrides, "OVERRIDE_KEY_BlastDamage", "blast", ref b, r.Damage);
            s._blastDamage = b;
            if (x != null) log.Add(x);
            c.Register();
            return c;
        }

        /// <summary>A unit twin after its ids are the pack's: links the rules take away and links they add.</summary>
        internal static void Link(Pack p, string donorUnit, UnitData u)
        {
            var list = u.UnitySystemData?._list;
            if (list == null || p.Abilities.Count == 0) return;
            bool Hit(List<string> prefixes) => prefixes.Any(x => donorUnit.StartsWith(x, StringComparison.Ordinal) || u._identifier.StartsWith(x, StringComparison.Ordinal));
            foreach (var r in p.Abilities)
            {
                if (r.Take.Count > 0 && Hit(r.Take))
                    for (int i = list.Count - 1; i >= 0; i--)
                    {
                        var id = list[i]?.TryCast<AbilityLinkData>()?.Ability?._identifier;
                        if (id == null || (id != r.Id && !(p.ToTwin.TryGetValue(r.Id, out var twin) && id == twin))) continue;
                        list.RemoveAt(i);
                        Plugin.Note($"abilities {p.Id}: {u._identifier} goes without {id}");
                    }

                // orders with a button of their own (the retreat) hang in the command grid; its place stays, empty
                if (r.Take.Count > 0 && Hit(r.Take))
                    foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
                    {
                        var grid = ui.GridElementsNew?._list;
                        for (int i = 0; grid != null && i < grid.Count; i++)
                        {
                            var orders = grid[i]?.Orders?._list;
                            for (int k = (orders?.Count ?? 0) - 1; k >= 0; k--)
                            {
                                if (orders[k]?.TryCast<Assets.Code.Data.EntityOrders.ExecuteAbilityOrder>()?.Ability?._identifier != r.Id) continue;
                                orders.RemoveAt(k);
                                Plugin.Note($"abilities {p.Id}: {u._identifier} goes without the button {r.Id}");
                            }
                        }
                    }

                if (r.Give.Count == 0 || !Hit(r.Give)) continue;
                // an extra unit shares its donor's id with the unit the ability is meant for: "take" with its own id keeps it off him
                if (r.Take.Exists(x => u._identifier.StartsWith(x, StringComparison.Ordinal))) continue;
                var ability = r.Made;
                if (ability == null)
                {
                    Plugin.Note($"abilities {p.Id}: {u._identifier} does not get {r.Id}: it was not made");
                    continue;
                }

                var slots = Units.Find<UpgradeSlotsData>(u.UnitySystemData).FirstOrDefault()?.UpgradeSlots?._list;
                if (r.By != null)
                {
                    Plugin.Note($"abilities {p.Id}: {u._identifier} {ByUpgrade(p, r, u, slots)}");
                    continue;
                }

                var slot = slots == null || r.Carrier == null ? null : NewSlot(r.Carrier);
                if (slot != null) slots.Add(slot);
                else
                {
                    var link = NewLink(ability);
                    if (link == null) continue;
                    list.Add(link);
                }

                p.AbilityGiven++;
                Plugin.Note($"abilities {p.Id}: {u._identifier} gets {ability._identifier} {(slot != null ? $"in slot {slots.Count}" : "as a link: no button")}");
            }
        }

        /// <summary>
        /// "by": wherever the unit's slots name the donor's upgrade they name the rule's copy of it. A squad that is made with the
        /// upgrade already in its slot has the ability as a link beside it (the slot's own actions are switched off there).
        /// </summary>
        static string ByUpgrade(Pack p, AbilityRule r, UnitData u, Il2CppSystem.Collections.Generic.List<UpgradeSlotData> slots)
        {
            if (r.Carrier == null) return $"does not get {r.Id}: no copy of {r.By}";
            p.ToTwin.TryGetValue(r.By, out var twin);
            bool Is(UpgradeData g) => g != null && (g._identifier == r.By || g._identifier == twin);
            int offered = 0, filled = 0;
            for (int i = 0; slots != null && i < slots.Count; i++)
            {
                var s = slots[i];
                if (s == null) continue;
                for (int k = 0; s.AvailableUpgradeOptions != null && k < s.AvailableUpgradeOptions.Count; k++)
                    if (Is(s.AvailableUpgradeOptions[k]?.Upgrade))
                    {
                        s.AvailableUpgradeOptions[k].Upgrade = r.Carrier;
                        offered++;
                    }

                if (!Is(s.PreInstalledUpgradeData)) continue;
                s.PreInstalledUpgradeData = r.Carrier;
                filled++;
                if (!s.IgnoreUpgradeActions) continue;
                var link = NewLink(r.Made);
                if (link != null) u.UnitySystemData._list.Add(link);
            }

            if (offered + filled == 0) return $"does not get {r.Id}: none of its slots has {r.By}";
            p.AbilityGiven++;
            return $"gets {r.Id} by {r.CarrierId} in the place of {r.By} ({offered} offered, {filled} filled)";
        }

        /// <summary>The copy of a "by" upgrade: its ability is the rule's. Before the ids in it are the pack's.</summary>
        internal static void SetBy(AbilityRule r, UpgradeData g)
        {
            int n = 0;
            foreach (var x in g.UpgradeEffects._list)
            {
                var assign = x?.TryCast<AssignAbilityActionConfigData>();
                if (assign == null) continue;
                assign.Ability = r.Made;
                n++;
            }

            if (n != 1 || r.Made == null) throw new Exception($"{r.By} assigns {n} abilities, {r.Id} is {(r.Made == null ? "not made" : "made")}");
            r.Carrier = g;
        }

        const string SlotUnit = "unit_ork_gorkanaut_megashoota_default", SlotUpgrade = "upg_ork_gorkanaut_charge";

        /// <summary>The icon of a stock ability that has none itself: that of the stock upgrade which assigns it.</summary>
        static string IconOf(AbstractAbilityData ability)
        {
            foreach (var kv in UpgradeData.DataByName)
            {
                var l = kv.Value?.UpgradeEffects?._list;
                if (l == null || string.IsNullOrEmpty(kv.Value.Icon) || Packs.ToDonor.ContainsKey(kv.Key)) continue;
                foreach (var x in l)
                    if (x?.TryCast<AssignAbilityActionConfigData>()?.Ability is AbstractAbilityData a && a.Pointer == ability.Pointer)
                        return kv.Value.Icon;
            }

            return null;
        }

        /// <summary>The upgrade that assigns an own ability: a copy of the Gorkanaut's charge upgrade.</summary>
        internal static void MakeCarrier(Pack p, AbilityRule r)
        {
            if (!UpgradeData.TryGetData(SlotUpgrade, out var like) || like == null) throw new Exception("no upgrade " + SlotUpgrade);
            var g = (UpgradeData)Graph.Runtime(U.Instantiate(like));
            if (g.SimulationData.Pointer == like.SimulationData.Pointer) throw new Exception("shallow upgrade copy");
            g.name = g._identifier = r.CarrierId;
            g.SimulationData.Faction = p.Donor;
            g.SimulationData.SlotTag = r.Id;
            g.Icon = r.Made.Icon;
            int n = 0;
            foreach (var x in g.UpgradeEffects._list)
            {
                var assign = x?.TryCast<AssignAbilityActionConfigData>();
                if (assign == null) continue;
                assign.Ability = r.Made;
                n++;
            }

            if (n != 1) throw new Exception($"{SlotUpgrade} assigns {n} abilities");
            if (!p.Names.ContainsKey(r.CarrierId + "_name") && p.Names.TryGetValue("tooltip_" + r.Id + "_title", out var title)) p.Names[r.CarrierId + "_name"] = title;
            if (!p.Names.ContainsKey(r.CarrierId + "_description") && p.Names.TryGetValue("tooltip_" + r.Id + "_content", out var words)) p.Names[r.CarrierId + "_description"] = words;
            r.Carrier = g;
        }

        internal static UpgradeSlotData NewSlot(UpgradeData carrier)
        {
            if (!UnitData.TryGetData(SlotUnit, out var u) || u == null) return null;
            foreach (var s in Units.Find<UpgradeSlotsData>(U.Instantiate(u).UnitySystemData))
                foreach (var slot in s.UpgradeSlots._list)
                {
                    if (slot?.PreInstalledUpgradeData?._identifier != SlotUpgrade) continue;
                    slot.SlotTag = carrier.SimulationData.SlotTag;
                    slot.PreInstalledUpgradeData = carrier;
                    return slot;
                }

            Plugin.Note($"abilities: {SlotUnit} has no slot with {SlotUpgrade} to copy");
            return null;
        }

        /// <summary>
        /// A link entry of its own: taken out of a copy of a stock unit that has one, so it comes with the simulation half and
        /// the fields the game's loader fills.
        /// </summary>
        internal static IAbstractSystemData NewLink(AbstractAbilityData ability)
        {
            foreach (var kv in UnitData.DataByName)
            {
                if (kv.Value?.UnitySystemData == null || Packs.ToDonor.ContainsKey(kv.Key) || !Units.Find<AbilityLinkData>(kv.Value.UnitySystemData).Any()) continue;
                var spare = U.Instantiate(kv.Value);
                foreach (var x in spare.UnitySystemData._list)
                {
                    var link = x?.TryCast<AbilityLinkData>();
                    if (link == null) continue;
                    link.Ability = ability;
                    link.Id = Guid.NewGuid().ToString();
                    return x;
                }
            }

            Plugin.Note("abilities: no stock unit with an ability link to copy");
            return null;
        }

        // ---- [Test] AbilityLog ----

        /// <summary>[Test] AbilityLog: who used what, first use with its tick and a table every 60 s of play.</summary>
        internal static bool Log;

        static readonly ConcurrentQueue<string> Lines = new ConcurrentQueue<string>();
        static readonly ConcurrentDictionary<(int slot, string unit, string ability), int> Uses = new ConcurrentDictionary<(int, string, string), int>();
        static float _next = 60f, _t;

        internal static void Install(Harmony h)
        {
            if (!Log) return;
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Public.Abilities.AutoAbilitySystem), "HandleAbilityStartedMessage"), postfix: new HarmonyMethod(typeof(Abilities), nameof(Started)));
            Plugin.Note("hooked AutoAbilitySystem.HandleAbilityStartedMessage (ability log)");
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(Abilities), nameof(Upgraded)));
        }

        /// <summary>[Test] RichSlot.</summary>
        internal static int RichSlot;

        static readonly HashSet<(int unit, int place, string upgrade)> Had = new HashSet<(int, int, string)>();
        static int _errors;

        static readonly Dictionary<int, float> Taken = new Dictionary<int, float>();
        static int _takenLines;

        /// <summary>On the simulation thread, once a second of play: every unit whose share of incoming damage has changed (buffs only, no armour).</summary>
        static void DamageTaken()
        {
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            for (int slot = 1; slot <= 6 && _takenLines < 400; slot++)
                foreach (int e in SimRead.Units(slot))
                {
                    if (!cs.TryGetDamageModelId(e, out var id) || !cs.TryGetDamageModel(id, out var dm) || dm == null) continue;
                    float now = 1f;
                    dm.ApplyIncomingDamageMultiplier(ref now);
                    if (!Taken.TryGetValue(e, out float was)) was = 1f;
                    Taken[e] = now;
                    if (Math.Abs(now - was) < 0.005f) continue;
                    _takenLines++;
                    Lines.Enqueue(FormattableString.Invariant($"damage taken: slot {slot} {SimRead.Name(e)} x{now:0.00} (was x{was:0.00})"));
                }
        }

        /// <summary>On the simulation thread, every 5 s of play: what sits in the upgrade slots of all units and was not there before.</summary>
        public static void Upgraded(int __0)
        {
            if (_errors > 5) return;
            try
            {
                if (__0 % 16 == 8) DamageTaken();
                if (__0 % 80 != 40) return;
                if (RichSlot > 0 && __0 % 480 == 40) SelectShots.Pay((KingArt.BattleLib.Factions.BattleSlotId)RichSlot);
                var us = KingArt.BattleLib.Battle.UpgradeSystem;
                for (int slot = 1; slot <= 6; slot++)
                    foreach (int e in SimRead.Units(slot))
                    {
                        var places = us.GetUpgradeSlots(e);
                        for (int i = 0; places != null && i < places.Length; i++)
                        {
                            if (!us.HasUpgradeSlotted(e, places[i].Id, out var got)) continue;
                            var id = us.GetUpgradeOption((KingArt.BattleLib.Factions.BattleSlotId)slot, got)?.Identifier;
                            if (id != null && Had.Add((e, places[i].Id, id))) Lines.Enqueue($"upgrade log: slot {slot} {SimRead.Name(e)} has {id}");
                        }
                    }
            }
            catch (Exception x)
            {
                if (_errors++ == 0) Lines.Enqueue("upgrade log: " + x);
            }
        }

        /// <summary>How often the game has started this ability in this battle (with AbilityLog).</summary>
        internal static int Count(int slot, string unit, string ability) => Uses.TryGetValue((slot, unit, ability), out int n) ? n : 0;

        internal static void Reset()
        {
            Uses.Clear();
            Had.Clear();
            Taken.Clear();
            _takenLines = 0;
            _t = 0f;
            _next = 60f;
        }

        /// <summary>On the simulation thread.</summary>
        public static void Started(KingArt.BattleLib.Messages.Public.AbilityStartedMessage __0)
        {
            try
            {
                int e = __0.EntityId;
                var key = (SimRead.Slot(e), SimRead.Id(e), __0.AbilityIdentifier);
                if (Uses.AddOrUpdate(key, 1, (_, n) => n + 1) == 1)
                    Lines.Enqueue($"ability log: slot {key.Item1} {key.Item2} #{e} uses {key.Item3} on #{__0.TargetEntityId} ({__0.AbilityExecutionType})");
            }
            catch (Exception x)
            {
                Lines.Enqueue("ability log: " + x.Message);
            }
        }

        internal static void Tick(float dt)
        {
            if (!Log) return;
            while (Lines.TryDequeue(out var l)) Plugin.Note(l);
            _t += dt;
            if (_t < _next) return;
            _next += 60f;
            foreach (var kv in Uses.ToArray().OrderBy(x => x.Key.slot).ThenBy(x => x.Key.unit, StringComparer.Ordinal).ThenBy(x => x.Key.ability, StringComparer.Ordinal))
                Plugin.Note($"ability uses: slot {kv.Key.slot}\t{kv.Key.unit}\t{kv.Key.ability}\t{kv.Value}");
        }
    }
}
