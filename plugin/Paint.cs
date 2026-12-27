using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using Assets.Code.ArmyPainter;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Army painter colours on pack models. The game paints its own buildings live: their shader has a picture that says
    /// which parts are primary, secondary and tertiary (_ArmyPainter) and three colours, which ModelInstance.RefreshID
    /// asks from the scheme of the owner's battle slot. A pack model with a .paint file beside its .tyrm
    /// (tools/paint_maps.py) is drawn with a copy of such a building material that shows our pictures, in the colours the
    /// donor under it would get. No scheme, no material or no .paint file: the model keeps its own fixed colours.
    /// </summary>
    internal static class Paint
    {
        internal static bool On = true;
        /// <summary>Test: slot -> scheme name put on the battle slot.</summary>
        internal static readonly Dictionary<int, string> Force = new Dictionary<int, string>();

        static readonly Dictionary<string, Texture2D[]> Pictures = new Dictionary<string, Texture2D[]>();
        static readonly Dictionary<string, Material[]> Made = new Dictionary<string, Material[]>();
        static readonly HashSet<string> Said = new HashSet<string>();
        static readonly string[] Names = { "albedo", "army", "metal", "smooth", "occlusion", "glow" };
        static readonly string[] Slots = { "_Albedo", "_ArmyPainter", "_Metallic", "_Smoothness", "_Ambient_Occlusion", "_Emission" };
        static Material _building;
        static float _next;
        static bool _listed;

        static void Once(string key, string line)
        {
            if (Said.Add(key)) Plugin.Note("paint: " + line);
        }

        /// <summary>The painted materials for a model on this donor, or null: use the model's own.</summary>
        public static Material[] For(TyrModel m, GameObject donor, int slot)
        {
            if (!On || m.PaintFile == null || m.Materials == null) return null;
            try
            {
                var mi = donor.GetComponent<KingArt.Dow.Pool.ModelInstance>();
                if (mi == null)
                {
                    Once("mi" + m.Name, $"{m.Name}: {donor.name} has no ModelInstance");
                    return null;
                }

                if (!ArmyPainterSimpleColors.TryGet(mi.SchemeID, true, out var c))
                {
                    Once("sc" + m.Name + slot, $"{m.Name}: no scheme colours for slot {slot} ({mi.SchemeID.ToString()})");
                    return null;
                }

                List(slot);
                var key = $"{m.Name}|{Hex(c.Primary)}{Hex(c.Secondary)}{Hex(c.Tertiary)}";
                if (Made.TryGetValue(key, out var mats) && mats[0] != null) return mats;
                var like = Building(donor);
                if (like == null) return null; // none in memory yet; the next donor asks again
                var p = Load(m);
                var mat = new Material(like) { name = "fac_painted_" + m.Name, hideFlags = HideFlags.DontUnloadUnusedAsset };
                for (int i = 0; i < Slots.Length; i++)
                    if (mat.HasProperty(Slots[i])) mat.SetTexture(Slots[i], p[i] != null ? p[i] : Texture2D.blackTexture);
                var normal = m.NormalPicture();
                if (normal != null && mat.HasProperty("_Normal")) mat.SetTexture("_Normal", normal);
                Set(mat, "_Enable_Army_Colors", 1f);
                Set(mat, "_Dissolve", 0f);
                Set(mat, "_Highlight_Emission_Intensity", 0f);
                Set(mat, "_Glyph_Emission_Intensity", 0f);
                c.Apply(mat);
                mats = new Material[m.Materials.Length];
                for (int i = 0; i < mats.Length; i++) mats[i] = mat;
                Made[key] = mats;
                Plugin.Note($"paint: {m.Name} slot {slot} scheme {mi.SchemeID.ToString()}: primary {Hex(c.Primary)} secondary {Hex(c.Secondary)} tertiary {Hex(c.Tertiary)}, shader '{like.shader.name}' of '{like.name}', keywords [{string.Join(" ", like.shaderKeywords)}]");
                return mats;
            }
            catch (Exception e)
            {
                Once("ex" + m.Name, $"{m.Name}: {e}");
                return null;
            }
        }

        static void Set(Material m, string k, float v)
        {
            if (m.HasProperty(k)) m.SetFloat(k, v);
        }

        static string Hex(Color c) => ColorUtility.ToHtmlStringRGB(c) + " ";

        static bool Usable(Material m)
        {
            if (m == null || m.shader == null) return false;
            foreach (var k in new[] { "_ArmyPainter", "_Albedo", "_Normal", "_Metallic", "_Smoothness", "_Color_Primary", "_Enable_Army_Colors" })
                if (!m.HasProperty(k)) return false;
            // still, whole buildings only: no texture-driven animation, no burning or half-built state
            return m.IsKeywordEnabled("_VERTEXANIMATION_NONE") && m.IsKeywordEnabled("_MODEL_STATE_A") && m.IsKeywordEnabled("_LEGACYPACKINGMODE")
                   && !m.IsKeywordEnabled("_ALPHATEST_ON") && m.GetTexture("_ArmyPainter") != null
                   && !(m.HasProperty("_SurfaceType") && m.GetFloat("_SurfaceType") > 0f);
        }

        /// <summary>A stock building's material: the donor's own when it is one, else any in memory.</summary>
        static Material Building(GameObject donor)
        {
            if (_building != null) return _building;
            foreach (var r in donor.GetComponentsInChildren<Renderer>(true))
                foreach (var m in r.sharedMaterials)
                    if (Usable(m)) return Keep(m);
            if (Time.realtimeSinceStartup < _next) return null;
            _next = Time.realtimeSinceStartup + 5f;
            foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppInterop.Runtime.Il2CppType.Of<Material>()))
            {
                var m = o.TryCast<Material>();
                if (Usable(m)) return Keep(m);
            }

            Once("none", "no building material in memory yet");
            return null;
        }

        static Material Keep(Material m) => _building = new Material(m) { name = m.name, hideFlags = HideFlags.DontUnloadUnusedAsset };

        static Texture2D[] Load(TyrModel m)
        {
            if (Pictures.TryGetValue(m.PaintFile, out var p) && p[0] != null) return p;
            p = new Texture2D[Names.Length];
            using (var fs = File.OpenRead(m.PaintFile))
            using (var gz = new GZipStream(fs, CompressionMode.Decompress))
            using (var ms = new MemoryStream())
            {
                gz.CopyTo(ms);
                ms.Position = 0;
                var r = new BinaryReader(ms);
                if (Encoding.ASCII.GetString(r.ReadBytes(4)) != "PANT") throw new InvalidDataException("not a paint file");
                int n = (int)r.ReadUInt32();
                for (int i = 0; i < n; i++)
                {
                    var name = Encoding.UTF8.GetString(r.ReadBytes(r.ReadUInt16()));
                    var b = r.ReadBytes((int)r.ReadUInt32());
                    int at = Array.IndexOf(Names, name);
                    if (at < 0) continue;
                    // colour pictures go through the sRGB curve, the others are numbers
                    var t = TyrModel.Picture(b, !(name == "albedo" || name == "glow"));
                    t.name = "fac_paint_" + m.Name + "_" + name;
                    t.wrapMode = TextureWrapMode.Repeat;
                    t.anisoLevel = 4;
                    t.hideFlags = HideFlags.DontUnloadUnusedAsset;
                    p[at] = t;
                }
            }

            return Pictures[m.PaintFile] = p;
        }

        /// <summary>Test: the schemes the game knows for the slot's faction, by name.</summary>
        static void List(int slot)
        {
            if (_listed || !Plugin.CensusOn) return;
            _listed = true;
            try
            {
                var s = IArmyPainterSchemeService.Instance.TryCast<ArmyPainterSchemeService>();
                if (s == null) return;
                foreach (var d in s._builtInSchemes)
                    Plugin.Note($"paint: scheme '{d.Identifier}' {d.Faction} based on '{d.BasedOnScheme}'");
            }
            catch (Exception e)
            {
                Plugin.Note("paint: schemes not listed: " + e.Message);
            }
        }
    }
}
