using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Il2CppInterop.Runtime;
using KingArt.BattleLib.Data;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// A code of the game's own unit data as it lies in memory: health, armour, weapons, abilities, buffs, prices. Another mod that changes
    /// such numbers (a balance mod and its text file) changes the code, whoever wrote it; our files and our DLL say nothing about that.
    /// A pack's units are copies of the game's, so different data there means different units here and a match that goes out of sync.
    ///
    ///   Stock()   the game's data without our copies: sent in the lobby (Gate.cs), read anew for every lobby
    ///   Copies()  our copies as they went into the battle: in the log and in a recording, for afterwards
    ///
    /// Why the lobby compares the game's data and not the copies: those are made when the battle is set up, and making them earlier would
    /// leave packs loaded that nobody plays in the end, which is a desync of its own (docs/multiplayer.md). The same game data, the same
    /// DLL and the same tables give the same copies.
    ///
    /// The objects are read field by field through the il2cpp class description, not through the interop properties: these leave out arrays
    /// of numbers, lists of numbers and dictionaries, and the skirmish values that count in a match stand in dictionaries. Nothing is written.
    /// Left out: what only shows (Unwanted), caches the game fills as it goes, and references to assets without an identifier.
    /// </summary>
    internal static unsafe class Fingerprint
    {
        /// <summary>The data could not be read on this PC.</summary>
        internal const string Failed = "00000000";
        /// <summary>[Test] DataDetail: id prefixes whose every value goes into debug/data_detail_N.txt.</summary>
        internal static string[] Detail = Array.Empty<string>();

        /// <summary>Entries our own code registered, "kind id".</summary>
        static readonly HashSet<string> Ours = new HashSet<string>(StringComparer.Ordinal);
        static int _details;

        // ------------------------------------------------------------------------------------------ the tables

        delegate void Each(string kind, string id, IntPtr data);

        static void Table<T>(string kind, Il2CppSystem.Collections.Generic.Dictionary<string, T> all, Each each) where T : Il2CppSystem.Object
        {
            if (all == null) return;
            foreach (var kv in all)
                if (kv.Key != null && kv.Value != null) each(kind, kv.Key, kv.Value.Pointer);
        }

        static void All(Each each)
        {
            Table("unit", AbstractSimulationData<UnitSimulationData>.DataByName, each);
            Table("vehicle", AbstractSimulationData<VehicleSimulationData>.DataByName, each);
            Table("model", AbstractSimulationData<ModelSimulationData>.DataByName, each);
            Table("weapon", AbstractSimulationData<WeaponSharedSimulationData>.DataByName, each);
            Table("projectile", AbstractSimulationData<ProjectileSimulationData>.DataByName, each);
            Table("adaptive", AbstractSimulationData<AdaptiveProjectileSimulationData>.DataByName, each);
            Table("explosion", AbstractSimulationData<ExplosionSimulationData>.DataByName, each);
            Table("area", AbstractSimulationData<AreaEffectSimulationData>.DataByName, each);
            Table("structure", AbstractSimulationData<StructureSimulationData>.DataByName, each);
            Table("construction", AbstractSimulationData<ConstructionOptionSimulationData>.DataByName, each);
            Table("upgrade", AbstractSimulationData<UpgradeSimulationData>.DataByName, each);
            Table("research", AbstractSimulationData<ResearchSimulationData>.DataByName, each);
            Table("stratagem", AbstractSimulationData<StratagemSimulationData>.DataByName, each);
            Table("veterancy", AbstractSimulationData<VeterancySimulationData>.DataByName, each);
            // the objects these were made from: our copies are made from them, and a mod can change one and not the other
            Table("unitdata", AbstractScriptableData<UnitData>.DataByName, each);
            Table("vehicledata", AbstractScriptableData<VehicleData>.DataByName, each);
            Table("modeldata", AbstractScriptableData<ModelData>.DataByName, each);
            Table("weapondata", AbstractScriptableData<WeaponSharedData>.DataByName, each);
            Table("projectiledata", AbstractScriptableData<ProjectileData>.DataByName, each);
            Table("adaptivedata", AbstractScriptableData<AdaptiveProjectileData>.DataByName, each);
            Table("explosiondata", AbstractScriptableData<ExplosionData>.DataByName, each);
            Table("areadata", AbstractScriptableData<AreaEffectData>.DataByName, each);
            Table("structuredata", AbstractScriptableData<StructureData>.DataByName, each);
            Table("constructiondata", AbstractScriptableData<ConstructionOptionData>.DataByName, each);
            Table("upgradedata", AbstractScriptableData<UpgradeData>.DataByName, each);
            Table("researchdata", AbstractScriptableData<ResearchData>.DataByName, each);
            Table("stratagemdata", AbstractScriptableData<StratagemData>.DataByName, each);
            Table("veterancydata", AbstractScriptableData<VeterancyData>.DataByName, each);
            Table("ability", AbstractAbilityData.DataByName, each);
            Table("abilitysim", AbstractSimulationData<AbstractAbilitySimulationData>.DataByName, each);
            Table("buff", Assets.Code.Data.Buff.MultipleComponentBasedBuffData.DataByName, each);
        }

        /// <summary>Before and after a pack's copies are made: what is new is ours.</summary>
        internal static HashSet<string> Names()
        {
            var r = new HashSet<string>(StringComparer.Ordinal);
            try
            {
                All((kind, id, _) => r.Add(kind + " " + id));
            }
            catch (Exception e)
            {
                Plugin.Note("data code: tables not read: " + e);
                return null;
            }

            return r;
        }

        internal static void Learn(Pack pack, HashSet<string> before)
        {
            if (before == null || !(Names() is { } now)) return;
            int n = Ours.Count;
            now.ExceptWith(before);
            Ours.UnionWith(now);
            Plugin.Note($"data code: {Ours.Count - n} entries are {pack.Id}'s");
        }

        // ------------------------------------------------------------------------------------------ the codes

        internal static string Stock(string file)
        {
            // the button on the game's own transports is taken off again only when the next battle begins
            if (Lobby.CurrentGame == null) StockTransports.Undo();
            // the button's ability and upgrade stay registered after that
            return Code("the game's data", x => !Ours.Contains(x) && !x.Contains("_stockspm_") && !x.Contains("_stockork_"), file);
        }

        internal static string Copies(string file) => Code("our copies", Ours.Contains, file);

        /// <summary>Eight hex digits over all entries, whatever order they were registered in. file: the code of each, to find the one that differs.</summary>
        static string Code(string what, Func<string, bool> wanted, string file)
        {
            var sw = Stopwatch.StartNew();
            try
            {
                var lines = new List<string>();
                using var detail = Detail.Length > 0 ? new StreamWriter(Path.Combine(Plugin.DebugDir, $"data_detail_{++_details}.txt"), false) : null;
                All((kind, id, data) =>
                {
                    var name = kind + " " + id;
                    if (!wanted(name)) return;
                    var w = new Walk { Out = detail != null && Array.Exists(Detail, x => id.StartsWith(x, StringComparison.Ordinal)) ? detail : null, Path = name, Authored = kind.EndsWith("data", StringComparison.Ordinal) };
                    w.Root(data);
                    lines.Add($"{kind}\t{id}\t{w.Hash:X16}");
                });
                lines.Sort(StringComparer.Ordinal);
                var text = string.Join("\n", lines) + "\n";
                var code = Online.Sha(Encoding.UTF8.GetBytes(text)).Substring(0, 8);
                if (code == Failed) code = "00000001";
                Plugin.Note($"data code: {what}: {code}, {lines.Count} entries, {sw.ElapsedMilliseconds} ms{(detail != null ? $", details {_details}" : "")}");
                if (file != null)
                    try
                    {
                        File.WriteAllText(file, $"# {what} {code}\n" + text);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note("data code: list not written: " + e.Message);
                    }

                return code;
            }
            catch (Exception e)
            {
                Plugin.Note($"data code: {what} could not be read: {e}");
                return Failed;
            }
        }

        // ------------------------------------------------------------------------------------------ battle

        static string _before;

        /// <summary>Online.Begin, before a pack is made: does the game's data still give what the lobby compared?</summary>
        internal static void BattleBegins(string lobby)
        {
            _before = Stock(Path.Combine(Plugin.DebugDir, "data_battle.tsv"));
            if (lobby != null && lobby != _before)
                Plugin.Note($"data code: {lobby} in the lobby, {_before} now: another mod changed the game's data in between. The players' plugins compared the old one");
        }

        /// <summary>Game.SetupBattle is through, and the fault watch over the setup too.</summary>
        internal static void BattleMade(bool online)
        {
            if (!online && Detail.Length == 0 && !Determinism.On) return;
            var stock = _before ?? "-";
            _before = null;
            var copies = Copies(Path.Combine(Plugin.DebugDir, "data_copies.tsv"));
            Determinism.Data(stock, copies);
            Again(stock, "after the packs were made");
        }

        /// <summary>Test: the game's data must give the same code whatever this session has made and played, or a second match would raise false alarms.</summary>
        internal static void Again(string was, string when)
        {
            if (Detail.Length == 0) return;
            _last = was ?? _last;
            if (_last == null) return;
            var now = Stock(Path.Combine(Plugin.DebugDir, "data_again.tsv"));
            Plugin.Note($"data code: {when}: {(now == _last ? "unchanged" : "CHANGED from " + _last)}");
        }

        static string _last;

        // ------------------------------------------------------------------------------------------ reading one object

        enum Kind : byte
        {
            Skip, Raw, Text, Struct, Object
        }

        sealed class Field
        {
            public string Name;
            public ulong Key;
            public int Offset, Size;
            public Kind Kind;
            public Class Class;
        }

        sealed class Class
        {
            public string Name, Space;
            public readonly List<Field> Fields = new List<Field>();
            public bool Unity, Skip, List, Dictionary, Array;
            /// <summary>Simulation data, which the game registers under their identifier.</summary>
            public bool Data;
            /// <summary>Offset of the string that names a registered object, 0 = it has none.</summary>
            public int Identifier;
            /// <summary>Array: what an element is.</summary>
            public Field Element;
        }

        const int Header = 16, ArrayLength = 24, ArrayData = 32;   // il2cpp, 64 bit

        static readonly Dictionary<IntPtr, Class> Classes = new Dictionary<IntPtr, Class>(), Saved = new Dictionary<IntPtr, Class>();

        /// <summary>
        /// Does Unity keep the field in the game's files? What an authored object has beyond that is made while the game runs (a unit that is
        /// fielded fills caches), another thing on every PC. The simulation's own data have no such rule: their values of a skirmish stand in private fields.
        /// </summary>
        static bool Kept(IntPtr field)
        {
            uint flags = (uint)IL2CPP.il2cpp_field_get_flags(field);
            if ((flags & 0x80) != 0) return false;   // [NonSerialized]
            return (flags & 7) == 6 || IL2CPP.il2cpp_field_has_attribute(field, Il2CppClassPointerStore<UnityEngine.SerializeField>.NativeClassPtr) ||
                   IL2CPP.il2cpp_field_has_attribute(field, Il2CppClassPointerStore<UnityEngine.SerializeReference>.NativeClassPtr);
        }

        /// <summary>Fields that only show or sound, by a word in their name, and what the game works out again and again.</summary>
        static readonly string[] Unwanted =
        {
            "cached", "Cached", "_tagSet", "TagSet", "_parentWeapon", "_isModified", "_unusedField", "SortedData", "Loca", "Icon", "ToolTip", "Tooltip", "Card", "Sprite", "SFX", "Sfx", "Sound", "Audio", "Vfx",
            "VFX", "Visual", "Color", "Colour", "Cursor", "Indicator", "Culling", "VisibilityDistance", "WorkInProgress", "WorkInprogress", "Shout", "HideBarrelMesh", "Puppet", "DisplayFolder", "DisplayName", "_serializedOverrideEntries"
        };

        /// <summary>Has one of the words above in its name and counts all the same.</summary>
        static readonly string[] Wanted = { "PowernodeLocations", "SpacingBetweenPuppets" };

        static string Ansi(IntPtr p) => p == IntPtr.Zero ? "" : Marshal.PtrToStringAnsi(p) ?? "";

        static ulong Mix(ulong h, ulong v)
        {
            h = (h ^ v) * 0x9E3779B97F4A7C15UL;
            return h ^ (h >> 32);
        }

        static ulong OfText(string s)
        {
            ulong h = 0xCBF29CE484222325UL;
            foreach (var c in s) h = Mix(h, c);
            return Mix(h, (ulong)s.Length);
        }

        static Class Of(IntPtr cls, bool saved)
        {
            var known = saved ? Saved : Classes;
            if (known.TryGetValue(cls, out var c)) return c;
            known[cls] = c = new Class { Name = Ansi(IL2CPP.il2cpp_class_get_name(cls)), Space = Ansi(IL2CPP.il2cpp_class_get_namespace(cls)) };
            if (IL2CPP.il2cpp_class_get_rank(cls) > 0)
            {
                if (IL2CPP.il2cpp_class_get_rank(cls) != 1 || c.Name.EndsWith("[,]", StringComparison.Ordinal)) c.Skip = true;
                c.Array = true;
                c.Element = Describe(IL2CPP.il2cpp_class_get_type(IL2CPP.il2cpp_class_get_element_class(cls)), "[]", 0, saved);
                return c;
            }

            c.List = c.Space == "System.Collections.Generic" && c.Name == "List`1";
            c.Dictionary = c.Space == "System.Collections.Generic" && c.Name == "Dictionary`2";
            // a System class otherwise: Type, Guid, delegates, sets in the order of their hashes
            bool value = IL2CPP.il2cpp_class_is_valuetype(cls);
            if (!c.List && !c.Dictionary && !value && (c.Space == "System" || c.Space.StartsWith("System.", StringComparison.Ordinal))) c.Skip = true;
            for (var x = cls; x != IntPtr.Zero; x = IL2CPP.il2cpp_class_get_parent(x))
            {
                var space = Ansi(IL2CPP.il2cpp_class_get_namespace(x));
                var name = Ansi(IL2CPP.il2cpp_class_get_name(x));
                c.Data |= name == "AbstractSimulationData`1";
                if (space == "System" && (name == "MulticastDelegate" || name == "Delegate")) c.Skip = true;
                // references to art (AssetReference) hold a handle to what is loaded: they change while the game runs, and only show
                if (space.StartsWith("UnityEngine.", StringComparison.Ordinal) || space == "UnityEngine" && !value && name != "Object") c.Skip |= !Behaviour(cls);
                if (space == "UnityEngine" && name == "Object")
                {
                    c.Unity = true;
                    break;
                }

                if (c.Skip) return c;
                var iter = IntPtr.Zero;
                IntPtr f;
                while ((f = IL2CPP.il2cpp_class_get_fields(x, ref iter)) != IntPtr.Zero)
                {
                    if ((IL2CPP.il2cpp_field_get_flags(f) & 0x50) != 0) continue;   // static, const
                    var fn = Ansi(IL2CPP.il2cpp_field_get_name(f));
                    int at = (int)IL2CPP.il2cpp_field_get_offset(f);
                    if (fn == "_identifier" || fn == "<Identifier>k__BackingField")
                    {
                        if (c.Identifier == 0) c.Identifier = at;
                        continue;
                    }

                    if (saved && !c.List && !c.Dictionary && !Kept(f)) continue;
                    if (!c.List && !c.Dictionary && Array.IndexOf(Wanted, fn) < 0 && Array.Exists(Unwanted, w => fn.Contains(w)))
                    {
                        if (Detail.Length > 0) Plugin.Note($"data code: left out: {c.Name}.{fn}");
                        continue;
                    }

                    var d = Describe(IL2CPP.il2cpp_field_get_type(f), fn, at, saved);
                    if (d.Kind != Kind.Skip) c.Fields.Add(d);
                }
            }

            return c;
        }

        /// <summary>A Unity object (ScriptableObject and so on): handled where its base class Object is met.</summary>
        static bool Behaviour(IntPtr cls)
        {
            for (var x = cls; x != IntPtr.Zero; x = IL2CPP.il2cpp_class_get_parent(x))
                if (Ansi(IL2CPP.il2cpp_class_get_name(x)) == "Object" && Ansi(IL2CPP.il2cpp_class_get_namespace(x)) == "UnityEngine") return true;
            return false;
        }

        static Field Describe(IntPtr type, string name, int offset, bool saved)
        {
            var f = new Field { Name = name, Key = OfText(name), Offset = offset };
            switch (IL2CPP.il2cpp_type_get_type(type))
            {
                case 0x02: case 0x04: case 0x05: f.Kind = Kind.Raw; f.Size = 1; break;
                case 0x03: case 0x06: case 0x07: f.Kind = Kind.Raw; f.Size = 2; break;
                case 0x08: case 0x09: case 0x0C: f.Kind = Kind.Raw; f.Size = 4; break;
                case 0x0A: case 0x0B: case 0x0D: f.Kind = Kind.Raw; f.Size = 8; break;
                case 0x0E: f.Kind = Kind.Text; f.Size = 8; break;
                case 0x11: case 0x12: case 0x15: case 0x1C: case 0x1D:
                {
                    var cls = IL2CPP.il2cpp_class_from_type(type);
                    if (cls == IntPtr.Zero) break;
                    if (!IL2CPP.il2cpp_class_is_valuetype(cls))
                    {
                        f.Kind = Kind.Object;
                        f.Size = 8;
                        break;
                    }

                    uint align = 0;
                    f.Size = IL2CPP.il2cpp_class_value_size(cls, ref align);
                    if (IL2CPP.il2cpp_class_is_enum(cls)) f.Kind = Kind.Raw;
                    else
                    {
                        f.Kind = Kind.Struct;
                        f.Class = Of(cls, saved);
                    }

                    break;
                }
            }

            return f;   // pointers, native numbers: no kind, passed over
        }

        sealed class Walk
        {
            internal ulong Hash = 0xCBF29CE484222325UL;
            internal StreamWriter Out;
            internal string Path;
            /// <summary>An object as the game's files hold it (kinds that end in "data"): only what Unity keeps counts.</summary>
            internal bool Authored;
            readonly Dictionary<IntPtr, int> _seen = new Dictionary<IntPtr, int>();
            int _depth;

            void Add(ulong v) => Hash = Mix(Hash, v);

            internal void Root(IntPtr o)
            {
                _seen[o] = 0;
                Fields(Of(IL2CPP.il2cpp_object_get_class(o), Authored), (byte*)o);
            }

            void Fields(Class c, byte* at)
            {
                foreach (var f in c.Fields)
                {
                    var was = Path;
                    if (Out != null) Path = was + "." + f.Name;
                    Add(f.Key);
                    Value(f, at + f.Offset);
                    Path = was;
                }
            }

            void Value(Field f, byte* at)
            {
                switch (f.Kind)
                {
                    case Kind.Raw:
                        ulong v = f.Size switch { 1 => *at, 2 => *(ushort*)at, 4 => *(uint*)at, _ => *(ulong*)at };
                        Out?.WriteLine(f.Size == 4 ? $"{Path} = {(int)v} {BitConverter.Int32BitsToSingle((int)v):R}" : $"{Path} = {v}");
                        Add(v);
                        break;
                    case Kind.Text:
                        Text(*(IntPtr*)at);
                        break;
                    case Kind.Struct:
                        Fields(f.Class, at - Header);   // the offsets of a struct's fields count from a boxed one
                        break;
                    case Kind.Object:
                        Object(*(IntPtr*)at);
                        break;
                }
            }

            void Text(IntPtr p)
            {
                // empty and missing are the same to the game's loader
                var s = p == IntPtr.Zero ? "" : IL2CPP.Il2CppStringToManaged(p) ?? "";
                // names of list entries, made up at random for entries of ours
                if (s.Length == 36 && Guid.TryParseExact(s, "D", out _)) s = "";
                if (s.Length > 0) Out?.WriteLine($"{Path} = \"{s}\"");
                Add(OfText(s));
            }

            void Object(IntPtr o)
            {
                if (o == IntPtr.Zero)
                {
                    Add(0);
                    return;
                }

                var c = Of(IL2CPP.il2cpp_object_get_class(o), Authored);
                if (c.Name == "String" && c.Space == "System")
                {
                    Text(o);
                    return;
                }

                // something registered under a name has a line of its own, an asset without one only shows. A unit's components have a name too, but
                // it is filled in when the unit is fielded and nothing is registered under it
                if ((c.Unity || c.Data) && c.Identifier != 0 && *(IntPtr*)((byte*)o + c.Identifier) is var id && id != IntPtr.Zero)
                {
                    Text(id);
                    return;
                }

                if (c.Skip || c.Unity)
                {
                    Add(0);
                    return;
                }

                if (_seen.TryGetValue(o, out int n))
                {
                    Add((ulong)n + 1);
                    return;
                }

                _seen[o] = _seen.Count;
                if (_depth > 40) throw new InvalidOperationException("too deep at " + c.Name);
                _depth++;
                if (c.Array) Items(c, o, -1);
                else if (c.List)
                {
                    var items = *(IntPtr*)((byte*)o + At(c, "_items"));
                    if (items != IntPtr.Zero) Items(Of(IL2CPP.il2cpp_object_get_class(items), Authored), items, *(int*)((byte*)o + At(c, "_size")));
                }
                else if (c.Dictionary) Pairs(c, o);
                else
                {
                    Add(OfText(c.Name));
                    Fields(c, (byte*)o);
                }

                _depth--;
            }

            static int At(Class c, string field) => (c.Fields.Find(f => f.Name == field) ?? throw new MissingFieldException(c.Name, field)).Offset;

            void Items(Class c, IntPtr array, int count)
            {
                long length = *(long*)((byte*)array + ArrayLength);
                if (count < 0) count = (int)length;
                if (count > length) throw new InvalidOperationException($"{c.Name}: {count} of {length} items");
                Add((ulong)count);
                if (c.Skip || c.Element.Kind == Kind.Skip) return;
                var was = Path;
                for (int i = 0; i < count; i++)
                {
                    if (Out != null) Path = $"{was}[{i}]";
                    Value(c.Element, (byte*)array + ArrayData + (long)i * c.Element.Size);
                }

                Path = was;
            }

            /// <summary>The order in a dictionary depends on what was taken out and put in before: the pairs are added up.</summary>
            void Pairs(Class c, IntPtr o)
            {
                var entries = *(IntPtr*)((byte*)o + At(c, "_entries"));
                int count = *(int*)((byte*)o + At(c, "_count"));
                ulong sum = 0;
                if (entries != IntPtr.Zero)
                {
                    var e = Of(IL2CPP.il2cpp_object_get_class(entries), Authored).Element;
                    Field code = e.Class.Fields.Find(f => f.Name == "hashCode"), key = e.Class.Fields.Find(f => f.Name == "key"), value = e.Class.Fields.Find(f => f.Name == "value");
                    if (code == null || key == null) throw new MissingFieldException(c.Name, "hashCode or key");
                    ulong mine = Hash;
                    var was = Path;
                    for (int i = 0; i < count; i++)
                    {
                        byte* at = (byte*)entries + ArrayData + (long)i * e.Size - Header;
                        if (*(int*)(at + code.Offset) < 0) continue;   // taken out
                        Hash = 1;
                        if (Out != null) Path = was + ".key";
                        Value(key, at + key.Offset);
                        if (Out != null) Path = was + ".value";
                        if (value != null) Value(value, at + value.Offset);
                        sum += Hash;
                    }

                    Path = was;
                    Hash = mine;
                }

                Add(sum);
            }
        }
    }
}
