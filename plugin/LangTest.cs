using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using Assets.Code;
using KingArt.GameCore;
using KingArt.Localization.Internal;
using KingArt.Localization.Public;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test: the game in other languages. [Test] LangTour = de-DE,ru-RU,...: in the lobby one language after the other, a picture of each
    /// (debug/lobby_&lt;code&gt;.png), then English again. PlayerOrders, in a battle: "lang &lt;code&gt;" changes the language for this launch only,
    /// "langsetting &lt;code&gt;" the way the settings screen does it (kept by the game: set it back), "texts &lt;name&gt;" writes every text
    /// of every pack as a player would read it now to debug/texts_&lt;name&gt;.tsv, so two builds or languages can be compared.
    /// "panel &lt;name&gt;": a picture of the screen (debug/panel_&lt;name&gt;.png) and where on it each line of the unit panel ends and the unit's picture begins
    /// (debug/panel_lines.tsv). With that order in the script the units of every installed pack are made, whoever the slots play.
    /// </summary>
    internal static class LangTest
    {
        internal static string[] Tour = Array.Empty<string>();
        const float Before = 3f;      // seconds for the lobby to stand
        static int _at = -1;
        static float _next;
        static int _step;
        static KingArt.Ui.Public.Components.SingleSelectDropdown _list;

        static LocalizationService Service => ServiceLocator.GetService<ILocalizationService>()?.TryCast<LocalizationService>();

        internal static void Set(string code)
        {
            var s = Service;
            s.SetLanguage(s.CurrentSpeechLanguage?.LanguageId ?? "en-GB", code);
            _rebuild = true;
            Plugin.Note($"language test: {code} asked for, the game says {s.CurrentTextLanguage?.LanguageId}, second choice {s.FallbackTextLanguage?.LanguageId}");
        }

        /// <summary>The setting holds the language's display name, not its code.</summary>
        internal static void Setting(string code)
        {
            string name = null;
            var known = new List<string>();
            var langs = Service.AvailableTextLanguages;
            for (int i = 0; i < langs.Count; i++)
            {
                var l = langs[i];
                known.Add(l.LanguageId + "=" + l.LanguageDisplayName);
                if (l.LanguageId == code) name = l.LanguageDisplayName;
            }

            var all = Service.SettingsService;
            var s = all.GetSetting("text_language");
            var was = s.Value;
            s.Value = name ?? code;
            all.Apply(false, false);
            var now = Service.CurrentTextLanguage?.LanguageId;
            _rebuild = true;
            Plugin.Note($"language test: setting text_language {was} -> {s.Value}, the game says {now}{(now == code ? "" : ": NOT " + code + "; it knows " + string.Join(", ", known))}");
        }

        internal static bool EveryPack => PlayerOrders.Script.Contains(" panel ");

        /// <summary>Name, kind, pixels from the left, right, top, bottom (from the screen's top), text.</summary>
        internal static void Panel(string name)
        {
            ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"panel_{name}.png"));
            using var w = new StreamWriter(Path.Combine(Plugin.DebugDir, "panel_lines.tsv"), true, new UTF8Encoding(false));
            int n = 0;
            void Say(string kind, Transform t, Vector3 low, Vector3 high, string text)
            {
                var canvas = t.GetComponentInParent<Canvas>()?.rootCanvas;
                var cam = canvas == null || canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera;
                Vector2 a = RectTransformUtility.WorldToScreenPoint(cam, t.TransformPoint(low)), b = RectTransformUtility.WorldToScreenPoint(cam, t.TransformPoint(high));
                w.Write(FormattableString.Invariant($"{name}\t{kind}\t{a.x:0.0}\t{b.x:0.0}\t{Screen.height - b.y:0.0}\t{Screen.height - a.y:0.0}\t{Flat(text)}\n"));
                n++;
            }

            bool InPanel(Transform t)
            {
                bool card = false;
                for (; t != null; t = t.parent)
                {
                    card |= t.name == "InfoCardContainer";
                    if (t.name == "EntityContextMenu") return card;
                }

                return false;
            }

            foreach (var t in UnityEngine.Object.FindObjectsOfType<TMPro.TMP_Text>())
            {
                if (t == null || !t.isActiveAndEnabled || string.IsNullOrWhiteSpace(t.text) || !InPanel(t.transform)) continue;
                var info = t.textInfo;
                for (int i = 0; i < info.lineCount; i++)
                {
                    var l = info.lineInfo[i];
                    if (l.visibleCharacterCount == 0) continue;
                    var s = new StringBuilder();
                    for (int c = l.firstCharacterIndex; c <= l.lastCharacterIndex && c < info.characterCount; c++) s.Append(info.characterInfo[c].character);
                    var first = info.characterInfo[l.firstVisibleCharacterIndex];
                    var last = info.characterInfo[l.lastVisibleCharacterIndex];
                    Say(t.transform.name, t.transform, new Vector3(first.bottomLeft.x, l.descender, 0f), new Vector3(last.topRight.x, l.ascender, 0f), s.ToString());
                }
            }

            foreach (var im in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.Image>())
                if (im != null && im.isActiveAndEnabled && im.transform.name == "factions portrait" && InPanel(im.transform))
                {
                    var r = im.rectTransform.rect;
                    Say("PICTURE", im.transform, r.min, r.max, im.sprite == null ? "" : im.sprite.name);
                }

            Plugin.Note($"language test: panel {name}: {n} lines, frame {Time.frameCount}");
        }

        static bool _rebuild;

        /// <summary>PlayerOrders with "lang": the game makes a production button's name once and keeps it through a change of language, stock units' too.
        /// For pictures in several languages out of one battle the buttons are thrown away after each change.</summary>
        internal static void Install(HarmonyLib.Harmony h)
        {
            if (PlayerOrders.Script.Contains(" lang"))
                h.Patch(HarmonyLib.AccessTools.Method(typeof(KingArt.UI.DataBindingItems.InGameHud.ProductionModuleViewModel), "RefreshProductionOptions"),
                    prefix: new HarmonyLib.HarmonyMethod(typeof(LangTest), nameof(Rebuild)));
        }

        public static void Rebuild(KingArt.UI.DataBindingItems.InGameHud.ProductionModuleViewModel __instance)
        {
            if (!_rebuild || __instance.ProductionUnits.Count == 0) return;
            _rebuild = false;
            __instance.ProductionUnits.Clear();
        }

        /// <summary>Main thread, in the menus.</summary>
        internal static void Tick()
        {
            if (Tour.Length == 0 || _at >= Tour.Length || Lobby.CurrentGame != null) return;
            float now = Time.realtimeSinceStartup;
            try
            {
                if (ServiceLocator.GetService<GameSetupService>()?.CurrentSetup == null) return;
                if (_at < 0)
                {
                    if (_next <= 0f) _next = now + Before;
                    if (now < _next) return;
                    var ui = ServiceLocator.GetService<KingArt.Ui.Public.Services.IPopUpManager>();
                    if (ui != null && ui.HasOpenPopUp()) ui.Hide(true);   // the sandbox always has the game's telemetry question open
                    Texts("en");
                    _at = 0;
                    Begin(now);
                    return;
                }

                if (now < _next) return;
                switch (_step++)
                {
                    case 0:   // the game keeps the faction boxes of a lobby that is open, its own factions' too; who opens it after the change has them right
                        Online.FillRows();
                        _next = now + 2f;
                        return;
                    case 1:
                        ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"lobby_{Tour[_at]}.png"));
                        Texts(Tour[_at]);
                        _next = now + 0.5f;
                        return;
                    case 2:
                        foreach (var d in UnityEngine.Object.FindObjectsOfType<KingArt.Ui.Public.Components.SingleSelectDropdown>())
                            if (d.isActiveAndEnabled && FactionList.IsFactionList(d) && (_list == null || d.transform.position.y > _list.transform.position.y)) _list = d;
                        if (_list != null) _list.Show();
                        _next = now + 0.8f;
                        return;
                    case 3:
                        ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"lobby_{Tour[_at]}_list.png"));
                        _next = now + 0.5f;
                        return;
                }

                if (_list != null) _list.Hide();
                _list = null;
                _at++;
                if (_at < Tour.Length) Begin(now);
                else Set("en-GB");
            }
            catch (Exception e)
            {
                _at = Tour.Length;
                Plugin.Note("language test: " + e);
            }
        }

        static void Begin(float now)
        {
            Set(Tour[_at]);
            _step = 0;
            _next = now + 1f;
        }

        static string Flat(string s) => s.Replace("\n", "\\n").Replace("\t", " ");

        internal static void Texts(string name)
        {
            var m = Service._textManager;
            var donors = new List<string>();
            foreach (var kv in m._fallbackTable) donors.Add(kv.Key);
            donors.Sort(StringComparer.Ordinal);
            using var w = new StreamWriter(Path.Combine(Plugin.DebugDir, $"texts_{name}.tsv"), false, new UTF8Encoding(false));
            int n = 0;
            void Ask(Pack p, string key)
            {
                n++;
                w.Write(p.Id + "\t" + key + "\t" + Flat(m.LocalizeString(key, null, true) ?? "") + "\n");
            }

            foreach (var p in Packs.All)
            {
                Ask(p, p.NameKey);
                var mine = p.Names.Keys.Where(k => k.Contains(p.Infix, StringComparison.Ordinal)).OrderBy(k => k, StringComparer.Ordinal).ToList();
                foreach (var k in mine) Ask(p, k);
                var have = new HashSet<string>(mine, StringComparer.OrdinalIgnoreCase);
                foreach (var k in donors)
                    if (k.Contains(p.DonorInfix, StringComparison.Ordinal) && have.Add(k.Replace(p.DonorInfix, p.Infix))) Ask(p, k.Replace(p.DonorInfix, p.Infix));
                // what the lobby, the paint screen and the resource show without a key of the game's
                var own = new List<string>();
                foreach (var h in p.Heroes) { own.Add(h.Name); own.Add(h.Blurb); }
                foreach (var c in p.Schemes) own.Add(c.Name);
                if (p.Resource != null) { own.Add(p.Resource.Name); own.Add(p.Resource.Blurb); }
                foreach (var e in own)
                    if (!string.IsNullOrEmpty(e)) w.Write(p.Id + "\town|" + Flat(e) + "\t" + Flat(Lang.Own(p, e)) + "\n");
                if (p != Packs.Local) continue;
                // the donor's keys, which only the local player's pack answers: resource, hints, stratagems
                foreach (var k in donors) Ask(p, k);
            }

            Plugin.Note($"language test: {n} texts written to texts_{name}.tsv");
        }
    }
}
