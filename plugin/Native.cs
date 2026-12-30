using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Il2CppInterop.Runtime.InteropTypes;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// units.json parts that take a pack beyond its donor faction's own data (Imperial Guard: the game ships Cadians, Sentinels
    /// and the Rogal Dorn with models, weapons and voices, but no faction that could field them):
    ///   "use"    donor model / vehicle id -> another faction's model or vehicle of the game, with its weapons, animations and
    ///            voices, scaled by the usual stats keys. Every twin and every upgrade that names the donor's model gets it.
    ///   "useUpgrades"  donor upgrade id -> a stock upgrade of another faction in its place, under the twin's id.
    ///   "icons"  donor upgrade id -> the stock upgrade whose icons it shows.
    ///   "looks"  donor unit id prefix -> the stock unit whose unit card, icon and voice name it takes.
    ///   "drop"   donor unit id prefix (or an extra unit's id) -> donor upgrade ids its twins do not offer; "*" = all.
    ///   "extra"  units beyond the donor's roster: a second copy of a donor unit under an id of its own.
    ///   "offers" build options added to the pack's buildings, for an extra unit or a twin no building makes. The skirmish AI
    ///            plans in the donor's roster, so it never buys these.
    /// </summary>
    internal sealed class NativeTables
    {
        internal sealed class Offer
        {
            public string Structure, Like, Unit;
            public float[] Price;
            public float Time;
        }

        public readonly Dictionary<string, (string use, Units.Spec stats)> Use = new Dictionary<string, (string, Units.Spec)>(StringComparer.OrdinalIgnoreCase);
        public readonly Dictionary<string, string> UseUpgrades = new Dictionary<string, string>(StringComparer.Ordinal);
        public readonly Dictionary<string, string> Icons = new Dictionary<string, string>(StringComparer.Ordinal);
        public readonly List<(string prefix, string unit)> Looks = new List<(string, string)>();
        public readonly List<(string prefix, HashSet<string> upgrades)> Drop = new List<(string, HashSet<string>)>();
        public readonly List<Units.Spec> Extra = new List<Units.Spec>();
        public readonly List<Offer> Offers = new List<Offer>();

        /// <summary>Donor model / vehicle object -> the pack's scaled copy of the other faction's.</summary>
        public readonly Dictionary<IntPtr, U> Swap = new Dictionary<IntPtr, U>();
        /// <summary>The same by identifier, for the ids the simulation data repeats.</summary>
        public readonly Dictionary<string, string> SwapIds = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

        public bool Any => Use.Count + UseUpgrades.Count + Icons.Count + Looks.Count + Drop.Count + Extra.Count + Offers.Count > 0;

        public T Swapped<T>(T donor) where T : U => donor != null && Swap.TryGetValue(donor.Pointer, out var s) ? (T)s : donor;

        public string LookFor(string donorUnit)
        {
            foreach (var (prefix, unit) in Looks)
                if (donorUnit != null && donorUnit.StartsWith(prefix, StringComparison.Ordinal)) return unit;
            return null;
        }
    }

    internal static class Native
    {
        internal static void Read(Pack p, JsonElement root)
        {
            var n = p.Native;
            void Each(string key, Action<JsonProperty> f)
            {
                if (!root.TryGetProperty(key, out var t) || t.ValueKind != JsonValueKind.Object) return;
                foreach (var e in t.EnumerateObject())
                {
                    try
                    {
                        f(e);
                    }
                    catch (Exception x)
                    {
                        Plugin.Note($"{p.Id}: units.json \"{key}\" {e.Name}: {x.Message}; skipped");
                    }
                }
            }

            Each("use", e =>
            {
                var s = new Units.Spec { Id = e.Name, Donor = e.Name };
                Units.ReadStats(p, "use " + e.Name, e.Value, s);
                n.Use[e.Name] = (e.Value.GetProperty("model").GetString(), s);
            });
            Each("useUpgrades", e => n.UseUpgrades[e.Name] = e.Value.GetString());
            Each("icons", e => n.Icons[e.Name] = e.Value.GetString());
            Each("looks", e => n.Looks.Add((e.Name, e.Value.GetString())));
            n.Looks.Sort((a, b) => b.prefix.Length.CompareTo(a.prefix.Length));
            Each("drop", e =>
            {
                var l = new HashSet<string>(StringComparer.Ordinal);
                foreach (var x in e.Value.EnumerateArray()) l.Add(x.GetString());
                n.Drop.Add((e.Name, l));
            });
            Each("extra", e =>
            {
                if (!e.Name.StartsWith("unit" + p.Infix, StringComparison.Ordinal)) throw new Exception("the id must start with unit" + p.Infix);
                var s = new Units.Spec { Id = e.Name, Donor = e.Value.GetProperty("donor").GetString() };
                if (e.Value.TryGetProperty("card", out var c)) s.Card = c.GetString();
                if (e.Value.TryGetProperty("cardFrom", out var cf)) s.CardFrom = cf.GetString();
                Units.ReadStats(p, "extra " + e.Name, e.Value, s);
                n.Extra.Add(s);
            });
            if (root.TryGetProperty("offers", out var offers))
                foreach (var e in offers.EnumerateArray())
                {
                    var o = new NativeTables.Offer
                    {
                        Structure = e.GetProperty("at").GetString(), Like = e.GetProperty("like").GetString(), Unit = e.GetProperty("unit").GetString(),
                        Time = e.TryGetProperty("time", out var t) ? t.GetSingle() : 0f
                    };
                    if (e.TryGetProperty("price", out var pr)) o.Price = pr.EnumerateArray().Select(x => x.GetSingle()).ToArray();
                    n.Offers.Add(o);
                }

            if (n.Any)
                Plugin.Note($"{p.Id}: other factions' data: {n.Use.Count} models, {n.UseUpgrades.Count} upgrades, {n.Icons.Count} icons, {n.Looks.Count} looks, " +
                            $"{n.Drop.Count} drop rules, {n.Extra.Count} extra units, {n.Offers.Count} build options");
        }

        /// <summary>Before the units are copied: one scaled, registered copy per "use" entry.</summary>
        internal static void MakeModels(Pack pack)
        {
            var n = pack.Native;
            if (n.Use.Count == 0) return;
            var models = new Dictionary<string, ModelData>(StringComparer.OrdinalIgnoreCase);
            foreach (var kv in ModelData.DataByName)
                if (kv.Key != null && kv.Value != null) models[kv.Key] = kv.Value;
            var vehicles = new Dictionary<string, VehicleData>(StringComparer.OrdinalIgnoreCase);
            foreach (var kv in VehicleData.DataByName)
                if (kv.Key != null && kv.Value != null) vehicles[kv.Key] = kv.Value;
            foreach (var kv in n.Use)
            {
                var (use, stats) = kv.Value;
                try
                {
                    U made;
                    U donor;
                    string id;
                    if (models.TryGetValue(kv.Key, out var dm))
                    {
                        if (!models.TryGetValue(use, out var src)) throw new Exception($"no infantry model {use} in the game");
                        var m = Units.CopyModel(pack, stats, src, "md" + pack.Infix + "x_" + kv.Key);
                        (donor, made, id) = (dm, m, m._identifier);
                    }
                    else if (vehicles.TryGetValue(kv.Key, out var dv))
                    {
                        if (!vehicles.TryGetValue(use, out var src)) throw new Exception($"no vehicle {use} in the game");
                        var v = Units.CopyVehicle(pack, stats, src, "md" + pack.Infix + "x_" + kv.Key);
                        (donor, made, id) = (dv, v, v._identifier);
                    }
                    else throw new Exception("the donor has no model or vehicle of that id");

                    n.Swap[donor.Pointer] = made;
                    n.SwapIds[kv.Key] = id;
                }
                catch (Exception e)
                {
                    Plugin.Note($"native {pack.Id}: {kv.Key} -> {use} failed, the donor's model stays: {e.Message}");
                }
            }

            Plugin.Note($"native {pack.Id}: {n.Swap.Count} of {n.Use.Count} donor models replaced by other factions' ones");
        }

        /// <summary>The stock upgrade that stands in for a donor's, or null.</summary>
        internal static UpgradeData UpgradeFor(Pack pack, string donor)
        {
            if (!pack.Native.UseUpgrades.TryGetValue(donor, out var id)) return null;
            if (UpgradeData.TryGetData(id, out var u) && u != null) return u;
            Plugin.Note($"native {pack.Id}: no upgrade {id} in the game, {donor} stays");
            return null;
        }

        /// <summary>An upgrade twin made from another faction's upgrade keeps the donor's slot, faction and price.</summary>
        internal static void SetUpgrade(Pack pack, string donorId, UpgradeData donor, UpgradeData made)
        {
            if (pack.Native.UseUpgrades.ContainsKey(donorId) && donor?.SimulationData != null && made.SimulationData != null)
            {
                made.SimulationData.Faction = donor.SimulationData.Faction;
                made.SimulationData.SlotTag = donor.SimulationData.SlotTag;
            }

            if (!pack.Native.Icons.TryGetValue(donorId, out var id)) return;
            if (!UpgradeData.TryGetData(id, out var look) || look == null)
            {
                Plugin.Note($"native {pack.Id}: no upgrade {id} to take an icon from");
                return;
            }

            made.Icon = look.Icon;
            made.AlternativeIcon = look.AlternativeIcon;
            made.IsImageIcon = look.IsImageIcon;
            made.OverheadIcon = look.OverheadIcon;
        }

        /// <summary>Unit twin: card, icon and voice name of a stock unit of another faction.</summary>
        internal static void SetLook(Pack pack, string donorId, UnitData u)
        {
            var id = pack.Native.LookFor(donorId);
            if (id == null) return;
            if (!UnitData.TryGetData(id, out var look) || look == null)
            {
                Plugin.Note($"native {pack.Id}: no unit {id} to take a look from");
                return;
            }

            u.ShoutIdentifier = look.ShoutIdentifier;
            // who may join the squad (Tag+Attach_ImpCommander): the look's officers as well as the donor's
            if (look.GameplayTags != null && u.GameplayTags != null)
                foreach (var t in look.GameplayTags)
                    if (t?.Type?.Name != null && t.Type.Name.StartsWith("Attach_", StringComparison.Ordinal)) u.GameplayTags.Add(t);
            var from = Units.Find<UIEntityData>(look.UnitySystemData).FirstOrDefault();
            if (from == null) return;
            foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
            {
                ui.CardIdentifier = from.CardIdentifier;
                ui.CardSquareIdentifier = from.CardSquareIdentifier;
                ui.CutOutImageIdentifier = from.CutOutImageIdentifier;
                ui.MainIcon = from.MainIcon;
                ui.SubFactionOverrides?.Clear();
            }
        }

        /// <summary>
        /// An extra unit's "cardFrom": both card pictures of that stock unit. The game's own Cadian commander has none (an empty
        /// square key, and a tall key that names no picture), which the build menu and the unit bar draw as a white box.
        /// </summary>
        internal static void SetCards(Pack pack, Units.Spec extra, UnitData u)
        {
            if (extra?.CardFrom == null) return;
            var from = UnitData.TryGetData(extra.CardFrom, out var stock) && stock != null ? Units.Find<UIEntityData>(stock.UnitySystemData).FirstOrDefault() : null;
            if (from == null)
            {
                Plugin.Note($"native {pack.Id}: no unit {extra.CardFrom} to take the cards of {extra.Id} from");
                return;
            }

            foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
            {
                ui.CardIdentifier = from.CardIdentifier;
                ui.CardSquareIdentifier = from.CardSquareIdentifier;
            }

            Plugin.Note($"native {pack.Id}: {extra.Id} shows the cards of {extra.CardFrom}: {from.CardSquareIdentifier}, {from.CardIdentifier}");
        }

        /// <summary>Takes upgrades off a unit twin (ids inside are the pack's by now): the options, and a slot that comes with one of them.</summary>
        internal static void DropUpgrades(Pack pack, string donorId, UnitData u)
        {
            foreach (var (prefix, list) in pack.Native.Drop)
            {
                if (!donorId.StartsWith(prefix, StringComparison.Ordinal) && !u._identifier.StartsWith(prefix, StringComparison.Ordinal)) continue;
                bool Gone(UpgradeData g)
                {
                    var id = g?._identifier;
                    if (id == null) return false;
                    if (pack.Abilities.Exists(r => r.Carrier != null && r.Carrier.Pointer == g.Pointer)) return false;   // the pack gave it itself
                    return list.Contains("*") || list.Contains(id) || (Packs.ToDonor.TryGetValue(id, out var d) && list.Contains(d));
                }

                int options = 0, slots = 0;
                foreach (var sys in Units.Find<UpgradeSlotsData>(u.UnitySystemData))
                {
                    var l = sys.UpgradeSlots?._list;
                    if (l == null) continue;
                    for (int i = l.Count - 1; i >= 0; i--)
                    {
                        var slot = l[i];
                        var o = slot?.AvailableUpgradeOptions?._list;
                        int left = 0;
                        if (o != null)
                        {
                            for (int k = o.Count - 1; k >= 0; k--)
                            {
                                if (!Gone(o[k]?.Upgrade)) continue;
                                o.RemoveAt(k);
                                options++;
                            }

                            left = o.Count;
                        }

                        if (slot == null || left > 0) continue;
                        // a loadout slot carries the weapon the unit comes with: it stays, empty of choices
                        bool loadout = slot.IgnoreUpgradeActions;
                        if (loadout || (slot.PreInstalledUpgradeData != null && !Gone(slot.PreInstalledUpgradeData))) continue;
                        l.RemoveAt(i);
                        slots++;
                    }
                }

                if (options + slots > 0) Plugin.Note($"native {pack.Id}: {u._identifier} goes without {options} upgrade options and {slots} slots");
            }
        }
    }
}
