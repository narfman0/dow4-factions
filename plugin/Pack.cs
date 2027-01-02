using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using KingArt.BattleLib.Config;

namespace DoW4Factions
{
    /// <summary>A commander a pack offers in the lobby: its own id, the donor commander whose rules it uses.</summary>
    internal sealed class Hero
    {
        public string Id, Donor, Name, Blurb, Card;
        /// <summary>pack.json "primarch": true: not offered in the lobby; bought beside the commander, by persons and by computer players from Medium up.</summary>
        public bool Primarch;
    }

    /// <summary>
    /// One faction pack (packs/&lt;folder&gt;/pack.json + mapping.json, units.json, names.json, models/, cards/).
    /// A pack is a lobby faction of its own (enum value the game does not have) that plays on a stock faction's rules:
    /// every unit, structure, construction option, upgrade, research, stratagem and ability of the donor gets a twin
    /// with the pack's identifiers, numbers and names, and the pack's models are drawn over the donor's.
    /// </summary>
    internal sealed class Pack
    {
        public string Id;              // short id used inside identifiers: unit_<id>_..., bdg_<id>_...
        public string Name;            // lobby name
        public string Dir;
        /// <summary>pack.json "localArt": all of its art is a conversion in the override folders (the Tyranids).</summary>
        public bool LocalArt;

        /// <summary>The player's own files of a kind (models, cards, audio, hud), never part of a release: in the pack's folder, else where they went when every
        /// pack lay in DoW4Factions. So they stay in use when a zip with a folder of its own is unpacked over an older install.</summary>
        public string Override(string kind)
        {
            var own = Path.Combine(Dir, kind, Mapping.OverrideDir);
            if (LocalArt || Directory.Exists(own)) return own;
            var home = Path.Combine(Plugin.Dir, "packs", Id, kind, Mapping.OverrideDir);
            return Directory.Exists(home) ? home : own;
        }

        public int Value;              // the lobby faction value the pack would like (pack.json "value", 10-30; 0 = any)
        public Faction Enum;           // the value it has: handed out by Packs.Assign, never one another mod's faction uses
        public bool Listed;            // this plugin has put Enum into a lobby faction list at least once
        public Faction Donor;
        public string DonorInfix;      // "_spm_", "_ork_", "_nec_", "_adm_"
        public string Infix;           // "_<id>_"
        public string DonorWord;       // "spm"
        /// <summary>The donor subfaction (chapter / clan / dynasty) a slot gets when the lobby left it empty
        /// (pack.json "subfaction"; default: the donor's stock one). Space Marine units need one to spawn.</summary>
        public string Subfaction;
        /// <summary>schemes.json: the race's own colours; the first is what the models were made in. Mine/Theirs: the
        /// player's choice for himself and for others who play this pack (null = the first).</summary>
        public List<Scheme> Schemes = new List<Scheme>();
        public Scheme Mine, Theirs;
        /// <summary>pack.json "hud": recolour of the donor's in-game HUD for this pack's player (null = donor HUD as it is).</summary>
        public HudSkin Hud;
        /// <summary>"hud": {"word"}: what the Ork meter spells for this pack. The letters are pictures (tools/make_hud.py); the plugin only says when they are missing.</summary>
        public string HudWord;
        internal static readonly HashSet<string> ArtFiles = new HashSet<string> { ".tyrm", ".paint", ".png", ".ogg", ".wav", ".json" };
        /// <summary>pack.json "resource": the pack's own name and income rule for the donor's faction resource
        /// (Resource.cs; null = the donor's resource as it is).</summary>
        public ResourceRule Resource;
        /// <summary>pack.json "hideEffects": donor status effects never shown on this pack's models, each a
        /// StatusEffectType name ("NoosphereBuff") or an effect's own name, any case. "keepEffects" takes one back
        /// out of the plugin's per-donor default list (DonorEffects.DonorDefaults).</summary>
        public readonly HashSet<string> HideEffects = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public readonly HashSet<string> KeepEffects = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        public readonly List<Hero> Heroes = new List<Hero>();
        public readonly Dictionary<string, Hero> HeroById = new Dictionary<string, Hero>(StringComparer.Ordinal);
        /// <summary>The heroes the lobby offers, in pack.json's order; the first is the default. Without the primarch.</summary>
        public readonly List<Hero> Commanders = new List<Hero>();
        public bool IsCommander(string id) => id != null && HeroById.TryGetValue(id, out var h) && !h.Primarch;
        public Mapping Map;
        public readonly List<Units.Spec> Specs = new List<Units.Spec>();
        /// <summary>Units of `limit`: 1, in the order their build options were made.</summary>
        public readonly List<string> LimitedUnits = new List<string>();
        /// <summary>units.json tables that borrow from factions other than the donor (Native.cs).</summary>
        public readonly NativeTables Native = new NativeTables();
        /// <summary>units.json "abilities" (Abilities.cs).</summary>
        public readonly List<AbilityRule> Abilities = new List<AbilityRule>();
        /// <summary>units.json "leaders", longest prefix first, and the upgrades copied for them (Leaders.cs).</summary>
        public readonly List<Leader> Leaders = new List<Leader>();
        public readonly List<Leaders.Copy> LeaderUpgrades = new List<Leaders.Copy>();
        /// <summary>units.json "equipment" of the extra units: the donor's upgrade and the pack's own copy of it.</summary>
        public readonly List<(string of, string id)> EquipmentUpgrades = new List<(string, string)>();
        /// <summary>Ability links the rules added to unit twins.</summary>
        public int AbilityGiven;
        /// <summary>A unit of the pack is a transport (Transports.cs).</summary>
        public bool Carries;
        public float BuildingHp = 1f, BuildingCost = 1f, BuildingTime = 1f;
        /// <summary>The lobby name in the language the game runs in; Name is English and for logs and settings.</summary>
        public string Shown => Lang.Own(this, Name);
        /// <summary>Entries of Names that the plugin has put together from a sentence of its own and the name of one of the pack's things (Names.Compose).</summary>
        public readonly Dictionary<string, (string english, string id, string otherwise)> Composed = new Dictionary<string, (string, string, string)>(StringComparer.OrdinalIgnoreCase);
        public readonly Dictionary<string, string> Names = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);
        /// <summary>names.json "prefixes": identifier prefix (unit_&lt;id&gt;_intercessor, bdg_&lt;id&gt;_hq) -> display name for
        /// every twin whose id starts with it and has no text of its own; the longest prefix wins.</summary>
        public readonly List<(string prefix, string name)> NamePrefixes = new List<(string, string)>();
        /// <summary>Word replacements for donor faction texts the pack has no own text for (names.json "words").</summary>
        public readonly List<(string from, string to)> Words = new List<(string, string)>();
        /// <summary>Donor id -> this pack's twin id (filled when the pack is first used in a battle).</summary>
        public readonly Dictionary<string, string> ToTwin = new Dictionary<string, string>(StringComparer.Ordinal);
        /// <summary>The unit and structure twins that registered: (donor id, twin id). Filled with ToTwin.</summary>
        public readonly List<(string donor, string twin)> TwinUnits = new List<(string, string)>();
        /// <summary>units.json "extra" units that registered (the AI does not know them).</summary>
        public readonly List<(string donor, string twin)> ExtraUnits = new List<(string, string)>();
        public readonly List<(string donor, string twin)> TwinStructures = new List<(string, string)>();
        public readonly List<string> TwinUpgrades = new List<string>();
        public readonly HashSet<int> Slots = new HashSet<int>();
        public readonly HashSet<int> TestSlots = new HashSet<int>();
        public bool Prepared;
        /// <summary>How this pack's skirmish AI reads ids (Ai.Undecided / Twin / DonorIds) and its copies of the donor's AI data.</summary>
        public int AiMode;
        public readonly Dictionary<(IntPtr phase, int late), KingArt.BattleLib.AI.GamePhaseSimulationData> AiPhaseCopies = new Dictionary<(IntPtr, int), KingArt.BattleLib.AI.GamePhaseSimulationData>();
        /// <summary>The donor's phases of the default build order: which of the seven each one is.</summary>
        public readonly Dictionary<IntPtr, int> AiPhaseTypes = new Dictionary<IntPtr, int>();
        /// <summary>ai.json: the pack's own build order (AiPlan.cs); null = the donor's.</summary>
        public AiPlan AiPlan;
        /// <summary>effects.json: shots, glows, damage and engines (Shots.cs, Extras.cs).</summary>
        public Effects Effects = new Effects();
        public readonly HashSet<IntPtr> AiPhaseCopyPointers = new HashSet<IntPtr>();
        public readonly Dictionary<string, string> AiCompositions = new Dictionary<string, string>(StringComparer.Ordinal);

        public string CardPrefix => Id + "_card_";
        public string IconPrefix => Id + "_icon_";
        /// <summary>icons.json: donor id or donor picture -> the pack's own picture in icons/ (Icons.cs).</summary>
        public readonly Dictionary<string, string> Icons = new Dictionary<string, string>(StringComparer.Ordinal);
        public string NameKey => "faction_" + Id + "_name";
        public string IconKey => "CampaignSpriteAtlas$$Icon_Campaign_" + Value;

        /// <summary>units.json "stats": donor id prefix -> multipliers for every donor unit starting with it (longest first).</summary>
        public readonly List<(string prefix, Units.Spec rule)> StatRules = new List<(string, Units.Spec)>();
        /// <summary>units.json "teleporters": buildings whose squads come back by teleport (Teleporter.cs).</summary>
        public readonly HashSet<string> Teleporters = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>units.json "upgrades": donor upgrade id prefix -> `cost` / `time` multipliers (longest first).</summary>
        public readonly List<(string prefix, Units.Spec rule)> UpgradeRules = new List<(string, Units.Spec)>();

        /// <summary>The pack's own numbers for a donor unit: its units.json entry, else the first "stats" rule that fits.</summary>
        public Units.Spec SpecForDonor(string donor)
        {
            var s = Specs.Find(x => x.Donor == donor);
            if (s != null || donor == null || StatRules.Count == 0) return s;
            foreach (var (prefix, rule) in StatRules)
            {
                if (!donor.StartsWith(prefix, StringComparison.Ordinal)) continue;
                int i = donor.IndexOf(DonorInfix, StringComparison.Ordinal);
                if (i < 0) return null;
                s = rule.For(donor.Substring(0, i) + Infix + donor.Substring(i + DonorInfix.Length), donor);
                Specs.Add(s);
                return s;
            }

            return null;
        }

        /// <summary>The pack's id for a donor id: the units.json id, else the donor infix swapped for the pack's.</summary>
        public string TwinId(string donor)
        {
            var spec = SpecForDonor(donor);
            if (spec != null) return spec.Id;
            int i = donor.IndexOf(DonorInfix, StringComparison.Ordinal);
            return i < 0 ? null : donor.Substring(0, i) + Infix + donor.Substring(i + DonorInfix.Length);
        }

        public void Alias(string from, string to)
        {
            if (Names.TryGetValue(from, out var v) && !Names.ContainsKey(to)) Names[to] = v;
        }
    }

    internal static class Packs
    {
        public static readonly List<Pack> All = new List<Pack>();
        /// <summary>Any pack's twin id -> the donor id it was made from.</summary>
        public static readonly Dictionary<string, string> ToDonor = new Dictionary<string, string>(StringComparer.Ordinal);
        static readonly Dictionary<int, Pack> BySlot = new Dictionary<int, Pack>();
        /// <summary>The stock factions somebody plays in the running battle.</summary>
        internal static readonly HashSet<Faction> Stock = new HashSet<Faction>();
        internal static bool StockInBattle(Faction f) => Stock.Contains(f);

        static string InfixOf(Faction f)
        {
            switch (f)
            {
                case Faction.SpaceMarine: return "_spm_";
                case Faction.Ork: return "_ork_";
                case Faction.Necron: return "_nec_";
                case Faction.AdeptusMechanicus: return "_adm_";
                case Faction.ImperialGuard: return "_imp_";
            }

            return null;
        }

        /// <summary>What the lobby gives a stock slot of that faction (read from a battle setup; AdMech slots have none).</summary>
        static string DefaultSubfaction(Faction f)
        {
            switch (f)
            {
                case Faction.SpaceMarine: return "bloodravens";
                case Faction.Ork: return "badmoons";
                case Faction.Necron: return "szarekandynasty";
            }

            return null;
        }

        /// <param name="running">The folder of the copy of the plugin that runs.</param>
        public static void Load(string running)
        {
            var opts = PackFolders.Json;
            foreach (var d in PackFolders.Find(BepInEx.Paths.PluginPath, running, Plugin.Note))
            {
                var pj = Path.Combine(d, "pack.json");
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(pj), opts);
                    var r = doc.RootElement;
                    var p = new Pack { Dir = d, LocalArt = r.TryGetProperty("localArt", out _), Id = r.GetProperty("id").GetString(), Name = r.GetProperty("name").GetString() };
                    if (r.TryGetProperty("value", out var pv) && pv.ValueKind == JsonValueKind.Number) p.Value = pv.GetInt32();
                    if (p.Value != 0 && (p.Value < FirstValue || p.Value > LastValue))
                    {
                        Plugin.Note($"pack {p.Id}: \"value\" {p.Value} is outside {FirstValue}..{LastValue}; it gets a free one");
                        p.Value = 0;
                    }
                    if (!System.Text.RegularExpressions.Regex.IsMatch(p.Id, "^[a-z][a-z0-9]{1,7}$")) throw new Exception("id must be 2-8 lower-case letters/digits");
                    if (!System.Enum.TryParse<Faction>(r.GetProperty("donor").GetString(), true, out p.Donor)) throw new Exception("unknown donor faction");
                    p.Enum = NoValue;
                    p.DonorInfix = r.TryGetProperty("donorInfix", out var di) ? di.GetString() : InfixOf(p.Donor);
                    if (string.IsNullOrEmpty(p.DonorInfix)) throw new Exception("no donor infix");
                    p.DonorWord = p.DonorInfix.Trim('_');
                    p.Infix = "_" + p.Id + "_";
                    p.Subfaction = r.TryGetProperty("subfaction", out var sf) ? sf.GetString() : DefaultSubfaction(p.Donor);
                    try
                    {
                        p.Schemes = Paint.Read(d);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"pack {p.Id}: schemes.json not used: {e.Message}");
                    }

                    if (r.TryGetProperty("hud", out var hj))
                    {
                        var k = new HudSkin { Root = hj.TryGetProperty("root", out var hr) ? hr.GetString() : HudSkin.DefaultRoot(p.Donor) };
                        if (hj.TryGetProperty("sprites", out var hs2))
                        {
                            var l = new List<string>();
                            foreach (var x in hs2.EnumerateArray()) l.Add(x.GetString());
                            k.Sprites = l.ToArray();
                        }

                        if (hj.TryGetProperty("from", out var hf) && hf.GetArrayLength() == 2)
                        {
                            k.FromLo = hf[0].GetSingle();
                            k.FromHi = hf[1].GetSingle();
                        }

                        if (hj.TryGetProperty("to", out var ht)) k.To = ht.GetSingle();
                        if (hj.TryGetProperty("sat", out var hsat)) k.Sat = hsat.GetSingle();
                        if (hj.TryGetProperty("val", out var hval)) k.Val = hval.GetSingle();
                        if (hj.TryGetProperty("minSat", out var hms)) k.MinSat = hms.GetSingle();
                        if (hj.TryGetProperty("wash", out var hw) && hw.ValueKind == JsonValueKind.Object && hw.TryGetProperty("to", out var wt))
                        {
                            k.Wash = true;
                            k.WashTo = wt.GetSingle();
                            if (hw.TryGetProperty("sat", out var ws)) k.WashSat = ws.GetSingle();
                            if (hw.TryGetProperty("val", out var wv)) k.WashVal = wv.GetSingle();
                            if (hw.TryGetProperty("below", out var wb)) k.WashBelow = wb.GetSingle();
                        }
                        p.Hud = k;
                        if (hj.TryGetProperty("word", out var word) && word.ValueKind == JsonValueKind.String) p.HudWord = word.GetString();
                    }
                    foreach (var (key, into) in new[] { ("hideEffects", p.HideEffects), ("keepEffects", p.KeepEffects) })
                        if (r.TryGetProperty(key, out var he) && he.ValueKind == JsonValueKind.Array)
                            foreach (var x in he.EnumerateArray())
                                if (x.ValueKind == JsonValueKind.String && x.GetString().Length > 0) into.Add(x.GetString());
                    if (All.Exists(x => x.Id == p.Id || x.Value == p.Value)) throw new Exception("id or value already used by another pack");
                    if (r.TryGetProperty("heroes", out var hs))
                    {
                        foreach (var h in hs.EnumerateArray())
                        {
                            var hero = new Hero
                            {
                                Id = h.GetProperty("id").GetString(), Donor = h.GetProperty("donor").GetString(),
                                Name = h.TryGetProperty("name", out var hn) ? hn.GetString() : null,
                                Blurb = h.TryGetProperty("blurb", out var hb) ? hb.GetString() : null,
                                Card = h.TryGetProperty("card", out var hc) ? hc.GetString() : null,
                                Primarch = h.TryGetProperty("primarch", out var hp) && hp.ValueKind == JsonValueKind.True,
                            };
                            p.Heroes.Add(hero);
                            p.HeroById[hero.Id] = hero;
                            if (!hero.Primarch) p.Commanders.Add(hero);
                        }

                        if (p.Heroes.Count > 0 && p.Commanders.Count == 0) throw new Exception("every hero is marked \"primarch\": the lobby needs a commander to offer");
                    }

                    // A previous install can leave the old models AND an incomplete set of overrides.
                    // Never silently show either in a pack that requires local conversion.
                    if (r.TryGetProperty("localArt", out var source) && source.GetString() == "retribution")
                    {
                        bool Ready(string kind, string path) => File.Exists(Path.Combine(d, kind, "override", path));
                        using var mapping = JsonDocument.Parse(File.ReadAllText(Path.Combine(d, "mapping.json")), opts);
                        bool complete = Ready("cards", "faction.png") && Ready("audio", "index.json") && Ready("audio", "voices.json");
                        foreach (var model in mapping.RootElement.GetProperty("models").EnumerateObject())
                            complete &= Ready("models", model.Name + ".tyrm") && Ready("models", model.Name + ".paint") &&
                                        Ready("models", model.Name + ".json") && Ready("cards", model.Name + ".png") &&
                                        Ready("cards", Path.Combine("cut", model.Name + ".png"));
                        foreach (var folder in new[] { "models", "cards", "audio", "hud" })
                        {
                            var path = Path.Combine(d, folder);
                            if (!Directory.Exists(path)) continue;
                            foreach (var entry in Directory.EnumerateFileSystemEntries(path))
                                // only art counts: Thumbs.db, desktop.ini or .directory of a file manager are no old models
                                if (Path.GetFileName(entry) != "override" && (Directory.Exists(entry) || Pack.ArtFiles.Contains(Path.GetExtension(entry).ToLowerInvariant()))) complete = false;
                        }
                        if (!complete)
                        {
                            Plugin.Note($"pack {p.Id}: its art is incomplete or an older version's files are in the folder: delete {Path.GetRelativePath(BepInEx.Paths.PluginPath, d)} and unpack the faction's zip again");
                            NeedsPlugin.NoArt(p);
                            continue;
                        }
                    }

                    p.Map = new Mapping(p);
                    p.Map.Load();
                    Units.Load(p);
                    Names.Load(p);
                    Transports.AddTexts(p);
                    Altars.AddTexts(p);
                    DoW4Factions.Resource.Load(p, r);
                    Voices.Load(p);
                    try
                    {
                        DoW4Factions.Icons.Load(p);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"pack {p.Id}: icons.json not used: {e.Message}");
                    }

                    try
                    {
                        p.Effects = Effects.Load(d);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"pack {p.Id}: effects.json not used: {e.Message}");
                    }

                    try
                    {
                        p.AiPlan = AiPlan.Load(d);
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"pack {p.Id}: ai.json not used, its computer player keeps the donor's build order: {e.Message}");
                    }

                    All.Add(p);
                    NeedsPlugin.Check(p);
                    Plugin.Note($"pack {p.Id} \"{p.Name}\": on {p.Donor} rules ({p.DonorInfix} -> {p.Infix}), {p.Commanders.Count} commanders{(p.Commanders.Count < p.Heroes.Count ? " and a primarch" : "")}, " +
                                $"{p.Map.Models.Count} models ({p.Map.Overrides} local overrides, {p.Map.Absent} named but not built), {p.Specs.Count} unit specs, {p.Names.Count} texts");
                }
                catch (Exception e)
                {
                    Plugin.Note($"pack in {Path.GetFileName(d)} not loaded: {e.Message}");
                }
            }
            Assign(FactionList.TestForeign, "at load");   // empty but in a test
        }

        public static Pack ById(string id) => All.Find(p => p.Id == id);

        // Lobby faction values. The game keeps sets of factions as bits of a 32-bit number (FactionFlags: one bit per
        // value; stock factions 0-5, Destructibles on bit 6), so a faction of a mod has to be below 31, and there are
        // few of them: fixed numbers written into mods collide (the ModKit hands out 6-9, this plugin used 8-15).
        // So a pack's number is only what it would like. Each pack gets that one when nobody else has it, else the
        // highest free one, at load and again when the lobby's faction list shows a value of another mod's.
        internal const int FirstValue = 10, LastValue = 30;
        internal static readonly Faction NoValue = (Faction)(-99);

        /// <summary>Gives every pack a lobby faction value that is not in <paramref name="foreign"/> (values other
        /// mods use) and not another pack's. A pack keeps the value it has unless it is foreign.</summary>
        internal static void Assign(ICollection<int> foreign, string when)
        {
            var taken = new HashSet<int>(foreign);
            foreach (var p in All)
                if (p.Enum != NoValue && !foreign.Contains((int)p.Enum)) taken.Add((int)p.Enum);
            var order = new List<Pack>(All);
            order.Sort((a, b) => a.Value != b.Value ? b.Value.CompareTo(a.Value) : string.CompareOrdinal(a.Id, b.Id));
            foreach (var p in order)
            {
                if (p.Enum != NoValue && !foreign.Contains((int)p.Enum)) continue;
                int had = p.Enum == NoValue ? 0 : (int)p.Enum;
                int v = p.Value != 0 && !taken.Contains(p.Value) ? p.Value : 0;
                for (int c = LastValue; v == 0 && c >= FirstValue; c--)
                    if (!taken.Contains(c)) v = c;
                if (v == 0)
                {
                    p.Enum = NoValue;
                    Plugin.Note($"pack {p.Id}: no lobby faction value is free ({FirstValue}..{LastValue} all taken); it is not offered in the lobby");
                    continue;
                }

                p.Enum = (Faction)v;
                p.Listed = false;
                taken.Add(v);
                Plugin.Note($"pack {p.Id}: lobby faction value {v} ({when}" + (p.Value == v ? ", the one it asked for" : p.Value == 0 ? ", none asked for" : $", asked for {p.Value}: taken") +
                            (had != 0 ? $"; {had} is used by another mod" : "") + ")");
            }
        }

        public static Pack ForFaction(Faction f)
        {
            if ((int)f < FirstValue) return null;
            foreach (var p in All)
                if (p.Enum == f) return p;
            return null;
        }

        public static Pack ForSlot(int slot) => BySlot.TryGetValue(slot, out var p) ? p : null;

        public static bool AnySlots => BySlot.Count > 0;

        public static void Assign(int slot, Pack p)
        {
            BySlot[slot] = p;
            p.Slots.Add(slot);
        }

        public static void ClearSlots()
        {
            BySlot.Clear();
            Stock.Clear();
            foreach (var p in All) p.Slots.Clear();
        }

        /// <summary>The pack the local player plays in the running battle (its texts and pictures replace the donor's).</summary>
        public static Pack Local
        {
            get
            {
                if (Lobby.CurrentGame == null || BySlot.Count == 0) return null;
                int l = Lobby.LocalSlot;
                return l < 0 ? null : ForSlot(l);
            }
        }

        /// <summary>The pack whose infix an identifier or text key carries.</summary>
        public static Pack OfKey(string key)
        {
            if (key == null) return null;
            foreach (var p in All)
                if (key.IndexOf(p.Infix, StringComparison.Ordinal) >= 0) return p;
            return null;
        }

        public static bool IsTwinPrefix(string id, string kind)
        {
            foreach (var p in All)
                if (id.StartsWith(kind + p.Infix, StringComparison.Ordinal)) return true;
            return false;
        }

        public static Hero HeroOf(string id, out Pack owner)
        {
            owner = null;
            if (id == null) return null;
            foreach (var p in All)
                if (p.HeroById.TryGetValue(id, out var h))
                {
                    owner = p;
                    return h;
                }

            return null;
        }
    }
}