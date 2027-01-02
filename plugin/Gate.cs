using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using Assets.Code;
using Assets.Code.GameSetup;
using Code.GameSetup;
using HarmonyLib;
using KingArt.GameCore;
using KingArt.KaosClient.Public;
using KingArt.KaosClient.Public.Clients;
using KingArt.OnlineServices.ClientApi.SignalR;
using KingArt.OnlineServices.ClientApi.SignalR.Data;
using KingArt.Ui.Public.Services;

namespace DoW4Factions
{
    /// <summary>
    /// The lobby gate (docs/multiplayer.md): in a private lobby where somebody picked a pack, every player's plugin sends one line
    /// (GateRules) as a user property of the lobby and compares what the others sent. With [Multiplayer] Check = block a match with
    /// differences cannot be started: the host's start button is off and says why; a player whose host starts all the same (he has no
    /// plugin) leaves the lobby before anything is loaded. With warn a popup says it and the match can be started.
    ///
    /// If the server refuses the line, nothing is blocked: then only the codes behind the names are left, compared by eye.
    /// If the check itself fails on this PC, that counts as a difference.
    /// All of it runs on the main thread.
    /// </summary>
    internal static class Gate
    {
        internal static bool Block;
        /// <summary>[Test] PretendPlayers, for a lobby that only pretends to be online: name=step>step>..., several with |. What each step sends is made
        /// from this PC's line: same, none, plugin, settings, data, missing:id, pack:id, left:id;
        /// fail = he says the same, but the check on this PC fails.</summary>
        internal static string PretendPlayers = "";
        /// <summary>[Test] PretendStart: guest = the host starts the match (through the game's own message) when the steps are through;
        /// rematch = back to the lobby during the battle, then the start is asked for again (rematch-old: as it was before BattleOver).</summary>
        internal static string PretendStart = "";

        const float Answer = 10f;        // seconds a player has to answer
        const float Settle = 1.5f;       // seconds a difference has to last before a popup says it
        const float StepTime = 6f;       // PretendPlayers: seconds a step lasts

        static GateRules.State _state = GateRules.State.Idle;
        static readonly List<string> _problems = new List<string>();
        static string _shown, _candidate, _logged;
        static bool _off;
        static float _candidateSince;

        static string _sent;
        static float _sentAt;
        static int _tries;
        static bool _refused, _echo, _heard;
        static Il2CppSystem.Threading.Tasks.Task _sending;

        sealed class Seen
        {
            public float Since;
            public string For;
            public int Number;
        }

        static readonly Dictionary<string, Seen> People = new Dictionary<string, Seen>(StringComparer.Ordinal);

        // ------------------------------------------------------------------------------------------ install

        internal static void Install(Harmony h)
        {
            Hook(typeof(GameSetupService), "IsReadyToStartGame", null, nameof(Ready));
            Hook(typeof(GameSetupService), "RequestGameStart", nameof(HostStarts), null);
            Hook(typeof(MultiplayerGameStartListener), "OnGameStartRequested", nameof(MatchStarts), null);

            void Hook(Type t, string method, string pre, string post)
            {
                try
                {
                    h.Patch(AccessTools.Method(t, method), pre == null ? null : new HarmonyMethod(typeof(Gate), pre), post == null ? null : new HarmonyMethod(typeof(Gate), post));
                    Plugin.Note($"hooked {t.Name}.{method} (gate)");
                }
                catch (Exception e)
                {
                    Plugin.Note($"could not hook {t.Name}.{method} (gate): {e.Message}");
                }
            }
        }

        /// <summary>Another lobby, or none, or the battle is over.</summary>
        internal static void Reset()
        {
            _state = GateRules.State.Idle;
            _problems.Clear();
            _shown = _candidate = _logged = _sent = null;
            _tries = 0;
            _refused = _echo = _heard = false;
            _sending = null;
            People.Clear();
            _pretendSince = -1f;
            PretendSaid.Clear();
            Data = null;
        }

        // ------------------------------------------------------------------------------------------ this PC's line

        static string _build, _settings;
        /// <summary>The code of the game's own data, read anew for every lobby: another mod may load its numbers late, or again.</summary>
        internal static string Data;
        static readonly Dictionary<string, string> Codes = new Dictionary<string, string>(StringComparer.Ordinal);

        static GateRules.Line Mine(ICollection<int> numbers)
        {
            _build ??= Online.Sha(File.ReadAllBytes(typeof(Gate).Assembly.Location)).Substring(0, 8);
            if (_settings == null)
            {
                var s = Plugin.TestSettings() + "|" + string.Join(";", Plugin.NotHooked);
                // the settings that only pretend a lobby are no difference between two players
                _settings = s == "|" ? "-" : Online.Sha(Encoding.UTF8.GetBytes(s)).Substring(0, 8);
            }

            if (Data == null)
            {
                Own.TestDrift();
                Data = Fingerprint.Stock(Path.Combine(Plugin.DebugDir, "data_lobby.tsv"));
            }

            var l = new GateRules.Line { Version = Plugin.Version, Build = _build, Settings = _settings, Data = Data };
            foreach (int n in numbers)
            {
                var p = Online.ForFaction((KingArt.BattleLib.Config.Faction)n);
                l.Play.Add(p == null ? new GateRules.Entry { Number = n } : Of(p));
            }

            foreach (var p in Packs.All)
                if (p.Prepared && !numbers.Contains(p.Value)) l.Left.Add(Of(p));
            return l;
        }

        static GateRules.Entry Of(Pack p)
        {
            if (!Codes.TryGetValue(p.Id, out var c)) Codes[p.Id] = c = Online.Sha(Encoding.UTF8.GetBytes(p.Id + "|" + p.Value + "|" + Online.RulesHash(p))).Substring(0, 8);
            return new GateRules.Entry { Number = p.Value, Id = p.Id, Code = c };
        }

        // ------------------------------------------------------------------------------------------ four times a second

        static LobbyClient Lobby_ => ServiceLocator.GetService<IKaosManager>()?.Lobby;

        /// <summary>From Online.Tick, in a private lobby.</summary>
        internal static void Tick(float now)
        {
            try
            {
                var numbers = Picked();
                if (numbers.Count == 0)
                {
                    _state = GateRules.State.Idle;
                    return;
                }

                var mine = Mine(numbers);
                Send(mine.ToString(), now);
                if (Online.Pretending) Pretend(mine, now);
                Look(mine, now, false);
            }
            catch (Exception e)
            {
                Unchecked(e);
            }

            Tell(now);
        }

        /// <summary>
        /// The check itself failed. That counts as a difference (true = the start is blocked), unless nobody picked a pack for certain.
        /// </summary>
        static bool Unchecked(Exception e)
        {
            var log = "the check failed: " + e;
            if (log != _logged) Plugin.Note("gate: " + (_logged = log));
            try
            {
                if (Picked().Count == 0)
                {
                    _state = GateRules.State.Idle;
                    return false;
                }
            }
            catch
            {
                // not even the picks can be read: then a pack may be among them
            }

            _state = GateRules.State.Differs;
            _problems.Clear();
            _problems.Add(Say.T("This PC could not compare the players' versions ({0}). Restart the game and try again.", e.GetType().Name));
            return Block && !_refused;
        }

        /// <summary>The lobby is public now: what we said there is taken back.</summary>
        internal static void TakeBack()
        {
            if (_sent != null && !Online.Pretending && !_refused)
            {
                try
                {
                    if (Lobby_ is { IsConnected: true } lobby) lobby.SetUserProperty(GateRules.Key, "-");
                    Plugin.Note("gate: the lobby is not private any more: our line is taken back");
                }
                catch (Exception e)
                {
                    Plugin.Note("gate: our line could not be taken back: " + e.Message);
                }
            }

            Reset();
        }

        static SortedSet<int> Picked()
        {
            var r = new SortedSet<int>();
            foreach (var s in Online.Slots())
                if ((int)s.BattleSetup.ChosenFaction >= Packs.FirstValue) r.Add((int)s.BattleSetup.ChosenFaction);
            return r;
        }

        static void Look(GateRules.Line mine, float now, bool last)
        {
            if (_pretendFail) throw new InvalidOperationException("on purpose ([Test] PretendPlayers, fail)");
            var peers = new List<GateRules.Peer>();
            var names = new Dictionary<string, string>(StringComparer.Ordinal);
            var picks = string.Join(",", mine.Play.ConvertAll(e => e.Number));
            var users = Lobby_?._users;
            if (users != null)
                foreach (var kv in users)
                {
                    var u = kv.Value;
                    if (u == null || u.IsAi) continue;
                    var text = Text(u);
                    if (u.IsLocalUser)
                    {
                        if (!_echo && text != null && text == _sent)
                        {
                            _echo = true;
                            Plugin.Note($"gate: the server sent our own line back after {now - _sentAt:0.0} s");
                        }

                        continue;
                    }

                    if (!People.TryGetValue(kv.Key, out var seen)) People[kv.Key] = seen = new Seen { Number = People.Count + 1 };
                    if (seen.For != picks)
                    {
                        seen.For = picks;
                        seen.Since = now;
                    }

                    if (!_heard && GateRules.Read(text) != null)
                    {
                        _heard = true;
                        Plugin.Note($"gate: the first line of another player arrived: {text}");
                    }

                    names[kv.Key] = Name(u, kv.Key);
                    peers.Add(new GateRules.Peer { Name = names[kv.Key], Text = text, Late = last || now - seen.Since > Answer });
                }

            string Owner(int number)
            {
                foreach (var s in Online.Slots())
                {
                    if ((int)s.BattleSetup.ChosenFaction != number) continue;
                    var a = s.AssignedUsers;
                    for (int i = 0; a != null && i < a.Count; i++)
                        if (a[i]?.UserId is { } id && names.TryGetValue(id, out var n)) return n;
                }

                return null;
            }

            _state = GateRules.Compare(mine, peers, (n, id) => Online.ForFaction((KingArt.BattleLib.Config.Faction)n) is { } p && p.Id == id ? p.Shown : null, Owner, _echo || _heard, _problems);
            // the log goes to somebody else after a test evening: no names in it
            var log = $"{_state}{(_refused ? " (the server refuses our line: nothing is blocked)" : "")}: {peers.Count} other players; {string.Join(" / ", _problems.ConvertAll(Say.English))}";
            foreach (var kv in names) log = log.Replace(kv.Value, "player " + (People[kv.Key].Number + 1));
            if (log == _logged) return;
            _logged = log;
            Plugin.Note("gate: " + log);
        }

        static string Text(LobbyUserModel u)
        {
            var p = u.Properties;
            return p != null && p.ContainsKey(GateRules.Key) ? p[GateRules.Key] : null;
        }

        static string Name(LobbyUserModel u, string id)
        {
            if (PretendNames.TryGetValue(id, out var made)) return made;
            string n = null;
            try
            {
                n = u.Profile?.DisplayName;
            }
            catch
            {
                // a profile that is still loading
            }

            // popups read <...> as formatting
            n = n?.Replace("<", "").Replace(">", "").Trim();
            return string.IsNullOrEmpty(n) ? Say.Word("Another player") : n.Length > 40 ? n.Substring(0, 40) : n;
        }

        // ------------------------------------------------------------------------------------------ sending

        static void Send(string text, float now)
        {
            if (_sending != null)
            {
                if (!_sending.IsCompleted)
                {
                    if (now - _sentAt < 20f) return;
                    Refused("no answer within 20 s", now);
                }
                else
                {
                    string answer;
                    try
                    {
                        answer = _sending.IsFaulted || _sending.IsCanceled ? "failed: " + _sending.Exception?.InnerException?.GetType() : LobbyProbe.Answer(_sending);
                    }
                    catch (Exception e)
                    {
                        // the answer is there but could not be read: what comes back will tell
                        answer = "Success";
                        Plugin.Note("gate: the server's answer could not be read: " + e.Message);
                    }

                    if (answer == "Success")
                    {
                        _tries = 0;
                        _refused = false;
                        Plugin.Note($"gate: the server took our line ({now - _sentAt:0.0} s)");
                    }
                    else Refused(answer, now);
                }

                _sending = null;
                return;
            }

            if (text == _sent || _tries > 0 && now - _sentAt < 3f) return;
            if (Online.Pretending)
            {
                _sent = text;
                _sentAt = now;
                Plugin.Note($"gate: would send {GateRules.Key} = {text}");
                return;
            }

            if (!(Lobby_ is { IsConnected: true } lobby)) return;
            _sent = text;
            _sentAt = now;
            _echo = false;
            Plugin.Note($"gate: sends {GateRules.Key} = {text}");
            _sending = lobby.SetUserProperty(GateRules.Key, text);
        }

        static void Refused(string answer, float now)
        {
            Plugin.Note($"gate: the server did not take our line: {answer} (try {_tries + 1})");
            if (++_tries < 3)
            {
                _sent = null;   // again in 3 s
                return;
            }

            if (_refused) return;
            _refused = true;
            Online.Tell(Say.T("Compare the codes yourselves"), Say.T("The game's server does not pass on what the DoW4 Factions plugin needs to compare the players' versions.\n\n" +
                                                       "Compare the code behind each faction's name, like Eldar [4F2A], before you start: it must be the same on every screen. " +
                                                       "The code of the game's unit data, which other mods change, has to be the same too; here it is {0}. The match is not blocked.", Data));
        }

        // ------------------------------------------------------------------------------------------ telling

        static bool Closed => Block && !_refused && Online.Now == Online.Place.Private && (_state == GateRules.State.Differs || _state == GateRules.State.Waiting);

        static void Tell(float now)
        {
            if (_state != GateRules.State.Differs || _refused)
            {
                _candidate = null;
                if (_state == GateRules.State.Same) _shown = null;   // the same difference may come back
                return;
            }

            var text = string.Join("\n", _problems);
            if (text != _candidate)
            {
                _candidate = text;
                _candidateSince = now;
            }

            if (text == _shown || now - _candidateSince < Settle) return;
            _shown = text;
            Online.Tell(Say.T("Not the same for every player"), text + "\n\n" + (Block
                ? Say.T("The match cannot start like this: it would go out of sync. Everybody needs the same version of the plugin and of each faction that is played.")
                : Say.T("Do not start the match like this: it would go out of sync. Everybody needs the same version of the plugin and of each faction that is played.")));
        }

        /// <summary>GameSetupService.IsReadyToStartGame postfix: the lobby's start button, on the host's PC. The text shows beside it.</summary>
        public static void Ready(ref bool __result, ref string __0)
        {
            if (!__result) return;   // the game has a reason of its own
            bool off = Closed;
            if (off != _off) Plugin.Note((_off = off) ? "gate: start button off" : "gate: start button on again");
            if (!off) return;
            __result = false;
            __0 = _problems.Count > 0 ? _problems[0] : Say.T("Waiting for the other players' plugins.");
        }

        /// <summary>GameSetupService.RequestGameStart prefix: whatever way the host's start came.</summary>
        public static bool HostStarts()
        {
            try
            {
                if (Online.Now == Online.Place.Offline || !InPrivate()) return true;
                var numbers = Picked();
                if (numbers.Count == 0) return true;
                Look(Mine(numbers), UnityEngine.Time.realtimeSinceStartup, false);
                if (!Closed)
                {
                    Plugin.Note($"gate: the host starts the match, {_state}{(Block ? "" : ", differences only warn")}");
                    return true;
                }

                Plugin.Note("gate: START BLOCKED");
                if (_state == GateRules.State.Waiting) Online.Tell(Say.T("One moment"), string.Join("\n", _problems));
                else _shown = null;   // say it again
                return false;
            }
            catch (Exception e)
            {
                if (!Unchecked(e)) return true;
                Plugin.Note("gate: START BLOCKED, it could not be checked");
                _shown = null;
                return false;
            }
        }

        static bool InPrivate()
        {
            var place = Online.Look();
            if (Online.Unreadable) throw new InvalidOperationException("the lobby could not be read");
            return place == Online.Place.Private;
        }

        /// <summary>MultiplayerGameStartListener.OnGameStartRequested prefix, on every PC: the server says go. Nothing is loaded yet.</summary>
        public static bool MatchStarts()
        {
            try
            {
                if (!InPrivate()) return true;
                var numbers = Picked();
                if (numbers.Count == 0) return true;
                Look(Mine(numbers), UnityEngine.Time.realtimeSinceStartup, true);
                Plugin.Note($"gate: the match starts, {_state}");
                if (!Closed) return true;
            }
            catch (Exception e)
            {
                if (!Unchecked(e)) return true;
            }

            var why = string.Join("\n", _problems);
            Plugin.Note("gate: LEAVES THE LOBBY, nothing was loaded");
            Online.Tell(Say.T("You left the lobby"), Say.T("The match was started, but it would have gone out of sync:\n\n{0}", why), true);
            try
            {
                Leave();
            }
            catch (Exception e)
            {
                Plugin.Note("gate: the lobby could not be left, the match is not loaded all the same: " + e);
            }

            return false;
        }

        /// <summary>As the game does it when the host has gone (GameSetupService.OnUserLeftLobby): drop the lobby, back to the main menu.</summary>
        static void Leave()
        {
            Reset();
            ServiceLocator.GetService<GameSetupService>().DiscardCurrentGameSetup(true, false);
            ServiceLocator.GetService<IUiStateMachine>().NavigateToState("MainMenu", true, false, false, false,
                new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>(0));
        }

        // ------------------------------------------------------------------------------------------ players that do not exist (test)

        static readonly Dictionary<string, string> PretendNames = new Dictionary<string, string>(StringComparer.Ordinal);
        static readonly Dictionary<string, string> PretendSaid = new Dictionary<string, string>(StringComparer.Ordinal);
        static float _pretendSince = -1f, _rematchAt;
        static bool _pretendStarted, _pretendFail;
        static int _rematch;   // 0 first battle, 1 back in the lobby, 2 started again

        /// <summary>
        /// Made-up players are put where the server's messages put real ones: a LobbyUserModel among the lobby client's users, and what
        /// they say goes in through LobbyClient.OnUserPropertyChanged, so the game's own readers see our key too.
        /// </summary>
        static void Pretend(GateRules.Line mine, float now)
        {
            if (PretendPlayers.Length == 0 || !(Lobby_ is { } lobby)) return;
            if (_pretendSince < 0f) _pretendSince = now;
            int step = (int)((now - _pretendSince) / StepTime), longest = 0, n = 0;
            _pretendFail = false;
            foreach (var one in PretendPlayers.Split('|'))
            {
                var a = one.Split('=');
                if (a.Length != 2) continue;
                var id = "pretended-" + ++n;
                if (!lobby._users.ContainsKey(id))
                {
                    PretendNames[id] = a[0].Trim();
                    var source = new PublicLobbyUser { UserId = id, SlotOrderId = n, Properties = new Il2CppSystem.Collections.Generic.Dictionary<string, string>() };
                    lobby._users[id] = new LobbyUserModel(source);
                    Plugin.Note($"gate: pretended player {n} is in the lobby");
                }

                var steps = a[1].Split('>');
                longest = Math.Max(longest, steps.Length);
                if (steps[Math.Min(step, steps.Length - 1)].Trim() == "fail") _pretendFail = true;
                var text = Made(mine, steps[Math.Min(step, steps.Length - 1)].Trim());
                if (PretendSaid.TryGetValue(id, out var said) && said == text) continue;
                PretendSaid[id] = text;
                Plugin.Note($"gate: pretended player {n} step {Math.Min(step, steps.Length - 1) + 1} ({steps[Math.Min(step, steps.Length - 1)]}): {text ?? "(nothing)"}");
                if (text == null) lobby._users[id].Properties.Remove(GateRules.Key);
                else lobby.OnUserPropertyChanged(id, GateRules.Key, text);
            }

            if (_rematch == 1)
            {
                if (_rematchAt < 0f) _rematchAt = now;
                if (now - _rematchAt < 15f) return;
                _rematch = 2;
                Plugin.Note("gate: test: the start of the rematch is asked for");
                ServiceLocator.GetService<GameSetupService>().RequestGameStart(KingArt.BattleLib.Config.GameDifficulty.Normal);
                return;
            }

            if (PretendStart != "guest" || _pretendStarted || step < longest) return;
            _pretendStarted = true;
            Plugin.Note("gate: pretended host starts the match");
            lobby.OnGameStartRequested(new GameStartParameters());
        }

        /// <summary>
        /// PretendStart rematch, in the battle: back to the lobby the way the result screen's button goes. The made-up players leave with the old
        /// lobby; in the next one they say something only when their plugin forgets, as ours does, what it said before.
        /// </summary>
        /// <remarks>Offline the game does not make the next lobby by itself (PretendLobby does); online RestoreLastSetupTask does it while loading.</remarks>
        internal static void PretendReturn()
        {
            if (_rematch != 0 || !PretendStart.StartsWith("rematch", StringComparison.Ordinal) || !(KingArt.BattleLib.Battle.Instance is { } b) || b.CurrentTick < 640) return;
            _rematch = 1;
            _rematchAt = -1f;
            Plugin.Note($"gate: test: back to the lobby at tick {b.CurrentTick}");
            foreach (var id in PretendNames.Keys) Lobby_?._users.Remove(id);
            ServiceLocator.GetService<KingArt.Application.ILoadingManager>().BackToLobby();
        }

        /// <summary>For PretendReturn: the scenario of the last battle.</summary>
        internal static string PretendScenario;
        static bool _lobbyAsked;

        /// <summary>
        /// PretendStart rematch, after the battle: opens the same map again and picks the same packs. True until that lobby is there: online
        /// nobody sees the time between the two lobbies either, because the game is still loading then.
        /// </summary>
        internal static bool PretendLobby(bool settled)
        {
            if (_rematch != 1 || _rematchAt >= 0f) return false;
            if (ServiceLocator.GetService<GameSetupService>()?.CurrentSetup != null)
            {
                foreach (var slot in Online.Slots())
                    if (Lobby.ForceInLobby.TryGetValue((int)slot.BattleSetup.BattleSlotId, out var want) && Packs.ById(want) is { } p && slot.BattleSetup.ChosenFaction != p.Enum) slot.SwitchFaction(p.Enum);
                return false;
            }

            if (!settled || _lobbyAsked) return true;
            _lobbyAsked = true;
            Plugin.Note("gate: test: the next lobby is opened");
            var payload = new KingArt.UI.ViewModels.ScenarioSetupViewModelPayload(KingArt.BattleLib.Util.BattleSerializationUtil.LoadScenarioConfig(PretendScenario, true, true),
                KingArt.BattleLib.Util.BattleSerializationUtil.LoadBattlefieldConfig(PretendScenario, true, true));
            var args = new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>(1);
            args[0] = new KingArt.Ui.Public.States.IStatePayload(payload.Pointer);
            ServiceLocator.GetService<IUiStateMachine>().NavigateToState("ScenarioSetup", true, false, false, false, args);
            return true;
        }

        static string Made(GateRules.Line mine, string step)
        {
            var l = GateRules.Read(mine.ToString());
            var a = step.Split(':');
            var e = a.Length > 1 ? l.Play.Find(x => x.Id == a[1]) : null;
            switch (a[0])
            {
                case "none": return null;
                case "plugin": l.Version = "0.4.6"; l.Build = "00000000"; break;
                case "settings": l.Settings = "00000000"; break;
                case "data": l.Data = "11111111"; break;
                case "missing" when e != null: e.Id = e.Code = null; break;
                case "pack" when e != null: e.Code = "00000000"; break;
                case "left": l.Left.Add(new GateRules.Entry { Number = 28, Id = a[1], Code = "00000000" }); break;
            }

            return l.ToString();
        }
    }
}
