using System;
using System.Collections.Generic;
using KingArt.BattleLib.Factions;

namespace DoW4Factions
{
    /// <summary>
    /// Test helper: spawn units for a slot a few seconds into a battle (config [Test] Spawn*).
    /// Showcase=&lt;pack id&gt; fills the lists itself: for the slot playing that pack, the pack's commanders, one unit per
    /// pack model and every building twin, near slot 1's start, so the photo camera (Overlay.Photo) can take each.
    /// </summary>
    internal static class SpawnTest
    {
        /// <summary>Pack id whose whole roster is spawned and photographed ("" = off).</summary>
        internal static string Showcase = "";
        /// <summary>"units" or "buildings" to spawn only those ("" = both).</summary>
        internal static string ShowcaseOnly = "";
        /// <summary>Every unit twin that has a pack model, not one per model.</summary>
        internal static bool ShowcaseAll;
        /// <summary>Twins whose id contains one of these are never spawned (Last Stand, campaign and dummy variants).</summary>
        internal static string[] ShowcaseSkip = Array.Empty<string>();
        internal static bool ShowcaseOn => Showcase.Length > 0;
        static Pack _showPack;
        static float _nextReport;
        static int _reports;
        internal static string[] Units = Array.Empty<string>();
        internal static string[] Structures = Array.Empty<string>();
        internal static float StructX, StructY, StructGap = 32f;
        internal static List<(float x, float y)> StructPositions = new List<(float, float)>();
        internal static List<(float x, float y)> UnitPositions = new List<(float, float)>();
        internal static int Slot = 1;
        internal static float At = 30f, X, Y;
        internal static string[] Enemies = Array.Empty<string>();
        internal static int EnemySlot = 4;
        internal static float EnemyAt = 20f, EnemyX, EnemyY;
        static float _t;
        static bool _done, _enemies;

        public static void Reset()
        {
            _t = 0f;
            _done = false;
            _enemies = false;
            _census = false;
            _showPack = null;
            _reports = 0;
            _live = false;
            _wait = 0f;
            _hooked0 = Overlay.Hooked;
            // positions the showcase worked out for the last battle's map
            if (_ringUnits) UnitPositions.Clear();
            if (_ringStructs) StructPositions.Clear();
            _ringUnits = _ringStructs = false;
        }

        static bool _ringUnits, _ringStructs, _live;
        static float _wait;
        static int _hooked0;

        /// <summary>ShowcaseSkip words: anywhere in the id, or at its end when the word ends in '$'.</summary>
        static bool Skipped(string id)
        {
            foreach (var w in ShowcaseSkip)
            {
                if (w.Length == 0) continue;
                if (w[w.Length - 1] == '$')
                {
                    if (id.EndsWith(w.Substring(0, w.Length - 1), StringComparison.OrdinalIgnoreCase)) return true;
                }
                else if (id.IndexOf(w, StringComparison.OrdinalIgnoreCase) >= 0) return true;
            }

            return false;
        }

        /// <summary>The pack model a unit twin is drawn with: by its models' identifiers, else by its unit id.</summary>
        static string ModelOfUnit(Pack p, string donor, string twin)
        {
            try
            {
                if (KingArt.Data.UnitData.TryGetData(twin, out var u) && u != null)
                {
                    if (u.Models != null)
                        for (int i = 0; i < u.Models.Count; i++)
                        {
                            var n = p.Map.ModelNameFor(u.Models[i]?.Model?._identifier);
                            if (n != null) return n;
                        }

                    if (u.Vehicles != null)
                        for (int i = 0; i < u.Vehicles.Count; i++)
                        {
                            var n = p.Map.ModelNameFor(u.Vehicles[i]?.Vehicle?._identifier);
                            if (n != null) return n;
                        }
                }
            }
            catch
            {
            }

            foreach (var id in new[] { donor, twin })
            {
                if (id == null || !id.StartsWith("unit_", StringComparison.Ordinal)) continue;
                var n = p.Map.ModelNameFor(id.Substring(5));
                if (n != null) return n;
            }

            return null;
        }

        /// <summary>Slot 1's headquarters (map x, y), else the point the game camera looks at.</summary>
        static bool StartOfSlot1(out float x, out float y)
        {
            x = y = 0f;
            try
            {
                foreach (var e in UnityEngine.Object.FindObjectsByType<KingArt.Entities.Components.EntityInfoComponent>(UnityEngine.FindObjectsInactive.Exclude, UnityEngine.FindObjectsSortMode.None))
                {
                    var id = e.Identifier;
                    if (id == null || !id.StartsWith("bdg_", StringComparison.Ordinal) || id.IndexOf("_hq", StringComparison.Ordinal) < 0 || e.EntityId < 0) continue;
                    if (Overlay.SlotOf(e.EntityId) != 1) continue;
                    var pos = e.transform.position;
                    x = pos.x;
                    y = pos.z;
                    return true;
                }

                var cam = UnityEngine.Camera.main;
                if (cam != null)
                {
                    var o = cam.transform.position;
                    var d = cam.transform.forward;
                    if (d.y < -0.05f)
                    {
                        float t = -o.y / d.y;
                        x = o.x + d.x * t;
                        y = o.z + d.z * t;
                        return true;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Note("showcase: looking for slot 1's start failed: " + e.Message);
            }

            return false;
        }

        /// <summary>n positions on rings around a centre, first ring at radius r0, neighbours about gap apart.</summary>
        static void Rings(List<(float x, float y)> into, int n, float cx, float cy, float r0, float gap)
        {
            float r = r0;
            while (into.Count < n)
            {
                int per = Math.Max(4, (int)(2 * Math.PI * r / gap));
                for (int i = 0; i < per && into.Count < n; i++)
                {
                    double a = 2 * Math.PI * i / per;
                    into.Add((cx + r * (float)Math.Cos(a), cy + r * (float)Math.Sin(a)));
                }

                r += gap;
            }
        }

        /// <summary>Showcase: the unit and structure lists of the pack, for the slot that plays it.</summary>
        static bool BuildShowcase()
        {
            var p = Packs.ById(Showcase);
            if (p == null)
            {
                Plugin.Note($"showcase: no pack '{Showcase}'");
                return false;
            }

            if (p.Slots.Count == 0)
            {
                Plugin.Note($"showcase {p.Id}: no slot plays it in this battle (pick it in the lobby, or LobbySlots / Slots)");
                return false;
            }

            int local = Lobby.LocalSlot;
            Slot = int.MaxValue;
            foreach (var sl in p.Slots)
                if (sl == local || (Slot != local && sl < Slot)) Slot = sl;
            _showPack = p;

            var units = new List<string>();
            var covered = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            var notes = new List<string>();
            if (ShowcaseOnly != "buildings")
            {
                // commanders first
                foreach (var h in p.Heroes)
                {
                    var id = p.ToTwin.TryGetValue(h.Donor, out var t) ? t : h.Id;
                    if (!KingArt.Data.UnitData.TryGetData(id, out _))
                    {
                        notes.Add($"commander {h.Id}: no unit {id}");
                        continue;
                    }

                    if (units.Contains(id)) continue;
                    units.Add(id);
                    var m = ModelOfUnit(p, h.Donor, id);
                    if (m != null) covered.Add(m);
                    else notes.Add($"commander {id}: no pack model");
                }

                // then the best unit of every model: a *_default id before others, shorter ids first
                var byModel = new SortedDictionary<string, List<(string donor, string twin)>>(StringComparer.Ordinal);
                foreach (var (donor, twin) in p.TwinUnits)
                {
                    if (!twin.StartsWith("unit_", StringComparison.Ordinal) || Skipped(donor) || Skipped(twin)) continue;
                    var m = ModelOfUnit(p, donor, twin);
                    if (m == null) continue;
                    if (!byModel.TryGetValue(m, out var l)) byModel[m] = l = new List<(string, string)>();
                    l.Add((donor, twin));
                }

                int Rank((string donor, string twin) c) => (c.donor.EndsWith("_default", StringComparison.Ordinal) ? 0 : 1000) + c.donor.Length;
                foreach (var kv in byModel)
                {
                    kv.Value.Sort((a, b) =>
                    {
                        int r = Rank(a).CompareTo(Rank(b));
                        return r != 0 ? r : string.CompareOrdinal(a.donor, b.donor);
                    });
                    if (ShowcaseAll)
                    {
                        foreach (var c in kv.Value)
                            if (!units.Contains(c.twin)) units.Add(c.twin);
                    }
                    else if (!covered.Contains(kv.Key) && !units.Contains(kv.Value[0].twin)) units.Add(kv.Value[0].twin);

                    covered.Add(kv.Key);
                }
            }

            var structs = new List<string>();
            if (ShowcaseOnly != "units")
            {
                // positions go first to one building of every pack model, then to the other buildings drawn with
                // those models (upgrade stages), then to the ones that keep the donor's look
                var all = new List<string>();
                foreach (var (donor, twin) in p.TwinStructures)
                    if (!Skipped(donor) && !Skipped(twin)) all.Add(twin);
                all.Sort(StringComparer.Ordinal);
                var again = new List<string>();
                var without = new List<string>();
                var firstOf = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
                foreach (var twin in all)
                {
                    var m = p.Map.ModelNameFor(twin);
                    if (m == null) without.Add(twin);
                    else if (firstOf.Add(m))
                    {
                        structs.Add(twin);
                        covered.Add(m);
                    }
                    else again.Add(twin);
                }

                structs.AddRange(again);
                structs.AddRange(without);
                if (StructPositions.Count > 0 && structs.Count > StructPositions.Count)
                {
                    notes.Add($"{structs.Count - StructPositions.Count} buildings left out, no position for them: {string.Join(" ", structs.GetRange(StructPositions.Count, structs.Count - StructPositions.Count))}");
                    structs.RemoveRange(StructPositions.Count, structs.Count - StructPositions.Count);
                }
            }

            if (UnitPositions.Count > 0 && units.Count > UnitPositions.Count)
            {
                notes.Add($"{units.Count - UnitPositions.Count} units left out, no position for them: {string.Join(" ", units.GetRange(UnitPositions.Count, units.Count - UnitPositions.Count))}");
                units.RemoveRange(UnitPositions.Count, units.Count - UnitPositions.Count);
            }

            // no positions given: rings around slot 1's start (buildings outside, units inside)
            if ((structs.Count > 0 && StructPositions.Count == 0) || (units.Count > 0 && UnitPositions.Count == 0))
            {
                if (!StartOfSlot1(out var cx, out var cy))
                {
                    Plugin.Note($"showcase {p.Id}: slot 1's start not found and no StructPositions/UnitPositions given: nothing spawned");
                    return false;
                }

                if (UnitPositions.Count == 0)
                {
                    Rings(UnitPositions, units.Count, cx, cy, 34f, 14f);
                    _ringUnits = true;
                }

                if (StructPositions.Count == 0)
                {
                    Rings(StructPositions, structs.Count, cx, cy, 34f + 14f * (1 + units.Count / 12) + 30f, 36f);
                    _ringStructs = true;
                }

                Plugin.Note($"showcase {p.Id}: positions on rings around {cx:0},{cy:0} (not checked against the map: give StructPositions/UnitPositions for clear spots)");
            }

            Units = units.ToArray();
            Structures = structs.ToArray();
            var unmodelled = new List<string>();
            foreach (var m in p.Map.Models.Keys)
                if (!covered.Contains(m)) unmodelled.Add(m);
            Plugin.Note($"showcase {p.Id}: slot {Slot}, {Units.Length} units [{string.Join(" ", Units)}], {Structures.Length} buildings [{string.Join(" ", Structures)}]");
            if (unmodelled.Count > 0) Plugin.Note($"showcase {p.Id}: pack models no spawned unit or building uses: {string.Join(" ", unmodelled)}");
            if (p.Map.Absent > 0) Plugin.Note($"showcase {p.Id}: {p.Map.Absent} models of mapping.json have no file in models/ (those units keep the donor look and are not spawned for it)");
            foreach (var n in notes) Plugin.Note($"showcase {p.Id}: {n}");
            return true;
        }

        /// <summary>Every unit-like EntityInfoComponent in the scene: identifier, slot, components, parents.</summary>
        static void SceneCensus()
        {
            try
            {
                var infos = UnityEngine.Object.FindObjectsByType<KingArt.Entities.Components.EntityInfoComponent>(UnityEngine.FindObjectsInactive.Exclude, UnityEngine.FindObjectsSortMode.None);
                var seen = new HashSet<string>();
                int slot1 = 0;
                foreach (var e in infos)
                {
                    var id = e.Identifier ?? "?";
                    if (id.StartsWith("bdg_") || id.Length < 2) continue;
                    int slot = -99;
                    try
                    {
                        slot = (int)KingArt.Entities.PuppetFactory.Instance.EntityService.GetBattleSlotId(e.EntityId);
                    }
                    catch
                    {
                    }

                    if (slot != Slot) continue;
                    slot1++;
                    if (!seen.Add(id)) continue;
                    var go = e.gameObject;
                    var names = new List<string>();
                    foreach (var c in go.GetComponents<UnityEngine.Component>()) names.Add(c.GetIl2CppType().Name);
                    var chain = new List<string>();
                    var t = go.transform;
                    while (t != null && chain.Count < 4)
                    {
                        chain.Add(t.name);
                        t = t.parent;
                    }

                    int smr = go.GetComponentsInChildren<UnityEngine.SkinnedMeshRenderer>(true).Length;
                    int mr = go.GetComponentsInChildren<UnityEngine.MeshRenderer>(true).Length;
                    Plugin.Note($"scene: {id} entity {e.EntityId} smr {smr} mr {mr} comps [{string.Join(",", names)}] chain [{string.Join(" < ", chain)}]");
                }

                Plugin.Note($"scene census: {infos.Length} infos, {slot1} for slot {Slot}");
            }
            catch (Exception e)
            {
                Plugin.Note("scene census failed: " + e);
            }
        }

        static bool _census;

        public static void Tick(float dt)
        {
            if ((Units.Length == 0 && Structures.Length == 0 && !ShowcaseOn) || Lobby.CurrentGame == null) return;
            // showcase: the clock (SpawnAt, EnemyAt) starts when the battle hands out its first unit models, not
            // when it is set up, so a slow load cannot make the spawns come too early
            if (ShowcaseOn && !_live)
            {
                _wait += dt;
                if (Overlay.Hooked == _hooked0 && _wait < 45f) return;
                _live = true;
                Plugin.Note($"showcase: battle running {_wait:0.0}s after its setup ({Overlay.Hooked - _hooked0} models handed out); spawning in {At:0}s");
            }

            _t += dt;
            if (_done && _showPack != null && _reports < 6 && _t >= _nextReport)
            {
                _reports++;
                _nextReport = _t + 20f;
                Plugin.Note($"showcase {_showPack.Id} at {_t:0}s: {Overlay.ShowcaseReport(_showPack)}");
            }

            if (_done && !_census && _t > At + 25f)
            {
                _census = true;
                SceneCensus();
            }

            if (!_enemies && Enemies.Length > 0 && _t >= EnemyAt)
            {
                _enemies = true;
                int e = 0;
                foreach (var u in Enemies)
                {
                    try
                    {
                        var pos = new Vectrics.Vector2D(EnemyX + (e % 3) * 8f, EnemyY + (e / 3) * 8f);
                        Lobby.CurrentGame.SpawnUnit(u, (BattleSlotId)EnemySlot, 0, pos, 0f, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                        Plugin.Note($"spawned enemy {u} for slot {EnemySlot} at {pos.X:0},{pos.Y:0}");
                    }
                    catch (Exception ex)
                    {
                        Plugin.Note($"spawn enemy {u} failed: {ex.Message}");
                    }

                    e++;
                }
            }

            if (_done || _t < At) return;
            _done = true;
            if (ShowcaseOn)
            {
                if (!BuildShowcase())
                {
                    Units = Array.Empty<string>();
                    Structures = Array.Empty<string>();
                    return;
                }

                _nextReport = _t + 25f;
            }

            int j = 0;
            foreach (var b in Structures)
            {
                try
                {
                    var pos = j < StructPositions.Count
                        ? new Vectrics.Vector2D(StructPositions[j].x, StructPositions[j].y)
                        : new Vectrics.Vector2D(StructX + (j % 5) * StructGap, StructY + (j / 5) * StructGap);
                    Lobby.CurrentGame.SpawnStructure(b, (BattleSlotId)Slot, KingArt.BattleLib.Systems.StructurePhaseSpawnOption.FinishedStructure, pos, 0f);
                    Plugin.Note($"spawned {b} for slot {Slot} at {pos.X:0},{pos.Y:0}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"spawn {b} failed: {e.Message}");
                }

                j++;
            }

            int k = 0;
            foreach (var u in Units)
            {
                try
                {
                    var pos = k < UnitPositions.Count
                        ? new Vectrics.Vector2D(UnitPositions[k].x, UnitPositions[k].y)
                        : new Vectrics.Vector2D(X + (k % 4) * 9f, Y + (k / 4) * 9f);
                    Lobby.CurrentGame.SpawnUnit(u, (BattleSlotId)Slot, 0, pos, 0f, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                    Plugin.Note($"spawned {u} for slot {Slot} at {pos.X:0},{pos.Y:0}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"spawn {u} failed: {e.Message}");
                }

                k++;
            }
        }
    }
}
