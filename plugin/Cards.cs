using System;
using System.Collections.Generic;
using System.IO;
using KingArt.Data;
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
            var own = Path.Combine(p.Override("cards"), model + ".png");
            return File.Exists(own) ? own : Path.Combine(p.Dir, "cards", model + ".png");
        }

        internal static bool Has(Pack p, string model) => model != null && File.Exists(PathOf(p, model));

        /// <summary>
        /// The key of a commander's picture in the lobby, null when the pack has none: cards/lobby/&lt;model&gt;.png (head and shoulders;
        /// the lobby cuts the middle out of a picture) or else the card. The player's own card wins over the pack's lobby picture.
        /// </summary>
        internal static string LobbyKey(Pack p, string model)
        {
            if (!Has(p, model)) return null;
            string head = "lobby/" + model, dir = p.Override("cards");
            bool own = File.Exists(Path.Combine(dir, model + ".png")) && !File.Exists(Path.Combine(dir, "lobby", model + ".png"));
            return p.CardPrefix + (!own && Has(p, head) ? head : model);
        }

        /// <summary>Picture for the unit panel: cards/cut/&lt;model&gt;.png (no background) or else the card.</summary>
        internal static string CutKey(Pack p, string model) => p.CardPrefix + (Has(p, "cut/" + model) ? "cut/" + model : model);

        /// <summary>
        /// InfoCardViewModel.RefreshPortraitData postfix. The panel films the donor's own 3D portrait model, which no picture key
        /// reaches, and it has nothing that draws CutOutImage. A unit of ours: no portrait, and our picture in its place.
        /// </summary>
        public static void Portrait(KingArt.UI.DataBindingItems.InGameHud.InfoCard.InfoCardViewModel __instance)
        {
            try
            {
                _panelKey = null;
                var id = __instance._entityIdentifier;
                if (!string.IsNullOrEmpty(id) && UnitData.TryGetData(id, out var u) && u != null)
                    foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
                    {
                        var key = ui.CutOutImageIdentifier;
                        if (string.IsNullOrEmpty(key)) continue;
                        foreach (var p in Packs.All)
                            if (key.StartsWith(p.CardPrefix, StringComparison.Ordinal)) _panelKey = key;
                    }

                if (_panelKey != null)
                {
                    __instance.PortraitData = null;
                    if (Plugin.CensusOn && Logged.Add("panel " + id)) Plugin.Note($"unit panel {id}: {_panelKey}");
                }

                _panelNext = 0f;
                PanelTick();
            }
            catch (Exception e)
            {
                if (_portraitErrors++ < 5) Plugin.Note("unit panel: " + e.Message);
            }
        }

        sealed class Panel
        {
            public RawImage Frame;
            public Image Ours;
            public PanelName Name;
        }

        static readonly List<Panel> Panels = new List<Panel>(), Results = new List<Panel>();
        static string _panelKey, _resultKey;
        static float _panelNext, _resultNext;

        /// <summary>MatchResultViewModel.SetPortrait postfix: the result screen films the donor's portrait model too. The commander
        /// the local player chose takes its place.</summary>
        public static void ResultPortrait(KingArt.UI.ViewModels.MatchResultViewModel __instance)
        {
            try
            {
                _resultKey = null;
                var p = Packs.Local;
                if (p == null) return;
                Lobby.Commander.TryGetValue(Lobby.LocalSlot, out var id);
                if (id == null || !p.HeroById.TryGetValue(id, out var h)) h = p.Commanders.Count > 0 ? p.Commanders[0] : null;
                if (h == null || !Has(p, h.Card))
                {
                    Plugin.Note($"result screen: no picture of the commander {id ?? "-"}, the donor's portrait stays");
                    return;
                }

                _resultKey = CutKey(p, h.Card);
                _resultNext = 0f;
                __instance.PortraitData = null;
                Plugin.Note($"result screen: portrait {_resultKey}");
            }
            catch (Exception e)
            {
                if (_portraitErrors++ < 5) Plugin.Note("result screen: " + e.Message);
            }
        }

        /// <summary>MatchResultViewModel.Prepare postfix: the badge beside the player's level.</summary>
        public static void ResultBadge(KingArt.UI.ViewModels.MatchResultViewModel __instance)
        {
            try
            {
                var p = Packs.Local;
                if (p == null || !Has(p, "faction")) return;
                __instance.FactionIcon = p.CardPrefix + "faction";
                Plugin.Note($"result screen: badge {p.CardPrefix}faction");
            }
            catch (Exception e)
            {
                if (_portraitErrors++ < 5) Plugin.Note("result screen: " + e.Message);
            }
        }

        /// <summary>The battle is unloaded: the window is kept by the game and may show a stock faction next.</summary>
        internal static void ResultOver()
        {
            _resultKey = null;
            try
            {
                Show(Results, null);
            }
            catch
            {
            }
        }

        static void Show(List<Panel> panels, string key)
        {
            panels.RemoveAll(p => p.Frame == null || p.Ours == null);
            var sprite = key == null ? null : For(key);
            foreach (var p in panels)
            {
                if (p.Ours.gameObject.activeSelf != (sprite != null)) p.Ours.gameObject.SetActive(sprite != null);
                if (sprite != null && p.Ours.sprite != sprite) p.Ours.sprite = sprite;
                p.Name?.Tick(p.Ours, sprite);
            }
        }

        /// <summary>Puts the picture up or away; every frame, because the panel can be built after the unit was selected.</summary>
        internal static void PanelTick()
        {
            if (_panelKey == null && Panels.Count == 0 && _resultKey == null) return;
            try
            {
                if (_resultKey != null)
                {
                    if (Results.Count == 0 && Time.unscaledTime >= _resultNext)
                    {
                        _resultNext = Time.unscaledTime + 1f;
                        FindResult();
                    }

                    Show(Results, _resultKey);
                }

                if (_panelKey == null && Panels.Count == 0) return;
                Panels.RemoveAll(p => p.Frame == null || p.Ours == null);
                if (_panelKey != null && Panels.Count == 0 && Time.unscaledTime >= _panelNext)
                {
                    _panelNext = Time.unscaledTime + 1f;
                    FindPanels();
                }

                Show(Panels, _panelKey);
            }
            catch (Exception e)
            {
                if (_portraitErrors++ < 5) Plugin.Note("unit panel: " + e.Message);
            }
        }

        static void FindPanels()
        {
            foreach (var b in Resources.FindObjectsOfTypeAll<Assets.Code.UI.com.kingart.dow.ui.MVVM.ContextMenuAnimatedPortraitBinding>())
            {
                if (b == null || !b.gameObject.scene.IsValid()) continue;
                var path = "";
                for (var t = b.transform; t != null; t = t.parent) path = t.name + "/" + path;
                var raw = b.TargetImage;
                var r = raw == null ? null : raw.rectTransform;
                if (Plugin.CensusOn && Logged.Add("frame " + path))
                    Plugin.Note($"unit panel frame {path} {b.GetIl2CppType().Name} active {b.gameObject.activeInHierarchy} rect {(r == null ? "-" : r.rect.width.ToString("0") + "x" + r.rect.height.ToString("0"))}");
                if (r == null || r.parent == null || b.GetIl2CppType().Name != "ContextMenuAnimatedPortraitBinding") continue;
                var panel = Beside(raw);
                panel.Name = PanelName.Find(raw.transform);
                Panels.Add(panel);
            }
        }

        static void FindResult()
        {
            foreach (var b in Resources.FindObjectsOfTypeAll<Assets.Code.UI.com.kingart.dow.ui.MVVM.MainMenuAnimatedPortraitBinding>())
            {
                if (b == null || !b.gameObject.scene.IsValid() || b.TargetImage == null || b.transform.parent == null) continue;
                bool here = false;
                for (var t = b.transform; t != null && !here; t = t.parent) here = t.name == "MatchResult";
                if (here) Results.Add(Beside(b.TargetImage));
            }

            Plugin.Note($"result screen: {Results.Count} portrait frames");
        }

        /// <summary>An empty picture in the place of the filmed portrait.</summary>
        static Panel Beside(RawImage raw)
        {
            var r = raw.rectTransform;
            var go = new GameObject("factions portrait");
            var o = go.AddComponent<RectTransform>();
            o.SetParent(r.parent, false);
            o.anchorMin = r.anchorMin;
            o.anchorMax = r.anchorMax;
            o.pivot = r.pivot;
            o.sizeDelta = r.sizeDelta;
            o.anchoredPosition = r.anchoredPosition;
            o.SetSiblingIndex(r.GetSiblingIndex() + 1);
            var im = go.AddComponent<Image>();
            im.raycastTarget = false;
            im.preserveAspect = true;
            im.maskable = raw.maskable;
            go.SetActive(false);
            return new Panel { Frame = raw, Ours = im };
        }

        /// <summary>Census: which places show which of our pictures, and how large (once per place and kind of picture).</summary>
        static void Where(ImageBinding b, string key)
        {
            var path = "";
            int n = 0;
            for (var t = b.transform; t != null && n < 5; t = t.parent, n++) path = t.name + "/" + path;
            var kind = key.Contains("_icon_") ? "icon" : key.Contains("_card_" + TallCard.Prefix) ? "tall" : "square";
            // an icon once per picture, so a run's log lists the icons it showed; the others once per place
            if (!Logged.Add("where " + (kind == "icon" ? key : kind + path))) return;
            var im = b.GetComponent<Image>();
            var r = b.transform.TryCast<RectTransform>();
            Plugin.Note($"card shown ({kind}) {key} at {path} rect {r?.rect.width:0}x{r?.rect.height:0} keeps aspect {im?.preserveAspect} type {im?.type}");
        }

        static int _portraitErrors;

        static Sprite Icon(Pack p, string name) => Load(p.Id + "/icon/" + name, p.IconPrefix + name, Icons.PathOf(p, name), true);

        static Sprite Get(Pack p, string model)
        {
            var id = p.Id + "/" + model;
            if (Sprites.TryGetValue(id, out var s) && s != null) return s;
            if (Missing.Contains(id)) return null;
            if (model.StartsWith(TallCard.Prefix, StringComparison.Ordinal))
            {
                var plain = model.Substring(TallCard.Prefix.Length);
                Texture2D tall = null;
                try
                {
                    tall = TallCard.Make(p, PathOf(p, "cut/" + plain));
                }
                catch (Exception e)
                {
                    Plugin.Note($"card {id}: {e.Message}");
                }

                if (tall == null)
                {
                    s = Get(p, plain);
                    if (s == null) Missing.Add(id);
                    else Sprites[id] = s;
                    return s;
                }

                return Sprites[id] = Wrap(tall, p.CardPrefix + model);
            }

            return Load(id, p.CardPrefix + model, PathOf(p, model));
        }

        /// <summary>mips: an icon is drawn far below its size, which flickers without them.</summary>
        static Sprite Load(string id, string key, string path, bool mips = false)
        {
            if (Sprites.TryGetValue(id, out var s) && s != null) return s;
            if (Missing.Contains(id)) return null;
            if (!File.Exists(path))
            {
                Missing.Add(id);
                return null;
            }

            var tex = new Texture2D(2, 2, TextureFormat.RGBA32, mips) { name = key, hideFlags = HideFlags.DontUnloadUnusedAsset };
            ImageConversion.LoadImage(tex, File.ReadAllBytes(path), false);
            return Sprites[id] = Wrap(tex, key);
        }

        static Sprite Wrap(Texture2D tex, string name)
        {
            tex.name = name;
            var s = Sprite.Create(tex, new Rect(0, 0, tex.width, tex.height), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
            s.name = name;
            s.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return s;
        }

        /// <summary>The sprite an image key shows, if it is ours.</summary>
        static Sprite For(string key)
        {
            if (Seats.For(key) is { } seat) return seat;
            if (Packs.All.Count == 0) return null;
            foreach (var p in Packs.All)
            {
                if (key.StartsWith(p.CardPrefix, StringComparison.Ordinal)) return Get(p, key.Substring(p.CardPrefix.Length));
                if (key.StartsWith(p.IconPrefix, StringComparison.Ordinal)) return Icon(p, key.Substring(p.IconPrefix.Length));
                if (key == p.IconKey) return Get(p, "faction");
            }

            var local = Packs.Local;
            if (local == null) return null;
            var neutral = Icons.ForNeutral(local, key);
            if (neutral != null)
            {
                if (_keys != null && Traced.Add("neutral " + key)) _keys.WriteLine(key + "\t" + neutral + "\tserved");
                return Icon(local, neutral);
            }

            // a stock slot of the donor is in the battle: its units keep their own cards (the pack's units have keys of the pack's)
            if (Packs.StockInBattle(local.Donor) && key.Contains("Icon_UnitCard", StringComparison.OrdinalIgnoreCase)) return null;
            var ck = local.Id + "|" + key;
            if (!KeyModel.TryGetValue(ck, out var m))
            {
                var k = key.ToLowerInvariant();
                m = k.Contains("bdg_") || k.Contains("building") ? null : local.Map.ModelForText(k);
                if (m != null && k.Contains("icon_unitcard") && Has(local, "cut/" + m)) m = TallCard.Prefix + m;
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
            // the game switches the closed list's picture off when it is drawn before the entry has one
            if (ShowPicked && !img.gameObject.activeSelf) img.gameObject.SetActive(true);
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

        internal static bool ShowPicked = true;

        /// <summary>
        /// The closed list shows the picked entry's picture, and was drawn before that entry had one: the game draws it again
        /// when its own picture has loaded, so ours has to be put there as well.
        /// </summary>
        static void Picked(DropdownImageBinding binding, KingArt.Ui.Public.Components.SingleSelectDropdown.OptionData entry, Sprite sprite)
        {
            var dd = binding?.Dropdown;
            if (dd == null) return;
            var all = dd.options;
            int at = dd.value;
            bool shown = all != null && at >= 0 && at < all.Count && all[at] != null && all[at].Pointer == entry.Pointer;
            var current = binding._currentOption;
            if (!shown && (current == null || current.Pointer != entry.Pointer)) return;
            SetSprite(dd.captionImage, sprite);
            SetSprite(dd.OpenStateCaptionImage, sprite);
            SetSprite(dd.DisabledStateCaptionImage, sprite);
        }

        /// <summary>DropdownImageBinding.AsyncLoadImage prefix: a dropdown entry's picture.</summary>
        public static bool DropItem(DropdownImageBinding __instance, ref string __0, KingArt.Ui.Public.Components.SingleSelectDropdown.OptionData __1, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            if (string.IsNullOrEmpty(__0) || __1 == null) return true;
            try
            {
                var sprite = Resolve(ref __0);
                if (sprite == null) return true;
                __1.image = sprite;
                if (ShowPicked) Picked(__instance, __1, sprite);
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
                if (Plugin.CensusOn) Where(__instance, key);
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
