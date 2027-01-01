// Which pack folders the plugin takes (plugin/PackFolders.cs), on made-up plugin folders, without the game: tools/pack_folders_check.sh
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using DoW4Factions;

static class Program
{
    static int _run, _bad;

    /// <summary>installed: "DoW4Eldar/eld 0.8.0" = plugins/DoW4Eldar with a DLL and packs/eld; no version = no needs-plugin.txt; "-DoW4X/..." = no DLL there.
    /// want: the folders taken, in order; left: how many lines name one left out.</summary>
    static void Case(string what, string running, string[] installed, string[] want, int left = 0)
    {
        var root = Directory.CreateTempSubdirectory("packs").FullName;
        try
        {
            foreach (var i in installed)
            {
                var a = i.TrimStart('-').Split(' ');
                var at = a[0].Split('/');
                var top = Path.Combine(root, at[0]);
                var dir = Path.Combine(top, "packs", at[1]);
                Directory.CreateDirectory(dir);
                if (!i.StartsWith('-')) File.WriteAllText(Path.Combine(top, "DoW4Factions.dll"), "");
                File.WriteAllText(Path.Combine(dir, "pack.json"), at[1] == "broken" ? "{" : at[1] == "other" ? "{\"id\": \"other\"}" : $"// a comment\n{{\"id\": \"{at[1].Split('-')[0]}\", \"donor\": \"Ork\"}}");
                if (a.Length > 1) File.WriteAllText(Path.Combine(dir, "needs-plugin.txt"), a[1] + "\n");
            }

            var notes = new List<string>();
            var got = PackFolders.Find(root, Path.Combine(root, running), notes.Add).Select(d => Path.GetRelativePath(root, d).Replace("/packs/", "/")).ToList();
            bool ok = got.SequenceEqual(want) && notes.Count == left;
            _run++;
            if (!ok) _bad++;
            Console.WriteLine($"{(ok ? "ok  " : "FAIL")} {what}: {string.Join(", ", got)}{(notes.Count > 0 ? " | " + string.Join(" | ", notes) : "")}{(ok ? "" : $"   (wanted {string.Join(", ", want)}, {left} left out)")}");
        }
        finally
        {
            Directory.Delete(root, true);
        }
    }

    static int Main()
    {
        Case("the old layout alone", "DoW4Factions", new[] { "DoW4Factions/tau 0.7.0", "DoW4Factions/eld 0.7.0" }, new[] { "DoW4Factions/eld", "DoW4Factions/tau" });
        Case("one faction zip", "DoW4Eldar", new[] { "DoW4Eldar/eld 0.8.0" }, new[] { "DoW4Eldar/eld" });
        Case("two faction zips", "DoW4Tau", new[] { "DoW4Tau/tau 0.8.0", "DoW4Eldar/eld 0.8.0" }, new[] { "DoW4Eldar/eld", "DoW4Tau/tau" });
        Case("the order is the ids', not the folders'", "DoW4Zoo", new[] { "DoW4Zoo/aaa 0.8.0", "DoW4Ant/zzz 0.8.0" }, new[] { "DoW4Zoo/aaa", "DoW4Ant/zzz" });
        Case("new beside 0.7.0", "DoW4Eldar", new[] { "DoW4Factions/eld 0.7.0", "DoW4Factions/tau 0.7.0", "DoW4Eldar/eld 0.8.0" }, new[] { "DoW4Eldar/eld", "DoW4Factions/tau" }, 1);
        Case("an older zip beside a newer old layout", "DoW4Factions", new[] { "DoW4Factions/eld 0.9.0", "DoW4Eldar/eld 0.8.0" }, new[] { "DoW4Factions/eld" }, 1);
        Case("0.10 is newer than 0.9", "DoW4Aaa", new[] { "DoW4Aaa/eld 0.9.0", "DoW4Bbb/eld 0.10.0" }, new[] { "DoW4Bbb/eld" }, 1);
        Case("a version goes before none", "DoW4Factions", new[] { "DoW4Factions/eld", "DoW4Eldar/eld 0.8.0" }, new[] { "DoW4Eldar/eld" }, 1);
        Case("the same version: beside the running DLL", "DoW4Zzz", new[] { "DoW4Aaa/eld 0.8.0", "DoW4Zzz/eld 0.8.0" }, new[] { "DoW4Zzz/eld" }, 1);
        Case("no version twice: beside the running DLL", "DoW4Zzz", new[] { "DoW4Aaa/eld", "DoW4Zzz/eld" }, new[] { "DoW4Zzz/eld" }, 1);
        Case("the same version, neither beside it: first by name", "DoW4Mmm", new[] { "DoW4Zzz/eld 0.8.0", "DoW4Aaa/eld 0.8.0", "DoW4Mmm/tau 0.8.0" }, new[] { "DoW4Aaa/eld", "DoW4Mmm/tau" }, 1);
        Case("three times", "DoW4Aaa", new[] { "DoW4Aaa/eld 0.7.0", "DoW4Bbb/eld 0.8.0", "DoW4Ccc/eld 0.6.0" }, new[] { "DoW4Bbb/eld" }, 2);
        Case("twice in one folder", "DoW4Factions", new[] { "DoW4Factions/eld 0.8.0", "DoW4Factions/eld-copy 0.8.0" }, new[] { "DoW4Factions/eld" }, 1);
        Case("a faction's folder without a DLL", "DoW4Factions", new[] { "DoW4Factions/tau 0.8.0", "-DoW4Eldar/eld 0.8.0" }, new[] { "-DoW4Eldar/eld".TrimStart('-'), "DoW4Factions/tau" });
        Case("another mod's packs are left alone, a broken one of ours is not", "DoW4Factions", new[] { "DoW4Factions/broken", "-ModKit/other", "-ModKit/broken" }, new[] { "DoW4Factions/broken" });
        Case("the DLL in plugins itself", ".", new[] { "./eld" }, new[] { Path.Combine("packs", "eld") });
        Console.WriteLine($"{_run} checks, {_bad} failed");
        return _bad == 0 ? 0 : 1;
    }
}
