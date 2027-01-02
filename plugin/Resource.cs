using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.Json;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Messages.Public;
using KingArt.BattleLib.Public.Resources.FactionResourceBrokers;
using KingArt.BattleLib.Resources;
using KingArt.BattleLib.Statistic;

namespace DoW4Factions
{
    /// <summary>
    /// pack.json "resource": a pack's own name and income rule for its donor's faction resource (docs/resources.md).
    /// Every number is an amount of the donor's resource: Waaagh points on an Ork donor (the meter runs 0-70),
    /// command points on SpaceMarine and AdeptusMechanicus donors.
    /// </summary>
    internal sealed class ResourceRule
    {
        /// <summary>Entity kinds of "kill" and "loss", in this order.</summary>
        internal static readonly string[] Kinds = { "model", "vehicle", "structure", "manable", "hero" };

        public string Name, Blurb;
        /// <summary>true (default): the donor broker's own income stays and the rule is added; false: it is switched off for the pack's slots.</summary>
        public bool DonorIncome = true;
        public readonly float[] Kill = new float[5], Loss = new float[5];
        public float PerMinute, DamagePer1000, Capture;
        /// <summary>"time.perStructure": twin stem (the building's id after bdg_&lt;pack&gt;_, matched from its start, longest first) -> points per minute per living building.</summary>
        public string[] Stems = { };
        public float[] StemRates = { };
        public readonly List<string> Problems = new List<string>();

        public bool Kills => Any(Kill);
        public bool Losses => Any(Loss);
        public bool Tracks => Stems.Length > 0 || Capture > 0f;
        public bool HasIncome => Kills || Losses || Tracks || PerMinute > 0f || DamagePer1000 > 0f;

        static bool Any(float[] a)
        {
            foreach (var v in a)
                if (v > 0f) return true;
            return false;
        }

        float Num(JsonElement e, string where)
        {
            if (e.ValueKind == JsonValueKind.Number && e.TryGetSingle(out var v) && v >= 0f && !float.IsInfinity(v)) return v;
            Problems.Add($"{where} must be a number >= 0 (read as 0)");
            return 0f;
        }

        void ByKind(JsonElement j, string name, float[] into)
        {
            if (!j.TryGetProperty(name, out var o)) return;
            if (o.ValueKind != JsonValueKind.Object)
            {
                Problems.Add($"income.{name} must be an object");
                return;
            }

            foreach (var e in o.EnumerateObject())
            {
                int i = Array.IndexOf(Kinds, e.Name);
                if (i < 0) Problems.Add($"income.{name}.{e.Name}: unknown kind (model, vehicle, structure, manable, hero)");
                else into[i] = Num(e.Value, $"income.{name}.{e.Name}");
            }
        }

        public static ResourceRule Read(JsonElement j)
        {
            var r = new ResourceRule();
            if (j.ValueKind != JsonValueKind.Object)
            {
                r.Problems.Add("\"resource\" must be an object");
                return r;
            }

            foreach (var e in j.EnumerateObject())
            {
                switch (e.Name)
                {
                    case "name":
                        r.Name = e.Value.ValueKind == JsonValueKind.String ? e.Value.GetString()?.Trim() : null;
                        if (string.IsNullOrEmpty(r.Name))
                        {
                            r.Name = null;
                            r.Problems.Add("name must be a text");
                        }

                        break;
                    case "blurb":
                        r.Blurb = e.Value.ValueKind == JsonValueKind.String ? e.Value.GetString() : null;
                        break;
                    case "donorIncome":
                        if (e.Value.ValueKind == JsonValueKind.True || e.Value.ValueKind == JsonValueKind.False) r.DonorIncome = e.Value.GetBoolean();
                        else r.Problems.Add("donorIncome must be true or false (read as true)");
                        break;
                    case "income":
                        if (e.Value.ValueKind != JsonValueKind.Object)
                        {
                            r.Problems.Add("income must be an object");
                            break;
                        }

                        foreach (var x in e.Value.EnumerateObject())
                        {
                            switch (x.Name)
                            {
                                case "kill":
                                case "loss":
                                    break;
                                case "time":
                                    r.ReadTime(x.Value);
                                    break;
                                case "damage":
                                    if (x.Value.ValueKind != JsonValueKind.Object) r.Problems.Add("income.damage must be an object");
                                    else
                                        foreach (var d in x.Value.EnumerateObject())
                                            if (d.Name == "per1000") r.DamagePer1000 = r.Num(d.Value, "income.damage.per1000");
                                            else if (!d.Name.StartsWith("_", StringComparison.Ordinal)) r.Problems.Add($"income.damage.{d.Name}: unknown key");
                                    break;
                                case "capture":
                                    r.Capture = r.Num(x.Value, "income.capture");
                                    break;
                                default:
                                    if (!x.Name.StartsWith("_", StringComparison.Ordinal)) r.Problems.Add($"income.{x.Name}: unknown key");
                                    break;
                            }
                        }

                        r.ByKind(e.Value, "kill", r.Kill);
                        r.ByKind(e.Value, "loss", r.Loss);
                        break;
                    default:
                        if (!e.Name.StartsWith("_", StringComparison.Ordinal)) r.Problems.Add($"{e.Name}: unknown key");
                        break;
                }
            }

            return r;
        }

        void ReadTime(JsonElement t)
        {
            if (t.ValueKind != JsonValueKind.Object)
            {
                Problems.Add("income.time must be an object");
                return;
            }

            foreach (var e in t.EnumerateObject())
            {
                if (e.Name == "perMinute") PerMinute = Num(e.Value, "income.time.perMinute");
                else if (e.Name == "perStructure")
                {
                    if (e.Value.ValueKind != JsonValueKind.Object)
                    {
                        Problems.Add("income.time.perStructure must be an object");
                        continue;
                    }

                    var l = new List<(string stem, float rate)>();
                    foreach (var s in e.Value.EnumerateObject())
                    {
                        var stem = s.Name.Trim().ToLowerInvariant();
                        if (stem.Length == 0 || stem.StartsWith("_", StringComparison.Ordinal) || stem.StartsWith("<", StringComparison.Ordinal)) continue;
                        float v = Num(s.Value, $"income.time.perStructure.{s.Name}");
                        if (v > 0f) l.Add((stem, v));
                    }

                    l.Sort((a, b) => b.stem.Length.CompareTo(a.stem.Length));
                    Stems = new string[l.Count];
                    StemRates = new float[l.Count];
                    for (int i = 0; i < l.Count; i++)
                    {
                        Stems[i] = l[i].stem;
                        StemRates[i] = l[i].rate;
                    }
                }
                else if (!e.Name.StartsWith("_", StringComparison.Ordinal)) Problems.Add($"income.time.{e.Name}: unknown key");
            }
        }

        /// <summary>The stem of a structure id: "bdg_dke_listeningpost_s2" -> "listeningpost_s2" (a Last Stand "tls_" in front is ignored).</summary>
        internal static string StemOf(string id)
        {
            if (id == null) return null;
            int at = id.StartsWith("tls_", StringComparison.Ordinal) ? 4 : 0;
            if (string.CompareOrdinal(id, at, "bdg_", 0, 4) != 0) return null;
            int u = id.IndexOf('_', at + 4);
            return u < 0 || u + 1 >= id.Length ? null : id.Substring(u + 1);
        }

        /// <summary>Which "perStructure" key a structure id counts for (-1: none).</summary>
        public int StemIndex(string id)
        {
            if (Stems.Length == 0) return -1;
            var stem = StemOf(id);
            if (stem == null) return -1;
            for (int i = 0; i < Stems.Length; i++)
                if (stem.StartsWith(Stems[i], StringComparison.OrdinalIgnoreCase)) return i;
            return -1;
        }

        public string Describe()
        {
            var inv = CultureInfo.InvariantCulture;
            var parts = new List<string>();
            for (int i = 0; i < 5; i++)
                if (Kill[i] > 0f) parts.Add($"kill {Kinds[i]} {Kill[i].ToString("0.###", inv)}");
            for (int i = 0; i < 5; i++)
                if (Loss[i] > 0f) parts.Add($"loss {Kinds[i]} {Loss[i].ToString("0.###", inv)}");
            if (PerMinute > 0f) parts.Add($"{PerMinute.ToString("0.###", inv)} a minute");
            for (int i = 0; i < Stems.Length; i++) parts.Add($"{StemRates[i].ToString("0.###", inv)} a minute per {Stems[i]}");
            if (DamagePer1000 > 0f) parts.Add($"{DamagePer1000.ToString("0.###", inv)} per 1000 damage");
            if (Capture > 0f) parts.Add($"{Capture.ToString("0.###", inv)} per point captured");
            return parts.Count == 0 ? "no income of its own" : string.Join(", ", parts);
        }
    }

    /// <summary>
    /// A resource of its own for every pack: the donor's faction resource (Waaagh for Ork donors, command points for
    /// SpaceMarine and AdeptusMechanicus donors) under the pack's name, earned by the pack's rule. The Tyranid
    /// plugin's Biomass, generalised: for a pack slot with "donorIncome": false every income handler of the donor's
    /// resource broker is skipped (prefix returns false for that slot only; stock slots run the game's code), and the
    /// pack's rule grants in the broker's own plan step through ResourceSystem.GrantResource. Kills and losses come
    /// from EntityRemovedMessage (StatisticSystem's handler), damage from the broker's own damage total (its
    /// FinalizeTick is left running: it only adds up), time from the simulation's ticks (one Plan call per tick, 16 a
    /// second), buildings and captured points from EntitySpawnedMessage / BattleSlotChangedMessage.
    /// All hooks run on the simulation thread; the census line is written from the main thread and only reads numbers.
    /// </summary>
    internal static class Resource
    {
        /// <summary>[Test] Resources: false = no pack gets a rule or a name of its own (comparison runs).</summary>
        internal static bool On = true;
        const int MaxSlots = 64;
        /// <summary>Simulation ticks a second (Battle.ComputeTick's budget is 62.5 ms; an own broker was called 16 times a second).</summary>
        internal const int TicksPerSecond = 16;

        sealed class State
        {
            public Pack P;
            public ResourceRule R;
            public int Slot;
            public ResourceType Type;
            // simulation thread
            public float PendKill, PendLoss, PendTime, PendDamage, PendCapture;
            public float DamageSeen = -1f, Mod = float.NaN;
            public int Ticks;
            public int[] Stems;
            // totals
            public float Kill, Loss, Time, Damage, Capture, DonorDamage;
            public int Kills, Losses, Captures, Skipped, Grants;
            public float Meter = float.NaN, Limit;
            // what the last census line had
            public float LKill, LLoss, LTime, LDamage, LCapture;
            public int LKills, LLosses, LCaptures, LSkipped;
        }

        /// <summary>A slot without a rule (stock faction, or a pack without a "resource" block): only watched, with Census.</summary>
        sealed class Watch
        {
            public string Who;
            public ResourceType Type;
            public int Ticks;
            public float Meter = float.NaN, Limit, Damage, LDamage, First = float.NaN;
        }

        static State[] _states = new State[MaxSlots];
        static Watch[] _watch = new Watch[MaxSlots];
        static Dictionary<int, (int slot, string id)> _structures = new Dictionary<int, (int, string)>();
        static bool _any, _track, _kills;
        /// <summary>A loaded battle: the buildings that stand already are counted at the first tick, no message comes for them.</summary>
        static volatile bool _recount;
        static int _faults, _notes, _points;
        static float[] _levels;

        static State Get(int slot) => slot > 0 && slot < MaxSlots ? _states[slot] : null;

        static void Fault(string where, Exception e)
        {
            if (_faults++ < 8) Plugin.Note($"resource: {where} failed: {e.GetType().Name}: {e.Message}");
        }

        static ResourceType TypeOf(Faction donor) => donor == Faction.Ork ? ResourceType.Waaagh : ResourceType.CommandPoints;

        static bool Supported(Faction donor) => donor == Faction.Ork || donor == Faction.SpaceMarine || donor == Faction.AdeptusMechanicus;

        /// <summary>pack.json "resource" (called while the pack loads, after names.json).</summary>
        public static void Load(Pack p, JsonElement root)
        {
            if (!root.TryGetProperty("resource", out var j)) return;
            var r = ResourceRule.Read(j);
            foreach (var x in r.Problems) Plugin.Note($"{p.Id}: pack.json resource: {x}");
            if (!Supported(p.Donor))
            {
                Plugin.Note($"{p.Id}: pack.json resource: a {p.Donor} donor has no faction resource this plugin can rule (Ork, SpaceMarine, AdeptusMechanicus); block ignored");
                return;
            }

            if (!On)
            {
                Plugin.Note($"{p.Id}: resource \"{r.Name}\" not used (Resources = false)");
                return;
            }

            p.Resource = r;
            if (r.Name != null)
            {
                // the donor's word for its resource in borrowed texts; a pack's own "words" win (same word) or go first (longer)
                var pairs = p.Donor == Faction.Ork
                    ? new[] { ("WAAAGH!", r.Name.ToUpperInvariant()), ("Waaagh!", r.Name), ("WAAAGH", r.Name.ToUpperInvariant()), ("Waaagh", r.Name) }
                    : new[] { ("Command Points", r.Name), ("Command Point", r.Name), ("COMMAND POINTS", r.Name.ToUpperInvariant()), ("command points", r.Name) };
                foreach (var (from, to) in pairs)
                    if (!p.Words.Exists(w => w.from == from)) p.Words.Add((from, to));
                p.Words.Sort((a, b) => b.from.Length.CompareTo(a.from.Length));
            }

            Plugin.Note($"{p.Id}: resource \"{r.Name ?? "(donor's name)"}\" in the {p.Donor} {TypeOf(p.Donor)} slot: {r.Describe()}; donor income {(r.DonorIncome ? "kept" : "off")}");
        }

        public static void Install(Harmony h)
        {
            bool rules = false, track = false, kills = false;
            var plan = new HashSet<Faction>();
            var skip = new HashSet<Faction>();
            var slotChange = new HashSet<Faction>();
            foreach (var p in Packs.All)
            {
                var r = p.Resource;
                if (r == null) continue;
                rules = true;
                plan.Add(p.Donor);
                if (!r.DonorIncome) skip.Add(p.Donor);
                if (r.Tracks) track = true;
                if (r.Kills || r.Losses) kills = true;
                if (r.Tracks || !r.DonorIncome) slotChange.Add(p.Donor);
            }

            // census: every Ork / SpaceMarine / AdeptusMechanicus slot's meter once a minute, rule or not
            if (Plugin.CensusOn)
                foreach (var f in new[] { Faction.Ork, Faction.SpaceMarine, Faction.AdeptusMechanicus }) plan.Add(f);
            if (plan.Count == 0)
            {
                Plugin.Note(On ? "resource: no pack has a \"resource\" block: nothing hooked" : "resource: Resources = false and no Census: nothing hooked");
                return;
            }

            foreach (var f in plan) Pre(h, BrokerType(f), "Plan", Word(f) + "Plan");
            // Income handlers. The SpaceMarine, AdeptusMechanicus and Necron brokers share ONE native function for each
            // handler (the linker folded their identical code; only Plan differs per class), so a hook on the
            // SpaceMarine method is the hook for all three: it is installed once, on that class, and decides by slot.
            bool cp = skip.Contains(Faction.SpaceMarine) || skip.Contains(Faction.AdeptusMechanicus);
            if (skip.Contains(Faction.Ork))
                foreach (var m in OrkHandlers) Pre(h, typeof(OrkResourceBroker), m, nameof(OrkSkip));
            if (cp)
                foreach (var m in SharedHandlers) Pre(h, typeof(SpaceMarineResourceBroker), m, nameof(SpmSkip));
            if (skip.Contains(Faction.AdeptusMechanicus)) Pre(h, typeof(AdeptusMechanicusResourceBroker), "OnEntityConverted", nameof(AdmSkip));
            if (slotChange.Contains(Faction.Ork)) Pre(h, typeof(OrkResourceBroker), "OnBattleSlotChanged", nameof(OrkSlotChanged));
            if (slotChange.Contains(Faction.SpaceMarine) || slotChange.Contains(Faction.AdeptusMechanicus))
                Pre(h, typeof(SpaceMarineResourceBroker), "OnBattleSlotChanged", nameof(SpmSlotChanged));
            if (kills || track) Post(h, typeof(StatisticSystem), "OnEntityRemoved", nameof(Removed));
            if (track) Post(h, typeof(StatisticSystem), "OnEntitySpawned", nameof(Spawned));
            Plugin.Note($"resource: {(rules ? "rules for " + string.Join(", ", Packs.All.FindAll(p => p.Resource != null).ConvertAll(p => p.Id)) : "no rules, watching only (Census)")}; " +
                        $"donor income switched off per slot on [{string.Join(", ", skip)}]; buildings and captures followed: {track}");
        }

        static Type BrokerType(Faction f) =>
            f == Faction.Ork ? typeof(OrkResourceBroker) : f == Faction.SpaceMarine ? typeof(SpaceMarineResourceBroker) : typeof(AdeptusMechanicusResourceBroker);

        static string Word(Faction f) => f == Faction.Ork ? "Ork" : f == Faction.SpaceMarine ? "Spm" : "Adm";

        /// <summary>Every method of a donor broker that grants its resource, Plan and OnBattleSlotChanged apart (docs/resources.md).</summary>
        internal static readonly string[] OrkHandlers = { "OnEntitySpawned", "OnVeterancyLevelGained" };
        /// <summary>The same for the command point brokers; one native function each for SpaceMarine, AdeptusMechanicus and Necron.</summary>
        internal static readonly string[] SharedHandlers =
            { "OnEntitySpawned", "OnVeterancyLevelGained", "OnResourceTickExecuted", "OnStructureConstructionFinished", "OnStructureRemoved", "OnUnitRemoved", "OnUpgradeFinished" };

        static void Pre(Harmony h, Type t, string method, string prefix)
        {
            try
            {
                h.Patch(AccessTools.Method(t, method), prefix: new HarmonyMethod(typeof(Resource), prefix));
                Plugin.Note($"hooked {t.Name}.{method} (resource)");
            }
            catch (Exception e)
            {
                Plugin.Note($"resource: could not hook {t.Name}.{method}: {e.Message}");
            }
        }

        static void Post(Harmony h, Type t, string method, string postfix)
        {
            try
            {
                h.Patch(AccessTools.Method(t, method), postfix: new HarmonyMethod(typeof(Resource), postfix));
                Plugin.Note($"hooked {t.Name}.{method} (resource)");
            }
            catch (Exception e)
            {
                Plugin.Note($"resource: could not hook {t.Name}.{method}: {e.Message}");
            }
        }

        /// <summary>Game.SetupBattle, before the slots are read: forget the last battle.</summary>
        public static void Reset()
        {
            _states = new State[MaxSlots];
            _watch = new Watch[MaxSlots];
            _structures = new Dictionary<int, (int, string)>();
            _any = _track = _kills = _recount = false;
            _faults = _notes = _points = 0;
        }

        /// <summary>Game.SetupBattle, after the pack slots are known: a state per pack slot that has a rule.</summary>
        public static void Begin(bool loaded)
        {
            if (!On) return;
            try
            {
                var states = new State[MaxSlots];
                bool any = false, track = false, kills = false;
                foreach (var p in Packs.All)
                {
                    var r = p.Resource;
                    if (r == null) continue;
                    foreach (var slot in p.Slots)
                    {
                        if (slot <= 0 || slot >= MaxSlots) continue;
                        states[slot] = new State { P = p, R = r, Slot = slot, Type = TypeOf(p.Donor), Stems = new int[r.Stems.Length] };
                        any = true;
                        track |= r.Tracks;
                        kills |= r.Kills || r.Losses;
                        Plugin.Note($"resource {p.Id} slot {slot}: {r.Name ?? TypeOf(p.Donor).ToString()} ({TypeOf(p.Donor)} slot of the {p.Donor} broker): {r.Describe()}; donor income {(r.DonorIncome ? "kept" : "off")}");
                    }
                }

                _states = states;
                _track = track;
                _recount = loaded && track;
                _kills = kills;
                _any = any;
            }
            catch (Exception e)
            {
                Fault("begin", e);
            }
        }

        // ---------------------------------------------------------------- the donor brokers' plan step

        public static bool OrkPlan(OrkResourceBroker __instance)
        {
            State s = null;
            try
            {
                int slot = (int)__instance.BattleSlotId;
                s = Get(slot);
                if (s == null)
                {
                    if (Plugin.CensusOn && Due(slot)) Look(slot, "Ork", ResourceType.Waaagh, __instance, __instance._totalWaaaghDamage);
                    return true;
                }

                if (float.IsNaN(s.Mod))
                {
                    // the scenario's Waaagh income setting, as the Ork broker applies it to its own rewards: 1 + AllWaaaghIncomeValue
                    s.Mod = 1f;
                    try
                    {
                        float m = __instance.GetWaaaghIncomeModifier();
                        if (m >= 0f && m < 100f) s.Mod = m;
                    }
                    catch (Exception e)
                    {
                        Fault("Waaagh income modifier", e);
                    }
                }

                Tick(s, __instance, __instance._totalWaaaghDamage);
            }
            catch (Exception e)
            {
                Fault("plan", e);
            }

            return s == null || s.R.DonorIncome || Skipped(s);
        }

        public static bool SpmPlan(SpaceMarineResourceBroker __instance)
        {
            State s = null;
            try
            {
                int slot = (int)__instance.BattleSlotId;
                s = Get(slot);
                if (s == null)
                {
                    if (Plugin.CensusOn && Due(slot)) Look(slot, "SpaceMarine", ResourceType.CommandPoints, __instance, __instance._totalCommandPointDamage);
                    return true;
                }

                // command points: ResourceSystem.GrantResource multiplies every grant by the slot's CommandPointsGrantMultiplier itself
                s.Mod = 1f;
                Tick(s, __instance, __instance._totalCommandPointDamage);
            }
            catch (Exception e)
            {
                Fault("plan", e);
            }

            return s == null || s.R.DonorIncome || Skipped(s);
        }

        public static bool AdmPlan(AdeptusMechanicusResourceBroker __instance)
        {
            State s = null;
            try
            {
                int slot = (int)__instance.BattleSlotId;
                s = Get(slot);
                if (s == null)
                {
                    if (Plugin.CensusOn && Due(slot)) Look(slot, "AdeptusMechanicus", ResourceType.CommandPoints, __instance, __instance._totalCommandPointDamage);
                    return true;
                }

                s.Mod = 1f;
                Tick(s, __instance, __instance._totalCommandPointDamage);
            }
            catch (Exception e)
            {
                Fault("plan", e);
            }

            return s == null || s.R.DonorIncome || Skipped(s);
        }

        static bool Skipped(State s)
        {
            s.Skipped++;
            return false;
        }

        /// <summary>One simulation tick of a pack slot: damage every tick, everything else once a second.</summary>
        static void Tick(State s, AbstractFactionResourceBroker b, float donorDamage)
        {
            if (_recount) Recount();
            var r = s.R;
            s.Ticks++;
            // damage as the donor's broker counts it (its FinalizeTick adds this tick's damage of the slot's entities to its total)
            if (s.DamageSeen >= 0f && donorDamage > s.DamageSeen)
            {
                float d = donorDamage - s.DamageSeen;
                s.DonorDamage += d;
                if (r.DamagePer1000 > 0f) s.PendDamage += d * r.DamagePer1000 / 1000f;
            }

            s.DamageSeen = donorDamage;
            if (s.Ticks % TicksPerSecond != 0) return;

            float perMinute = r.PerMinute;
            for (int i = 0; i < s.Stems.Length; i++)
                if (s.Stems[i] > 0) perMinute += s.Stems[i] * r.StemRates[i];
            s.PendTime += perMinute / 60f;

            var slot = b.BattleSlotId;
            Grant(s, slot, ref s.PendKill, ref s.Kill, ResourceChangeReason.Kill);
            Grant(s, slot, ref s.PendLoss, ref s.Loss, ResourceChangeReason.DamageThresholdReached);
            Grant(s, slot, ref s.PendCapture, ref s.Capture, ResourceChangeReason.Conquer);
            // the steady sources every fourth second: fewer, larger grants (each one is a resource-changed message)
            if (s.Ticks / TicksPerSecond % 4 == 0)
            {
                Grant(s, slot, ref s.PendTime, ref s.Time, s.Type == ResourceType.Waaagh ? ResourceChangeReason.DamageThresholdReached : ResourceChangeReason.Production);
                Grant(s, slot, ref s.PendDamage, ref s.Damage, ResourceChangeReason.DamageThresholdReached);
            }

            if (Plugin.CensusOn) Meter(slot, s.Type, out s.Meter, out s.Limit);
        }

        /// <summary>Reasons are ones the donor's own broker gives for the same resource (Kill on Waaagh: the Tyranid plugin's, proven in game).</summary>
        static void Grant(State s, KingArt.BattleLib.Factions.BattleSlotId slot, ref float pending, ref float total, ResourceChangeReason why)
        {
            float a = pending * s.Mod;
            pending = 0f;
            if (!(a > 0f)) return;
            try
            {
                Battle.ResourceSystem.GrantResource(slot, s.Type, why, a, false, -1, default);
                total += a;
                s.Grants++;
            }
            catch (Exception e)
            {
                Fault("grant", e);
            }
        }

        static void Meter(KingArt.BattleLib.Factions.BattleSlotId slot, ResourceType type, out float now, out float limit)
        {
            now = float.NaN;
            limit = 0f;
            try
            {
                var rs = Battle.ResourceSystem;
                now = rs.GetResource(slot, type);
                limit = rs.GetResourceLimit(slot, type);
            }
            catch (Exception e)
            {
                Fault("meter", e);
            }
        }

        // ---------------------------------------------------------------- slots without a rule: watched with Census

        static bool Due(int slot)
        {
            if (slot <= 0 || slot >= MaxSlots) return false;
            var w = _watch[slot] ??= new Watch();
            return ++w.Ticks % TicksPerSecond == 0;
        }

        static void Look(int slot, string faction, ResourceType type, AbstractFactionResourceBroker b, float donorDamage)
        {
            var w = _watch[slot];
            w.Who = faction;
            w.Type = type;
            w.Damage = donorDamage;
            Meter(b.BattleSlotId, type, out w.Meter, out w.Limit);
            if (float.IsNaN(w.First)) w.First = w.Meter;
        }

        // ---------------------------------------------------------------- donor income handlers

        static bool Skip(int slot)
        {
            var s = Get(slot);
            if (s == null || s.R.DonorIncome) return true;
            s.Skipped++;
            return false;
        }

        /// <summary>Ork income handlers (reinforced models, veterancy): skipped for a pack slot with "donorIncome": false.</summary>
        public static bool OrkSkip(OrkResourceBroker __instance)
        {
            try
            {
                return Skip((int)__instance.BattleSlotId);
            }
            catch (Exception e)
            {
                Fault("skip", e);
                return true;
            }
        }

        /// <summary>Command point rewards (reinforcing, production, held points, construction, kills, upgrades, veterancy).
        /// Hooked on the SpaceMarine broker's methods, whose native code the AdeptusMechanicus and Necron brokers
        /// share: the instance may be any of the three, so only its slot (a field of the common base class) is read.</summary>
        public static bool SpmSkip(SpaceMarineResourceBroker __instance)
        {
            try
            {
                return Skip((int)__instance.BattleSlotId);
            }
            catch (Exception e)
            {
                Fault("skip", e);
                return true;
            }
        }

        /// <summary>AdeptusMechanicus only: OnEntityConverted (its reward for a converted building).</summary>
        public static bool AdmSkip(AdeptusMechanicusResourceBroker __instance)
        {
            try
            {
                return Skip((int)__instance.BattleSlotId);
            }
            catch (Exception e)
            {
                Fault("skip", e);
                return true;
            }
        }

        /// <summary>
        /// The brokers' OnBattleSlotChanged (their reward for a conquered power node or requisition point). Every
        /// broker gets every message; a pack slot's broker handles the ones that name its slot: the building moves
        /// in the books, a resource point taken from another slot is a capture, and the donor's reward is skipped
        /// when the pack switched donor income off.
        /// </summary>
        static bool SlotChanged(int slot, BattleSlotChangedMessage m)
        {
            var s = Get(slot);
            if (s == null) return true;
            if (m != null && _track)
            {
                int to = (int)m.NewBattleSlotId, from = (int)m.OldBattleSlotId;
                if (from != to && (to == slot || from == slot))
                {
                    var id = Moved(m.EntityId, to);
                    if (to == slot && s.R.Capture > 0f)
                    {
                        if (IsPoint(id))
                        {
                            s.PendCapture += s.R.Capture;
                            s.Captures++;
                            if (Plugin.CensusOn && _notes++ < 12) Plugin.Note($"resource {s.P.Id} slot {slot}: captured {id} from slot {from} (+{s.R.Capture.ToString("0.###", CultureInfo.InvariantCulture)})");
                        }
                        else if (Plugin.CensusOn && _notes++ < 12)
                            Plugin.Note($"resource {s.P.Id} slot {slot}: entity {m.EntityId} came from slot {from}: {(id ?? "not a building the plugin saw spawn")}, no capture");
                    }
                }
            }

            if (s.R.DonorIncome) return true;
            s.Skipped++;
            return false;
        }

        /// <summary>The neutral resource points a slot conquers: bdg_com_requisition_s1, bdg_com_powernode_edge_s1 and their kin.</summary>
        internal static bool IsPoint(string id) =>
            id != null && (id.IndexOf("requisition", StringComparison.OrdinalIgnoreCase) >= 0 || id.IndexOf("powernode", StringComparison.OrdinalIgnoreCase) >= 0);

        public static bool OrkSlotChanged(OrkResourceBroker __instance, BattleSlotChangedMessage __0)
        {
            try
            {
                return SlotChanged((int)__instance.BattleSlotId, __0);
            }
            catch (Exception e)
            {
                Fault("slot change", e);
                return true;
            }
        }

        /// <summary>Hooked once for the SpaceMarine, AdeptusMechanicus and Necron brokers (shared native code, see Install).</summary>
        public static bool SpmSlotChanged(SpaceMarineResourceBroker __instance, BattleSlotChangedMessage __0)
        {
            try
            {
                return SlotChanged((int)__instance.BattleSlotId, __0);
            }
            catch (Exception e)
            {
                Fault("slot change", e);
                return true;
            }
        }

        // ---------------------------------------------------------------- kills, losses, buildings (StatisticSystem's handlers)

        static int Kind(EntityType t)
        {
            switch (t)
            {
                case EntityType.Model: return 0;
                case EntityType.Vehicle: return 1;
                case EntityType.Structure: return 2;
                case EntityType.ManableStructure: return 3;
                case EntityType.DownedHero: return 4;
            }

            return -1;
        }

        /// <summary>StatisticSystem.OnEntityRemoved postfix: a kill for the attacker's slot, a loss for the owner's.</summary>
        public static void Removed(EntityRemovedMessage __0)
        {
            if (!_any) return;
            try
            {
                var m = __0;
                if (m == null) return;
                var type = m.EntityType;
                if (_track && (type == EntityType.Structure || type == EntityType.ManableStructure)) Gone(m.EntityId);
                if (!_kills || m.RemovalType != EntityRemovalType.FatalDamage) return;
                int kind = Kind(type);
                if (kind < 0) return;
                int killer = (int)m.AttackerBattleSlotId, victim = (int)m.BattleSlotId;
                if (killer == victim) return;
                var k = victim > 0 ? Get(killer) : null;
                if (k != null && k.R.Kill[kind] > 0f)
                {
                    k.PendKill += k.R.Kill[kind];
                    k.Kills++;
                }

                var v = Get(victim);
                if (v != null && v.R.Loss[kind] > 0f)
                {
                    v.PendLoss += v.R.Loss[kind];
                    v.Losses++;
                }
            }
            catch (Exception e)
            {
                Fault("removed", e);
            }
        }

        /// <summary>StatisticSystem.OnEntitySpawned postfix: every building, with its slot (a pack's "perStructure" and "capture").</summary>
        public static void Spawned(EntitySpawnedMessage __0)
        {
            if (!_track) return;
            try
            {
                var m = __0;
                if (m == null) return;
                var type = m.EntityType;
                if (type != EntityType.Structure && type != EntityType.ManableStructure) return;
                var id = m.EntityIdentifier;
                if (id == null) return;
                int slot = (int)m.BattleSlotId, entity = m.EntityId;
                if (_structures.ContainsKey(entity)) Gone(entity);
                _structures[entity] = (slot, id);
                if (IsPoint(id)) _points++;
                Count(slot, id, 1);
            }
            catch (Exception e)
            {
                Fault("spawned", e);
            }
        }

        /// <summary>
        /// First tick of a loaded battle: what StatisticSystem.OnEntitySpawned told in the battle that was saved. Without it a pack earned
        /// nothing for its old buildings, and an old resource point it took was no capture.
        /// </summary>
        static void Recount()
        {
            _recount = false;
            try
            {
                for (int slot = 0; slot <= 12; slot++)
                    foreach (int e in SimRead.Structures(slot))
                    {
                        if (_structures.ContainsKey(e)) continue;
                        var id = SimRead.Id(e);
                        _structures[e] = (slot, id);
                        if (IsPoint(id)) _points++;
                        Count(slot, id, 1);
                    }

                _recounted = $"resource: saved game: {_structures.Count} buildings counted again, {_points} resource points among them";
            }
            catch (Exception e)
            {
                Fault("counting the buildings of a saved game", e);
            }
        }

        /// <summary>Written on the simulation thread, logged by the main one.</summary>
        static volatile string _recounted;

        /// <summary>The buildings the pack's rule pays for now, "hq x1, pylon x2".</summary>
        internal static string CountedFor(int slot)
        {
            var s = Get(slot);
            var r = new List<string>();
            for (int i = 0; s != null && i < s.Stems.Length; i++) r.Add($"{s.R.Stems[i]} x{s.Stems[i]}");
            return string.Join(", ", r);
        }

        static void Count(int slot, string id, int by)
        {
            var s = Get(slot);
            if (s == null) return;
            int i = s.R.StemIndex(id);
            if (i >= 0) s.Stems[i] = Math.Max(0, s.Stems[i] + by);
        }

        static void Gone(int entity)
        {
            if (!_structures.TryGetValue(entity, out var e)) return;
            _structures.Remove(entity);
            Count(e.slot, e.id, -1);
        }

        /// <summary>A building changed its slot; returns its id (null: not one the plugin saw spawn). Safe to call twice for one message.</summary>
        static string Moved(int entity, int to)
        {
            if (!_structures.TryGetValue(entity, out var e)) return null;
            if (e.slot != to)
            {
                Count(e.slot, e.id, -1);
                Count(to, e.id, 1);
                _structures[entity] = (to, e.id);
            }

            return e.id;
        }

        // ---------------------------------------------------------------- texts

        /// <summary>
        /// The donor's texts about its resource, for the local player on a pack with a resource name: the meter's
        /// tooltip title is the name, its text the pack's "blurb" (else the donor's text with the name put in), and
        /// every other text whose key names the resource gets the name in place of the donor's word.
        /// Keys: tooltip_resource_waaagh_title/_content (Ork meter), tooltip_command_point_counter_title/_content
        /// (the command point counter of the other HUDs), tooltip_missing_waaagh, rec_&lt;donor&gt;_... hints.
        /// </summary>
        public static bool Text(Pack p, string key, ref string result)
        {
            var r = p.Resource;
            if (r == null || r.Name == null || key == null) return false;
            bool ork = p.Donor == Faction.Ork;
            string head = ork ? "tooltip_resource_waaagh" : "tooltip_command_point_counter";
            if (key.StartsWith(head, StringComparison.OrdinalIgnoreCase))
            {
                if (key.EndsWith("_title", StringComparison.OrdinalIgnoreCase))
                {
                    result = Lang.Own(p, r.Name);
                    return true;
                }

                if (key.EndsWith("_content", StringComparison.OrdinalIgnoreCase) && !string.IsNullOrEmpty(r.Blurb))
                {
                    result = Lang.Own(p, r.Blurb);
                    return true;
                }
            }

            if (result == null) return false;
            bool about = ork
                ? key.IndexOf("waaagh", StringComparison.OrdinalIgnoreCase) >= 0
                : key.IndexOf("command_point", StringComparison.OrdinalIgnoreCase) >= 0 || key.IndexOf("commandpoint", StringComparison.OrdinalIgnoreCase) >= 0;
            if (!about && !key.StartsWith("rec_" + p.DonorWord + "_", StringComparison.OrdinalIgnoreCase)) return false;
            var t = Lang.Borrowed(p, key, result);
            if (ReferenceEquals(t, result)) return false;
            result = t;
            return true;
        }

        /// <summary>Census: text keys worth a line in lockeys.tsv although they do not carry the donor's word.</summary>
        internal static bool AboutResource(string key) =>
            key.IndexOf("waaagh", StringComparison.OrdinalIgnoreCase) >= 0 || key.IndexOf("command_point", StringComparison.OrdinalIgnoreCase) >= 0 ||
            key.IndexOf("tooltip_resource_", StringComparison.OrdinalIgnoreCase) >= 0 || key.IndexOf("noosphere", StringComparison.OrdinalIgnoreCase) >= 0 ||
            key.IndexOf("stratagem", StringComparison.OrdinalIgnoreCase) >= 0;

        // ---------------------------------------------------------------- census (main thread, once a minute)

        static string F(float v) => float.IsNaN(v) ? "?" : v.ToString("0.##", CultureInfo.InvariantCulture);

        /// <summary>The Waaagh meter's steps (ResourceConfiguration.WaaaghThresholds: the seven letters W A A A G H !).</summary>
        static float[] Levels()
        {
            if (_levels != null) return _levels;
            var l = new List<float>();
            try
            {
                var t = Configs.Configurations.ResourceConfiguration.MainResourceConfig?.WaaaghThresholds;
                if (t != null)
                    for (int i = 0; i < t.Length; i++)
                        if (t[i] != null) l.Add(t[i].Max);
            }
            catch (Exception e)
            {
                Fault("Waaagh steps", e);
            }

            return _levels = l.ToArray();
        }

        static string MeterText(ResourceType type, float now, float limit)
        {
            if (float.IsNaN(now)) return "meter not read yet";
            if (type != ResourceType.Waaagh) return $"meter {F(now)}/{(limit > 0f ? F(limit) : "-")}";
            var lv = Levels();
            if (lv.Length == 0) return $"meter {F(now)}/{(limit > 0f ? F(limit) : "?")}";
            int level = 0;
            while (level < lv.Length && now >= lv[level]) level++;
            return $"meter {F(now)}/{F(lv[lv.Length - 1])} (step {level} of {lv.Length})";
        }

        /// <summary>One line per pack slot with a rule, one per watched slot (Census, once a minute).</summary>
        public static void Report()
        {
            try
            {
                var states = _states;
                var watch = _watch;
                for (int i = 1; i < MaxSlots; i++)
                {
                    var s = states[i];
                    if (s != null)
                    {
                        var r = s.R;
                        string built = "";
                        for (int k = 0; k < s.Stems.Length; k++) built += $"{(k == 0 ? "; buildings counted: " : ", ")}{r.Stems[k]} x{s.Stems[k]}";
                        Plugin.Note($"resource {s.P.Id} slot {i}: {r.Name ?? s.Type.ToString()}, {MeterText(s.Type, s.Meter, s.Limit)}, " +
                                    $"+{F(s.Kill - s.LKill)} kills ({s.Kills - s.LKills}), +{F(s.Loss - s.LLoss)} losses ({s.Losses - s.LLosses}), +{F(s.Time - s.LTime)} time, " +
                                    $"+{F(s.Damage - s.LDamage)} damage, +{F(s.Capture - s.LCapture)} capture ({s.Captures - s.LCaptures}) since the last line, " +
                                    $"donor income calls skipped {s.Skipped - s.LSkipped}; " +
                                    $"totals: kills {F(s.Kill)} ({s.Kills}), losses {F(s.Loss)} ({s.Losses}), time {F(s.Time)}, damage {F(s.Damage)}, capture {F(s.Capture)} ({s.Captures}), " +
                                    $"all {F(s.Kill + s.Loss + s.Time + s.Damage + s.Capture)} in {s.Grants} grants over {s.Ticks / TicksPerSecond} s, skipped {s.Skipped}; " +
                                    $"{s.Type} slot, donor income {(r.DonorIncome ? "kept" : "off")}, income modifier {F(s.Mod)}, damage the donor counted {F(s.DonorDamage)}{built}" +
                                    (_track ? $"; {_structures.Count} buildings followed, {_points} resource points seen" : ""));
                        s.LKill = s.Kill;
                        s.LLoss = s.Loss;
                        s.LTime = s.Time;
                        s.LDamage = s.Damage;
                        s.LCapture = s.Capture;
                        s.LKills = s.Kills;
                        s.LLosses = s.Losses;
                        s.LCaptures = s.Captures;
                        s.LSkipped = s.Skipped;
                        continue;
                    }

                    var w = watch[i];
                    if (w == null || w.Who == null) continue;
                    var pack = Packs.ForSlot(i);
                    Plugin.Note($"resource stock slot {i} ({w.Who}{(pack != null ? ", pack " + pack.Id + " without a rule" : "")}): {w.Type}, {MeterText(w.Type, w.Meter, w.Limit)}, " +
                                $"damage the broker counted {F(w.Damage)} (+{F(w.Damage - w.LDamage)} since the last line), meter at the first look {F(w.First)}, {w.Ticks / TicksPerSecond} s");
                    w.LDamage = w.Damage;
                }
            }
            catch (Exception e)
            {
                Fault("report", e);
            }
        }

        internal static string Status()
        {
            if (_recounted != null) Plugin.Note(_recounted);
            _recounted = null;
            if (!_any) return "resource -";
            var parts = new List<string>();
            var states = _states;
            for (int i = 1; i < MaxSlots; i++)
            {
                var s = states[i];
                if (s != null) parts.Add($"{i}:{s.P.Id} +{F(s.Kill + s.Loss + s.Time + s.Damage + s.Capture)}/{s.Kills}k/{s.Losses}l skip {s.Skipped}");
            }

            return "resource [" + string.Join(" ", parts) + "]" + (_faults > 0 ? $" faults {_faults}" : "");
        }
    }
}
