using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.Dow.Pool;

namespace DoW4Factions
{
    /// <summary>
    /// Donor effects that cannot be hidden with the donor: a model's effect list (ModelInstanceVfxController
    /// _effectConfigs) holds status-effect visuals that sample the donor's skinned mesh from a pooled effect object
    /// elsewhere in the scene (the Ork Waaagh! fire is one), so they keep drawing the donor's shape around a pack
    /// model whose donor is hidden. For models of pack slots that have a pack model those entries are taken off the
    /// list. Entries that sit under the donor (muzzle flashes, exhausts) are hidden with it by the overlay and stay.
    /// Config [General] HideDonorEffects (default on).
    /// </summary>
    internal static class DonorEffects
    {
        internal static bool On = true;
        internal static int Dropped, Stopped;
        static readonly HashSet<string> Logged = new HashSet<string>();
        // UnleashTheWaaagh, WaaaghCry, WaaaaghOverload: proven to need this on Ork donors
        static readonly HashSet<int> Always = new HashSet<int> { 10, 21, 33 };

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

            Plugin.Note($"donor effects: {n} hooks");
        }

        public static void Filter(ModelInstanceVfxController __instance) => FilterOf(__instance, false);

        /// <summary>known: the caller has a pack model on this donor (the overlay); else it is worked out from the
        /// model id and slot, and models that keep the donor's look keep their effects.</summary>
        internal static void FilterOf(ModelInstanceVfxController c, bool known)
        {
            if (!On || c == null) return;
            try
            {
                var id = c._identifier ?? "";
                int slot = c._battleSlotId;
                if (!known)
                {
                    if (!Packs.AnySlots) return;
                    // a pack's own unit models (md_<pack>_*) are known by name before their slot is (-1 while the
                    // list is built); twins that keep donor model ids are caught when the slot arrives
                    Pack pack = slot > 0 ? Packs.ForSlot(slot) : null;
                    if (pack == null && Units.ModelAlias.ContainsKey(id)) pack = Packs.OfKey(id);
                    if (pack == null || pack.Map.ModelNameFor(id) == null) return;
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
                    bool off = skinned || Always.Contains(st) || n.IndexOf("waaagh", StringComparison.OrdinalIgnoreCase) >= 0;
                    if (Logged.Count < 600 && Logged.Add(id + "|" + n + "|" + st))
                        Plugin.Note($"donor effects: {id} slot {slot} '{n}' type {e.EffectType} status {e.StatusEffectType} skinned-mesh {skinned} target '{e.TargetTransform}' -> {(off ? "removed" : "kept")}");
                    if (off) (drop ??= new List<int>()).Add(i);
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

        internal static string Status() => On ? $"donor effects removed {Dropped} (live stopped {Stopped})" : "donor effects kept";
    }
}
