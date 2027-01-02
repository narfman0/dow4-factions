using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Control.Actions;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Data.Conditions;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Entities.Control;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Production;
using KingArt.BattleLib.Resources;
using KingArt.Data;
using KingArt.ListWrapper;
using UnityEngine;
using Vectrics;
using ConstructionOptionStatus = KingArt.BattleLib.Production.ConstructionOptionModel.ConstructionOptionStatus;

namespace DoW4Factions
{
    /// <summary>
    /// A building of the pack's own that takes squads and brings one unit for them (docs/avatars-plan.md, step 4). units.json:
    ///
    ///   "altars": { "bdg_dgu_belfry_s1": { "donor": "bdg_spm_production3_s1", "needs": "bdg_spm_production3_s2",
    ///               "price": [800, 120], "time": 60, "unit": "unit_dgu_avatar", "full": 1500, "bell": 30 } }
    ///
    /// The donor lends health, ground and the way it is built; what it sells, researches and upgrades is left out. "needs" = a building the
    /// slot has to own, finished. "full" = the worth of squads that fills it, "bell" = seconds from then until the unit comes.
    ///
    /// The meter IS the production of the unit in this building, started by the first squad: Ticks of progress to a point, held where it is by
    /// EachTick until the next squad, let go for the bell. So the game itself saves it, draws its bar over the building, spawns the unit,
    /// counts it for the unit's limit, and drops it when the building falls.
    /// </summary>
    internal sealed class Altar
    {
        public string Id, Option, Donor, Needs, Unit;
        public float[] Cost;
        public float Time, Bell;
        public int Full;

        internal static Altar Read(Pack p, string id, JsonElement e)
        {
            if (!id.StartsWith("bdg" + p.Infix, StringComparison.Ordinal)) throw new Exception("the id must start with bdg" + p.Infix);
            var a = new Altar
            {
                Id = id, Option = "con" + id.Substring(3), Donor = e.GetProperty("donor").GetString(), Unit = e.GetProperty("unit").GetString(),
                Cost = e.GetProperty("price").EnumerateArray().Select(x => x.GetSingle()).ToArray(),
                Time = e.TryGetProperty("time", out var t) ? t.GetSingle() : 60f,
                Bell = e.TryGetProperty("bell", out var b) ? b.GetSingle() : 30f,
                Full = e.GetProperty("full").GetInt32()
            };
            if (e.TryGetProperty("needs", out var n)) a.Needs = n.GetString();
            if (a.Cost.Length != 2 || a.Full < 1 || a.Time <= 0f || a.Bell <= 0f) throw new Exception("\"price\" must be two numbers, \"full\", \"time\" and \"bell\" above 0");
            return a;
        }

        /// <summary>The donor's building and its construction option.</summary>
        internal (StructureData, ConstructionOptionData) Donors(Pack p)
        {
            if (StructureData.TryGetData(Donor, out var s) && s != null)
                foreach (var kv in ConstructionOptionData.DataByName)
                    if (kv.Value?.SimulationData?.StructureIdentifier == Donor) return (s, kv.Value);
            Plugin.Note($"altar {Id}: the game has no building {Donor} that can be built: left out");
            return (null, null);
        }

        /// <summary>After the ids inside the copy became the pack's: from the twin of the donor's building to this one.</summary>
        internal void Make(Pack p, UnityEngine.Object copy, Func<string, UnityEngine.Object> find)
        {
            var twin = find(Donor) as StructureData;
            var own = find(Id) as StructureData;
            var unit = find(Unit) as UnitData;
            if (twin == null || own == null || unit == null) throw new Exception($"no {(twin == null ? Donor : own == null ? Id : Unit)}");
            Graph.Walk((Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)(object)copy, new Graph.Visitor
            {
                Text = x => x == twin._identifier ? Id : x,
                Asset = x => x != null && x.Pointer == twin.Pointer ? own : x,
                MaxDepth = 12
            });
            if (copy is ConstructionOptionData c) Conditions(p, c, own, unit, find);
            else Empty((StructureData)copy, unit);
        }

        /// <summary>Nothing for sale, nothing to research or upgrade; one hidden build option, the unit's.</summary>
        void Empty(StructureData s, UnitData unit)
        {
            var l = s.UnitySystemData._list;
            var kept = new List<string>();
            var gone = new List<string>();
            bool have = false;
            for (int i = l.Count - 1; i >= 0; i--)
            {
                var x = l[i];
                if (x == null) continue;
                var name = Graph.Runtime(x.Cast<Il2CppSystem.Object>()).GetType().Name;
                bool drop = x.TryCast<ResearchOptionData>() != null || x.TryCast<UpgradeSlotsData>() != null || x.TryCast<ReserveBuildOptionData>() != null
                    || x.TryCast<AbilityLinkData>()?.Ability?._identifier?.Contains("reinforcement") == true;
                if (x.TryCast<UnitBuildOptionData>() is { } o)
                {
                    drop = have;
                    if (!have)
                    {
                        have = true;
                        o.Unit = unit;
                        o.Id = Guid.NewGuid().ToString();
                        o.AlwaysHide = true;
                        o.Conditions = new ConditionDataList();
                        o.UnitBuiltEffects = new ActionDataList();
                        o.ConditionalBuffs?._list?.Clear();
                        o.SimulationData.UnitIdentifier = unit._identifier;
                        Units.SetPrice(o.SimulationData, new[] { 0f, 0f }, Bell);
                        name += " " + unit._identifier;
                    }
                }

                (drop ? gone : kept).Add(name);
                if (drop) l.RemoveAt(i);
            }

            if (!have) throw new Exception(Donor + " makes no units");
            Plugin.Note($"altar {Id} from {Donor}: keeps [{string.Join(", ", kept)}], without [{string.Join(", ", gone)}]");
        }

        /// <summary>The text of an altar's mark on the map.</summary>
        internal static string MarkKey(Pack p, string id) => "condition" + p.Infix + "mark_" + id;

        /// <summary>Greyed out in the build menu, with the reason, while one of these fails. The order itself is not checked by the game: Altars.Found.</summary>
        void Conditions(Pack p, ConstructionOptionData c, StructureData own, UnitData unit, Func<string, UnityEngine.Object> find)
        {
            var l = c.Conditions ??= new ConditionDataList();
            string Key(string what, string text, string of = null, string otherwise = null)
            {
                var key = "condition" + p.Infix + what + "_" + Id;
                if (of == null) p.Names.TryAdd(key, text);
                else Names.Compose(p, key, text, of, otherwise);
                return key;
            }

            void Has(StructureData s, bool not, string key) => l.Add(new HasStructureConditionData
            {
                Id = Guid.NewGuid().ToString(), DisplayInToolTip = true, OnlyDisplayTooltipWhenConditionFail = true, LocaOverride = key, Structure = s,
                SimulationData = new HasStructureConditionSimulationData { StructureIdentifier = s._identifier, Amount = 1, Inverse = not, IncludesAllStructuresPhases = not }
            });

            if (Needs != null && find(Needs) is StructureData needed) Has(needed, false, Key("needs", "Requires an upgraded {0}", needed._identifier, "production building"));
            else if (Needs != null) Plugin.Note($"altar {Id} needs {Needs}, which is no building of the pack: built without it");
            Has(own, true, Key("one", "Only one at a time"));
            l.Add(new HasUnitAmountConditionData
            {
                Id = Guid.NewGuid().ToString(), DisplayInToolTip = true, OnlyDisplayTooltipWhenConditionFail = true, UnitData = unit, AdditionalTooltipLocaKey = "",
                LocaOverride = Key("lives", "Not while {0} lives", unit._identifier, "its creature"),
                SimulationData = new HasUnitAmountConditionSimulationData
                {
                    UnitIdentifier = unit._identifier, Amount = 0, Comparison = HasUnitAmountConditionSimulationData.CompareType.LessThanEquals,
                    Source = HasUnitAmountConditionSimulationData.UnitSource.All
                }
            });
            Names.Compose(p, MarkKey(p, Id), "Squads are given to it. When it is full, {0} comes.", unit._identifier, "something");
            c.DisplayOrder += 1;
            for (int i = 0; i < l._list.Count; i++) Plugin.Note($"altar {Id}: condition {i} of {Option}: {Graph.Runtime(l._list[i].Cast<Il2CppSystem.Object>()).GetType().Name} \"{l._list[i].LocaOverride}\"");
        }

        internal void Price(ConstructionOptionData c)
        {
            var sim = c.SimulationData;
            var cost = new[] { new ResourceCost(ResourceType.Requisition, Cost[0]), new ResourceCost(ResourceType.Power, Cost[1]) };
            sim._buildCost = cost;
            var o = sim._skirmishOverrides;
            if (o != null && o.TryGetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", out _)) o.SetResourceCostsOverride("OVERRIDE_KEY_ResourceCost", cost);
            sim._cachedCombinedBuildCost = null;
        }

        /// <summary>The time it takes to build. Register makes the simulation's phases from these.</summary>
        internal void Speed(StructureData from, StructureData s)
        {
            var l = s.StructurePhases?._list;
            var old = from.StructurePhases?._list;
            bool done = false;
            for (int i = 0; l != null && i < l.Count; i++)
            {
                var site = l[i]?.TryCast<ConstructionSitePhaseData>();
                if (site == null || (old != null && i < old.Count && old[i]?.Pointer == site.Pointer) || site._simulationData is not { } sim) continue;
                float rate = sim.AutoGainedConstructionPointsPerSecond > 0f ? sim.AutoGainedConstructionPointsPerSecond : 1f;
                Plugin.Note($"altar {Id}: built in {Time:0} s, {Donor} in {sim.MaxConstructionPoints / rate:0.#} s");
                sim.MaxConstructionPoints = Time * rate;
                done = true;
            }

            if (!done) Plugin.Note($"altar {Id}: \"time\" could not be set ({l?.Count ?? -1} phases), it is built as fast as {Donor}");
        }
    }

    /// <summary>
    /// The altars of a battle. Orders are the game's own commands (a MoveCommand with the building as its target, as for a transport); all the
    /// rest is worked out on the simulation thread from what the simulation holds, the same on every client. What only the eye and ear get
    /// (messages, bell, the number in the panel) goes over a queue to the main thread.
    /// </summary>
    internal static class Altars
    {
        const int Every = 4;      // ticks between two looks (16 ticks a second)
        const int Ticks = 4;      // ticks of progress to one point: whole points can be told from the tick the game adds
        const float Gap = 5f;     // metres between the outlines at which a squad is taken in while it still walks
        const float End = 12f;    // the same for one that has got as near as its path leads
        const int Slots = 8, MarkIds = 7300000;
        const string Picture = "ScriptingMiniMapSpriteAtlas$$quest_marker_gold";

        sealed class Tower
        {
            public int Slot, Entity;
            public Pack Pack;
            public Altar Rule;
            public Vector2D At;
            /// <summary>Open = finished, not full: squads may go in.</summary>
            public bool Finished, Tolling, Open;
            public int Given;
            public readonly List<BeaconSpot> Lights = new List<BeaconSpot>();
        }

        struct BeaconSpot
        {
            public KingArt.BattleLib.FogOfWar.BeaconId Id;
            public int Slot;
        }

        sealed class Way
        {
            public int Altar, Since, Begun, Again;
            /// <summary>Its path was nearly at its end when last seen walking.</summary>
            public bool Near;
        }

        static readonly SortedDictionary<int, Tower> Towers = new SortedDictionary<int, Tower>();
        /// <summary>Squad -> the altar it was sent to, while it has no other order.</summary>
        static readonly SortedDictionary<int, Way> Wants = new SortedDictionary<int, Way>();
        static readonly Dictionary<string, float> Prices = new Dictionary<string, float>(StringComparer.Ordinal);
        static bool _first, _any;
        static int _errors;

        internal static void AddTexts(Pack p)
        {
            foreach (var a in p.Native.Altars) p.Names.TryAdd(a.Id + "_name", "Altar");
        }

        /// <summary>Only a slot of the pack has the altar in its build menu: a person's, or a computer player's from Hard up (AltarAi.cs).</summary>
        internal static void Whitelist(BattleSlotConfig cfg, int slot, Pack own, Action<ConstructionWhitelistEntry, ConstructionOptionStatus> set)
        {
            var l = cfg.ConstructionWhitelist;
            if (l == null) return;
            foreach (var p in Packs.All)
            {
                if (!p.Prepared) continue;
                foreach (var a in p.Native.Altars)
                {
                    var status = p == own && (Transports.People.Contains(slot) || AltarAi.Plays(slot)) ? ConstructionOptionStatus.Visible : ConstructionOptionStatus.Hidden;
                    ConstructionWhitelistEntry e = null;
                    for (int i = 0; i < l.Count && e == null; i++)
                        if (l[i]?.Identifier == a.Option) e = l[i];
                    if (e == null) l.Add(new ConstructionWhitelistEntry(a.Option, status));
                    else set(e, status);
                    if (p == own) Plugin.Note($"altar {a.Id}: slot {slot}: {status}");
                }
            }
        }

        internal static void Install(Harmony h)
        {
            if (!Packs.All.Exists(p => p.Native.Altars.Count > 0)) return;
            bool Hook(Type t, string method, string prefix, string postfix)
            {
                try
                {
                    h.Patch(AccessTools.Method(t, method), prefix: prefix == null ? null : new HarmonyMethod(typeof(Altars), prefix), postfix: postfix == null ? null : new HarmonyMethod(typeof(Altars), postfix));
                    Plugin.Note($"hooked {t.Name}.{method} (altars)");
                    return true;
                }
                catch (Exception e)
                {
                    // these words put it on Plugin.NotHooked, which the lobby gate compares
                    Plugin.Note($"could not hook {t.Name}.{method}: {e.Message} (altars: the hooks after it are left out too)");
                    return false;
                }
            }

            _ = Hook(typeof(KingArt.BattleLib.Control.CancelProductionCommandExecutor), "Execute", nameof(NoCancel), null)
                && Hook(typeof(KingArt.BattleLib.Control.MoveCommandExecutor), "Execute", null, nameof(Sent))
                && Hook(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process", null, nameof(EachTick))
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "RightMouseButton", nameof(RightClick), null)
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "UpdateCursorState", null, nameof(Cursor))
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.InfoCard.InfoCardViewModel), "RefreshPortraitData", null, nameof(PanelFilled))
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.InProductionUnitsViewModel), "Update", null, nameof(Card))
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.QueueUnitCardViewModel), "Update", null, nameof(BarCard));
        }

        internal static void Reset()
        {
            Towers.Clear();
            Wants.Clear();
            Prices.Clear();
            Views.Clear();
            _first = true;
            _any = Packs.All.Exists(p => p.Native.Altars.Count > 0);
            _now = new State();
            _panel = null;
            _bellUntil = 0f;
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        static void Note(string s) => Views.Enqueue(new View { Log = $"altar, tick {Battle.Instance.CurrentTick}: {s}" });

        static void Oops(Exception e)
        {
            if (_errors++ < 20) Views.Enqueue(new View { Log = "altar FAILED: " + e });
        }

        /// <summary>Battle.ComputeTick calls Process once a tick, right before the tick's actions.</summary>
        public static void EachTick()
        {
            if (!_any) return;
            try
            {
                foreach (var t in Towers.Values) Hold(t);
                if (Battle.Instance.CurrentTick % Every == 0) Look();
                foreach (var t in Towers.Values)
                    if (t.Open && SimRead.Alive(t.Entity)) Walkers(t);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>The production of the altar's unit in this very building, or null.</summary>
        static ProductionProgressModel Progress(int building, string unit) => Progress(building, unit, out _);

        static ProductionProgressModel Progress(int building, string unit, out int id)
        {
            id = -1;
            var ps = Battle.ProductionSystem;
            var ids = ps._productionProgress._activeList;
            for (int i = 0; i < ids.Count; i++)
                if (ps.TryGetActiveProductionProgressModel(ids[i], out var m) && m != null && m.ProducerEntityId == building && m.UnitIdentifier == unit)
                {
                    id = (int)ids[i];
                    return m;
                }
            return null;
        }

        /// <summary>
        /// Takes back the tick of progress the game has added since the last time, unless the meter is full. No memory of its own: what is over
        /// the last whole point goes. The length is set again every time, a research that speeds up production must not shorten it.
        /// </summary>
        static void Hold(Tower t)
        {
            if (!t.Finished || !SimRead.Alive(t.Entity)) return;
            var m = Progress(t.Entity, t.Rule.Unit);
            if (m == null) return;
            int full = t.Rule.Full * Ticks;
            m._MatureProductionTime_k__BackingField = full + t.Rule.Bell * 16f;
            m._PrematureProductionTime_k__BackingField = 0f;
            m._ProductionTimeMultiplier_k__BackingField = 1f;
            int now = m._ProductionProgress_k__BackingField;
            if (now < full) m._ProductionProgress_k__BackingField = now = now / Ticks * Ticks;
            t.Given = Math.Min(t.Rule.Full, now / Ticks);
            if (now < full || t.Tolling) return;
            t.Tolling = true;
            Note($"{SimRead.Name(t.Entity)} is FULL, progress {now} of {m.ProductionTime}: the bell tolls for {t.Rule.Bell:0} s");
            Views.Enqueue(new View { Text = Say.T("{0}: the bell tolls! {1} comes in {2} seconds", Title(t), Names.Of(t.Pack, t.Rule.Unit) ?? Say.Word("Something"), t.Rule.Bell.ToString("0")), Bell = t.Rule.Bell - (now - full) / 16f });
        }

        static string Title(Tower t) => $"{Names.Of(t.Pack, t.Rule.Id)} ({t.Pack.Shown})";

        static void Look()
        {
            var next = new State();
            for (int slot = 1; slot <= Slots; slot++)
            {
                var p = Packs.ForSlot(slot);
                if (p == null || p.Native.Altars.Count == 0) continue;
                foreach (int e in SimRead.Structures(slot))
                {
                    if (Towers.ContainsKey(e)) continue;
                    var rule = p.Native.Altars.Find(a => a.Id == SimRead.Id(e));
                    if (rule != null) Found(slot, p, rule, e);
                }
            }

            _first = false;
            foreach (var t in new List<Tower>(Towers.Values))
            {
                if (!SimRead.Alive(t.Entity) || !Battle.StructureSystem.IsStructure(t.Entity, out var sid))
                {
                    Gone(t);
                    continue;
                }

                bool finished = Battle.StructureSystem.GetCurrentPhase(sid) == KingArt.BattleLib.Systems.StructurePhase.FinishedStructure;
                if (finished && !t.Finished) Note($"{SimRead.Name(t.Entity)} stands, health {SpawnTest.Health(t.Entity)}");
                t.Finished = finished;
                bool ai = AltarAi.Plays(t.Slot);
                t.Open = finished && !t.Tolling && (ai || Transports.People.Contains(t.Slot));
                if (ai) AltarAi.Busy(t.Slot);
                var units = SimRead.Units(t.Slot);
                bool lives = units.Exists(e => SimRead.Id(e) == t.Rule.Unit);
                if (finished && lives && Progress(t.Entity, t.Rule.Unit) == null)
                {
                    Note($"{t.Rule.Unit} is here: {SimRead.Name(t.Entity)} is used up");
                    Views.Enqueue(new View { Text = Say.T("{0} has come!", Names.Of(t.Pack, t.Rule.Unit)) });
                    new RemoveStructureAction(t.Entity, EntityRemovalType.Remove, null, KingArt.BattleLib.Control.OriginType.Default, true).Execute();
                    Dark(t);
                    Towers.Remove(t.Entity);
                    continue;
                }

                if (finished && !t.Tolling && Progress(t.Entity, t.Rule.Unit, out int running) != null) next.Meters[running] = $"{100 * t.Given / t.Rule.Full}%";
                next.Known[t.Entity] = (t.Given, t.Rule.Full, t.Finished, Names.Of(t.Pack, t.Rule.Id));
                if (!t.Open) continue;
                if (ai)
                {
                    if (Battle.Instance.CurrentTick % 32 == 0) Feed(t, units);
                    continue;
                }

                next.Open.Add(t.Entity);
                foreach (int e in units)
                    if (May(t.Pack, e)) next.Givers.Add(e);
            }

            _now = next;
        }

        static void Found(int slot, Pack p, Altar rule, int e)
        {
            var t = new Tower { Slot = slot, Entity = e, Pack = p, Rule = rule };
            if (!Battle.SpatialSystem.TryGetPositionAndRadius(e, out t.At, out float radius)) return;
            // The build menu is grey while a condition fails, the order itself is carried out all the same; and two orders in one tick both
            // find that there is none yet. So what may not stand goes again, for all that was paid.
            string wrong = null;
            if (!_first)
            {
                var needs = rule.Needs == null ? null : Hive.Translate(slot, rule.Needs);
                if (Towers.Values.Any(o => o.Slot == slot && o.Rule == rule && SimRead.Alive(o.Entity))) wrong = "there is one already";
                else if (SimRead.Units(slot).Exists(x => SimRead.Id(x) == rule.Unit)) wrong = $"{rule.Unit} lives";
                else if (needs != null && !SimRead.Structures(slot).Exists(x => SimRead.Id(x) == needs)) wrong = $"no {needs}";
            }

            if (wrong != null)
            {
                var rs = Battle.ResourceSystem;
                string Money() => FormattableString.Invariant($"{rs.GetResource((BattleSlotId)slot, ResourceType.Requisition):0.0} / {rs.GetResource((BattleSlotId)slot, ResourceType.Power):0.0}");
                string before = Money(), name = SimRead.Name(e);
                // RemoveStructureAction itself pays back a share for a building site and everything before that phase; here comes the rest, of
                // what was really paid (the structure remembers it).
                if (Battle.StructureSystem.IsStructure(e, out var site))
                {
                    var phase = Battle.StructureSystem.GetCurrentPhase(site);
                    float share = phase == KingArt.BattleLib.Systems.StructurePhase.ConstructionSite ? Configs.Configurations.GameConfiguration.MainGameConfig.ConstructionSiteRemovedRefundPercentage
                        : phase == KingArt.BattleLib.Systems.StructurePhase.GhostPreview || phase == KingArt.BattleLib.Systems.StructurePhase.ConstructionMarker ? 1f : 0f;
                    if (share < 1f) Battle.StructureSystem.RefundConstructionCost(site, 1f - share);
                    name += FormattableString.Invariant($" ({phase}, the game itself pays {share:0.##} of it back)");
                }

                new RemoveStructureAction(e, EntityRemovalType.Remove, null, KingArt.BattleLib.Control.OriginType.Default, false).Execute();
                Note($"{name} is taken away, price back: {wrong}; requisition / power {before} -> {Money()}");
                return;
            }

            Towers[e] = t;
            Note($"{SimRead.Name(e)} of slot {slot} at {t.At.X:0.0},{t.At.Y:0.0}, {radius:0.0} m wide{(_first ? ", in a loaded battle" : ", new")}");
            if (_first)
            {
                // the marks on the map and the light around it are in the save
                var bs = Battle.BeaconSystem;
                var ids = bs._beacons._activeList;
                for (int i = 0; i < ids.Count; i++)
                {
                    var at = bs.GetBeaconPosition(ids[i]);
                    if (at.X == t.At.X && at.Y == t.At.Y) t.Lights.Add(new BeaconSpot { Id = ids[i], Slot = SimRead.Slot(bs._beacons[ids[i]].EntityId) });
                }

                Note($"found again: {t.Lights.Count} lights");
                return;
            }

            for (int s = 1; s <= Slots; s++)
            {
                if (s == slot || SimRead.Structures(s).Count + SimRead.Units(s).Count == 0) continue;
                // no visuals: the ground around it is out of the fog for that slot, as around a unit of its own
                t.Lights.Add(new BeaconSpot { Id = Battle.BeaconSystem.SpawnBeacon(Battle.EntitySystem.NextEntityId(), (BattleSlotId)s, t.At, radius + 6f, true, true), Slot = s });
            }

            new ShowOnMiniMapAction(MarkIds + e, t.At, Picture, 0f, new Il2CppSystem.Numerics.Vector2 { X = 60f, Y = 60f }, 0f, false, rule.Id + "_name", Altar.MarkKey(p, rule.Id), true).Execute();   // keys, not texts: the same for every player, whatever his language
            Note($"seen by slots [{string.Join(", ", t.Lights.ConvertAll(x => x.Slot))}], mark {MarkIds + e} on the map");
            Views.Enqueue(new View { Text = Say.T("{0} is being built! Destroy it before {1} comes", Title(t), Names.Of(p, rule.Unit) ?? Say.Word("its creature")) });
        }

        static void Gone(Tower t)
        {
            Note($"altar #{t.Entity} is DESTROYED: {t.Given} of {t.Rule.Full} lost{(t.Tolling ? ", while the bell tolled" : "")}; {t.Rule.Unit} in production {Battle.ProductionSystem.GetUnitInProductionCountForBattleSlotWithIdentifier((BattleSlotId)t.Slot, t.Rule.Unit)}");
            Views.Enqueue(new View { Text = Say.T("{0} has fallen", Title(t)), Bell = -1f });
            Dark(t);
            Towers.Remove(t.Entity);
        }

        static void Dark(Tower t)
        {
            foreach (var b in t.Lights)
                if (Battle.BeaconSystem._beacons.TryGetActive(b.Id, out _)) Battle.BeaconSystem.SetDuration(b.Id, 0f);
            t.Lights.Clear();
            new HideOnMiniMapAction(MarkIds + t.Entity).Execute();
        }

        /// <summary>Infantry on the field, no commander, nobody who is with another squad.</summary>
        static bool May(Pack p, int e)
        {
            var id = SimRead.Id(e);
            var donor = Packs.ToDonor.TryGetValue(id, out var d) ? d : id;
            if (p.HeroById.ContainsKey(id) || (p.Native.Extra.Find(x => x.Id == id) ?? p.SpecForDonor(donor))?.Boards == false) return false;
            if (Battle.ReserveSystem.IsUnitInReserve(e) || !Battle.CombatSystem.TryGetDamageModelId(e, out var dm) || Battle.CombatSystem.IsDead(dm, KingArt.BattleLib.Combat.UnitAttachmentTargeting.Both)) return false;
            var tag = Battle.CombatSystem.GetTag(dm);
            return (tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.LightInfantry || tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Infantry ||
                    tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.HeavyInfantry) && !Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _);
        }

        /// <summary>
        /// The player's order itself. A squad that already stands where its path to the altar ends has done with the order in the very tick it gets it:
        /// nothing of it is to be seen afterwards. The command begins with 20 bytes without a jump.
        /// </summary>
        public static void Sent(KingArt.BattleLib.Control.Commands.MoveCommand __0)
        {
            try
            {
                if (!_any || __0 == null || __0._isQueuedOrder || !Towers.TryGetValue(__0._targetEntityId, out var t) || !t.Open) return;
                var l = Battle.BattleParticipantSystem.GetOperator(__0._operatorId)?._selection?._selectedEntityIds;
                for (int i = 0; l != null && i < l.Count; i++)
                    if (SimRead.Slot(l[i]) == t.Slot && Battle.UnitSystem.IsUnit(l[i]) && May(t.Pack, l[i])) Start(t, l[i]);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static Way Start(Tower t, int e)
        {
            var way = new Way { Altar = t.Entity, Since = Battle.Instance.CurrentTick, Begun = Battle.Instance.CurrentTick };
            Wants[e] = way;
            Note($"{SimRead.Name(e)} is on its way to {SimRead.Name(t.Entity)}, {Transports.Reach(e, t.Entity):0.0} m between them");
            return way;
        }

        /// <summary>A squad on its way to an altar.</summary>
        internal static bool Calls(int squad) => Wants.ContainsKey(squad);

        internal static bool Has(int slot)
        {
            foreach (var t in Towers.Values)
                if (t.Slot == slot) return true;
            return false;
        }

        /// <summary>A finished building of the slot with this id.</summary>
        internal static bool Stands(int slot, string id) => SimRead.Structures(slot).Exists(e => SimRead.Id(e) == id && Battle.StructureSystem.IsStructure(e, out var s)
            && Battle.StructureSystem.GetCurrentPhase(s) == KingArt.BattleLib.Systems.StructurePhase.FinishedStructure);

        const int Longest = 90 * 16, AtOnce = 2;   // ticks a computer player keeps sending the same squad; squads on their way together

        /// <summary>
        /// A computer player gives the squads its army can spare, the nearest first, none that is fighting. The order is the one a person's right
        /// click ends in; Follow repeats it when the player's own planning sends the squad elsewhere.
        /// </summary>
        static void Feed(Tower t, List<int> units)
        {
            int left = t.Rule.Full - t.Given, way = 0;
            foreach (var kv in Wants)
            {
                if (kv.Value.Altar != t.Entity || !SimRead.Alive(kv.Key)) continue;
                way++;
                left -= (int)PriceOf(t, SimRead.Id(kv.Key));
            }

            int spare = AltarAi.Spare(t.Slot) - way;
            while (left > 0 && way < AtOnce && spare > 0)
            {
                int best = -1;
                float near = 1e9f;
                foreach (int e in units)
                {
                    if (Wants.ContainsKey(e) || Transports.OnTrip(e) || !May(t.Pack, e) || PriceOf(t, SimRead.Id(e)) <= 0f || Battle.CombatSystem.IsInCombat(e, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers)) continue;
                    if (Battle.BehaviourSystem.IsActiveOrderRetreat(e, out _)) continue;
                    float d = SimRead.Far(e, t.At.X, t.At.Y);
                    if (d < near) { near = d; best = e; }
                }

                if (best < 0) return;
                Battle.BehaviourSystem.OrderMoveTo(best, t.Entity, (KingArt.BattleLib.Navigation.PathGroupId)(-1));
                Start(t, best);
                left -= (int)PriceOf(t, SimRead.Id(best));
                way++;
                spare--;
            }
        }

        /// <summary>Every tick: a short walk can be over between two looks.</summary>
        static void Walkers(Tower t)
        {
            foreach (int e in SimRead.Units(t.Slot))
            {
                if (t.Tolling) return;
                if (!Battle.BehaviourSystem.HasBehaviour(e, out var b) || b == null) continue;
                if ((b._moveTargetEntityId == t.Entity || (Wants.TryGetValue(e, out var w) && w.Altar == t.Entity)) && May(t.Pack, e)) Follow(t, e, b);
            }
        }

        /// <summary>
        /// A squad that is or was on its way. It goes in when it is near enough, or when it has arrived: the game ends the order where the path ends,
        /// about 4.5 m from the outline, and then gives the squad the order of its stance (Defensive for most), which is no order of the player's.
        /// </summary>
        static void Follow(Tower t, int e, UnitBehaviour b)
        {
            int tick = Battle.Instance.CurrentTick;
            bool ordered = Battle.OrderSystem.HasActiveOrder(e, out var order), move = ordered && Battle.OrderSystem.GetType(order) == KingArt.BattleLib.Entities.Control.GivenOrderType.Move;
            bool known = Wants.TryGetValue(e, out var way) && way.Altar == t.Entity, arrived = false;
            if (move && b._moveTargetEntityId == t.Entity)
            {
                if (!known) way = Start(t, e);   // one of a row of orders
                way.Near |= Battle.UnitSystem.TryGetUnitId(e, out var uid) && Battle.UnitSystem.IsMoveTargetReached(uid, 2.5f);
            }
            else if (!known) return;
            else if (tick - way.Since < 2) return;   // the command is carried out in its tick, the order may start in the next
            else
            {
                var now = b.ActiveOrder;
                bool idle = now == UnitOrderType.Stationary || now == UnitOrderType.Defensive || now == UnitOrderType.Aggressive;
                // stopped half way by the player: it had more path before it
                arrived = !ordered && idle && b._moveTargetEntityId == t.Entity && (way.Near || tick - way.Since <= 3);
                if (!arrived)
                {
                    if (AltarAi.Plays(t.Slot) && tick - way.Begun < Longest && !Battle.CombatSystem.IsInCombat(e, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers))
                    {
                        // the computer player's own planning has sent it elsewhere meanwhile
                        if (tick % 8 != 0) return;
                        way.Since = tick;
                        way.Again++;
                        Battle.BehaviourSystem.OrderMoveTo(e, t.Entity, (KingArt.BattleLib.Navigation.PathGroupId)(-1));
                        return;
                    }

                    Wants.Remove(e);
                    Note($"{SimRead.Name(e)} does not go to #{t.Entity} any more: {(ordered ? "ordered to " + Battle.OrderSystem.GetType(order) : "no order")}, {now}, {Transports.Reach(e, t.Entity):0.0} m between them");
                    return;
                }
            }

            float gap = Transports.Reach(e, t.Entity);
            if (gap > (arrived ? End : Gap))
            {
                if (!arrived) return;
                Wants.Remove(e);
                Note($"{SimRead.Name(e)} cannot come nearer to #{t.Entity} than {gap:0.0} m: not taken");
                return;
            }

            Wants.Remove(e);
            if (arrived) Note($"{SimRead.Name(e)} has arrived at #{t.Entity}, {b.ActiveOrder}, {gap:0.0} m between them");
            Take(t, e);
        }

        /// <summary>The squad is gone for good; what it was worth goes into the meter.</summary>
        static void Take(Tower t, int e)
        {
            var m = Progress(t.Entity, t.Rule.Unit);
            if (m != null && m._ProductionProgress_k__BackingField >= t.Rule.Full * Ticks) return;   // another one filled it in this very tick
            var id = SimRead.Id(e);
            // MainOnly on both sides: a commander with the squad is no man of it
            int alive = SimRead.Members(e).Count, most = Battle.UnitSystem.TryGetUnitId(e, out var squad) ? Battle.UnitSystem.GetMaxMemberCount(squad, KingArt.BattleLib.Combat.UnitAttachmentTargeting.MainOnly) : alive;
            if (most < alive) most = alive;
            float price = PriceOf(t, id);
            int worth = (int)Math.Round(price * Math.Min(1f, most == 0 ? 0f : (float)alive / most));
            if (worth <= 0)
            {
                Note($"{SimRead.Name(e)} has no price ({price:0}), {alive} of {most} alive: not taken");
                Battle.BehaviourSystem.OrderHalt(e);
                return;
            }

            if (m == null)
            {
                var ps = Battle.ProductionSystem;
                if (!ps.IsProductionProvider(t.Entity, out var who) || !ps.TryGetProductionOptionModelId(who, t.Rule.Unit, out var option))
                {
                    Note($"{SimRead.Name(t.Entity)} has no build option for {t.Rule.Unit}: nothing taken");
                    return;
                }

                ps.StartProduction((BattleSlotId)t.Slot, t.Entity, option, new ModifiedResourceCostSet());
                m = Progress(t.Entity, t.Rule.Unit);
                if (m == null)
                {
                    Note($"{SimRead.Name(t.Entity)}: the production of {t.Rule.Unit} did not start: nothing taken");
                    return;
                }

                m._ProductionProgress_k__BackingField = 0;
            }

            string leader = "";
            if (Battle.UnitSystem.IsAnotherUnitAttached(e, out int with, out _) && Battle.UnitSystem.TryGetUnitId(e, out var uid))
            {
                Battle.UnitSystem.DetachUnit(uid, false);
                Battle.BehaviourSystem.OrderHalt(with);
                leader = $"; {SimRead.Name(with)} stays outside";
            }

            int before = m._ProductionProgress_k__BackingField / Ticks, after = Math.Min(t.Rule.Full, before + worth);
            m._ProductionProgress_k__BackingField = after * Ticks;
            Note($"{SimRead.Name(e)} is SACRIFICED: {alive} of {most} alive, price {price:0}, worth {worth}; meter {before} -> {after} of {t.Rule.Full}{leader}");
            new RemoveUnitAction(e, EntityRemovalType.Remove, id).Execute();
            Views.Enqueue(new View { Bell = 0.1f });
            Hold(t);
        }

        /// <summary>What the squad costs at the pack's buildings, a power counted as five requisition. Without upgrades bought for it.</summary>
        static float PriceOf(Tower t, string unit)
        {
            if (Prices.TryGetValue(unit, out float p)) return p;
            foreach (var (_, building) in t.Pack.TwinStructures)
            {
                if (!StructureData.TryGetData(building, out var s) || s == null) continue;
                foreach (var o in Units.Find<UnitBuildOptionData>(s.UnitySystemData))
                {
                    if (o.SimulationData?.UnitIdentifier != unit) continue;
                    float sum = 0f;
                    var cost = o.SimulationData.BuildCost;
                    for (int i = 0; cost != null && i < cost.Length; i++)
                        sum += cost[i].TypeOfResource == ResourceType.Requisition ? cost[i].Amount : cost[i].TypeOfResource == ResourceType.Power ? 5f * cost[i].Amount : 0f;
                    p = Math.Max(p, sum);   // the upgraded barracks sell some for less
                }
            }

            if (p == 0f)
            {
                // an upgrade has made it another unit: the game knows the price of what it was
                var set = new ModifiedResourceCostSet();
                if (Battle.ProductionSystem.TryGetCheapestResourceCost((BattleSlotId)t.Slot, unit, set))
                {
                    if (set.TryGetResourceAmount(ResourceType.Requisition, out float r)) p += r;
                    if (set.TryGetResourceAmount(ResourceType.Power, out float w)) p += 5f * w;
                }
            }

            return Prices[unit] = p;
        }

        /// <summary>The queue's button would throw everything away that was given. The command begins with 17 bytes without a jump.</summary>
        public static bool NoCancel(KingArt.BattleLib.Control.Commands.CancelProductionCommand __0)
        {
            try
            {
                if (!_any || __0 == null) return true;
                if (!Battle.ProductionSystem.TryGetActiveProductionProgressModel(__0.ProductionProgressModelId, out var m) || m == null) return true;
                if (!Towers.TryGetValue(m.ProducerEntityId, out var t) || t.Rule.Unit != m.UnitIdentifier) return true;
                Note($"the order to cancel {m.UnitIdentifier} in #{m.ProducerEntityId} does nothing");
                return false;
            }
            catch (Exception e)
            {
                Oops(e);
                return true;
            }
        }

        // ------------------------------------------------------------------------------------------ main thread

        struct View
        {
            public string Log, Text;
            /// <summary>Seconds the bell goes on; less than 0 = silent now.</summary>
            public float Bell;
        }

        static readonly ConcurrentQueue<View> Views = new ConcurrentQueue<View>();

        /// <summary>What the simulation last saw, for mouse and panel; replaced as a whole.</summary>
        sealed class State
        {
            public readonly HashSet<int> Open = new HashSet<int>(), Givers = new HashSet<int>();
            /// <summary>Production -> what its card says.</summary>
            public readonly Dictionary<int, string> Meters = new Dictionary<int, string>();
            public readonly Dictionary<int, (int given, int full, bool finished, string name)> Known = new Dictionary<int, (int, int, bool, string)>();
        }

        static volatile State _now = new State();
        static KingArt.UI.DataBindingItems.InGameHud.InfoCard.InfoCardViewModel _panel;
        static string _shown;
        static float _bellUntil, _bellNext;

        internal static void Tick()
        {
            if (!_any) return;
            while (Views.TryDequeue(out var v))
            {
                if (v.Log != null) Plugin.Note(v.Log);
                if (v.Text != null) Show(v.Text);
                if (v.Bell != 0f)
                {
                    _bellUntil = v.Bell < 0f ? 0f : Math.Max(_bellUntil, UnityEngine.Time.time + v.Bell);
                    _bellNext = 0f;
                }
            }

            try
            {
                if (UnityEngine.Time.time < _bellUntil && UnityEngine.Time.time >= _bellNext)
                {
                    _bellNext = UnityEngine.Time.time + 3f;
                    Toll();
                }

                Panel();
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>The line in the middle of the screen the game uses in its missions, for every player.</summary>
        static void Show(string text)
        {
            try
            {
                var m = KingArt.GameCore.ServiceLocator.GetService<KingArt.Ui.Public.Services.IScreenMessageManager>()?.TryCast<KingArt.UI.Services.DowScreenMessageManager>();
                m?.ShowScreenMessage(new KingArt.BattleLib.Messages.Public.ScreenMessage(text, 6f, new Il2CppSystem.Numerics.Vector4 { X = 1f, Y = 0.85f, Z = 0.45f, W = 1f }, new Vector2(0f, 0f), KingArt.BattleLib.Messages.Public.ScreenMessageType.Generic, (BattleSlotId)Lobby.LocalSlot));
                Plugin.Note($"altar: message{(m == null ? " NOT shown" : "")}: {text}");
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static AudioClip _bell;
        static AudioSource _source;

        /// <summary>A bell of our own: a church bell's partials, struck once. Through the game's mixer, so its volume settings count.</summary>
        static void Toll()
        {
            if (_bell == null)
            {
                const int rate = 44100;
                var pcm = new float[rate * 5];
                // hum, prime, minor third, fifth, octave and above, with their strength and how fast they die away
                foreach (var (ratio, loud, fade) in new[] { (0.5f, 0.5f, 0.6f), (1f, 0.6f, 0.9f), (1.2f, 0.55f, 1.1f), (1.5f, 0.25f, 1.6f), (2f, 0.5f, 1.4f), (2.51f, 0.2f, 2.5f), (3.01f, 0.15f, 3.2f), (4.1f, 0.1f, 5f) })
                    for (int i = 0; i < pcm.Length; i++)
                    {
                        float s = i / (float)rate;
                        pcm[i] += 0.28f * loud * (float)(Math.Sin(2 * Math.PI * 130.8 * ratio * s) * Math.Exp(-fade * s)) * Math.Min(1f, s * 400f) * Math.Min(1f, (5f - s) * 4f);
                    }

                _bell = AudioClip.Create("altar_bell", pcm.Length, 1, rate, false);
                _bell.SetData(pcm, 0);
                _bell.hideFlags = HideFlags.DontUnloadUnusedAsset;
            }

            if (_source == null)
            {
                var go = new GameObject("dow4factions_bell");
                UnityEngine.Object.DontDestroyOnLoad(go);
                _source = go.AddComponent<AudioSource>();
                _source.spatialBlend = 0f;
                _source.playOnAwake = false;
            }

            if (_source.outputAudioMixerGroup == null)
                foreach (var s in UnityEngine.Object.FindObjectsOfType<AudioSource>())
                    if (s.outputAudioMixerGroup != null)
                    {
                        _source.outputAudioMixerGroup = s.outputAudioMixerGroup;
                        break;
                    }

            _source.PlayOneShot(_bell);
            Plugin.Note($"altar: the bell is struck, playing {_source.isPlaying}, mixer group {_source.outputAudioMixerGroup?.name ?? "none"}");
        }

        public static void PanelFilled(KingArt.UI.DataBindingItems.InGameHud.InfoCard.InfoCardViewModel __instance)
        {
            _panel = __instance;
            _shown = null;
        }

        /// <summary>The number in the building's panel, behind its name.</summary>
        static void Panel()
        {
            if (_panel == null || !_now.Known.TryGetValue(_panel._mainSelectionEntityId, out var k) || !k.finished) return;
            var text = Say.T("{0}: {1} of {2}", k.name, k.given, k.full);
            if (_panel._entityName == text) return;
            _panel.EntityName = text;
            if (_shown != text) Plugin.Note($"altar: the panel says \"{text}\"");
            _shown = text;
        }

        /// <summary>The unit's card, in the building's queue and in the squad bar, counts seconds that do not run: there the share given, in per cent, until the bell tolls.</summary>
        public static void Card(KingArt.UI.DataBindingItems.InGameHud.InProductionUnitsViewModel __instance) => Share(__instance, __instance._productionProgressActor);

        public static void BarCard(KingArt.UI.DataBindingItems.InGameHud.QueueUnitCardViewModel __instance) => Share(__instance, __instance._actor);

        static void Share(KingArt.UI.ViewModels.BaseInteractableViewModel card, KingArt.BattleLib.Actors.Production.ProductionProgressActor actor)
        {
            if (!_any || actor == null) return;
            try
            {
                if (_now.Meters.TryGetValue((int)actor._productionProgressModelId, out var text) && card.Timer != text) card.Timer = text;
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static int Offered()
        {
            var now = _now;
            if (now.Open.Count == 0) return -1;
            var sel = KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>();
            if (sel == null) return -1;
            int over = Transports.TestHover;
            if (over < 0 && !sel.IsHoveringOverAlly(out over, true)) return -1;
            if (!now.Open.Contains(over)) return -1;
            var l = sel.CurrentlySelectedEntities;
            for (int i = 0; i < l.Count; i++)
                if (now.Givers.Contains(l[i])) return over;
            return -1;
        }

        /// <summary>Right click with units selected: on an altar it sends the infantry in, and nobody else.</summary>
        public static bool RightClick(bool __0, bool __1, ref bool __result)
        {
            if (!_any || !Transports.Clicked(__0, __1)) return true;
            try
            {
                int altar = Offered();
                if (altar < 0) return true;
                Transports.Order(altar, KingArt.GameCore.ServiceLocator.GetService<KingArt.Battle.IBattleManager>()?.BattleInput?.QueueOrder ?? false);
                Plugin.Note($"altar: right click on #{altar}: the selected squads go in");
                __result = true;
                return false;
            }
            catch (Exception e)
            {
                Oops(e);
                return true;
            }
        }

        public static void Cursor(KingArt.Input.InputModes.UnitMovementInputMode __instance, ref KingArt.Cursor.CursorState __result)
        {
            if (!_any) return;
            try
            {
                Transports.Movement = __instance;
                if (Offered() >= 0) __result = KingArt.Cursor.CursorState.Enter;
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }
    }
}
