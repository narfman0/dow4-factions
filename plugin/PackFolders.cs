using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.Json;

namespace DoW4Factions
{
    /// <summary>
    /// Where the packs are. Every faction's zip has a folder of its own under BepInEx/plugins (DoW4Eldar/, DoW4Tau/ ...) with a copy of the plugin and
    /// packs/&lt;id&gt;/ in it. BepInEx runs the copy with the highest version only, so that one looks in all folders, DoW4Factions/packs/ (the only place
    /// up to 0.7.0) among them. No game types in here: tools/pack_folders_check.sh tries it without the game.
    /// </summary>
    internal static class PackFolders
    {
        /// <summary>BepInEx/plugins/&lt;this&gt;: the plugin alone, packs of the old layout, and everything the plugin writes, whichever copy of it runs.</summary>
        internal const string Home = "DoW4Factions";

        internal static readonly JsonDocumentOptions Json = new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };

        sealed class Found
        {
            public string Dir, Id, Name;
            public Version Needs;
            public bool Beside;
        }

        /// <summary>The folder of every pack to load, each id once, in the order of the ids: two players whose folders differ get the same order.
        /// An id that is there twice: the higher version in needs-plugin.txt (no file = the lowest), then the one beside the running plugin, then
        /// the first folder by name. The others stay where they are and <paramref name="note"/> names them.</summary>
        internal static List<string> Find(string plugins, string running, Action<string> note)
        {
            var all = new List<Found>();
            var tops = new List<string>(Directory.Exists(plugins) ? Directory.GetDirectories(plugins) : Array.Empty<string>());
            if (!tops.Exists(t => Same(t, running))) tops.Add(running);      // the DLL may lie in plugins/ itself, or deeper
            foreach (var top in tops)
            {
                var packs = Path.Combine(top, "packs");
                if (!Directory.Exists(packs)) continue;
                bool ours = Same(top, running) || string.Equals(Path.GetFileName(top), Home, StringComparison.OrdinalIgnoreCase) || File.Exists(Path.Combine(top, "DoW4Factions.dll"));
                foreach (var d in Directory.GetDirectories(packs))
                {
                    var file = Path.Combine(d, "pack.json");
                    if (!File.Exists(file)) continue;
                    var id = IdOf(file, out bool donor);
                    if (!ours && (id == null || !donor)) continue;      // another mod's folder with the same name
                    all.Add(new Found { Dir = d, Id = id ?? Path.GetFileName(d), Needs = Needs(d), Beside = Same(top, running), Name = Path.GetFileName(top) + "/packs/" + Path.GetFileName(d) });
                }
            }

            var use = new List<string>();
            foreach (var g in all.GroupBy(f => f.Id, StringComparer.Ordinal).OrderBy(g => g.Key, StringComparer.Ordinal))
            {
                var l = g.OrderByDescending(f => f.Needs).ThenByDescending(f => f.Beside).ThenBy(f => f.Name, StringComparer.OrdinalIgnoreCase).ToList();
                use.Add(l[0].Dir);
                foreach (var f in l.Skip(1)) note($"pack {g.Key}: found twice: {Say(l[0])} is used, {Say(f)} is left out");
            }

            return use;
        }

        static string Say(Found f) => $"{f.Name} ({(f.Needs == null ? "no version" : f.Needs.ToString())})";

        static bool Same(string a, string b) => string.Equals(Path.GetFullPath(a).TrimEnd('/', '\\'), Path.GetFullPath(b).TrimEnd('/', '\\'), StringComparison.OrdinalIgnoreCase);

        static Version Needs(string dir)
        {
            try
            {
                var f = Path.Combine(dir, NeedsFile);
                return File.Exists(f) && Version.TryParse(File.ReadAllText(f).Trim(), out var v) ? v : null;
            }
            catch (IOException)
            {
                return null;
            }
        }

        /// <summary>Written by tools/package_pack.py: the version of the plugin a pack was packed with.</summary>
        internal const string NeedsFile = "needs-plugin.txt";

        /// <summary>null: not readable. Loading it then says what is wrong.</summary>
        static string IdOf(string file, out bool donor)
        {
            donor = false;
            try
            {
                using var doc = JsonDocument.Parse(File.ReadAllText(file), Json);
                donor = doc.RootElement.TryGetProperty("donor", out _);
                return doc.RootElement.GetProperty("id").GetString();
            }
            catch (Exception)
            {
                return null;
            }
        }
    }
}
