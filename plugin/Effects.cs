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
        internal List<BlastRule> Flying = new List<BlastRule>(), Blasts = new List<BlastRule>();
        /// <summary>Effects on the donor's own list of a model (a burst of an ability or status) in another size or colour, by asset id.</summary>
        internal readonly Dictionary<string, (EffectColour.Tone tone, EffectColour.Form form)> Instead = new Dictionary<string, (EffectColour.Tone, EffectColour.Form)>(StringComparer.Ordinal);
        internal readonly List<ExtraRule> Extras = new List<ExtraRule>();
        /// <summary>The vapour over the ground a fallen giant has spoilt (Giants.cs): without it the game's grey steam.</summary>
        internal EffectColour.Tone FallColour;
        internal EffectColour.Form FallForm;
        /// <summary>Another effect of the game for it, by asset id; and how many places it comes from: in the middle, and on rings round it.</summary>
        internal string FallEffect;
        internal int[] FallRings;
        /// <summary>The signs of its abilities on those they hit (Marks.cs).</summary>
        internal List<MarkRule> Marks = new List<MarkRule>();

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
                    case "flying": r.Flying = BlastRule.Load(p.Value, "flying"); break;
                    case "blasts": r.Blasts = BlastRule.Load(p.Value, "blasts"); break;
                    case "aura": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Aura)); break;
                    case "glow": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Glow)); break;
                    case "damage": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Damage)); break;
                    case "marks": r.Marks = MarkRule.Load(p.Value); break;
                    case "engine": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Engine)); break;
                    case "work": r.Extras.AddRange(ExtraRule.Load(p.Value, ExtraRule.Kinds.Work)); break;
                    case "bursts":
                        foreach (var x in p.Value.EnumerateArray())
                        {
                            EffectColour.Tone tone = null;
                            EffectColour.Form form = null;
                            string of = null;
                            foreach (var q in x.EnumerateObject())
                                switch (q.Name)
                                {
                                    case "effect": of = q.Value.GetString(); break;
                                    case "colour": tone = EffectColour.Parse(q.Value.GetString()); break;
                                    case "size": form = EffectColour.Form.Scale(q.Value.GetSingle()); break;
                                    case "note": break;
                                    default: throw new Exception("bursts: not known: " + q.Name);
                                }

                            r.Instead[of ?? throw new Exception("bursts: a line without \"effect\"")] = (tone, form);
                        }

                        break;
                    case "fall":
                        foreach (var q in p.Value.EnumerateObject())
                            switch (q.Name)
                            {
                                case "colour": r.FallColour = EffectColour.Parse(q.Value.GetString()); break;
                                case "form": r.FallForm = EffectColour.Form.Parse(q.Value.GetString()); break;
                                case "effect": r.FallEffect = q.Value.GetString(); break;
                                case "rings": r.FallRings = System.Linq.Enumerable.ToArray(System.Linq.Enumerable.Select(q.Value.EnumerateArray(), v => v.GetInt32())); break;
                                case "note": break;
                                default: throw new Exception("fall: not known: " + q.Name);
                            }

                        break;
                    case "note": break;
                    default: throw new Exception("not known: " + p.Name);
                }

            return r;
        }
    }
}
