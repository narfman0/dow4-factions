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
    /// The same way serves an effect in another size (effects.json "hitSize").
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
        }

        sealed class Variant
        {
            public string Guid, Name;
            public Tone Tone;
            public float Size;
            public int Made;
        }

        static readonly Dictionary<string, Variant> ByFake = new Dictionary<string, Variant>(StringComparer.Ordinal);
        static readonly Dictionary<string, AssetReferenceGameObject> Refs = new Dictionary<string, AssetReferenceGameObject>(StringComparer.Ordinal);
        static readonly Dictionary<(IntPtr, string), Material> Materials = new Dictionary<(IntPtr, string), Material>();
        static ResourceLocationMap _map;
        static bool _hooked, _failed;
        static int _notes;

        internal static Tone Parse(string s)
        {
            // "#rrggbb", "#rrggbb whites=0.6 light=1.3"
            var w = s.Split(' ');
            if (!ColorUtility.TryParseHtmlString(w[0], out var c)) throw new Exception("not a colour: " + s);
            var t = new Tone { Key = s };
            Color.RGBToHSV(c, out t.H, out t.S, out _);
            for (int i = 1; i < w.Length; i++)
            {
                var p = w[i].Split('=');
                float v = float.Parse(p[1], System.Globalization.CultureInfo.InvariantCulture);
                if (p[0] == "whites") t.Whites = v;
                else if (p[0] == "light") t.V = v;
                else throw new Exception("not known in a colour: " + w[i]);
            }

            return t;
        }

        /// <summary>The same effect in this colour (null = its own) and size; the effect itself when that cannot be made.</summary>
        internal static AssetReferenceGameObject Of(AssetReferenceGameObject r, Tone tone, float size = 1f)
        {
            var guid = r?.m_AssetGUID;
            if (tone == null && size == 1f || string.IsNullOrEmpty(guid) || _failed) return r;
            var key = guid + "|" + tone?.Key + (size == 1f ? "" : FormattableString.Invariant($"|{size}"));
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
                ByFake[fake] = new Variant { Guid = guid, Name = r.ToString(), Tone = tone, Size = size };
                return Refs[key] = new AssetReferenceGameObject(fake);
            }
            catch (Exception e)
            {
                _failed = !_hooked || _map == null;
                Plugin.Note($"effect colours: {guid} stays as it is: {e.Message}");
                return Refs[key] = r;
            }
        }

        /// <summary>The pool has made one more of an effect.</summary>
        public static void Made(AbstractPooledParticleEffect __result)
        {
            try
            {
                if (__result == null) return;
                var guid = __result.AssetReference?.m_AssetGUID;
                if (guid == null || !ByFake.TryGetValue(guid, out var v)) return;
                v.Made++;
                var done = v.Tone == null ? "" : $" in {v.Tone.Key}: {Paint(__result.gameObject, v.Tone)}";
                if (v.Size != 1f) done += FormattableString.Invariant($"; {v.Size} times the size: {Resize(__result.gameObject, v.Size)}");
                if (v.Made == 1 && _notes++ < 120) Plugin.Note($"effect colours: {__result.gameObject.name}{done}");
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
                if (t.Whites <= 0f || top < 0.5f) return c;   // a core stays white, smoke stays grey
                to = t.S * t.Whites;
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

        static readonly string[] Props = { "_EmissiveColor", "_EmissionColor", "_BaseColor", "_Color", "_Tint", "_TintColor", "_MainColor", "_UnlitColor", "_EmissiveColorLDR", "_Emission_Color", "_Emissive_Color", "_Base_Color" };

        static string Paint(GameObject go, Tone t)
        {
            int start = 0, over = 0, light = 0, mats = 0, graphs = 0;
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

            return $"start colours {start}, over life {over}, lights {light}, materials {mats}, graph colours {graphs}";
        }

        delegate void ReadCurve(ref IntPtr module, out ParticleSystem.MinMaxCurveBlittable value);
        delegate void WriteCurve(ref IntPtr module, ref ParticleSystem.MinMaxCurveBlittable value);
        delegate float ReadNumber(ref IntPtr module);
        delegate void WriteNumber(ref IntPtr module, float value);
        static readonly List<(ReadCurve get, WriteCurve set)> Curves = new List<(ReadCurve, WriteCurve)>();
        static ReadNumber _readRange;
        static WriteNumber _writeRange;
        static bool _sizesAsked;

        static T Engine<T>(string name) where T : Delegate => IL2CPP.il2cpp_resolve_icall(name) == IntPtr.Zero ? null : IL2CPP.ResolveICall<T>(name);

        /// <summary>Particles, the way they fly, the place they come from and their light, so many times as large. Not by the scale of the object: the game sets that at every start.</summary>
        static string Resize(GameObject go, float by)
        {
            const string Main = "UnityEngine.ParticleSystem/MainModule::", Lights = "UnityEngine.ParticleSystem/LightsModule::";
            if (!_sizesAsked)
            {
                _sizesAsked = true;
                foreach (var p in new[] { "startSizeXBlittable", "startSizeYBlittable", "startSizeZBlittable", "startSpeedBlittable" })
                {
                    var get = Engine<ReadCurve>(Main + "get_" + p + "_Injected");
                    var set = Engine<WriteCurve>(Main + "set_" + p + "_Injected");
                    if (get != null && set != null) Curves.Add((get, set));
                }

                _readRange = Engine<ReadNumber>(Lights + "get_rangeMultiplier_Injected");
                _writeRange = Engine<WriteNumber>(Lights + "set_rangeMultiplier_Injected");
                Plugin.Note($"effect sizes: {Curves.Count} of 4 curves can be changed, light {(_writeRange != null ? "too" : "not")}");
            }

            int n = 0, lights = 0;
            foreach (var ps in go.GetComponentsInChildren<ParticleSystem>(true))
            {
                if (ps == null) continue;
                var self = ps.Pointer;
                foreach (var (get, set) in Curves)
                {
                    get(ref self, out var c);
                    c.m_CurveMultiplier *= by;
                    c.m_ConstantMin *= by;
                    c.m_ConstantMax *= by;
                    set(ref self, ref c);
                }

                var shape = ps.shape;
                shape.scale *= by;
                if (_readRange != null && _writeRange != null) _writeRange(ref self, _readRange(ref self) * by);
                n++;
            }

            foreach (var l in go.GetComponentsInChildren<Light>(true))
                if (l != null) { l.range *= by; lights++; }
            return $"{n} particle systems, {lights} lights";
        }

        static readonly string[] GraphProps = { "Color", "ParticleColor", "MainColor", "EmissiveColor", "Emissive Color", "Color01", "Color02", "Color1", "Color2", "BaseColor", "LightColor", "FireColor", "SparksColor" };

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
