using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Threading;
using HarmonyLib;
using KingArt.BattleLib.Factions;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] UnitFilm = "unit id=model|..."): films units of the spawn slot in the running battle, in real time: an
    /// upgrade bought and finished (BuyUpgrade), a walk past a standing camera, a fight; or with "unit id=model=ability>target" one
    /// ability, used by order; or with "unit id=model=bought>upgrade>new model" a weapon as a player buys it: before, after (the
    /// wait between is not filmed), a walk, a fight. Orders go to the simulation, so what
    /// is seen is the game's own movement and melee. UnitFilmScenes picks the scenes (walk, retreat, fight). Frames: debug/uf_NN_scene_mmmmmm.rgbz (mmmmmm = milliseconds; zlib, 1280x720
    /// RGB24, bottom row first).
    /// The simulation runs on a thread of its own and stops the match when its tables are read from another one at the wrong
    /// moment (CombatSystem.GetMaxHealth: "Collection was modified"), so everything asked of KingArt.BattleLib.Battle runs in
    /// front of its next tick (Post), and this class works with the answers.
    /// </summary>
    internal static class UnitFilm
    {
        internal static string Spec = "";
        internal static string[] Foes = Array.Empty<string>();
        /// <summary>Which scenes each unit gets. With "retreat" (back over the way it walked) all fights come last, so that no enemy is left near a walk.</summary>
        internal static string[] Kinds = { "walk", "fight" };
        /// <summary>Seconds between two pictures ([Test] FilmRate); 0 = every frame of the game.</summary>
        internal static float Step = 1f / 24f;
        internal static float Walk = 26f;
        /// <summary>How far away the enemies of a fight start; 0 = 13 m, 24 m with "retreat".</summary>
        internal static float FoesAt;
        internal static bool On => Spec.Length > 0;
        /// <summary>For Pace: a scene is being filmed or about to be; all are through and written.</summary>
        internal static bool Filming => On && _wanted && !_hold && (_scenes == null || _i < _scenes.Count);
        internal static bool Done => !On || (_scenes != null && _i >= _scenes.Count && Frames.Count == 0);
        static bool _wanted;

        class Scene
        {
            public string Kind, Unit, Model, Ability, Target, Upgrade;
            public string[] Friends;
            public bool Made;
            public int After = -1, Before;
            public float Length;
        }

        static List<Scene> _scenes;
        static int _i = -1, _n, _frames, _target = -1, _swapAt;
        static float _s, _next, _wait, _nextOrder, _nextNote, _gone;
        static int _downNote = -1;
        static bool _ready, _hud1, _hud2, _bought;
        static float _swapped;
        static Vector3 _look, _from;
        static Vectrics.Vector2D _start;
        static Instance _inst;
        static GameObject _go;
        static Camera _cam;
        static RenderTexture _rt;
        static Texture2D _tex;

        /// <summary>What the simulation last said about a unit.</summary>
        class Known
        {
            public int Member = -1;
            public float X, Y;
            public string Health = "?";
        }

        static readonly ConcurrentQueue<Action> Jobs = new ConcurrentQueue<Action>();
        static volatile Dictionary<int, Known> _known = new Dictionary<int, Known>();
        static volatile string _jobError;
        static float _nextAsk;
        static readonly BlockingCollection<(string file, byte[] data)> Frames = new BlockingCollection<(string, byte[])>(80);
        internal static int Unwritten => Frames.Count;
        static int _dropped;
        internal static int Dropped => _dropped;
        /// <summary>The last picture taken and the game's frame it was taken in (DonorWatch).</summary>
        internal static string LastPicture = "";
        internal static int LastPictureFrame = -1;
        static bool _writers;

        internal static void Install(Harmony h)
        {
            if (!On) return;
            var m = AccessTools.Method(typeof(KingArt.BattleLib.Battle), "ComputeTick");
            h.Patch(m, prefix: new HarmonyMethod(typeof(UnitFilm), nameof(BeforeTick)));
            Plugin.Note("unit film: orders and questions run in front of Battle.ComputeTick");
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
                    _jobError = e.Message;
                }
            }
        }

        static void Ask(List<int> ids)
        {
            Jobs.Enqueue(() =>
            {
                var r = new Dictionary<int, Known>();
                foreach (var id in ids)
                {
                    var k = new Known();
                    if (KingArt.BattleLib.Battle.UnitSystem.TryGetMemberInfo(id, 0, out int member, out _, out _)) k.Member = member;
                    if (KingArt.BattleLib.Battle.SpatialSystem.TryGetPosition(id, out var at)) { k.X = at.X; k.Y = at.Y; }
                    k.Health = SpawnTest.Health(id);
                    r[id] = k;
                }

                _known = r;
            });
        }

        internal static void Reset()
        {
            _scenes = null;
            _i = -1;
            _wait = 0f;
            _inst = null;
        }

        static void Build()
        {
            _scenes = new List<Scene>();
            foreach (var part in Spec.Split('|'))
            {
                var p = part.Split('=');
                if (p.Length != 2 && p.Length != 3) continue;
                string unit = p[0].Trim(), model = p[1].Trim();
                if (p.Length == 3)
                {
                    // unit=model=ability>target[>upgrade that brings it[>unit id+unit id: own units beside it]]
                    var a = p[2].Split('>');
                    if (a[0].Trim() == "bought" && a.Length == 3)
                    {
                        _scenes.Add(new Scene { Kind = "bought", Unit = unit, Model = model, Upgrade = a[1].Trim(), Target = a[2].Trim(), Friends = Array.Empty<string>() });
                        continue;
                    }

                    string to = a.Length > 1 ? a[1].Trim() : "self";
                    _scenes.Add(new Scene
                    {
                        Kind = "ability", Unit = unit, Model = model, Ability = a[0].Trim(), Target = to, Upgrade = a.Length > 2 ? a[2].Trim() : "",
                        Friends = a.Length > 3 ? a[3].Split('+', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries) : Array.Empty<string>(), Length = to == "passive" ? 28f : 13f
                    });
                    continue;
                }

                if (unit == SpawnTest.BuyTarget)
                {
                    _scenes.Add(new Scene { Kind = "upgrade", Unit = SpawnTest.BuyUnit, Model = "", Length = 75f });
                }

                if (Kinds.Contains("walk")) _scenes.Add(new Scene { Kind = "walk", Unit = unit, Model = model, Length = 7.5f });
                if (Kinds.Contains("retreat")) _scenes.Add(new Scene { Kind = "retreat", Unit = unit, Model = model, Length = 6f });
                if (Kinds.Contains("fight")) _scenes.Add(new Scene { Kind = "fight", Unit = unit, Model = model, Length = 16f });
            }

            if (Kinds.Contains("retreat")) _scenes = _scenes.OrderBy(s => s.Kind == "fight" ? 1 : 0).ToList();   // OrderBy keeps the order of equals
        }

        static Instance Find(int unitId, string model)
        {
            if (!_known.TryGetValue(unitId, out var k) || k.Member < 0) return null;
            foreach (var i in Overlay.All)
                if (i.Entity == k.Member && i.Holder != null && i.Shown && (model.Length == 0 || i.Spec.Name == model)) return i;
            return null;
        }

        /// <summary>A unit that is one vehicle (the primarch) is not listed under its unit id: found by the model drawn for it.</summary>
        static List<int> Drawn(string model)
        {
            var r = new List<int>();
            if (model.Length == 0) return r;
            foreach (var i in Overlay.All)
                if (i.Slot == SpawnTest.Slot && i.Holder != null && i.Spec.Name == model && KingArt.BattleLib.Battle.UnitSystem.TryGetUnit(i.Entity, out int unit) && !r.Contains(unit)) r.Add(unit);
            return r;
        }

        static List<int> FoesAlive()
        {
            var r = new List<int>();
            foreach (var f in new HashSet<string>(Foes)) r.AddRange(SpawnTest.OfSlot(f, SpawnTest.EnemySlot));
            return r;
        }

        /// <summary>Called every frame once the test units are spawned (t = seconds since then).</summary>
        internal static void Tick(float dt, float t)
        {
            if (!On || t < 6f) return;
            _wanted = true;
            if (_scenes == null && !Pace.Ready) return;
            try
            {
                if (_scenes == null)
                {
                    Build();
                    Next();
                }

                var act = _onMain;
                if (act != null)
                {
                    _onMain = null;
                    act();
                }

                if (_i >= _scenes.Count) return;
                Run(_scenes[_i], dt);
                EffectWatch.Tick(_s, _look);
            }
            catch (Exception e)
            {
                Plugin.Note("unit film failed: " + e);
                Next();
            }
        }

        static void Next()
        {
            _i++;
            _s = 0f;
            _next = 0f;
            _wait = 0f;
            _nextOrder = 0f;
            _nextNote = 0f;
            _gone = 0f;
            _frames = 0;
            _ready = false;
            _target = -1;
            _swapped = 0f;
            _hud1 = _hud2 = _bought = false;
            _inst = null;
            if (_i == _scenes.Count) Plugin.Note("unit film: all scenes done");
        }

        static void Run(Scene sc, float dt)
        {
            if (sc.Kind == "bought")
            {
                Bought(sc, dt);
                return;
            }

            var ids = SpawnTest.OfSlot(sc.Unit, SpawnTest.Slot);
            if (sc.Kind == "upgrade" && ids.Count == 0) ids = SpawnTest.OfSlot(SpawnTest.BuyTarget, SpawnTest.Slot);
            if (ids.Count == 0) ids = Drawn(sc.Model);
            if (_ready && sc.Kind == "fight" && (ids.Count == 0 || _gone > 0f))
            {
                // it died in the scene: keep filming the place, for the death clip and what lies there after it
                _s += dt;
                if (_gone == 0f)
                {
                    _gone = _s;
                    Plugin.Note($"unit film {_n:00}: {sc.Model} is gone from the simulation at {_s:0.0}s, model {(_inst == null ? "-" : _inst.State)}");
                }

                if (_s >= _next)
                {
                    _next = Math.Max(_next + Step, _s);
                    Shoot(sc);
                }

                if (_s < _gone + 7f) return;
                Plugin.Note($"unit film {_n:00} {sc.Kind} done: {_frames} frames in {_s:0.0} s, died at {_gone:0.0}s");
                Next();
                return;
            }

            if (sc.Kind == "ability")
            {
                // every one of these scenes on the same clean ground: its units come and go with it
                if (!sc.Made)
                {
                    sc.Made = true;
                    foreach (int i in ids) sc.After = Math.Max(sc.After, i);   // the slot's older squads of the kind are not the film's
                    int k = 0;
                    foreach (var u in new List<string> { sc.Unit }.Concat(sc.Friends))
                    {
                        float dx = k == 0 ? 0f : -5f, dy = k == 0 ? 0f : k % 2 == 1 ? 9f : -9f;
                        k++;
                        Lobby.CurrentGame.SpawnUnit(u, (BattleSlotId)SpawnTest.Slot, 0, new Vectrics.Vector2D(SpawnTest.X + dx, SpawnTest.Y + dy), (float)(Math.PI / 2), 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                    }

                    return;
                }

                ids.RemoveAll(i => i <= sc.After);
                if (ids.Count > 0) Ability(sc, ids[0], dt);
                else if ((_gone += dt) > 8f)
                {
                    Plugin.Note($"unit film: ability {sc.Unit}: {(_ready ? $"dead after {_s:0.0} s" : "not there")}");
                    Clear(sc, -1);
                    Next();
                }

                return;
            }

            if (ids.Count == 0)
            {
                Plugin.Note($"unit film: {sc.Kind} {sc.Unit}: no such unit, left out");
                Next();
                return;
            }

            int id = ids[0];
            _nextAsk -= dt;
            if (_nextAsk <= 0f || !_known.ContainsKey(id))
            {
                _nextAsk = 0.2f;
                var ask = new List<int> { id };
                if (sc.Kind == "fight") ask.AddRange(FoesAlive());
                Ask(ask);
            }

            if (_jobError != null)
            {
                Plugin.Note("unit film: the simulation refused: " + _jobError);
                _jobError = null;
            }

            if (!_known.TryGetValue(id, out var known)) return;
            var at = new Vectrics.Vector2D(known.X, known.Y);
            if (!_ready)
            {
                // the game only makes puppets for what its own camera sees
                if (_wait == 0f) SpawnTest.Look(at.X + (sc.Kind == "walk" ? Walk * 0.4f : sc.Kind == "retreat" ? Walk * -0.4f : 0f), at.Y);
                _wait += dt;
                _inst = Find(id, sc.Model);
                if (_wait < 3f || (_inst == null && _wait < 15f)) return;
                if (_inst == null)
                {
                    Plugin.Note($"unit film: {sc.Kind} {sc.Unit}: model {sc.Model} not drawn, left out");
                    Next();
                    return;
                }

                _ready = true;
                _n++;
                _start = at;
                float h = Math.Max(_inst.Height, 4.5f);
                var here = _inst.Holder.transform.position;
                _look = here + Vector3.up * (h * 0.45f);
                // map x = world x, map y = - world z: the walk goes along +x, the camera stands south of it
                if (sc.Kind == "walk") _from = here + new Vector3(Walk * 0.55f, 0f, 0f) + new Vector3(0.25f, 0.24f, -1f) * (h * 3.0f);
                else if (sc.Kind == "retreat") _from = here + new Vector3(Walk * -0.55f, 0f, 0f) + new Vector3(-0.25f, 0.24f, -1f) * (h * 3.0f);
                else if (sc.Kind == "fight") _from = here + new Vector3(5f, 0f, 0f) + new Vector3(0.45f, 0.42f, -1f) * (h * 3.1f);
                else _from = here + new Vector3(0.9f, 0.4f, -1f) * 15f;
                Plugin.Note($"unit film {_n:00} {sc.Kind}: unit #{id} {KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityIdentifier(id)}, model {_inst.Spec.Name}, at {at.X:0.0},{at.Y:0.0}, health {known.Health}");
                if (sc.Kind == "walk")
                {
                    var to = new Vectrics.Vector2D(at.X + Walk, at.Y);
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderMoveTo(id, to, new Vectrics.Vector2D(1f, 0f)));
                }
                else if (sc.Kind == "retreat")
                {
                    var to = new Vectrics.Vector2D(at.X - Walk * 1.5f, at.Y);
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderRetreat(id, to, true));
                }
                else if (sc.Kind == "fight")
                {
                    int k = 0;
                    foreach (var f in Foes)
                    {
                        Lobby.CurrentGame.SpawnUnit(f, (BattleSlotId)SpawnTest.EnemySlot, 0, new Vectrics.Vector2D(at.X + (FoesAt > 0f ? FoesAt : Kinds.Contains("retreat") ? 24f : 13f), at.Y + (k++ - (Foes.Length - 1) * 0.5f) * 8f), 180f, 1f,
                            KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                    }
                }
            }

            _s += dt;
            if (sc.Kind == "upgrade") Upgrade(sc, id);
            else if (sc.Kind == "fight" && _s >= _nextOrder)
            {
                _nextOrder = _s + 1f;
                var foes = FoesAlive();
                int best = -1;
                float bd = 1e9f;
                foreach (var f in foes)
                {
                    if (!_known.TryGetValue(f, out var p)) continue;
                    float d = (p.X - at.X) * (p.X - at.X) + (p.Y - at.Y) * (p.Y - at.Y);
                    if (d < bd) { bd = d; best = f; }
                }

                if (best >= 0 && !foes.Contains(_target))
                {
                    _target = best;
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderAttack(id, best));
                    Plugin.Note($"unit film {_n:00}: attack order on #{best} at {Math.Sqrt(bd):0.0} m");
                }
            }

            if (_s >= _nextNote)
            {
                _nextNote = _s + 1f;
                var foes = sc.Kind == "fight" ? FoesAlive() : null;
                var fh = new List<string>();
                if (foes != null)
                    foreach (var f in foes) fh.Add($"#{f} {(_known.TryGetValue(f, out var fk) ? fk.Health : "-")}");
                Plugin.Note($"unit film {_n:00} {_s:0.0}s: {KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityIdentifier(id)} at {at.X:0.0},{at.Y:0.0}, health {known.Health}, " +
                            $"model {(_inst == null ? "-" : _inst.Spec.Name + " " + _inst.State + " speed " + _inst.Speed.ToString("0.0") + " clip " + (_inst.Clip == null ? "-" : _inst.Clip.Name) + " at " + _inst.Rate.ToString("0.00") + "x")}{(foes != null ? "; enemies " + string.Join(", ", fh) : "")}");
            }

            // the puppet is another one after the swap, or comes back from the pool
            if (_inst == null || _inst.Holder == null || !_inst.Shown) _inst = Find(id, sc.Model) ?? _inst;
            if (_s >= _next)
            {
                _next = Math.Max(_next + Step, _s);
                Shoot(sc);
            }

            if (_s < sc.Length && !(sc.Kind == "upgrade" && _swapped > 0f && _s > _swapped + 6f)) return;
            Plugin.Note($"unit film {_n:00} {sc.Kind} done: {_frames} frames in {_s:0.0} s ({_dropped} dropped so far), moved {Math.Sqrt((at.X - _start.X) * (at.X - _start.X) + (at.Y - _start.Y) * (at.Y - _start.Y)):0.0} m");
            Next();
        }

        static volatile string _abilityNote;
        /// <summary>The enemies of the ability scenes, as the simulation knows them.</summary>
        static volatile List<int> _near = new List<int>();
        static volatile bool _used, _asked, _stop;
        static bool _foes, _hudShot;
        static float _usedAt, _nextTry;

        /// <summary>
        /// One ability, used the way a player uses it (Game.Select, Game.UseAbility): the unit stands, enemies stand near it or where
        /// it will land, the ability is asked for after 2.5 s and filmed on for the rest of the scene. "target": self, enemy, or metres
        /// east of the unit. An upgrade named with it is bought first. The game's own screen is saved 0.8 s after the use.
        /// </summary>
        static void Ability(Scene sc, int id, float dt)
        {
            var slot = (BattleSlotId)SpawnTest.Slot;
            var note = _abilityNote;
            if (note != null)
            {
                _abilityNote = null;
                Plugin.Note($"unit film {_n + (_ready ? 0 : 1):00}: {note}");
            }

            _nextAsk -= dt;
            if (_nextAsk <= 0f || !_known.ContainsKey(id))
            {
                _nextAsk = 0.2f;
                Jobs.Enqueue(() =>
                {
                    var l = new List<int>();
                    foreach (int e in SimRead.Units(SpawnTest.EnemySlot))
                        if (SimRead.Far(e, SpawnTest.X, SpawnTest.Y) < 70f) l.Add(e);
                    _near = l;
                });
                var ask = new List<int> { id };
                ask.AddRange(_near);
                Ask(ask);
            }

            if (!_known.TryGetValue(id, out var known)) return;
            float away = float.TryParse(sc.Target, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out float m) ? m : 0f;
            if (!_ready)
            {
                if (_wait == 0f)
                {
                    _used = _asked = _stop = _foes = _hudShot = false;
                    _usedAt = 0f;
                    _nextTry = 2.5f;
                    // a squad's leader upgrade needs its first veterancy level
                    if (sc.Upgrade.Length > 0) Lobby.CurrentGame.VeterancyLevelUp(id);
                    SpawnTest.Look(known.X + away * 0.5f, known.Y);
                }

                _wait += dt;
                _inst = Find(id, sc.Model);
                // the equipment first: paid for, bought, and the ability there
                if (sc.Upgrade.Length > 0 && !_stop)
                {
                    if (_wait >= _nextTry)
                    {
                        _nextTry = _wait + 1f;
                        Jobs.Enqueue(() =>
                        {
                            if (SimRead.Ability(id, sc.Ability, out _, out _, out _)) { _stop = true; _abilityNote = $"{SimRead.Name(id)} has {sc.Ability} by {sc.Upgrade}"; return; }
                            if (_asked) return;
                            _asked = true;
                            SelectShots.Pay(slot);
                            Buy(id, sc.Upgrade);
                        });
                    }

                    if (_wait < 60f) return;
                    Plugin.Note($"unit film: {sc.Unit} never got {sc.Ability} by {sc.Upgrade}, left out");
                    Next();
                    return;
                }

                if (_wait < 3f || (_inst == null && _wait < 75f)) return;
                if (_inst == null)
                {
                    Plugin.Note($"unit film: ability {sc.Unit}: model {sc.Model} not drawn, left out");
                    Next();
                    return;
                }

                _ready = true;
                _n++;
                sc.Before = Abilities.Count(SpawnTest.Slot, sc.Unit, sc.Ability);
                _start = new Vectrics.Vector2D(known.X, known.Y);
                float h = Math.Max(_inst.Height, 4.5f), reach = Math.Max(away, sc.Target == "enemy" ? 26f : 16f);
                var here = _inst.Holder.transform.position;
                _look = here + new Vector3(reach * 0.5f, h * 0.3f, 0f);
                _from = _look + new Vector3(0.12f, 0.5f, -1f) * Math.Max(h * 2.6f, reach * 1.02f);
                Plugin.Note($"unit film {_n:00} ability: unit #{id} {sc.Unit}, model {_inst.Spec.Name}, {sc.Ability} > {sc.Target}, at {known.X:0.0},{known.Y:0.0}, health {known.Health}");
            }

            _s += dt;
            if (!_foes && _s > 0.3f)
            {
                _foes = true;
                float at = away > 0f ? away : sc.Target == "enemy" ? 28f : 13f;   // spells and grenades are refused to a unit held in melee
                for (int k = 0; k < Foes.Length; k++)
                    Lobby.CurrentGame.SpawnUnit(Foes[k], (BattleSlotId)SpawnTest.EnemySlot, 0, new Vectrics.Vector2D(_start.X + at, _start.Y + (k - (Foes.Length - 1) * 0.5f) * 8f), 180f, 1f,
                        KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
            }

            if (sc.Target != "passive" && !_used && _s >= (sc.Target == "enemy" ? 1.5f : 2.5f) && _s >= _nextOrder && _onMain == null)
            {
                _nextOrder = _s + 0.4f;
                float x = _start.X + away, y = _start.Y;
                Jobs.Enqueue(() =>
                {
                    if (_used) return;
                    int target = sc.Target == "self" ? id : sc.Target == "enemy" ? PlayerOrders.Nearest(x, y) : -1;
                    string why = null;
                    var act = PlayerOrders.UseAbility(new List<int> { id }, sc.Ability, target, x, y, ref why);
                    if (act == null) { _abilityNote = $"{sc.Ability} waits: {why}"; return; }
                    _used = true;
                    _onMain = () =>
                    {
                        act();
                        _usedAt = _s;
                        Plugin.Note($"unit film {_n:00}: USED {sc.Ability} at {(int)(_s * 1000f)} ms by #{id}{why}");
                    };
                });
            }

            if (sc.Target == "passive" && !_hudShot && _s > 1f) Select(id);
            if (sc.Target == "passive" ? !_hudShot && _s > 4f : _usedAt > 0f && !_hudShot && _s > _usedAt + 0.8f)
            {
                _hudShot = true;
                Screen("ability_" + _n.ToString("00") + "_" + sc.Ability);
            }

            if (_s >= _nextNote)
            {
                _nextNote = _s + 1f;
                var fh = new List<string>();
                foreach (var f in _near) fh.Add($"#{f} {(_known.TryGetValue(f, out var fk) ? $"{fk.Health} at {fk.X:0},{fk.Y:0}" : "-")}");
                int members = 0;
                foreach (var i in Overlay.All)
                    if (i.Slot == SpawnTest.Slot && i.Holder != null && !i.Downed && KingArt.BattleLib.Battle.UnitSystem.TryGetUnit(i.Entity, out int unit) && unit == id) members++;
                Plugin.Note($"unit film {_n:00} {_s:0.0}s: at {known.X:0.0},{known.Y:0.0}, health {known.Health}, {members} drawn, model {(_inst == null ? "-" : _inst.State)}; enemies {string.Join(", ", fh)}");
            }

            if (_inst == null || _inst.Holder == null || !_inst.Shown) _inst = Find(id, sc.Model) ?? _inst;
            if (_s >= _next)
            {
                _next = Math.Max(_next + Step, _s);
                Shoot(sc);
            }

            if (_s < sc.Length) return;
            Plugin.Note($"unit film {_n:00} ability done: {_frames} frames in {_s:0.0} s ({_dropped} dropped so far), {(_usedAt > 0f ? $"ordered at {_usedAt:0.0} s" : sc.Target == "passive" ? "passive" : "NEVER ORDERED")}, started by the game {Abilities.Count(SpawnTest.Slot, sc.Unit, sc.Ability) - sc.Before} times (0 without AbilityLog), " +
                        $"moved {Math.Sqrt((known.X - _start.X) * (known.X - _start.X) + (known.Y - _start.Y) * (known.Y - _start.Y)):0.0} m");
            Clear(sc, id);
            Next();
        }

        /// <summary>For Pace: nothing to film while the upgrade is being made.</summary>
        static bool _hold;
        static volatile int _unit = -1;
        static volatile Scene _asking;
        static int _phase, _older;
        static readonly float[] Lengths = { 0f, 2.5f, 0f, 3.5f, 6f, 11f };
        static readonly string[] Phases = { "", "before", "", "after", "walk", "fight" };
        static float _phaseEnd;

        /// <summary>The member of that unit that is drawn with this model.</summary>
        static Instance Wearing(int id, string model)
        {
            foreach (var i in Overlay.All)
                if (i.Slot == SpawnTest.Slot && i.Holder != null && i.Shown && !i.Downed && i.Spec.Name == model && KingArt.BattleLib.Battle.UnitSystem.TryGetUnit(i.Entity, out int unit) && unit == id) return i;
            return null;
        }

        static void Phase(int to, Vector3 from, float up)
        {
            _phase = to;
            _phaseEnd = _s + Lengths[to];
            var here = _inst.Holder.transform.position;
            _look = here + Vector3.up * up;
            _from = here + from;
            Plugin.Note($"unit film {_n:00} bought {Phases[to]}: {_inst.Spec.Name} at {(int)(_s * 1000f)} ms");
        }

        static void Bought(Scene sc, float dt)
        {
            if (_jobError != null)
            {
                Plugin.Note("unit film: the simulation refused: " + _jobError);
                _jobError = null;
            }

            if (!sc.Made)
            {
                sc.Made = true;
                _unit = -1;
                _phase = 0;
                _hold = false;
                Jobs.Enqueue(() =>
                {
                    int last = -1;
                    foreach (int u in SimRead.Units(SpawnTest.Slot)) last = Math.Max(last, u);
                    _older = last;
                    _unit = -1;          // a question of the scene before may have been answered meanwhile, with the unit just removed
                    _asking = sc;
                    _onMain = () => Lobby.CurrentGame.SpawnUnit(sc.Unit, (BattleSlotId)SpawnTest.Slot, 0, new Vectrics.Vector2D(SpawnTest.X, SpawnTest.Y), (float)(Math.PI / 2), 1f,
                        KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                });
                return;
            }

            if (_asking != sc) return;
            _wait += dt;
            _nextAsk -= dt;
            if (_nextAsk <= 0f)
            {
                _nextAsk = 0.25f;
                Jobs.Enqueue(() =>
                {
                    if (_unit < 0 && _asking == sc)
                        foreach (int u in SimRead.Units(SpawnTest.Slot))
                            if (u > _older && SimRead.Id(u) == sc.Unit) _unit = u;
                    var l = new List<int>();
                    foreach (int e in SimRead.Units(SpawnTest.EnemySlot))
                        if (SimRead.Far(e, SpawnTest.X, SpawnTest.Y) < 70f) l.Add(e);
                    _near = l;
                });
                if (_unit >= 0) Ask(new List<int>(_near) { _unit });
            }

            int id = _unit;
            if (id < 0 || !_known.TryGetValue(id, out var known))
            {
                if (_wait < 20f) return;
                Plugin.Note($"unit film: bought {sc.Unit}: not there, left out");
                Clear(sc, id);
                Next();
                return;
            }

            if (_phase == 0)
            {
                if (!_bought)
                {
                    _bought = true;
                    _wait = 0f;
                    Lobby.CurrentGame.VeterancyLevelUp(id);   // a squad's leader upgrade needs its first level
                    SpawnTest.Look(known.X, known.Y);
                    Jobs.Enqueue(() => SelectShots.Pay((BattleSlotId)SpawnTest.Slot));
                }

                _inst = Wearing(id, sc.Model);
                if (_wait < 3f || (_inst == null && _wait < 20f)) return;
                if (_inst == null)
                {
                    Plugin.Note($"unit film: bought {sc.Unit}: model {sc.Model} not drawn, left out");
                    Clear(sc, id);
                    Next();
                    return;
                }

                _ready = true;
                _n++;
                Plugin.Note($"unit film {_n:00} bought: unit #{id} {sc.Unit}, {sc.Upgrade}: {sc.Model} > {sc.Target}");
                Phase(1, new Vector3(1f, 0.42f, -0.75f) * (Math.Max(_inst.Height, 2.6f) * 2.3f), _inst.Height * 0.5f);
                Screen($"bought_{_n:00}_before");
                Buy(id, sc.Upgrade);
            }

            if (_phase == 2)
            {
                _inst = Wearing(id, sc.Target);
                if (_inst == null)
                {
                    if (_wait < 150f) return;
                    _hold = false;
                    Plugin.Note($"unit film {_n:00} bought: {sc.Target} NEVER DRAWN, the scene ends");
                    Clear(sc, id);
                    Next();
                    return;
                }

                if (_hold)
                {
                    _hold = false;                              // back to normal speed, and the puppet has stood for a moment
                    _wait = 148.5f;
                    return;
                }

                if (_wait < 150f) return;
                Phase(3, new Vector3(1f, 0.42f, -0.75f) * (Math.Max(_inst.Height, 2.6f) * 2.3f), _inst.Height * 0.5f);
                Screen($"bought_{_n:00}_after");
            }

            _s += dt;
            if (_inst == null || _inst.Holder == null || !_inst.Shown) _inst = Wearing(id, _phase < 2 ? sc.Model : sc.Target) ?? _inst;
            if (_phase == 5 && _s >= _nextOrder && _near.Count > 0)
            {
                _nextOrder = _s + 1f;
                int best = -1;
                float bd = 1e9f;
                foreach (var f in _near)
                {
                    if (!_known.TryGetValue(f, out var q)) continue;
                    float d = (q.X - known.X) * (q.X - known.X) + (q.Y - known.Y) * (q.Y - known.Y);
                    if (d < bd) { bd = d; best = f; }
                }

                if (best >= 0 && !_near.Contains(_target))
                {
                    _target = best;
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderAttack(id, best));
                }
            }

            if (_s >= _nextNote)
            {
                _nextNote = _s + 1f;
                Plugin.Note($"unit film {_n:00} {_s:0.0}s {Phases[_phase]}: at {known.X:0.0},{known.Y:0.0}, health {known.Health}, " +
                            $"model {(_inst == null ? "-" : _inst.Spec.Name + " " + _inst.State + " clip " + (_inst.Clip == null ? "-" : _inst.Clip.Name))}, {_near.Count} enemies");
            }

            if (_s >= _next)
            {
                _next = Math.Max(_next + Step, _s);
                Shoot(sc);
            }

            if (_s < _phaseEnd) return;
            if (_phase == 1)
            {
                _phase = 2;
                _hold = true;
                _wait = 0f;
                return;
            }

            if (_inst != null && _inst.Holder != null)
            {
                float h = Math.Max(_inst.Height, 3f);
                if (_phase == 3)
                {
                    Phase(4, new Vector3(9f, 0f, 0f) + new Vector3(0.45f, 0.4f, -1f) * (h * 2.8f), h * 0.45f);
                    var to = new Vectrics.Vector2D(known.X + 20f, known.Y);
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderMoveTo(id, to, new Vectrics.Vector2D(1f, 0f)));
                    return;
                }

                if (_phase == 4)
                {
                    Phase(5, new Vector3(4f, 0f, 0f) + new Vector3(0.45f, 0.5f, -1f) * (h * 3f), h * 0.45f);
                    for (int k = 0; k < Foes.Length; k++)
                        Lobby.CurrentGame.SpawnUnit(Foes[k], (BattleSlotId)SpawnTest.EnemySlot, 0, new Vectrics.Vector2D(known.X + 14f, known.Y + (k - (Foes.Length - 1) * 0.5f) * 8f), 180f, 1f,
                            KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);
                    return;
                }
            }

            Plugin.Note($"unit film {_n:00} bought done: {_frames} frames in {_s:0.0} s ({_dropped} dropped so far)");
            Clear(sc, id);
            Next();
        }

        static void Clear(Scene sc, int id)
        {
            foreach (var f in _near) Lobby.CurrentGame.RemoveUnit(f);
            foreach (var u in new HashSet<string>(sc.Friends))
                foreach (var f in SpawnTest.OfSlot(u, SpawnTest.Slot)) if (f != id) Lobby.CurrentGame.RemoveUnit(f);
            if (id >= 0) Lobby.CurrentGame.RemoveUnit(id);
        }

        static void Upgrade(Scene sc, int id)
        {
            if (!_hud1 && _s > 0.5f)
            {
                _hud1 = true;
                Select(id);
            }

            if (!_bought && _s > 3f)
            {
                _bought = true;
                Screen("1_before");
                Buy(id, SpawnTest.BuyUpgrade);
            }

            if (_bought && !_hud2 && _s > 6f)
            {
                _hud2 = true;
                Screen("2_upgrading");
            }

            if (_bought && _swapped == 0f && KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityIdentifier(id) == SpawnTest.BuyTarget)
            {
                _swapped = _s;
                _swapAt = (int)(_s * 1000f);
                _inst = null;
                _known = new Dictionary<int, Known>();
                Select(id);
                Plugin.Note($"unit film {_n:00}: SWAP at {_swapAt} ms");
            }

            if (_swapped > 0f && _hud2 && _s > _swapped + 3f)
            {
                _hud2 = false;
                Screen("3_after");
            }
        }

        static volatile Action _onMain;

        static void Buy(int id, string upgrade)
        {
            var slot = (BattleSlotId)SpawnTest.Slot;
            Jobs.Enqueue(() =>
            {
                var us = KingArt.BattleLib.Battle.UpgradeSystem;
                if (!us.TryGetUpgradeOption(slot, upgrade, out var option) || option == null) throw new Exception("no upgrade option " + upgrade);
                var model = option.ModelId;
                var price = new List<string>();
                foreach (var c in option.UpgradeCost) price.Add($"{c.Amount:0.#} {c.TypeOfResource}");
                float time = option.UpgradeTime;
                var slots = us.GetUpgradeSlots(id);
                for (int i = 0; i < slots.Length; i++)
                    for (int j = 0; j < slots[i].UpgradeOptions.Count; j++)
                        if (slots[i].UpgradeOptions[j].Equals(model))
                        {
                            int sid = slots[i].Id;
                            bool taken = slots[i].SlotState == KingArt.BattleLib.Public.Upgrades.UpgradeSlotState.Installed;
                            _onMain = () =>
                            {
                                if (taken) Lobby.CurrentGame.ReplaceUpgrade(id, slot, model, sid);   // as the game's button: a commander's weapon
                                else Lobby.CurrentGame.StartUpgrade(id, slot, model, sid);
                                Plugin.Note($"unit film: unit #{id} asks for {upgrade}: {string.Join(" + ", price)}, {time:0.#} s");
                            };
                            return;
                        }

                throw new Exception("no upgrade slot of the unit offers " + upgrade);
            });
        }

        static void Select(int id)
        {
            try
            {
                KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(id, true);
            }
            catch (Exception e)
            {
                Plugin.Note("unit film: not selected: " + e.Message);
            }
        }

        static void Screen(string name) => ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, "uf_hud_" + name + ".png"));

        /// <summary>Plain .NET threads: they touch no game object.</summary>
        static void Write()
        {
            foreach (var (file, data) in Frames.GetConsumingEnumerable())
            {
                try
                {
                    using (var f = File.Create(file))
                    using (var z = new ZLibStream(f, System.IO.Compression.CompressionLevel.Fastest))
                        z.Write(data, 0, data.Length);
                }
                catch
                {
                    _dropped++;
                }
            }
        }

        static void Camera_()
        {
            if (_cam == null)
            {
                _go = new GameObject("fac_unit_film_cam");
                UnityEngine.Object.DontDestroyOnLoad(_go);
                _cam = _go.AddComponent<Camera>();
                _cam.enabled = false;
                _cam.fieldOfView = 34f;
                _cam.nearClipPlane = 0.1f;
                _cam.farClipPlane = 600f;
                _rt = new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32) { hideFlags = HideFlags.DontUnloadUnusedAsset };
                _rt.Create();
                _cam.targetTexture = _rt;
                Overlay.SharpPhotoCamera(_go);
                _tex = new Texture2D(1280, 720, TextureFormat.RGB24, false) { hideFlags = HideFlags.DontUnloadUnusedAsset };
            }

            if (Camera.main != null) _cam.cullingMask = Camera.main.cullingMask;
        }

        static void Shoot(Scene sc)
        {
            // the camera stands still and only turns after the unit
            // (a dead unit's model goes back to the pool, far away, or leaves in the game's own effect: no such jumps)
            Instance aim = sc.Kind == "ability" ? null : _inst;
            foreach (var i in Overlay.All)
                if (i.Downed && i.Slot == SpawnTest.Slot && i.Spec.Name == sc.Model) aim = i;
            if (aim != null && aim.Holder != null)
            {
                var want = aim.Holder.transform.position + Vector3.up * (Math.Max(aim.Height, 4.5f) * (aim.Downed ? 0.15f : 0.45f));
                if (aim.Downed && _gone > 0f && _downNote != _n)
                {
                    _downNote = _n;
                    Plugin.Note($"unit film {_n:00}: the downed {sc.Model} lies at {aim.Holder.transform.position}, shown {aim.Shown}, the camera looks at {_look}");
                }

                if ((want - _look).magnitude < 8f || aim.Downed) _look = Vector3.Lerp(_look, want, sc.Kind == "walk" || sc.Kind == "retreat" ? 0.25f : 0.08f);
            }

            Frame(_from, _look, _n, sc.Kind, (int)(_s * 1000f));
            _frames++;
        }

        static int _screenN;
        static string _screenName;
        static float _screenFrom, _screenUntil, _screenNext;

        /// <summary>Order "screen": what the game's own camera sees, 24 pictures a second at normal speed, without the HUD.</summary>
        internal static void FromScreen(int n, string name, float seconds)
        {
            _screenN = n;
            _screenName = name;
            _screenFrom = _screenNext = Time.time + 1.5f;
            _screenUntil = _screenFrom + seconds;
        }

        internal static bool ScreenFilming => _screenName != null;

        internal static void ScreenTick()
        {
            if (_screenName == null || Time.time < _screenNext) return;
            var c = Camera.main;
            if (c == null) return;
            if (Time.time > _screenUntil)
            {
                Plugin.Note($"film {_screenN:00} {_screenName}: done, {_dropped} pictures dropped so far");
                if (_screenName.StartsWith("duo-", StringComparison.Ordinal)) Levels.Turn(true);
                _screenName = null;
                return;
            }

            bool duo = _screenName.StartsWith("duo-", StringComparison.Ordinal);   // both meshes by turns, as StageFilm
            _screenNext = Math.Max(_screenNext + (duo ? Step * 0.5f : Step), Time.time - 0.1f);
            var name = _screenName;
            if (duo)
            {
                var shows = Levels.Turn(false);
                if (shows.Length == 0) return;
                name = name.Substring(4) + "-" + shows;
            }

            Camera_();
            _cam.fieldOfView = c.fieldOfView;
            Frame(c.transform.position, c.transform.position + c.transform.forward * 10f, _screenN, name, (int)((Time.time - _screenFrom) * 1000f));
        }

        /// <summary>One picture of a film: debug/uf_[n]_[kind]_[ms].rgbz.</summary>
        internal static void Frame(Vector3 from, Vector3 look, int n, string kind, int ms)
        {
            Camera_();
            _cam.transform.position = from;
            _cam.transform.LookAt(look);
            Levels.Film(_cam);
            Overlay.OneSkin();
            OutlineOff.Render(_cam);
            var prev = RenderTexture.active;
            RenderTexture.active = _rt;
            _tex.ReadPixels(new Rect(0, 0, 1280, 720), 0, 0);
            _tex.Apply();
            RenderTexture.active = prev;
            var data = new byte[1280 * 720 * 3];
            System.Runtime.InteropServices.Marshal.Copy(_tex.GetWritableImageData(0), data, 0, data.Length);
            if (!_writers)
            {
                _writers = true;
                for (int w = 0; w < 4; w++) new Thread(Write) { IsBackground = true, Name = "unit film" }.Start();
            }

            LastPicture = $"uf_{n:00}_{kind}_{ms:000000}";
            LastPictureFrame = Time.frameCount;
            var picture = (Path.Combine(Plugin.DebugDir, LastPicture + ".rgbz"), data);
            if (Time.captureDeltaTime > 0f) Frames.Add(picture);      // (every frame is wanted, the game waits)
            else if (!Frames.TryAdd(picture)) _dropped++;
        }
    }
}
