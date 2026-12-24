using System;
using System.Collections.Generic;
using System.IO;
using KingArt.BattleLib.Config;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>Test: write every unit / structure / construction option / upgrade / research of a stock faction with
    /// the ids inside (debug/dump_&lt;faction&gt;.txt). The first thing to read before mapping a pack onto a donor.</summary>
    internal static class DataDump
    {
        internal static string Faction = "";
        static bool _done;

        static bool Interesting(string s) =>
            s.Length > 3 && s.Length < 120 && s.IndexOf(' ') < 0 && s.IndexOf('_') > 0;

        static void Dump(StreamWriter w, string kind, string id, Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase o)
        {
            w.WriteLine($"## {kind} {id} ({Graph.Runtime(o).GetType().Name})");
            var seen = new HashSet<string>();
            var v = new Graph.Visitor
            {
                Seen = (p, s) =>
                {
                    if (!Interesting(s)) return;
                    var line = $"  {p} = {s}";
                    if (seen.Add(line)) w.WriteLine(line);
                },
                MaxDepth = 10,
            };
            try
            {
                Graph.Walk(o, v);
            }
            catch (Exception e)
            {
                w.WriteLine("  ! " + e.Message);
            }
        }

        public static void Run()
        {
            if (string.IsNullOrEmpty(Faction) || _done) return;
            _done = true;
            foreach (var name in Faction.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries))
            {
                if (!Enum.TryParse<Faction>(name, true, out var f))
                {
                    Plugin.Note("dump: unknown faction " + name);
                    continue;
                }

                var path = Path.Combine(Plugin.DebugDir, "dump_" + f + ".txt");
                try
                {
                    using var w = new StreamWriter(path, false) { AutoFlush = true };
                    int n = 0;
                    foreach (var kv in UnitData.DataByName)
                    {
                        var u = kv.Value;
                        if (u == null || u.SimulationData == null || u.SimulationData.Faction != f) continue;
                        string models = "";
                        try
                        {
                            for (int i = 0; i < u.Models.Count; i++) models += $" model {u.Models[i].Model?._identifier} x{u.Models[i].Amount}";
                            for (int i = 0; i < u.Vehicles.Count; i++) models += $" vehicle {u.Vehicles[i].Vehicle?._identifier} x{u.Vehicles[i].Amount}";
                        }
                        catch
                        {
                        }

                        Dump(w, "unit" + (u.SimulationData.IsHeroUnit ? " HERO" : "") + models, kv.Key, u);
                        n++;
                    }

                    foreach (var kv in StructureData.DataByName)
                    {
                        var s = kv.Value;
                        if (s == null || s.SimulationData == null || s.SimulationData.Faction != f) continue;
                        Dump(w, "structure", kv.Key, s);
                        n++;
                    }

                    foreach (var kv in ConstructionOptionData.DataByName)
                    {
                        var c = kv.Value;
                        if (c == null || c.SimulationData == null || c.SimulationData.Faction != f) continue;
                        Dump(w, "construction " + c.SimulationData.Provider, kv.Key, c);
                        n++;
                    }

                    foreach (var kv in UpgradeData.DataByName)
                    {
                        var c = kv.Value;
                        if (c == null || c.SimulationData == null || c.SimulationData.Faction != f) continue;
                        Dump(w, "upgrade", kv.Key, c);
                        n++;
                    }

                    Plugin.Note($"dump {f}: {n} entries -> {path}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"dump {f} failed: {e}");
                }
            }
        }
    }
}
