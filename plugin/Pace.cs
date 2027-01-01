using System;
using System.IO;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] Pace, set by tools/boxmatch.sh for scripted runs): an unattended battle takes no longer than its script. Normal speed only
    /// while something is filmed or a tooltip is read, the run's own speed for the rest, and the game is closed once every order is given and
    /// every scene filmed, Grace seconds of game time later. AutoPlay (dow4-mods) does both, asked through its command folder.
    /// </summary>
    internal static class Pace
    {
        internal static bool On;
        internal static float Grace = 20f;
        static string _asked = "";
        static float _askedAt, _doneSince = -1f;
        static int _doneTick;
        static bool _quit;

        static void Ask(string line)
        {
            var dir = Path.Combine(BepInEx.Paths.BepInExRootPath, "autoplay", "cmd");
            var file = Path.Combine(dir, $"pace_{DateTime.Now.Ticks}");
            File.WriteAllText(file + ".new", line);
            File.Move(file + ".new", file + ".txt");
        }

        /// <summary>Films start at normal speed. An AutoPlay that does not know the command is not waited for longer than 3 s.</summary>
        internal static bool Ready => !On || (_asked == "normal" && (UnityEngine.Time.timeScale <= 1.01f && Now - _askedAt > 0.5f || Now - _askedAt > 3f));

        static float Now => UnityEngine.Time.realtimeSinceStartup;

        /// <summary>Main thread, every frame of a battle.</summary>
        internal static void Tick()
        {
            if (!On || _quit) return;
            try
            {
                var want = UnitFilm.Filming || StageFilm.Busy || TipTour.Busy || EffectTest.Busy || Smoke.Measuring || UnitFilm.ScreenFilming || TurnWatch.Busy ? "normal" : "fast";
                if (want != _asked && (want == "normal" || Now - _askedAt > 1f))
                {
                    Ask("pace " + want);
                    _asked = want;
                    _askedAt = Now;
                }

                bool done = PlayerOrders.Done && !StageFilm.Busy && UnitFilm.Done && SelectShots.Done;
                if (!done)
                {
                    _doneSince = -1f;
                    return;
                }

                if (_doneSince < 0f)
                {
                    _doneSince = Now;
                    _doneTick = PlayerOrders.TickNow;
                    Plugin.Note($"pace: the script is through at tick {_doneTick}");
                }

                // pictures are written at the end of a frame, films by threads of their own
                float grace = PlayerOrders.On ? Grace : 0f;
                if (Now - _doneSince < 2f || (PlayerOrders.TickNow - _doneTick) / 16f < grace) return;
                _quit = true;
                Plugin.Note("pace: asking AutoPlay to close the game");
                Ask("quit");
            }
            catch (Exception e)
            {
                _quit = true;
                Plugin.Note("pace: off: " + e.Message);
            }
        }
    }
}
