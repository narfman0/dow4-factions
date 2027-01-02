using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;

namespace DoW4Factions
{
    /// <summary>
    /// The plugin's own messages in the player's language (plugin/lang/&lt;code&gt;.json, put in by Lang.cs). The English text in the code is the key;
    /// a text without a translation, and every text while the game runs in English, comes out as it is written. tools/lang_check.py reads the
    /// calls of T and Word out of the source: give them one literal, no $"...". No game types in here: tools/gate_check uses it outside the game.
    /// </summary>
    internal static class Say
    {
        /// <summary>English -> the language the game runs in; null = English.</summary>
        internal static volatile IReadOnlyDictionary<string, string> Table;

        /// <summary>A message as the player saw it -> its English, for the log.</summary>
        static readonly ConcurrentDictionary<string, string> Seen = new ConcurrentDictionary<string, string>(StringComparer.Ordinal);

        /// <summary>The message with {0}, {1} ... filled in.</summary>
        internal static string T(string english, params object[] a)
        {
            var t = Word(english);
            if (ReferenceEquals(t, english)) return Fill(english, a);
            string shown;
            try
            {
                shown = Fill(t, a);
            }
            catch (FormatException)
            {
                return Fill(english, a);
            }

            if (Seen.Count < 500) Seen[shown] = Fill(english, a);
            return shown;
        }

        /// <summary>The same without anything to fill in.</summary>
        internal static string Word(string english) => Table is { } t && t.TryGetValue(english, out var s) ? s : english;

        /// <summary>What the log says for a message: it goes to somebody who may not read the player's language.</summary>
        internal static string English(string shown) => Seen.TryGetValue(shown, out var e) ? e : shown;

        static string Fill(string s, object[] a) => a.Length == 0 ? s : string.Format(CultureInfo.InvariantCulture, s, a);
    }
}
