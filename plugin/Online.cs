using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using Assets.Code;
using Assets.Code.GameSetup;
using Assets.Code.UI.com.kingart.dow.ui.Party;
using KingArt.BattleLib.Config;
using KingArt.GameCore;
using KingArt.KaosClient.Public;
using KingArt.OnlineServices.ClientApi.SignalR.Data;
using KingArt.Ui.Public.PopUpViewModels;
using KingArt.Ui.Public.Services;

namespace DoW4Factions
{
    /// <summary>
    /// Packs in online lobbies ([Multiplayer] Packs, on by default). docs/multiplayer.md says what is known and what is not.
    ///
    ///   - Only in a normal multiplayer lobby whose visibility is Private as the SERVER has it. New lobbies are public, so packs
    ///     show up when the host switches. Never in matchmaking, co-op, Last Stand or a public lobby.
    ///   - Only under the number pack.json asks for: a faction travels as a number, and it has to mean the same pack everywhere.
    ///   - Every pack's name carries a code (Eldar [4F2A]) made from this DLL, the [Test] settings in use and the pack's own
    ///     tables, for players to compare by eye. The plugins also compare by themselves: Gate.cs.
    ///   - A popup says what can go wrong. It also warns when a pack was played earlier in this session: its data stays loaded
    ///     and changes the checksums (steps C and K), of a match between stock factions too.
    ///   - A part of ours that fails during the battle ends the match: FaultWatch.cs.
    /// </summary>
    internal static class Online
    {
        internal enum Place
        {
            Offline,
            /// <summary>A private multiplayer lobby: packs are offered.</summary>
            Private,
            /// <summary>The same lobby, but public.</summary>
            Public,
            /// <summary>Any other online game, or the setting is off.</summary>
            Closed,
        }

        internal static bool On = true;
        /// <summary>[Test] PretendOnline: a skirmish lobby counts as an online one. private, or switch: public, after 6 s private, after 30 s
        /// public again. Popups are photographed (debug/online_popup_N.png) and closed.</summary>
        internal static string Pretend = "";
        internal static bool Pretending => Pretend.Length > 0;
        const float PretendPrivate = 6f, PretendPublic = 30f;

        /// <summary>As of the last look, for callers that may be on another thread or ask often.</summary>
        internal static Place Now = Place.Offline;
        internal static bool Blocked => Now == Place.Public || Now == Place.Closed;

        static float _next, _since, _pretendAt = -1f;
        static bool _told, _failed;
        static Place _seen = Place.Offline;
        static readonly Queue<(string title, string text)> Popups = new Queue<(string, string)>();
        /// <summary>Popups that are still to be shown when the lobby or the battle is gone.</summary>
        static readonly Queue<(string title, string text)> Later = new Queue<(string, string)>();
        static float _laterSince = -1f;
        static readonly List<PlayerSlotViewModel> Rows = new List<PlayerSlotViewModel>();

        /// <summary>Beside the DLL, for a test evening: "Check = block", "Record = true". It goes before the settings, and deleting it is the way back.</summary>
        internal const string TestFile = "online-test.txt";

        /// <summary>At load, and Check again whenever a lobby opens, so that it can be changed without a restart.</summary>
        internal static void ReadTestFile()
        {
            try
            {
                var f = Path.Combine(Plugin.Dir, TestFile);
                if (!File.Exists(f)) return;
                foreach (var line in File.ReadAllLines(f))
                {
                    var a = line.Split('=');
                    if (a.Length != 2 || line.TrimStart().StartsWith("#", StringComparison.Ordinal)) continue;
                    var v = a[1].Trim().ToLowerInvariant();
                    switch (a[0].Trim().ToLowerInvariant())
                    {
                        case "check":
                            if (Gate.Block != (v == "block")) Plugin.Note($"online: {TestFile}: Check = {v}");
                            Gate.Block = v == "block";
                            break;
                        case "record":
                            Record = v == "true";
                            break;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Note($"online: {TestFile} not read: {e.Message}");
            }
        }

        /// <summary>Write a recording of every online battle (Determinism, mode watch).</summary>
        internal static bool Record;

        // ------------------------------------------------------------------------------------------ where are we

        /// <summary>The last look failed although the game is online: Now is Closed then, which says nothing about the lobby.</summary>
        internal static bool Unreadable;

        internal static Place Look()
        {
            Now = Read();
            return Now;
        }

        static Place Read()
        {
            bool online = false;
            Unreadable = false;
            try
            {
                var setup = ServiceLocator.GetService<GameSetupService>()?.CurrentSetup;
                if (setup == null) return Place.Offline;
                if (Pretending)
                {
                    float t = UnityEngine.Time.realtimeSinceStartup;
                    if (_pretendAt < 0f) _pretendAt = t;
                    return !On ? Place.Closed : Pretend == "switch" && (t - _pretendAt < PretendPrivate || t - _pretendAt > PretendPublic) ? Place.Public : Place.Private;
                }

                if (!setup.IsMultiplayer) return Place.Offline;
                online = true;
                if (!On || setup.SetupType != GameSetupType.Multiplayer) return Place.Closed;
                // not GameSetupService.CurrentVisibility: that says Private when there is no connection
                var lobby = ServiceLocator.GetService<IKaosManager>()?.Lobby;
                if (lobby == null || !lobby.IsConnected || lobby.Settings == null) return Place.Public;
                if (lobby.Settings.Type != LobbyType.Multiplayer) return Place.Closed;
                return lobby.Settings.Visibility == LobbyVisibility.Private ? Place.Private : Place.Public;
            }
            catch (Exception e)
            {
                if (!_failed) Plugin.Note("online: the lobby could not be read: " + e);
                _failed = true;
                Unreadable = online;
                return online ? Place.Closed : Place.Offline;
            }
        }

        /// <summary>May this pack be offered in the lobby we are in?</summary>
        internal static bool Offers(Pack p) => Now == Place.Offline || Now == Place.Private && (int)p.Enum == p.Value;

        /// <summary>The pack a lobby number means in an online battle; null when it is a stock faction or not certain.</summary>
        internal static Pack ForFaction(Faction f)
        {
            var p = Packs.ForFaction(f);
            return p != null && p.Value == (int)f ? p : null;
        }

        // ------------------------------------------------------------------------------------------ the code behind the name

        static readonly Dictionary<string, string> Codes = new Dictionary<string, string>(StringComparer.Ordinal);
        static string _base;

        internal static string Label(Pack p) => Now == Place.Private ? WithCode(p) : p.Shown;

        internal static string WithCode(Pack p) => $"{p.Shown} [{Code(p)}]";

        static string Code(Pack p)
        {
            lock (Codes)
            {
                if (Codes.TryGetValue(p.Id, out var c)) return c;
                try
                {
                    _base ??= Sha(File.ReadAllBytes(typeof(Online).Assembly.Location)) + Plugin.TestSettings();
                    c = Sha(Encoding.UTF8.GetBytes(_base + "|" + p.Id + "|" + p.Value + "|" + RulesHash(p))).Substring(0, 4);
                }
                catch (Exception e)
                {
                    Plugin.Note($"online: no code for {p.Id}: {e.Message}");
                    c = "????";
                }

                return Codes[p.Id] = c;
            }
        }

        /// <summary>Tables that only say how a pack looks and sounds: other ones there do not change a match.</summary>
        static readonly string[] Outside = { "voices.json", "icons.json", "schemes.json", "effects.json" };

        internal static string RulesHash(Pack p) => Determinism.FilesHash(p, Outside);

        internal static string Sha(byte[] b)
        {
            using var sha = System.Security.Cryptography.SHA256.Create();
            return Convert.ToHexString(sha.ComputeHash(b));
        }

        // ------------------------------------------------------------------------------------------ the lobby (main thread)

        /// <summary>The lobby's rows once more, with the factions and names that count now.</summary>
        internal static void FillRows()
        {
            foreach (var r in Rows.ToArray())
            {
                var slot = r.AssignedSetupSlot;
                if (slot != null) r.AssignGameSetupSlot(slot);
            }
        }

        /// <summary>PlayerSlotViewModel.AssignGameSetupSlot prefix: a row of the lobby, to fill again when packs come or go.</summary>
        internal static void Row(PlayerSlotViewModel vm)
        {
            if (vm == null || Rows.Exists(r => r.Pointer == vm.Pointer)) return;
            Rows.Add(vm);
        }

        internal static void Tick()
        {
            if (Packs.All.Count == 0) return;
            if (Lobby.CurrentGame != null)
            {
                _laterSince = -1f;
                FaultWatch.Drain();
                if (Pretending) Gate.PretendReturn();
                return;
            }

            float now = UnityEngine.Time.realtimeSinceStartup;
            if (now < _next) return;
            _next = now + 0.25f;
            try
            {
                if (Pretending && Gate.PretendLobby(Settled(now))) return;
                // not Now as it was: the faction list looks too, and often first
                var was = _seen;
                _seen = Look();
                if (_seen != was) Changed(was, now);
                if (_shownAt > 0f && Pretending)
                {
                    Photograph(now);
                    if (_shownAt > 0f) return;
                }

                if (Later.Count > 0)
                {
                    if (!Settled(now) || !(ServiceLocator.GetService<IPopUpManager>() is { } open)) return;
                    if (open.HasOpenPopUp())
                    {
                        if (Pretending) open.Hide(true);
                        return;
                    }

                    Popups.Clear();
                    Popups.Enqueue(Later.Dequeue());
                    ShowNext(now);
                    return;
                }

                if (Now == Place.Offline) return;
                if (Now == Place.Private && Pretending && now - _since > 4f) PickWithoutRows();
                if (Now == Place.Private) Gate.Tick(now);
                if (_shownAt > 0f && Pretending) return;
                else if (Popups.Count > 0 && now - _since > 1f) ShowNext(now);
            }
            catch (Exception e)
            {
                if (!_failed) Plugin.Note("online: " + e);
                _failed = true;
            }
        }

        /// <summary>Game.SetupBattle: the rows of the lobby before it are gone. Rows made from here on are those of the next lobby.</summary>
        internal static void BattleBegins()
        {
            Rows.Clear();
            InBattle = false;
        }

        /// <summary>The battle now set up is an online one with packs.</summary>
        internal static bool InBattle;

        /// <summary>
        /// A battle has ended. "Return to lobby" opens a new lobby that is private from its first moment, so nothing would seem to have
        /// changed since the one before the battle: our line would not be sent again, and the others would read that we have no plugin.
        /// </summary>
        internal static void BattleOver()
        {
            if (Gate.PretendStart == "rematch-old") return;
            Gate.Reset();
            _seen = Place.Offline;
            Popups.Clear();
        }

        /// <summary>Test: without a network the lobby sometimes makes its rows only when the match starts, and LobbySlots picks through the rows.</summary>
        static void PickWithoutRows()
        {
            foreach (var slot in Slots())
            {
                int id = (int)slot.BattleSetup.BattleSlotId;
                if (Rows.Count > 0 || !Lobby.ForceInLobby.TryGetValue(id, out var want) || !(Packs.ById(want) is { } p) || slot.BattleSetup.ChosenFaction == p.Enum) continue;
                slot.SwitchFaction(p.Enum);
                Plugin.Note($"online: the lobby has no rows yet: slot {id} set to {p.Name}");
            }
        }

        /// <summary>Back in the menu for two seconds, nothing loads.</summary>
        static bool Settled(float now)
        {
            if (ServiceLocator.GetService<KingArt.Application.ILoadingManager>()?.IsLoading != false) _laterSince = -1f;
            else if (_laterSince < 0f) _laterSince = now;
            return _laterSince >= 0f && now - _laterSince > 2f;
        }

        /// <summary>A popup. <paramref name="after"/>: when the lobby or the battle has been left, else in the lobby.</summary>
        internal static void Tell(string title, string text, bool after = false)
        {
            if (after)
            {
                _laterSince = -1f;
                Later.Enqueue((title, text));
            }
            else Popups.Enqueue((title, text));
        }

        static void Changed(Place was, float now)
        {
            Plugin.Note($"online: {was} -> {Now}");
            if (Now == Place.Public && was == Place.Private) Gate.TakeBack();
            else if (Now != Place.Private) Gate.Reset();
            if (was == Place.Offline) ReadTestFile();
            if (Now == Place.Offline)
            {
                Rows.Clear();
                Popups.Clear();
                return;
            }

            if (was == Place.Offline)
            {
                _since = now;
                var loaded = Loaded(true);
                if (loaded.Length > 0)
                    Popups.Enqueue((Say.T("Restart the game first"), Say.T("Already played in this session: {0}.\n\nThat data stays loaded until the game is closed. If another player has not played the same factions since he started his game, an online match will go out of sync, " +
                                                              "even if everyone plays a stock faction. When in doubt, everybody restarts the game first.", loaded)));
                if (!_told && Now != Place.Closed)
                {
                    _told = true;
                    Popups.Enqueue((Say.T("Faction packs online: experimental"), Warning));
                }
            }

            if (Now != Place.Private) GiveBack();
            FillRows();
            if (Rows.Count > 0)
            {
                var names = new List<string>();
                var entries = Rows[0].FactionSetting?.AvailableEntries;
                for (int i = 0; entries != null && i < entries.Count; i++) names.Add(entries[i]?.Text);
                Plugin.Note($"online: {Rows.Count} rows filled again; the first offers [{string.Join(", ", names)}]");
            }
        }

        static string Warning => Say.T(
            "Nobody has tested faction packs in an online match yet. A match can go out of sync and end at any time.\n\n" +
            "- Private lobbies only: the packs appear when the host sets the lobby to Private.\n" +
            "- Every player needs this plugin, and the same version of each pack being played.\n" +
            "- The players' plugins compare their versions through the lobby and tell you what differs. The code behind each faction's name, like Eldar [4F2A], is there to compare by eye.\n" +
            "- Every player should restart the game first: a pack played earlier in the session breaks the match.\n" +
            "- This is an unofficial mod in an online game. Use it only with people who agreed to it, at your own risk.");

        static string Loaded(bool shown = false)
        {
            var names = new List<string>();
            foreach (var p in Packs.All)
                if (p.Prepared) names.Add(shown ? p.Shown : p.Name);
            return string.Join(", ", names);
        }

        /// <summary>The lobby is not private any more: our own slot, and as host the computer players, go back to the base faction.</summary>
        static void GiveBack()
        {
            foreach (var slot in Slots())
            {
                var pack = Packs.ForFaction(slot.BattleSetup.ChosenFaction);
                if (pack == null || !slot.MayChangeProperties) continue;
                slot.SwitchFaction(pack.Donor);
                Plugin.Note($"online: slot {(int)slot.BattleSetup.BattleSlotId} back from {pack.Name} to {pack.Donor}: the lobby is not private");
            }
        }

        internal static IEnumerable<GameSetupSlot> Slots()
        {
            var all = ServiceLocator.GetService<GameSetupService>()?.CurrentSetup?.SetupSlots;
            for (int i = 0; all != null && i < all.Count; i++)
                if (all[i]?.BattleSetup != null) yield return all[i];
        }

        static float _shownAt = -1f;
        static int _photo;
        static bool _taken;

        /// <summary>Test: a popup is waiting or open, so other test pictures have to wait.</summary>
        internal static bool PopupBusy => Pretending && (_shownAt > 0f || Popups.Count > 0);

        static void Photograph(float now)
        {
            if (!_taken && now - _shownAt > 1.25f)
            {
                _taken = true;
                UnityEngine.ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"online_popup_{++_photo}.png"));
            }
            else if (_taken && now - _shownAt > 2f)
            {
                _shownAt = -1f;
                _taken = false;
                ServiceLocator.GetService<IPopUpManager>()?.Hide(true);
            }
        }

        static void ShowNext(float now)
        {
            var ui = ServiceLocator.GetService<IPopUpManager>();
            if (ui == null) return;
            if (ui.HasOpenPopUp())
            {
                if (Pretending) ui.Hide(true);   // the sandbox always has the game's telemetry question open
                return;
            }

            var (title, text) = Popups.Dequeue();
            var payload = new PopUpPayload(title, text, null);
            ui.Show<BasePopUpViewModel>(new KingArt.Ui.Public.States.IStatePayload(payload.Pointer), false, null);
            _shownAt = now;
            Plugin.Note($"online: popup \"{Say.English(title)}\"");
        }

        // ------------------------------------------------------------------------------------------ the battle

        /// <summary>
        /// Game.SetupBattle, online: does this battle have packs? Decided by the slots alone. Every client sees the same slots; the
        /// lobby's visibility could be read a moment apart, and packs on for one client only is a certain desync.
        /// </summary>
        internal static bool Begin(BattleSetup setup)
        {
            InBattle = false;
            var play = new SortedDictionary<string, Pack>(StringComparer.Ordinal);
            var slots = setup?.Slots;
            for (int i = 0; slots != null && i < slots.Count; i++)
            {
                if (slots[i] == null) continue;
                int v = (int)slots[i].ChosenFaction;
                var p = ForFaction((Faction)v);
                if (p != null) play[p.Id] = p;
                else if (v >= Packs.FirstValue) Plugin.Note($"online battle: slot {(int)slots[i].BattleSlotId} has faction number {v}, which is no pack here: THIS WILL GO WRONG");
            }

            var loaded = Loaded();
            if (play.Count == 0)
            {
                Plugin.Note("online battle without packs" + (loaded.Length > 0 ? $"; loaded earlier in this session: {loaded} (expect a desync)" : ""));
                return false;
            }

            Fingerprint.BattleBegins(Gate.Data);
            FaultWatch.Arm();
            if (!On) Plugin.Note("online battle with packs although [Multiplayer] Packs is off here: they are loaded, or this client alone would differ");
            foreach (var p in play.Values)
            {
                Plugin.Note($"online battle: {WithCode(p)}{(p.Prepared ? ", loaded before" : "")}");
                Hive.Prepare(p);   // the same packs in the same order on every client
            }

            foreach (var p in Packs.All)
                if (p.Prepared && !play.ContainsKey(p.Id)) Plugin.Note($"online battle: {p.Name} is loaded from earlier in this session and nobody plays it (expect a desync)");
            return InBattle = true;
        }
    }
}
