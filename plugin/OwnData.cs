using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text.Json;
using System.Text.Json.Nodes;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using KingArt.Data;
using UnityEngine;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// [Test] OwnUnit=name: one unit of a pack made from a file of ours (spikes/own-unit/name.json, inside the DLL) with no copy of a stock
    /// unit underneath (#89 step 1, docs/native-faction.md "One unit from a file"). Off by default; nothing of a pack uses it.
    ///
    ///   ScriptableObject.CreateInstance  ->  Unity's JsonUtility writes our values into the empty object  ->  Register()
    ///
    /// The file holds "objects" in the order they need each other (veterancy, weapons, model, unit) with the game's own field names.
    /// Left-out fields keep what the class itself starts with. Beyond plain values it knows
    ///
    ///   "$class": "X"                 what kind of object this is; inside an object: an entry of one of the game's mixed lists
    ///   { "$ref": "X id" }            another registered entry: one of this file, a copy of the pack, or the game's
    ///   { "$tag": "Type_Infantry" }   a gameplay tag
    ///   { "$card": "x" }, { "$cut": "x" }   the key of one of the pack's pictures
    ///   "$look": { "of": "id", "fields": [..] }   what only shows or sounds, still the stock entry's (trial B's subject)
    ///   { "$lookItem": "X" }          the same for one entry of a mixed list
    ///   "A|B"                         enum values by name
    ///
    /// A field the game's class does not have stops the unit: JsonUtility itself would pass over it without a word.
    /// </summary>
    internal static class OwnData
    {
        /// <summary>[Test] OwnUnit.</summary>
        internal static string Wanted = "";

        static JsonObject _doc;
        static string _unit, _donor, _pack;

        static JsonNode Twin(JsonNode n) => n == null ? null : JsonNode.Parse(n.ToJsonString());

        static string Str(JsonNode n) => n == null ? null : (string)n;

        static JsonObject Doc()
        {
            if (_doc != null || Wanted.Length == 0) return _doc;
            var name = "own-unit/" + Wanted + ".json";
            using var s = typeof(OwnData).Assembly.GetManifestResourceStream(name);
            if (s == null)
            {
                Plugin.Note($"own data: no {name} in the plugin");
                Wanted = "";
                return null;
            }

            _doc = JsonNode.Parse(new StreamReader(s).ReadToEnd(), null, new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true }).AsObject();
            _pack = Str(_doc["pack"]);
            _donor = Str(_doc["inPlaceOf"]);
            _unit = Str(_doc["objects"].AsArray().Last()["_identifier"]);
            return _doc;
        }

        /// <summary>Is this the unit that the file stands for? Then no copy of the donor is made.</summary>
        internal static bool For(Pack pack, string donor, string twin)
        {
            if (Wanted.Length == 0 || Doc() == null || pack.Id != _pack || donor != _donor) return false;
            if (twin == _unit) return true;
            Plugin.Note($"own data: the file makes {_unit}, the pack calls it {twin}: not used");
            return false;
        }

        // ------------------------------------------------------------------------------------------ making it

        sealed class Maker
        {
            internal Pack Pack;
            /// <summary>A copy of this pack by its own id; not registered yet when this runs.</summary>
            internal Func<string, U> Copy;
            internal readonly Dictionary<string, U> Made = new Dictionary<string, U>(StringComparer.Ordinal);
            internal readonly List<string> Bad = new List<string>();
            internal readonly SortedSet<string> FromPack = new SortedSet<string>(StringComparer.Ordinal), FromGame = new SortedSet<string>(StringComparer.Ordinal), Looks = new SortedSet<string>(StringComparer.Ordinal);
            internal int Values;
            JsonArray _refs;
            long _rid;
            JsonObject _look;
            string _at;
            int _named;

            /// <summary>One entry of "objects": an object of the game's class, filled, complete and not yet registered.</summary>
            internal U One(JsonObject o)
            {
                var kind = Str(o["$class"]);
                var id = Str(o["_identifier"]);
                _at = kind + " " + id;
                var type = Graph.Named(kind) ?? throw new Exception($"{_at}: the game has no class {kind}");
                var cls = ClassOf(type);
                _refs = new JsonArray();
                _rid = 1000;
                _look = null;
                string of = null;
                if (o["$look"] is JsonObject look)
                {
                    of = Str(look["of"]);
                    var stock = Registered(type, of) ?? throw new Exception($"{_at}: the game has no {kind} {of} to look like");
                    _look = JsonNode.Parse(JsonUtility.ToJson(stock.Cast<Il2CppSystem.Object>(), false)).AsObject();
                }

                var json = Fields(o, cls);
                if (_look != null)
                    foreach (var f in o["$look"]["fields"].AsArray())
                    {
                        var name = Str(f);
                        if (!_look.TryGetPropertyValue(name, out var v)) Bad.Add($"{_at}.$look: no field {name}");
                        else
                        {
                            json[name] = Twin(v);
                            Looks.Add($"{of}.{name}");
                        }
                    }

                json["references"] = new JsonObject { ["version"] = 2, ["RefIds"] = _refs };
                var text = json.ToJsonString();
                if (Bad.Count > 0) return null;
                var raw = ScriptableObject.CreateInstance(Il2CppType.From(type)) ?? throw new Exception($"{_at}: CreateInstance gave nothing");
                JsonUtility.FromJsonInternal(text, raw, Il2CppType.From(type));
                // through Unity's own serializer once: lists and strings nobody named are empty afterwards and not missing, as in an asset of the game's
                var made = (U)Graph.Runtime(U.Instantiate(raw.Cast<U>()));
                made.name = id;
                Made[kind + " " + id] = made;
                try
                {
                    File.WriteAllText(Path.Combine(Plugin.DebugDir, $"own_{id}.json"), JsonUtility.ToJson(made, true));
                    File.WriteAllText(Path.Combine(Plugin.DebugDir, $"own_{id}.in.json"), text);
                }
                catch (Exception e)
                {
                    Plugin.Note("own data: not written down: " + e.Message);
                }

                return made;
            }

            JsonObject Fields(JsonObject o, IntPtr cls)
            {
                var r = new JsonObject();
                foreach (var (name, value) in o)
                {
                    if (name[0] == '$') continue;
                    var f = IL2CPP.il2cpp_class_get_field_from_name(cls, name);
                    if (f == IntPtr.Zero)
                    {
                        Bad.Add($"{_at}: {Graph.ClassName(cls)} has no field {name}");
                        continue;
                    }

                    var was = _at;
                    _at += "." + name;
                    r[name] = Value(value, IL2CPP.il2cpp_class_from_type(IL2CPP.il2cpp_field_get_type(f)));
                    _at = was;
                }

                // entries of the mixed lists have a name of their own, a GUID. Not a random one: every PC has to come to the same
                if (o["$class"] != null && o["Id"] == null && _at.Contains('.') && IL2CPP.il2cpp_class_get_field_from_name(cls, "Id") != IntPtr.Zero)
                    r["Id"] = new Guid(System.Security.Cryptography.MD5.HashData(System.Text.Encoding.UTF8.GetBytes(_at + " " + _named++))).ToString();
                return r;
            }

            JsonNode Value(JsonNode n, IntPtr cls)
            {
                if (n is JsonArray a)
                {
                    var item = Element(cls);
                    if (item == IntPtr.Zero)
                    {
                        Bad.Add($"{_at}: {Graph.ClassName(cls)} is no list");
                        return null;
                    }

                    return new JsonArray(a.Select(x => Value(x, item)).ToArray());
                }

                if (n is JsonObject o)
                {
                    if (o["$ref"] is { } to) return Ref(Str(to));
                    if (o["$tag"] is { } tag) return new JsonObject { ["classRef"] = $"KingArt.BattleLib.Public.Tag+{Tag(Str(tag))}, KingArt.BattleLib.Public" };
                    if (o["$card"] is { } card) return Pack.CardPrefix + (Cards.Has(Pack, Str(card)) ? Str(card) : throw new Exception($"{_at}: the pack has no card {Str(card)}"));
                    if (o["$cut"] is { } cut) return Cards.CutKey(Pack, Str(cut));
                    if (o["$lookItem"] is { } like) return Look(Str(like));
                    if (o["$class"] is not { } kind) return Fields(o, cls);
                    var type = Graph.Named(Str(kind));
                    if (type == null)
                    {
                        Bad.Add($"{_at}: the game has no class {Str(kind)}");
                        return null;
                    }

                    var c = ClassOf(type);
                    return Managed(c, Fields(o, c));
                }

                if (n is JsonValue v)
                {
                    Values++;
                    if (v.TryGetValue<string>(out var s) && IL2CPP.il2cpp_class_is_enum(cls)) return Number(s, cls);
                }

                return Twin(n);
            }

            /// <summary>An entry of a [SerializeReference] field: Unity keeps those in a list of their own, with their class, and the field has the number.</summary>
            JsonNode Managed(IntPtr cls, JsonObject data)
            {
                long rid = ++_rid;
                _refs.Add(new JsonObject
                {
                    ["rid"] = rid,
                    ["type"] = new JsonObject
                    {
                        ["class"] = Marshal.PtrToStringAnsi(IL2CPP.il2cpp_class_get_name(cls)), ["ns"] = Marshal.PtrToStringAnsi(IL2CPP.il2cpp_class_get_namespace(cls)),
                        ["asm"] = Marshal.PtrToStringAnsi(IL2CPP.il2cpp_class_get_assemblyname(cls))
                    },
                    ["data"] = data
                });
                return new JsonObject { ["rid"] = rid };
            }

            JsonNode Look(string kind)
            {
                foreach (var r in _look?["references"]?["RefIds"]?.AsArray() ?? new JsonArray())
                {
                    if (Str(r["type"]["class"]) != kind) continue;
                    long rid = ++_rid;
                    _refs.Add(new JsonObject { ["rid"] = rid, ["type"] = Twin(r["type"]), ["data"] = Twin(r["data"]) });
                    Looks.Add($"{Str(_look["_identifier"])}.{kind}");
                    return new JsonObject { ["rid"] = rid };
                }

                Bad.Add($"{_at}: nothing of the kind {kind} to look like");
                return null;
            }

            JsonNode Ref(string what)
            {
                var cut = what.IndexOf(' ');
                var (kind, id) = (what.Substring(0, cut), what.Substring(cut + 1));
                if (!Made.TryGetValue(what, out var to))
                {
                    to = Copy(id);
                    if (to != null) FromPack.Add(id);
                    else if (Graph.Named(kind) is { } t && (to = Registered(t, id)) != null) FromGame.Add(what);
                }

                if (to == null)
                {
                    Bad.Add($"{_at}: nothing is registered as {what}");
                    return null;
                }

                return new JsonObject { [RefKey] = to.GetInstanceID() };
            }

            string Tag(string name)
            {
                if (Graph.Nested("KingArt.BattleLib.Public.Tag", name)) return name;
                Bad.Add($"{_at}: the game has no tag {name}");
                return name;
            }

            JsonNode Number(string names, IntPtr cls)
            {
                long sum = 0;
                foreach (var name in names.Split('|'))
                {
                    var type = Graph.Enum(cls);
                    if (type != null && Enum.TryParse(type, name, out var v)) sum |= Convert.ToInt64(v);
                    else Bad.Add($"{_at}: {Graph.ClassName(cls)} has no value {name}");
                }

                return sum;
            }
        }

        static string _refKey;

        /// <summary>How this Unity writes a reference to an object ({"instanceID": n}): read off one of the game's entries, later versions call it otherwise.</summary>
        static string RefKey
        {
            get
            {
                if (_refKey != null) return _refKey;
                var unit = (UnitData)Registered(typeof(UnitData), _donor);
                var r = JsonNode.Parse(JsonUtility.ToJson(unit, false))["RetreatBuffs"].AsObject();
                _refKey = r.First().Key;
                Plugin.Note($"own data: a reference is written {r.ToJsonString()}, its number is {unit.RetreatBuffs.GetInstanceID()}");
                return _refKey;
            }
        }

        static IntPtr ClassOf(Type t) => (IntPtr)typeof(Il2CppClassPointerStore<>).MakeGenericType(t).GetField("NativeClassPtr").GetValue(null);

        /// <summary>What an array or a List holds; zero for anything else.</summary>
        static IntPtr Element(IntPtr cls)
        {
            if (IL2CPP.il2cpp_class_get_rank(cls) > 0) return IL2CPP.il2cpp_class_get_element_class(cls);
            var items = IL2CPP.il2cpp_class_get_field_from_name(cls, "_items");
            return items == IntPtr.Zero ? IntPtr.Zero : IL2CPP.il2cpp_class_get_element_class(IL2CPP.il2cpp_class_from_type(IL2CPP.il2cpp_field_get_type(items)));
        }

        /// <summary>X.TryGetData(id) of the class itself or the base class that has it.</summary>
        static U Registered(Type type, string id)
        {
            for (var t = type; t != null && t != typeof(U); t = t.BaseType)
            {
                var m = t.GetMethods(System.Reflection.BindingFlags.Public | System.Reflection.BindingFlags.Static | System.Reflection.BindingFlags.DeclaredOnly)
                    .FirstOrDefault(x => x.Name == "TryGetData" && x.GetParameters().Length == 2);
                if (m == null) continue;
                var args = new object[] { id, null };
                if ((bool)m.Invoke(null, args) && args[1] is Il2CppObjectBase o) return (U)Graph.Runtime(o);
                break;
            }

            // not in a table: by its name among what the game has loaded
            foreach (var x in Resources.FindObjectsOfTypeAll(Il2CppType.From(type)))
                if (x != null && x.name == id) return (U)Graph.Runtime(x);
            return null;
        }

        /// <summary>The unit, its parts registered, itself not (the other copies are registered with it). Null and a note when the file is no good: then the pack has no such unit.</summary>
        internal static UnitData Make(Pack pack, Func<string, U> copy)
        {
            var sw = System.Diagnostics.Stopwatch.StartNew();
            var m = new Maker { Pack = pack, Copy = copy };
            UnitData unit = null;
            try
            {
                foreach (var n in Doc()["objects"].AsArray())
                {
                    var o = n.AsObject();
                    var made = m.One(o);
                    if (made == null) continue;
                    var id = Str(o["_identifier"]);
                    var of = Str(o["$look"]?["of"]);
                    if (made is UnitData u)
                    {
                        unit = u;
                        continue;
                    }

                    if (made is ModelData && of != null)
                    {
                        Units.ModelAlias[id] = of;
                        Units.ModelToUnit[id] = _unit;
                    }

                    if (made is WeaponSharedData && of != null) Units.WeaponAlias[id] = of;
                    made.GetType().GetMethod("Register", Type.EmptyTypes).Invoke(made, null);
                }
            }
            catch (Exception e)
            {
                m.Bad.Add((e.InnerException ?? e).ToString());
            }

            if (m.Bad.Count > 0 || unit == null)
            {
                Plugin.Note($"own data: {_unit} NOT MADE: {string.Join("; ", m.Bad)}");
                return null;
            }

            Plugin.Note($"own data: {_unit} made from {Wanted}.json in {sw.ElapsedMilliseconds} ms: {m.Made.Count} objects [{string.Join(", ", m.Made.Keys)}], {m.Values} values from the file, 0 copies");
            Plugin.Note($"own data: it names of the pack's: {string.Join(", ", m.FromPack)}");
            Plugin.Note($"own data: it names of the game's: {string.Join(", ", m.FromGame)}");
            Plugin.Note($"own data: looks and sounds still the game's: {string.Join(", ", m.Looks)}");
            return unit;
        }

        /// <summary>The price stands in the buildings that sell it: "price": [requisition, power], "time": seconds.</summary>
        internal static void Price(IEnumerable<StructureData> buildings)
        {
            if (Doc()?["price"] is not JsonArray p) return;
            var price = p.Select(x => x.GetValue<float>()).ToArray();
            int n = 0;
            foreach (var b in buildings)
                foreach (var o in Units.Find<UnitBuildOptionData>(b.UnitySystemData))
                {
                    if (o.Unit?._identifier != _unit || o.SimulationData == null) continue;
                    Units.SetPrice(o.SimulationData, price, _doc["time"].GetValue<float>());
                    n++;
                }

            Plugin.Note($"own data: {_unit} costs {string.Join(" + ", price)} and {_doc["time"]} s in {n} buildings");
        }
    }
}
