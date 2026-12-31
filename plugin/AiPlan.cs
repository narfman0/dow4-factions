using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;
using Il2CppInterop.Runtime;
using KingArt.BattleLib.AI;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Data.SkirmishAI.Compositions;
using KingArt.BattleLib.Resources;
using IL = Il2CppSystem.Collections.Generic;

namespace DoW4Factions
{
    /// <summary>
    /// A pack's own build order for its computer player: packs/&lt;id&gt;/ai.json (docs/ai/README.md has the format with an example).
    /// The game describes a build order as seven phases (GamePhaseSimulationData) with army lists (CompositionSimulationData). Ai.cs copies the
    /// donor's phases with the pack's ids; what ai.json names replaces the donor's in that copy, everything else stays the donor's, above all
    /// the difficulty levels. Structure, upgrade and unit ids may be the donor's or the pack's own.
    ///
    /// Up to three late armies: the copies exist once per late army, and a slot gets its one from the battle's seed, so every machine of an
    /// online match, a replay and a loaded game draw the same.
    /// </summary>
    internal sealed class AiPlan
    {
        internal const int Phases = 7;

        sealed class ArmyList
        {
            public int Tier;
            public readonly List<(string unit, int count, int priority)> Units = new List<(string, int, int)>();
        }

        readonly Dictionary<string, ArmyList> _lists = new Dictionary<string, ArmyList>(StringComparer.Ordinal);
        readonly List<Dictionary<string, float>> _phases = new List<Dictionary<string, float>>();
        readonly List<(string name, Dictionary<string, float> lists)> _late = new List<(string, Dictionary<string, float>)>();
        int[][] _army, _strength, _income;
        int[] _noosphere;   // Mechanicus rules: the noosphere level a phase asks for before it can begin
        List<string>[] _build, _upgrades;
        readonly Dictionary<string, int[]> _forts = new Dictionary<string, int[]>(StringComparer.Ordinal);
        // per late army, the most important first: squad upgrades, research, stratagems (the last two in AiLate)
        readonly Dictionary<string, List<string>> _wargear = new Dictionary<string, List<string>>(StringComparer.Ordinal),
            _research = new Dictionary<string, List<string>>(StringComparer.Ordinal), _stratagems = new Dictionary<string, List<string>>(StringComparer.Ordinal);
        int _hero = -1, _attack = -1, _lateFrom = 4;
        float[] _defend;

        /// <summary>[Test] AiPlans: false = the donor's build order in the pack's ids. AiLate: this late army for every slot.</summary>
        internal static bool On = true;
        internal static int TestLate = -1;
        /// <summary>[Test] AiDonorSlots: these slots keep the donor's build order, for old and new side by side in one match.</summary>
        internal static readonly HashSet<int> DonorSlots = new HashSet<int>();

        internal int Lates => Math.Max(1, _late.Count);
        internal string LateName(int i) => i < 0 ? "none, the donor's build order" : i < _late.Count ? _late[i].name : "-";

        static readonly string[] Keys = { "army", "strength", "income", "noosphere", "lists", "phases", "late", "lateFrom", "build", "buildingUpgrades", "forts", "wargear", "research", "stratagems", "commander", "attack", "defend" };

        // ---- the file ----

        internal static AiPlan Load(string dir)
        {
            var file = Path.Combine(dir, "ai.json");
            if (!On || !File.Exists(file)) return null;
            using var doc = JsonDocument.Parse(File.ReadAllText(file), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            var r = doc.RootElement;
            foreach (var k in r.EnumerateObject())
                if (k.Name[0] != '_' && !Keys.Contains(k.Name)) throw new Exception($"unknown key \"{k.Name}\"");
            var p = new AiPlan();
            foreach (var l in r.GetProperty("lists").EnumerateObject())
            {
                var a = new ArmyList { Tier = l.Value.GetProperty("tier").GetInt32() };
                if (a.Tier < 0 || a.Tier > 2) throw new Exception($"list {l.Name}: tier {a.Tier}, there are 0, 1 and 2");
                foreach (var u in l.Value.GetProperty("units").EnumerateObject())
                {
                    bool pair = u.Value.ValueKind == JsonValueKind.Array;
                    a.Units.Add((u.Name, pair ? u.Value[0].GetInt32() : u.Value.GetInt32(), pair ? u.Value[1].GetInt32() : 1));
                }

                if (a.Units.Count == 0) throw new Exception($"list {l.Name} is empty");
                p._lists[l.Name] = a;
            }

            Dictionary<string, float> Weights(JsonElement e, string where)
            {
                var d = new Dictionary<string, float>(StringComparer.Ordinal);
                foreach (var w in e.EnumerateObject())
                {
                    if (!p._lists.ContainsKey(w.Name)) throw new Exception($"{where} names the list {w.Name}, which does not exist");
                    d[w.Name] = w.Value.GetSingle();
                }

                return d;
            }

            int[][] Pairs(string key)
            {
                if (!r.TryGetProperty(key, out var e)) return null;
                if (e.GetArrayLength() != Phases) throw new Exception($"\"{key}\" needs {Phases} entries");
                return e.EnumerateArray().Select(x => new[] { x[0].GetInt32(), x[1].GetInt32() }).ToArray();
            }

            List<string>[] Ids(string key)
            {
                if (!r.TryGetProperty(key, out var e)) return null;
                if (e.GetArrayLength() != Phases) throw new Exception($"\"{key}\" needs {Phases} entries");
                return e.EnumerateArray().Select(x => x.ValueKind == JsonValueKind.Null ? null : x.EnumerateArray().Select(y => y.GetString()).ToList()).ToArray();
            }

            var ph = r.GetProperty("phases");
            if (ph.GetArrayLength() != Phases) throw new Exception($"\"phases\" needs {Phases} entries");
            foreach (var e in ph.EnumerateArray()) p._phases.Add(Weights(e, "phase " + p._phases.Count));
            if (p._phases.Exists(x => x.Count == 0)) throw new Exception("a phase without army lists");
            if (r.TryGetProperty("late", out var late))
                foreach (var l in late.EnumerateObject()) p._late.Add((l.Name, Weights(l.Value, "late army " + l.Name)));
            p._army = Pairs("army");
            p._strength = Pairs("strength");
            p._income = Pairs("income");
            if (r.TryGetProperty("noosphere", out var noo))
            {
                p._noosphere = noo.EnumerateArray().Select(x => x.GetInt32()).ToArray();
                if (p._noosphere.Length != Phases) throw new Exception($"\"noosphere\" needs {Phases} entries");
            }

            p._build = Ids("build");
            p._upgrades = Ids("buildingUpgrades");
            if (r.TryGetProperty("forts", out var forts))
                foreach (var f in forts.EnumerateObject())
                {
                    if (f.Value.GetArrayLength() != Phases) throw new Exception($"forts {f.Name} needs {Phases} entries");
                    p._forts[f.Name] = f.Value.EnumerateArray().Select(x => x.GetInt32()).ToArray();
                }

            foreach (var (key, into) in new[] { ("wargear", p._wargear), ("research", p._research), ("stratagems", p._stratagems) })
                if (r.TryGetProperty(key, out var e))
                    foreach (var w in e.EnumerateObject())
                    {
                        if (!p._late.Exists(x => x.name == w.Name)) throw new Exception($"\"{key}\" names the late army {w.Name}, which does not exist");
                        into[w.Name] = w.Value.EnumerateArray().Select(x => x.GetString()).ToList();
                    }

            foreach (var id in p._stratagems.Values.SelectMany(x => x))
                if (!AiLate.Known(id)) throw new Exception($"\"stratagems\": {id} is not one the computer player can use (AiLate.Kinds; donor's ids)");
            if (r.TryGetProperty("commander", out var hero)) p._hero = hero.GetInt32();
            if (r.TryGetProperty("attack", out var attack)) p._attack = attack.GetInt32();
            if (r.TryGetProperty("lateFrom", out var from)) p._lateFrom = from.GetInt32();
            if (r.TryGetProperty("defend", out var defend)) p._defend = defend.EnumerateArray().Select(x => x.GetSingle()).ToArray();
            return p;
        }

        // ---- the late army of a slot ----

        /// <summary>Which late army a slot plays: from the battle's seed and the slot, never from the AI's own random numbers.</summary>
        internal static int Draw(Pack pack, int slot)
        {
            if (pack.AiPlan != null && DonorSlots.Contains(slot)) return -1;
            int n = pack.AiPlan?.Lates ?? 1;
            if (n == 1) return 0;
            if (TestLate >= 0) return TestLate % n;
            uint h = 2166136261;
            unchecked
            {
                foreach (int x in new[] { KingArt.BattleLib.Battle.Instance?.RandomSeed ?? 0, slot })
                    for (int i = 0; i < 4; i++) h = (h ^ (uint)((x >> (8 * i)) & 255)) * 16777619;
                h ^= h >> 15;
                h *= 2246822519;
                h ^= h >> 13;
            }

            return (int)(h % (uint)n);
        }

        List<string> Of(Dictionary<string, List<string>> d, int late) => late >= 0 && late < _late.Count && d.TryGetValue(_late[late].name, out var l) ? l : null;

        /// <summary>The order of research for this late army, in the pack's ids; null = the game's.</summary>
        internal List<string> Research(Pack pack, int late) => Of(_research, late)?.Select(x => pack.ToTwin.TryGetValue(x, out var t) ? t : x).ToList();

        /// <summary>The stratagems for this late army, in the donor's ids; null = only what the game uses by itself.</summary>
        internal List<string> Stratagems(int late) => Of(_stratagems, late);

        // ---- a phase ----

        /// <summary>A unit, building or upgrade in the pack's ids; null when the pack has none of that name.</summary>
        static string Own(Pack pack, string id, HashSet<string> known)
        {
            if (pack.ToTwin.TryGetValue(id, out var twin)) return twin;
            return known.Contains(id) ? id : null;
        }

        static HashSet<string> Known(Pack pack)
        {
            var k = new HashSet<string>(StringComparer.Ordinal);
            foreach (var (_, t) in pack.TwinUnits) k.Add(t);
            foreach (var (_, t) in pack.ExtraUnits) k.Add(t);
            foreach (var (_, t) in pack.TwinStructures) k.Add(t);
            foreach (var t in pack.TwinUpgrades) k.Add(t);
            foreach (var r in pack.Abilities)
                if (r.Carrier != null) k.Add(r.CarrierId);
            foreach (var c in pack.LeaderUpgrades) k.Add(c.Upgrade._identifier);
            return k;
        }

        internal void Apply(Pack pack, GamePhaseSimulationData c, int type, int late)
        {
            if (type < 0 || type >= Phases || late < 0) return;
            var known = Known(pack);
            var missing = new SortedSet<string>(StringComparer.Ordinal);
            string Id(string id)
            {
                var own = Own(pack, id, known);
                if (own == null) missing.Add(id);
                return own;
            }

            var weights = new Dictionary<string, float>(_phases[type], StringComparer.Ordinal);
            if (type >= _lateFrom && late < _late.Count)
                foreach (var kv in _late[late].lists) weights[kv.Key] = kv.Value;

            var whitelist = new List<string>();
            var sets = new List<(string id, int a, int b)>();
            var said = new List<string>();
            int top = 0;
            foreach (var kv in weights)
            {
                if (kv.Value <= 0f) continue;
                var list = _lists[kv.Key];
                var items = new List<(string id, int a, int b)>();
                foreach (var (unit, count, priority) in list.Units)
                    if (Id(unit) is string own) items.Add((own, count, priority));
                if (items.Count == 0) continue;
                var name = $"comp_{pack.Id}_plan_{kv.Key}";
                if (!CompositionSimulationData.TryGetEntry(name, out var made) || made == null) Register(new CompositionSimulationData { Tier = (CompositionTier)list.Tier }, name, items);
                sets.Add((name, BitConverter.SingleToInt32Bits(kv.Value), 0));
                foreach (var it in items)
                    if (!whitelist.Contains(it.id)) whitelist.Add(it.id);
                top = Math.Max(top, list.Tier);
                said.Add($"{kv.Key} {kv.Value:0.##}");
            }

            if (sets.Count == 0) throw new Exception($"no army list of phase {type} has a unit the pack makes");
            c.ArmyCompositions = Make<CompositionSet>(sets);
            c.UnitWhitelist = Strings(whitelist);
            c.MaxCompositionTier = (CompositionTier)top;
            if (_army != null)
            {
                c.MinimumArmyCount = _army[type][0];
                c.DesiredArmyCount = _army[type][1];
            }

            if (_strength != null)
            {
                c.MinimumArmyStrength = _strength[type][0];
                c.DesiredArmyStrength = _strength[type][1];
            }

            if (_income != null) c.RequiredIncome = Costs((ResourceType.Requisition, _income[type][0]), (ResourceType.Power, _income[type][1]));
            if (_noosphere != null) c.RequiredNoosphereLevel = _noosphere[type];
            if (_build?[type] != null) c.DesiredProductionStructures = Strings(_build[type].Select(Id).Where(x => x != null));
            if (_upgrades?[type] != null) c.DesiredBuildingUpgrades = Strings(_upgrades[type].Select(Id).Where(x => x != null));
            if (_forts.Count > 0)
            {
                var d = new IL.Dictionary<string, int>();
                if (c.FortificationToDesiredCount != null)
                    foreach (var kv in c.FortificationToDesiredCount) d[kv.Key] = kv.Value;
                foreach (var kv in _forts)
                    if (Id(kv.Key) is string own) d[own] = kv.Value[type];
                c.FortificationToDesiredCount = d;
            }

            // the drawn army's upgrades: the ones a phase buys first are these, and of the others it may buy these come first
            // (UnitUpgradeAgent: any of the required ones up to a number, then the optional ones by priority, the highest first)
            var gear = type >= _lateFrom ? Of(_wargear, late) : null;
            int wanted = 0;
            if (gear != null)
            {
                // with the pack's own copies of an upgrade (a leader who brings an ability): the squad offers those, not the twin
                var ids = gear.SelectMany(x => new[] { Id(x) }.Concat(Ai.Copies(pack, x))).Where(x => x != null).Distinct().ToList();
                wanted = ids.Count;
                c.RequiredUnitUpgrades = Strings(ids);
                var l = Read(c.OptionalUnitUpgrades).Where(x => !ids.Contains(x.id)).ToList();
                for (int i = 0; i < ids.Count; i++) l.Add((ids[i], 10 + ids.Count - i, 0));
                c.OptionalUnitUpgrades = Make<KingArt.BattleLib.AI.Skirmish.Purchase.PrioritizedOption<string>>(l);
            }

            if (_hero >= 0) c.PurchaseHero = type >= _hero;
            if (_attack >= 0) c.AllowActiveBaseAttack = type >= _attack;
            if (_defend != null)
            {
                c.DefendBaseUtility = _defend[0];
                c.DefendResourcePointUtility = _defend[1];
                c.DefendFrontlineUtility = _defend[2];
            }

            var back = Read(c.ArmyCompositions);
            Plugin.Note($"ai {pack.Id}: own build order, phase {type}, late army {LateName(late)}: army {c.MinimumArmyCount}-{c.DesiredArmyCount} strength {c.MinimumArmyStrength}-{c.DesiredArmyStrength}, " +
                        $"lists [{string.Join(", ", said)}] ({back.Count} read back), {whitelist.Count} kinds of unit{(gear == null ? "" : $", {wanted} squad upgrades of this army first")}" +
                        (missing.Count > 0 ? "; the pack has NO " + string.Join(", ", missing) : ""));
        }

        // ---- lists of structs with a text field ----
        // CompositionItem (text, count, priority), CompositionSet (text, weight) and PrioritizedOption<string> (text, priority) are 16 bytes each: the
        // text's address, then two 32-bit numbers. The interop layer hands them out boxed and loses what is put into a list, so they are read and written as they are.

        /// <summary>A list of such structs: text, first and second number (a weight as its bits).</summary>
        internal static List<(string id, int a, int b)> Read<T>(IL.List<T> list)
        {
            var r = new List<(string, int, int)>();
            if (list == null) return r;
            var items = Marshal.ReadIntPtr(list.Pointer, 0x10);
            int n = Marshal.ReadInt32(list.Pointer, 0x18);
            if (items == IntPtr.Zero) return r;
            for (int i = 0; i < n; i++)
            {
                var text = Marshal.ReadIntPtr(items, 0x20 + i * 16);
                r.Add((text == IntPtr.Zero ? null : IL2CPP.Il2CppStringToManaged(text), Marshal.ReadInt32(items, 0x28 + i * 16), Marshal.ReadInt32(items, 0x2C + i * 16)));
            }

            return r;
        }

        internal static IL.List<T> Make<T>(List<(string id, int a, int b)> want)
        {
            var listClass = Il2CppClassPointerStore<IL.List<T>>.NativeClassPtr;
            var itemClass = Il2CppClassPointerStore<T>.NativeClassPtr;
            if (listClass == IntPtr.Zero || itemClass == IntPtr.Zero) throw new Exception("no class for a list of " + typeof(T).Name);
            uint align = 0;
            int size = IL2CPP.il2cpp_class_value_size(itemClass, ref align);
            if (size != 16) throw new Exception($"{typeof(T).Name} has {size} bytes, not 16: another version of the game");
            // through the constructor, so that it is a whole list, then the array of its own
            var list = new IL.List<T>();
            var array = IL2CPP.il2cpp_array_new(itemClass, (ulong)Math.Max(1, want.Count));
            IL2CPP.il2cpp_gc_wbarrier_set_field(list.Pointer, list.Pointer + 0x10, array);
            for (int i = 0; i < want.Count; i++)
            {
                IL2CPP.il2cpp_gc_wbarrier_set_field(array, array + 0x20 + i * 16, IL2CPP.ManagedStringToIl2Cpp(want[i].id));
                Marshal.WriteInt32(array, 0x28 + i * 16, want[i].a);
                Marshal.WriteInt32(array, 0x2C + i * 16, want[i].b);
            }

            Marshal.WriteInt32(list.Pointer, 0x18, want.Count);
            var back = Read(list);
            for (int i = 0; i < want.Count; i++)
                if (back[i] != want[i]) throw new Exception($"{typeof(T).Name} {i} reads back {back[i]}, wanted {want[i]}");
            return list;
        }

        /// <summary>A list of amounts (ResourceCost: kind and amount, 8 bytes).</summary>
        static IL.List<ResourceCost> Costs(params (ResourceType kind, float amount)[] want)
        {
            var itemClass = Il2CppClassPointerStore<ResourceCost>.NativeClassPtr;
            uint align = 0;
            if (IL2CPP.il2cpp_class_value_size(itemClass, ref align) != 8) throw new Exception("ResourceCost has not 8 bytes: another version of the game");
            want = want.Where(x => x.amount > 0f).ToArray();
            var list = new IL.List<ResourceCost>();
            var array = IL2CPP.il2cpp_array_new(itemClass, (ulong)Math.Max(1, want.Length));
            IL2CPP.il2cpp_gc_wbarrier_set_field(list.Pointer, list.Pointer + 0x10, array);
            for (int i = 0; i < want.Length; i++)
            {
                Marshal.WriteInt32(array, 0x20 + i * 8, (int)want[i].kind);
                Marshal.WriteInt32(array, 0x24 + i * 8, BitConverter.SingleToInt32Bits(want[i].amount));
            }

            Marshal.WriteInt32(list.Pointer, 0x18, want.Length);
            return list;
        }

        static IL.List<string> Strings(IEnumerable<string> ids)
        {
            var l = new IL.List<string>();
            foreach (var id in ids) l.Add(id);
            return l;
        }

        /// <summary>Enters an army list under its name, and reads it back the way the game does.</summary>
        internal static void Register(CompositionSimulationData made, string id, List<(string id, int a, int b)> items)
        {
            made.CompositionItems = Make<CompositionItem>(items);
            made.Register(id);
            if (!CompositionSimulationData.TryGetEntry(id, out var back) || back == null) throw new Exception("army list " + id + " is not there after Register");
            if (!Read(back.CompositionItems).SequenceEqual(items)) throw new Exception("army list " + id + " reads back differently");
        }
    }
}
