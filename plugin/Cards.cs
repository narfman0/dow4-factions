using System;
using System.Collections.Generic;
using System.IO;
using KingArt.Ui.Public.MVVM;
using UnityEngine;
using UnityEngine.UI;

namespace DoW4Factions
{
    /// <summary>
    /// Pictures: image keys "&lt;pack id&gt;_card_&lt;model&gt;" are answered from the pack's cards/&lt;model&gt;.png (unit and
    /// building cards of the twins, lobby commanders, the faction icon "faction"). While the local player plays a pack,
    /// donor card keys that name a mapped unit are replaced too.
    /// </summary>
    internal static class Cards
    {
        static readonly Dictionary<string, Sprite> Sprites = new Dictionary<string, Sprite>(StringComparer.OrdinalIgnoreCase);
        static readonly HashSet<string> Missing = new HashSet<string>();
        static readonly HashSet<string> Logged = new HashSet<string>();
        static readonly Dictionary<string, string> KeyModel = new Dictionary<string, string>();
        static StreamWriter _keys;
        internal static int Replaced, SyncLoads, AsyncLoads, DropLoads;

        public static void Init()
        {
            if (Plugin.CensusOn) _keys = new StreamWriter(Path.Combine(Plugin.DebugDir, "imagekeys.tsv"), false) { AutoFlush = true };
        }

        /// <summary>cards/override/&lt;model&gt;.png (the player's own picture) wins over cards/&lt;model&gt;.png.</summary>
        static string PathOf(Pack p, string model)
        {
            var own = Path.Combine(p.Dir, "cards", Mapping.OverrideDir, model + ".png");
            return File.Exists(own) ? own : Path.Combine(p.Dir, "cards", model + ".png");
        }

        internal static bool Has(Pack p, string model) => model != null && File.Exists(PathOf(p, model));

        static Sprite Get(Pack p, string model)
        {
            var id = p.Id + "/" + model;
            if (Sprites.TryGetValue(id, out var s) && s != null) return s;
            if (Missing.Contains(id)) return null;
            var path = PathOf(p, model);
            if (!File.Exists(path))
            {
                Missing.Add(id);
                return null;
            }

            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, false) { name = p.CardPrefix + model, hideFlags = HideFlags.DontUnloadUnusedAsset };
            ImageConversion.LoadImage(tex, File.ReadAllBytes(path), false);
            s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
            s.name = p.CardPrefix + model;
            s.hideFlags = HideFlags.DontUnloadUnusedAsset;
            Sprites[id] = s;
            return s;
        }

        /// <summary>The sprite an image key shows, if it is ours.</summary>
        static Sprite For(string key)
        {
            if (Packs.All.Count == 0) return null;
            foreach (var p in Packs.All)
            {
                if (key.StartsWith(p.CardPrefix, StringComparison.Ordinal)) return Get(p, key.Substring(p.CardPrefix.Length));
                if (key == p.IconKey) return Get(p, "faction");
            }

            var local = Packs.Local;
            if (local == null) return null;
            var ck = local.Id + "|" + key;
            if (!KeyModel.TryGetValue(ck, out var m))
            {
                var k = key.ToLowerInvariant();
                m = k.Contains("bdg_") || k.Contains("building") ? null : local.Map.ModelForText(k);
                KeyModel[ck] = m;
            }

            var sprite = m == null ? null : Get(local, m);
            // census: every picture key of the donor that names one of the local pack's models, and whether the
            // pack had the picture ("served") or not ("missed": the donor's picture stays)
            if (_keys != null && m != null && Traced.Count < 3000 && Traced.Add(ck))
                _keys.WriteLine(key + "\t" + m + "\t" + (sprite != null ? "served" : "missed"));
            return sprite;
        }

        static readonly HashSet<string> Traced = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>A pack without cards/faction.png shows its donor's faction icon: the key the game would have
        /// asked for the donor, or null when the key is not a pack's faction icon (or the pack has the picture).</summary>
        static string DonorIcon(string key)
        {
            foreach (var p in Packs.All)
                if ((key == p.IconKey || key == p.CardPrefix + "faction") && !Has(p, "faction"))
                    return "CampaignSpriteAtlas$$Icon_Campaign_" + p.Donor;
            return null;
        }

        /// <summary>Our picture for a key; when there is none and the key is a pack's missing faction icon, the key
        /// becomes the donor's so the game loads that instead of nothing.</summary>
        static Sprite Resolve(ref string key)
        {
            var sprite = For(key);
            if (sprite != null) return sprite;
            var donor = DonorIcon(key);
            if (donor != null)
            {
                key = donor;
                IconFallbacks++;
            }

            return null;
        }

        internal static int IconFallbacks;

        /// <summary>ImageBinding.TryLoadSynchronously prefix: our keys never reach the asset system.</summary>
        public static bool TryLoad(ImageBinding __instance, string __0, ref bool __result)
        {
            if (string.IsNullOrEmpty(__0)) return true;
            try
            {
                var sprite = For(__0);
                if (sprite == null) return true;
                __instance._imageDirty = false;
                __instance.AssignSprite(sprite);
                __result = true;
                SyncLoads++;
                return false;
            }
            catch
            {
                return true;
            }
        }

        /// <summary>ImageBinding.AsyncLoadImage prefix: same for the asynchronous path.</summary>
        public static bool AsyncLoad(ImageBinding __instance, string __0, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            if (string.IsNullOrEmpty(__0)) return true;
            try
            {
                var sprite = For(__0);
                if (sprite == null) return true;
                __instance._imageDirty = false;
                __instance.AssignSprite(sprite);
                __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
                AsyncLoads++;
                return false;
            }
            catch
            {
                return true;
            }
        }

        static void SetSprite(Image img, Sprite sprite)
        {
            if (img == null) return;
            img.sprite = sprite;
            img.enabled = true;
            var c = img.color;
            if (c.a < 0.99f) img.color = new Color(c.r, c.g, c.b, 1f);
        }

        /// <summary>DropdownImageBinding.AsyncLoadCaptionImage prefix: the closed dropdown's picture (lobby faction / commander).</summary>
        public static bool DropCaption(DropdownImageBinding __instance, ref string __0, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            if (string.IsNullOrEmpty(__0)) return true;
            try
            {
                var sprite = Resolve(ref __0);
                if (sprite == null) return true;
                var dd = __instance.Dropdown;
                if (dd != null)
                {
                    SetSprite(dd.captionImage, sprite);
                    SetSprite(dd.OpenStateCaptionImage, sprite);
                    SetSprite(dd.DisabledStateCaptionImage, sprite);
                }

                __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
                DropLoads++;
                return false;
            }
            catch (Exception e)
            {
                Plugin.Note("dropdown caption " + __0 + ": " + e.Message);
                return true;
            }
        }

        /// <summary>DropdownImageBinding.AsyncLoadImage prefix: a dropdown entry's picture.</summary>
        public static bool DropItem(ref string __0, KingArt.Ui.Public.Components.SingleSelectDropdown.OptionData __1, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            if (string.IsNullOrEmpty(__0) || __1 == null) return true;
            try
            {
                var sprite = Resolve(ref __0);
                if (sprite == null) return true;
                __1.image = sprite;
                __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
                DropLoads++;
                return false;
            }
            catch (Exception e)
            {
                Plugin.Note("dropdown item " + __0 + ": " + e.Message);
                return true;
            }
        }

        /// <summary>ImageBinding.OnPropertyChanged prefix.</summary>
        public static bool OnPropertyChanged(ImageBinding __instance, ref string __0)
        {
            var key = __0;
            if (string.IsNullOrEmpty(key)) return true;
            try
            {
                if (_keys != null && Logged.Count < 3000 && Logged.Add(key)) _keys.WriteLine(key);
                var sprite = Resolve(ref __0);
                if (sprite == null) return true;
                __instance._value = key;
                __instance._imageDirty = false;
                __instance.AssignSprite(sprite);
                Replaced++;
                return false;
            }
            catch (Exception e)
            {
                Plugin.Note("card " + key + ": " + e.Message);
                return true;
            }
        }
    }
}
