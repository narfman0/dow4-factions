using System;
using System.Collections.Generic;
using Assets.Code.ArmyPainter;
using Assets.Code.ArmyPainter.Serialization;
using Assets.Code.UI.com.kingart.dow.ui.ViewModels;
using KingArt.BattleLib.Config;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// The packs in the game's Army Painter: each pack is an entry of the painter's faction list, its schemes.json are
    /// built-in schemes of that entry, and "set active" there chooses the colours the pack's army is drawn in.
    /// A pack's faction value is given out at run time and means nothing without this plugin, so it must never reach the
    /// player's profile (saved, and uploaded): the choice is kept in this plugin's own config, and the three profile
    /// calls are stopped for pack values.
    /// </summary>
    internal static class Painter
    {
        internal static bool On = true;
        internal static readonly Dictionary<string, Action<string>> Keep = new Dictionary<string, Action<string>>(StringComparer.Ordinal);
        /// <summary>Text key -> model name, for the painter's model list.</summary>
        internal static readonly Dictionary<string, string> Labels = new Dictionary<string, string>(StringComparer.Ordinal);
        const string Mark = "fac-";
        internal static ArmyPainterViewModel Vm;
        static int _errors;

        static void Fail(string where, Exception e)
        {
            if (_errors++ < 20) Plugin.Note($"painter: {where}: {e}");
        }

        internal static string IdOf(Pack p, Scheme s) => Mark + p.Id + "-" + s.Id;

        /// <summary>The pack a scheme was made for. The game names a player's scheme after the one it was copied from.</summary>
        static Pack Owner(string identifier)
        {
            if (identifier == null || !identifier.StartsWith(Mark, StringComparison.OrdinalIgnoreCase)) return null;
            foreach (var p in Packs.All)
                if (identifier.StartsWith(Mark + p.Id + "-", StringComparison.OrdinalIgnoreCase)) return p;
            return null;
        }

        /// <summary>ArmyPainterViewModel.Prepare builds the faction list from a static list and the lobby's name and icon helpers.</summary>
        public static void Prepare(ArmyPainterViewModel __instance)
        {
            if (!On) return;
            Vm = __instance;
            try
            {
                FactionList.Arm();
                var svc = __instance.ArmyPainterSchemeService;
                var list = ArmyPainterViewModel._armyPainterFactions._baseList;
                foreach (var p in Packs.All)
                {
                    if (p.Enum == Packs.NoValue || p.Schemes.Count == 0) continue;
                    if (!Paintable(p))
                    {
                        Plugin.Note($"painter: {p.Name} is not offered: no units and buildings with a .paint file are installed");
                        continue;
                    }

                    int n = Register(svc, p);
                    if (n == 0) continue;
                    if (!list.Contains(p.Enum)) list.Add(p.Enum);
                    Plugin.Note($"painter: {p.Name} listed as {(int)p.Enum} with {n} schemes");
                }
            }
            catch (Exception e)
            {
                Fail("open", e);
            }
        }

        /// <summary>Something to stand on the stage and take the colours, in both of the painter's lists. The published downloads
        /// hold no models: such an army is drawn with the donor's, and a scheme chosen here would do nothing.</summary>
        static bool Paintable(Pack p)
        {
            bool unit = false, building = false;
            foreach (var s in p.Map.Models.Values)
            {
                if (!System.IO.File.Exists(System.IO.Path.ChangeExtension(System.IO.Path.Combine(p.Dir, "models", s.File), ".paint"))) continue;
                if (s.Name.StartsWith("bld_", StringComparison.OrdinalIgnoreCase)) building = true;
                else unit = true;
                if (unit && building) return true;
            }

            return false;
        }

        static int Register(ArmyPainterSchemeService svc, Pack p)
        {
            var all = svc._builtInSchemes;
            ArmyPainterSchemeData root = null;
            var have = new Dictionary<string, ArmyPainterSchemeData>(StringComparer.Ordinal);
            for (int i = 0; i < all.Count; i++)
            {
                var s = all[i];
                if (s == null) continue;
                if (s.Identifier != null && s.Identifier.StartsWith(Mark + p.Id + "-", StringComparison.Ordinal)) have[s.Identifier] = s;
                else if (root == null && s.Faction == p.Donor && s.IsRoot) root = s;
            }

            if (root == null)
            {
                Plugin.Note($"painter: no built-in scheme of {p.Donor} to start {p.Name} from");
                return 0;
            }

            foreach (var s in p.Schemes)
            {
                var id = IdOf(p, s);
                if (have.TryGetValue(id, out var was))
                {
                    was.Faction = p.Enum;   // the value may have moved since
                    was.Title = Lang.Own(p, s.Name);
                    continue;
                }

                var d = new ArmyPainterSchemeData(root) { Identifier = id, Title = Lang.Own(p, s.Name), BasedOnScheme = root.Identifier, Faction = p.Enum };
                Put(d.BaseValues.PrimaryColor, s.C, 0);
                Put(d.BaseValues.SecondaryColor, s.C, 3);
                Put(d.BaseValues.TertiaryColor, s.C, 6);
                all.Add(d);
            }

            return p.Schemes.Count;
        }

        /// <summary>One of the three colours, as an override. The copy has colour objects of its own, the donor's scheme is not touched.</summary>
        static void Put(StructureColorData c, float[] v, int at)
        {
            c.OverrideColor = new Color(v[at], v[at + 1], v[at + 2], 1f);
            c.OverrideActive = true;
        }

        /// <summary>The painter writes an edited colour to the paint the donor's scheme links it to, which an override hides:
        /// for a pack the override is the colour, so the edit goes there too.</summary>
        public static void Edited(ArmyPainterViewModel __instance, Color __0, Assets.Code.UI.com.kingart.dow.ui.DataBindingItems.ArmyPainter.SimpleColorType __1)
        {
            try
            {
                if (Packs.ForFaction(__instance.CurrentFaction) == null) return;
                __instance._workingScheme?.BaseValues.SetOverrideStructureColor(__1, __0);
            }
            catch (Exception e)
            {
                Fail("edit", e);
            }
        }

        internal static float[] ColoursOf(ArmyPainterSchemeData d)
        {
            var v = new float[9];
            var b = d.BaseValues;
            for (int i = 0; i < 3; i++)
            {
                var c = b.GetStructureColor(i == 0 ? b.PrimaryColor : i == 1 ? b.SecondaryColor : b.TertiaryColor);
                v[3 * i] = c.r;
                v[3 * i + 1] = c.g;
                v[3 * i + 2] = c.b;
            }

            return v;
        }

        static bool BuiltIn(string identifier)
        {
            var p = Owner(identifier);
            if (p == null) return false;
            foreach (var s in p.Schemes)
                if (IdOf(p, s) == identifier) return true;
            return false;
        }

        /// <summary>RefreshButtonVisibility prefix. The painter takes a scheme that is based on another one for the player's own
        /// and offers to edit and delete it: a pack's presets are based on a donor's, but are to be copied, as the game's are.</summary>
        public static void Buttons(ArmyPainterViewModel __instance)
        {
            try
            {
                if (!__instance._selectedPresetIsRoot && BuiltIn(__instance.SelectedPreset?.SchemeData?.Identifier)) __instance.SelectedPresetIsRoot = true;
            }
            catch (Exception e)
            {
                Fail("buttons", e);
            }
        }

        /// <summary>Its postfix: no advanced schemes for a pack (they paint the parts of the donor's models).</summary>
        public static void ButtonsDone(ArmyPainterViewModel __instance)
        {
            try
            {
                if (Packs.ForFaction(__instance.CurrentFaction) != null) __instance.CreateNewAdvancedButton.IsVisible = false;
            }
            catch (Exception e)
            {
                Fail("buttons", e);
            }
        }

        /// <summary>The identifier of the scheme the pack's army wears now, for the painter to open on.</summary>
        internal static string ActiveId(ArmyPainterSchemeService svc, Pack p)
        {
            var mine = p.Mine ?? p.Schemes[0];
            if (p.Schemes.Contains(mine)) return IdOf(p, mine);
            var l = svc._customSchemes;
            for (int i = 0; i < l.Count; i++)
                if (l[i] != null && l[i].Faction == p.Enum && Paint.Hex(ColoursOf(l[i])) == Paint.Hex(mine.C)) return l[i].Identifier;
            return IdOf(p, p.Schemes[0]);
        }

        static ArmyPainterSchemeData Custom(ArmyPainterSchemeService svc, string id)
        {
            var l = svc._customSchemes;
            for (int i = 0; i < l.Count; i++)
                if (l[i] != null && l[i].Identifier == id) return l[i];
            return null;
        }

        /// <summary>RefreshSavedSchemes postfix: the faction value in a saved file is the one of the day it was saved.</summary>
        public static void Saved(ArmyPainterSchemeService __instance)
        {
            try
            {
                var l = __instance._customSchemes;
                for (int i = 0; i < l.Count; i++)
                {
                    var p = Owner(l[i]?.Identifier);
                    if (p != null && p.Enum != Packs.NoValue && l[i].Faction != p.Enum) l[i].Faction = p.Enum;
                }
            }
            catch (Exception e)
            {
                Fail("saved schemes", e);
            }
        }

        // ---------- the model list ----------

        /// <summary>List entry (a copy of a donor archetype) -> the pack model that stands there.</summary>
        static readonly Dictionary<IntPtr, ModelSpec> Entries = new Dictionary<IntPtr, ModelSpec>();
        static readonly Dictionary<string, KingArt.Data.ArmyPainterArchetypeConfig> Copies = new Dictionary<string, KingArt.Data.ArmyPainterArchetypeConfig>(StringComparer.Ordinal);
        static bool _filled, _filling;

        internal static ModelSpec SpecOf(KingArt.Data.ArmyPainterArchetypeConfig c) => c != null && Entries.TryGetValue(c.Pointer, out var s) ? s : null;

        public static void RefreshModels() => _filled = false;

        /// <summary>
        /// The painter offers its donor archetypes one by one, only those of the mode it is in (units or structures). For a
        /// pack the first of the donor's becomes one entry per pack model; the others are left out.
        /// </summary>
        public static bool TryAddArchetype(ArmyPainterViewModel __instance, KingArt.Data.ArmyPainterArchetypeConfig __0, string __1, Faction __4)
        {
            if (_filling) return true;
            var p = Packs.ForFaction(__4);
            if (p == null) return true;
            if (_filled || __0 == null || __0.Faction != p.Donor || !__0.ShowInArmyPainter) return false;
            try
            {
                _filled = _filling = true;
                bool buildings = __0.UseSimplePaintMode;
                Plugin.Note($"painter: {p.Name} {(buildings ? "structures" : "units")} stand in for {__0.Identifier} ({__1}): distance {__0.CameraDistance}, least {__0.MinDistance}, focus {__0.FocalPointHeight}");
                int n = 0;
                foreach (var spec in p.Map.Models.Values)
                {
                    bool bld = spec.Name.StartsWith("bld_", StringComparison.OrdinalIgnoreCase);
                    if (bld != buildings || spec.Failed) continue;
                    if (spec.Height > 0f && spec.Height < 0.2f) continue;   // an invisible marker (tyr bld_drop), nothing to look at
                    var key = p.Id + "_" + spec.Name;
                    if (!Copies.TryGetValue(key, out var c) || c == null)
                    {
                        c = UnityEngine.Object.Instantiate(__0);
                        c.hideFlags = HideFlags.DontUnloadUnusedAsset;
                        c.LocalizationKeyOverride = "fac_painter_" + key;
                        Labels[c.LocalizationKeyOverride] = string.IsNullOrWhiteSpace(spec.Title) ? Title(spec.Name) : spec.Title;
                        float h = spec.Height > 0f ? spec.Height : bld ? 8f : 2.5f;
                        // the game's own: a 2 m ranger 14 (least 10), its 18 m headquarters 95 (least 40)
                        c.CameraDistance = h * 5f + 4f;
                        c.MinDistance = bld ? h * 2.2f : h * 4f + 2f;
                        c.FocalPointHeight = h * 0.6f;
                        // three colours, as the game has it for buildings: a pack has no more of them
                        c.UseSimplePaintMode = true;
                        Copies[key] = c;
                    }

                    Entries[c.Pointer] = spec;
                    __instance.TryAddArchetype(c, __1, new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.PuppetVariant.PuppetVariant>(),
                        new Il2CppSystem.Collections.Generic.List<KingArt.Data.ArmyPainterExtraModelVariants>(), p.Donor, n++);
                }

                Plugin.Note($"painter: {n} models of {p.Name} listed");
            }
            catch (Exception e)
            {
                Fail("model list", e);
            }
            finally
            {
                _filling = false;
            }

            return false;
        }

        /// <summary>The painter's texts carry the faction's number (painter_28_primary): a pack's are its donor's.</summary>
        internal static string TextKey(string key)
        {
            if (!On || !key.StartsWith("painter_", StringComparison.Ordinal)) return key;
            int e = key.IndexOf('_', 8);
            if (e < 9 || !int.TryParse(key.Substring(8, e - 8), out var n) || n < 7) return key;
            var p = Packs.ForFaction((Faction)n);
            return p == null ? key : "painter_" + (int)p.Donor + key.Substring(e);
        }

        /// <summary>A model's name in the list; key = fac_painter_(pack)_(model).</summary>
        internal static string Shown(string key, string label)
        {
            if (!Lang.Foreign) return label;
            int e = key.IndexOf('_', 12);
            var p = e < 0 ? null : Packs.ById(key.Substring(12, e - 12));
            return p == null ? label : Lang.Own(p, label);
        }

        static string Title(string model)
        {
            var w = (model.StartsWith("bld_", StringComparison.OrdinalIgnoreCase) ? model.Substring(4) : model).Split('_', StringSplitOptions.RemoveEmptyEntries);
            for (int i = 0; i < w.Length; i++) w[i] = w[i] == "hq" ? "Headquarters" : char.ToUpperInvariant(w[i][0]) + w[i].Substring(1);
            return string.Join(" ", w);
        }

        /// <summary>The sharing module's "create code": a pack's scheme means nothing to the server or to other players.</summary>
        public static bool Share(ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            try
            {
                if (Vm == null || Packs.ForFaction(Vm.CurrentFaction) == null) return true;
                Plugin.Note("painter: schemes of a pack are not shared online");
            }
            catch (Exception e)
            {
                Fail("share", e);
            }

            __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
            return false;
        }

        /// <summary>RefreshActiveScheme uploads the player's active scheme again: not a pack's.</summary>
        public static bool RefreshActive(Faction __0) => Packs.ForFaction(__0) == null;

        public static bool SetActive(ArmyPainterSchemeService __instance, Faction __0, string __1)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            try
            {
                foreach (var s in p.Schemes)
                {
                    if (IdOf(p, s) != __1) continue;
                    p.Mine = s;
                    if (Keep.TryGetValue(p.Id, out var keep)) keep(s.Name);
                    Plugin.Note($"painter: {p.Name} is now in {s.Name}");
                    return false;
                }

                var d = Custom(__instance, __1);
                if (d == null)
                {
                    Plugin.Note($"painter: {p.Name}: no scheme '{__1}'; nothing changed");
                    return false;
                }

                p.Mine = Paint.MakeOwn((d.Title ?? "").Replace(',', ' ').Replace('#', ' ').Trim(), ColoursOf(d));
                if (Keep.TryGetValue(p.Id, out var own)) own(p.Mine.Name + " " + Paint.Hex(p.Mine.C));
                Plugin.Note($"painter: {p.Name} is now in the player's scheme {p.Mine.Name} {Paint.Hex(p.Mine.C)}");
            }
            catch (Exception e)
            {
                Fail("set active", e);
            }

            return false;
        }

        public static bool IsActive(ArmyPainterSchemeService __instance, Faction __0, string __1, ref bool __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            try
            {
                var mine = p.Mine ?? p.Schemes[0];
                __result = IdOf(p, mine) == __1;
                if (!__result && mine.Id.StartsWith("own", StringComparison.Ordinal) && !p.Schemes.Contains(mine))
                {
                    var d = Custom(__instance, __1);
                    __result = d != null && Paint.Hex(ColoursOf(d)) == Paint.Hex(mine.C);
                }
            }
            catch (Exception e)
            {
                Fail("is active", e);
            }

            return false;
        }

        public static bool ClearActive(Faction __0)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            p.Mine = null;
            if (p.Schemes.Count > 0 && Keep.TryGetValue(p.Id, out var keep)) keep(p.Schemes[0].Name);
            return false;
        }

        /// <summary>UserProfileManager.SetArmyPainterScheme / RemoveArmyPainterScheme: never with a pack's value.</summary>
        public static bool Profile(Faction __0)
        {
            if (Packs.ForFaction(__0) == null) return true;
            Plugin.Note("painter: kept a pack's faction value out of the profile");
            return false;
        }

        public static bool Upload(Faction __0, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            if (Packs.ForFaction(__0) == null) return true;
            Plugin.Note("painter: kept a pack's scheme from being uploaded");
            __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
            return false;
        }
    }
}
