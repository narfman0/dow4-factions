using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;

namespace DoW4Factions
{
    /// <summary>mapping.json of a pack: which model replaces which donor puppet, and which clips play when.</summary>
    internal sealed class ModelSpec
    {
        public string Name;
        public string File;
        public float Height = 1.5f;   // metres, scales the model to this bind-pose height
        public float Yaw;             // degrees, extra turn so the model faces the puppet's forward
        public float Lift;            // metres above the donor's origin (flyers)
        public float MoveSpeed = 3f;  // puppet speed (m/s) at which the move clip plays at 1x
        public string[] Idle = Array.Empty<string>();
        public string[] Move = Array.Empty<string>();
        public string[] Melee = Array.Empty<string>();
        public string[] Fire = Array.Empty<string>();
        public string[] Die = Array.Empty<string>();
        public TyrModel Model;
        public bool Failed;
    }

    internal sealed class Mapping
    {
        public readonly Dictionary<string, ModelSpec> Models = new Dictionary<string, ModelSpec>(StringComparer.OrdinalIgnoreCase);
        // donor identifier (exact) or prefix ending in '*' -> model name
        readonly Dictionary<string, string> Exact = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        readonly List<(string prefix, string model)> Prefixes = new List<(string, string)>();
        readonly List<(string word, string model)> CardWords = new List<(string, string)>();
        readonly Pack _pack;

        public Mapping(Pack pack)
        {
            _pack = pack;
        }

        public int Absent;

        public void Load()
        {
            var path = Path.Combine(_pack.Dir, "mapping.json");
            if (!File.Exists(path)) return;
            using var doc = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            var root = doc.RootElement;
            foreach (var m in root.GetProperty("models").EnumerateObject())
            {
                var s = new ModelSpec { Name = m.Name, File = m.Name + ".tyrm" };
                var v = m.Value;
                if (v.TryGetProperty("file", out var f)) s.File = f.GetString();
                if (v.TryGetProperty("height", out var h)) s.Height = h.GetSingle();
                if (v.TryGetProperty("yaw", out var y)) s.Yaw = y.GetSingle();
                if (v.TryGetProperty("lift", out var lf)) s.Lift = lf.GetSingle();
                if (v.TryGetProperty("moveSpeed", out var ms)) s.MoveSpeed = ms.GetSingle();
                s.Idle = Arr(v, "idle");
                s.Move = Arr(v, "move");
                s.Melee = Arr(v, "melee");
                s.Fire = Arr(v, "fire");
                s.Die = Arr(v, "die");
                // a mapping can name models nobody has built yet: those units keep the donor's look
                if (!File.Exists(Path.Combine(_pack.Dir, "models", s.File)))
                {
                    Absent++;
                    continue;
                }

                Models[s.Name] = s;
            }

            foreach (var u in root.GetProperty("units").EnumerateObject())
            {
                var model = u.Value.GetString();
                if (u.Name.EndsWith("*")) Prefixes.Add((u.Name.TrimEnd('*'), model));
                else Exact[u.Name] = model;
            }

            Prefixes.Sort((a, b) => b.prefix.Length.CompareTo(a.prefix.Length));
            if (root.TryGetProperty("cards", out var cards))
            {
                foreach (var c in cards.EnumerateObject()) CardWords.Add((c.Name.ToLowerInvariant(), c.Value.GetString()));
                CardWords.Sort((a, b) => b.word.Length.CompareTo(a.word.Length));
            }
        }

        static string[] Arr(JsonElement v, string key)
        {
            if (!v.TryGetProperty(key, out var a)) return Array.Empty<string>();
            var l = new List<string>();
            foreach (var e in a.EnumerateArray()) l.Add(e.GetString());
            return l.ToArray();
        }

        /// <summary>Model name for an identifier by the units table (no loading).</summary>
        public string NameFor(string identifier)
        {
            if (identifier == null) return null;
            if (Exact.TryGetValue(identifier, out var n)) return n;
            foreach (var (p, m) in Prefixes)
                if (identifier.StartsWith(p, StringComparison.OrdinalIgnoreCase))
                    return m;
            return null;
        }

        /// <summary>Model whose donor name appears in a (lower-case) text such as an image key; longest match wins.</summary>
        public string ModelForText(string lower)
        {
            foreach (var (w, m) in CardWords)
            {
                if (lower.Contains(w)) return m;
            }

            foreach (var (p, m) in Prefixes)
            {
                var core = p.StartsWith(_pack.DonorWord + "_", StringComparison.Ordinal) ? p.Substring(_pack.DonorWord.Length + 1) : p;
                if (core.Length >= 4 && lower.Contains(core)) return m;
            }

            return null;
        }

        /// <summary>The spec for a donor identifier, with its model loaded; null when unmapped or broken.</summary>
        public ModelSpec For(string identifier)
        {
            if (identifier == null) return null;
            if (Units.ModelAlias.TryGetValue(identifier, out var donorModel) || Units.ModelAlias.TryGetValue("md_" + identifier, out donorModel)) identifier = donorModel;
            if (identifier.StartsWith("md_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(3);
            if (identifier.StartsWith("vehicle_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(8);
            if (!Exact.TryGetValue(identifier, out var name))
            {
                name = null;
                foreach (var (p, m) in Prefixes)
                {
                    if (identifier.StartsWith(p, StringComparison.OrdinalIgnoreCase))
                    {
                        name = m;
                        break;
                    }
                }
            }

            if (name == null || !Models.TryGetValue(name, out var spec) || spec.Failed) return null;
            if (spec.Model == null)
            {
                try
                {
                    spec.Model = TyrModel.Load(Path.Combine(_pack.Dir, "models", spec.File));
                    spec.Model.Build();
                    Plugin.Note($"loaded model {_pack.Id}/{spec.Name}: {spec.Model.JointCount} joints, {spec.Model.Pos.Length} verts, " +
                                $"{spec.Model.Clips.Count} clips, height {spec.Model.Height:0.00}");
                }
                catch (Exception e)
                {
                    spec.Failed = true;
                    Plugin.Note($"model {_pack.Id}/{spec.Name} failed: {e}");
                    return null;
                }
            }

            return spec;
        }
    }
}
