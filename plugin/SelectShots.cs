using System;
using System.Collections.Generic;
using System.IO;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Factions;
using KingArt.Entities;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] SelectShots = "id prefix,..."): selects the local player's first unit or building of each id as soon as it has
    /// one, and saves the game's own screen: debug/select_&lt;id&gt;.png. For what only a selection shows: the build menu of a
    /// building, the unit panel, the card in the unit bar. A unit is shown with its wargear menu open, without it
    /// when its entry ends in ":closed" (it covers the build menu of a builder). [Test] SelectMoney: the
    /// slot gets resources first, else what it cannot pay for is drawn red, and no computer player, who would spend them.
    /// </summary>
    internal static class SelectShots
    {
        internal static readonly List<string> Wanted = new List<string>();
        /// <summary>The picture's name, where it is not the id (the order "menu").</summary>
        internal static readonly Dictionary<string, string> Names = new Dictionary<string, string>();
        internal static bool Money;
        /// <summary>For the simulation thread.</summary>
        static readonly System.Collections.Concurrent.ConcurrentQueue<Action> Jobs = new System.Collections.Concurrent.ConcurrentQueue<Action>();
        static string _selected;
        /// <summary>Pictures ordered with "menu" are taken. What SelectShots itself lists may never come: that is not waited for.</summary>
        internal static bool Done => _selected == null && !Wanted.Exists(Names.ContainsKey);
        static bool _menu;
        static float _t, _next;

        /// <summary>The HUD's wargear menu; the game keeps it in no service, so it is taken from the call each selection makes.</summary>
        static KingArt.UI.DataBindingItems.InGameHud.Upgrades.UpgradeModuleViewModel _wargear;

        public static void Selected(KingArt.UI.DataBindingItems.InGameHud.Upgrades.UpgradeModuleViewModel __instance) => _wargear = __instance;

        /// <summary>[Test] Stratagems: these in place of the ones the slot's commander brings, in the same order. The bar has room for
        /// three, and which three of the faction's it shows depends on the commander chosen in the lobby.</summary>
        internal static string[] Stratagems = Array.Empty<string>();
        static int _placed;

        public static void OtherStratagem(ref string __0, BattleSlotId __1)
        {
            if ((int)__1 != SpawnTest.Slot || _placed >= Stratagems.Length) return;
            var id = Hive.Translate((int)__1, Stratagems[_placed++]);
            Plugin.Note($"select shots: stratagem {__0} -> {id}");
            __0 = id;
        }

        internal static void Install(HarmonyLib.Harmony h)
        {
            if (Stratagems.Length > 0)
                h.Patch(HarmonyLib.AccessTools.Method(typeof(KingArt.BattleLib.Stratagem.StratagemSystem), "RegisterStratagem"),
                    prefix: new HarmonyLib.HarmonyMethod(typeof(SelectShots), nameof(OtherStratagem)));
            if (Wanted.Count > 0 || PlayerOrders.Script.Contains(" menu "))
                h.Patch(HarmonyLib.AccessTools.Method(typeof(KingArt.UI.DataBindingItems.InGameHud.Upgrades.UpgradeModuleViewModel), "RefreshSelection"),
                    postfix: new HarmonyLib.HarmonyMethod(typeof(SelectShots), nameof(Selected)));
            if (!Money) return;
            h.Patch(HarmonyLib.AccessTools.Method(typeof(KingArt.BattleLib.Battle), "ComputeTick"), prefix: new HarmonyLib.HarmonyMethod(typeof(SelectShots), nameof(BeforeTick)));
            h.Patch(HarmonyLib.AccessTools.Method(typeof(KingArt.BattleLib.AI.SkirmishAIPlanner), "Plan"), prefix: new HarmonyLib.HarmonyMethod(typeof(SelectShots), nameof(NoPlan)));
        }

        public static bool NoPlan(KingArt.BattleLib.AI.SkirmishAIPlanner __instance)
        {
            var bb = __instance._blackboard;
            return bb == null || (int)bb.BattleSlotId != Lobby.LocalSlot;
        }

        public static void BeforeTick()
        {
            while (Jobs.TryDequeue(out var j))
            {
                try
                {
                    j();
                }
                catch (Exception e)
                {
                    _refused = e.Message;
                }
            }
        }

        static volatile string _refused;

        static void Pay()
        {
            var slot = (BattleSlotId)Lobby.LocalSlot;
            Jobs.Enqueue(() => Pay(slot));
        }

        /// <summary>Simulation thread.</summary>
        internal static void Pay(BattleSlotId slot)
        {
            foreach (var (what, much) in new[]
                     {
                         (KingArt.BattleLib.Resources.ResourceType.Requisition, 3000f), (KingArt.BattleLib.Resources.ResourceType.Power, 1000f),
                         (KingArt.BattleLib.Resources.ResourceType.Waaagh, 70f), (KingArt.BattleLib.Resources.ResourceType.CommandPoints, 10f)
                     })
                KingArt.BattleLib.Battle.ResourceSystem.GrantResource(slot, what, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, much, false, -1, default);
        }

        internal static void Tick(float dt)
        {
            if (Wanted.Count == 0 && _selected == null) return;
            _t += dt;
            if (_t < _next) return;
            _next = _t + 3f;
            if (_refused != null) Plugin.Note("select shots: no money: " + _refused);
            _refused = null;
            try
            {
                if (_selected != null && _menu)
                {
                    _menu = false;
                    var slots = _wargear?.MainUpgradeSection?.UpgradeSlotItems;
                    if (slots == null) Plugin.Note("select shots: no wargear menu");
                    for (int i = 0; i < (slots?.Count ?? 0); i++)
                    {
                        // the game reads the slot that was clicked: none = a null reference
                        var clicked = slots[i].TryCast<KingArt.UI.DataBindingItems.InGameHud.Upgrades.IUpgradeSlotViewModel>();
                        if (clicked == null) continue;
                        _wargear.SetUpgradeOverViewOpen(true, clicked);
                        break;
                    }

                    return;
                }

                if (_selected != null)
                {
                    if (!Names.TryGetValue(_selected, out var name)) name = _selected;
                    PanelRow.Tell("select_" + name);
                    ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, "select_" + name + ".png"));
                    _selected = null;
                    return;
                }

                var es = PuppetFactory.Instance.EntityService;
                foreach (var kind in new[] { EntityType.Unit, EntityType.Structure })
                {
                    var ids = es.GetBattleSlotEntities((BattleSlotId)Lobby.LocalSlot, new Il2CppSystem.Nullable<EntityType>(kind));
                    if (ids == null) continue;
                    for (int i = 0; i < ids.Count; i++)
                    {
                        var id = es.GetEntityIdentifier(ids[i]);
                        var want = id == null ? null : Wanted.Find(w => id.StartsWith(w.Split(':')[0], StringComparison.Ordinal));
                        if (want == null) continue;
                        KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(ids[i], true);
                        Wanted.Remove(want);
                        _selected = want.Split(':')[0];
                        _menu = kind == EntityType.Unit && _selected == want;
                        if (Money) Pay();
                        Plugin.Note($"select shots: {id} #{ids[i]}");
                        return;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Note("select shots: " + e.Message);   // the first seconds of a battle: asked again
            }
        }
    }
}
