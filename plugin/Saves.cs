using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Resources;

namespace DoW4Factions
{
    /// <summary>
    /// Which slots of a loaded (or restarted) battle play a pack. In the lobby a pack is a faction value of its own; Lobby.SetupBattle
    /// turns that into the donor faction before the battle exists, and the game writes the setup into the save as it is then: donor faction,
    /// but the pack's own commander id, which only a pack's slot can have (Lobby.SetupBattle takes it off every other one). So the commander
    /// says which pack it was, in every save ever made with this plugin. The same setup object is used again by "restart" in the game's menu.
    /// </summary>
    internal static class Saves
    {
        /// <summary>[Test] SavedPacks: false = as before 2026-12-30, every slot of a loaded battle counts as a stock one.</summary>
        internal static bool On = true;

        /// <summary>The setup the last battle was made from. Held, so that its address cannot be given to another one. The lobby makes a new one per match.</summary>
        static BattleSetup _made;

        /// <summary>This setup has been through Lobby.SetupBattle before: a commander of a pack in it is no leftover of the lobby.</summary>
        internal static bool Settled(BattleSetup setup, bool savegame) => On && setup != null && (savegame || (_made != null && _made.Pointer == setup.Pointer));

        internal static void Made(BattleSetup setup) => _made = setup;

        internal static Pack PackOf(BattleSetup.Slot s, bool savegame)
        {
            var heroes = s.ChosenHeroIdentifiers;
            for (int i = 0; heroes != null && i < heroes.Count; i++)
            {
                var id = heroes[i];
                if (id == null) continue;
                // the second way: a commander that a newer version of the pack no longer has
                if (Packs.HeroOf(id, out var p) == null) p = id.StartsWith("unit_", StringComparison.Ordinal) ? Packs.OfKey(id) : null;
                if (p != null && p.Donor == s.ChosenFaction)
                {
                    Plugin.Note($"{(savegame ? "saved game" : "restart")}: slot {(int)s.BattleSlotId} plays {p.Name}, by its commander {id}");
                    return p;
                }

                if (savegame && p == null && !KingArt.Data.UnitData.TryGetData(id, out _))
                    Plugin.Note($"saved game: slot {(int)s.BattleSlotId} has the commander {id}, whom neither the game nor an installed pack knows: the pack it was saved with is missing");
            }

            return null;
        }

        // ------------------------------------------------------------------------------------------ the list of saved games

        internal static void Install(Harmony h)
        {
            if (!On) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(KingArt.UI.DataBindingItems.SaveGames.SaveGameViewModel), "InitBattleData"), postfix: new HarmonyMethod(typeof(Saves), nameof(Row)));
                foreach (var window in new[] { typeof(KingArt.UI.ViewModels.LoadSaveGameWindowViewModel), typeof(KingArt.UI.ViewModels.SaveGameWindowViewModel) })
                    h.Patch(AccessTools.PropertySetter(window, "SelectedSaveGame"), prefix: new HarmonyMethod(typeof(Saves), nameof(Chosen)));
                Plugin.Note("hooked the list of saved games");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook the list of saved games: " + e.Message);
            }
        }

        static Assets.Code.Serialization.BattleImportantMetaData BattleOf(KingArt.Serialization.SaveGameHeader header)
        {
            var l = header?._data;
            for (int i = 0; l != null && i < l.Count; i++)
                if (l[i]?.TryCast<Assets.Code.Serialization.BattleImportantMetaData>() is { } b) return b;
            return null;
        }

        /// <summary>The pack the player himself had in that save.</summary>
        static Pack LocalPack(KingArt.Serialization.SaveGameHeader header)
        {
            var b = BattleOf(header);
            var slots = b?.PlayableBattleSlots;
            for (int i = 0; slots != null && i < slots.Count; i++)
                if (slots[i].BattleSlotId == b.LocalPlayerBattleSlotId && Packs.HeroOf(slots[i].FirstChosenHeroIdentifier, out var p) != null && p.Donor == slots[i].ChosenFaction) return p;
            return null;
        }

        /// <summary>SaveGameViewModel.InitBattleData postfix, one row of the list: the faction's emblem.</summary>
        public static void Row(KingArt.UI.DataBindingItems.SaveGames.SaveGameViewModel __instance)
        {
            try
            {
                if (LocalPack(__instance._saveGameHeader) is { } p) __instance.CampaignIcon = p.IconKey;
            }
            catch (Exception e)
            {
                Say("emblem", e);
            }
        }

        /// <summary>
        /// SelectedSaveGame's setter, prefix: the commanders' pictures of the save that is about to be shown. The game takes them from the
        /// unit's data, and a pack's units exist only once the pack has been in a battle since the game was started.
        /// </summary>
        public static void Chosen(KingArt.UI.DataBindingItems.SaveGames.SaveGameViewModel __0)
        {
            try
            {
                if (__0 == null) return;
                Picture(__0.LocaPlayerSlot);
                var others = __0.OtherBattleSlots;
                for (int k = 0; others != null && k < others.Count; k++) Picture(others[k]);
                if (!SaveTest.Load) return;
                var said = new List<string> { $"{__0.LocaPlayerSlot?.SelectedHeroIdentifier} -> {__0.LocaPlayerSlot?.SelectedHeroIcon}" };
                for (int k = 0; others != null && k < others.Count; k++) said.Add($"{others[k].SelectedHeroIdentifier} -> {others[k].SelectedHeroIcon}");
                Plugin.Note($"load test: chosen '{__0.EditSaveGameName}', emblem {__0.CampaignIcon}, the game's name for it '{Assets.Code.Serialization.SaveTypes.AbstractSave.CreateDefaultDisplayName(__0._saveGameHeader)}': {string.Join(", ", said)}");
            }
            catch (Exception e)
            {
                Say("pictures", e);
            }
        }

        static void Picture(KingArt.UI.DataBindingItems.SaveGames.SaveGameBattleSlotViewModel slot)
        {
            var hero = slot == null ? null : Packs.HeroOf(slot.SelectedHeroIdentifier, out _);
            if (hero == null) return;
            Packs.HeroOf(slot.SelectedHeroIdentifier, out var p);
            if (Cards.LobbyKey(p, hero.Card) is not string key) return;
            slot._SelectedHeroIcon_k__BackingField = key;
            slot._HasHeroIcon_k__BackingField = true;
        }

        static int _errors;

        static void Say(string where, Exception e)
        {
            if (_errors++ < 5) Plugin.Note($"saved games, {where}: {e}");
        }
    }

    /// <summary>
    /// Test only. [Test] LoadSave: the game is started, and instead of a match from the lobby the save that lies in a pack's folder
    /// (save.bytes) is loaded from the main menu, with a picture of the list of saved games on the way: debug/saves.png. The PlayerOrders verbs
    /// "keep" and "slots" (PlayerOrders.cs).
    /// </summary>
    internal static class SaveTest
    {
        internal static bool Load;
        const string Name = "QuickSave0";
        static int _step, _shown, _again;
        static bool _taken;
        static float _next;

        static string Folder => Path.GetDirectoryName(KingArt.GameCore.Utils.PathUtil.GetSaveFilePath(Name));

        /// <summary>"keep": the newest quick save, beside the log.</summary>
        internal static void Keep(string name)
        {
            FileInfo last = null;
            foreach (var f in new DirectoryInfo(Folder).GetFiles("QuickSave*.bytes"))
                if (last == null || f.LastWriteTimeUtc > last.LastWriteTimeUtc) last = f;
            if (last == null) throw new Exception("no quick save in " + Folder);
            last.CopyTo(Path.Combine(Plugin.DebugDir, name + ".bytes"), true);
            Plugin.Note($"kept {last.Name} of {last.LastWriteTime:HH:mm:ss}, {last.Length} bytes, as {name}.bytes");
        }

        /// <summary>The save with this name out of a pack's folder becomes the only quick save.</summary>
        static void Put(string name)
        {
            foreach (var p in Packs.All)
            {
                var from = Path.Combine(p.Dir, name + ".bytes");
                if (!File.Exists(from)) continue;
                Directory.CreateDirectory(Folder);
                foreach (var old in Directory.GetFiles(Folder, "QuickSave*.bytes")) File.Delete(old);
                File.Copy(from, Path.Combine(Folder, Name + ".bytes"), true);
                Plugin.Note($"load test: {name}.bytes of {p.Id}, {new FileInfo(from).Length} bytes, is the quick save now; packs in use since the start of the game: [{string.Join(", ", Packs.All.FindAll(x => x.Prepared).ConvertAll(x => x.Id))}]");
                Manager.RefreshAllSaveGameMetaData();
                return;
            }

            throw new Exception($"no pack has a {name}.bytes");
        }

        /// <summary>All saves of the packs' folders as quick saves, for the picture of the list.</summary>
        static void PutAll()
        {
            Directory.CreateDirectory(Folder);
            foreach (var old in Directory.GetFiles(Folder, "QuickSave*.bytes")) File.Delete(old);
            int n = 0;
            foreach (var p in Packs.All)
                foreach (var from in Directory.GetFiles(p.Dir, "save*.bytes"))
                    File.Copy(from, Path.Combine(Folder, $"QuickSave{n++}.bytes"), true);
            Manager.RefreshAllSaveGameMetaData();
            Plugin.Note($"load test: {n} saves in the list");
        }

        static Assets.Code.Serialization.ISaveGameManager Manager => KingArt.GameCore.ServiceLocator.GetService<Assets.Code.Serialization.ISaveGameManager>();

        /// <summary>"load name": such a save out of a running battle.</summary>
        internal static void LoadKept(string name)
        {
            Put(name);
            Manager.LoadLatestQuickSave();
        }

        internal static void Tick()
        {
            if (!Load || _step > 7 || Lobby.CurrentGame != null) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (now < _next) return;
            _next = now + 2f;
            try
            {
                var ui = KingArt.GameCore.ServiceLocator.GetService<KingArt.Ui.Public.Services.IUiStateMachine>();
                var screen = ui?.CurrentStateId;
                if (string.IsNullOrEmpty(screen)) return;
                switch (_step)
                {
                    case 0:   // the title screen, as a player leaves it
                    {
                        if (screen != "IIS" && screen != "MainMenu") return;
                        PutAll();
                        _step = 1;
                        return;
                    }
                    case 1:
                    {
                        var title = UnityEngine.Object.FindObjectOfType<Assets.Code.UI.com.kingart.dow.ui.Views.IISView>(true)?.ViewModel;
                        if (screen == "IIS" && title != null)
                        {
                            if (title.PhotosensitivityWarningActive) title.PhotosensitivityInteract();
                            title.Interact();
                            return;
                        }

                        if (screen != "MainMenu") return;
                        _next = now + 12f;
                        _step = 2;
                        return;
                    }
                    case 2:   // what the button "load game" does, with the filter "skirmish": the sandboxes hold saves of campaigns that are not installed, and the game's list trips over those
                    {
                        var args = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>(1);
                        args[0] = new KingArt.UI.ViewModels.LoadSaveGameWindowViewModelPayload(KingArt.UI.ViewModels.LoadSaveGameCallSource.MainMenu, KingArt.UI.ViewModels.SaveGameSourceFilter.Skirmish).Cast<KingArt.Ui.Public.States.IStatePayload>();
                        ui.NavigateToState("LoadSaveGame", true, false, false, false, args);
                        _next = now + 8f;
                        _step = 3;
                        return;
                    }
                    case 3:
                    {
                        Plugin.Note("load test: screen " + screen);
                        if (screen != "LoadSaveGame" && _again++ < 5) { _step = 2; return; }   // the menu was still changing screens
                        var pop = KingArt.GameCore.ServiceLocator.GetService<KingArt.Ui.Public.Services.IPopUpManager>();
                        if (pop != null && pop.HasOpenPopUp()) { pop.Hide(true); return; }
                        _step = 4;
                        return;
                    }
                    case 4:   // every row once: chosen, then its picture
                    {
                        var list = UnityEngine.Object.FindObjectOfType<KingArt.UI.Views.LoadSaveGameWindowView>(true)?.ViewModel;
                        if (_shown > 0 && !_taken)
                        {
                            UnityEngine.ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"saves_{_shown}.png"));
                            _taken = true;
                            return;
                        }

                        _taken = false;
                        if (list?.SaveGames != null && _shown < list.SaveGames.Count)
                        {
                            list.SaveGames[_shown++].OnClick();
                            _next = now + 3f;
                            return;
                        }

                        _step = 5;
                        return;
                    }
                    case 5:
                        Put("save");
                        _step = 6;
                        return;
                    default:
                        _step = 9;
                        Plugin.Note("load test: loading");
                        Manager.LoadLatestQuickSave();
                        return;
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"load test FAILED at step {_step}: {e}");
                _step = 9;
            }
        }

        static string Counted(IEnumerable<int> entities)
        {
            var n = new SortedDictionary<string, int>(StringComparer.Ordinal);
            foreach (int e in entities)
            {
                var id = SimRead.Id(e);
                n[id] = n.TryGetValue(id, out int k) ? k + 1 : 1;
            }

            var r = new List<string>();
            foreach (var kv in n) r.Add($"{kv.Key} x{kv.Value}");
            return string.Join(", ", r);
        }

        /// <summary>"slots": what every slot has, to compare the battle before a save with the one after the load. Simulation thread.</summary>
        internal static List<string> Slots(int tick)
        {
            var r = new List<string>();
            for (int slot = 1; slot <= 6; slot++)
            {
                try
                {
                    string Have(ResourceType t) => Battle.ResourceSystem.GetResource((BattleSlotId)slot, t).ToString("0.0", CultureInfo.InvariantCulture);
                    r.Add($"slots at tick {tick}: {slot} {Packs.ForSlot(slot)?.Id ?? "stock"}: requisition {Have(ResourceType.Requisition)} power {Have(ResourceType.Power)} Waaagh {Have(ResourceType.Waaagh)} " +
                          $"command points {Have(ResourceType.CommandPoints)}; buildings the resource counts [{Resource.CountedFor(slot)}]; units [{Counted(SimRead.Units(slot))}]; buildings [{Counted(SimRead.Structures(slot))}]");
                }
                catch (Exception e)
                {
                    r.Add($"slots at tick {tick}: {slot}: {e.Message}");
                }
            }

            return r;
        }
    }
}
