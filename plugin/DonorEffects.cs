using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib.Config;
using KingArt.Dow.Pool;
using KingArt.VFX;

namespace DoW4Factions
{
    /// <summary>
    /// Donor effects that cannot be hidden with the donor. A model's effect list (ModelInstanceVfxController
    /// _effectConfigs) holds status-effect visuals that are not drawn by anything under the donor object:
    /// - effects that sample the donor's skinned mesh from a pooled effect object elsewhere in the scene (the Ork
    ///   Waaagh! fire), and
    /// - effects played by ONE shared effect graph for every model that has the status (VisualEffectPooledVFX with a
    ///   texture / single-instance binding: the graph sits under the effect pool and is handed the position of each
    ///   model's target bone, e.g. spline03_JNT). The AdeptusMechanicus Noosphere buff is one: a column of cyan
    ///   glyphs above the chest of every model standing in its own network.
    /// Hiding the donor's renderers does nothing to either kind, so for models of pack slots that have a pack model
    /// those entries are taken off the list: the mesh samplers, the three Waaagh statuses, the donor's own flavour
    /// (DonorDefaults) and what the pack names in pack.json "hideEffects" (a StatusEffectType name or an effect's
    /// name; "keepEffects" takes a donor default back out). Entries that sit under the donor (muzzle flashes,
    /// exhausts) are hidden with it by the overlay and stay. Config [General] HideDonorEffects (default on).
    /// </summary>
    internal static class DonorEffects
    {
        internal static bool On = true;
        internal static int Dropped, Stopped;
        static readonly HashSet<string> Logged = new HashSet<string>();
        static readonly HashSet<string> LoggedRemoved = new HashSet<string>();
        // UnleashTheWaaagh, WaaaghCry, WaaaaghOverload: proven to need this on Ork donors
        static readonly HashSet<int> Always = new HashSet<int> { 10, 21, 33 };
        const int StatusType = 2; // KingArt.VFX.EffectType.Status: only then does StatusEffectType mean anything

        /// <summary>Statuses that are plainly the donor faction's own look and say nothing a pack's player needs:
        /// removed for every pack on that donor unless its pack.json "keepEffects" names them.
        /// AdeptusMechanicus: NoosphereBuff (16), the glyph column of the Noosphere network.</summary>
        static readonly Dictionary<Faction, string[]> DonorDefaults = new Dictionary<Faction, string[]>
        {
            { Faction.AdeptusMechanicus, new[] { "NoosphereBuff" } },
        };

        public static void Install(Harmony h)
        {
            if (!On)
            {
                Plugin.Note("donor effects: left alone (HideDonorEffects off)");
                return;
            }

            int n = 0;
            var mc = typeof(ModelInstanceVfxController);
            foreach (var name in new[] { "UpdateBattleSlotId", "InitializeModelConfigs", "InitializeVehicleConfigs" })
                try
                {
                    h.Patch(AccessTools.Method(mc, name), postfix: new HarmonyMethod(typeof(DonorEffects), nameof(Filter)));
                    n++;
                }
                catch (Exception e)
                {
                    Plugin.Note($"donor effects: ModelInstanceVfxController.{name}: {e.Message}");
                }

            try
            {
                h.Patch(AccessTools.Method(mc, "InitializeStructureConfigs"), postfix: new HarmonyMethod(typeof(DonorEffects), nameof(FilterBuilding)));
                n++;
            }
            catch (Exception e)
            {
                Plugin.Note($"donor effects: ModelInstanceVfxController.InitializeStructureConfigs: {e.Message}");
            }

            Plugin.Note($"donor effects: {n} hooks");
            foreach (var p in Packs.All)
            {
                DonorDefaults.TryGetValue(p.Donor, out var d);
                if (p.HideEffects.Count == 0 && p.KeepEffects.Count == 0 && (d == null || d.Length == 0)) continue;
                Plugin.Note($"donor effects: pack {p.Id}: pack list [{string.Join(" ", p.HideEffects)}], donor default [{(d == null ? "" : string.Join(" ", d))}], kept by the pack [{string.Join(" ", p.KeepEffects)}]");
            }
        }

        public static void Filter(ModelInstanceVfxController __instance) => FilterOf(__instance, null);

        /// <summary>Why an entry goes, or null when it stays.</summary>
        internal static string Reason(Pack pack, string name, int effectType, string status, int statusValue, bool skinned)
        {
            if (skinned) return "samples the donor's mesh";
            if (Always.Contains(statusValue) || name.IndexOf("waaagh", StringComparison.OrdinalIgnoreCase) >= 0) return "Waaagh";
            if (pack == null) return null;
            bool isStatus = effectType == StatusType;
            if (pack.HideEffects.Count > 0 && ((name.Length > 0 && pack.HideEffects.Contains(name)) || (isStatus && pack.HideEffects.Contains(status)))) return "pack list";
            if (isStatus && DonorDefaults.TryGetValue(pack.Donor, out var d) && Array.IndexOf(d, status) >= 0 &&
                !pack.KeepEffects.Contains(status) && !(name.Length > 0 && pack.KeepEffects.Contains(name))) return "donor default";
            return null;
        }

        /// <summary>known: the pack of the overlay that draws over this donor; null = worked out from the model id
        /// and slot, and models that keep the donor's look keep their effects.</summary>
        internal static void FilterOf(ModelInstanceVfxController c, Pack known)
        {
            if (!On || c == null) return;
            try
            {
                var id = c._identifier ?? "";
                int slot = c._battleSlotId;
                var pack = known;
                if (pack == null)
                {
                    if (!Packs.AnySlots) return;
                    // a pack's own unit models (md_<pack>_*) are known by name before their slot is (-1 while the
                    // list is built); twins that keep donor model ids are caught when the slot arrives
                    pack = slot > 0 ? Packs.ForSlot(slot) : null;
                    if (pack == null && Units.ModelAlias.ContainsKey(id)) pack = Packs.OfKey(id);
                    if (pack == null || (pack.Map.ModelNameFor(id) == null && !pack.Map.IsNone(id))) return;
                }

                var l = c._effectConfigs;
                if (l == null || l.Count == 0) return;
                List<int> drop = null;
                for (int i = l.Count - 1; i >= 0; i--)
                {
                    var e = l[i];
                    if (e == null) continue;
                    int st = (int)e.StatusEffectType;
                    var n = e.Name ?? "";
                    bool skinned = e.UseSkinnedMeshrenderer;
                    var why = Reason(pack, n, (int)e.EffectType, e.StatusEffectType.ToString(), st, skinned);
                    var key = id + "|" + n + "|" + st;
                    // every removal is said once per model id; the entries that stay only until the log has enough of them
                    if (why != null ? LoggedRemoved.Count < 5000 && LoggedRemoved.Add(key) : Logged.Count < 600 && Logged.Add(key))
                        Plugin.Note($"donor effects: {id} slot {slot} '{n}' type {e.EffectType} status {e.StatusEffectType} skinned-mesh {skinned} target '{e.TargetTransform}' -> {(why != null ? "removed (" + why + ")" : "kept")}");
                    if (why != null) (drop ??= new List<int>()).Add(i);
                    else if (Shots.On && pack != null && e.VisualEffect?.m_AssetGUID is { Length: > 0 } guid && pack.Effects.Instead.TryGetValue(guid, out var other))
                    {
                        var copy = e.MemberwiseClone().Cast<VisualEffectConfiguration>();
                        copy.VisualEffect = EffectColour.Of(e.VisualEffect, other.tone, other.form);
                        l[i] = copy;
                        if (Logged.Add("instead " + key)) Plugin.Note($"donor effects: {id} '{n}' in another {(other.tone == null ? "size" : "colour or size")}");
                    }
                }

                if (drop == null) return;
                // spawned effects remember their place in this list: none may be alive while it shrinks
                try
                {
                    var spawned = c._spawnedEffects;
                    if (spawned != null && spawned.Count > 0)
                    {
                        c.StopAllEffects();
                        Stopped++;
                    }
                }
                catch (Exception e)
                {
                    if (Logged.Add("stop")) Plugin.Note("donor effects: stopping live effects: " + e.Message);
                }

                foreach (var i in drop) l.RemoveAt(i); // highest index first
                Dropped += drop.Count;
            }
            catch (Exception e)
            {
                if (Logged.Add("err")) Plugin.Note("donor effects: " + e.Message);
            }
        }

        /// <summary>
        /// A building shown in stages (Stages.cs: the altars) keeps none of the donor building's everyday effects. Its braziers and some of its steam hang
        /// under it and are hidden with it, but two places near its roof are handed to one shared steam graph when the building appears, and that graph
        /// draws them wherever they then go: a white puff in the air beside ours. Taken off the list before anything has started.
        /// </summary>
        public static void FilterBuilding(ModelInstanceVfxController __instance)
        {
            if (!On || __instance == null) return;
            try
            {
                var id = __instance._identifier;
                if (!Stages.Staged(id)) return;
                var l = __instance._effectConfigs;
                if (l == null) return;
                for (int i = l.Count - 1; i >= 0; i--)
                {
                    var e = l[i];
                    if (e == null) continue;
                    bool drop = e.EffectType is KingArt.VFX.EffectType.Idle or KingArt.VFX.EffectType.VisualEffectIdle or KingArt.VFX.EffectType.Production or KingArt.VFX.EffectType.Research or KingArt.VFX.EffectType.Upgrading;
                    if (LoggedRemoved.Add($"{id}|{i}|{e.Name}|{e.TargetTransform}")) Plugin.Note($"donor effects: {id} '{e.Name}' type {e.EffectType} effect {e.VisualEffect?.m_AssetGUID} target '{(e.OverrideTransformTarget != null ? e.OverrideTransformTarget.name : e.TargetTransform)}' -> {(drop ? "removed (shown in stages)" : "kept")}");
                    if (!drop) continue;
                    l.RemoveAt(i);
                    Dropped++;
                }
            }
            catch (Exception e)
            {
                if (Logged.Add("err building")) Plugin.Note("donor effects, building: " + e.Message);
            }
        }

        static bool _playingFailed;

        /// <summary>
        /// The entries of a donor's effect list that are spawned (playing) now, as "Status 'name'" (or
        /// "Type 'name'" for the others), read from the controller's own spawned-flags (bit i = entry i of the
        /// list). Null when the object has no effect controller.
        /// </summary>
        internal static List<string> Playing(UnityEngine.GameObject donor)
        {
            if (donor == null || _playingFailed) return null;
            try
            {
                var mi = donor.GetComponent<ModelInstance>();
                var c = mi == null ? null : mi.Vfx;
                if (c == null) return null;
                var l = c._effectConfigs;
                var res = new List<string>();
                if (l == null) return res;
                ulong bits = c._isEffectSpawned._bits;
                for (int i = 0; i < l.Count && i < 64; i++)
                {
                    if ((bits & (1UL << i)) == 0) continue;
                    var e = l[i];
                    if (e == null) continue;
                    res.Add(((int)e.EffectType == StatusType ? e.StatusEffectType.ToString() : e.EffectType.ToString()) + " '" + (e.Name ?? "") + "'");
                }

                return res;
            }
            catch (Exception e)
            {
                _playingFailed = true;
                Plugin.Note("donor effects: playing effects not read: " + e.Message);
                return null;
            }
        }

        internal static string Status() => On ? $"donor effects removed {Dropped} (live stopped {Stopped})" : "donor effects kept";
    }
}
