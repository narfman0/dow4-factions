using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib.Config;

namespace DoW4Factions
{
    /// <summary>
    /// Every pack as its own entry in the lobby's faction list (an enum value the game does not have).
    /// Only the lobby sees these values: the Game.SetupBattle prefix turns each into its donor faction + a pack slot
    /// before the battle is built. Faction helpers are answered as for the donor, except name and icon.
    /// </summary>
    internal static class FactionList
    {
        internal static int Listed, Asked;
        static Harmony _h;
        static readonly List<System.Reflection.MethodBase> Armed = new List<System.Reflection.MethodBase>();

        public static void Install(Harmony h)
        {
            _h = h;
            try
            {
                h.Patch(AccessTools.Method(typeof(BattleSlotConfig), "GetAvailableFactionsAsList"), postfix: new HarmonyMethod(typeof(FactionList), nameof(AvailableFactions)));
                Plugin.Note("hooked BattleSlotConfig.GetAvailableFactionsAsList");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook GetAvailableFactionsAsList: " + e.Message);
            }

            // the faction helpers are hot and called off the main thread during battle start (patched there they crash
            // the game): patch them only while the lobby is open
            var arm = AccessTools.Method(typeof(Assets.Code.UI.com.kingart.dow.ui.Party.PlayerSlotViewModel), "AssignGameSetupSlot");
            if (arm != null) h.Patch(arm, prefix: new HarmonyMethod(typeof(FactionList), nameof(Arm)));
        }

        public static void Arm()
        {
            if (Armed.Count > 0 || _h == null) return;
            var fx = typeof(FactionExtensions);
            void P(string n, string prefix)
            {
                var m = AccessTools.Method(fx, n);
                if (m == null) return;
                try
                {
                    _h.Patch(m, prefix: new HarmonyMethod(typeof(FactionList), prefix));
                    Armed.Add(m);
                }
                catch (Exception e)
                {
                    Plugin.Note($"could not hook {n}: {e.Message}");
                }
            }

            P("AsFlag", nameof(AsFlag));
            P("FactionNameLocaKey", nameof(NameLocaKey));
            P("Icon", nameof(Icon));
            foreach (var n in new[] { "GetFactionDefaultColor", "GetFactionDefaultSubfaction", "GetFactionDefaultUnitCardSubfaction", "GetShortcutName",
                         "HasResourceType", "IngameHUDAtlasIconPrefix", "ShowBuildButton" })
                P(n, nameof(AsDonor));
            Plugin.Note($"faction list: lobby helpers armed ({Armed.Count})");
        }

        /// <summary>Game.SetupBattle: the battle never sees a pack's faction value.</summary>
        public static void Disarm()
        {
            if (Armed.Count == 0 || _h == null) return;
            foreach (var m in Armed)
            {
                try
                {
                    _h.Unpatch(m, HarmonyPatchType.Prefix, _h.Id);
                }
                catch (Exception e)
                {
                    Plugin.Note($"could not unhook {m.Name}: {e.Message}");
                }
            }

            Plugin.Note($"faction list: lobby helpers disarmed ({Armed.Count})");
            Armed.Clear();
        }

        internal static bool Multiplayer()
        {
            try
            {
                var setup = KingArt.GameCore.ServiceLocator.GetService<Assets.Code.GameSetupService>()?.CurrentSetup;
                return setup != null && setup.IsMultiplayer;
            }
            catch
            {
                return false;
            }
        }

        public static void AvailableFactions(Il2CppSystem.Collections.Generic.List<Faction> __result)
        {
            try
            {
                if (__result == null || Multiplayer()) return;
                foreach (var p in Packs.All)
                {
                    if (!__result.Contains(p.Donor) || __result.Contains(p.Enum)) continue;
                    __result.Add(p.Enum);
                    Listed++;
                }
            }
            catch
            {
            }
        }

        public static bool AsFlag(Faction __0, ref FactionFlags __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            __result = (FactionFlags)(1 << (int)p.Donor);
            return false;
        }

        public static bool NameLocaKey(Faction __0, ref string __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            __result = p.NameKey;
            return false;
        }

        public static bool Icon(ref Faction __0, ref string __result)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return true;
            Asked++;
            // no cards/faction.png in the pack: the donor's icon rather than a missing picture
            if (!Cards.Has(p, "faction"))
            {
                __0 = p.Donor;
                return true;
            }

            __result = p.CardPrefix + "faction";
            return false;
        }

        public static void AsDonor(ref Faction __0)
        {
            var p = Packs.ForFaction(__0);
            if (p == null) return;
            Asked++;
            __0 = p.Donor;
        }
    }
}
