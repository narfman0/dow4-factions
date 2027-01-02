using System;
using System.Collections.Generic;
using System.Threading;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.GameCore;

namespace DoW4Factions
{
    /// <summary>
    /// Online battles only: a part of ours that fails inside the simulation ends the match, with a message that names it. Our hooks catch
    /// their own errors and let the battle go on, which is right for one player alone; online the simulation of this PC is then most
    /// likely not that of the others any more, and the game would only report a connection error some time later.
    ///
    /// Every managed exception is seen here when it is thrown, caught or not. It counts when it was thrown while this thread computed a
    /// tick, executed a command or set the battle up, and when code of ours was on the way. Drawing, sound and texts do not count.
    /// In 45 recorded pack battles nothing of the kind happened, two checks while the battle is set up apart (Expected).
    /// </summary>
    internal static class FaultWatch
    {
        /// <summary>[Test] FailAt: a part of ours fails on purpose at this tick; -1 = at the very end of the battle's setup.</summary>
        internal static int FailAt;

        /// <summary>Places that try something out and are ready for the exception.</summary>
        static readonly HashSet<string> Expected = new HashSet<string>(StringComparer.Ordinal) { "Graph.Index", "Ai.Canary" };
        /// <summary>They read the simulation, for a log or (Combat) for the animations; it does not hear of them.</summary>
        static readonly HashSet<string> Readers = new HashSet<string>(StringComparer.Ordinal) { "Determinism", "OrderLog", "SimRead", "FaultWatch", "Combat", "Fingerprint" };

        static bool _installed;
        static volatile bool _armed;
        static volatile string _fault;
        static bool _told;
        static float _since;
        [ThreadStatic] static int _inside;
        [ThreadStatic] static bool _busy;

        /// <summary>From Game.SetupBattle of an online battle with packs (main thread). The hooks are only made then: battles of one player never have them.</summary>
        internal static void Arm()
        {
            _fault = null;
            _told = false;
            _since = -1f;
            if (!_installed)
            {
                _installed = true;
                var h = new Harmony(Plugin.Id + ".faults");
                foreach (var m in new[] { "ComputeTick", "ProcessCommand" })
                    try
                    {
                        h.Patch(AccessTools.Method(typeof(Battle), m), new HarmonyMethod(typeof(FaultWatch), m == "ComputeTick" ? nameof(Tick) : nameof(Enter)), new HarmonyMethod(typeof(FaultWatch), nameof(Leave)));
                    }
                    catch (Exception e)
                    {
                        Plugin.Note($"could not hook Battle.{m} (faults): {e.Message}");
                    }

                AppDomain.CurrentDomain.FirstChanceException += Thrown;
            }

            _armed = true;
            _inside = 1;   // the setup itself, until SetupDone
            Plugin.Note("faults: a part of ours that fails in this battle ends the match");
        }

        /// <summary>Game.SetupBattle postfix: the game has made the battle, with our data and through our hooks.</summary>
        internal static void SetupDone()
        {
            if (FailAt < 0 && _armed) FaultTest.Fail();
            _inside = 0;
        }

        internal static void Disarm() => _armed = false;

        public static void Tick(int __0, out bool __state)
        {
            __state = _inside != 0;
            _inside = 1;
            if (FailAt > 0 && __0 == FailAt && _armed) FaultTest.Fail();
        }

        /// <summary>A command may be executed inside a tick: the end of the inner one is not the end of the tick.</summary>
        public static void Enter(out bool __state)
        {
            __state = _inside != 0;
            _inside = 1;
        }

        public static void Leave(bool __state)
        {
            if (!__state) _inside = 0;
        }

        static void Thrown(object sender, System.Runtime.ExceptionServices.FirstChanceExceptionEventArgs a)
        {
            if (!_armed || _busy || _inside == 0 || _fault != null) return;
            _busy = true;
            try
            {
                foreach (var f in new System.Diagnostics.StackTrace(1, false).GetFrames())
                {
                    var m = f.GetMethod();
                    var t = m?.DeclaringType;
                    if (t == null || t.Assembly != typeof(FaultWatch).Assembly) continue;
                    while (t.DeclaringType != null) t = t.DeclaringType;   // a lambda belongs to the class it is written in
                    var where = t.Name + "." + m.Name;
                    if (Readers.Contains(t.Name) || Expected.Contains(where)) return;
                    _fault = $"{where} ({a.Exception.GetType().Name})";
                    Plugin.Note($"faults: {where} failed: {a.Exception}");
                    Determinism.Fault(_fault);
                    return;
                }
            }
            catch
            {
                // never break the game over the watch itself
            }
            finally
            {
                _busy = false;
            }
        }

        /// <summary>Main thread, every frame of a battle.</summary>
        internal static void Drain()
        {
            if (_fault == null || _told || !_armed) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            var loading = ServiceLocator.GetService<KingArt.Application.ILoadingManager>();
            // not out of the middle of loading
            if (loading.IsLoading)
            {
                _since = -1f;
                return;
            }

            if (_since < 0f) _since = now;
            if (now - _since < 1f) return;
            _told = true;
            Plugin.Note("faults: LEAVES THE MATCH");
            Online.Tell(Say.T("The match was ended"), Say.T("A part of the DoW4 Factions plugin failed on this PC: {0}.\n\nFrom then on the match would have gone wrong here without anybody noticing. " +
                                              "Please send the file BepInEx/plugins/DoW4Factions/debug/factions.log to the author.", _fault), true);
            loading.BackToMainMenu("MainMenu", new Il2CppInterop.Runtime.InteropTypes.Arrays.Il2CppReferenceArray<KingArt.Ui.Public.States.IStatePayload>(0));
        }
    }

    /// <summary>[Test] FailAt: fails the way a hook does, caught by itself.</summary>
    internal static class FaultTest
    {
        internal static void Fail()
        {
            try
            {
                throw new InvalidOperationException("on purpose ([Test] FailAt)");
            }
            catch (InvalidOperationException e)
            {
                Plugin.Note("fault test: " + e.Message);
            }
        }
    }
}
