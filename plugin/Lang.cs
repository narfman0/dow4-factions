using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using Il2CppInterop.Runtime;
using KingArt.Localization.Internal.Text;

namespace DoW4Factions
{
    /// <summary>
    /// The packs' texts in the language the game's texts are in. lang/&lt;code&gt;.json in a pack's folder (code = the game's: de-DE, pt-BR ...):
    ///
    ///   "own"       English text of the pack -> its translation: names, descriptions, commanders, resource, colour schemes. The same English
    ///               is the same text everywhere, and when it changes the old translation does not fit any more, so none is shown.
    ///   "borrowed"  key of the donor's text -> [code of the English it was made from, translation]. These are texts the pack takes from its
    ///               donor with words exchanged (names.json "words"). Exchanging words works in English only, so here stands the whole text.
    ///
    /// What has no translation is shown in English. English itself never comes here: Foreign is false and everything goes the old way. The files lie in
    /// a folder of their own so that the codes two players compare (Online.RulesHash, *.json beside pack.json) are the same in every language.
    /// A change of language in the settings needs nothing but a look: the game asks for every text again. docs/pack-authoring.md, tools/lang_check.py.
    /// </summary>
    internal static class Lang
    {
        sealed class Texts
        {
            public readonly Dictionary<string, string> Own = new Dictionary<string, string>(StringComparer.Ordinal);
            public readonly Dictionary<string, string> Borrowed = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        }

        static readonly Dictionary<string, Texts> None = new Dictionary<string, Texts>();
        /// <summary>Pack id -> its texts in the language in use. Replaced as a whole: the battle's thread reads it too.</summary>
        static volatile Dictionary<string, Texts> _packs = None;
        static volatile LocalizationTextManager _manager;
        static IntPtr _info;
        static int _errors, _offset = -1;

        /// <summary>The game's texts are in another language than English.</summary>
        internal static volatile bool Foreign;
        internal static string Code = "";

        /// <summary>Before every text: has the language changed?</summary>
        internal static void Look(LocalizationTextManager m)
        {
            try
            {
                // asked before every text: a look at the pointer makes no object
                if (_offset < 0) _offset = (int)IL2CPP.il2cpp_field_get_offset(IL2CPP.GetIl2CppField(Il2CppClassPointerStore<LocalizationTextManager>.NativeClassPtr, "_currentLang"));
                var now = System.Runtime.InteropServices.Marshal.ReadIntPtr(m.Pointer + _offset);
                if (now == _info || now == IntPtr.Zero) return;
                var info = m._currentLang;
                _manager = m;
                _info = now;
                Use(info.LanguageId ?? "");
            }
            catch (Exception e)
            {
                if (_errors++ == 0) Plugin.Note("language: could not be read: " + e);
            }
        }

        static void Use(string code)
        {
            if (code == Code) return;
            Code = code;
            bool foreign = code.Length > 0 && !code.StartsWith("en", StringComparison.OrdinalIgnoreCase);
            var packs = None;
            Dictionary<string, string> plugin = null;
            var said = new List<string>();
            if (foreign)
            {
                packs = new Dictionary<string, Texts>(StringComparer.Ordinal);
                plugin = OwnMessages(code);
                foreach (var p in Packs.All)
                {
                    var f = Path.Combine(p.Dir, "lang", code + ".json");
                    if (!File.Exists(f))
                    {
                        said.Add(p.Id + " none");
                        continue;
                    }

                    try
                    {
                        var t = packs[p.Id] = Read(File.ReadAllText(f));
                        said.Add($"{p.Id} {t.Own.Count}+{t.Borrowed.Count}");
                    }
                    catch (Exception e)
                    {
                        said.Add(p.Id + " unreadable");
                        Plugin.Note($"language: {p.Id}/lang/{code}.json is not used: {e.Message}");
                    }
                }
            }

            _packs = packs;
            Say.Table = plugin;
            Foreign = foreign;
            Plugin.Note($"language: the game's texts are in {code}" + (foreign ? $"; texts of the packs (own+borrowed): {string.Join(", ", said)}; of the plugin: {plugin?.Count ?? 0}" : ""));
        }

        static Texts Read(string json)
        {
            using var doc = JsonDocument.Parse(json, PackFolders.Json);
            var t = new Texts();
            if (doc.RootElement.TryGetProperty("own", out var own))
                foreach (var e in own.EnumerateObject())
                    if (e.Value.GetString() is { Length: > 0 } s) t.Own[e.Name] = s;
            if (doc.RootElement.TryGetProperty("borrowed", out var borrowed))
                foreach (var e in borrowed.EnumerateObject())
                    if (e.Value.GetArrayLength() == 2 && e.Value[1].GetString() is { Length: > 0 } s) t.Borrowed[e.Name] = s;
            return t;
        }

        /// <summary>plugin/lang/&lt;code&gt;.json, inside the DLL; a file lang/&lt;code&gt;.json beside the DLL goes before it (to try a correction).</summary>
        static Dictionary<string, string> OwnMessages(string code)
        {
            try
            {
                var f = Path.Combine(Path.GetDirectoryName(typeof(Lang).Assembly.Location) ?? "", "lang", code + ".json");
                string json = null;
                if (File.Exists(f)) json = File.ReadAllText(f);
                else
                {
                    using var s = typeof(Lang).Assembly.GetManifestResourceStream("lang/" + code + ".json");
                    if (s == null) return null;
                    using var r = new StreamReader(s);
                    json = r.ReadToEnd();
                }

                var own = Read(json).Own;
                foreach (var english in new List<string>(own.Keys))
                {
                    if (Holes(english) == Holes(own[english])) continue;
                    Plugin.Note($"language: {code}: a message of the plugin stays English, its {{0}} {{1}} are not those of the English one: {english}");
                    own.Remove(english);
                }

                return own;
            }
            catch (Exception e)
            {
                Plugin.Note($"language: the plugin's own messages in {code} are not used: {e.Message}");
                return null;
            }
        }

        static string Holes(string s)
        {
            var l = new SortedSet<string>(StringComparer.Ordinal);
            foreach (System.Text.RegularExpressions.Match m in System.Text.RegularExpressions.Regex.Matches(s, "[{][^}]*[}]?|[}]")) l.Add(m.Value);
            return string.Join(" ", l);
        }

        /// <summary>A text of the pack's own, in the language in use; <paramref name="english"/> when there is no translation.</summary>
        internal static string Own(Pack p, string english)
        {
            if (!Foreign || string.IsNullOrEmpty(english)) return english;
            return _packs.TryGetValue(p.Id, out var t) && t.Own.TryGetValue(english, out var s) ? s : Say.Word(english);
        }

        /// <summary>A text of the donor's as the pack's player reads it. <paramref name="key"/>: the donor's key; <paramref name="text"/>: what the game
        /// has for it. Returns <paramref name="text"/> itself when it is right for the pack as it is.</summary>
        internal static string Borrowed(Pack p, string key, string text)
        {
            if (!Foreign) return Names.Reword(p, text);
            if (_packs.TryGetValue(p.Id, out var t) && t.Borrowed.TryGetValue(key, out var s)) return s;
            // no translation: English about the pack's own things, rather than the player's language about the donor's
            var english = English(key);
            if (english == null) return text;
            var own = Names.Reword(p, english);
            return ReferenceEquals(own, english) ? text : own;
        }

        /// <summary>The game's English text; it keeps those loaded as its second choice.</summary>
        static string English(string key)
        {
            var t = _manager?._fallbackTable;
            return t != null && t.TryGetValue(key, out var d) ? d?.LocalizedText : null;
        }
    }
}
