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
    ///     tables. Players compare it by eye; nothing of ours is sent to the server.
    ///   - A popup says what can go wrong. It also warns when a pack was played earlier in this session: its data stays loaded
    ///     and changes the checksums (steps C and K), of a match between stock factions too.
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
        static readonly HashSet<int> Unknown = new HashSet<int>();
        static readonly List<PlayerSlotViewModel> Rows = new List<PlayerSlotViewModel>();

        // ------------------------------------------------------------------------------------------ where are we

        internal static Place Look()
        {
            Now = Read();
            return Now;
        }

        static Place Read()
        {
            bool online = false;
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

        internal static string Label(Pack p) => Now == Place.Private ? WithCode(p) : p.Name;

        internal static string WithCode(Pack p) => $"{p.Name} [{Code(p)}]";

        static string Code(Pack p)
        {
            lock (Codes)
            {
                if (Codes.TryGetValue(p.Id, out var c)) return c;
                try
                {
                    _base ??= Sha(File.ReadAllBytes(typeof(Online).Assembly.Location)) + Plugin.TestSettings();
                    c = Sha(Encoding.UTF8.GetBytes(_base + "|" + p.Id + "|" + p.Value + "|" + Determinism.FilesHash(p))).Substring(0, 4);
                }
                catch (Exception e)
                {
                    Plugin.Note($"online: no code for {p.Id}: {e.Message}");
                    c = "????";
                }

                return Codes[p.Id] = c;
            }
        }

        static string Sha(byte[] b)
        {
            using var sha = System.Security.Cryptography.SHA256.Create();
            return Convert.ToHexString(sha.ComputeHash(b));
        }

        // ------------------------------------------------------------------------------------------ the lobby (main thread)

        /// <summary>PlayerSlotViewModel.AssignGameSetupSlot prefix: a row of the lobby, to fill again when packs come or go.</summary>
        internal static void Row(PlayerSlotViewModel vm)
        {
            if (vm == null || Rows.Exists(r => r.Pointer == vm.Pointer)) return;
            Rows.Add(vm);
        }

        internal static void Tick()
        {
            if (Packs.All.Count == 0 || Lobby.CurrentGame != null) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (now < _next) return;
            _next = now + 0.25f;
            try
            {
                // not Now as it was: the faction list looks too, and often first
                var was = _seen;
                _seen = Look();
                if (_seen != was) Changed(was, now);
                if (Now == Place.Offline) return;
                if (Now == Place.Private) FindUnknown();
                if (_shownAt > 0f && Pretending) Photograph(now);
                else if (Popups.Count > 0 && now - _since > 1f) ShowNext(now);
            }
            catch (Exception e)
            {
                if (!_failed) Plugin.Note("online: " + e);
                _failed = true;
            }
        }

        static void Changed(Place was, float now)
        {
            Plugin.Note($"online: {was} -> {Now}");
            if (Now == Place.Offline)
            {
                Rows.Clear();
                Popups.Clear();
                Unknown.Clear();
                return;
            }

            if (was == Place.Offline)
            {
                _since = now;
                var loaded = Loaded();
                if (loaded.Length > 0)
                    Popups.Enqueue(("Restart the game first", $"Already played in this session: {loaded}.\n\nThat data stays loaded until the game is closed. An online match started now will most likely go out of sync, " +
                                                              "even if everyone plays a stock faction. Please restart the game before you play online."));
                if (!_told && Now != Place.Closed)
                {
                    _told = true;
                    Popups.Enqueue(("Faction packs online: experimental", Warning));
                }
            }

            if (Now != Place.Private) GiveBack();
            foreach (var r in Rows.ToArray())
            {
                var slot = r.AssignedSetupSlot;
                if (slot != null) r.AssignGameSetupSlot(slot);
            }

            if (Rows.Count > 0)
            {
                var names = new List<string>();
                var entries = Rows[0].FactionSetting?.AvailableEntries;
                for (int i = 0; entries != null && i < entries.Count; i++) names.Add(entries[i]?.Text);
                Plugin.Note($"online: {Rows.Count} rows filled again; the first offers [{string.Join(", ", names)}]");
            }
        }

        const string Warning =
            "Nobody has tested faction packs in an online match yet. A match can go out of sync and end at any time.\n\n" +
            "- Private lobbies only: the packs appear when the host sets the lobby to Private.\n" +
            "- Every player needs this plugin, and the same version of each pack being played.\n" +
            "- Compare the code behind each faction's name, like Eldar [4F2A]. It must be the same on every screen.\n" +
            "- Every player should restart the game first: a pack played earlier in the session breaks the match.\n" +
            "- This is an unofficial mod in an online game. Use it only with people who agreed to it, at your own risk.";

        static string Loaded()
        {
            var names = new List<string>();
            foreach (var p in Packs.All)
                if (p.Prepared) names.Add(p.Name);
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

        static void FindUnknown()
        {
            foreach (var slot in Slots())
            {
                int v = (int)slot.BattleSetup.ChosenFaction;
                if (v < Packs.FirstValue || ForFaction((Faction)v) != null || !Unknown.Add(v)) continue;
                Plugin.Note($"online: slot {(int)slot.BattleSetup.BattleSlotId} has faction number {v}, which is no pack here");
                Popups.Enqueue(("Faction not installed", "Another player picked a faction that you do not have, or that has another number on your side.\n\nDo not start this match: install the same pack first, or ask for another faction."));
            }
        }

        static IEnumerable<GameSetupSlot> Slots()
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
            Plugin.Note($"online: popup \"{title}\"");
        }

        // ------------------------------------------------------------------------------------------ the battle

        /// <summary>
        /// Game.SetupBattle, online: does this battle have packs? Decided by the slots alone. Every client sees the same slots; the
        /// lobby's visibility could be read a moment apart, and packs on for one client only is a certain desync.
        /// </summary>
        internal static bool Begin(BattleSetup setup)
        {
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

            if (!On) Plugin.Note("online battle with packs although [Multiplayer] Packs is off here: they are loaded, or this client alone would differ");
            foreach (var p in play.Values)
            {
                Plugin.Note($"online battle: {WithCode(p)}{(p.Prepared ? ", loaded before" : "")}");
                Hive.Prepare(p);   // the same packs in the same order on every client
            }

            foreach (var p in Packs.All)
                if (p.Prepared && !play.ContainsKey(p.Id)) Plugin.Note($"online battle: {p.Name} is loaded from earlier in this session and nobody plays it (expect a desync)");
            return true;
        }
    }
}
