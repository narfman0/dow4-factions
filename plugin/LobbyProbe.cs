using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.CompilerServices;
using System.Text;
using System.Text.RegularExpressions;
using HarmonyLib;
using Il2CppInterop.Runtime;
using KingArt.BattleLib.Config;
using KingArt.GameCore;
using KingArt.KaosClient.Public;
using KingArt.KaosClient.Public.Clients;
using KingArt.KaosClient.Public.Rest;
using KingArt.OnlineServices.ClientApi.SignalR;
using KingArt.OnlineServices.ClientApi.SignalR.Data;
using Task = Il2CppSystem.Threading.Tasks.Task;

namespace DoW4Factions
{
    /// <summary>
    /// Test only ([Test] LobbyProbe, off by default): what does the game's lobby server do with a faction number it does
    /// not know and with a user property of our own? One launch opens one private online lobby on the account Steam is
    /// logged in with, sets a few properties of its own user, writes the answers to debug/lobby_probe.tsv, leaves and
    /// closes the game. docs/multiplayer.md says what the answers decide; tools/lobby_probe.sh runs it.
    ///
    /// The lobby has to be private from its first moment, and the game's LobbyClient.CreateLobby cannot do that: it never
    /// sets CreateLobbyRequest.Visibility, whose default 0 is Public. LobbyConnection.CreateLobby, which gets the request,
    /// must not be hooked: its second argument is an 8 byte struct passed by value (CancellationToken), Il2CppInterop's
    /// trampoline takes that for the struct's address and reads from address 0. So the probe does not hook anything
    /// there. With [Test] LobbyProbeOwnRequest it makes the request itself, private, and goes through the same calls as
    /// LobbyClient.CreateLobby; without that setting it stops before it opens a connection.
    ///
    /// Never here: matchmaking, ready state, game start, chat, invites, other lobbies, other users.
    /// </summary>
    internal static unsafe class LobbyProbe
    {
        internal static bool On, OwnRequest;

        const string Map = "HiveCity_HighStratum_mp_2p_01";   // a stock 1v1 map of the multiplayer menu
        const string FactionKey = "Faction";                  // GameSetupSlotProperty.Faction.ToStringFast(), as GameSetupSlot sends it
        const string OwnKey = "dow4factions";
        const float MenuMax = 180f, AuthMax = 120f, AnswerMax = 20f, EchoMax = 6f;
        const float HardStop = 330f;                          // seconds after the start of the program: leave and quit
        const float CleanMax = 85f;                          // both and the 30 s for closing stay below the runner's 8 minutes

        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static float Now => UnityEngine.Time.realtimeSinceStartup;

        /// <summary>The probe ends here, for this reason; what follows is always leaving and quitting.</summary>
        sealed class Stop : Exception
        {
            public Stop(string why) : base(why) { }
        }

        // ------------------------------------------------------------------------------------------ install

        public static void Install(Harmony h)
        {
            File.WriteAllText(Out, "step\tkey\tsent\tanswer\tread back\tnote\tseconds\n");
            var upd = Type.GetType("KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour, KingArt.GameCore.Internal", false);
            if (upd == null) throw new Exception("no ApplicationUpdateBehaviour");
            h.Patch(AccessTools.Method(upd, "Update"), postfix: new HarmonyMethod(typeof(LobbyProbe), nameof(Tick)));
            Plugin.Note($"lobby probe: on, own private request {(OwnRequest ? "allowed" : "NOT allowed: no lobby will be made")}; nothing else is hooked");
            _steps.Push(Probe());
        }

        // ------------------------------------------------------------------------------------------ the driver (main thread)

        /// <summary>The running step on top; a step that yields another one waits for it.</summary>
        static readonly Stack<IEnumerator<object>> _steps = new Stack<IEnumerator<object>>();
        static bool _cleaning, _quit;
        static float _cleanSince, _quitAt, _nextWatch;
        static string _end = "ok";

        public static void Tick()
        {
            if (_quit)
            {
                // the connection is closed or was tried three times; a game that hangs while closing must not stay in the lobby
                if (Now - _quitAt > 30f) System.Diagnostics.Process.GetCurrentProcess().Kill();
                return;
            }

            try
            {
                if (_cleaning)
                {
                    if (Now - _cleanSince > CleanMax) throw new Stop("leaving took too long");
                }
                else
                {
                    if (Now > HardStop) throw new Stop("time limit");
                    Watch();
                }

                Advance();
            }
            catch (Exception e)
            {
                bool first = !_cleaning;
                var why = e is Stop ? e.Message : e.GetType().Name + ": " + e.Message;
                if (!(e is Stop)) Plugin.Note("lobby probe: " + Clean(e.ToString(), 4000));
                _end = "stopped: " + Clean(why) + (first ? "" : " (after: " + _end + ")");
                Plugin.Note("lobby probe: " + _end);
                if (!first)
                {
                    Quit();
                    return;
                }

                // leave in this very frame, not in the next one
                BeginCleanup();
                try { Advance(); }
                catch (Exception x)
                {
                    Plugin.Note("lobby probe: leaving: " + Clean(x.ToString(), 4000));
                    _end += "; leaving failed: " + Clean(x.Message);
                    Quit();
                }
            }
        }

        static void Advance()
        {
            while (_steps.Count > 0)
            {
                var s = _steps.Peek();
                if (!s.MoveNext())
                {
                    _steps.Pop();
                    continue;
                }

                if (!(s.Current is IEnumerator<object> inner)) return;   // go on in the next frame
                _steps.Push(inner);
            }

            if (_cleaning) Quit();
            else
            {
                BeginCleanup();
                Advance();
            }
        }

        static void BeginCleanup()
        {
            _cleaning = true;
            _cleanSince = Now;
            _steps.Clear();
            _steps.Push(Leave());
        }

        static void Quit()
        {
            _quit = true;
            _quitAt = Now;
            bool? open = null;
            try { open = _lobby != null && _lobby.IsConnected; } catch { }
            File.AppendAllText(Out, $"# end {_end}\n# connection closed {(open == null ? "unknown" : open.Value ? "NO" : "yes")}\n");
            Plugin.Note($"lobby probe: end {_end}; connection open: {(open == null ? "unknown" : open.Value ? "YES" : "no")}; closing the game");
            UnityEngine.Application.Quit();   // KaosManager.OnApplicationQuit leaves a lobby that is still open
        }

        static IEnumerator<object> Until(Func<bool> done, float seconds)
        {
            float t = Now;
            while (!done() && Now - t < seconds) yield return null;
        }

        // ------------------------------------------------------------------------------------------ the probe

        static LobbyClient _lobby;
        static Task _create;
        static bool _opened, _joined;
        static string _userId, _lobbyId;

        static IEnumerator<object> Probe()
        {
            // 1. menu and login
            float t = Now, idle = Now;
            while (Now - idle < 3f)
            {
                if (!Determinism.MenuReady()) idle = Now;
                if (Now - t > MenuMax) throw new Stop($"the main menu did not come up within {MenuMax:0} s");
                yield return null;
            }

            var kaos = ServiceLocator.GetService<IKaosManager>() ?? throw new Stop("no IKaosManager");
            t = Now;
            var status = (AuthStatus)(-1);
            while (true)
            {
                if (kaos.Status != status) Plugin.Note($"lobby probe: login status {status = kaos.Status} after {Now - t:0} s");
                if (kaos.MaintenanceActive) throw new Stop("the game's servers are in maintenance");
                if (status == AuthStatus.Success) break;
                if (Now - t > AuthMax) throw new Stop($"not logged in to the game's servers after {AuthMax:0} s: status {status}");
                yield return null;
            }

            Row("login", "", "", status.ToString(), "", "", Now - t);
            _userId = kaos.UserId;
            _lobby = kaos.Lobby ?? throw new Stop("no LobbyClient");
            if (_lobby.IsConnected) throw new Stop("the game already is in a lobby");
            // PartyStateManager.OnLobbyJoined tells a party which lobby its host went to
            if (kaos.IsInParty) throw new Stop("the account is in a party: its members would hear of the lobby");

            // 2. the lobby. First everything that can fail without the network
            if (!OwnRequest) throw new Stop("LobbyProbeOwnRequest is off and there is no safe hook to make the game's own request private: no lobby");
            RuntimeHelpers.RunClassConstructor(typeof(Il2CppSystem.Threading.Tasks.Task<ClientResult<LobbyClient.LobbyErrors>>).TypeHandle);
            RuntimeHelpers.RunClassConstructor(typeof(Il2CppSystem.Threading.Tasks.Task<CreateLobbyResponse>).TypeHandle);
            var manager = kaos.TryCast<KaosManager>() ?? throw new Stop("IKaosManager is not the game's KaosManager");
            var none = Il2CppSystem.Threading.CancellationToken.None;
            if (!_lobby._requestFactory.TryBuildScenarioRequest(Map, out var scenario) || scenario == null) throw new Stop("the game does not know the map " + Map);
            var request = new CreateLobbyRequest
            {
                Name = "test", Visibility = LobbyVisibility.Private, Scenario = scenario, Type = LobbyType.Multiplayer,
                RankName = "unranked", UsesSavegame = false,   // as LobbyClient.CreateLobby fills them for this type
            };
            // read it back where the game's serializer reads it, not only through the setter's twin
            if (request.Visibility != LobbyVisibility.Private || Int(request.Pointer, "<Visibility>k__BackingField") != (int)LobbyVisibility.Private
                || request.Type != LobbyType.Multiplayer || request.UsesSavegame)
                throw new Stop("the request did not keep 'private': no lobby");
            if (!manager.TryGetSessionToken(out var token)) throw new Stop("no session token");

            // the calls of LobbyClient.CreateLobby, in its order
            t = Now;
            _opened = true;
            _lobby.BeginInitialization();
            var open = _lobby._connection.OpenSimple(KaosManager.BASE_URL, token);
            yield return Until(() => open.IsCompleted, AnswerMax);
            Check(open, "opening the lobby connection");
            if (!_lobby.IsConnected) throw new Stop("the lobby connection did not open");
            var create = _lobby._connection.CreateLobby(request, none);
            _create = create;
            yield return Until(() => _create.IsCompleted, AnswerMax);
            Check(_create, "creating the lobby");
            var response = new CreateLobbyResponse(Result(_create));
            _lobbyId = response.LobbyId;
            var state = response.State;
            // 3. the visibility as the server has it, before anything else happens in the lobby
            var visibility = state?.Settings == null ? "unreadable" : state.Settings.Visibility.ToString();
            Row("create", "Visibility", "Private", response.Result.ToString(), visibility, $"lobby id {(string.IsNullOrEmpty(_lobbyId) ? "no" : "yes")}; {Map}", Now - t);
            if (response.Result != LobbyReturnCode.Success) throw new Stop("no lobby: " + response.Result);
            if (state?.Settings == null) throw new Stop("the server's answer has no settings: visibility unknown");
            if (state.Settings.Visibility != LobbyVisibility.Private) throw new Stop("THE LOBBY IS NOT PRIVATE");
            if (state.Settings.Type != LobbyType.Multiplayer) throw new Stop("lobby type " + state.Settings.Type);
            if (state.Users == null || state.Users.Length != 1) throw new Stop($"{state.Users?.Length ?? 0} users in a new lobby");

            // the client's own books: its Settings and Users, filled from the same answer
            var setup = _lobby.SetupLobby(_lobbyId, state);
            yield return Until(() => setup.IsCompleted, AnswerMax);
            Check(setup, "LobbyClient.SetupLobby");
            var complete = _lobby.CompleteInitialization();
            yield return Until(() => complete.IsCompleted, AnswerMax);
            Check(complete, "LobbyClient.CompleteInitialization");
            if (_lobby.Settings == null || Own() == null) throw new Stop("the client has no settings or no own user after SetupLobby");
            _joined = true;
            Watch(true);
            var keys = new List<string>();
            foreach (var kv in Own().Properties) keys.Add(kv.Key);
            var had = Read(FactionKey);
            Row("start", FactionKey, "", "", Show(had), $"host {_lobby.IsHost}; visibility {_lobby.Settings.Visibility}; own properties [{string.Join(", ", keys)}]", 0);

            // 4. control: a faction the game has, and another one than the user has now
            int ork = (int)Faction.Ork, other = (int)Faction.Necron;
            string N(int n) => n.ToString(Inv);
            var stock = had == N(ork) ? N(other) : N(ork);
            yield return Set("stock faction", FactionKey, stock);
            // 5. numbers no stock faction has: the ends of the range the packs use
            yield return Set("pack number 28", FactionKey, "28");
            yield return Set("pack number 10", FactionKey, "10");
            yield return Set("stock faction again", FactionKey, string.IsNullOrEmpty(had) ? stock : had);
            // 6. a key of our own
            yield return Set("own key, 64 characters", OwnKey, "3f9a1c07e5b2d8460a7f13c95e2b6d84f0c1a2937b5e4d6881f2a3c4b5d6e7f0");
            yield return Set("own key, 300 characters", OwnKey, new StringBuilder().Insert(0, "0123456789", 30).ToString());
        }

        /// <summary>
        /// One property: the server's answer to the request, then what comes back. The two are independent: SetUserProperty
        /// only calls the server and writes nothing here. LobbyUserModel.Properties is filled by the server's messages alone
        /// (ClientPropertyChanged through LobbyClient.OnUserPropertyChanged, and the full lobby states).
        /// </summary>
        static IEnumerator<object> Set(string step, string key, string value)
        {
            var before = Read(key);
            float t = Now;
            var task = _lobby.SetUserProperty(key, value);
            yield return Until(() => task.IsCompleted, AnswerMax);
            if (!task.IsCompleted) Row(step, key, Show(value), "NO ANSWER", Show(Read(key)), "", Now - t);
            Check(task, step);
            var answer = Answer(task);
            float took = Now - t;
            yield return Until(() => Read(key) == value, EchoMax);
            var after = Read(key);
            var note = before == value ? "it had this value before: the read-back shows nothing"
                : after == value ? "sent back by the server"
                : after == before ? "nothing came back within " + EchoMax.ToString("0", Inv) + " s" : "the server sent another value";
            Row(step, key, Show(value), answer, Show(after), note, took);
        }

        /// <summary>
        /// LobbyClient.Failure puts the name of the server's LobbyReturnCode into ErrorDetails, except for
        /// Failure_UniquePropertyAlreadyUsed, which becomes PropertyAlreadyAssigned; an exception gives ServerError and its text.
        /// </summary>
        internal static string Answer(Task task)
        {
            var r = Result(task);
            if (*(byte*)Field(r, "<Success>k__BackingField") != 0) return "Success";
            var code = (LobbyClient.LobbyErrors)Int(r, "<ErrorCode>k__BackingField");
            var details = IL2CPP.Il2CppStringToManaged(*(IntPtr*)Field(r, "<ErrorDetails>k__BackingField"));
            return code == LobbyClient.LobbyErrors.PropertyAlreadyAssigned ? "Failure_UniquePropertyAlreadyUsed" : $"{code}: {Clean(details)}";
        }

        /// <summary>The own user is alone in a private lobby; anything else ends the probe at once.</summary>
        static void Watch(bool now = false)
        {
            if (!_joined || !now && Now < _nextWatch) return;
            _nextWatch = Now + 0.25f;
            if (!_lobby.IsConnected) throw new Stop("the lobby connection was lost");
            if (_lobby.Settings == null) throw new Stop("the lobby's settings are gone: visibility unknown");
            if (_lobby.Settings.Visibility != LobbyVisibility.Private) throw new Stop("THE LOBBY IS NOT PRIVATE any more");
            if (_lobby._users.Count != 1) throw new Stop($"{_lobby._users.Count} users in the lobby");
        }

        static LobbyUserModel Own()
        {
            foreach (var kv in _lobby._users)
                if (kv.Value != null && kv.Value.IsLocalUser) return kv.Value;
            return null;
        }

        static string Read(string key)
        {
            var p = Own()?.Properties;
            return p != null && p.ContainsKey(key) ? p[key] : null;
        }

        // ------------------------------------------------------------------------------------------ leaving

        static IEnumerator<object> Leave()
        {
            _joined = false;
            if (!_opened)
            {
                Row("leave", "", "", "", "", "no connection was opened", 0);
                yield break;
            }

            // a lobby still being made would appear after we left: wait for the answer first
            if (_create != null) yield return Until(() => _create.IsCompleted, 15f);
            for (int i = 1; i <= 3; i++)
            {
                float t = Now;
                // stops the pings and closes the connection; the server has no other call for leaving
                var leave = _lobby.LeaveLobby();
                yield return Until(() => leave.IsCompleted, 12f);
                yield return Until(() => !_lobby.IsConnected, 10f);
                bool open = _lobby.IsConnected;
                Row("leave", "", "", !leave.IsCompleted ? "NO ANSWER" : leave.IsFaulted || leave.IsCanceled ? "FAILED" : Answer(leave), open ? "STILL CONNECTED" : "not connected", i == 1 ? "" : "try " + i, Now - t);
                if (!open) yield break;
            }

            throw new Stop("still connected after three tries to leave");
        }

        // ------------------------------------------------------------------------------------------ helpers

        static void Check(Task task, string what)
        {
            if (!task.IsCompleted) throw new Stop($"{what}: no answer within {AnswerMax:0} s");
            if (task.IsCanceled) throw new Stop(what + ": cancelled");
            if (task.IsFaulted) throw new Stop(what + ": " + task.Exception?.InnerException?.Message);
        }

        /// <summary>A field by its name, in the class the object really has: no proxy of a generic type is needed.</summary>
        static IntPtr Field(IntPtr o, string name)
        {
            if (o == IntPtr.Zero) throw new Stop("nothing there to read " + name + " from");
            var f = IL2CPP.il2cpp_class_get_field_from_name(IL2CPP.il2cpp_object_get_class(o), name);
            if (f == IntPtr.Zero) throw new Stop("no field " + name);
            return o + (int)IL2CPP.il2cpp_field_get_offset(f);
        }

        static int Int(IntPtr o, string field) => *(int*)Field(o, field);

        static IntPtr Result(Task task)
        {
            var r = *(IntPtr*)Field(task.Pointer, "m_result");
            return r != IntPtr.Zero ? r : throw new Stop("an empty answer");
        }

        static string Show(string v) => v == null ? "(none)" : v.Length <= 24 ? v : v.Substring(0, 12) + "... (" + v.Length.ToString(Inv) + " characters)";

        /// <summary>Log text without the account, the lobby or anything that looks like a token.</summary>
        static string Clean(string s, int max = 240)
        {
            if (string.IsNullOrEmpty(s)) return "";
            if (!string.IsNullOrEmpty(_userId)) s = s.Replace(_userId, "<user>");
            if (!string.IsNullOrEmpty(_lobbyId)) s = s.Replace(_lobbyId, "<lobby>");
            s = Regex.Replace(s, @"(?=[A-Za-z0-9+/_\-=]*[0-9])[A-Za-z0-9+/_\-=]{20,}", "<...>");
            return s.Length <= max ? s : s.Substring(0, max) + "...";
        }

        static string Out => Path.Combine(Plugin.DebugDir, "lobby_probe.tsv");

        static void Row(string step, string key, string sent, string answer, string back, string note, float seconds)
        {
            var cells = new[] { step, key, sent, answer, back, note, seconds.ToString("0.0", Inv) };
            for (int i = 0; i < cells.Length; i++) cells[i] = (cells[i] ?? "").Replace('\t', ' ').Replace('\n', ' ').Replace('\r', ' ');
            File.AppendAllText(Out, string.Join("\t", cells) + "\n");
            Plugin.Note("lobby probe: " + string.Join(" | ", cells));
        }
    }
}
