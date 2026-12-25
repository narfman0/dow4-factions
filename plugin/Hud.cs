using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.UI;

namespace DoW4Factions
{
    /// <summary>pack.json "hud": how the donor's in-game HUD is recoloured while the local player plays the pack.</summary>
    internal sealed class HudSkin
    {
        public string Root;                 // HUD object of the donor (InGameHud, InGameHud_ORK, InGameHud_ADM, InGameHud_NEC)
        public string[] Sprites = { };      // sprite / texture name prefixes that belong to the donor's skin
        public float FromLo, FromHi;        // hue band (degrees) of the donor's signature colour
        public float To;                    // hue it becomes
        public float Sat = 0.85f, Val = 0.8f;

        public static string DefaultRoot(KingArt.BattleLib.Config.Faction donor)
        {
            switch (donor)
            {
                case KingArt.BattleLib.Config.Faction.Ork: return "InGameHud_ORK";
                case KingArt.BattleLib.Config.Faction.AdeptusMechanicus: return "InGameHud_ADM";
                case KingArt.BattleLib.Config.Faction.Necron: return "InGameHud_NEC";
            }

            return "InGameHud";
        }
    }

    /// <summary>
    /// Pack HUD: the game's own HUD sprites of the donor faction, hue-shifted in memory to the pack's colour (same rect,
    /// pivot, 9-slice border and pixels-per-unit, so sliced and filled images keep working). A prepared picture
    /// packs/&lt;id&gt;/hud/&lt;sprite name&gt;.png wins over the recolour. With Census on and no "hud" block, the sprite and
    /// texture names under the donor's HUD are only logged (what a "hud" block needs to name).
    /// </summary>
    internal static class Hud
    {
        static readonly Dictionary<string, Sprite> Mine = new Dictionary<string, Sprite>(StringComparer.Ordinal);
        static readonly HashSet<string> Missing = new HashSet<string>(StringComparer.Ordinal);
        static readonly HashSet<IntPtr> OurSprites = new HashSet<IntPtr>();
        static readonly HashSet<IntPtr> OurTextures = new HashSet<IntPtr>();
        static readonly Dictionary<string, Texture2D> RawDone = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
        static readonly Dictionary<IntPtr, Texture2D> Atlases = new Dictionary<IntPtr, Texture2D>();
        static readonly HashSet<string> Seen = new HashSet<string>(StringComparer.Ordinal);
        /// <summary>Census: how many distinct sprite and texture names are logged ("hud sprite" / "hud raw" lines).</summary>
        const int SeenMax = 1500;
        static GameObject _root;
        static float _next, _t;
        internal static int Swapped, Recolored, Tinted;

        static bool InBand(HudSkin k, float hueDeg) =>
            k.FromLo <= k.FromHi ? hueDeg > k.FromLo && hueDeg < k.FromHi : hueDeg > k.FromLo || hueDeg < k.FromHi;

        static Color Shift(HudSkin k, Color c, float val)
        {
            Color.RGBToHSV(c, out var h, out var s, out var v);
            if (!(s > 0.25f && InBand(k, h * 360f))) return c;
            var o = Color.HSVToRGB(k.To / 360f, Mathf.Min(1f, s * k.Sat), v * val);
            return new Color(o.r, o.g, o.b, c.a);
        }

        static Texture2D ReadBack(Texture t)
        {
            var rt = RenderTexture.GetTemporary(t.width, t.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
            var prev = RenderTexture.active;
            Graphics.Blit(t, rt);
            RenderTexture.active = rt;
            var tex = new Texture2D(t.width, t.height, TextureFormat.RGBA32, false) { hideFlags = HideFlags.DontUnloadUnusedAsset };
            tex.ReadPixels(new Rect(0, 0, t.width, t.height), 0, 0);
            tex.Apply(false);
            RenderTexture.active = prev;
            RenderTexture.ReleaseTemporary(rt);
            return tex;
        }

        static Texture2D RecolorWhole(HudSkin k, Texture t, string id)
        {
            try
            {
                var tex = ReadBack(t);
                tex.name = id + "_" + t.name;
                var px = tex.GetPixels();
                for (int i = 0; i < px.Length; i++) px[i] = Shift(k, px[i], k.Val);
                tex.SetPixels(px);
                tex.Apply(false);
                return tex;
            }
            catch (Exception e)
            {
                Plugin.Note($"hud raw recolor {t.name}: {e.Message}");
                return null;
            }
        }

        /// <summary>The sprite's pixels (GPU read-back of its atlas), the donor's colour band turned into the pack's.</summary>
        static Texture2D Recolor(HudSkin k, Sprite sp, string name, string id)
        {
            try
            {
                var src = sp.texture;
                if (src == null) return null;
                if (!Atlases.TryGetValue(src.Pointer, out var atlas) || atlas == null)
                {
                    atlas = ReadBack(src);
                    Atlases[src.Pointer] = atlas;
                }

                var r = sp.textureRect;
                int x = Mathf.RoundToInt(r.x), y = Mathf.RoundToInt(r.y), w = Mathf.RoundToInt(r.width), h = Mathf.RoundToInt(r.height);
                if (w <= 0 || h <= 0) return null;
                var px = atlas.GetPixels(x, y, w, h);
                for (int i = 0; i < px.Length; i++) px[i] = Shift(k, px[i], k.Val);
                var tex = new Texture2D(w, h, TextureFormat.RGBA32, false) { name = id + "_hud_" + name, hideFlags = HideFlags.DontUnloadUnusedAsset };
                tex.SetPixels(px);
                tex.Apply(false);
                return tex;
            }
            catch (Exception e)
            {
                Plugin.Note($"hud recolor {name}: {e.Message}");
                return null;
            }
        }

        public static void Tick(float dt)
        {
            if (Lobby.CurrentGame == null)
            {
                _root = null;
                _t = 0;
                _next = 0;
                return;
            }

            _t += dt;
            if (_t < _next) return;
            _next = _t + (_t < 120f ? 1f : 4f);
            var pack = Packs.Local;
            if (pack == null || (pack.Hud == null && !Plugin.CensusOn)) return;
            try
            {
                Scan(pack);
            }
            catch (Exception e)
            {
                Plugin.Note("hud: " + e.Message);
                _next = _t + 30f;
            }
        }

        static bool Named(HudSkin k, string name)
        {
            if (name == null) return false;
            foreach (var p in k.Sprites)
                if (name.IndexOf(p, StringComparison.OrdinalIgnoreCase) >= 0) return true;
            return false;
        }

        static void Scan(Pack pack)
        {
            var k = pack.Hud;
            if (_root == null)
            {
                var hud = GameObject.Find(k?.Root ?? HudSkin.DefaultRoot(pack.Donor));
                // the whole in-game HUD: some faction-tinted parts (unit bar frame) sit beside the faction's own prefab
                _root = hud != null && hud.transform.parent != null ? hud.transform.parent.gameObject : hud;
                if (_root == null) return;
                Plugin.Note($"hud {pack.Id}: {(k == null ? "listing" : "recolouring")} {_root.name}");
            }

            foreach (var ri in _root.GetComponentsInChildren<RawImage>(true))
            {
                var t = ri.texture;
                if (t == null || OurTextures.Contains(t.Pointer)) continue;
                if (Plugin.CensusOn && Seen.Count < SeenMax && Seen.Add("raw:" + t.name))
                    Plugin.Note($"hud raw {t.name} {t.width}x{t.height} at {ri.transform.parent?.name}/{ri.name}");
                if (k == null || !Named(k, t.name)) continue;
                var key = pack.Id + "|" + t.name;
                if (!RawDone.TryGetValue(key, out var nt))
                {
                    nt = RecolorWhole(k, t, pack.Id);
                    RawDone[key] = nt;
                    if (nt != null) OurTextures.Add(nt.Pointer);
                }

                if (nt == null) continue;
                ri.texture = nt;
                Recolored++;
            }

            foreach (var im in _root.GetComponentsInChildren<Image>(true))
            {
                var col = im.color;
                var sp = im.sprite;
                if (Plugin.CensusOn && sp != null && Seen.Count < SeenMax && Seen.Add(sp.name))
                {
                    Color.RGBToHSV(col, out var ch, out var cs, out _);
                    Plugin.Note($"hud sprite {sp.name} tex {(sp.texture == null ? "-" : sp.texture.name)} tint hue {ch * 360f:0} sat {cs:0.00} at {im.transform.parent?.name}/{im.name}");
                }

                if (k == null) continue;
                // grey sprites coloured by the faction palette: the donor's tint becomes the pack's
                var shifted = Shift(k, col, 0.85f);
                if (shifted != col)
                {
                    im.color = shifted;
                    Tinted++;
                }

                if (sp == null || OurSprites.Contains(sp.Pointer)) continue;
                var name = sp.name;
                if (name.EndsWith("(Clone)", StringComparison.Ordinal)) name = name.Substring(0, name.Length - 7);
                if (!(Named(k, name) || (sp.texture != null && Named(k, sp.texture.name)))) continue;
                var mine = Get(pack, k, name, sp);
                if (mine == null) continue;
                im.sprite = mine;
                Swapped++;
            }
        }

        static Sprite Get(Pack pack, HudSkin k, string name, Sprite like)
        {
            var key = pack.Id + "|" + name;
            if (Mine.TryGetValue(key, out var s) && s != null) return s;
            if (Missing.Contains(key)) return null;
            var path = Path.Combine(pack.Dir, "hud", name + ".png");
            Texture2D tex;
            if (File.Exists(path))
            {
                tex = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = pack.Id + "_hud_" + name, hideFlags = HideFlags.DontUnloadUnusedAsset };
                ImageConversion.LoadImage(tex, File.ReadAllBytes(path), false);
            }
            else
            {
                tex = Recolor(k, like, name, pack.Id);
                if (tex == null)
                {
                    Missing.Add(key);
                    return null;
                }

                Recolored++;
            }

            var r = like.rect;
            var pivot = new Vector2(r.width > 0 ? like.pivot.x / r.width : 0.5f, r.height > 0 ? like.pivot.y / r.height : 0.5f);
            float sx = r.width > 0 ? tex.width / r.width : 1f, sy = r.height > 0 ? tex.height / r.height : 1f;
            var b = like.border;
            s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), pivot, like.pixelsPerUnit * sx, 0, SpriteMeshType.FullRect,
                new Vector4(b.x * sx, b.y * sy, b.z * sx, b.w * sy));
            s.name = pack.Id + "_hud_" + name;
            s.hideFlags = HideFlags.DontUnloadUnusedAsset;
            Mine[key] = s;
            OurSprites.Add(s.Pointer);
            return s;
        }

        internal static string Status() => $"hud {Swapped} swapped/{Recolored} recoloured/{Tinted} tinted";
    }
}
