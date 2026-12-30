using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using HarmonyLib;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using KingArt.BattleLib;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.ManableStructure;
using KingArt.BattleLib.Systems;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// Places behind low walls and in garrisons. A unit's data names, per kind of wall, a list of places for its models, and the
    /// lists fit the game's own squads: seven for a squad of five. A pack squad of nine left two models without a place. The
    /// game had counted them by then (ManableStructureState.OccupyStructure counts first and looks for a place after), so when
    /// the squad left or died the count stayed at two, the wall belonged to it for the rest of the match, nobody else could use
    /// it, and the game wrote an error every tick. Here a larger squad gets the game's own list for larger squads, and where
    /// there is none a copy of its list with more places. docs/garrisons.md
    /// </summary>
    internal static class Cover
    {
        /// <summary>[Test] StockCover: leave the lists as they are, to see the fault.</summary>
        internal static bool Off;

        /// <summary>ManableStructureState.MAX_COVER_SPOTS.</summary>
        const int Most = 32;

        /// <summary>Every list the game's units have, smallest first.</summary>
        static List<CoverUnitData> _layouts;
        static readonly Dictionary<(IntPtr, int), CoverUnitData> Made = new Dictionary<(IntPtr, int), CoverUnitData>();

        /// <summary>After the squad's size was set, before the unit is registered. Returns a note for the stats line.</summary>
        internal static string Fit(UnitData src, UnitData u, int members)
        {
            var list = u.CoverConfigurations;
            if (Off || list == null || list.Count == 0) return null;
            // one more than the squad can grow to: a leader who joins and is no hero vehicle takes a place too
            int need = Math.Min(Most, members + Growth(src) + 1);
            var notes = new List<string>();
            for (int i = 0; i < list.Count; i++)
            {
                var c = list[i];
                if (c?.CoverPoints == null || c.CoverPoints.Length == 0 || c.CoverPoints.Length >= need) continue;
                if (list.Pointer == src.CoverConfigurations.Pointer) throw new Exception("shallow cover list");
                var to = Larger(c, need);
                notes.Add($"{c.name} {c.CoverPoints.Length}->{to.name} {to.CoverPoints.Length}");
                list[i] = to;
            }

            return notes.Count == 0 ? null : $"places for {need}: " + string.Join(", ", notes);
        }

        /// <summary>Models the unit's upgrades can add.</summary>
        static int Growth(UnitData u)
        {
            int n = 0;
            var seen = new HashSet<string>(StringComparer.Ordinal);
            foreach (var sys in Units.Find<UpgradeSlotsData>(u.UnitySystemData))
            {
                if (sys.UpgradeSlots?._list == null) continue;
                foreach (var slot in sys.UpgradeSlots._list)
                {
                    if (slot?.AvailableUpgradeOptions?._list == null) continue;
                    foreach (var o in slot.AvailableUpgradeOptions._list)
                    {
                        if (o?.Upgrade?.UpgradeEffects?._list == null || !seen.Add(o.Upgrade._identifier)) continue;
                        foreach (var x in o.Upgrade.UpgradeEffects._list)
                            n += x?.TryCast<AddDefaultModelToUnitActionConfigData>()?.SimulationData.Amount ?? x?.TryCast<AddModelToUnitActionConfigData>()?.SimulationData.Amount ?? 0;
                    }
                }
            }

            return n;
        }

        static CoverUnitData Larger(CoverUnitData c, int need)
        {
            if (Made.TryGetValue((c.Pointer, need), out var done) && done != null) return done;
            if (_layouts == null)
            {
                var all = new Dictionary<IntPtr, CoverUnitData>();
                foreach (var kv in UnitData.DataByName)
                {
                    if (Packs.ToDonor.ContainsKey(kv.Key)) continue;
                    var l = kv.Value?.CoverConfigurations;
                    for (int i = 0; l != null && i < l.Count; i++)
                        if (l[i]?.CoverPoints != null) all[l[i].Pointer] = l[i];
                }

                _layouts = all.Values.OrderBy(x => x.CoverPoints.Length).ThenBy(x => x.name, StringComparer.Ordinal).ToList();
            }

            var to = _layouts.Find(x => x != null && x.Type == c.Type && x.GarrisonType == c.GarrisonType && x.CoverPoints.Length >= need) ?? Longer(c, need);
            return Made[(c.Pointer, need)] = to;
        }

        /// <summary>A copy with more places: each new one behind one of the first, two fifths of the way to the middle of all.</summary>
        static CoverUnitData Longer(CoverUnitData c, int need)
        {
            int had = c.CoverPoints.Length;
            var to = U.Instantiate(c);
            to.name = c.name + "_" + need;
            var pts = new Il2CppStructArray<CoverPoint>(need);
            float mx = 0, my = 0;
            for (int i = 0; i < had; i++)
            {
                pts[i] = c.CoverPoints[i];
                mx += pts[i].Position.X / had;
                my += pts[i].Position.Y / had;
            }

            for (int i = had; i < need; i++)
            {
                var p = c.CoverPoints[(i - had) % had];
                p.Position = new Vectrics.Vector2D(p.Position.X + (mx - p.Position.X) * 0.4f, p.Position.Y + (my - p.Position.Y) * 0.4f);
                pts[i] = p;
            }

            to.CoverPoints = pts;
            return to;
        }

        // ------------------------------------------------------------------------------------------ test: who is behind which wall

        /// <summary>[Test] CoverWatch: log every squad behind a wall or in a garrison: models, places, models that got one, and
        /// walls that a squad which is gone still holds.</summary>
        internal static bool Watch;

        sealed class Stay
        {
            public int Unit, Slot, Since, Squad, Places, Counted, Inside, GoneAt = -1;
            public string Name, Kind;
        }

        static readonly Dictionary<int, Stay> Stays = new Dictionary<int, Stay>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly Il2CppSystem.Collections.Generic.List<ManableStructureId> Walls = new Il2CppSystem.Collections.Generic.List<ManableStructureId>();
        static readonly Il2CppSystem.Collections.Generic.List<int> Ids = new Il2CppSystem.Collections.Generic.List<int>();
        static int _entered, _over, _held, _freed, _errors, _last;

        internal static void Install(Harmony h)
        {
            if (!Watch) return;
            h.Patch(AccessTools.Method(typeof(Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(Cover), nameof(BeforeTick)));
            Plugin.Note("hooked Battle.ComputeTick (cover watch)");
        }

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
        }

        /// <summary>Simulation thread.</summary>
        public static void BeforeTick(int __0)
        {
            if (__0 < _last) Stays.Clear(); // another battle
            _last = __0;
            if (__0 % 8 != 0) return;
            try
            {
                Look(__0);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Notes.Enqueue("cover watch: " + e);
            }

            if (__0 % 800 == 0)
                Notes.Enqueue($"cover watch at tick {__0}: squads that took cover {_entered}, of them with more models than places {_over}; walls left free again {_freed}, held by a squad that is gone {_held}");
        }

        static void Look(int tick)
        {
            var sys = Battle.ManableStructureSystem;
            if (sys == null) return;
            sys.FillAllManableStructureIds(Walls);
            for (int i = 0; i < Walls.Count; i++)
            {
                int wall = (int)Walls[i];
                var info = sys.GetOccupationInfo(Walls[i]);
                Stays.TryGetValue(wall, out var s);
                if (s != null && s.Unit != info.UnitEntityId)
                {
                    _freed++;
                    if (s.GoneAt >= 0) _held--;
                    Notes.Enqueue($"cover {wall} free at tick {tick}: {Tell(s)}");
                    Stays.Remove(wall);
                    s = null;
                }

                if (info.UnitEntityId < 0) continue;
                bool alive = Battle.UnitSystem.TryGetUnitInfo(info.UnitEntityId, out var uid, out string name);
                if (s == null)
                {
                    var kind = sys.GetStructureType(Walls[i]);
                    s = Stays[wall] = new Stay { Unit = info.UnitEntityId, Since = tick, Name = alive ? name : "?", Kind = kind == ManableStructureType.Cover ? "low wall" : "garrison" };
                    s.Slot = (int)Battle.BattleParticipantSystem.GetBattleSlotId(info.UnitEntityId);
                    if (alive && UnitData.TryGetData(name, out var data) && data?.CoverConfigurations != null)
                        for (int k = 0; k < data.CoverConfigurations.Count; k++)
                            if (data.CoverConfigurations[k].Type == kind && s.Places == 0) s.Places = data.CoverConfigurations[k].CoverPoints.Length;
                    _entered++;
                }

                if (alive)
                {
                    Ids.Clear();
                    Battle.UnitSystem.GetAliveModelEntityIds(info.UnitEntityId, Ids);
                    int inside = 0;
                    for (int k = 0; k < Ids.Count; k++)
                        if (sys.TryGetPuppetId(Ids[k], out _)) inside++;
                    s.Inside = Math.Max(s.Inside, inside);
                    if (s.Places > 0 && s.Squad <= s.Places && Ids.Count > s.Places) _over++;
                    s.Squad = Math.Max(s.Squad, Ids.Count);
                    int before = s.Counted;
                    s.Counted = Math.Max(s.Counted, info.ModelCount);
                    if (s.Counted > before) Notes.Enqueue($"cover {wall} at tick {tick}: {Tell(s)}");
                }
                else if (s.GoneAt < 0)
                {
                    s.GoneAt = tick;
                    _held++;
                    Notes.Enqueue($"cover {wall} HELD at tick {tick} by a squad that is gone: {Tell(s)}, count left {info.ModelCount}");
                }
            }
        }

        static string Tell(Stay s) => $"#{s.Unit} {s.Name} (slot {s.Slot}), {s.Kind}, {s.Squad} models, {s.Places} places, counted {s.Counted}, with a place {s.Inside}, since tick {s.Since}";

        /// <summary>The nearest free wall (or garrison) to a map position that the unit can use: PlayerOrders "cover".</summary>
        internal static int Nearest(int unit, float x, float y, bool garrison)
        {
            var sys = Battle.ManableStructureSystem;
            sys.FillAllManableStructureIds(Walls);
            int best = -1;
            float far = float.MaxValue;
            for (int i = 0; i < Walls.Count; i++)
            {
                var w = Walls[i];
                if (sys.GetStructureType(w) != (garrison ? ManableStructureType.Garrison : ManableStructureType.Cover)) continue;
                if (sys.IsManableStructureDestroyed(w) || !sys.HasUnitManableStructureConfig(w, unit)) continue;
                var at = sys.GetStructurePosition(w);
                float d = (at.X - x) * (at.X - x) + (at.Y - y) * (at.Y - y);
                if (d >= far) continue;
                far = d;
                best = sys.GetManableStructureEntityId(w);
            }

            return best;
        }
    }
}
