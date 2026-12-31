using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.GameCore;

namespace DoW4Factions
{
    /// <summary>
    /// Test only ([Test] Checksums, off by default): does the same battle give the same simulation twice?
    ///
    /// Multiplayer is lockstep: every client simulates and a dedicated server compares their checksums. This class
    /// writes the game's own per-tick checksums of a single-player battle to debug/checksums.tsv, saves the battle as a
    /// replay with the game's own function, and in another launch plays that replay and writes the checksums again.
    /// tools/checksum_compare.py compares two such files. docs/multiplayer.md says what that proves.
    ///
    ///   Checksums=record  a battle started any way (AutoPlay's lobby start): checksums + debug/mp_replay.json
    ///   Checksums=replay  waits for the menu, then plays mp/replay.json (next to the DLL) and closes the game
    ///   Checksums=watch   checksums only; no setting of the game is touched (also right for a multiplayer battle)
    ///   [Multiplayer] Record  watch for online battles only, not a test setting: each gets a folder online/<date time> with its checksums,
    ///                     the orders of all players, the game's own replay and our log; tools/online_compare.py compares two PCs
    ///
    /// Nothing here writes simulation state. Two of the game's own switches are turned on for the run: RecordReplay
    /// (Battle.ProcessCommand then keeps the commands) and ForceComputeChecksumAlwaysActive (Battle.ExecuteTick then
    /// computes the checksum in single player as it does in multiplayer).
    /// </summary>
    internal static unsafe class Determinism
    {
        internal enum Mode { Off, Record, Replay, Watch }

        internal static Mode Run;
        internal static int StopAt, Seed;
        internal static float Speed = 5f;
        /// <summary>Packs prepared before the battle's own ones, in this order (does the order matter?).</summary>
        internal static string[] PrepareFirst = Array.Empty<string>();
        /// <summary>Sum every system the game can sum, not only the few it ships with (finds a difference earlier).</summary>
        internal static bool AllSystems;

        internal static bool On => Run != Mode.Off;
        /// <summary>Only online battles, each in a folder of its own.</summary>
        internal static bool OnlineOnly;
        static string _folder;
        internal static string Folder => _folder ?? Plugin.DebugDir;

        const int SaveEvery = 480;      // ticks between two saves of the replay (30 s of play)
        const int FlushEvery = 16;      // rows between two flushes: a crash loses a second of play
        const int MaxEvents = 200;

        static readonly object Gate = new object();
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static StreamWriter _out;
        static int _rows, _events, _battles;
        static volatile int _tick = -1;
        static int _simThread = -1;
        static bool _seedWritten, _invalidWritten;

        // ------------------------------------------------------------------------------------------ install

        public static void Configure(string mode)
        {
            mode = (mode ?? "").Trim();
            if (mode.Length == 0) return;
            if (Enum.TryParse(mode, true, out Mode m) && Enum.IsDefined(typeof(Mode), m)) Run = m;
            else Plugin.Note($"checksums: unknown mode '{mode}' (record, replay, watch); off");
        }

        public static void Install(Harmony h)
        {
            if (!On && Online.Record)
            {
                Run = Mode.Watch;
                OnlineOnly = true;
                OrderLog.On = OrderLog.CommandsOnly = true;
            }

            if (!On) return;
            Plugin.Note($"checksums: mode {Run}, stop at tick {StopAt}, seed {(Seed == 0 ? "the game's" : Seed.ToString(Inv))}, prepare first [{string.Join(",", PrepareFirst)}]");
            Patch(h, typeof(KingArt.GameLib.Game), "SetupBattle", nameof(BeforeSetup), null, Priority.First);
            Patch(h, typeof(KingArt.GameLib.Game), "SetupBattle", nameof(AfterPacks), null, Priority.Last);
            Patch(h, typeof(KingArt.GameLib.Game), "DisposeBattle", nameof(Unload), null, Priority.First);
            Patch(h, typeof(KingArt.GameLib.Game), "OnAsyncErrorReceived", nameof(AsyncError), null, Priority.First);
            Patch(h, typeof(Battle), "ComputeChecksum", null, nameof(Computed), Priority.Last);
            var upd = Type.GetType("KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour, KingArt.GameCore.Internal", false);
            if (upd != null) Patch(h, upd, "Update", null, nameof(Tick), Priority.Last);
            // LoadServerReplay asks for the battlefield past the cache, straight from the game's files: a map of the custom
            // maps plugin is only in the cache ("Battlefield Config ... was not found!")
            if (Run == Mode.Replay) Patch(h, typeof(KingArt.Serialization.ConfigService), "TryGetBattlefieldConfig", nameof(FromCache), null, Priority.First);
            // hooks that fail are caught and the battle goes on: on one client only, that is a divergence. Name them all.
            AppDomain.CurrentDomain.FirstChanceException += FirstChance;
        }

        static void Patch(Harmony h, Type t, string method, string prefix, string postfix, int priority)
        {
            try
            {
                h.Patch(AccessTools.Method(t, method),
                    prefix: prefix == null ? null : new HarmonyMethod(typeof(Determinism), prefix) { priority = priority },
                    postfix: postfix == null ? null : new HarmonyMethod(typeof(Determinism), postfix) { priority = priority });
                Plugin.Note("hooked " + t.Name + "." + method + " (checksums)");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook " + t.Name + "." + method + " (checksums): " + e.Message);
            }
        }

        public static void FromCache(ref bool __2) => __2 = true;

        // ------------------------------------------------------------------------------------------ battle start

        /// <summary>Game.SetupBattle, before the packs are put on their slots.</summary>
        public static void BeforeSetup(bool __5, ref int __7)
        {
            try
            {
                if (Run != Mode.Watch && !__5)
                {
                    var c = Configs.Configurations.GameConfiguration.MainGameConfig;
                    Plugin.Note($"checksums: the game had RecordReplay {c.RecordReplay}, ForceComputeChecksumAlwaysActive {c.ForceComputeChecksumAlwaysActive}; both on for this run");
                    c.RecordReplay = true;
                    c.ForceComputeChecksumAlwaysActive = true;
                    Systems();
                    // a replay brings the seed it was recorded with
                    if (Seed != 0 && Run == Mode.Record) __7 = Seed;
                }

                _folder = null;
                if (OnlineOnly)
                {
                    if (!__5 && !Online.Pretending) return;
                    _folder = Path.Combine(Plugin.Dir, "online", DateTime.Now.ToString("yyyy-MM-dd_HHmmss", Inv));
                    Directory.CreateDirectory(_folder);
                    _battles = 0;
                    // a real online battle sums by itself; one that only pretends to be online has to be told
                    if (!__5)
                    {
                        Configs.Configurations.GameConfiguration.MainGameConfig.ForceComputeChecksumAlwaysActive = true;
                        Systems();
                        if (Seed != 0) __7 = Seed;
                    }

                    Plugin.Note("checksums: this battle is recorded in online/" + Path.GetFileName(_folder));
                }

                Open();
            }
            catch (Exception e)
            {
                Plugin.Note("checksums: battle setup: " + e);
            }
        }

        /// <summary>Which systems go into the sum (AsyncHuntingConfiguration.Checksum_*): log it, and with AllSystems take all.</summary>
        static void Systems()
        {
            var a = Configs.Configurations.AsyncHuntingConfiguration.Config;
            var shipped = new List<string>();
            int all = 0;
            foreach (var p in a.GetType().GetProperties())
            {
                // "Chechsum_beaconSystem" is the game's own spelling
                if (p.PropertyType != typeof(bool) || !p.CanWrite || !(p.Name.StartsWith("Checksum_", StringComparison.Ordinal) || p.Name.StartsWith("Chechsum_", StringComparison.Ordinal))) continue;
                all++;
                if ((bool)p.GetValue(a)) shipped.Add(p.Name.Substring(9));
                else if (AllSystems) p.SetValue(a, true);
            }

            Plugin.Note($"checksums: the game sums {shipped.Count} of {all} systems [{string.Join(",", shipped)}]{(AllSystems ? "; all for this run" : "")}");
        }

        /// <summary>Called by Lobby.SetupBattle once its own resets are done.</summary>
        internal static void Prepare()
        {
            if (!On) return;
            foreach (var id in PrepareFirst)
            {
                var p = Packs.ById(id);
                if (p == null) Plugin.Note($"checksums: no pack {id} to prepare first");
                else
                {
                    Hive.Prepare(p);
                    Plugin.Note($"checksums: prepared {id} first");
                }
            }
        }

        /// <summary>Game.SetupBattle, after the packs: what this process starts the battle with.</summary>
        public static void AfterPacks(ScenarioConfig __1, BattleSetup __4, bool __5, int __7)
        {
            if (_out == null) return;
            try
            {
                Head("scenario", __1?.Identifier);
                Head("multiplayer", __5.ToString());
                Head("setup-seed", __7.ToString(Inv));
                Head("operators", PlayerOrders.Operators(__4));
                var slots = __4?.Slots;
                for (int i = 0; slots != null && i < slots.Count; i++)
                {
                    var s = slots[i];
                    if (s == null || (int)s.BattleSlotId < 1) continue;
                    var heroes = new List<string>();
                    for (int k = 0; s.ChosenHeroIdentifiers != null && k < s.ChosenHeroIdentifiers.Count; k++) heroes.Add(s.ChosenHeroIdentifiers[k]);
                    Head("slot", $"{(int)s.BattleSlotId} {s.ChosenFaction} team {(int)s.ChosenTeam} ai {s.AIType} {s.AIDifficulty} heroes [{string.Join(",", heroes)}] pack {Packs.ForSlot((int)s.BattleSlotId)?.Id ?? "-"}");
                }

                foreach (var p in Packs.All)
                {
                    if (!p.Prepared) continue;
                    Head("pack", $"{p.Id} files {FilesHash(p)}");
                    // the twins by kind (first word of the id), in the order they were made
                    var kinds = new SortedDictionary<string, (int n, uint h)>(StringComparer.Ordinal);
                    foreach (var kv in p.ToTwin)
                    {
                        int us = kv.Value.IndexOf('_');
                        var k = us < 0 ? kv.Value : kv.Value.Substring(0, us);
                        kinds.TryGetValue(k, out var a);
                        kinds[k] = (a.n + 1, Fnv(a.n == 0 ? FnvStart : a.h, kv.Value));
                    }

                    foreach (var kv in kinds) Head("twins", $"{p.Id} {kv.Key} {kv.Value.n} {kv.Value.h:X8}");
                }

                Registry("unit", KingArt.Data.UnitData.DataByName);
                Registry("structure", KingArt.Data.StructureData.DataByName);
                Registry("construction", KingArt.Data.ConstructionOptionData.DataByName);
                Registry("upgrade", KingArt.Data.UpgradeData.DataByName);
                Registry("research", KingArt.Data.ResearchData.DataByName);
                Registry("stratagem", KingArt.Data.StratagemData.DataByName);
                Registry("ability", KingArt.Data.AbstractAbilityData.DataByName);
            }
            catch (Exception e)
            {
                Plugin.Note("checksums: start state: " + e);
            }
        }

        /// <summary>One of the game's tables of data by identifier: how many entries, a hash that depends on their order
        /// and one that does not.</summary>
        static void Registry<T>(string kind, Il2CppSystem.Collections.Generic.Dictionary<string, T> all)
        {
            int n = 0;
            uint order = FnvStart, set = 0;
            foreach (var kv in all)
            {
                n++;
                order = Fnv(order, kv.Key ?? "");
                set += Fnv(FnvStart, kv.Key ?? "");
            }

            Head("registry", $"{kind} {n} order {order:X8} set {set:X8}");
        }

        const uint FnvStart = 2166136261;

        static uint Fnv(uint h, string s)
        {
            foreach (var c in s) h = (h ^ c) * 16777619;
            return (h ^ 0x1F) * 16777619;
        }

        /// <summary>The pack's own tables (all .json files directly in its folder), as installed here.</summary>
        internal static string FilesHash(Pack p, string[] without = null)
        {
            using var sha = System.Security.Cryptography.SHA256.Create();
            var files = new List<string>(Directory.GetFiles(p.Dir, "*.json"));
            if (without != null) files.RemoveAll(f => Array.IndexOf(without, Path.GetFileName(f)) >= 0);
            files.Sort((a, b) => string.CompareOrdinal(Path.GetFileName(a), Path.GetFileName(b)));
            using var ms = new MemoryStream();
            foreach (var f in files)
            {
                var name = Encoding.UTF8.GetBytes(Path.GetFileName(f) + "\n");
                ms.Write(name, 0, name.Length);
                var body = sha.ComputeHash(File.ReadAllBytes(f));
                ms.Write(body, 0, body.Length);
            }

            return Convert.ToHexString(sha.ComputeHash(ms.ToArray())).Substring(0, 16);
        }

        // ------------------------------------------------------------------------------------------ the file

        static void Open()
        {
            lock (Gate)
            {
                _out?.Dispose();
                // one battle per launch is the plan; a second one gets a file of its own
                var name = _battles++ == 0 ? "checksums.tsv" : $"checksums_{_battles}.tsv";
                _out = new StreamWriter(Path.Combine(Folder, name), false, new UTF8Encoding(false)) { NewLine = "\n" };
                _tick = -1;
                _rows = _events = 0;
                _seedWritten = _invalidWritten = false;
                _columns = null;
                Names.Clear();
            }

            Head("checksums", "1");
            Head("mode", Run.ToString());
            Head("plugin", Plugin.Version);
        }

        /// <summary>A line about the run: "# key value".</summary>
        static void Head(string key, string value)
        {
            lock (Gate)
            {
                if (_out == null) return;
                _out.WriteLine("# " + key + " " + (value ?? "-").Replace('\n', ' ').Replace('\r', ' ').Replace('\t', ' '));
                _out.Flush();
            }
        }

        static void Close(string why)
        {
            Head("end", $"{_tick} {why}");
            lock (Gate)
            {
                _out?.Dispose();
                _out = null;
            }
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        static readonly Dictionary<IntPtr, string> Names = new Dictionary<IntPtr, string>();
        static readonly StringBuilder Line = new StringBuilder(1024);
        static string _columns;

        static string NameAt(IntPtr s)
        {
            // the names live in the battle's own table (Battle._systemNameLookup) as long as the battle does
            if (!Names.TryGetValue(s, out var n)) Names[s] = n = Il2CppInterop.Runtime.IL2CPP.Il2CppStringToManaged(s) ?? "?";
            return n;
        }

        /// <summary>
        /// Battle.ComputeChecksum postfix, on the simulation thread at the end of a tick: the sums the game just made.
        /// The systems' sums are read from the memory of the game's Dictionary&lt;string, uint&gt; (entries at 0x18, count
        /// at 0x20; an entry is hash, next, key, value in 0x18 bytes): no enumerator, no garbage. The generator's state
        /// is written apart, since the game adds it after the last system and so mixes it into the next tick's first.
        /// </summary>
        public static void Computed(Battle __instance)
        {
            try
            {
                _simThread = Environment.CurrentManagedThreadId;
                var c = __instance._checksumValidator?._current;
                var d = c?.Checksums;
                if (d == null) return;
                lock (Gate)
                {
                    if (_out == null) return;
                    if (!_seedWritten)
                    {
                        _seedWritten = true;
                        _out.WriteLine("# seed " + __instance.RandomSeed.ToString(Inv));
                    }

                    var r = __instance._random;
                    int tick = c.Tick;
                    byte* entries = *(byte**)(d.Pointer + 0x18);
                    int count = *(int*)(d.Pointer + 0x20);
                    Line.Clear();
                    Line.Append("tick\tsum\trandom");
                    for (int i = 0; i < count; i++) Line.Append('\t').Append(NameAt(*(IntPtr*)(entries + 0x20 + i * 0x18 + 8)));
                    var columns = Line.ToString();
                    if (columns != _columns) _out.WriteLine(_columns = columns);
                    Line.Clear();
                    Line.Append(tick.ToString(Inv)).Append('\t').Append(c.Checksum.ToString("X8")).Append('\t')
                        .Append(r == null ? "-" : r._w.ToString("X8") + r._z.ToString("X8"));
                    for (int i = 0; i < count; i++) Line.Append('\t').Append((*(uint*)(entries + 0x20 + i * 0x18 + 0x10)).ToString("X8"));
                    _out.WriteLine(Line);
                    // a replay carries the sums of its recording: the game's own verdict, beside ours
                    if (Run == Mode.Replay && !_invalidWritten && __instance._clientStateVerifier is { } v && !v._valid && v._lastInvalidTick > 0)
                    {
                        _invalidWritten = true;
                        _out.WriteLine("# game-says-invalid " + v._lastInvalidTick.ToString(Inv) + " " + v._msg);
                    }

                    if (++_rows % FlushEvery == 0 || _rows < 100) _out.Flush();
                    _tick = tick;
                }
            }
            catch (Exception e)
            {
                if (_events++ < 5) Plugin.Note("checksums: tick: " + e);
            }
        }

        [ThreadStatic] static bool _inEvent;

        /// <summary>Every managed exception, caught or not: a hook of ours that failed and was passed over.</summary>
        static void FirstChance(object sender, System.Runtime.ExceptionServices.FirstChanceExceptionEventArgs a)
        {
            if (_inEvent || _out == null || _events >= MaxEvents) return;
            _inEvent = true;
            try
            {
                _events++;
                string where = "?";
                foreach (var f in new System.Diagnostics.StackTrace(1, false).GetFrames())
                {
                    var m = f.GetMethod();
                    if (m?.DeclaringType == null || m.DeclaringType == typeof(Determinism) || m.DeclaringType.Assembly != typeof(Determinism).Assembly) continue;
                    where = m.DeclaringType.Name + "." + m.Name;
                    break;
                }

                var x = a.Exception;
                Head("exception", $"{_tick} {(Environment.CurrentManagedThreadId == _simThread ? "simulation" : "other")} {where} {x.GetType().Name}: {(x.Message ?? "").Split('\n')[0]}");
            }
            catch
            {
                // never break the game over a log line
            }
            finally
            {
                _inEvent = false;
            }
        }

        /// <summary>Game.OnAsyncErrorReceived(asyncTick, endTick): the server's verdict in a multiplayer battle.</summary>
        public static void AsyncError(int __0, int __1) => Head("async-error", $"{__0} {__1}");

        /// <summary>Fingerprint: the codes of the game's data and of our copies, and beside a recording the lists behind them.</summary>
        internal static void Data(string stock, string copies)
        {
            Head("data", $"game {stock} copies {copies}");
            if (_folder == null) return;
            foreach (var f in new[] { "data_battle.tsv", "data_copies.tsv" })
                try
                {
                    var from = Path.Combine(Plugin.DebugDir, f);
                    if (File.Exists(from)) File.Copy(from, Path.Combine(_folder, f), true);
                }
                catch (Exception e)
                {
                    Plugin.Note($"checksums: {f} was not copied: {e.Message}");
                }
        }

        /// <summary>FaultWatch: a part of ours failed.</summary>
        internal static void Fault(string what) => Head("fault", $"{_tick} {what}");

        public static void Unload()
        {
            // Game.SetupBattle disposes of the battle before it, when the new one's file is already open: no tick yet
            if (_out == null || _tick < 0) return;
            if (OnlineOnly) Keep();
            Close("battle unloaded");
            _folder = null;
        }

        /// <summary>The end of a recorded online battle: the game's replay (it keeps every battle's commands by itself) and our log go to its folder.</summary>
        static void Keep()
        {
            try
            {
                var f = new FileInfo(Path.Combine(_folder, "replay.json"));
                ServiceLocator.GetService<KingArt.Application.ILoadingManager>().SaveLocalReplayAsServerReplay(f.FullName);
                f.Refresh();
                Head("replay-saved", $"{_tick} {(f.Exists ? f.Length : 0)}");
            }
            catch (Exception e)
            {
                Plugin.Note("checksums: no replay of this battle: " + e.Message);
            }

            try
            {
                Plugin.Note($"checksums: the recording ends at tick {_tick}");
                using var from = new FileStream(Path.Combine(Plugin.DebugDir, "factions.log"), FileMode.Open, FileAccess.Read, FileShare.ReadWrite);
                using var to = File.Create(Path.Combine(_folder, "factions.log"));
                from.CopyTo(to);
            }
            catch (Exception e)
            {
                Plugin.Note("checksums: the log was not copied: " + e.Message);
            }
        }

        // ------------------------------------------------------------------------------------------ main thread: driver

        enum Step { Menu, Loading, Playing, Done }

        static Step _step;
        static float _since, _nextLook, _lastMove;
        static int _seenTick = -1, _savedAt;
        static bool _failed;
        static Il2CppSystem.Threading.Tasks.Task _task;
        static bool _taskSeen;

        static int _playing = 1;
        /// <summary>mp/replay.json; replay2.json, replay3.json... are played after it in the same launch, each with a file of its own.</summary>
        static string ReplayFile(int n) => Path.Combine(Plugin.Dir, "mp", n == 1 ? "replay.json" : $"replay{n}.json");
        static string ReplayIn => ReplayFile(_playing);
        static string ReplayOut => Path.Combine(Plugin.DebugDir, "mp_replay.json");

        static float Now => UnityEngine.Time.realtimeSinceStartup;

        public static void Tick()
        {
            if (_failed || _step == Step.Done || Run == Mode.Watch || Run == Mode.Off) return;
            try
            {
                if (Run == Mode.Record) TickRecord();
                else TickReplay();
            }
            catch (Exception e)
            {
                _failed = true;
                Plugin.Note("checksums: driver stopped: " + e);
                Finish("driver error: " + e.Message);
            }
        }

        static void TickRecord()
        {
            int t = _tick;
            if (t < 0 || _out == null) return;
            if (t != _seenTick)
            {
                _seenTick = t;
                _lastMove = Now;
            }

            // a battle that is decided before StopAt stops ticking: save what there is
            bool stalled = Now - _lastMove > 60;
            bool last = StopAt > 0 && t >= StopAt || stalled;
            if (!last && t - _savedAt < SaveEvery) return;
            _savedAt = t;
            ServiceLocator.GetService<KingArt.Application.ILoadingManager>().SaveLocalReplayAsServerReplay(ReplayOut);
            var f = new FileInfo(ReplayOut);
            Plugin.Note($"checksums: replay saved at tick {t}: {(f.Exists ? f.Length + " bytes" : "NO FILE")}");
            Head("replay-saved", $"{t} {(f.Exists ? f.Length : 0)}");
            if (!last) return;
            Fingerprint.Again(null, $"at tick {t}");
            Finish(stalled ? "no tick for 60 s" : "recorded");
        }

        static void TickReplay()
        {
            Uncap();
            if (Now < _nextLook) return;
            _nextLook = Now + 0.5f;
            switch (_step)
            {
                case Step.Menu:
                    if (!MenuReady() || !ScenesLoaded())
                    {
                        _since = Now;
                        if (Now > 400 && _playing == 1) Finish("the menu never came up");
                        return;
                    }

                    if (Now - _since < 3f) return;   // three seconds of an idle menu
                    if (!File.Exists(ReplayIn))
                    {
                        Finish("no replay file mp/replay.json");
                        return;
                    }

                    Plugin.Note($"checksums: playing the replay ({new FileInfo(ReplayIn).Length} bytes)");
                    _step = Step.Loading;
                    _since = Now;
                    _tick = _seenTick = -1;
                    // the id the game's own SaveLocalReplayAsServerReplay gives the one command stream in the file
                    _task = ServiceLocator.GetService<KingArt.Application.ILoadingManager>().LoadServerReplay(ReplayIn, "local");
                    break;
                case Step.Loading:
                    if (!_taskSeen && _task != null && _task.IsCompleted)
                    {
                        _taskSeen = true;
                        Plugin.Note("checksums: load task ended: " + (_task.IsFaulted ? "FAILED " + _task.Exception?.ToString() : "ok"));
                    }

                    if (_tick >= 0)
                    {
                        _step = Step.Playing;
                        _lastMove = Now;
                        Plugin.Note($"checksums: replay running, first tick {_tick}, {Now - _since:0} s after the start");
                    }
                    else if (Now - _since > 300) Finish("the replay gave no tick within 300 s");

                    break;
                case Step.Playing:
                    KeepSpeed();
                    if (_tick != _seenTick)
                    {
                        _seenTick = _tick;
                        _lastMove = Now;
                    }

                    // the command stream is the clock: at its end no more ticks come
                    bool full = StopAt > 0 && _tick >= StopAt;
                    if (!full && Now - _lastMove <= 15) break;
                    var why = full ? "replayed" : "end of the replay";
                    if (!File.Exists(ReplayFile(_playing + 1)))
                    {
                        Finish(why);
                        break;
                    }

                    // another battle in the same launch: what the first one left behind is the question
                    Plugin.Note($"checksums: replay {_playing} done at tick {_tick}: {why}; back to the menu for the next");
                    Close(why);
                    _playing++;
                    _speedStep = -1;
                    _taskSeen = false;
                    _menuSince = -1;
                    _step = Step.Menu;
                    _since = Now;
                    _task = ServiceLocator.GetService<KingArt.Application.ILoadingManager>().BackToMainMenu("MainMenu", new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>(0));
                    break;
            }
        }

        /// <summary>The start screen or the main menu is up and nothing loads (also asked by LobbyProbe).</summary>
        internal static bool MenuReady()
        {
            try
            {
                var id = ServiceLocator.GetService<KingArt.Ui.Public.Services.IUiStateMachine>().CurrentStateId;
                return (id == "IIS" || id == "MainMenu")
                       && ServiceLocator.GetService<KingArt.GameCore.ApplicationState.IApplicationStateHandler>().CurrentState == KingArt.GameCore.ApplicationState.ApplicationState.MainMenu
                       && ServiceLocator.GetService<KingArt.GameCore.ApplicationSequences.IApplicationSequenceService>().IsDone;
            }
            catch
            {
                return false;   // services not there yet
            }
        }

        /// <summary>The Army Painter's scene: the menu starts to load it by itself, seconds after it is on screen.</summary>
        const string MenuScene = "AP_Highland_master";
        static string _scenes;
        static float _menuSince = -1;

        /// <summary>
        /// The menu has loaded all its scenes, the Army Painter's too. A battle started before that can kill the game:
        /// UnloadScenesTask calls SceneManager.UnloadSceneAsync for every scene, gets null for one that is still loading
        /// and reads from it (seen in a core dump, with this scene). It is not in the list before its load has begun, so
        /// "nothing loads" is not enough; without it the battle starts after 40 s.
        /// </summary>
        static bool ScenesLoaded()
        {
            if (_menuSince < 0) _menuSince = Now;
            bool all = true, painter = false;
            var now = new StringBuilder();
            for (int i = 0; i < UnityEngine.SceneManagement.SceneManager.sceneCount; i++)
            {
                var s = UnityEngine.SceneManagement.SceneManager.GetSceneAt(i);
                bool loaded = s.isLoaded;
                all &= loaded;
                painter |= s.name == MenuScene;
                now.Append(i == 0 ? "" : ", ").Append(s.name).Append(loaded ? "" : " (loading)");
            }

            var text = now.ToString();
            if (text != _scenes)
            {
                _scenes = text;
                Plugin.Note("checksums: scenes in the menu: " + text);
            }

            return all && (painter || Now - _menuSince > 40);
        }

        /// <summary>Loading goes one step per frame: no frame cap.</summary>
        static void Uncap()
        {
            if (UnityEngine.QualitySettings.vSyncCount != 0) UnityEngine.QualitySettings.vSyncCount = 0;
            if (UnityEngine.Application.targetFrameRate != -1) UnityEngine.Application.targetFrameRate = -1;
        }

        static int _speedStep = -1;

        static void KeepSpeed()
        {
            var scale = ServiceLocator.GetService<KingArt.TimeScale.ITimeScaleManager>();
            if (_speedStep < 0)
            {
                var all = scale.PossibleTimeScales;
                _speedStep = 0;
                for (int i = 1; i < all.Length; i++)
                    if (Math.Abs(all[i] - Speed) < Math.Abs(all[_speedStep] - Speed)) _speedStep = i;
                Plugin.Note($"checksums: replay speed {all[_speedStep]}");
            }

            if (scale.CurrentTimeIndex != _speedStep) scale.SetTimeIndex(_speedStep);
        }

        /// <summary>Close the file and ask AutoPlay (the test driver) to close the game.</summary>
        static void Finish(string why)
        {
            _step = Step.Done;
            Plugin.Note($"checksums: done at tick {_tick}: {why}");
            if (_out == null && _battles == 0) Open();   // a run without a battle leaves a file that says so
            Close(why);
            try
            {
                var cmd = Path.Combine(BepInEx.Paths.BepInExRootPath, "autoplay", "cmd");
                if (Directory.Exists(cmd)) File.WriteAllText(Path.Combine(cmd, "checksums.txt"), "quit\n");
            }
            catch (Exception e)
            {
                Plugin.Note("checksums: could not ask for the end of the game: " + e.Message);
            }
        }
    }
}
