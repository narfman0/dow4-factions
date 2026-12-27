using System;
using System.IO;
using Assets.Code.ArmyPainter;
using KingArt.GameCore;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test: [Test] Painter = pack id. Opens the Army Painter from the title screen, picks the pack in its faction list,
    /// walks through schemes, units and structures, sets a scheme active, makes and applies one of its own and goes back to
    /// the donor, with a picture (debug/painter_*.png) and a log line at every step. No battle. The run ends by AutoPlay's time limit.
    /// </summary>
    internal static class PainterTest
    {
        internal static string PackId = "";
        static int _step;
        static float _at;
        static int _shots;

        // The test copy has two of the game's biomes and lacks the one with the painter's scenes "AP_Common" (the places the
        // models stand on) and "AP_Highland_master" (the default backdrop): stand-ins, only in this test.
        static float _prepared = -1f;
        const string Backdrop = "AP_HiveCity_master";

        public static bool Roots(ArmyPainterSceneManager __instance, ref Il2CppSystem.Threading.Tasks.Task __result)
        {
            try
            {
                if (__instance._root == null)
                {
                    Transform Place(string name)
                    {
                        var go = new GameObject(name);
                        UnityEngine.Object.DontDestroyOnLoad(go);
                        return go.transform;
                    }

                    __instance._root = Place("Root");
                    __instance._rootStructure = Place("Root_Structure");
                    __instance._rootLastStand = Place("Root_tls");
                    var l = Place("Light").gameObject.AddComponent<Light>();
                    l.type = LightType.Directional;
                    l.transform.rotation = Quaternion.Euler(45f, 150f, 0f);
                    l.intensity = 12f;
                    _prepared = Time.realtimeSinceStartup;
                    Plugin.Note("painter test: stand-in for AP_Common made");
                }
            }
            catch (Exception e)
            {
                Plugin.Note("painter test: roots: " + e);
            }

            __result = Il2CppSystem.Threading.Tasks.Task.CompletedTask;
            return false;
        }

        public static void Scene(ref string __0) => __0 = Backdrop;

        static void Next(float wait)
        {
            _step++;
            _at = Time.realtimeSinceStartup + wait;
        }

        static void Shot(string name)
        {
            var dir = Path.Combine(Plugin.Dir, "debug");
            Directory.CreateDirectory(dir);
            ScreenCapture.CaptureScreenshot(Path.Combine(dir, $"painter_{++_shots:00}_{name}.png"));
        }

        static string State()
        {
            var vm = Painter.Vm;
            var pre = vm.SelectedPreset;
            var id = pre == null ? "-" : pre.SchemeData == null ? "?" : pre.SchemeData.Identifier;
            return $"buttons create {vm.CreateNewButton.IsVisible} advanced {vm.CreateNewAdvancedButton.IsVisible} edit {vm.EditExistingButton.IsVisible} delete {vm.DeleteButton.IsVisible}, faction {vm.SelectedFaction?.Text} ({(int)vm.CurrentFaction}), scheme {id}, model {vm.SelectedModel}";
        }

        static void Say(string shot)
        {
            Plugin.Note($"painter test: {shot}: {State()}, on stage {Preview.Now}");
            Shot(shot);
        }

        /// <summary>Painter = all: every pack in turn, its first unit and its first building.</summary>
        static void Round(int n)
        {
            var vm = Painter.Vm;
            int i = n / 4;
            if (i >= Packs.All.Count)
            {
                Plugin.Note("painter test: done");
                _step = -1;
                return;
            }

            var p = Packs.All[i];
            Next(n % 2 == 0 ? 9 : 2);
            switch (n % 4)
            {
                case 0:
                    var list = Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel._armyPainterFactions._baseList;
                    int at = -1;
                    for (int k = 0; k < list.Count; k++)
                        if (list[k] == p.Enum) at = k;
                    if (at < 0) Plugin.Note($"painter test: {p.Name} is NOT listed");
                    else vm.SelectedFaction = vm.AvailableFactions[at];
                    break;
                case 1: Say(p.Id + "_unit"); break;
                case 2: vm.OnSwitchUnitType(); break;
                case 3:
                    Say(p.Id + "_structure");
                    vm.OnSwitchUnitType();
                    break;
            }
        }

        /// <summary>One action or one picture per call; pictures come a few seconds after the action before them.</summary>
        static void Walk(Pack p, int n)
        {
            var vm = Painter.Vm;
            Next(n % 2 == 0 ? 2 : 7);   // even = picture, odd = action
            switch (n)
            {
                case 0: Say("tau"); break;
                case 1: vm.NextScheme(); break;
                case 2: Say("next_scheme"); break;
                case 3: for (int i = 0; i < 9; i++) vm.NextUnit(); break;
                case 4: Say("tenth_unit"); break;
                case 5: vm.OnSwitchUnitType(); break;
                case 6: Say("structures"); break;
                case 7: vm.NextUnit(); break;
                case 8: Say("second_structure"); break;
                case 9: vm.SetActiveScheme(); break;
                case 10:
                    Say("active");
                    Plugin.Note($"painter test: chosen {p.Mine?.Name ?? "-"}");
                    break;
                case 11:
                    vm.CreateScheme();
                    break;
                case 12:
                    Say("new_scheme");
                    var slots = vm.ModifierInteractables;
                    for (int i = 0; i < slots.Count; i++) Plugin.Note($"painter test: slot {i}: {slots[i].GetIl2CppType().FullName}");
                    break;
                case 13:
                    vm.OnSimpleColorChanged(new Color(0.8f, 0.05f, 0.55f, 1f), Assets.Code.UI.com.kingart.dow.ui.DataBindingItems.ArmyPainter.SimpleColorType.Primary);
                    break;
                case 14: Say("edited"); break;
                case 15: vm.SaveScheme(true); break;
                case 16:
                    Say("saved");
                    Plugin.Note($"painter test: chosen {p.Mine?.Name ?? "-"} {(p.Mine == null ? "" : Paint.Hex(p.Mine.C))}, active {vm.ArmyPainterSchemeService.IsActiveScheme(p.Enum, vm.SelectedPreset?.SchemeData?.Identifier)}");
                    break;
                case 17: vm.OnSwitchUnitType(); break;
                case 18: Say("own_scheme_unit"); break;
                case 19:
                    var list = Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel._armyPainterFactions._baseList;
                    for (int i = 0; i < list.Count; i++)
                        if (list[i] == p.Donor) vm.SelectedFaction = vm.AvailableFactions[i];
                    break;
                case 20:
                    Say("donor_again");
                    break;
                case 21: vm.OnSwitchUnitType(); break;
                case 22:
                    Say("donor_structure");
                    Plugin.Note("painter test: done");
                    _step = -1;
                    break;
            }
        }

        internal static void Tick()
        {
            if (PackId.Length == 0 || _step < 0) return;
            var now = Time.realtimeSinceStartup;
            if (now < _at) return;
            try
            {
                bool all = PackId == "all";
                var p = all ? (Packs.All.Count > 0 ? Packs.All[0] : null) : Packs.ById(PackId);
                var ui = ServiceLocator.GetService<KingArt.Ui.Public.Services.IUiStateMachine>();
                if (p == null || ui == null) return;
                switch (_step)
                {
                    case 0:
                        if (string.IsNullOrEmpty(ui.CurrentStateId)) return;
                        Plugin.Note("painter test: first screen " + ui.CurrentStateId);
                        Next(25);
                        break;
                    case 1:
                        // the game loads the painter's scene some time after the title screen; a player is never faster
                        if ((_prepared < 0f || now < _prepared + 20f) && now < 150f) return;
                        Plugin.Note("painter test: " + ui.CurrentStateId + " -> ArmyPainter");
                        ui.NavigateToState("ArmyPainter", true, false, false, false,
                            (Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>)null);
                        Next(20);
                        break;
                    case 2:
                        if (Painter.Vm == null)
                        {
                            Plugin.Note("painter test: the painter did not open; screen " + ui.CurrentStateId);
                            _step = -1;
                            return;
                        }

                        Plugin.Note("painter test: open, " + State());
                        Shot("open");
                        Next(3);
                        break;
                    case 3:
                        var at = -1;
                        var list = Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel._armyPainterFactions._baseList;
                        for (int i = 0; i < list.Count; i++)
                            if (list[i] == p.Enum) at = i;
                        var shown = Painter.Vm.AvailableFactions;
                        Plugin.Note($"painter test: {shown.Count} factions shown, {p.Name} at {at}");
                        if (at < 0 || at >= shown.Count)
                        {
                            _step = -1;
                            return;
                        }

                        Painter.Vm.SelectedFaction = shown[at];
                        Next(12);
                        break;
                    default:
                        if (all) Round(_step - 4);
                        else Walk(p, _step - 4);
                        break;
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"painter test: step {_step} failed: {e}");
                _step = -1;
            }
        }
    }
}
