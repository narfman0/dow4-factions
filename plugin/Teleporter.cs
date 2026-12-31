using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Control.Actions;
using KingArt.BattleLib.Production;
using KingArt.Data;
using KingArt.ListWrapper;

namespace DoW4Factions
{
    /// <summary>
    /// A building that takes squads in and sets them down elsewhere by teleport. units.json: "teleporters": ["bdg_cus_redeployment_s1"].
    ///
    /// The Space Marines' Thunderhawk Relay puts a squad that walks in into the reserve; what brings it back is a list of actions in the
    /// building's own data (EnterableData, AddUnitToReserveActionConfigData.DeployActions): there one that sends a Thunderhawk. The pack's
    /// copy gets the actions with which a Terminator captain comes back from the reserve instead: the squad stands there, with the flash.
    /// Who may go in, how many, the order, the time and the price stay the building's. No reserve place is used, as before.
    /// </summary>
    internal static class Teleporter
    {
        /// <summary>[Test] StockRelay: the donor's Thunderhawk, to compare.</summary>
        internal static bool Off;
        const string Donor = "abi_spm_termcptuniq_emergencyreserve";
        static readonly HashSet<string> Ids = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>The pack's copy of the building, before it is registered.</summary>
        internal static void Fit(Pack pack, StructureData s)
        {
            if (Off || !pack.Teleporters.Contains(s._identifier)) return;
            var from = Actions();
            if (from == null) { Plugin.Note($"teleporter {s._identifier}: {Donor} has no such actions in this game: left as it is"); return; }
            int n = 0;
            var systems = s.UnitySystemData?._list;
            for (int i = 0; i < (systems?.Count ?? 0); i++)
            {
                var into = systems[i]?.TryCast<EnterableData>()?.OnEnteredEffects?._list;
                for (int k = 0; k < (into?.Count ?? 0); k++)
                {
                    var put = into[k]?.TryCast<AddUnitToReserveActionConfigData>();
                    if (put == null) continue;
                    put.DeployActions = from;
                    // AddUnitToReserveAction.Execute spares squads in a building a reserve place, and the look whether one is free, only when
                    // they leave by Thunderhawk. With a full reserve the squad would not go in and nothing would say so.
                    put.SimulationData.DoesNotUseSlot = true;
                    n++;
                }
            }

            if (n > 0) Ids.Add(s._identifier);
            Plugin.Note($"teleporter {s._identifier}: {n} list(s) of deploy actions replaced, {from._list.Count} actions");
        }

        /// <summary>Spawn from the reserve and the flash; the rest of the captain's list concerns his own models.</summary>
        static ActionDataList Actions()
        {
            if (!AbstractAbilityData.TryGetData(Donor, out var a) || a == null) return null;
            foreach (var l in new[] { a.OnRegisterAbilityActions, a.OnStartExecutionActions, a.ExecutingAbilityActions, a.OnFinishExecutionActions })
                if (In(l) is { } hit) return hit;
            var steps = a.TryCast<MultiStepAbilityData>()?.Steps?._list;
            for (int i = 0; i < (steps?.Count ?? 0); i++)
                if (In(steps[i]?.Actions) is { } hit) return hit;
            return null;
        }

        static ActionDataList In(ActionDataList l)
        {
            for (int i = 0; i < (l?._list?.Count ?? 0); i++)
            {
                var from = l._list[i]?.TryCast<AddUnitToReserveActionConfigData>()?.DeployActions?._list;
                if (from == null) continue;
                var made = new ActionDataList { _list = new Il2CppSystem.Collections.Generic.List<AbstractActionConfigData>() };
                for (int k = 0; k < from.Count; k++)
                {
                    var kind = from[k]?.GetIl2CppType().Name;
                    if (kind == nameof(SpawnReserveEntityActionConfigData) || kind == nameof(PlayVfxEffectActionConfigData)) made._list.Add(from[k]);
                }

                if (made._list.Count > 0 && made._list[0].TryCast<SpawnReserveEntityActionConfigData>() != null) return made;
            }

            return null;
        }

        internal static void Install(Harmony h)
        {
            if (Off) return;
            Plugin.Hook(h, typeof(AddUnitToReserveAction), "GetDeploymentType", typeof(Teleporter), postfix: nameof(Kind));
        }

        /// <summary>
        /// The game knows a teleport by the Terminators' names and takes everything else without a Thunderhawk for a drop pod: marker, sound
        /// and announcement go by this. Nothing in the simulation asks for it once the actions are set.
        /// </summary>
        public static void Kind(AddUnitToReserveAction __instance, ref DeploymentType __result)
        {
            try
            {
                int at = __instance._entranceStructureEntityId;
                if (at < 0 || __result != DeploymentType.Droppod || Ids.Count == 0) return;
                if (Ids.Contains(SimRead.Id(at))) __result = DeploymentType.TerminatorTeleport;
            }
            catch (Exception e)
            {
                Plugin.Note("teleporter: " + e.Message);
            }
        }
    }
}
