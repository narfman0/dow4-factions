using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using HarmonyLib;
using KingArt.BattleLib.Factions;
using KingArt.Entities.Components;
using UnityEngine;
using Vector2D = Vectrics.Vector2D;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] Deaths = "slot>unit>foe+foe|slot>unit|..."): units die one after the other, no computer plays.
    /// With foes: they are spawned 13 m east of the unit for slot 4, its health is set to DeathsHealth, they shoot it dead, and it is
    /// filmed until some seconds after it is gone (debug/uf_NN_unit_ms.rgbz, tools/death_sheet.py). Without foes: up to four such
    /// entries in a row stand together and are killed by order, filmed from afar, for the times in the log ("vehicle dies", "vehicle gone").
    /// A unit of a pack brings that pack to its slot, so one battle shows several packs of one donor (install them with PACKS).
    /// "!slot>..." shows the scene the old way ([Test] VehicleDeaths=false), to compare.
    /// The simulation is read and ordered about in front of a tick only (see UnitFilm).
    /// </summary>
    internal static class DeathTest
    {
        sealed class One
        {
            public int Slot, Unit = -1;
            public string Id;
            public string[] Foes;
            public bool Before;
            public float X, Y, Killed = -1f, Gone = -1f;
        }

        internal static string Spec = "";
        internal static float X = 104f, Y = -300f, Health = 0.04f;
        internal static bool On => Spec.Length > 0;
        const int FoeSlot = 4;

        static readonly List<List<One>> Steps = new List<List<One>>();
        static readonly ConcurrentQueue<Action> Jobs = new ConcurrentQueue<Action>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly HashSet<int> Old = new HashSet<int>();
        static volatile List<int> _foes = new List<int>();
        static int _i = -1, _errors, _hooked0;
        static float _t, _wait, _next, _ask, _shot;
        static bool _live, _over, _fight;
        static float _closed;
        static bool _cleared;
        static float _ground = 4f;
        static Instance _inst;
        static Vector3 _from, _look, _at;

        internal static void Install(Harmony h)
        {
            if (!On) return;
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(DeathTest), nameof(BeforeTick)));
            foreach (var part in Spec.Split('|', StringSplitOptions.RemoveEmptyEntries))
            {
                var p = part.Split('>');
                if (p.Length < 2 || !int.TryParse(p[0].TrimStart('!'), out int slot)) { Plugin.Note("deaths: not understood: " + part); continue; }
                var o = new One { Slot = slot, Before = p[0].StartsWith('!'), Id = p[1].Trim(), Foes = p.Length > 2 ? p[2].Split('+', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries) : Array.Empty<string>() };
                var last = Steps.Count > 0 ? Steps[Steps.Count - 1] : null;
                if (o.Foes.Length == 0 && last != null && last[0].Foes.Length == 0 && last.Count < 4) last.Add(o);
                else Steps.Add(new List<One> { o });
            }

            Plugin.Note($"deaths: {Steps.Count} scenes");
        }

        internal static void Reset()
        {
            _i = -1;
            _live = _over = false;
            _wait = 0f;
            _hooked0 = Overlay.Hooked;
        }

        public static void BeforeTick()
        {
            while (Jobs.TryDequeue(out var j))
            {
                try
                {
                    j();
                }
                catch (Exception e)
                {
                    if (_errors++ < 20) Notes.Enqueue("deaths: the simulation refused: " + e.Message);
                }
            }
        }

        internal static void Tick(float dt)
        {
            if (!On || _over || Lobby.CurrentGame == null) return;
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
            if (!_live)
            {
                _wait += dt;
                if ((Overlay.Hooked == _hooked0 && _wait < 45f) || _wait < 12f) return;
                _live = true;
                Next();
            }

            try
            {
                Step(dt);
            }
            catch (Exception e)
            {
                Plugin.Note("deaths: scene failed: " + e);
                Next();
            }
        }

        static void Next()
        {
            if (_i >= 0)
            {
                var foes = _foes;
                foreach (int f in foes) Lobby.CurrentGame.RemoveUnit(f);
                foreach (var o in Steps[_i])
                    if (o.Unit >= 0 && o.Gone < 0f) Lobby.CurrentGame.RemoveUnit(o.Unit);
            }

            _foes = new List<int>();
            _i++;
            _t = _next = _ask = _shot = 0f;
            _fight = false;
            _inst = null;
            _closed = 0f;
            _cleared = false;
            if (_i < Steps.Count)
            {
                Overlay.VehicleDeaths = !Steps[_i][0].Before;
                return;
            }

            _over = true;
            Overlay.VehicleDeaths = true;
            Plugin.Note("deaths: all scenes done");
            var dir = System.IO.Path.Combine(BepInEx.Paths.BepInExRootPath, "autoplay", "cmd");
            System.IO.Directory.CreateDirectory(dir);
            System.IO.File.WriteAllText(System.IO.Path.Combine(dir, "deaths-done.txt"), "quit");
        }

        static void Step(float dt)
        {
            var list = Steps[_i];
            bool film = list[0].Foes.Length > 0;
            float was = _t;
            _t += dt;
            if (was == 0f)
            {
                SpawnTest.Look(X, Y);
                var slots = new HashSet<int>(list.Select(o => o.Slot)) { FoeSlot };
                Jobs.Enqueue(() =>
                {
                    Old.Clear();
                    foreach (int s in slots) foreach (int u in SimRead.Units(s)) Old.Add(u);
                });
                return;
            }

            // two seconds for the ones before to leave
            if (was < 2f && _t >= 2f)
            {
                for (int k = 0; k < list.Count; k++)
                {
                    var o = list[k];
                    var pack = Packs.OfKey(o.Id);
                    if (pack != null && Packs.ForSlot(o.Slot) != pack) Packs.Assign(o.Slot, pack);
                    o.X = X + (film ? 0f : (k % 2) * 16f - 8f);
                    o.Y = Y + (film ? 0f : (k / 2) * 16f - 8f);
                    Lobby.CurrentGame.SpawnUnit(o.Id, (BattleSlotId)o.Slot, 0, new Vector2D(o.X, o.Y), film ? (float)(Math.PI / 2) : 0f, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                }

                return;
            }

            if (_t >= _ask)
            {
                _ask = _t + 0.1f;
                Jobs.Enqueue(() => Read(list));
            }

            if (_t < 6f) return;
            // the unit goes at once, a vehicle's own entity and wreck stay some seconds longer
            _closed = Overlay.WrecksOpen > 0 ? 0f : _closed + dt;
            if (!_cleared && _closed > 2f && list.All(o => o.Unit < 0 || o.Gone >= 0f)) Clear();
            if (!film && _t >= _shot)
            {
                _shot = _t + 0.2f;
                float ground = Overlay.All.Where(i => i.Shown && i.Holder != null && (i.BodyPos - new Vector3(X, i.BodyPos.y, -Y)).magnitude < 20f).Select(i => i.BodyPos.y).DefaultIfEmpty(_ground).First();
                _ground = ground;
                UnitFilm.Frame(new Vector3(X + 4f, ground + 20f, -Y - 30f), new Vector3(X, ground, -Y), _i, "group", (int)(_t * 1000f));
            }

            if (film) Film(list[0]);
            else if (list.All(o => o.Unit < 0 || (o.Gone >= 0f && _t > o.Gone + 2f)) && _closed > 3f && _t > 7f || _t > 40f)
            {
                foreach (var o in list)
                    Plugin.Note($"deaths: {o.Id} slot {o.Slot}: {(o.Unit < 0 ? "never there" : o.Gone < 0f ? "still there" : $"unit #{o.Unit} gone {o.Gone - o.Killed:0.0} s after the kill")}");
                Next();
            }
        }

        /// <summary>The remains are destroyed as by a tank that runs them over: our body has to go with them, and the next scene is not in the way.</summary>
        static void Clear()
        {
            _cleared = true;
            var ids = new List<int>();
            foreach (var go in Overlay.AllRemains)
            {
                if (go == null || !go.activeInHierarchy) continue;
                var info = go.GetComponent<EntityInfoComponent>();
                if (info != null && info.EntityId >= 0) ids.Add(info.EntityId);
            }

            Overlay.AllRemains.Clear();
            Plugin.Note($"deaths: {ids.Count} remains destroyed at {_t:0.0} s");
            if (ids.Count == 0) return;
            Jobs.Enqueue(() =>
            {
                foreach (int e in ids)
                    if (SimRead.Alive(e)) KingArt.BattleLib.Battle.DestructiblesSystem.RemoveDestructible(e, KingArt.BattleLib.Public.Systems.RemoveDestructibleType.Destroy, 1f, new Vector2D(1f, 0f));
            });
        }

        /// <summary>Simulation thread: who is there, who is gone; the unfilmed ones are killed here.</summary>
        static void Read(List<One> list)
        {
            float t = _t;
            foreach (var o in list)
            {
                if (o.Unit < 0)
                {
                    // by place: a pack's slot turns a donor's id into its own
                    foreach (int u in SimRead.Units(o.Slot))
                        if (!Old.Contains(u) && SimRead.At(u, out float x, out float y) && Math.Abs(x - o.X) < 7f && Math.Abs(y - o.Y) < 7f && !list.Exists(z => z.Unit == u))
                        {
                            o.Unit = u;
                            Notes.Enqueue($"deaths: {o.Id} slot {o.Slot} is {SimRead.Name(u)}");
                            break;
                        }

                    continue;
                }

                if (o.Gone < 0f && !SimRead.Alive(o.Unit))
                {
                    o.Gone = t;
                    Notes.Enqueue($"deaths: {o.Id} #{o.Unit} is gone from the simulation at {t:0.0} s");
                }

                if (o.Foes.Length > 0 || o.Killed >= 0f || t < 6f) continue;
                o.Killed = t;
                int id = o.Unit;
                if (KingArt.BattleLib.Battle.CombatSystem.TryGetDamageModelId(id, out var dm)) KingArt.BattleLib.Battle.CombatSystem.SetHealthRatio(dm, 0.002f);
                Main.Enqueue(() => Lobby.CurrentGame.RequestKillEntity(KingArt.BattleLib.Entities.EntityType.Unit, id));
            }

            var foes = new List<int>();
            foreach (int u in SimRead.Units(FoeSlot))
                if (!Old.Contains(u)) foes.Add(u);
            _foes = foes;
        }

        static readonly ConcurrentQueue<Action> Main = new ConcurrentQueue<Action>();

        internal static void Drain()
        {
            while (Main.TryDequeue(out var a)) a();
        }

        static Instance Find(One o)
        {
            foreach (var i in Overlay.All)
                if (i.Slot == o.Slot && i.Shown && !i.Downed && i.Holder != null && i.Born > 0f && !i.Id.StartsWith("bdg_", StringComparison.Ordinal) &&
                    (i.Root.position - new Vector3(o.X, i.Root.position.y, -o.Y)).magnitude < 12f) return i;
            return null;
        }

        static void Film(One o)
        {
            if (!_fight)
            {
                _inst = Find(o);
                if ((_inst == null || o.Unit < 0) && _t < 20f) return;
                if (_inst == null || o.Unit < 0)
                {
                    Plugin.Note($"deaths: {o.Id}: {(o.Unit < 0 ? "never there" : "not drawn")}, left out");
                    Next();
                    return;
                }

                _fight = true;
                float h = Math.Max(_inst.Height, 4.5f);
                var here = _inst.Holder.transform.position;
                _at = _inst.BodyPos;
                _look = here + Vector3.up * (h * 0.35f);
                _from = here + new Vector3(4f, 0f, 0f) + new Vector3(0.45f, 0.45f, -1f) * (h * 3.0f);
                for (int k = 0; k < o.Foes.Length; k++)
                    Lobby.CurrentGame.SpawnUnit(o.Foes[k], (BattleSlotId)FoeSlot, 0, new Vector2D(o.X + 15f + k / 4 * 8f, o.Y + (k % 4 - (Math.Min(4, o.Foes.Length) - 1) * 0.5f) * 8f), (float)(-Math.PI / 2), 1f,
                        KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                int unit = o.Unit;
                Jobs.Enqueue(() =>
                {
                    if (!KingArt.BattleLib.Battle.CombatSystem.TryGetDamageModelId(unit, out var dm)) { Notes.Enqueue("deaths: no health to change"); return; }
                    KingArt.BattleLib.Battle.CombatSystem.SetHealthRatio(dm, Health);
                    Notes.Enqueue($"deaths: #{unit} health set to {SpawnTest.Health(unit)}");
                });
                Plugin.Note($"deaths {_i:00}: film of {o.Id} #{o.Unit}, model {_inst.Spec.Name} e{_inst.Entity} h {_inst.Height:0.0}, at {_t:0.0} s");
                _shot = _t;
            }

            if (_t >= _next)
            {
                _next = _t + 1f;
                int unit = o.Unit;
                var foes = _foes;
                if (o.Gone < 0f)
                    Jobs.Enqueue(() =>
                    {
                        if (!SimRead.Alive(unit)) return;
                        foreach (int f in foes)
                            if (SimRead.Alive(f)) KingArt.BattleLib.Battle.BehaviourSystem.OrderAttack(f, unit);
                        Notes.Enqueue($"deaths: #{unit} health {SpawnTest.Health(unit)}, {foes.Count} enemies");
                    });
            }

            if (_t >= _shot)
            {
                _shot = Math.Max(_shot + 1f / 15f, _t);
                // a commander charges: the camera goes to where he fights
                if (_inst != null && (_inst.BodyPos - _at).magnitude > 5f)
                {
                    var d = _inst.BodyPos - _at;
                    _at += d;
                    _from += d;
                    _look += d;
                }

                UnitFilm.Frame(_from, _look, _i, (_inst?.Spec.Name ?? "x").Replace("_", ""), (int)(_t * 1000f));
            }

            if ((o.Gone >= 0f && _t > o.Gone + 7f && (_closed > 7f || _t > o.Gone + 30f)) || _t > 60f)
            {
                Plugin.Note($"deaths {_i:00}: {o.Id} {(o.Gone < 0f ? "DID NOT DIE" : $"gone at {o.Gone:0.0} s")}, film over at {_t:0.0} s");
                Next();
            }
        }

        /// <summary>For the log: the time in the film of the running scene.</summary>
        internal static string Clock => On && _i >= 0 && !_over ? $" [scene {_i:00} at {_t:0.00} s]" : "";
    }
}
