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
    /// </summary>
    internal static class LangTest
    {
        internal static string[] Tour = Array.Empty<string>();
        const float Before = 3f, Wait = 3f;      // seconds for the lobby to stand, and for fonts and labels of a new language
        static int _at = -1;
        static float _next, _shotAt;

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
                    _at = 0;
                    Begin(now);
                    return;
                }

                if (_shotAt > 0f && now >= _shotAt)
                {
                    _shotAt = 0f;
                    ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"lobby_{Tour[_at]}.png"));
                    Texts(Tour[_at]);
                    _next = now + 0.5f;
                }

                if (_shotAt > 0f || now < _next) return;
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
            _shotAt = now + Wait;
        }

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
                w.Write(p.Id + "\t" + key + "\t" + (m.LocalizeString(key, null, true) ?? "").Replace("\n", "\\n").Replace("\t", " ") + "\n");
            }

            foreach (var p in Packs.All)
            {
                Ask(p, p.NameKey);
                var mine = p.Names.Keys.Where(k => k.Contains(p.Infix, StringComparison.Ordinal)).OrderBy(k => k, StringComparer.Ordinal).ToList();
                foreach (var k in mine) Ask(p, k);
                var have = new HashSet<string>(mine, StringComparer.OrdinalIgnoreCase);
                foreach (var k in donors)
                    if (k.Contains(p.DonorInfix, StringComparison.Ordinal) && have.Add(k.Replace(p.DonorInfix, p.Infix))) Ask(p, k.Replace(p.DonorInfix, p.Infix));
                if (p != Packs.Local) continue;
                // the donor's keys, which only the local player's pack answers: resource, hints, stratagems
                foreach (var k in donors) Ask(p, k);
            }

            Plugin.Note($"language test: {n} texts written to texts_{name}.tsv");
        }
    }
}
