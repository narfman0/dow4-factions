using System;
using System.Collections.Generic;
using System.IO;
using System.Text.Json;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// A pack's own icons for upgrades, research, stratagems and abilities. icons.json, "icons": the donor's id
    /// (upg_ork_boy_nob) or the donor's picture (Icon_upg_ork_moremodels1, which ten upgrades share) -> a picture in the
    /// pack's icons/ folder, named without .png; an id wins over a picture. The twins get the key "&lt;pack id&gt;_icon_&lt;name&gt;",
    /// which Cards answers. Whatever the table does not name keeps the donor's picture; "keep" in the same file says which
    /// of those are meant to (tools/icon_check.py reads it, the plugin does not). Buildings show their card (cards/);
    /// one without a model of its own takes a picture by its construction option's id (con_ork_cover_s1).
    /// </summary>
    internal static class Icons
    {
        const string Atlas = "UpgradeIconsAtlas$$";

        internal static void Load(Pack p)
        {
            var path = Path.Combine(p.Dir, "icons.json");
            if (!File.Exists(path)) return;
            int gone = 0;
            using var doc = JsonDocument.Parse(File.ReadAllText(path), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            if (doc.RootElement.TryGetProperty("icons", out var t) && t.ValueKind == JsonValueKind.Object)
                foreach (var e in t.EnumerateObject())
                {
                    var name = e.Value.GetString();
                    if (File.Exists(PathOf(p, name))) p.Icons[e.Name] = name;
                    else if (gone++ < 5) Plugin.Note($"icons {p.Id}: no icons/{name}.png, {e.Name} keeps the donor's picture");
                }

            Plugin.Note($"icons {p.Id}: {p.Icons.Count} donor icons replaced" + (gone > 0 ? $", {gone} pictures missing" : ""));
        }

        internal static string PathOf(Pack p, string name) => Path.Combine(p.Dir, "icons", name + ".png");

        /// <summary>The pack's picture key for something of the donor's, or the key it has.</summary>
        static string KeyFor(Pack p, string donorId, string key)
        {
            if (p.Icons.TryGetValue(donorId, out var name)) return p.IconPrefix + name;
            if (key != null && key.StartsWith(Atlas, StringComparison.Ordinal) && p.Icons.TryGetValue(key.Substring(Atlas.Length), out name)) return p.IconPrefix + name;
            return key;
        }

        /// <summary>The picture in the build menu icons.json names for a construction option (con_ork_cover_s1), or null: then the building's card is shown.</summary>
        internal static string ForBuilding(Pack p, string donorId) => p.Icons.TryGetValue(donorId, out var name) ? p.IconPrefix + name : null;

        /// <summary>A fresh twin, not yet registered.</summary>
        internal static void Apply(Pack p, string donorId, UnityEngine.Object twin)
        {
            if (p.Icons.Count == 0) return;
            switch (twin)
            {
                case UpgradeData g:
                    g.Icon = KeyFor(p, donorId, g.Icon);
                    if (!string.IsNullOrEmpty(g.AlternativeIcon)) g.AlternativeIcon = KeyFor(p, donorId, g.AlternativeIcon);
                    break;
                case ResearchData r:
                    r.Icon = KeyFor(p, donorId, r.Icon);
                    break;
                case StratagemData s:
                    s.Icon = KeyFor(p, donorId, s.Icon);
                    break;
                case AbstractAbilityData a:
                    a.Icon = KeyFor(p, donorId, a.Icon);
                    break;
            }
        }

        /// <summary>
        /// Neutral points (requisition, power) belong to nobody's faction and get no twin: they offer every faction's own
        /// stage upgrades under the stock ids. Their pictures are answered by key while the local player plays the pack;
        /// no others, or a stock Ork's things would show the pack's icons too.
        /// </summary>
        static HashSet<string> _neutral;

        static HashSet<string> Neutral()
        {
            var set = new HashSet<string>(StringComparer.Ordinal);
            foreach (var kv in StructureData.DataByName)
            {
                if (kv.Key == null || !kv.Key.StartsWith("bdg_com_", StringComparison.Ordinal) || kv.Value == null) continue;
                foreach (var sys in Units.Find<UpgradeSlotsData>(kv.Value.UnitySystemData))
                {
                    if (sys.UpgradeSlots?._list == null) continue;
                    foreach (var slot in sys.UpgradeSlots._list)
                    {
                        if (slot?.AvailableUpgradeOptions?._list == null) continue;
                        foreach (var o in slot.AvailableUpgradeOptions._list)
                            if (!string.IsNullOrEmpty(o?.Upgrade?.Icon)) set.Add(o.Upgrade.Icon);
                    }
                }
            }

            return set;
        }

        /// <summary>The local pack's picture for a stock key of a neutral point's upgrade, or null.</summary>
        internal static string ForNeutral(Pack local, string key)
        {
            if (local.Icons.Count == 0 || !key.StartsWith(Atlas, StringComparison.Ordinal)) return null;
            if (!local.Icons.TryGetValue(key.Substring(Atlas.Length), out var name)) return null;
            if (_neutral == null)
            {
                _neutral = Neutral();
                Plugin.Note($"icons: {_neutral.Count} upgrade pictures on neutral points");
            }

            return _neutral.Contains(key) ? name : null;
        }
    }
}
