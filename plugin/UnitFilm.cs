using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Threading;
using HarmonyLib;
using KingArt.BattleLib.Factions;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] UnitFilm = "unit id=model|..."): films units of the spawn slot in the running battle, in real time: an
    /// upgrade bought and finished (BuyUpgrade), a walk past a standing camera, a fight. Orders go to the simulation, so what
    /// is seen is the game's own movement and melee. Frames: debug/uf_NN_scene_mmmmmm.rgbz (mmmmmm = milliseconds; zlib, 1280x720
    /// RGB24, bottom row first).
    /// The simulation runs on a thread of its own and stops the match when its tables are read from another one at the wrong
    /// moment (CombatSystem.GetMaxHealth: "Collection was modified"), so everything asked of KingArt.BattleLib.Battle runs in
    /// front of its next tick (Post), and this class works with the answers.
    /// </summary>
    internal static class UnitFilm
    {
        internal static string Spec = "";
        internal static string[] Foes = Array.Empty<string>();
        internal static float Step = 1f / 24f, Walk = 26f;
        internal static bool On => Spec.Length > 0;

        class Scene
        {
            public string Kind, Unit, Model;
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
        static int _dropped;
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
                if (p.Length != 2) continue;
                string unit = p[0].Trim(), model = p[1].Trim();
                if (unit == SpawnTest.BuyTarget)
                {
                    _scenes.Add(new Scene { Kind = "upgrade", Unit = SpawnTest.BuyUnit, Model = "", Length = 75f });
                }

                _scenes.Add(new Scene { Kind = "walk", Unit = unit, Model = model, Length = 7.5f });
                _scenes.Add(new Scene { Kind = "fight", Unit = unit, Model = model, Length = 16f });
            }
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
                if (_wait == 0f) SpawnTest.Look(at.X + (sc.Kind == "walk" ? Walk * 0.4f : 0f), at.Y);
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
                else if (sc.Kind == "fight") _from = here + new Vector3(5f, 0f, 0f) + new Vector3(0.45f, 0.42f, -1f) * (h * 3.1f);
                else _from = here + new Vector3(0.9f, 0.4f, -1f) * 15f;
                Plugin.Note($"unit film {_n:00} {sc.Kind}: unit #{id} {KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityIdentifier(id)}, model {_inst.Spec.Name}, at {at.X:0.0},{at.Y:0.0}, health {known.Health}");
                if (sc.Kind == "walk")
                {
                    var to = new Vectrics.Vector2D(at.X + Walk, at.Y);
                    Jobs.Enqueue(() => KingArt.BattleLib.Battle.BehaviourSystem.OrderMoveTo(id, to, new Vectrics.Vector2D(1f, 0f)));
                }
                else if (sc.Kind == "fight")
                {
                    int k = 0;
                    foreach (var f in Foes)
                    {
                        Lobby.CurrentGame.SpawnUnit(f, (BattleSlotId)SpawnTest.EnemySlot, 0, new Vectrics.Vector2D(at.X + 13f, at.Y + (k++ - (Foes.Length - 1) * 0.5f) * 8f), 180f, 1f,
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
                            $"model {(_inst == null ? "-" : _inst.Spec.Name + " " + _inst.State + " speed " + _inst.Speed.ToString("0.0"))}{(foes != null ? "; enemies " + string.Join(", ", fh) : "")}");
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
                Buy(id);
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

        static void Buy(int id)
        {
            var slot = (BattleSlotId)SpawnTest.Slot;
            Jobs.Enqueue(() =>
            {
                var us = KingArt.BattleLib.Battle.UpgradeSystem;
                if (!us.TryGetUpgradeOption(slot, SpawnTest.BuyUpgrade, out var option) || option == null) throw new Exception("no upgrade option " + SpawnTest.BuyUpgrade);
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
                            _onMain = () =>
                            {
                                Lobby.CurrentGame.StartUpgrade(id, slot, model, sid);
                                Plugin.Note($"unit film: unit #{id} asks for {SpawnTest.BuyUpgrade}: {string.Join(" + ", price)}, {time:0.#} s");
                            };
                            return;
                        }

                throw new Exception("no upgrade slot of the unit offers " + SpawnTest.BuyUpgrade);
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

        static void Shoot(Scene sc)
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
            // the camera stands still and only turns after the unit
            // (a dead unit's model goes back to the pool, far away, or leaves in the game's own effect: no such jumps)
            Instance aim = _inst;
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

                if ((want - _look).magnitude < 8f || aim.Downed) _look = Vector3.Lerp(_look, want, sc.Kind == "walk" ? 0.25f : 0.08f);
            }

            _cam.transform.position = _from;
            _cam.transform.LookAt(_look);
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

            if (!Frames.TryAdd((Path.Combine(Plugin.DebugDir, $"uf_{_n:00}_{sc.Kind}_{(int)(_s * 1000f):000000}.rgbz"), data))) _dropped++;
            _frames++;
        }
    }
}
