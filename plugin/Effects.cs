using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace DoW4Factions
{
    /// <summary>A pack's effects.json. Pictures and sound only: nothing in it reaches the simulation (docs/effects-plan.md).</summary>
    public sealed class Effects
    {
        internal List<ShotRule> Shots = new List<ShotRule>();
        internal readonly List<ExtraRule> Extras = new List<ExtraRule>();

        internal static Effects Load(string dir, string name = "effects.json")
        {
            var r = new Effects();
            var file = Path.Combine(dir, name);
            if (!File.Exists(file)) return r;
            using var doc = JsonDocument.Parse(File.ReadAllText(file), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            foreach (var p in doc.RootElement.EnumerateObject())
                switch (p.Name)
                {
                    case "shots": r.Shots = DoW4Factions.Shots.Load(p.Value); break;
                    case "glow": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Glow)); break;
                    case "damage": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Damage)); break;
                    case "engine": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Engine)); break;
                    case "note": break;
                    default: throw new Exception("not known: " + p.Name);
                }

            return r;
        }
    }
}
