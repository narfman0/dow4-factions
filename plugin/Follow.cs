using System;
using System.Collections.Generic;
using KingArt.BattleLib.Entities;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test camera for a whole match (config [Test] Follow=&lt;pack id&gt;, FollowEvery seconds): the game's own camera
    /// is taken to the pack's army, and every fifth look to its base, so the test run's screenshots show the pack
    /// and the game makes puppets (and so overlays) for its units; left alone the camera stays where the match
    /// started and the screenshots show empty ground.
    /// Where the army is comes from the simulation, not from the scene (the game only makes puppets for what its
    /// camera sees): EntityService.GetBattleSlotEntities for the slot's models and vehicles, SpatialService
    /// .TryGetFloorPosition for each; the army is the largest group within ClusterRadius of one of them. If those
    /// services cannot be asked, the puppets that are in the scene are used instead (said once in the log).
    /// </summary>
    internal static class Follow
    {
        internal static string PackId = "";
        internal static float Every = 10f;
        const float ClusterRadius = 35f;
        const float PullBack = 26f;   // the camera's focus point sits above the floor (as in the showcase tour)
        const float StartAfter = 15f; // seconds of battle before the first look
        static float _t, _next = StartAfter, _fixAt = -1f, _aimX, _aimY, _wantX, _wantY, _floor = 5f;
        static int _looks;
        static bool _simFailed, _moveFailed;
        static int _simRefused;
        static string _last = "";

        internal static bool On => PackId.Length > 0;

        public static void Tick(float dt)
        {
            if (!On || Lobby.CurrentGame == null || SyncFilm.Busy) return;
            _t += dt;
            if (_fixAt > 0f && _t >= _fixAt)
            {
                _fixAt = -1f;
                Fix();
            }

            if (_t < _next) return;
            _next = _t + Math.Max(3f, Every);
            try
            {
                var pack = Packs.ById(PackId);
                if (pack == null || pack.Slots.Count == 0) return;
                int slot = int.MaxValue;
                foreach (var s in pack.Slots) slot = Math.Min(slot, s);
                var units = new List<Vector3>();
                var structs = new List<(Vector3 pos, string id)>();
                string source = Gather(slot, units, structs);
                // the base: the headquarters, else the middle of the slot's structures
                bool haveBase = false;
                Vector3 home = default;
                string homeName = "";
                foreach (var (pos, id) in structs)
                {
                    if (id == null || id.IndexOf("_hq", StringComparison.Ordinal) < 0) continue;
                    home = pos;
                    homeName = id;
                    haveBase = true;
                    break;
                }

                if (!haveBase && structs.Count > 0)
                {
                    foreach (var (pos, _) in structs) home += pos;
                    home /= structs.Count;
                    homeName = structs.Count + " structures";
                    haveBase = true;
                }

                // the army: the model with the most of the slot's models around it, and the middle of those
                int bestN = 0;
                Vector3 army = default;
                for (int i = 0; i < units.Count; i++)
                {
                    int n = 0;
                    Vector3 sum = default;
                    for (int j = 0; j < units.Count; j++)
                    {
                        var d = units[j] - units[i];
                        if (d.x * d.x + d.z * d.z > ClusterRadius * ClusterRadius) continue;
                        n++;
                        sum += units[j];
                    }

                    if (n <= bestN) continue;
                    bestN = n;
                    army = sum / n;
                }

                bool toBase = haveBase && (bestN == 0 || _looks % 5 == 2);
                if (!toBase && bestN == 0)
                {
                    Say($"follow {pack.Id}: slot {slot} has no models, vehicles or structures to look at ({source})");
                    return;
                }

                var at = toBase ? home : army;
                _looks++;
                if (!Aim(at.x, -at.z, at.y)) return;
                Say($"follow {pack.Id}: look {_looks}, camera to its {(toBase ? "base (" + homeName + ")" : $"army ({bestN} of {units.Count} models within {ClusterRadius:0} m)")} at map {at.x:0},{-at.z:0} ({source})", true);
            }
            catch (Exception e)
            {
                Say("follow: " + e.Message);
            }
        }

        static void Say(string line, bool always = false)
        {
            // the same complaint every ten seconds says nothing new
            if (!always && line == _last) return;
            _last = line;
            Plugin.Note(line);
        }

        /// <summary>World positions of the slot's models and vehicles, and of its structures with their identifiers.
        /// Returns where they came from.</summary>
        static string Gather(int slot, List<Vector3> units, List<(Vector3 pos, string id)> structs)
        {
            if (!_simFailed)
            {
                try
                {
                    var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
                    var sp = es.SpatialService;
                    var bs = (KingArt.BattleLib.Factions.BattleSlotId)slot;
                    foreach (var kind in new[] { EntityType.Model, EntityType.Vehicle })
                    {
                        var ids = es.GetBattleSlotEntities(bs, new Il2CppSystem.Nullable<EntityType>(kind));
                        if (ids == null) continue;
                        for (int i = 0; i < ids.Count; i++)
                            if (sp.TryGetFloorPosition(ids[i], out var pos)) units.Add(pos);
                    }

                    foreach (var kind in new[] { EntityType.Structure, EntityType.ManableStructure })
                    {
                        var ids = es.GetBattleSlotEntities(bs, new Il2CppSystem.Nullable<EntityType>(kind));
                        if (ids == null) continue;
                        for (int i = 0; i < ids.Count; i++)
                            if (sp.TryGetFloorPosition(ids[i], out var pos)) structs.Add((pos, es.GetEntityIdentifier(ids[i])));
                    }

                    return "positions from the simulation";
                }
                catch (Exception e)
                {
                    // early in a battle the view's system actors are not ready yet: ask again at the next looks, and
                    // only give the simulation up when it has refused for two minutes
                    units.Clear();
                    structs.Clear();
                    if (++_simRefused >= 12)
                    {
                        _simFailed = true;
                        Plugin.Note("follow: the simulation's positions cannot be asked for (" + e.Message + "); the puppets in the scene are used, which are only those near the camera");
                    }
                    else if (_simRefused == 1) Plugin.Note("follow: the simulation's positions are not there yet (" + e.Message + "); puppets in the scene until they are");
                }
            }

            foreach (var e in UnityEngine.Object.FindObjectsByType<KingArt.Entities.Components.EntityInfoComponent>(FindObjectsInactive.Exclude, FindObjectsSortMode.None))
            {
                if (e.EntityId < 0 || Overlay.SlotOf(e.EntityId) != slot) continue;
                var id = e.Identifier;
                var pos = e.transform.position;
                // puppets waiting in the pool are parked a hundred thousand kilometres out
                if (Math.Abs(pos.x) > 5000f || Math.Abs(pos.z) > 5000f) continue;
                if (id != null && (id.StartsWith("bdg_", StringComparison.Ordinal) || id.StartsWith("RuntimeEntityId", StringComparison.Ordinal))) structs.Add((pos, id));
                else units.Add(pos);
            }

            return "positions of the puppets in the scene";
        }

        /// <summary>Send the game's camera so that a map position comes to the middle of the screen (pulled back
        /// along the viewing direction, checked and corrected once a moment later).</summary>
        static bool Aim(float mx, float my, float floor)
        {
            float bx = 0f, by = 0f;
            var cam = Camera.main;
            if (cam != null)
            {
                var f = cam.transform.forward;
                float len = (float)Math.Sqrt(f.x * f.x + f.z * f.z);
                if (len > 0.01f)
                {
                    bx = PullBack * f.x / len;
                    by = -PullBack * f.z / len; // the camera's forward is a world direction: map y runs against world z
                }
            }

            _wantX = mx;
            _wantY = my;
            _floor = floor;
            _aimX = mx - bx;
            _aimY = my - by;
            if (!SpawnTest.Look(_aimX, _aimY))
            {
                if (!_moveFailed) Plugin.Note("follow: the game's camera did not take the position (tried again at the next look)");
                _moveFailed = true;
                return false;
            }

            _fixAt = _t + 0.8f;
            return true;
        }

        static void Fix()
        {
            var cam = Camera.main;
            if (cam == null) return;
            var o = cam.transform.position;
            var f = cam.transform.forward;
            if (f.y > -0.05f) return;
            float t = (_floor - o.y) / f.y;
            float cx = o.x + f.x * t, cy = -(o.z + f.z * t);
            float dx = _wantX - cx, dy = _wantY - cy;
            float off = (float)Math.Sqrt(dx * dx + dy * dy);
            if (off < 8f) return;
            _aimX += dx;
            _aimY += dy;
            SpawnTest.Look(_aimX, _aimY);
            if (_looks <= 6) Plugin.Note($"follow: the screen's middle was {off:0} m from the place asked for (at map {cx:0},{cy:0}); camera moved by {dx:0},{dy:0}");
        }
    }
}
