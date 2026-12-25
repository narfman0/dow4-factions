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
        public float Height;          // metres, scales the model to this bind-pose height; 0 (not given) = the donor's own height
        public float Fit = 1f;        // multiplier on the donor's height when "height" is not given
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
        /// <summary>Set on a local override (models/override/): the packaged model it stands in for.</summary>
        public ModelSpec Stock;
        public bool IsOverride;
        /// <summary>The packaged file is not there (a mapping can name models nobody has built yet).</summary>
        public bool Absent;

        public ModelSpec Copy() => (ModelSpec)MemberwiseClone();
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
            var declared = new Dictionary<string, ModelSpec>(StringComparer.OrdinalIgnoreCase);
            foreach (var m in root.GetProperty("models").EnumerateObject())
            {
                var s = new ModelSpec { Name = m.Name, File = m.Name + ".tyrm" };
                Read(s, m.Value);
                declared[s.Name] = s;
                // a mapping can name models nobody has built yet: those units keep the donor's look
                if (!File.Exists(Path.Combine(_pack.Dir, "models", s.File)))
                {
                    s.Absent = true;
                    Absent++;
                    continue;
                }

                Models[s.Name] = s;
            }

            LoadOverrides(Path.Combine(_pack.Dir, "models", OverrideDir), declared);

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

        /// <summary>Folder under a pack's models/ and cards/ for the player's own files; never part of a release.</summary>
        public const string OverrideDir = "override";
        public int Overrides;

        /// <summary>Fields present in the JSON replace the spec's; the rest stay.</summary>
        static void Read(ModelSpec s, JsonElement v)
        {
            if (v.TryGetProperty("file", out var f)) s.File = f.GetString();
            if (v.TryGetProperty("height", out var h)) s.Height = h.GetSingle();
            if (v.TryGetProperty("fit", out var ft)) s.Fit = ft.GetSingle();
            if (v.TryGetProperty("yaw", out var y)) s.Yaw = y.GetSingle();
            if (v.TryGetProperty("lift", out var lf)) s.Lift = lf.GetSingle();
            if (v.TryGetProperty("moveSpeed", out var ms)) s.MoveSpeed = ms.GetSingle();
            Arr(v, "idle", ref s.Idle);
            Arr(v, "move", ref s.Move);
            Arr(v, "melee", ref s.Melee);
            Arr(v, "fire", ref s.Fire);
            Arr(v, "die", ref s.Die);
        }

        static void Arr(JsonElement v, string key, ref string[] into)
        {
            if (!v.TryGetProperty(key, out var a)) return;
            var l = new List<string>();
            foreach (var e in a.EnumerateArray()) l.Add(e.GetString());
            into = l.ToArray();
        }

        /// <summary>
        /// models/override/&lt;model&gt;.tyrm stands in for the pack's model of that name (a better model the player
        /// converted from a game they own). An optional &lt;model&gt;.json beside it holds the mapping.json fields
        /// that differ (height, yaw, lift, moveSpeed, clip lists); without it the override must carry the packaged
        /// model's clip names. A broken override falls back to the packaged model (or, when the pack's own file was
        /// never built, to the donor's look).
        /// </summary>
        void LoadOverrides(string dir, Dictionary<string, ModelSpec> declared)
        {
            if (!Directory.Exists(dir)) return;
            foreach (var path in Directory.GetFiles(dir, "*.tyrm"))
            {
                var name = Path.GetFileNameWithoutExtension(path);
                if (!declared.TryGetValue(name, out var stock))
                {
                    Plugin.Note($"{_pack.Id}: override {Path.GetFileName(path)}: no model named '{name}' in mapping.json, ignored");
                    continue;
                }

                var o = stock.Copy();
                o.Stock = stock.Absent ? null : stock;
                o.IsOverride = true;
                o.Absent = false;
                var json = Path.ChangeExtension(path, ".json");
                try
                {
                    if (File.Exists(json))
                    {
                        using var doc = JsonDocument.Parse(File.ReadAllText(json), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
                        Read(o, doc.RootElement);
                    }
                }
                catch (Exception e)
                {
                    Plugin.Note($"{_pack.Id}: override {name}: {Path.GetFileName(json)} unreadable ({e.Message}), packaged model kept");
                    continue;
                }

                o.File = OverrideDir + "/" + Path.GetFileName(path);
                Models[o.Name] = o;
                Overrides++;
                if (stock.Absent) Absent--;
                Plugin.Note($"{_pack.Id}: override {name}: {o.File}" + (File.Exists(json) ? " + " + Path.GetFileName(json) : "") + (stock.Absent ? " (no packaged model)" : ""));
            }
        }

        /// <summary>
        /// An override keeps only the clips it really has (a state left without any plays idle); one that would
        /// stand still (no idle or no move clip it names exists) is refused.
        /// </summary>
        void CheckClips(ModelSpec spec, TyrModel model)
        {
            string[] Keep(string what, string[] names, bool needed)
            {
                var have = new List<string>();
                foreach (var n in names)
                    if (model.Clips.ContainsKey(n)) have.Add(n);
                if (needed && names.Length > 0 && have.Count == 0)
                    throw new InvalidDataException($"none of its {what} clips ({string.Join(", ", names)}) are in the file; it has: {string.Join(", ", model.Clips.Keys)}");
                if (have.Count < names.Length) Plugin.Note($"{_pack.Id}: override {spec.Name}: {what} clips {have.Count} of {names.Length}");
                return have.ToArray();
            }

            spec.Idle = Keep("idle", spec.Idle, true);
            spec.Move = Keep("move", spec.Move, true);
            spec.Melee = Keep("melee", spec.Melee, false);
            spec.Fire = Keep("fire", spec.Fire, false);
            spec.Die = Keep("die", spec.Die, false);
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

        /// <summary>Model name for a puppet identifier (clone ids go back to the donor's, md_/vehicle_ prefixes off).</summary>
        string Resolve(string identifier)
        {
            if (identifier == null) return null;
            if (Units.ModelAlias.TryGetValue(identifier, out var donorModel) || Units.ModelAlias.TryGetValue("md_" + identifier, out donorModel)) identifier = donorModel;
            if (identifier.StartsWith("md_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(3);
            if (identifier.StartsWith("vehicle_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(8);
            return NameFor(identifier);
        }

        /// <summary>The pack model a puppet identifier would get, if that model's file is there (nothing is loaded).</summary>
        public string ModelNameFor(string identifier)
        {
            var name = Resolve(identifier);
            return name != null && Models.TryGetValue(name, out var spec) && !spec.Failed ? spec.Name : null;
        }

        /// <summary>The spec for a donor identifier, with its model loaded; null when unmapped or broken.</summary>
        public ModelSpec For(string identifier)
        {
            var name = Resolve(identifier);
            if (name == null || !Models.TryGetValue(name, out var spec) || spec.Failed) return null;
            while (spec.Model == null)
            {
                try
                {
                    var model = TyrModel.Load(Path.Combine(_pack.Dir, "models", spec.File));
                    if (spec.IsOverride) CheckClips(spec, model);
                    model.Build();
                    spec.Model = model;
                    Plugin.Note($"loaded model {_pack.Id}/{spec.Name}{(spec.IsOverride ? " (override)" : "")}: {spec.Model.JointCount} joints, {spec.Model.Pos.Length} verts, " +
                                $"{spec.Model.Clips.Count} clips, height {spec.Model.Height:0.00}");
                }
                catch (Exception e)
                {
                    if (spec.IsOverride && spec.Stock != null)
                    {
                        Plugin.Note($"{_pack.Id}: override {spec.Name} failed ({e.Message}), packaged model used");
                        spec = spec.Stock;
                        Models[name] = spec;
                        if (spec.Failed) return null;
                        continue;
                    }

                    spec.Failed = true;
                    Plugin.Note(spec.IsOverride
                        ? $"{_pack.Id}: override {spec.Name} failed ({e.Message}); the pack has no model of its own for it, donor look kept"
                        : $"model {_pack.Id}/{spec.Name} failed: {e}");
                    return null;
                }
            }

            return spec;
        }
    }
}
