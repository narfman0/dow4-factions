using System;
using System.Collections.Generic;
using System.Security.Cryptography;
using System.Text;
using HarmonyLib;
using Il2CppInterop.Runtime;
using KingArt.VFX.Pooling;
using UnityEngine;
using UnityEngine.AddressableAssets;
using UnityEngine.AddressableAssets.ResourceLocators;

namespace DoW4Factions
{
    /// <summary>
    /// One of the game's particle effects in another colour (effects.json "colour"), without a file of our own and without touching the effect
    /// the stock factions use. The game keeps one pool per asset id. A colour gets an id of its own that the asset system is told to answer with the
    /// same effect: so the coloured ones fill a pool of their own, and each is coloured once, when the pool makes it (InstanceHandler.ExtractInstance),
    /// not at every shot.
    /// The same way serves an effect in another size (effects.json "hitSize") or form ("form": how many, how fast, how long, how thick).
    /// What carries a hue takes the wanted one and keeps its brightness: start colours, colours over the life of a particle, lights and the colours of
    /// materials. White cores and black smoke stay. A hue painted into a picture (most flames) cannot be reached this way.
    /// </summary>
    internal static class EffectColour
    {
        internal sealed class Tone
        {
            public string Key;
            public float H, S;
            /// <summary>Brighter or darker than the effect was; whites are coloured too from this share on (0 = never).</summary>
            public float V = 1f, Whites;
            /// <summary>The same for greys: smoke and steam are drawn in grey and keep it without this, whatever colour they are given.</summary>
            public float Greys;
        }

        sealed class Variant
        {
            public string Guid, Name;
            public Tone Tone;
            public Form Form;
            public int Made;
        }

        /// <summary>How the particles of an effect are made otherwise than the game does: so many times the size, the speed, the time they live, how many come, how bright and how thick they are; light = the light they throw on the ground, 0 = none (its colour is the game's, whatever colour the effect takes).</summary>
        internal sealed class Form
        {
            public string Key;
            public float Size = 1f, Speed = 1f, Life = 1f, Rate = 1f, Grey = 1f, Alpha = 1f, Light = 1f;
            /// <summary>They stay where they were made when the model moves on.</summary>
            public bool Trail;
            /// <summary>It gathers from nothing: most of the game's smokes start as if they had been there all along, and are there in one picture.</summary>
            public bool Gather;

            /// <summary>Everything about it so many times as large: also how fast it flies apart.</summary>
            internal static Form Scale(float by) => by == 1f ? null : new Form { Key = FormattableString.Invariant($"{by}"), Size = by, Speed = by };

            /// <summary>"size=0.6 speed=1.5 life=1.3 rate=0.5 grey=2 alpha=0.8 trail gather"</summary>
            internal static Form Parse(string s)
            {
                var f = new Form { Key = s };
                foreach (var w in s.Split(' ', StringSplitOptions.RemoveEmptyEntries))
                {
                    if (w == "trail") { f.Trail = true; continue; }
                    if (w == "gather") { f.Gather = true; continue; }
                    var p = w.Split('=');
                    float v = p.Length == 2 ? float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture) : throw new Exception("not known in a form: " + w);
                    switch (p[0])
                    {
                        case "size": f.Size = v; break;
                        case "speed": f.Speed = v; break;
                        case "life": f.Life = v; break;
                        case "rate": f.Rate = v; break;
                        case "grey": f.Grey = v; break;
                        case "alpha": f.Alpha = v; break;
                        case "light": f.Light = v; break;
                        default: throw new Exception("not known in a form: " + w);
                    }
                }

                return f;
            }
        }

        static readonly Dictionary<string, Variant> ByFake = new Dictionary<string, Variant>(StringComparer.Ordinal);
        static readonly Dictionary<string, AssetReferenceGameObject> Refs = new Dictionary<string, AssetReferenceGameObject>(StringComparer.Ordinal);
        static readonly Dictionary<(IntPtr, string), Material> Materials = new Dictionary<(IntPtr, string), Material>();
        static ResourceLocationMap _map;
        static bool _hooked, _failed;
        static int _notes;

        internal static Tone Parse(string s)
        {
            // "#rrggbb", "#rrggbb whites=0.6 light=1.3", smoke: "#rrggbb greys=1"
            var w = s.Split(' ');
            if (!ColorUtility.TryParseHtmlString(w[0], out var c)) throw new Exception("not a colour: " + s);
            var t = new Tone { Key = s };
            Color.RGBToHSV(c, out t.H, out t.S, out _);
            for (int i = 1; i < w.Length; i++)
            {
                var p = w[i].Split('=');
                float v = float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture);
                if (p[0] == "whites") t.Whites = v;
                else if (p[0] == "greys") t.Greys = v;
                else if (p[0] == "light") t.V = v;
                else throw new Exception("not known in a colour: " + w[i]);
            }

            return t;
        }

        /// <summary>The same effect in this colour (null = its own) and size; the effect itself when that cannot be made.</summary>
        internal static AssetReferenceGameObject Of(AssetReferenceGameObject r, Tone tone, float size = 1f) => Of(r, tone, Form.Scale(size));

        internal static AssetReferenceGameObject Of(AssetReferenceGameObject r, Tone tone, Form form)
        {
            var guid = r?.m_AssetGUID;
            if (tone == null && form == null || string.IsNullOrEmpty(guid) || _failed) return r;
            var key = guid + "|" + tone?.Key + (form == null ? "" : "|" + form.Key);
            if (Refs.TryGetValue(key, out var had)) return had;
            try
            {
                if (!_hooked)
                {
                    _hooked = true;
                    new Harmony(Plugin.Id + ".colour").Patch(AccessTools.Method(typeof(ParticleEffectPoolVFX.ParticleEffectInstanceHandlerVFX), "ExtractInstance"),
                        postfix: new HarmonyMethod(typeof(EffectColour), nameof(Made)));
                    _map = new ResourceLocationMap("dow4factions.colours", 64);
                    Addressables.AddResourceLocator(_map.Cast<IResourceLocator>());
                    Plugin.Note("effect colours: hooked ParticleEffectInstanceHandlerVFX.ExtractInstance");
                }

                var places = Addressables.LoadResourceLocationsAsync((Il2CppSystem.Object)(Il2CppSystem.String)guid, Il2CppType.Of<GameObject>()).WaitForCompletion();
                string fake = Convert.ToHexString(MD5.HashData(Encoding.UTF8.GetBytes(key))).ToLowerInvariant();
                _map.Add((Il2CppSystem.Object)(Il2CppSystem.String)fake, places);
                ByFake[fake] = new Variant { Guid = guid, Name = r.ToString(), Tone = tone, Form = form };
                return Refs[key] = new AssetReferenceGameObject(fake);
            }
            catch (Exception e)
            {
                _failed = !_hooked || _map == null;
                Plugin.Note($"effect colours: {guid} stays as it is: {e.Message}");
                return Refs[key] = r;
            }
        }

        /// <summary>How many of our coloured effects the pools have made, and the time the painting took.</summary>
        internal static int MadeCount;
        internal static double MadeMs;

        /// <summary>The pool has made one more of an effect.</summary>
        public static void Made(AbstractPooledParticleEffect __result)
        {
            long from = System.Diagnostics.Stopwatch.GetTimestamp();
            try
            {
                if (__result == null) return;
                var guid = __result.AssetReference?.m_AssetGUID;
                if (guid == null || !ByFake.TryGetValue(guid, out var v)) return;
                v.Made++;
                var done = v.Tone == null ? "" : $" in {v.Tone.Key}: {Paint(__result.gameObject, v.Tone)}";
                if (v.Form != null) done += $"; made {v.Form.Key}: {Reform(__result.gameObject, v.Form)}";
                if (v.Made == 1 && _notes++ < 120) Plugin.Note($"effect colours: {__result.gameObject.name}{done}");
                MadeCount++;
                MadeMs += (System.Diagnostics.Stopwatch.GetTimestamp() - from) * 1000.0 / System.Diagnostics.Stopwatch.Frequency;
            }
            catch (Exception e)
            {
                if (_notes++ < 130) Plugin.Note("effect colours: " + e.Message);
            }
        }

        static Color Turn(Color c, Tone t, ref int n)
        {
            float top = Mathf.Max(c.r, Mathf.Max(c.g, c.b));
            if (top < 0.02f) return c;
            Color.RGBToHSV(new Color(c.r / top, c.g / top, c.b / top), out _, out float s, out _);
            float to;
            if (s < 0.15f)
            {
                float share = t.Greys > 0f ? t.Greys : top < 0.5f ? 0f : t.Whites;
                if (share <= 0f) return c;   // a core stays white, smoke stays grey
                to = t.S * share;
            }
            else to = Mathf.Clamp01(s * t.S / 0.9f);

            n++;
            var r = Color.HSVToRGB(t.H, to, 1f) * (top * t.V);
            r.a = c.a;
            return r;
        }

        static Gradient Turn(Gradient g, Tone t, ref int n)
        {
            var k = g.colorKeys;
            int was = n;
            for (int i = 0; i < k.Length; i++)
            {
                var x = k[i];
                x.color = Turn(x.color, t, ref n);
                k[i] = x;
            }

            if (n == was) return g;
            var r = new Gradient();
            r.SetKeys(k, g.alphaKeys);
            r.mode = g.mode;
            return r;
        }

        static bool Turn(ref ParticleSystem.MinMaxGradientBlittable b, Tone t, ref int n, List<Gradient> keep)
        {
            int was = n;
            b.m_ColorMin = Turn(b.m_ColorMin, t, ref n);
            b.m_ColorMax = Turn(b.m_ColorMax, t, ref n);
            if (b.m_GradientMax != IntPtr.Zero) b.m_GradientMax = TurnNative(b.m_GradientMax, t, ref n, keep);
            if (b.m_GradientMin != IntPtr.Zero) b.m_GradientMin = TurnNative(b.m_GradientMin, t, ref n, keep);
            return n != was;
        }

        static IntPtr TurnNative(IntPtr g, Tone t, ref int n, List<Gradient> keep)
        {
            var m = Gradient.BindingsMarshaller.ConvertToManaged(g);
            if (m == null) return g;
            var r = Turn(m, t, ref n);
            keep.Add(r);
            return Gradient.BindingsMarshaller.ConvertToNative(r);
        }

        delegate void Read(ref IntPtr module, out ParticleSystem.MinMaxGradientBlittable value);
        delegate void Write(ref IntPtr module, ref ParticleSystem.MinMaxGradientBlittable value);
        static Read _readOver;
        static Write _writeOver;
        static bool _overAsked;

        /// <summary>Colour over the life of a particle: the game's own code never asks for it, so the interop has no method; the engine has.</summary>
        static bool Over()
        {
            if (!_overAsked)
            {
                _overAsked = true;
                const string At = "UnityEngine.ParticleSystem/ColorOverLifetimeModule::";
                if (IL2CPP.il2cpp_resolve_icall(At + "get_colorBlittable_Injected") != IntPtr.Zero && IL2CPP.il2cpp_resolve_icall(At + "set_colorBlittable_Injected") != IntPtr.Zero)
                {
                    _readOver = IL2CPP.ResolveICall<Read>(At + "get_colorBlittable_Injected");
                    _writeOver = IL2CPP.ResolveICall<Write>(At + "set_colorBlittable_Injected");
                }

                Plugin.Note("effect colours: colours over a particle's life " + (_readOver != null ? "can be changed" : "cannot be reached, they stay"));
            }

            return _readOver != null;
        }

        delegate int CustomMode(ref IntPtr module, int stream);
        delegate void ReadCustom(ref IntPtr module, int stream, out ParticleSystem.MinMaxGradientBlittable value);
        delegate void WriteCustom(ref IntPtr module, int stream, ref ParticleSystem.MinMaxGradientBlittable value);
        static CustomMode _customMode;
        static ReadCustom _readCustom;
        static WriteCustom _writeCustom;
        static bool _customAsked;

        static bool Custom()
        {
            if (!_customAsked)
            {
                _customAsked = true;
                const string At = "UnityEngine.ParticleSystem/CustomDataModule::";
                var mode = Engine<CustomMode>(At + "GetMode");
                _readCustom = Engine<ReadCustom>(At + "GetColorInternal_Injected");
                _writeCustom = Engine<WriteCustom>(At + "SetColorInternal_Injected");
                if (_readCustom != null && _writeCustom != null) _customMode = mode;
                Plugin.Note("effect colours: flames " + (_customMode != null ? "can be changed" : "cannot be reached, they stay"));
            }

            return _customMode != null;
        }

        static readonly string[] Props = { "_EmissiveColor", "_EmissionColor", "_BaseColor", "_Color", "_Tint", "_TintColor", "_MainColor", "_SecondColor", "_UnlitColor", "_EmissiveColorLDR", "_Emission_Color", "_Emissive_Color", "_Base_Color" };

        static string Paint(GameObject go, Tone t)
        {
            int start = 0, over = 0, custom = 0, light = 0, mats = 0, graphs = 0;
            var keep = new List<Gradient>();
            foreach (var ps in go.GetComponentsInChildren<ParticleSystem>(true))
            {
                if (ps == null) continue;
                var main = ps.main;
                var b = main.startColorBlittable;
                if (Turn(ref b, t, ref start, keep)) main.startColorBlittable = b;
                if (Over())
                {
                    var self = ps.Pointer;
                    _readOver(ref self, out var o);
                    if (Turn(ref o, t, ref over, keep)) _writeOver(ref self, ref o);
                }

                if (Custom())
                {
                    // flames: the hue is not in the picture but in the numbers each particle hands its shader
                    var self = ps.Pointer;
                    for (int s = 0; s < 2; s++)
                    {
                        if (_customMode(ref self, s) != 2) continue;
                        _readCustom(ref self, s, out var c);
                        if (Turn(ref c, t, ref custom, keep)) _writeCustom(ref self, s, ref c);
                    }
                }
            }

            foreach (var l in go.GetComponentsInChildren<Light>(true)) if (l != null) l.color = Turn(l.color, t, ref light);
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
            {
                if (r == null) continue;
                var l = r.sharedMaterials;
                bool any = false;
                for (int i = 0; i < l.Length; i++)
                {
                    if (l[i] == null) continue;
                    var m = Of(l[i], t, ref mats);
                    if (m.Pointer == l[i].Pointer) continue;
                    l[i] = m;
                    any = true;
                }

                if (any) r.sharedMaterials = l;
            }

            foreach (var v in go.GetComponentsInChildren<UnityEngine.VFX.VisualEffect>(true))
            {
                if (v == null) continue;
                foreach (var p in GraphProps)
                {
                    int id = Shader.PropertyToID(p);
                    if (v.HasVector4(id))
                    {
                        var c = v.GetVector4(id);
                        int was = graphs;
                        var x = Turn(new Color(c.x, c.y, c.z, c.w), t, ref graphs);
                        if (graphs != was) v.SetVector4(id, new Vector4(x.r, x.g, x.b, x.a));
                    }
                }
            }

            return $"start colours {start}, over life {over}, flames {custom}, lights {light}, materials {mats}, graph colours {graphs}";
        }

        delegate void ReadCurve(ref IntPtr module, out ParticleSystem.MinMaxCurveBlittable value);
        delegate void WriteCurve(ref IntPtr module, ref ParticleSystem.MinMaxCurveBlittable value);
        delegate float ReadNumber(ref IntPtr module);
        delegate void WriteNumber(ref IntPtr module, float value);
        static readonly Dictionary<string, (ReadCurve get, WriteCurve set)> Curves = new Dictionary<string, (ReadCurve, WriteCurve)>();
        static ReadNumber _readRange;
        static WriteNumber _writeRange;
        static ReadNumber _readBright;
        static WriteNumber _writeBright;
        delegate byte ReadFlag(ref IntPtr module);
        delegate void WriteFlag(ref IntPtr module, byte value);
        static ReadFlag _readShines;
        static WriteFlag _writeShines, _setPrewarm;
        static bool _formsAsked;

        static T Engine<T>(string name) where T : Delegate => IL2CPP.il2cpp_resolve_icall(name) == IntPtr.Zero ? null : IL2CPP.ResolveICall<T>(name);

        static void Times(ref IntPtr system, string curve, float by)
        {
            if (by == 1f || !Curves.TryGetValue(curve, out var f)) return;
            f.get(ref system, out var c);
            c.m_CurveMultiplier *= by;
            c.m_ConstantMin *= by;
            c.m_ConstantMax *= by;
            f.set(ref system, ref c);
        }

        /// <summary>The lights of a particle system on or off: they are no Light in the scene, and go on shining when the particles are not drawn. True = it was the other way.</summary>
        internal static bool Shine(ParticleSystem ps, bool on)
        {
            Ask();
            if (ps == null || _readShines == null || _writeShines == null) return false;
            var self = ps.Pointer;
            if (_readShines(ref self) != 0 == on) return false;
            _writeShines(ref self, on ? (byte)1 : (byte)0);
            return true;
        }

        /// <summary>So many times the particles a second.</summary>
        internal static void Rate(GameObject go, float by)
        {
            Ask();
            foreach (var ps in go.GetComponentsInChildren<ParticleSystem>(true))
            {
                if (ps == null) continue;
                var self = ps.Pointer;
                Times(ref self, "rateOverTimeBlittable", by);
            }
        }

        /// <summary>Particles, the way they fly, the place they come from and their light. Not by the scale of the object: the game sets that at every start.</summary>
        static string Reform(GameObject go, Form f)
        {
            Ask();
            int n = 0, lights = 0, graphs = 0;
            foreach (var ps in go.GetComponentsInChildren<ParticleSystem>(true))
            {
                if (ps == null) continue;
                var self = ps.Pointer;
                foreach (var axis in new[] { "startSizeXBlittable", "startSizeYBlittable", "startSizeZBlittable" }) Times(ref self, axis, f.Size);
                Times(ref self, "startSpeedBlittable", f.Speed);
                Times(ref self, "startLifetimeBlittable", f.Life);
                Times(ref self, "rateOverTimeBlittable", f.Rate);
                if (f.Gather)
                    _setPrewarm?.Invoke(ref self, 0);

                if (f.Trail)
                {
                    var main = ps.main;
                    main.simulationSpace = ParticleSystemSimulationSpace.World;
                }

                if (f.Grey != 1f || f.Alpha != 1f)
                {
                    var main = ps.main;
                    var b = main.startColorBlittable;
                    if (b.m_GradientMax == IntPtr.Zero)
                    {
                        b.m_ColorMin = Shade(b.m_ColorMin, f);
                        b.m_ColorMax = Shade(b.m_ColorMax, f);
                        main.startColorBlittable = b;
                    }
                }

                if (f.Size != 1f)
                {
                    var shape = ps.shape;
                    shape.scale *= f.Size;
                    if (_readRange != null && _writeRange != null) _writeRange(ref self, _readRange(ref self) * f.Size);
                }

                if (f.Light == 0f)
                {
                    // off, not dark: a light of no brightness still costs its time
                    if (_readShines != null && _writeShines != null && _readShines(ref self) != 0) { _writeShines(ref self, 0); lights++; }
                }
                else if (f.Light != 1f && _readBright != null && _writeBright != null)
                {
                    _writeBright(ref self, _readBright(ref self) * f.Light);
                    lights++;
                }

                n++;
            }

            foreach (var v in go.GetComponentsInChildren<UnityEngine.VFX.VisualEffect>(true))
            {
                if (v == null) continue;
                void Pair(string name, float by) { if (by != 1f && v.HasVector2(name)) { v.SetVector2(name, v.GetVector2(name) * by); graphs++; } }
                Pair("Smoke_Size", f.Size);
                Pair("Smoke_Velocity", f.Speed);
                Pair("Smoke_Lifetime", f.Life);
                if (f.Rate != 1f && v.HasFloat("Smoke_Count")) { v.SetFloat("Smoke_Count", v.GetFloat("Smoke_Count") * f.Rate); graphs++; }
            }

            if (f.Size != 1f || f.Light != 1f)
                foreach (var l in go.GetComponentsInChildren<Light>(true))
                {
                    if (l == null) continue;
                    l.range *= f.Size;
                    if (f.Light == 0f) l.enabled = false;
                    else l.intensity *= f.Light;
                    lights++;
                }

            return $"{n} particle systems, {lights} lights" + (graphs > 0 ? $", {graphs} settings of a graph" : "");
        }

        static void Ask()
        {
            const string Main = "UnityEngine.ParticleSystem/MainModule::", Emission = "UnityEngine.ParticleSystem/EmissionModule::", Lights = "UnityEngine.ParticleSystem/LightsModule::";
            if (!_formsAsked)
            {
                _formsAsked = true;
                foreach (var p in new[] { Main + "startSizeXBlittable", Main + "startSizeYBlittable", Main + "startSizeZBlittable", Main + "startSpeedBlittable", Main + "startLifetimeBlittable", Emission + "rateOverTimeBlittable" })
                {
                    int at = p.LastIndexOf(':') + 1;
                    var get = Engine<ReadCurve>(p.Substring(0, at) + "get_" + p.Substring(at) + "_Injected");
                    var set = Engine<WriteCurve>(p.Substring(0, at) + "set_" + p.Substring(at) + "_Injected");
                    if (get != null && set != null) Curves[p.Substring(at)] = (get, set);
                }

                _readRange = Engine<ReadNumber>(Lights + "get_rangeMultiplier");
                _writeRange = Engine<WriteNumber>(Lights + "set_rangeMultiplier");
                _readBright = Engine<ReadNumber>(Lights + "get_intensityMultiplier");
                _writeBright = Engine<WriteNumber>(Lights + "set_intensityMultiplier");
                _readShines = Engine<ReadFlag>(Lights + "get_enabled");
                _writeShines = Engine<WriteFlag>(Lights + "set_enabled");
                _setPrewarm = Engine<WriteFlag>(Main + "set_prewarm_Injected") ?? Engine<WriteFlag>(Main + "set_prewarm");
                Plugin.Note($"effect forms: {Curves.Count} of 6 curves can be changed, light {(_writeRange != null ? "too" : "not")}, light off {(_writeShines != null ? "too" : "not")}, gather {(_setPrewarm != null ? "too" : "not")}");
            }
        }

        static Color Shade(Color c, Form f) => new Color(c.r * f.Grey, c.g * f.Grey, c.b * f.Grey, Mathf.Clamp01(c.a * f.Alpha));

        static readonly string[] GraphProps = { "Main_Color", "Color", "ParticleColor", "MainColor", "EmissiveColor", "Emissive Color", "Color01", "Color02", "Color1", "Color2", "BaseColor", "LightColor", "FireColor", "SparksColor" };

        static Material Of(Material m, Tone t, ref int n)
        {
            var key = (m.Pointer, t.Key);
            if (Materials.TryGetValue(key, out var had) && had != null) { if (had.Pointer != m.Pointer) n++; return had; }
            Material r = null;
            foreach (var p in Props)
            {
                if (!m.HasProperty(p)) continue;
                int c = 0;
                Color was;
                try { was = m.GetColor(p); } catch { continue; }
                var now = Turn(was, t, ref c);
                if (c == 0) continue;
                if (r == null)
                {
                    r = UnityEngine.Object.Instantiate(m);
                    r.hideFlags = HideFlags.HideAndDontSave;
                }

                r.SetColor(p, now);
            }

            if (r != null) n++;
            return Materials[key] = r ?? m;
        }

        internal static string Status() => ByFake.Count == 0 ? "" : $"{ByFake.Count} effects in a colour of their own";
    }
}
