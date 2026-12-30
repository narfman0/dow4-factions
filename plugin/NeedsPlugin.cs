using System;
using System.Collections.Generic;
using System.IO;
using Assets.Code;
using Assets.Code.GameSetup;
using KingArt.GameCore;
using KingArt.Ui.Public.PopUpViewModels;
using KingArt.Ui.Public.Services;

namespace DoW4Factions
{
    /// <summary>
    /// A pack that comes without the plugin (the Nexus downloads) says which plugin version it was packed with: needs-plugin.txt, written by
    /// tools/package_pack.py. With an older plugin the pack still loads; the log and, once, a popup in the lobby say what to update.
    /// Not part of pack.json: the online codes and checksums are made from a pack's *.json files.
    /// </summary>
    internal static class NeedsPlugin
    {
        internal const string FileName = "needs-plugin.txt";
        static readonly List<string> Behind = new List<string>();
        static float _since = -1f, _next;
        static bool _done;

        /// <summary>Is version <paramref name="have"/> older than <paramref name="needs"/>? Text that is no version never counts as newer.</summary>
        internal static bool Older(string have, string needs) =>
            Version.TryParse(have, out var h) && Version.TryParse(needs, out var n) && h < n;

        /// <summary>At load, for each pack.</summary>
        internal static void Check(Pack p)
        {
            var f = Path.Combine(p.Dir, FileName);
            if (!File.Exists(f)) return;
            var needs = File.ReadAllText(f).Trim();
            if (!Older(Plugin.Version, needs)) return;
            Behind.Add($"{p.Name} (needs {needs})");
            Plugin.Note($"pack {p.Id}: made for plugin {needs} or newer, this is {Plugin.Version}: update DoW4 Factions");
        }

        /// <summary>Main thread, in the menus: one popup, the first time a lobby is open.</summary>
        internal static void Tick()
        {
            if (_done || Behind.Count == 0 || Lobby.CurrentGame != null) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (now < _next) return;
            _next = now + 0.25f;
            try
            {
                if (ServiceLocator.GetService<GameSetupService>()?.CurrentSetup == null)
                {
                    _since = -1f;
                    return;
                }

                if (_since < 0f) _since = now;
                if (now - _since < 1f) return;
                var ui = ServiceLocator.GetService<IPopUpManager>();
                if (ui == null || ui.HasOpenPopUp()) return;
                _done = true;
                var payload = new PopUpPayload("Update DoW4 Factions", $"These factions were made for a newer version of the DoW4 Factions plugin than yours ({Plugin.Version}):\n\n" +
                                                                       string.Join("\n", Behind) + "\n\nThey may be missing features or misbehave. Please update the plugin and restart the game.", null);
                ui.Show<BasePopUpViewModel>(new KingArt.Ui.Public.States.IStatePayload(payload.Pointer), false, null);
                Plugin.Note("needs-plugin: popup shown");
            }
            catch (Exception e)
            {
                _done = true;
                Plugin.Note("needs-plugin: " + e);
            }
        }
    }
}
