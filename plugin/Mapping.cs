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
        public string Title;          // the unit's name in the Army Painter ("title"); null = made from the model's name
        public float Height;          // metres, scales the model to this bind-pose height; 0 (not given) = the donor's own height
        public float Fit = 1f;        // multiplier on the donor's height when "height" is not given
        public float Yaw;             // degrees, extra turn so the model faces the puppet's forward
        public bool FrontToCamera;    // "front": "camera": a building with a front side, turned by quarters so that the player who sees it placed sees that side (Stages.Yaw)
        public float FrontAt;         // "front": "corner": the same, and what he shall see is the corner between its front and its right side, 45 degrees round
        public bool FrontFree;        // "front": "camera-round": the same for a round one, turned exactly
        public bool LeftHanded;       // its blade is in the left hand: paired moves of a donor that strikes with the right are shown mirrored (SyncMoves)
        public bool RightHanded;      // its blade is in the right hand: the same with a donor that strikes with the left
        public float Lift;            // metres above the donor's origin (flyers)
        public float Ring = 1f;       // vehicles: the selection ring, times the donor's (a hull larger than the donor's footprint hides it)
        public bool Lamps = true;     // false: the hidden donor's lamps go out too (a grav tank's blue glow on a tracked hull)
        public float MoveSpeed = 3f;  // puppet speed (m/s) at which the move clip plays at 1x
        public float RunSpeed = 6f;   // the same for the "run" clips
        public float MaxRate = 2.2f;  // the move clip is never played faster than this
        public string[] Run = Array.Empty<string>();   // optional: another clip when the unit is fast
        public string[] Idle = Array.Empty<string>();
        public string[] Move = Array.Empty<string>();
        public string[] Melee = Array.Empty<string>();
        public string[] Fire = Array.Empty<string>();
        public string[] Die = Array.Empty<string>();
        public string[] Jump = Array.Empty<string>();  // jump troops: off the ground, up, down, landing; or one clip for all of it (Jumps.cs)
        public AimPart[] Aim = Array.Empty<AimPart>(); // guns that follow the target ("aim")
        public MuzzleSpot[] Muzzle = Array.Empty<MuzzleSpot>(); // the ends of its barrels, by the donor's effect bone ("muzzle")
        public string[] OneEach = Array.Empty<string>();        // other models, each worn by one man of every squad ("oneEach", Squadmates.cs)
        /// <summary>The nine colour numbers the model was converted in ("paintedIn"), 0..1, when they are not those of the pack's first scheme; else null.</summary>
        public float[] PaintedIn;
        /// <summary>"stages" and "cast" (Stages.cs); null for nearly every model.</summary>
        public StageSpec Stages;
        /// <summary>"drop": a drop pod, how it comes down and opens (Pods.cs); else null.</summary>
        public DropSpec Drop;
        /// <summary>"levels": other meshes of this model for when it is large or small on the screen (Levels.cs); null for nearly every model. LevelSet: those that are loaded.</summary>
        public List<Level> Levels;
        public LevelSet LevelSet;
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

            LoadOverrides(_pack.Override("models"), declared);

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
            if (v.TryGetProperty("title", out var tt) && tt.ValueKind == JsonValueKind.String) s.Title = tt.GetString();
            if (v.TryGetProperty("height", out var h)) s.Height = h.GetSingle();
            if (v.TryGetProperty("fit", out var ft)) s.Fit = ft.GetSingle();
            if (v.TryGetProperty("yaw", out var y)) s.Yaw = y.GetSingle();
            if (v.TryGetProperty("front", out var fc))
            {
                s.FrontFree = fc.GetString() == "camera-round";
                s.FrontAt = fc.GetString() == "corner" ? 45f : 0f;
                s.FrontToCamera = s.FrontFree || s.FrontAt > 0f || fc.GetString() == "camera" ? true : throw new Exception("\"front\": only \"camera\", \"corner\" and \"camera-round\" are known");
            }
            if (v.TryGetProperty("lift", out var lf)) s.Lift = lf.GetSingle();
            if (v.TryGetProperty("leftHanded", out var lh)) s.LeftHanded = lh.GetBoolean();
            if (v.TryGetProperty("rightHanded", out var rh)) s.RightHanded = rh.GetBoolean();
            if (v.TryGetProperty("ring", out var rg)) s.Ring = rg.GetSingle();
            if (v.TryGetProperty("moveSpeed", out var ms)) s.MoveSpeed = ms.GetSingle();
            if (v.TryGetProperty("runSpeed", out var rs)) s.RunSpeed = rs.GetSingle();
            if (v.TryGetProperty("maxRate", out var mr)) s.MaxRate = Math.Max(0.6f, mr.GetSingle());
            // "paintedIn": [primary r, g, b, secondary r, g, b, trim r, g, b], 0-255 (Paint.cs)
            if (v.TryGetProperty("paintedIn", out var pi))
            {
                if (pi.ValueKind != JsonValueKind.Array || pi.GetArrayLength() != 9) Plugin.Note($"{s.Name}: \"paintedIn\" needs nine numbers, not used");
                else
                {
                    s.PaintedIn = new float[9];
                    for (int i = 0; i < 9; i++) s.PaintedIn[i] = Math.Clamp(pi[i].GetSingle(), 0f, 255f) / 255f;
                }
            }

            if (v.TryGetProperty("levels", out var lv)) s.Levels = DoW4Factions.Levels.Read(lv);
            s.Stages = StageSpec.Read(v) ?? s.Stages;
            if (v.TryGetProperty("drop", out var dr)) s.Drop = DropSpec.Read(dr);
            Arr(v, "run", ref s.Run);
            Arr(v, "idle", ref s.Idle);
            Arr(v, "move", ref s.Move);
            Arr(v, "melee", ref s.Melee);
            if (v.TryGetProperty("lamps", out var lamps)) s.Lamps = lamps.ValueKind != JsonValueKind.False;
            Arr(v, "fire", ref s.Fire);
            Arr(v, "die", ref s.Die);
            Arr(v, "jump", ref s.Jump);
            Arr(v, "oneEach", ref s.OneEach);
            // "aim": [{"yaw": joint, "arc": degrees to each side ("left" / "right": another limit on that side, so that a side gun does not swing into its own hull), "pitch": [joints], "down": how far they may tilt down (30), so that a long barrel stays out of its own deck, "front": 180 for a gun modelled backwards}, ...]
            if (v.TryGetProperty("aim", out var aim))
            {
                var parts = new List<AimPart>();
                foreach (var e in aim.EnumerateArray())
                {
                    var p = new AimPart { Yaw = e.GetProperty("yaw").GetString() };
                    if (e.TryGetProperty("arc", out var arc)) p.Arc = p.Left = p.Right = arc.GetSingle();
                    if (e.TryGetProperty("left", out var left)) p.Left = left.GetSingle();
                    if (e.TryGetProperty("right", out var right)) p.Right = right.GetSingle();
                    if (e.TryGetProperty("front", out var front)) p.Front = front.GetSingle();
                    if (e.TryGetProperty("down", out var down)) p.Down = down.GetSingle();
                    Arr(e, "pitch", ref p.Pitch);
                    parts.Add(p);
                }

                s.Aim = parts.ToArray();
            }

            // "muzzle": {donor's effect bone, or its beginning and *: [joint of this model, x, y, z in the model file's units]}
            if (v.TryGetProperty("muzzle", out var mz))
            {
                var spots = new List<MuzzleSpot>();
                foreach (var e in mz.EnumerateObject())
                    spots.Add(new MuzzleSpot
                    {
                        Bone = e.Name.TrimEnd('*'), Prefix = e.Name.EndsWith("*"), Joint = e.Value[0].GetString(),
                        At = new UnityEngine.Vector3(e.Value[1].GetSingle(), e.Value[2].GetSingle(), e.Value[3].GetSingle()),
                    });
                s.Muzzle = spots.ToArray();
            }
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
                if (name.IndexOf('~') > 0) continue; // another level of a model (Levels.cs)
                if (!declared.TryGetValue(name, out var stock))
                {
                    Plugin.Note($"{_pack.Id}: override {Path.GetFileName(path)}: no model named '{name}' in mapping.json, ignored");
                    continue;
                }

                var o = stock.Copy();
                o.Stock = stock.Absent ? null : stock;
                o.IsOverride = true;
                o.Absent = false;
                o.LeftHanded = o.RightHanded = false; // another model may hold its weapon in the other hand: its own .json says so
                o.Muzzle = Array.Empty<MuzzleSpot>(); // another model, other barrels: its own .json names them, or the donor's bones stay
                o.PaintedIn = null;                   // and other colours
                o.Jump = Array.Empty<string>();       // and other clips
                o.Levels = null;                      // and other levels
                o.OneEach = Array.Empty<string>();    // and other men beside it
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

                o.File = path;   // a whole path: it may lie outside the pack's folder
                Models[o.Name] = o;
                Overrides++;
                if (stock.Absent) Absent--;
                Plugin.Note($"{_pack.Id}: override {name}: {Path.GetRelativePath(BepInEx.Paths.PluginPath, path)}" + (File.Exists(json) ? " + " + Path.GetFileName(json) : "") + (stock.Absent ? " (no packaged model)" : ""));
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

        /// <summary>Donor wreck puppets (spm_gladiator_lancer_wreck): never dressed by a prefix key, only by a key
        /// that is the whole identifier.</summary>
        const string WreckSuffix = "_wreck";

        /// <summary>
        /// Model names the units table gives an identifier, best first: the exact key, then every prefix key that
        /// fits, longest first. Several because a mapping can name models nobody has built: the first one that is
        /// built gets drawn. An identifier ending in _wreck only takes a key that names it whole.
        /// </summary>
        void Candidates(string identifier, List<string> into)
        {
            if (identifier == null) return;
            if (Exact.TryGetValue(identifier, out var n) && !into.Contains(n)) into.Add(n);
            bool wreck = identifier.EndsWith(WreckSuffix, StringComparison.OrdinalIgnoreCase);
            foreach (var (p, m) in Prefixes)
            {
                if (!identifier.StartsWith(p, StringComparison.OrdinalIgnoreCase)) continue;
                if (wreck && p.Length != identifier.Length) continue;
                if (!into.Contains(m)) into.Add(m);
            }
        }

        /// <summary>Model name for an identifier by the units table (no loading): the most specific key's.</summary>
        public string NameFor(string identifier)
        {
            var l = new List<string>(2);
            Candidates(identifier, l);
            return l.Count > 0 ? l[0] : null;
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

        static string StripPuppetPrefixes(string identifier)
        {
            if (identifier.StartsWith("md_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(3);
            if (identifier.StartsWith("vehicle_", StringComparison.OrdinalIgnoreCase)) identifier = identifier.Substring(8);
            return identifier;
        }

        /// <summary>The model name that draws nothing: the donor puppet is hidden and no model takes its place
        /// ("tau_commander_escort*": "none" for an escort that would stand inside a large commander model).</summary>
        public const string NoneName = "none";

        /// <summary>The spec handed out for a puppet mapped to "none" (no model, never loaded).</summary>
        public static readonly ModelSpec None = new ModelSpec { Name = NoneName };

        /// <summary>
        /// Model names for a puppet identifier, best first (md_/vehicle_ prefixes off). A clone made from
        /// units.json has an identifier of its own (md_tau_commander, md_tau_commander_escort): keys that fit
        /// that name come first, then the keys of the donor model it was cloned from. A Last Stand puppet
        /// (tls_vehicle_spm_primarch_lion) is first looked up under its own name, for keys written with tls_,
        /// then without the tls_ as the unit it is a copy of.
        /// </summary>
        string[] Resolve(string identifier)
        {
            if (identifier == null) return Array.Empty<string>();
            var id = identifier;
            var names = new List<string>(2);
            List<string> own = null;
            if (Units.ModelAlias.TryGetValue(id, out var donorModel) || Units.ModelAlias.TryGetValue("md_" + id, out donorModel))
            {
                // The clone's own name goes first only to say "none". Otherwise the donor model's keys decide, as
                // they always did: a squad leader's clone is named after its unit (md_sob_intercessor..._1), so a
                // unit key (sob_intercessor*) would hand the leader the trooper's model before the leader's own
                // donor key (spm_intercessorsgt*) is looked at.
                own = new List<string>(2);
                Candidates(StripPuppetPrefixes(id), own);
                if (own.Count > 0 && IsNoneName(own[0])) { names.AddRange(own); own = null; }
                // A key that is the clone's whole name (csm_abaddon) is meant for that commander alone, so several
                // commanders can share one donor and still look different.
                else if (Exact.TryGetValue(StripPuppetPrefixes(id), out var whole)) names.Add(whole);
                id = donorModel;
            }

            id = StripPuppetPrefixes(id);
            Candidates(id, names);
            if (id.StartsWith("tls_", StringComparison.OrdinalIgnoreCase)) Candidates(StripPuppetPrefixes(id.Substring(4)), names);
            if (own != null)
                foreach (var n in own)
                    if (!IsNoneName(n) && !names.Contains(n)) names.Add(n);
            return names.ToArray();
        }

        /// <summary>The pack model a puppet identifier would get, if that model's file is there (nothing is loaded).
        /// Null too for a puppet mapped to "none": no model is drawn for it.</summary>
        public string ModelNameFor(string identifier)
        {
            foreach (var name in Resolve(identifier))
            {
                if (IsNoneName(name)) return null;
                if (Models.TryGetValue(name, out var spec) && !spec.Failed) return spec.Name;
            }

            return null;
        }

        static bool IsNoneName(string name) => string.Equals(name, NoneName, StringComparison.OrdinalIgnoreCase);

        /// <summary>The most specific key for this puppet says "none": hidden, nothing drawn.</summary>
        public bool IsNone(string identifier)
        {
            var names = Resolve(identifier);
            return names.Length > 0 && IsNoneName(names[0]);
        }

        /// <summary>[Test] StockLook: a puppet whose identifier holds this text is left as the game draws it.</summary>
        internal static string StockLook = "";

        readonly HashSet<string> _fallbackLogged = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>
        /// The spec for a donor identifier, with its model loaded; null when unmapped or broken. When the most
        /// specific key names a model that is not built or does not load, the next key that fits is tried
        /// (spm_intercessorsgt* -> sergeant model missing -> spm_intercessor* -> the squad's model), and only when
        /// none is built does the unit keep its donor look.
        /// </summary>
        public ModelSpec For(string identifier)
        {
            if (StockLook.Length > 0 && identifier != null && identifier.IndexOf(StockLook, StringComparison.OrdinalIgnoreCase) >= 0) return null;
            var names = Resolve(identifier);
            for (int i = 0; i < names.Length; i++)
            {
                // "none" counts only as the most specific key (a general key must not blank what a missing model leaves)
                if (IsNoneName(names[i]))
                {
                    if (i == 0) return None;
                    continue;
                }

                var spec = Loaded(names[i]);
                if (spec == null) continue;
                if (i > 0 && _fallbackLogged.Add(identifier))
                    Plugin.Note($"{_pack.Id}: {identifier}: model {names[0]} is not built, {spec.Name} drawn instead");
                return spec;
            }

            return null;
        }

        /// <summary>A model by name, loaded; null when it is not built or broken.</summary>
        internal ModelSpec Loaded(string name)
        {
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
                    DoW4Factions.Levels.Load(_pack, spec);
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
