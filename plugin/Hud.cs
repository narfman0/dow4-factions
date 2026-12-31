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
        /// <summary>"minSat": how saturated a pixel must be to count as the donor's colour (default 0.25; the pale
        /// gold trim of the Space Marine HUD needs about 0.12).</summary>
        public float MinSat = 0.25f;
        /// <summary>"wash": {"to": hue, "sat": s, "val": v, "below": b}: the GREY pixels of the named sprites
        /// (saturation under "below", default 0.2) take this hue and saturation, their brightness times "val".
        /// For donor HUDs whose frames have no colour of their own to shift: Space Marine stone, AdeptusMechanicus
        /// steel. Never applied to tint colours.</summary>
        public bool Wash;
        public float WashTo, WashSat = 0.3f, WashVal = 1f, WashBelow = 0.2f;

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
        static GameObject _own;             // the donor faction's own HUD object under _root
        static float _next, _t;
        internal static int Swapped, Recolored, Tinted, FromFile;
        /// <summary>How often a tint in the donor's colour band was NOT shifted because the image is not the game's
        /// (see <see cref="GameArt"/>); counted at every scan. The distinct images (at most 40) are logged as
        /// "hud tint left alone" and counted in the status line.</summary>
        internal static int TintLeft;
        static readonly HashSet<string> LeftSeen = new HashSet<string>(StringComparer.Ordinal);
        /// <summary>[Test] HudForeign: plants three images of a made-up other mod under the HUD and reports what
        /// became of their colour.</summary>
        internal static bool TestForeign;
        static readonly List<(Image im, Color c, string what)> Planted = new List<(Image, Color, string)>();
        static bool _plantReported;

        /// <summary>Is this image one the tint shift may touch? The shift walks every image under the in-game HUD,
        /// and another mod can have its own elements there. The game's pictures come from its sprite atlases
        /// (textures named "sactx-..."), or are named in the pack's "hud" block, or are pictures this plugin made;
        /// a mod's element has a texture the mod made. An image with no picture at all (a plain coloured panel)
        /// counts only inside the donor faction's own HUD object. What this cannot tell apart: a mod's element that
        /// uses one of the game's sprites, or a plain panel a mod puts inside the donor's HUD object.</summary>
        static bool GameArt(HudSkin k, Image im, Sprite sp)
        {
            if (sp == null) return _own != null && im.transform.IsChildOf(_own.transform);
            if (OurSprites.Contains(sp.Pointer)) return true;
            var tex = sp.texture;
            if (tex == null) return false;
            if (OurTextures.Contains(tex.Pointer)) return true;
            var tn = tex.name ?? "";
            return tn.StartsWith("sactx-", StringComparison.Ordinal) || Named(k, sp.name) || Named(k, tn);
        }

        static void Plant(HudSkin k)
        {
            Planted.Clear();
            _plantReported = false;
            var c = Color.HSVToRGB(((k.FromLo + k.FromHi) / 2f) / 360f, 0.9f, 0.9f);
            Sprite game = null;
            foreach (var im in _root.GetComponentsInChildren<Image>(true))
            {
                var s = im.sprite;
                if (s != null && s.texture != null && (s.texture.name ?? "").StartsWith("sactx-", StringComparison.Ordinal))
                {
                    game = s;
                    break;
                }
            }

            var tex = new Texture2D(8, 8) { name = "othermod_bar_tex" };
            var own = Sprite.Create(tex, new Rect(0, 0, 8, 8), new Vector2(0.5f, 0.5f));
            own.name = "othermod_bar";
            add("OtherMod_OwnPicture", own, "an element with the mod's own picture");
            add("OtherMod_PlainPanel", null, "a plain panel beside the donor's HUD");
            if (game != null) add("OtherMod_GameSprite", game, "an element that uses one of the game's sprites");
            Plugin.Note($"hud foreign test: planted {Planted.Count} images under {_root.name}, tint hue {(k.FromLo + k.FromHi) / 2f:0}");

            void add(string name, Sprite s, string what)
            {
                var go = new GameObject(name);
                go.transform.SetParent(_root.transform, false);
                var im = go.AddComponent<Image>();
                im.sprite = s;
                im.color = c;
                go.SetActive(false);
                Planted.Add((im, c, what));
            }
        }

        static void PlantReport()
        {
            if (_plantReported || Planted.Count == 0 || _t < 45f) return;
            _plantReported = true;
            foreach (var (im, c, what) in Planted)
            {
                if (im == null) continue;
                var now = im.color;
                bool kept = Mathf.Abs(now.r - c.r) + Mathf.Abs(now.g - c.g) + Mathf.Abs(now.b - c.b) < 0.01f;
                Plugin.Note($"hud foreign test: {im.name} ({what}): {(kept ? "kept its colour" : "was RECOLOURED")}");
            }
        }
        static readonly Dictionary<string, HashSet<string>> FileSets = new Dictionary<string, HashSet<string>>(StringComparer.Ordinal);

        /// <summary>
        /// The pack's own HUD pictures: packs/&lt;id&gt;/hud/&lt;sprite name&gt;.png, one per sprite of the donor's HUD it
        /// replaces (the names are the "hud sprite" lines of a Census run), with or without a "hud" block. This is how
        /// a pack gives the meter its own word (the Ork meter spells WAAAGH! with sprites, docs/resources.md) or
        /// brings frame art of its own. Pictures the player's own conversion made lie in hud/override/ and win. A sprite used under several names is told apart as
        /// &lt;Image object name&gt;.&lt;sprite name&gt;.png (the unit bar's frame: UnitBar.Background.png).
        /// </summary>
        static HashSet<string> Files(Pack pack)
        {
            if (FileSets.TryGetValue(pack.Id, out var set)) return set;
            set = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            try
            {
                foreach (var dir in new[] { Path.Combine(pack.Dir, "hud"), Path.Combine(pack.Dir, "hud", Mapping.OverrideDir) })
                    if (Directory.Exists(dir))
                        foreach (var f in Directory.GetFiles(dir, "*.png")) set.Add(Path.GetFileNameWithoutExtension(f));
                if (set.Count > 0) Plugin.Note($"hud {pack.Id}: {set.Count} pictures of its own in hud/");
                if (pack.HudWord != null && !set.Contains("WAAAGH_LetterFill_W"))
                    Plugin.Note($"hud {pack.Id}: no pictures for its word {pack.HudWord}, the meter keeps the donor's; run the pack's art tools again");
            }
            catch (Exception e)
            {
                Plugin.Note($"hud {pack.Id}: hud/ not read: {e.Message}");
            }

            FileSets[pack.Id] = set;
            return set;
        }

        static bool InBand(HudSkin k, float hueDeg) =>
            k.FromLo <= k.FromHi ? hueDeg > k.FromLo && hueDeg < k.FromHi : hueDeg > k.FromLo || hueDeg < k.FromHi;

        /// <summary>The first letter of the Ork meter is tinted a lime (180, 242, 1) that lies outside the band of the other letters
        /// (hue 75): it stayed Ork green while the others had the pack's colour. The game sets it again whenever the meter was full.</summary>
        static bool Meter(Color c) => Mathf.Abs(c.r - 180 / 255f) < 0.01f && Mathf.Abs(c.g - 242 / 255f) < 0.01f && c.b < 0.02f;

        /// <summary>A tint colour (pixels false) or one pixel of a named sprite (pixels true) in the pack's colours:
        /// the donor's colour band turned to the pack's hue; of a sprite's pixels also the grey ones washed, when
        /// the pack asks for that.</summary>
        static Color Shift(HudSkin k, Color c, float val, bool pixels = false)
        {
            Color.RGBToHSV(c, out var h, out var s, out var v);
            if (s > (pixels ? k.MinSat : 0.25f) && (InBand(k, h * 360f) || (!pixels && Meter(c))))
            {
                var o = Color.HSVToRGB(k.To / 360f, Mathf.Min(1f, s * k.Sat), Mathf.Min(1f, v * val));
                return new Color(o.r, o.g, o.b, c.a);
            }

            if (pixels && k.Wash && s < k.WashBelow && c.a > 0.004f)
            {
                var o = Color.HSVToRGB(k.WashTo / 360f, Mathf.Clamp01(k.WashSat), Mathf.Min(1f, v * k.WashVal));
                return new Color(o.r, o.g, o.b, c.a);
            }

            return c;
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
                for (int i = 0; i < px.Length; i++) px[i] = Shift(k, px[i], k.Val, true);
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
                for (int i = 0; i < px.Length; i++) px[i] = Shift(k, px[i], k.Val, true);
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

        static int _statsDone;

        /// <summary>
        /// Census: what colours a faction's own HUD sprite (a name with _HUD_ in it, or SPM_...) is made of, so a
        /// pack's "hud" block can be written from the log: the share of its opaque pixels that are grey and the
        /// share that have a colour, with the hue those cluster around, the hue range that holds four fifths of
        /// them and their mean saturation. Read from the same read-back of the atlas the recolour uses.
        /// </summary>
        static string PixelStats(Sprite sp)
        {
            try
            {
                var name = sp.name;
                if (_statsDone >= 200 || our(sp) || (name.IndexOf("_HUD_", StringComparison.Ordinal) < 0 && !name.StartsWith("SPM_", StringComparison.Ordinal))) return "";
                _statsDone++;
                var src = sp.texture;
                if (src == null) return "";
                if (!Atlases.TryGetValue(src.Pointer, out var atlas) || atlas == null)
                {
                    atlas = ReadBack(src);
                    Atlases[src.Pointer] = atlas;
                }

                var r = sp.textureRect;
                int w = Mathf.RoundToInt(r.width), h = Mathf.RoundToInt(r.height);
                if (w <= 0 || h <= 0) return "";
                var px = atlas.GetPixels(Mathf.RoundToInt(r.x), Mathf.RoundToInt(r.y), w, h);
                var bins = new float[36];
                int opaque = 0, grey = 0, coloured = 0;
                float satSum = 0f;
                int stride = Math.Max(1, px.Length / 20000);
                for (int i = 0; i < px.Length; i += stride)
                {
                    var c = px[i];
                    if (c.a < 0.1f) continue;
                    opaque++;
                    Color.RGBToHSV(c, out var ph, out var ps, out var pv);
                    if (ps < 0.12f || pv < 0.12f)
                    {
                        grey++;
                        continue;
                    }

                    coloured++;
                    satSum += ps;
                    bins[Math.Min(35, (int)(ph * 36f))] += 1f;
                }

                if (opaque == 0) return "; pixels: none opaque";
                if (coloured == 0) return $"; pixels: grey {100f * grey / opaque:0}%, no colour";
                int top = 0;
                for (int b = 1; b < 36; b++)
                    if (bins[b] > bins[top]) top = b;
                // widen around the strongest bin until four fifths of the coloured pixels are inside
                int lo = top, hi = top;
                float inside = bins[top];
                while (inside < 0.8f * coloured && hi - lo < 35)
                {
                    float left = bins[(lo + 35) % 36], right = bins[(hi + 1) % 36];
                    if (left >= right)
                    {
                        lo--;
                        inside += left;
                    }
                    else
                    {
                        hi++;
                        inside += right;
                    }
                }

                return $"; pixels: grey {100f * grey / opaque:0}%, coloured {100f * coloured / opaque:0}% around hue {top * 10 + 5} " +
                       $"(four fifths within {((lo % 36) + 36) % 36 * 10}-{(hi % 36 + 1) * 10}), mean sat {satSum / coloured:0.00}";
            }
            catch (Exception e)
            {
                _statsDone = 999;
                return "; pixels not read: " + e.Message;
            }

            bool our(Sprite s) => OurSprites.Contains(s.Pointer);
        }

        public static void Tick(float dt)
        {
            if (Lobby.CurrentGame == null)
            {
                _root = null;
                _own = null;
                Planted.Clear();
                HudBar.Reset();
                _t = 0;
                _next = 0;
                return;
            }

            _t += dt;
            HudBar.Tick();
            if (_t < _next) return;
            _next = _t + (_t < 120f ? 1f : 4f);
            var pack = Packs.Local;
            if (pack == null || (pack.Hud == null && !Plugin.CensusOn && Files(pack).Count == 0)) return;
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
            var files = Files(pack);
            if (_root == null)
            {
                var hud = GameObject.Find(k?.Root ?? HudSkin.DefaultRoot(pack.Donor));
                // the whole in-game HUD: some faction-tinted parts (unit bar frame) sit beside the faction's own prefab
                _root = hud != null && hud.transform.parent != null ? hud.transform.parent.gameObject : hud;
                if (_root == null) return;
                _own = hud;
                Plugin.Note($"hud {pack.Id}: {(k != null ? "recolouring" : files.Count > 0 ? "own pictures on" : "listing")} {_root.name}");
            }

            if (TestForeign && k != null && Planted.Count == 0) Plant(k);
            PlantReport();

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
                    Plugin.Note($"hud sprite {sp.name} tex {(sp.texture == null ? "-" : sp.texture.name)} tint hue {ch * 360f:0} sat {cs:0.00} at {im.transform.parent?.name}/{im.name}{PixelStats(sp)}");
                }

                if (k != null)
                {
                    // grey sprites coloured by the faction palette: the donor's tint becomes the pack's
                    var shifted = Shift(k, col, 0.85f);
                    if (shifted != col)
                    {
                        if (GameArt(k, im, sp))
                        {
                            im.color = shifted;
                            Tinted++;
                        }
                        else
                        {
                            // not the game's picture: another mod's element keeps its colour
                            TintLeft++;
                            var id = im.transform.parent?.name + "/" + im.name + "|" + (sp == null ? "-" : sp.name);
                            if (LeftSeen.Count < 40 && LeftSeen.Add(id))
                                Plugin.Note($"hud tint left alone: {im.transform.parent?.name}/{im.name} sprite {(sp == null ? "-" : sp.name)} tex {(sp == null || sp.texture == null ? "-" : sp.texture.name)}");
                        }
                    }
                }

                if (sp == null || OurSprites.Contains(sp.Pointer)) continue;
                var name = sp.name;
                if (name.EndsWith("(Clone)", StringComparison.Ordinal)) name = name.Substring(0, name.Length - 7);
                // a picture of the pack's own for this sprite (by image object and sprite name, else by sprite name) wins
                string file = null;
                if (files.Count > 0)
                {
                    var byImage = im.name + "." + name;
                    file = files.Contains(byImage) ? byImage : files.Contains(name) ? name : null;
                    if (file == null)
                    {
                        // the Tyranid plugin's name for such a picture: ORK_UnitBar_Background.png
                        var old = pack.DonorWord.ToUpperInvariant() + "_" + im.name + "_" + name;
                        if (files.Contains(old)) file = old;
                    }
                }

                if (file == null && (k == null || !(Named(k, name) || (sp.texture != null && Named(k, sp.texture.name))))) continue;
                var mine = Get(pack, k, file ?? name, sp, file != null);
                if (mine == null) continue;
                im.sprite = mine;
                Swapped++;
            }

            HudBar.Scan(pack, k, _root, ReadBack, n => Named(k, n));
        }

        static Sprite Get(Pack pack, HudSkin k, string name, Sprite like, bool fromFile)
        {
            var key = pack.Id + "|" + name;
            if (Mine.TryGetValue(key, out var s) && s != null) return s;
            if (Missing.Contains(key)) return null;
            var path = Path.Combine(pack.Dir, "hud", Mapping.OverrideDir, name + ".png");   // made on this computer: wins, as for models and cards
            if (!File.Exists(path)) path = Path.Combine(pack.Dir, "hud", name + ".png");
            Texture2D tex;
            if (fromFile || File.Exists(path))
            {
                tex = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = pack.Id + "_hud_" + name, hideFlags = HideFlags.DontUnloadUnusedAsset };
                if (!ImageConversion.LoadImage(tex, File.ReadAllBytes(path), false))
                {
                    Plugin.Note($"hud {pack.Id}: hud/{name}.png is not a picture the game can read");
                    Missing.Add(key);
                    return null;
                }

                FromFile++;
                if (Plugin.CensusOn) Plugin.Note($"hud {pack.Id}: sprite {like.name} ({like.rect.width:0}x{like.rect.height:0}) replaced by hud/{name}.png ({tex.width}x{tex.height})");
            }
            else
            {
                if (k == null)
                {
                    Missing.Add(key);
                    return null;
                }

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

        internal static string Status() => $"hud {Swapped} swapped/{Recolored} recoloured/{Tinted} tinted/{FromFile} own pictures, {LeftSeen.Count} images of others left alone";
    }
}
