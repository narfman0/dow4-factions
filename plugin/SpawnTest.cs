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
        internal static float UnitAngle, StructAngle;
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
            _bought = false;
            UnitFilm.Reset();
            GroupShot.Reset();
            _buyLooks = 0;
            _nextBuyLook = 0f;
            _live = false;
            _wait = 0f;
            Roster.Clear();
            _tourAt = -1;
            _tourHold = 0f;
            _tourBroken = _tourOver = _tourHomeSet = false;
            _tourArrived = _aimAt = 0f;
            _aimFixes = 0;
            _goneNoted = false;
            _counted = false;
            _hooked0 = Overlay.Hooked;
            // positions the showcase worked out for the last battle's map
            if (_ringUnits) UnitPositions.Clear();
            if (_ringStructs) StructPositions.Clear();
            _ringUnits = _ringStructs = false;
        }

        static bool _ringUnits, _ringStructs, _live;
        static float _wait;
        static int _hooked0;

        /// <summary>One thing the showcase spawned: a unit or building twin, where, and the pack model it is drawn with.</summary>
        internal sealed class Entry
        {
            public string Id, Model, Error;
            public bool Building;
            /// <summary>A second entry of a unit that is spawned once: a model only its leader or its upgrade
            /// weapon shows (the unit's first entry carries the model of its rank and file).</summary>
            public bool Extra;
            /// <summary>Entities of this identifier the slot has, counted a few seconds after the spawn (-1 = not
            /// counted).</summary>
            public int Entities = -1;
            public float X, Y;
            public int Visits;
            /// <summary>The identifiers its puppets carry: a unit twin's model and vehicle ids, a building's own id.</summary>
            public string[] Puppets = Array.Empty<string>();
        }

        internal static readonly List<Entry> Roster = new List<Entry>();
        /// <summary>Config ShowcaseTour: take the game's camera to the entries that have no picture yet.</summary>
        internal static bool TourOn = true;
        /// <summary>Config ShowcaseNoAI: the slot that plays the showcased pack gets no skirmish AI (it walks the
        /// spawned units off to capture points and fights). On by default; see Lobby.SetupBattle for what it sets.</summary>
        internal static bool NoAI = true;
        const float TourStay = 6f;   // seconds the camera waits at an entry for its puppet and overlay to appear
        const float TourMax = 12f;   // longest stay, while an overlay of the entry is there but not ready for its picture
        const int TourVisits = 3;    // visits per entry; every entry gets its first before any gets a second
        const float TourBack = 26f;  // the camera's focus point sits above the floor: aim this far short (as AutoPlay does)
        static int _tourAt = -1;
        static float _tourHold, _tourArrived, _aimX, _aimY, _aimAt, _floor = 5f;
        static int _aimFixes;
        static bool _tourBroken, _tourOver, _tourHomeSet, _goneNoted;
        static float _homeX, _homeY;

        // Map coordinates (what spawns, positions in the config and the game camera's LerpToPosition take) against
        // Unity world coordinates (transforms, the camera): world x = map x, world z = -map y. Measured on the
        // showcase's own buildings: spawned at map 98,-296, drawn at world x 98.08 z +296.04.

        internal static bool Look(float x, float y)
        {
            try
            {
                var cams = KingArt.GameCore.ServiceLocator.GetService<KingArt.RTSCamera.Public.ICameraManager>();
                if (cams == null) return false;
                if (!_tourHomeSet)
                {
                    var rig = cams.GetPosition();
                    _homeX = rig.x;
                    _homeY = -rig.z;
                    _tourHomeSet = true;
                }

                // The camera's 2D position is world x and world z. Spawn positions and everything this plugin calls
                // "map" run y against world z (a building spawned at map 98,-296 stands at world z +296), so y is
                // turned here. Sent in unturned, every place in slot 1's half of the test map lay beyond the far edge
                // and the camera stopped there: the screen's middle stayed at map y +220 whatever was asked
                // (showcase tour and Follow logs of 2026-12-25), over fogged ground.
                cams.LerpToPosition(new Vectrics.Vector2D(x, -y), 0f, null, true, false);
                return true;
            }
            catch (Exception e)
            {
                Plugin.Note("showcase tour: the game's camera did not move: " + e.Message);
                return false;
            }
        }

        static float _zoomHome = -1f;

        /// <summary>Order "zoom": the game's camera nearer (0 = nearest) or farther (1), as the mouse wheel does it; less than 0 = back to where it was before the first one.</summary>
        internal static void Zoom(float to, float seconds)
        {
            var cams = KingArt.GameCore.ServiceLocator.GetService<KingArt.RTSCamera.Public.ICameraManager>();
            if (cams == null) return;
            float was = cams.ZoomValueRaw;
            if (_zoomHome < 0f) _zoomHome = was;
            if (to < 0f) to = _zoomHome;
            if (seconds > 0f) cams.LerpToZoom(to, seconds, null, false);
            else cams.SetZoomRaw(to);
            var c = UnityEngine.Camera.main;
            var f = c.transform.forward;
            Plugin.Note(FormattableString.Invariant($"zoom: {was:0.###} (0-1: {cams.ZoomValue:0.###}) -> {to:0.###} in {seconds:0.#} s; until now the camera was {(c.transform.position.y - cams.GetPosition().y) / Math.Max(0.05f, -f.y):0.0} m from the middle of the view, {c.transform.position.y:0.0} high, looking {Math.Asin(-f.y) * 57.29578:0} degrees down, {c.fieldOfView:0.0} degrees wide; {Levels.Sizes()}"));
        }

        /// <summary>Send the game's camera so that a map position is in the middle of the screen: the focus point it
        /// takes sits above the floor, so it is pulled back along the viewing direction.</summary>
        static bool AimAt(float mx, float my)
        {
            float bx = 0f, by = 0f;
            var cam = UnityEngine.Camera.main;
            if (cam != null)
            {
                var f = cam.transform.forward;
                float len = (float)Math.Sqrt(f.x * f.x + f.z * f.z);
                if (len > 0.01f)
                {
                    bx = TourBack * f.x / len;
                    by = -TourBack * f.z / len; // the camera's forward is a world direction: map y runs against world z
                }
            }

            _aimX = mx - bx;
            _aimY = my - by;
            return Look(_aimX, _aimY);
        }

        /// <summary>
        /// After a camera move: where does the middle of the screen meet the ground, and how far is that from the
        /// map position the camera was sent to show? More than a few metres off, the camera is moved by the
        /// difference (at most three times per visit), so the pull-back guess of AimAt does not have to be right.
        /// </summary>
        static void Correct(Entry e, float mx, float my, float floor, float now)
        {
            _aimAt = now;
            var cam = UnityEngine.Camera.main;
            if (cam == null) return;
            var o = cam.transform.position;
            var f = cam.transform.forward;
            if (f.y > -0.05f) return;
            float t = (floor - o.y) / f.y;
            float cx = o.x + f.x * t, cy = -(o.z + f.z * t);
            float dx = mx - cx, dy = my - cy;
            float off = (float)Math.Sqrt(dx * dx + dy * dy);
            if (off < 8f)
            {
                if (_aimFixes > 0) Plugin.Note($"showcase tour: {e.Id} now {off:0} m from the middle of the screen");
                _aimFixes = 99;
                return;
            }

            _aimFixes++;
            _aimX += dx;
            _aimY += dy;
            Plugin.Note($"showcase tour: {e.Id} is {off:0} m from the middle of the screen (screen middle at map {cx:0},{cy:0}), camera moved by {dx:0},{dy:0} (correction {_aimFixes})");
            if (!Look(_aimX, _aimY)) _tourBroken = true;
        }

        /// <summary>
        /// Showcase camera tour, asked by the photo code when nothing in view is ready for a picture: the game only
        /// makes puppets (and so overlays) for what its camera sees, and a pack's roster does not fit one screen.
        /// Moves the game's camera to a spawned entry whose model has no picture yet: units before buildings, and
        /// every entry once before any entry a second time (TourVisits each at most). It goes to where an overlay of
        /// that model stands now when there is one (units walk), else to where the entry was spawned, checks where
        /// the screen's middle really landed and corrects it, and stays until the picture is taken: TourStay seconds
        /// when no overlay shows up, up to TourMax while one is there but not ready. When none is left the camera
        /// goes back to where it was. True while the tour is under way.
        /// </summary>
        internal static bool Tour(float now)
        {
            if (!TourOn || _tourBroken || _tourOver || _showPack == null || !_done || Roster.Count == 0) return false;
            if (_tourAt >= 0 && !Overlay.WasPhotographed(_showPack, Roster[_tourAt].Model))
            {
                var cur = Roster[_tourAt];
                bool there = Overlay.Find(_showPack, cur.Model, cur.X, cur.Y, out var at, out _);
                if (there) _floor = at.y;
                if (now < _tourHold || (there && now < _tourArrived + TourMax))
                {
                    if (_aimFixes < 3 && now - _aimAt >= 0.6f)
                    {
                        if (there) Correct(cur, at.x, -at.z, at.y, now);
                        else Correct(cur, cur.X, cur.Y, _floor, now);
                    }

                    return !_tourBroken;
                }
            }

            int pick = -1;
            for (int n = 1; n <= Roster.Count; n++)
            {
                int i = (Math.Max(_tourAt, -1) + n) % Roster.Count;
                var e = Roster[i];
                if (e.Error != null || e.Model == null || e.Visits >= TourVisits || Overlay.WasPhotographed(_showPack, e.Model)) continue;
                if (pick < 0 || e.Visits < Roster[pick].Visits || (e.Visits == Roster[pick].Visits && !e.Building && Roster[pick].Building)) pick = i;
            }

            if (pick >= 0)
            {
                var e = Roster[pick];
                float mx = e.X, my = e.Y;
                bool live = Overlay.Find(_showPack, e.Model, e.X, e.Y, out var at, out _);
                if (live)
                {
                    mx = at.x;
                    my = -at.z;
                    _floor = at.y;
                }

                if (!AimAt(mx, my))
                {
                    _tourBroken = true;
                    return false;
                }

                e.Visits++;
                _tourAt = pick;
                _tourArrived = _aimAt = now;
                _aimFixes = 0;
                _tourHold = now + TourStay;
                Plugin.Note($"showcase tour: camera to {e.Id} ({e.Model}) at {mx:0},{my:0}{(live ? " where its overlay stands (spawned at " + e.X.ToString("0") + "," + e.Y.ToString("0") + ")" : "")}, visit {e.Visits}");
                return true;
            }

            _tourOver = true;
            if (_tourHomeSet) Look(_homeX, _homeY);
            Plugin.Note("showcase tour: over, camera back at its start");
            return false;
        }

        /// <summary>Showcase: one line per spawned entry that has no picture, saying why (Overlay.WhyNoPhoto).</summary>
        static void ReportEntries()
        {
            var p = _showPack;
            if (p == null) return;
            // puppets in the scene for the showcase slot, by the pack model they would be drawn with
            var puppets = new Dictionary<string, int>(StringComparer.OrdinalIgnoreCase);
            int ofSlot = 0;
            try
            {
                foreach (var e in UnityEngine.Object.FindObjectsByType<KingArt.Entities.Components.EntityInfoComponent>(UnityEngine.FindObjectsInactive.Exclude, UnityEngine.FindObjectsSortMode.None))
                {
                    if (e == null || e.EntityId < 0 || Overlay.SlotOf(e.EntityId) != Slot) continue;
                    ofSlot++;
                    var m = p.Map.ModelNameFor(e.Identifier);
                    if (m == null) continue;
                    puppets.TryGetValue(m, out var c);
                    puppets[m] = c + 1;
                }
            }
            catch (Exception e)
            {
                Plugin.Note("showcase: counting puppets failed: " + e.Message);
            }

            // nothing at all of the slot: not a matter of the camera. The battle is over or its simulation stopped
            // (an exception on the simulation thread disposes the battle; Player.log has it as SimulationException).
            if (ofSlot == 0 && Roster.Count > 0 && !_goneNoted)
            {
                _goneNoted = true;
                Plugin.Note($"showcase {p.Id}: NOTHING of slot {Slot} is in the scene any more, not even its headquarters: the battle has ended or its " +
                            "simulation stopped (look for 'SimulationException' and 'Battle Disposed' in Player.log). The lines below then say nothing about the camera.");
            }

            int missing = 0;
            foreach (var e in Roster)
            {
                if (Overlay.WasPhotographed(p, e.Model)) continue;
                missing++;
                int n = 0;
                if (e.Model != null) puppets.TryGetValue(e.Model, out n);
                var why = e.Error != null ? "not spawned: " + e.Error : Overlay.WhyNoPhoto(p, e.Id, e.Model, e.Building, e.X, e.Y, n);
                if (e.Error == null && e.Building && e.Entities >= 0)
                    why += e.Entities == 0 ? " [the game had NO entity of it after the spawn]" : " [its entity was there after the spawn]";
                Plugin.Note($"showcase {p.Id} no picture: {e.Id} ({e.Model ?? "-"}) spawned at {e.X:0},{e.Y:0}, camera visits {e.Visits}: {why}; {Overlay.SeenReport(p, e.Puppets)}");
            }

            Plugin.Note($"showcase {p.Id}: {Roster.Count - missing} of {Roster.Count} spawned entries have their model's picture");
        }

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
                    // a unit with a vehicle and models is that vehicle with an escort (the Skitarii Marshal and
                    // his two Vanguard): the unit is known by the vehicle
                    bool both = u.Vehicles != null && u.Vehicles.Count > 0 && u.Models != null && u.Models.Count > 0;
                    for (int pass = 0; pass < 2; pass++)
                    {
                        if ((pass == 0) != both && u.Models != null)
                            for (int i = 0; i < u.Models.Count; i++)
                            {
                                var n = p.Map.ModelNameFor(u.Models[i]?.Model?._identifier);
                                if (n != null) return n;
                            }

                        if ((pass == 0) == both && u.Vehicles != null)
                            for (int i = 0; i < u.Vehicles.Count; i++)
                            {
                                var n = p.Map.ModelNameFor(u.Vehicles[i]?.Vehicle?._identifier);
                                if (n != null) return n;
                            }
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

        /// <summary>Every pack model a unit twin shows: those of its vehicles and models that it has at least one
        /// of (a squad lists its leader and its special weapon as further models), the unit's own first.</summary>
        static List<string> ModelsOfUnit(Pack p, string donor, string twin)
        {
            var names = new List<string>();
            var first = ModelOfUnit(p, donor, twin);
            if (first != null) names.Add(first);
            try
            {
                if (KingArt.Data.UnitData.TryGetData(twin, out var u) && u != null)
                {
                    if (u.Vehicles != null)
                        for (int i = 0; i < u.Vehicles.Count; i++)
                        {
                            var v = u.Vehicles[i];
                            if (v == null || v.Amount <= 0) continue;
                            var n = p.Map.ModelNameFor(v.Vehicle?._identifier);
                            if (n != null && !names.Contains(n)) names.Add(n);
                        }

                    if (u.Models != null)
                        for (int i = 0; i < u.Models.Count; i++)
                        {
                            var m = u.Models[i];
                            if (m == null || m.Amount <= 0) continue;
                            var n = p.Map.ModelNameFor(m.Model?._identifier);
                            if (n != null && !names.Contains(n)) names.Add(n);
                        }
                }
            }
            catch
            {
            }

            return names;
        }

        /// <summary>The identifiers a unit twin's puppets carry: its models' and vehicles' ids.</summary>
        static string[] PuppetsOfUnit(string twin)
        {
            var ids = new List<string>();
            try
            {
                if (KingArt.Data.UnitData.TryGetData(twin, out var u) && u != null)
                {
                    if (u.Models != null)
                        for (int i = 0; i < u.Models.Count; i++)
                        {
                            var id = u.Models[i]?.Model?._identifier;
                            if (!string.IsNullOrEmpty(id) && !ids.Contains(id)) ids.Add(id);
                        }

                    if (u.Vehicles != null)
                        for (int i = 0; i < u.Vehicles.Count; i++)
                        {
                            var id = u.Vehicles[i]?.Vehicle?._identifier;
                            if (!string.IsNullOrEmpty(id) && !ids.Contains(id)) ids.Add(id);
                        }
                }
            }
            catch
            {
            }

            return ids.ToArray();
        }

        /// <summary>
        /// Can this structure stand as a finished building? Some structure data is only a construction site that
        /// does something and goes (AdeptusMechanicus' bdg_adm_katadelivery_s1 drops a unit): spawned as a finished
        /// structure it gets no place in the world ("has no valid SpatialModel"), and the skirmish AI's next look at
        /// its buildings throws in StructureSystem.GetIdentifier, which ends the battle (SimulationException).
        /// True when the data cannot be read: only a structure known to lack the phase is left out.
        /// </summary>
        static bool HasFinishedPhase(string twin)
        {
            try
            {
                if (!KingArt.Data.StructureData.TryGetData(twin, out var sd) || sd == null) return true;
                var phases = sd.SimulationData?.StructureSimPhases;
                if (phases == null) return true;
                for (int i = 0; i < phases.Count; i++)
                    if (phases[i] != null && phases[i].TryCast<KingArt.BattleLib.Data.FinishedStructurePhaseSimulationData>() != null) return true;
                return false;
            }
            catch (Exception e)
            {
                Plugin.Note($"showcase: phases of {twin} not read ({e.Message}); spawned as it is");
                return true;
            }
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
                    y = -pos.z; // map y runs against world z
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
                        y = -(o.z + d.z * t);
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
            // models that only a squad's leader or upgrade weapon shows: the unit that is spawned for each
            var extras = new List<(string twin, string model)>();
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

                // A pack model that is no unit's first model is a squad leader (a sergeant, a nob, a superior) or a
                // weapon only an upgrade gives (a terminator's assault cannon): the squad shows it as its second or
                // third model, so one unit per first model never spawned some of them and never asked for a picture
                // of the others. Each such model gets a unit that has it: one that is spawned anyway (the default
                // squad with its sergeant), else the variant with the leader or the weapon (unit_x_shootaboy_nob,
                // unit_x_terminator_assaultcannon), and an entry of its own in the roster, so the camera goes back
                // to that squad until the leader has his picture too.
                var holders = new SortedDictionary<string, List<(string donor, string twin)>>(StringComparer.Ordinal);
                foreach (var (donor, twin) in p.TwinUnits)
                {
                    if (!twin.StartsWith("unit_", StringComparison.Ordinal) || Skipped(donor) || Skipped(twin)) continue;
                    foreach (var m in ModelsOfUnit(p, donor, twin))
                    {
                        if (covered.Contains(m)) continue;
                        if (!holders.TryGetValue(m, out var l)) holders[m] = l = new List<(string, string)>();
                        l.Add((donor, twin));
                    }
                }

                var spawnedFor = new List<string>();
                var alreadyIn = new List<string>();
                foreach (var kv in holders)
                {
                    kv.Value.Sort((a, b) =>
                    {
                        // a squad that is spawned anyway first, then as above
                        int r = (units.Contains(a.twin) ? 0 : 1).CompareTo(units.Contains(b.twin) ? 0 : 1);
                        if (r == 0) r = Rank(a).CompareTo(Rank(b));
                        return r != 0 ? r : string.CompareOrdinal(a.donor, b.donor);
                    });
                    var pick = kv.Value[0].twin;
                    if (units.Contains(pick)) alreadyIn.Add($"{kv.Key} in {pick}");
                    else
                    {
                        units.Add(pick);
                        spawnedFor.Add($"{kv.Key}: {pick}");
                    }

                    extras.Add((pick, kv.Key));
                    covered.Add(kv.Key);
                }

                if (extras.Count > 0)
                    notes.Add($"{extras.Count} leader and upgrade-weapon models get a roster entry of their own; squads spawned for them [{string.Join(", ", spawnedFor)}]; shown by squads that are spawned anyway [{string.Join(", ", alreadyIn)}]");
            }

            var structs = new List<string>();
            if (ShowcaseOnly != "units")
            {
                // positions go first to one building of every pack model, then to the other buildings drawn with
                // those models (upgrade stages), then to the ones that keep the donor's look
                var all = new List<string>();
                var unfinished = new List<string>();
                foreach (var (donor, twin) in p.TwinStructures)
                {
                    if (Skipped(donor) || Skipped(twin)) continue;
                    if (HasFinishedPhase(twin)) all.Add(twin);
                    else unfinished.Add(twin);
                }

                if (unfinished.Count > 0)
                    notes.Add($"{unfinished.Count} structures left out, their data has no finished-building phase (a construction site that does something and goes; spawned as a building it ends the battle): {string.Join(" ", unfinished)}");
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
            // the roster, in spawn order, with the place each entry gets (Tick spawns them at the same places)
            Roster.Clear();
            for (int j = 0; j < Structures.Length; j++)
            {
                var (x, y) = j < StructPositions.Count ? StructPositions[j] : (StructX + (j % 5) * StructGap, StructY + (j / 5) * StructGap);
                Roster.Add(new Entry { Id = Structures[j], Building = true, Model = p.Map.ModelNameFor(Structures[j]), X = x, Y = y, Puppets = new[] { Structures[j] } });
            }

            for (int k = 0; k < Units.Length; k++)
            {
                var (x, y) = k < UnitPositions.Count ? UnitPositions[k] : (X + (k % 4) * 9f, Y + (k / 4) * 9f);
                Packs.ToDonor.TryGetValue(Units[k], out var donorId);
                var puppets = PuppetsOfUnit(Units[k]);
                Roster.Add(new Entry { Id = Units[k], Model = ModelOfUnit(p, donorId, Units[k]), X = x, Y = y, Puppets = puppets });
                // the same squad once more for each leader or upgrade-weapon model it is there to show
                foreach (var (twin, model) in extras)
                    if (twin == Units[k]) Roster.Add(new Entry { Id = Units[k], Model = model, X = x, Y = y, Puppets = puppets, Extra = true });
            }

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

        static bool _census, _counted;
        /// <summary>Seconds after the spawn at which the showcase asks the game which of the spawned things exist.</summary>
        const float CountAfter = 3f;

        /// <summary>
        /// Showcase, a few seconds after the spawn: does the game have an entity for each structure it was asked
        /// for? A structure can be asked for and never appear: the spawn call returns nothing and throws nothing,
        /// and a missing puppet alone does not say whether the building is not there or only not drawn (the game
        /// makes puppets for what its camera sees). The entity service is asked for the entities of each identifier
        /// and those of the showcase slot are counted; the units are counted the same way and summed up.
        /// </summary>
        static void CountEntities()
        {
            var p = _showPack;
            try
            {
                var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
                var missing = new List<string>();
                int structs = 0, units = 0, unitsThere = 0;
                foreach (var e in Roster)
                {
                    if (e.Extra || e.Error != null) continue;
                    int n = 0;
                    var ids = es.GetEntitiesOfIdentifier(e.Id);
                    if (ids != null)
                        for (int i = 0; i < ids.Count; i++)
                            if ((int)es.GetBattleSlotId(ids[i]) == Slot) n++;
                    e.Entities = n;
                    if (e.Building)
                    {
                        structs++;
                        if (n == 0) missing.Add($"{e.Id} at {e.X:0},{e.Y:0}");
                    }
                    else
                    {
                        units++;
                        if (n > 0) unitsThere++;
                    }
                }

                Plugin.Note($"showcase {p.Id}: {CountAfter:0}s after the spawn {structs - missing.Count} of {structs} structures have an entity" +
                            (missing.Count > 0 ? $"; NO ENTITY (the game made nothing there, or it is gone already) for: {string.Join(", ", missing)}" : "") +
                            $"; {unitsThere} of {units} units are listed under their unit id");
            }
            catch (Exception e)
            {
                Plugin.Note($"showcase {p.Id}: the game's entities could not be counted after the spawn ({e.Message})");
            }
        }

        /// <summary>Config BuyUpgrade: "unit id:upgrade id". BuyAt seconds after the spawn the slot's first unit of that id
        /// buys the upgrade through Game.StartUpgrade, the call behind the player's button (price and time included).</summary>
        internal static string BuyUnit = "", BuyUpgrade = "";
        internal static float BuyAt = 10f;
        static bool _bought;
        static int _buyLooks, _targets0;
        static Dictionary<int, string> _before;

        internal static string Health(int id)
        {
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            if (!cs.TryGetDamageModelId(id, out var dm)) return "none";
            return $"{cs.GetCurrentHealth(dm):0} of {cs.GetMaxHealth(dm):0}";
        }

        /// <summary>Every unit of the slot: entity id -> what the simulation says it is, its members and its health.</summary>
        static Dictionary<int, string> Members()
        {
            var r = new Dictionary<int, string>();
            var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
            var ids = es.GetBattleSlotEntities((BattleSlotId)Slot, new Il2CppSystem.Nullable<KingArt.BattleLib.Entities.EntityType>(KingArt.BattleLib.Entities.EntityType.Unit));
            for (int i = 0; ids != null && i < ids.Count; i++)
            {
                int id = ids[i];
                var line = $"#{id} {es.GetEntityIdentifier(id)}";
                if (KingArt.BattleLib.Battle.UnitSystem.TryGetMemberInfo(id, 0, out int member, out _, out string what)) line += $" of {what} #{member}";
                try
                {
                    line += $", health {Health(id)}";
                }
                catch (Exception e)
                {
                    line += $", health not readable ({e.Message})";
                }

                r[id] = line;
            }

            return r;
        }
        static float _nextBuyLook;

        static List<int> OfSlot(string id) => OfSlot(id, Slot);

        internal static List<int> OfSlot(string id, int slot)
        {
            var r = new List<int>();
            var es = KingArt.Entities.PuppetFactory.Instance.EntityService;
            var ids = es.GetEntitiesOfIdentifier(id);
            if (ids != null)
                for (int i = 0; i < ids.Count; i++)
                    if ((int)es.GetBattleSlotId(ids[i]) == slot) r.Add(ids[i]);
            return r;
        }

        internal static void Buy()
        {
            try
            {
                var us = KingArt.BattleLib.Battle.UpgradeSystem;
                var slot = (BattleSlotId)Slot;
                var units = OfSlot(BuyUnit);
                if (units.Count == 0) { Plugin.Note($"buy upgrade: slot {Slot} has no {BuyUnit}"); return; }
                if (!us.TryGetUpgradeOption(slot, BuyUpgrade, out var option) || option == null)
                {
                    Plugin.Note($"buy upgrade: slot {Slot} has no upgrade option {BuyUpgrade}");
                    return;
                }

                var price = new List<string>();
                var cost = option.UpgradeCost;
                if (cost != null)
                    for (int i = 0; i < cost.Length; i++) price.Add($"{cost[i].Amount:0.#} {cost[i].TypeOfResource}");
                Plugin.Note($"buy upgrade: {BuyUpgrade} status {option.Status}, price {string.Join(" + ", price)}, time {option.UpgradeTime:0.#} s, slot tag '{option.SlotTag}'");
                Graph.Walk(option.Data, new Graph.Visitor { Seen = (path, text) => { if (text.Length > 0) Plugin.Note($"buy upgrade: data {path} = {text}"); } });
                _before = Members();
                Plugin.Note("buy upgrade: before: " + string.Join("; ", _before.Values));
                var slots = us.GetUpgradeSlots(units[0]);
                for (int i = 0; slots != null && i < slots.Length; i++)
                {
                    bool has = false;
                    for (int j = 0; j < slots[i].UpgradeOptions.Count; j++)
                        if (slots[i].UpgradeOptions[j].Equals(option.ModelId)) has = true;
                    Plugin.Note($"buy upgrade: unit {units[0]} upgrade slot {slots[i].Id} state {slots[i].SlotState}, {slots[i].UpgradeOptions.Count} options, offers it: {has}");
                    if (!has) continue;
                    Lobby.CurrentGame.StartUpgrade(units[0], slot, option.ModelId, slots[i].Id);
                    Plugin.Note($"buy upgrade: asked for on unit {units[0]}");
                    return;
                }

                Plugin.Note("buy upgrade: no upgrade slot of the unit offers it");
            }
            catch (Exception e)
            {
                Plugin.Note("buy upgrade failed: " + e.Message);
            }
        }

        internal static void BuyLook()
        {
            try
            {
                KingArt.BattleLib.Upgrades.UpgradeSystem us = KingArt.BattleLib.Battle.UpgradeSystem;
                var from = OfSlot(BuyUnit);
                var to = OfSlot(BuyTarget);
                Plugin.Note($"buy upgrade: {_t - At - BuyAt:0}s after: {BuyUnit} x{from.Count} [{string.Join(",", from)}]" +
                            $"{(from.Count > 0 ? " upgrading " + us.HasUpgradeInProgress(from[0]) : "")}, {BuyTarget} x{to.Count} [{string.Join(",", to)}]");
                if (_before != null)
                    foreach (var kv in Members())
                        // the game gives the replacement the old unit's number: a changed unit id counts as new too
                        if (!_before.TryGetValue(kv.Key, out var was) || was.Split(' ')[1] != kv.Value.Split(' ')[1])
                        {
                            _before[kv.Key] = kv.Value;
                            Plugin.Note("buy upgrade: NEW UNIT " + kv.Value);
                        }

                if (!_bought) _targets0 = to.Count;
                else if (from.Count > 0 && to.Count == _targets0 && !us.HasUpgradeInProgress(from[0])) Buy();
            }
            catch (Exception e)
            {
                Plugin.Note("buy upgrade look failed: " + e.Message);
            }
        }

        /// <summary>Config BuyTarget: the unit id the upgrade should turn the unit into (counted in the log).</summary>
        internal static string BuyTarget = "";

        public static void Tick(float dt)
        {
            if ((Units.Length == 0 && Structures.Length == 0 && !ShowcaseOn) || Lobby.CurrentGame == null) return;
            // showcase: the clock (SpawnAt, EnemyAt) starts when the battle hands out its first unit models, not
            // when it is set up, so a slow load cannot make the spawns come too early
            if ((ShowcaseOn || UnitFilm.On || GroupShot.On) && !_live)
            {
                _wait += dt;
                if (Overlay.Hooked == _hooked0 && _wait < 45f) return;
                _live = true;
                Plugin.Note($"showcase: battle running {_wait:0.0}s after its setup ({Overlay.Hooked - _hooked0} models handed out); spawning in {At:0}s");
            }

            _t += dt;
            if (_done && _showPack != null && _reports < 8 && _t >= _nextReport)
            {
                _reports++;
                _nextReport = _t + 20f;
                Plugin.Note($"showcase {_showPack.Id} at {_t:0}s: {Overlay.ShowcaseReport(_showPack)}");
                ReportEntries();
            }

            if (_done && _showPack != null && !_counted && _t >= At + CountAfter)
            {
                _counted = true;
                CountEntities();
            }

            if (_done) UnitFilm.Tick(dt, _t - At);
            if (_done) GroupShot.Tick(_t - At);
            if (_done && BuyUpgrade.Length > 0 && !UnitFilm.On && _t >= At + BuyAt)
            {
                if (!_bought)
                {
                    BuyLook();
                    _bought = true;
                    Buy();
                    _nextBuyLook = _t + 5f;
                }
                else if (_buyLooks < 16 && _t >= _nextBuyLook)
                {
                    _buyLooks++;
                    _nextBuyLook = _t + 5f;
                    BuyLook();
                }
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
                    Lobby.CurrentGame.SpawnStructure(b, (BattleSlotId)Slot, KingArt.BattleLib.Systems.StructurePhaseSpawnOption.FinishedStructure, pos, StructAngle * (float)(Math.PI / 180));
                    Plugin.Note($"spawned {b} for slot {Slot} at {pos.X:0},{pos.Y:0}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"spawn {b} failed: {e.Message}");
                    var entry = Roster.Find(r => r.Building && r.Id == b);
                    if (entry != null) entry.Error = e.Message;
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
                    Lobby.CurrentGame.SpawnUnit(u, (BattleSlotId)Slot, 0, pos, UnitAngle * (float)(Math.PI / 180), 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                    Plugin.Note($"spawned {u} for slot {Slot} at {pos.X:0},{pos.Y:0}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"spawn {u} failed: {e.Message}");
                    foreach (var entry in Roster)
                        if (!entry.Building && entry.Id == u) entry.Error = e.Message;
                }

                k++;
            }
        }
    }
}
