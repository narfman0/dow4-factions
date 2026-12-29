using System;
using System.Collections.Generic;
using System.IO;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Factions;
using KingArt.Entities;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] SelectShots = "id prefix,..."): selects the local player's first unit or building of each id as soon as it has
    /// one, and saves the game's own screen: debug/select_&lt;id&gt;.png. For what only a selection shows: the build menu of a
    /// building, the unit panel, the card in the unit bar.
    /// </summary>
    internal static class SelectShots
    {
        internal static readonly List<string> Wanted = new List<string>();
        static string _selected;
        static float _t, _next;

        internal static void Tick(float dt)
        {
            if (Wanted.Count == 0 && _selected == null) return;
            _t += dt;
            if (_t < _next) return;
            _next = _t + 3f;
            try
            {
                if (_selected != null)
                {
                    ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, "select_" + _selected + ".png"));
                    _selected = null;
                    return;
                }

                var es = PuppetFactory.Instance.EntityService;
                foreach (var kind in new[] { EntityType.Unit, EntityType.Structure })
                {
                    var ids = es.GetBattleSlotEntities((BattleSlotId)Lobby.LocalSlot, new Il2CppSystem.Nullable<EntityType>(kind));
                    if (ids == null) continue;
                    for (int i = 0; i < ids.Count; i++)
                    {
                        var id = es.GetEntityIdentifier(ids[i]);
                        var want = id == null ? null : Wanted.Find(w => id.StartsWith(w, StringComparison.Ordinal));
                        if (want == null) continue;
                        KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(ids[i], true);
                        Wanted.Remove(want);
                        _selected = want;
                        Plugin.Note($"select shots: {id} #{ids[i]}");
                        return;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Note("select shots: " + e.Message);   // the first seconds of a battle: asked again
            }
        }
    }
}
