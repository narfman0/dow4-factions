using System;
using System.Collections.Generic;
using System.Linq;
using System.Reflection;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using Il2CppInterop.Runtime.InteropTypes.Arrays;

namespace DoW4Factions
{
    /// <summary>
    /// Reflective walk over game data objects (IL2CPP proxies): every field of the most-derived runtime type, into plain
    /// data objects, arrays and lists, but not into other UnityEngine.Objects (those are references to other assets).
    /// Used to rewrite identifiers in cloned data (Ork ids -> Tyranid ids) and to dump data for inspection.
    /// Interop field accessors are properties whose getter has no CachedScanResults attribute (real properties have it).
    /// </summary>
    internal static class Graph
    {
        static Dictionary<string, Type> _types;
        static readonly Dictionary<Type, List<PropertyInfo>> FieldCache = new Dictionary<Type, List<PropertyInfo>>();
        static readonly Type UObj = typeof(UnityEngine.Object);

        internal class Visitor
        {
            /// <summary>Return a replacement string or the same one.</summary>
            public Func<string, string> Text;
            /// <summary>Return a replacement asset reference or the same one.</summary>
            public Func<UnityEngine.Object, UnityEngine.Object> Asset;
            /// <summary>Called for every string seen (path, value).</summary>
            public Action<string, string> Seen;
            /// <summary>Called for every data object walked into, as its real class.</summary>
            public Action<Il2CppObjectBase> Object;
            /// <summary>Called before every field read (crash hunting).</summary>
            public Action<string> Trace;
            /// <summary>Called for numbers, enums, bools and asset references (path, value) - full dumps.</summary>
            public Action<string, object> Value;
            /// <summary>Walk into referenced ScriptableObjects too (full dumps).</summary>
            public bool IntoAssets;
            public int Changed;
            public int MaxDepth = 14;
            internal readonly HashSet<IntPtr> Visited = new HashSet<IntPtr>();
        }

        /// <summary>
        /// The game's data classes are spread over several assemblies, and .NET loads one only when code here names a type of
        /// it. An object of a class that is not loaded is walked as its base class, so its own fields are passed over: a
        /// commander's build condition (IsHeroUnspawned) kept the donor commander's id and could never be met.
        /// </summary>
        static void LoadData()
        {
            var have = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (var a in AppDomain.CurrentDomain.GetAssemblies()) have.Add(a.GetName().Name);
            var loaded = new List<string>();
            foreach (var file in System.IO.Directory.GetFiles(System.IO.Path.Combine(BepInEx.Paths.BepInExRootPath, "interop"), "Dow4.Data.*.dll"))
            {
                var name = System.IO.Path.GetFileNameWithoutExtension(file);
                if (have.Contains(name)) continue;
                try
                {
                    Assembly.Load(new AssemblyName(name));
                    loaded.Add(name);
                }
                catch (Exception e)
                {
                    Plugin.Note($"data classes: {name} not loaded: {e.Message}");
                }
            }

            Plugin.Note($"data classes: {loaded.Count} assemblies loaded for the id rewrite [{string.Join(" ", loaded)}]");
        }

        static void Index()
        {
            if (_types != null) return;
            _types = new Dictionary<string, Type>(StringComparer.Ordinal);
            LoadData();
            foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
            {
                Type[] ts;
                try
                {
                    ts = a.GetTypes();
                }
                catch (ReflectionTypeLoadException e)
                {
                    ts = e.Types;
                }
                catch
                {
                    continue;
                }

                foreach (var t in ts)
                {
                    if (t == null || !typeof(Il2CppObjectBase).IsAssignableFrom(t) || t.IsGenericTypeDefinition) continue;
                    var n = t.FullName;
                    if (n == null) continue;
                    _types[n.Replace('+', '/')] = t;
                }
            }
        }

        /// <summary>The proxy of the object's real (most derived) IL2CPP class.</summary>
        public static Il2CppObjectBase Runtime(Il2CppObjectBase o)
        {
            if (o == null) return null;
            Index();
            try
            {
                var cls = IL2CPP.il2cpp_object_get_class(o.Pointer);
                var name = ClassName(cls);
                if (name != null && _types.TryGetValue(name, out var t) && t != o.GetType())
                    return (Il2CppObjectBase)Activator.CreateInstance(t, o.Pointer);
            }
            catch
            {
            }

            return o;
        }

        static Dictionary<string, Type> _named;

        /// <summary>
        /// The proxy of a game class by its full name, or without the namespace when only one class has the name (OwnData.cs). The index above
        /// knows what is loaded, and apart from Dow4.Data.* that depends on what ran before (the buff classes are in Dow4.Gameplay.Buffs.*): here
        /// every assembly of the game's own code is loaded first. A table of its own, so the copies are walked exactly as without it.
        /// </summary>
        internal static Type Named(string name)
        {
            Index();
            if (_named == null)
            {
                bool Game(string assembly) => assembly.StartsWith("Dow4.", StringComparison.Ordinal) || assembly.StartsWith("KingArt.", StringComparison.Ordinal) || assembly.StartsWith("Assembly-CSharp", StringComparison.Ordinal);
                var have = new HashSet<string>(AppDomain.CurrentDomain.GetAssemblies().Select(a => a.GetName().Name), StringComparer.OrdinalIgnoreCase);
                int loaded = 0;
                foreach (var file in System.IO.Directory.GetFiles(System.IO.Path.Combine(BepInEx.Paths.BepInExRootPath, "interop"), "*.dll"))
                {
                    var n = System.IO.Path.GetFileNameWithoutExtension(file);
                    if (have.Contains(n) || !Game(n)) continue;
                    try
                    {
                        Assembly.Load(new AssemblyName(n));
                        loaded++;
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"own data: {n} not loaded: {e.Message}");
                    }
                }

                _named = new Dictionary<string, Type>(StringComparer.Ordinal);
                var twice = new HashSet<string>(StringComparer.Ordinal);
                foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
                {
                    var own = a.GetName().Name;
                    if (!Game(own)) continue;
                    Type[] ts;
                    try
                    {
                        ts = a.GetTypes();
                    }
                    catch (ReflectionTypeLoadException e)
                    {
                        ts = e.Types;
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"own data: classes of {own} not read: {e.Message}");
                        continue;
                    }

                    foreach (var t in ts)
                    {
                        if (t == null || t.IsNested || t.IsGenericTypeDefinition || !typeof(Il2CppObjectBase).IsAssignableFrom(t)) continue;
                        if (t.Namespace != null) _named[t.FullName] = t;
                        if (!_named.TryAdd(t.Name, t) && _named[t.Name] != t) twice.Add(t.Name);
                    }
                }

                foreach (var n in twice) _named.Remove(n);
                Plugin.Note($"own data: {loaded} more assemblies loaded to find classes by name");
            }

            return name != null && _named.TryGetValue(name, out var found) ? found : null;
        }

        static Type Any(string full)
        {
            Index();
            foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
                if (a.GetType(full, false) is { } t) return t;
            return null;
        }

        /// <summary>The proxy of an enum of the game's.</summary>
        internal static Type Enum(IntPtr cls) => Any(ClassName(cls).Replace('/', '+'));

        internal static bool Nested(string outer, string name) => Any(outer + "+" + name) != null;

        public static string ClassName(IntPtr cls)
        {
            if (cls == IntPtr.Zero) return null;
            var n = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(IL2CPP.il2cpp_class_get_name(cls));
            var ns = System.Runtime.InteropServices.Marshal.PtrToStringAnsi(IL2CPP.il2cpp_class_get_namespace(cls));
            var outer = IL2CPP.il2cpp_class_get_declaring_type(cls);
            if (outer != IntPtr.Zero) return ClassName(outer) + "/" + n;
            // interop puts global-namespace types under Il2Cpp
            return string.IsNullOrEmpty(ns) ? "Il2Cpp" + n : (ns.StartsWith("System", StringComparison.Ordinal) ? "Il2Cpp" + ns : ns) + "." + n;
        }

        static List<PropertyInfo> Fields(Type t)
        {
            if (FieldCache.TryGetValue(t, out var l)) return l;
            l = new List<PropertyInfo>();
            for (var x = t; x != null && x != typeof(Il2CppObjectBase) && x != typeof(Il2CppSystem.Object) && x != UObj && x != typeof(UnityEngine.ScriptableObject); x = x.BaseType)
            {
                foreach (var p in x.GetProperties(BindingFlags.Public | BindingFlags.Instance | BindingFlags.DeclaredOnly))
                {
                    if (p.GetIndexParameters().Length > 0 || p.GetMethod == null || p.SetMethod == null) continue;
                    bool real = false;
                    foreach (var a in p.GetMethod.CustomAttributes)
                        if (a.AttributeType.Name == "CachedScanResultsAttribute")
                            real = true;
                    if (!real) l.Add(p);
                }
            }

            FieldCache[t] = l;
            return l;
        }

        /// <summary>Walk the root (may itself be a UnityEngine.Object) and everything it owns.</summary>
        public static void Walk(Il2CppObjectBase root, Visitor v, string path = "")
        {
            Node(root, v, path, 0, true);
        }

        static void Node(Il2CppObjectBase o, Visitor v, string path, int depth, bool isRoot)
        {
            if (o == null || o.Pointer == IntPtr.Zero || depth > v.MaxDepth) return;
            if (!v.Visited.Add(o.Pointer)) return;
            o = Runtime(o);
            var t = o.GetType();
            if (!isRoot && UObj.IsAssignableFrom(t) && !(v.IntoAssets && typeof(UnityEngine.ScriptableObject).IsAssignableFrom(t))) return;
            v.Object?.Invoke(o);
            foreach (var p in Fields(t))
            {
                object val;
                v.Trace?.Invoke(path + "." + p.Name + " : " + p.PropertyType.Name);
                try
                {
                    val = p.GetValue(o);
                }
                catch
                {
                    continue;
                }

                if (val == null) continue;
                var sub = path + "." + p.Name;
                if (val is string s)
                {
                    v.Seen?.Invoke(sub, s);
                    if (v.Text != null)
                    {
                        var n = v.Text(s);
                        if (!ReferenceEquals(n, s) && n != s)
                        {
                            p.SetValue(o, n);
                            v.Changed++;
                        }
                    }

                    continue;
                }

                if (val is Il2CppStringArray sa)
                {
                    for (int i = 0; i < sa.Length; i++)
                    {
                        var e = sa[i];
                        if (e == null) continue;
                        v.Seen?.Invoke($"{sub}[{i}]", e);
                        if (v.Text == null) continue;
                        var n = v.Text(e);
                        if (n != e)
                        {
                            sa[i] = n;
                            v.Changed++;
                        }
                    }

                    continue;
                }

                if (!(val is Il2CppObjectBase ob))
                {
                    v.Value?.Invoke(sub, val);
                    continue;
                }

                var vt = val.GetType();
                if (UObj.IsAssignableFrom(vt))
                {
                    if (v.Value != null)
                    {
                        string an;
                        try
                        {
                            an = ((UnityEngine.Object)val).name;
                        }
                        catch
                        {
                            an = "?";
                        }

                        v.Value(sub, $"<{vt.Name} {an}>");
                        if (v.IntoAssets && typeof(UnityEngine.ScriptableObject).IsAssignableFrom(vt)) Node(ob, v, sub, depth + 1, false);
                    }

                    if (v.Asset != null)
                    {
                        var u = (UnityEngine.Object)val;
                        var n = v.Asset(u);
                        if (n != null && n.Pointer != u.Pointer)
                        {
                            try
                            {
                                p.SetValue(o, n.TryCastTo(p.PropertyType));
                                v.Changed++;
                            }
                            catch
                            {
                            }
                        }
                    }

                    continue;
                }

                if (vt.IsGenericType && vt.Name.StartsWith("Il2CppReferenceArray", StringComparison.Ordinal))
                {
                    var len = (int)vt.GetProperty("Length").GetValue(val);
                    var item = vt.GetProperty("Item");
                    for (int i = 0; i < len; i++)
                    {
                        var e = item.GetValue(val, new object[] { i }) as Il2CppObjectBase;
                        if (e == null) continue;
                        if (UObj.IsAssignableFrom(e.GetType()))
                        {
                            ListAsset(v, $"{sub}[{i}]", e, depth);
                            if (v.Asset == null) continue;
                            var n = v.Asset((UnityEngine.Object)(object)e);
                            if (n != null && n.Pointer != e.Pointer)
                            {
                                item.SetValue(val, n.TryCastTo(vt.GetGenericArguments()[0]), new object[] { i });
                                v.Changed++;
                            }

                            continue;
                        }

                        Node(e, v, $"{sub}[{i}]", depth + 1, false);
                    }

                    continue;
                }

                if (vt.IsGenericType && vt.Name.StartsWith("Il2CppStructArray", StringComparison.Ordinal)) continue;
                if (vt.IsGenericType && vt.Namespace == "Il2CppSystem.Collections.Generic" && vt.Name.StartsWith("List", StringComparison.Ordinal))
                {
                    var cnt = (int)vt.GetProperty("Count").GetValue(val);
                    var item = vt.GetProperty("Item");
                    var et = vt.GetGenericArguments()[0];
                    for (int i = 0; i < cnt; i++)
                    {
                        var e = item.GetValue(val, new object[] { i });
                        if (e == null) continue;
                        if (e is string es)
                        {
                            v.Seen?.Invoke($"{sub}[{i}]", es);
                            if (v.Text == null) continue;
                            var n = v.Text(es);
                            if (n != es)
                            {
                                item.SetValue(val, n, new object[] { i });
                                v.Changed++;
                            }

                            continue;
                        }

                        if (!(e is Il2CppObjectBase eb)) continue;
                        if (UObj.IsAssignableFrom(e.GetType()))
                        {
                            ListAsset(v, $"{sub}[{i}]", eb, depth);
                            if (v.Asset == null) continue;
                            var n = v.Asset((UnityEngine.Object)e);
                            if (n != null && n.Pointer != eb.Pointer)
                            {
                                item.SetValue(val, n.TryCastTo(et), new object[] { i });
                                v.Changed++;
                            }

                            continue;
                        }

                        Node(eb, v, $"{sub}[{i}]", depth + 1, false);
                    }

                    continue;
                }

                if (vt.IsGenericType) continue; // dictionaries, pools ...: not data we rewrite
                Node(ob, v, sub, depth + 1, false);
            }
        }

        static void ListAsset(Visitor v, string path, Il2CppObjectBase e, int depth)
        {
            if (v.Value == null) return;
            string an;
            try
            {
                an = ((UnityEngine.Object)(object)e).name;
            }
            catch
            {
                an = "?";
            }

            v.Value(path, $"<{e.GetType().Name} {an}>");
            if (v.IntoAssets && e is UnityEngine.ScriptableObject) Node(e, v, path, depth + 1, false);
        }

        static object TryCastTo(this UnityEngine.Object o, Type t)
        {
            if (t.IsInstanceOfType(o)) return o;
            return Activator.CreateInstance(t, o.Pointer);
        }
    }
}
