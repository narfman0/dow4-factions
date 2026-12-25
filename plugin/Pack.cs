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
        public int Value;              // lobby enum value (>= 8; 7 is the Tyranid plugin, 6 aliases the Destructibles flag)
        public Faction Enum;
        public Faction Donor;
        public string DonorInfix;      // "_spm_", "_ork_", "_nec_", "_adm_"
        public string Infix;           // "_<id>_"
        public string DonorWord;       // "spm"
        /// <summary>The donor subfaction (chapter / clan / dynasty) a slot gets when the lobby left it empty
        /// (pack.json "subfaction"; default: the donor's stock one). Space Marine units need one to spawn.</summary>
        public string Subfaction;
        /// <summary>pack.json "hud": recolour of the donor's in-game HUD for this pack's player (null = donor HUD as it is).</summary>
        public HudSkin Hud;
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
        public Mapping Map;
        public readonly List<Units.Spec> Specs = new List<Units.Spec>();
        public float BuildingHp = 1f, BuildingCost = 1f, BuildingTime = 1f;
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
        public readonly List<(string donor, string twin)> TwinStructures = new List<(string, string)>();
        public readonly List<string> TwinUpgrades = new List<string>();
        public readonly HashSet<int> Slots = new HashSet<int>();
        public readonly HashSet<int> TestSlots = new HashSet<int>();
        public bool Prepared;
        /// <summary>How this pack's skirmish AI reads ids (Ai.Undecided / Twin / DonorIds) and its copies of the donor's AI data.</summary>
        public int AiMode;
        public readonly Dictionary<IntPtr, KingArt.BattleLib.AI.GamePhaseSimulationData> AiPhaseCopies = new Dictionary<IntPtr, KingArt.BattleLib.AI.GamePhaseSimulationData>();
        public readonly HashSet<IntPtr> AiPhaseCopyPointers = new HashSet<IntPtr>();
        public readonly Dictionary<string, string> AiCompositions = new Dictionary<string, string>(StringComparer.Ordinal);

        public string CardPrefix => Id + "_card_";
        public string NameKey => "faction_" + Id + "_name";
        public string IconKey => "CampaignSpriteAtlas$$Icon_Campaign_" + Value;

        /// <summary>units.json "stats": donor id prefix -> multipliers for every donor unit starting with it (longest first).</summary>
        public readonly List<(string prefix, Units.Spec rule)> StatRules = new List<(string, Units.Spec)>();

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

        public static void Load(string root)
        {
            var dir = Path.Combine(root, "packs");
            if (!Directory.Exists(dir)) return;
            var opts = new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true };
            foreach (var d in Directory.GetDirectories(dir))
            {
                var pj = Path.Combine(d, "pack.json");
                if (!File.Exists(pj)) continue;
                try
                {
                    using var doc = JsonDocument.Parse(File.ReadAllText(pj), opts);
                    var r = doc.RootElement;
                    var p = new Pack { Dir = d, Id = r.GetProperty("id").GetString(), Name = r.GetProperty("name").GetString(), Value = r.GetProperty("value").GetInt32() };
                    if (p.Value < 8 || p.Value > 30) throw new Exception("value must be 8..30");
                    if (!System.Text.RegularExpressions.Regex.IsMatch(p.Id, "^[a-z][a-z0-9]{1,7}$")) throw new Exception("id must be 2-8 lower-case letters/digits");
                    if (!System.Enum.TryParse<Faction>(r.GetProperty("donor").GetString(), true, out p.Donor)) throw new Exception("unknown donor faction");
                    p.Enum = (Faction)p.Value;
                    p.DonorInfix = r.TryGetProperty("donorInfix", out var di) ? di.GetString() : InfixOf(p.Donor);
                    if (string.IsNullOrEmpty(p.DonorInfix)) throw new Exception("no donor infix");
                    p.DonorWord = p.DonorInfix.Trim('_');
                    p.Infix = "_" + p.Id + "_";
                    p.Subfaction = r.TryGetProperty("subfaction", out var sf) ? sf.GetString() : DefaultSubfaction(p.Donor);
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
                            };
                            p.Heroes.Add(hero);
                            p.HeroById[hero.Id] = hero;
                        }
                    }

                    p.Map = new Mapping(p);
                    p.Map.Load();
                    Units.Load(p);
                    Names.Load(p);
                    DoW4Factions.Resource.Load(p, r);
                    Voices.Load(p);
                    All.Add(p);
                    Plugin.Note($"pack {p.Id} \"{p.Name}\": faction value {p.Value} on {p.Donor} rules ({p.DonorInfix} -> {p.Infix}), {p.Heroes.Count} commanders, " +
                                $"{p.Map.Models.Count} models ({p.Map.Overrides} local overrides, {p.Map.Absent} named but not built), {p.Specs.Count} unit specs, {p.Names.Count} texts");
                }
                catch (Exception e)
                {
                    Plugin.Note($"pack in {Path.GetFileName(d)} not loaded: {e.Message}");
                }
            }
        }

        public static Pack ById(string id) => All.Find(p => p.Id == id);

        public static Pack ForFaction(Faction f)
        {
            if ((int)f < 8) return null;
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
