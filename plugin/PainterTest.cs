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

        // A test copy without all of the game's biomes lacks the painter's scenes "AP_Common" (the places the models stand on)
        // and "AP_Highland_master" (the default backdrop): stand-ins then, only in this test. StageStandIn = true forces them.
        internal static bool Forced;
        internal static bool StandIn
        {
            get
            {
                if (Forced) return true;
                var biomes = Path.GetFullPath(Path.Combine(Application.dataPath, "..", "..", "biomes"));
                foreach (var b in new[] { "Highlands" })
                    if (!Directory.Exists(Path.Combine(biomes, b))) return true;
                return false;
            }
        }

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

        // The backdrop of the test copy comes without the exposure its missing scene sets: everything is white. A fixed
        // exposure instead, the one of Evs whose picture of the first model is nearest to a middle grey.
        static readonly float[] Evs = { 4f, 6f, 8f, 10f, 12f, 14f, 16f };
        static UnityEngine.Rendering.HighDefinition.Exposure _exposure;
        static float _bestEv = 10f, _bestOff = 9f;

        static void Expose(float ev)
        {
            if (_exposure == null)
            {
                var go = new GameObject("painter_test_volume");
                UnityEngine.Object.DontDestroyOnLoad(go);
                var v = go.AddComponent<UnityEngine.Rendering.Volume>();
                v.isGlobal = true;
                v.priority = 10000f;
                var profile = ScriptableObject.CreateInstance<UnityEngine.Rendering.VolumeProfile>();
                _exposure = profile.Add(Il2CppInterop.Runtime.Il2CppType.Of<UnityEngine.Rendering.HighDefinition.Exposure>(), true).Cast<UnityEngine.Rendering.HighDefinition.Exposure>();
                _exposure.mode.value = UnityEngine.Rendering.HighDefinition.ExposureMode.Fixed;
                v.sharedProfile = profile;
            }

            _exposure.fixedExposure.value = ev;
        }

        static float Grey(string file)
        {
            var t = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            ImageConversion.LoadImage(t, File.ReadAllBytes(file), false);
            float sum = 0f;
            for (int x = 0; x < 20; x++)
                for (int y = 0; y < 20; y++)
                {
                    var c = t.GetPixel((int)(t.width * (0.4f + 0.02f * x)), (int)(t.height * (0.2f + 0.025f * y)));
                    sum += (c.r + c.g + c.b) / 3f;
                }

            UnityEngine.Object.Destroy(t);
            return sum / 400f;
        }

        /// <summary>Painter = all: finds the exposure, then every pack in turn, its first unit and its first building.</summary>
        static void Round(int n)
        {
            var vm = Painter.Vm;
            int sweep = Evs.Length * 2;
            if (n < sweep)
            {
                if (n % 2 == 0) Expose(Evs[n / 2]);
                else Shot("ev" + Evs[n / 2]);
                Next(1.5f);
                return;
            }

            if (n == sweep)
            {
                for (int k = 0; k < Evs.Length; k++)
                {
                    var file = Directory.GetFiles(Path.Combine(Plugin.Dir, "debug"), "painter_*_ev" + Evs[k] + ".png");
                    if (file.Length == 0) continue;
                    var g = Grey(file[0]);
                    Plugin.Note($"painter test: exposure {Evs[k]}: grey {g:0.00}");
                    if (Math.Abs(g - 0.4f) >= _bestOff) continue;
                    _bestOff = Math.Abs(g - 0.4f);
                    _bestEv = Evs[k];
                }

                Expose(_bestEv);
                Next(1);
                return;
            }

            n -= sweep + 1;
            int i = n / 5;
            if (i >= Packs.All.Count)
            {
                Plugin.Note("painter test: done");
                _step = -1;
                return;
            }

            var p = Packs.All[i];
            Next(n % 5 == 0 || n % 5 == 2 ? 9 : 2);
            switch (n % 5)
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
                case 3: Say(p.Id + "_structure"); break;
                case 4: vm.OnSwitchUnitType(); break;
            }
        }

        // Painter = full: every model of every pack (and the first ones of the stock donors, to compare with), a picture and
        // the part of the screen it takes up: the box of its renderers through the painter's camera, 0-1 across and up.
        // Painter = full:tau@viorla+farsightenclave: the units of that pack only, in each of these schemes (ids of schemes.json) in turn.
        static int _fi, _phase, _k, _si, _turns;
        static string[] _schemes = Array.Empty<string>();
        static readonly KingArt.BattleLib.Config.Faction[] Stock =
        {
            KingArt.BattleLib.Config.Faction.SpaceMarine, KingArt.BattleLib.Config.Faction.Ork, KingArt.BattleLib.Config.Faction.AdeptusMechanicus
        };

        static string Box()
        {
            var cam = Camera.main;
            if (cam == null) return "no camera";
            if (Preview.Body != null)
                return !Preview.Measure(out var h, out var w, out var d, out var s) ? "not measured"
                    : System.FormattableString.Invariant($"across {s.x:0.00} {s.y:0.00} up {s.z:0.00} {s.w:0.00} size {w:0.0} {h:0.0} {d:0.0} m away {(cam.transform.position - Preview.Body.transform.position).magnitude:0.0}");
            var list = new System.Collections.Generic.List<Renderer>();
            {
                var m = Painter.Vm.ArmyPainterSceneManager?.Model;
                if (m == null) return "no model";
                foreach (var r in m.transform.GetComponentsInChildren<Renderer>(false))
                    if (r.enabled && !r.forceRenderingOff && (r.TryCast<SkinnedMeshRenderer>() != null || r.TryCast<MeshRenderer>() != null)) list.Add(r);
            }

            if (list.Count == 0) return "no renderer";
            var b = list[0].bounds;
            foreach (var r in list) b.Encapsulate(r.bounds);
            float x0 = 9f, x1 = -9f, y0 = 9f, y1 = -9f;
            for (int i = 0; i < 8; i++)
            {
                var c = cam.WorldToViewportPoint(new Vector3((i & 1) == 0 ? b.min.x : b.max.x, (i & 2) == 0 ? b.min.y : b.max.y, (i & 4) == 0 ? b.min.z : b.max.z));
                x0 = Math.Min(x0, c.x); x1 = Math.Max(x1, c.x); y0 = Math.Min(y0, c.y); y1 = Math.Max(y1, c.y);
            }

            return System.FormattableString.Invariant($"across {x0:0.00} {x1:0.00} up {y0:0.00} {y1:0.00} size {b.size.x:0.0} {b.size.y:0.0} {b.size.z:0.0} m away {(cam.transform.position - b.center).magnitude:0.0}");
        }

        static void Full()
        {
            var vm = Painter.Vm;
            // Painter = full:sob,tau - only those (one run of the test copy lasts 15 minutes at most)
            var names = (PackId.Length > 5 ? PackId.Substring(5) : "").Split('@');
            if (names.Length > 1) _schemes = names[1].Split('+');
            var only = names[0].Length > 0 ? "," + names[0] + "," : "";
            while (only.Length > 0 && _phase == 0 && _fi < Stock.Length + Packs.All.Count &&
                   (_fi < Stock.Length || !only.Contains("," + Packs.All[_fi - Stock.Length].Id + ","))) _fi++;
            if (_fi >= Stock.Length + Packs.All.Count)
            {
                Plugin.Note("painter test: done");
                _step = -1;
                File.WriteAllText(Path.Combine(BepInEx.Paths.BepInExRootPath, "autoplay", "cmd", "painter_done.txt"), "quit");
                return;
            }

            bool stock = _fi < Stock.Length;
            var f = stock ? Stock[_fi] : Packs.All[_fi - Stock.Length].Enum;
            var id = stock ? f.ToString() : Packs.All[_fi - Stock.Length].Id + (_phase is 1 or 2 && _si > 0 ? "_" + _schemes[_si - 1] : "");
            switch (_phase)
            {
                case 0:
                    var list = Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel._armyPainterFactions._baseList;
                    int at = -1;
                    for (int k = 0; k < list.Count; k++)
                        if (list[k] == f) at = k;
                    if (at < 0)
                    {
                        Plugin.Note($"painter test: {id} is NOT listed");
                        _fi++;
                        return;
                    }

                    vm.SelectedFaction = vm.AvailableFactions[at];
                    _k = 0;
                    _phase = !stock && _schemes.Length > 0 ? 5 : 1;
                    _si = _turns = 0;
                    Next(9);
                    break;
                case 5:   // on to the next scheme asked for
                    if (_si >= _schemes.Length)
                    {
                        _fi++;
                        _phase = 0;
                        Next(1);
                        break;
                    }

                    if ((vm.SelectedPreset?.SchemeData?.Identifier ?? "").EndsWith("-" + _schemes[_si], StringComparison.Ordinal))
                    {
                        Plugin.Note($"painter test: {id} in {_schemes[_si]}: {vm.SelectedPreset.SchemeData.Identifier}");
                        _si++;
                        _k = _turns = 0;
                        _phase = 1;
                        Next(3);
                    }
                    else if (++_turns > 40)
                    {
                        Plugin.Note($"painter test: {id} has no scheme {_schemes[_si]}");
                        _si++;
                        _turns = 0;
                    }
                    else
                    {
                        vm.NextScheme();
                        Next(1);
                    }

                    break;
                case 1:
                case 3:
                    int all = vm._currentConfigDataDictionary.Count;
                    if (_k == 0) Plugin.Note($"painter test: {id}: {all} {(_phase == 1 ? "units" : "structures")}");
                    Plugin.Note($"painter test: view {id} {(_phase == 1 ? "unit" : "structure")} {_k} \"{vm.SelectedModel}\" [{Preview.Now}] {Box()}");
                    Shot($"{id}_{(_phase == 1 ? "u" : "s")}{_k:00}");
                    _k++;
                    if (_k >= (stock ? Math.Min(8, all) : all)) _phase = _si > 0 ? 5 : _phase + 1;
                    Next(0.4f);
                    if (_phase == 1 || _phase == 3 || _phase == 5) _turn = true;
                    break;
                case 2:
                case 4:
                    vm.OnSwitchUnitType();
                    _k = 0;
                    if (_phase == 4)
                    {
                        _fi++;
                        _phase = 0;
                        Next(3);
                        break;
                    }

                    _phase = 3;
                    Next(9);
                    break;
            }
        }

        static bool _turn;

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
                bool full = PackId.StartsWith("full", StringComparison.Ordinal), all = full || PackId == "all";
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
                        // The game loads the painter's three scenes after the title screen. Opened 11-16 s after it none of them ever came
                        // and every picture was black, at 22-25 s one came, at 113 s all three did (runs painter6 to painter12).
                        if (StandIn ? (_prepared < 0f || now < _prepared + 20f) && now < 150f : now < 180f) return;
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
                        if (full)
                        {
                            if (_turn)
                            {
                                _turn = false;
                                Painter.Vm.NextUnit();
                                Next(1.8f);
                            }
                            else Full();
                        }
                        else if (all) Round(_step - 4);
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
