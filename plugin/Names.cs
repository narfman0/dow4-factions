using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace DoW4Factions
{
    /// <summary>
    /// Texts: each pack's names.json maps game text keys to its own texts. Keys carrying the pack's infix are always
    /// answered; donor keys only while the local player plays that pack.
    /// </summary>
    internal static class Names
    {
        static readonly HashSet<string> Logged = new HashSet<string>();
        static StreamWriter _keys;
        internal static int Replaced;
        static readonly string[] Suffixes = { "_name", "_description", "_role", "_title", "_short" };

        public static void Init()
        {
            if (Plugin.CensusOn) _keys = new StreamWriter(Path.Combine(Plugin.DebugDir, "lockeys.tsv"), false) { AutoFlush = true };
        }

        public static void Load(Pack p)
        {
            var path = Path.Combine(p.Dir, "names.json");
            if (!File.Exists(path)) return;
            try
            {
                using var doc = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions { AllowTrailingCommas = true, CommentHandling = JsonCommentHandling.Skip });
                foreach (var e in doc.RootElement.GetProperty("names").EnumerateObject()) p.Names[e.Name] = e.Value.GetString();
                if (doc.RootElement.TryGetProperty("prefixes", out var pre))
                {
                    foreach (var e in pre.EnumerateObject()) p.NamePrefixes.Add((e.Name, e.Value.GetString()));
                    p.NamePrefixes.Sort((a, b) => b.prefix.Length.CompareTo(a.prefix.Length));
                }

                if (doc.RootElement.TryGetProperty("words", out var words))
                    foreach (var w in words.EnumerateArray())
                        if (w.GetArrayLength() == 2) p.Words.Add((w[0].GetString(), w[1].GetString()));
                p.Words.Sort((a, b) => b.from.Length.CompareTo(a.from.Length));
            }
            catch (Exception e)
            {
                Plugin.Note($"{p.Id}: names.json unreadable: {e.Message}");
            }
        }

        static readonly Dictionary<string, string> Fallback = new Dictionary<string, string>(StringComparer.Ordinal);

        /// <summary>LocalizeString prefix: a twin's key without a text of its own asks for its donor original's text.</summary>
        public static void LocalizeKey(ref string key)
        {
            if (key == null || Packs.All.Count == 0) return;
            try
            {
                if (Fallback.TryGetValue(key, out var donor))
                {
                    if (donor != null) key = donor;
                    return;
                }

                var p = Packs.OfKey(key);
                if (p == null || p.Names.ContainsKey(key) || key == p.NameKey)
                {
                    if (Fallback.Count < 20000) Fallback[key] = null;
                    return;
                }

                foreach (var suffix in Suffixes)
                {
                    if (!key.EndsWith(suffix, StringComparison.Ordinal)) continue;
                    var b = key.Substring(0, key.Length - suffix.Length);
                    if (Packs.ToDonor.TryGetValue(b, out var ob)) donor = ob + suffix;
                    break;
                }

                donor ??= key.Replace(p.Infix, p.DonorInfix);
                Fallback[key] = donor;
                key = donor;
            }
            catch
            {
            }
        }

        /// <summary>A text key answered later than the fallback was cached (aliases are added when a pack is first prepared).</summary>
        internal static void ForgetFallbacks() => Fallback.Clear();

        /// <summary>A unit's or building's text of the donor while a stock slot of that faction is in the battle: it is about that
        /// slot's units, since the pack's own carry the pack's ids. It stays as it is.</summary>
        static bool OfStockSlot(Pack p, string key) =>
            Packs.StockInBattle(p.Donor) && (key.IndexOf("unit" + p.DonorInfix, StringComparison.OrdinalIgnoreCase) >= 0 || key.IndexOf("bdg" + p.DonorInfix, StringComparison.OrdinalIgnoreCase) >= 0);

        /// <summary>Faction-wide donor texts (resource, stratagems, veterancy, HUD) the pack's player reads about his own faction.</summary>
        static bool FactionText(Pack p, string key)
        {
            var k = key.ToLowerInvariant();
            var w = p.DonorWord;
            // the Mechanicus network's tooltips name no faction in their keys; "condition_override_spm_has_advanced_production3" names a building
            if ((w == "adm" && k.Contains("noosphere")) || (k.StartsWith("condition_", StringComparison.Ordinal) && k.Contains("_" + w + "_"))) return true;
            return k.Contains("strat_" + w) || k.Contains(w + "_stratagem") || k.Contains("vet_" + w) || k.Contains("resource_" + w) ||
                   k.Contains("abi_" + w) || k.Contains("upg_" + w) || k.Contains("res_" + w) || k.Contains("buff_" + w) || k.Contains("unit_" + w) || k.Contains("bdg_" + w);
        }

        /// <summary>Keys that carry a display name: "&lt;id&gt;_name" (units, buildings, upgrades, research) and
        /// "tooltip_&lt;id&gt;_title" (abilities: tooltip_abi_spm_..._title, seen in the unit data's ToolTipLocaKeyName).
        /// id = the part a names.json prefix is matched against.</summary>
        static bool NamedId(string key, out string id)
        {
            id = key;
            if (key.EndsWith("_name", StringComparison.Ordinal)) return true;
            if (key.StartsWith("tooltip_", StringComparison.Ordinal) && key.EndsWith("_title", StringComparison.Ordinal))
            {
                id = key.Substring(8);
                return true;
            }

            return false;
        }

        /// <summary>The name the pack gives one of its ids; null = none.</summary>
        internal static string Of(Pack p, string id) => English(p, id) is { } n ? Lang.Own(p, n) : null;

        static string English(Pack p, string id) => p.Names.TryGetValue(id + "_name", out var n) || ByPrefix(p, id, out n) ? n : null;

        /// <summary>A text of the plugin's with the name of one of the pack's things in it, under a key of its own. <paramref name="otherwise"/>: when that has no name.</summary>
        internal static void Compose(Pack p, string key, string english, string id, string otherwise)
        {
            if (p.Names.TryAdd(key, string.Format(english, English(p, id) ?? otherwise))) p.Composed[key] = (english, id, otherwise);
        }

        /// <summary>A text from names.json, or one the plugin has added to it, in the player's language.</summary>
        static string Shown(Pack p, string key, string english)
        {
            if (!Lang.Foreign) return english;
            return p.Composed.TryGetValue(key, out var c) ? Say.T(c.english, Of(p, c.id) ?? Say.Word(c.otherwise)) : Lang.Own(p, english);
        }

        static bool ByPrefix(Pack p, string key, out string name)
        {
            foreach (var (prefix, n) in p.NamePrefixes)
            {
                if (!key.StartsWith(prefix, StringComparison.OrdinalIgnoreCase)) continue;
                name = n;
                return true;
            }

            name = null;
            return false;
        }

        /// <summary>
        /// Some abilities take name and text from a shared entry instead of their own id (the Gretchin's repair reads
        /// "tooltip_abi_com_repair_title"), so a name the pack gives the twin was never asked for. It is asked for when the pack has one.
        /// </summary>
        internal static void OwnTooltip(Pack p, KingArt.Data.AbstractAbilityData a)
        {
            var id = a._identifier;
            if (!string.IsNullOrEmpty(a.ToolTipLocaKeyNameOverride) && (p.Names.ContainsKey("tooltip_" + id + "_title") || ByPrefix(p, id, out _)))
            {
                Plugin.Note($"names {p.Id}: {id} has a name of its own, not that of {a.ToolTipLocaKeyNameOverride}");
                a.ToolTipLocaKeyNameOverride = a.DoNotAppendToolTipFormat ? "tooltip_" + id + "_title" : null;   // with that switch on the entry is the whole key
            }

            if (!string.IsNullOrEmpty(a.ToolTipLocaKeyDescriptionOverride) && p.Names.ContainsKey("tooltip_" + id + "_content")) 
                a.ToolTipLocaKeyDescriptionOverride = a.DoNotAppendToolTipFormat ? "tooltip_" + id + "_content" : null;
        }

        static bool Word(char c) => char.IsLetterOrDigit(c);

        /// <summary>Whether the word f stands at s[i] as a word of its own ("Ork" is not in "Orky"); a plural s or z behind it
        /// ("Deffkoptas", "Mekboyz") belongs to it. end = the first character after it.</summary>
        static bool Stands(string s, int i, string f, out int end, out bool plural)
        {
            end = i + f.Length;
            plural = false;
            if (f.Length == 0 || end > s.Length || string.CompareOrdinal(s, i, f, 0, f.Length) != 0) return false;
            if (Word(f[0]) && i > 0 && Word(s[i - 1])) return false;
            if (!Word(f[f.Length - 1]) || end == s.Length || !Word(s[end])) return true;
            if ((s[end] != 's' && s[end] != 'z') || (end + 1 < s.Length && Word(s[end + 1]))) return false;
            plural = true;
            end++;
            return true;
        }

        /// <summary>The "!" of "Waaagh!" can be the end of a sentence too: true when three words or more lead up to the word at
        /// s[from] (a title or a label has fewer) and the text ends at s[end] or goes on with a capital.</summary>
        static bool EndsSentence(string s, int from, int end)
        {
            int i = end;
            while (i < s.Length && s[i] == ' ') i++;
            if (i < s.Length && s[i] != '\n' && (i == end || !char.IsUpper(s[i]))) return false;
            int words = 0;
            for (i = from - 1; i >= 0 && ".!?\n>".IndexOf(s[i]) < 0; i--)
                if (s[i] != ' ' && (i == 0 || s[i - 1] == ' ' || s[i - 1] == '\n' || s[i - 1] == '>')) words++;
            return words >= 3;
        }

        /// <summary>One pass over the text, longest word first at each position: a replacement is never replaced again
        /// ("Space Marine" -> "Chaos Space Marine" would otherwise hit its own output). Whole words only; tools/text_check.py
        /// has the same rules and says without the game what they make of every text: change both.</summary>
        internal static string Reword(Pack p, string s)
        {
            if (string.IsNullOrEmpty(s) || p.Words.Count == 0) return s;
            System.Text.StringBuilder sb = null;
            int i = 0, copied = 0;
            while (i < s.Length)
            {
                bool hit = false;
                foreach (var (f, t) in p.Words)
                {
                    if (!Stands(s, i, f, out int end, out bool plural)) continue;
                    sb ??= new System.Text.StringBuilder(s.Length + 32);
                    sb.Append(s, copied, i - copied).Append(t);
                    char last = t.Length == 0 ? ' ' : t[t.Length - 1];
                    if (plural && Word(last) && "sSz".IndexOf(last) < 0) sb.Append('s');
                    if (f[f.Length - 1] == '!' && Word(last) && EndsSentence(s, i, end)) sb.Append('.');
                    i = end;
                    copied = i;
                    hit = true;
                    break;
                }

                if (!hit) i++;
            }

            if (sb == null) return s;
            sb.Append(s, copied, s.Length - copied);
            return sb.ToString();
        }

        /// <summary>LocalizeString postfix. __state = the key as it was asked (the prefix may have redirected it to the donor's).</summary>
        public static void Localize(string __state, ref string __result)
        {
            var key = __state;
            if (key == null || Packs.All.Count == 0) return;
            if (Painter.Labels.TryGetValue(key, out var label))
            {
                __result = Painter.Shown(key, label);
                return;
            }

            try
            {
                if (StockTransports.Text(key, out var stock))
                {
                    __result = Say.Word(stock);
                    return;
                }

                var own = Packs.OfKey(key);
                if (own != null)
                {
                    if (key == own.NameKey)
                    {
                        __result = Online.Label(own);
                        return;
                    }

                    string src;
                    if (own.Names.TryGetValue(key, out var v))
                    {
                        __result = Shown(own, key, v);
                        Replaced++;
                        src = "pack";
                    }
                    else if (NamedId(key, out var idKey) && ByPrefix(own, idKey, out var pv))
                    {
                        own.Names[key] = pv;
                        __result = Lang.Own(own, pv);
                        Replaced++;
                        src = "prefix";
                    }
                    else
                    {
                        // the game's answer for the donor's key (LocalizeKey sent it there); nothing, or the key
                        // handed back, means the twin has no text at all
                        src = null;
                        if (_keys != null && !Logged.Contains(key))
                            src = string.IsNullOrEmpty(__result) || __result.IndexOf(key, StringComparison.OrdinalIgnoreCase) >= 0 ||
                                  __result.IndexOf(key.Replace(own.Infix, own.DonorInfix), StringComparison.OrdinalIgnoreCase) >= 0 ? "none" : "donor";
                        // a twin's text borrowed from the donor: reword it
                        if (__result != null && own.Words.Count > 0) __result = Lang.Borrowed(own, Fallback.TryGetValue(key, out var asked) && asked != null ? asked : key.Replace(own.Infix, own.DonorInfix), __result);
                    }

                    // census: every key of a pack that was asked, the text it got and where that came from
                    if (_keys != null && Logged.Count < 4000 && Logged.Add(key))
                        _keys.WriteLine(key + "\t" + (__result ?? "").Replace("\n", "\\n").Replace("\t", " ") + "\t" + (src ?? "donor"));
                    return;
                }

                var local = Packs.Local;
                if (local == null) return;
                string how = "";
                // the donor's own units on the field, not ours
                if (OfStockSlot(local, key)) how = "stock";
                else if (local.Names.TryGetValue(key, out var lv))
                {
                    __result = Shown(local, key, lv);
                    Replaced++;
                    how = "pack";
                }
                else if (Resource.Text(local, key, ref __result))
                {
                    // the donor's resource under the pack's name (pack.json "resource": meter tooltip, hints)
                    Replaced++;
                    how = "resource";
                }
                else if (__result != null && local.Words.Count > 0 && FactionText(local, key))
                {
                    __result = Lang.Borrowed(local, key, __result);
                    Replaced++;
                    how = "words";
                }

                // census: the donor's keys, the text the player gets and why
                if (_keys != null && Logged.Count < 4000 && (key.IndexOf(local.DonorWord, StringComparison.OrdinalIgnoreCase) >= 0 || Resource.AboutResource(key)) && Logged.Add(key))
                    _keys.WriteLine(key + "\t" + (__result ?? "").Replace("\n", "\\n").Replace("\t", " ") + "\t" + how);
            }
            catch
            {
            }
        }

        /// <summary>Prefix wrapper that remembers the asked key for the postfix.</summary>
        public static void LocalizePre(KingArt.Localization.Internal.Text.LocalizationTextManager __instance, ref string key, out string __state)
        {
            Lang.Look(__instance);
            if (key != null) key = Painter.TextKey(key);
            Hints.TextKey(ref key);
            __state = key;
            LocalizeKey(ref key);
        }
    }
}
