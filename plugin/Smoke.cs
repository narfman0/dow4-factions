using System;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib.Entities;
using KingArt.Data;
using KingArt.Dow.Pool;
using KingArt.GameConfig.Public.Types;
using KingArt.VFX;
using KingArt.VFX.Pooling;
using UnityEngine;
using UnityEngine.AddressableAssets;

namespace DoW4Factions
{
    /// <summary>
    /// Smoke that is seen as long as it protects (docs/abilities-plan.md): the Guard's Smoke Barrage and the Smoke Launchers of the tanks.
    ///
    /// The game shows a status on a unit by an entry in the effect list of its model (ModelInstanceVfxController). Smoke Barrage is the
    /// Mechanicus' Shroudpsalm stratagem: it gives every model the status Shroudpsalm, and only the Mechanicus' own models have an entry for
    /// it, a blue mist. So the models of a pack with smoke ("smoke": true at an ability in units.json) get an entry of their own for that status,
    /// with a smoke the game ships, in the place of the mist if there is one, and the ability gives the unit the same status for its duration.
    /// The game does the rest: start, end, out of view, distance.
    ///
    /// The smoke hangs on an empty object under the model (Name), by which the overlay knows it: everything else under a donor is hidden.
    /// </summary>
    internal static class Smoke
    {
        internal const string Name = "dow4f_smoke";
        internal const StatusEffectType Status = StatusEffectType.Shroudpsalm;
        /// <summary>Steam_Pressurised_Base: thick pale puffs blown one way for a second. Steam_Pressurised_falling_wide: a cloud that sinks and stays for three.</summary>
        const string Jet = "7d2fe7b3be7838240a4182aa91a0c22e", Cloud = "d55bca52b661e7f47960148102ab9343";
        const int MostEntries = 64;   // ModelInstanceVfxController.MAX_CONFIG_ENTRIES
        internal static bool On = true;
        static int _given, _errors;
        static readonly HashSet<string> Noted = new HashSet<string>();

        internal static bool Has(Pack p)
        {
            if (p == null) return false;
            foreach (var r in p.Abilities) if (r.Smoke) return true;
            return false;
        }

        public static void Install(Harmony h)
        {
            if (!On || !Packs.All.Exists(Has)) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(ShurikenPooledVFX), "SetLifeTime"), prefix: new HarmonyMethod(typeof(Smoke), nameof(Length)));
                Plugin.Note("hooked ShurikenPooledVFX.SetLifeTime");
            }
            catch (Exception e)
            {
                Plugin.Note("smoke: ShurikenPooledVFX.SetLifeTime: " + e.Message + "; no smoke");
                return;
            }

            foreach (var name in new[] { "InitializeModelConfigs", "InitializeVehicleConfigs" })
                try
                {
                    h.Patch(AccessTools.Method(typeof(ModelInstanceVfxController), name), postfix: new HarmonyMethod(typeof(Smoke), name == "InitializeModelConfigs" ? nameof(Model) : nameof(Tank)));
                    Plugin.Note("hooked ModelInstanceVfxController." + name + " (smoke)");
                }
                catch (Exception e)
                {
                    Plugin.Note($"smoke: ModelInstanceVfxController.{name}: {e.Message}");
                }
        }

        static readonly Dictionary<int, bool> Ours = new Dictionary<int, bool>();

        /// <summary>
        /// ShurikenPooledVFX.SetLifeTime: the game hands an effect the status' seconds, and that call makes every single puff live so long. The jet's
        /// puffs, made for one second, then flew 100 m across the map. Without it they live as they were made to, and the game ends the effect with the
        /// status all the same. Nothing else in the game starts these two effects with a length (they stand in building animations, which play them another way).
        /// </summary>
        public static void Length(ShurikenPooledVFX __instance, ref float __0)
        {
            if (__0 < 0f || !Packs.AnySlots) return;
            int id = __instance.GetInstanceID();
            if (!Ours.TryGetValue(id, out bool ours))
            {
                var guid = __instance.AssetReference?.AssetGUID;
                Ours[id] = ours = guid == Jet || guid == Cloud;
            }

            if (!ours) return;
            __0 = -1f;
            try { Thin(__instance, id); } catch (Exception e) { if (_errors++ < 5) Plugin.Note("smoke: " + e); }
        }

        const int OneTank = 10;   // Give: so many effects round a vehicle; a squad on foot has about as many
        static readonly Dictionary<int, (ShurikenPooledVFX fx, float rate)> Out = new Dictionary<int, (ShurikenPooledVFX, float)>();
        static float _told;

        /// <summary>More than two units in smoke at once: fewer puffs from each, the more units the fewer. An effect goes back to the game's pool and
        /// may serve a stock building next: Whole (Tick) gives it its full number again.</summary>
        static void Thin(ShurikenPooledVFX now, int id)
        {
            if (!Out.ContainsKey(id)) Out[id] = (now, 1f);
            float want = Out.Count <= 2 * OneTank ? 1f : Math.Max(0.35f, 2f * OneTank / Out.Count);
            foreach (var kv in new List<KeyValuePair<int, (ShurikenPooledVFX fx, float rate)>>(Out))
            {
                if (kv.Value.fx == null) { Out.Remove(kv.Key); continue; }
                if (Math.Abs(kv.Value.rate - want) < 0.08f) continue;
                EffectColour.Rate(kv.Value.fx.gameObject, want / kv.Value.rate);
                Out[kv.Key] = (kv.Value.fx, want);
            }

            if (want == 1f || Math.Abs(_told - want) < 0.08f) return;
            _told = want;
            Plugin.Note(FormattableString.Invariant($"smoke: {Out.Count} clouds at once, each at {want:0.00} of its puffs"));
        }

        static void Whole()
        {
            if (Out.Count == 0) return;
            foreach (var kv in new List<KeyValuePair<int, (ShurikenPooledVFX fx, float rate)>>(Out))
            {
                if (kv.Value.fx != null && kv.Value.fx.gameObject.activeInHierarchy) continue;
                if (kv.Value.fx != null && kv.Value.rate != 1f) EffectColour.Rate(kv.Value.fx.gameObject, 1f / kv.Value.rate);
                Out.Remove(kv.Key);
            }
        }

        public static void Model(ModelInstanceVfxController __instance) => Built(__instance, false);
        public static void Tank(ModelInstanceVfxController __instance) => Built(__instance, true);

        /// <summary>A model with an id of the pack's own is known when its effect list is made. It may be drawn by the game (the Guard's Cadians).</summary>
        static void Built(ModelInstanceVfxController c, bool vehicle)
        {
            var id = c?._identifier ?? "";
            if (Units.ModelAlias.ContainsKey(id)) Give(c, vehicle, id, Packs.OfKey(id), out _);
        }

        /// <summary>
        /// Some units of a pack keep the donor's model id (the Chaos Predator): known only when the pack's model is laid over the donor. Such an object
        /// may serve a stock player next, so what is put in here comes out again (Take). True = it was put in now, "was" = the entries it replaced.
        /// </summary>
        internal static bool Laid(ModelInstanceVfxController c, Pack pack, out List<VisualEffectConfiguration> was)
        {
            was = null;
            if (!On || c == null || !Has(pack) || (c._entityType != EntityType.Model && c._entityType != EntityType.Vehicle) || !Give(c, c._entityType == EntityType.Vehicle, c._identifier ?? "", pack, out was)) return false;
            c.UpdateEffectsVisibility();   // it may stand in smoke already
            return true;
        }

        internal static void Take(ModelInstanceVfxController c, List<VisualEffectConfiguration> was)
        {
            var l = c?._effectConfigs;
            if (l == null) return;
            if (c._spawnedEffects != null && c._spawnedEffects.Count > 0) c.StopAllEffects();   // they remember their place in the list
            for (int i = l.Count - 1; i >= 0; i--) if (l[i]?.Name == Name) l.RemoveAt(i);
            foreach (var e in was) l.Add(e);
        }

        static bool Give(ModelInstanceVfxController c, bool vehicle, string id, Pack pack, out List<VisualEffectConfiguration> was)
        {
            was = null;
            try
            {
                var l = c._effectConfigs;
                var root = c._model?.transform;
                if (!Has(pack) || l == null || root == null) return false;
                if (!vehicle && pack.Donor != KingArt.BattleLib.Config.Faction.AdeptusMechanicus) return false;   // only their stratagem puts men in smoke
                for (int i = 0; i < l.Count; i++) if (l[i]?.Name == Name) return false;
                was = new List<VisualEffectConfiguration>();
                for (int i = l.Count - 1; i >= 0; i--)
                {
                    var e = l[i];
                    if (e == null || e.EffectType != EffectType.Status || e.StatusEffectType != Status) continue;
                    if (was.Count == 0 && c._spawnedEffects != null && c._spawnedEffects.Count > 0) c.StopAllEffects();
                    was.Add(e);
                    l.RemoveAt(i);
                }

                // a man stands in a cloud of his own, and a squad's run together; a tank throws it out on all sides
                if (!vehicle && pack.Map.ModelNameFor(id) == null) Put(l, root, 0, Cloud, 1f, 0f, _given * 137.5f % 360f, 0f);
                else if (!vehicle)   // the pack's own figures are the big ones: Ogryns, riders
                    for (int i = 0; i < 3; i++) Put(l, root, i, Cloud, 1.8f, 0f, 120f * i, 1.2f);
                else
                {
                    for (int i = 0; i < 6; i++) Put(l, root, i, Cloud, 2.5f, 0f, 60f * i, 2.5f);
                    for (int i = 0; i < 4; i++) Put(l, root, 6 + i, Jet, 1.5f, -30f, 45f + 90f * i, 1f);
                }

                _given++;
                if (Noted.Add(id)) Plugin.Note($"smoke: {id} can show it, {l.Count} effects now{(was.Count > 0 ? ", the blue mist is out" : "")}{(l.Count >= MostEntries ? ", no more fit" : "")}");
                return true;
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("smoke: " + e);
                return false;
            }
        }

        const string StatusAbility = "abi_spm_termcptuniq_battlecry";   // starts a status and ends it: its two actions are copied

        /// <summary>The copy of an ability gives its unit the status when it starts, for its duration, and takes it away when it is broken off.</summary>
        internal static string Ability(AbstractAbilityData a, float seconds)
        {
            if (seconds <= 0f) return "smoke: needs a duration";
            if (!AbstractAbilityData.TryGetData(StatusAbility, out var like) || like == null) return "smoke: no " + StatusAbility;
            var spare = ((AbstractAbilityData)Graph.Runtime(UnityEngine.Object.Instantiate(like)));
            int n = 0;
            foreach (var x in spare.OnStartExecutionActions._list)
            {
                var start = x?.TryCast<TriggerStatusEffectActionConfigData>();
                if (start == null) continue;
                var s = start.SimulationData;
                s.StatusEffect = Status;
                s.Delay = 0f;
                s.OnTarget = false;
                s.EffectDuration = seconds;
                s.FireAndForget = false;
                a.OnStartExecutionActions._list.Add(x);
                n++;
            }

            foreach (var x in spare.OnFinishExecutionActions._list)
            {
                var stop = x?.TryCast<StopStatusEffectActionConfigData>();
                if (stop == null) continue;
                stop.SimulationData.StatusEffect = Status;
                stop.SimulationData.OnTarget = false;
                a.OnCancelExecutionActions._list.Add(x);
                n++;
            }

            return $"smoke for {seconds:0.#} s ({n} actions)";
        }

        /// <summary>The game's Shroudpsalm shows its mist for 20 s and protects for 15: the smoke of a pack ends with the protection.</summary>
        internal static void Stratagem(Pack p, StratagemData st)
        {
            if (!On || !Has(p)) return;
            float buff = 0f;
            TriggerStatusEffectActionConfigData shown = null;
            Graph.Walk(st, new Graph.Visitor
            {
                Object = o =>
                {
                    if (o is CreateBuffActionConfigData b) buff = Math.Max(buff, b.SimulationData.BuffDuration);
                    else if (o is TriggerStatusEffectActionConfigData t && t.SimulationData.StatusEffect == Status) shown = t;
                }
            });
            if (shown == null || buff <= 0f) return;
            Plugin.Note($"smoke {p.Id}: {st.Identifier} shows it for {buff:0.#} s, as long as it protects (was {shown.SimulationData.EffectDuration:0.#})");
            shown.SimulationData.EffectDuration = buff;
        }

        static void Put(Il2CppSystem.Collections.Generic.List<VisualEffectConfiguration> l, Transform root, int n, string asset, float height, float pitch, float yaw, float outward)
        {
            if (l.Count >= MostEntries) return;
            l.Add(new VisualEffectConfiguration
            {
                Name = Name, EffectType = EffectType.Status, StatusEffectType = Status, VisualEffect = new AssetReferenceGameObject(asset),
                TargetTransform = "", OverrideTransformTarget = Anchor(root, n, height, pitch, yaw, outward),
                Visibility = EffectVisibility.LOD_High | EffectVisibility.LOD_Medium | EffectVisibility.LOD_Low,
                TimelineBindingConfigs = new Il2CppSystem.Collections.Generic.List<TimelineBindingConfig>(),
            });
        }

        /// <summary>The n-th place for smoke under a model: in its middle, or out from it at the angle.</summary>
        static Transform Anchor(Transform root, int n, float height, float pitch = 0f, float yaw = 0f, float outward = 0f)
        {
            var name = n == 0 ? Name : Name + n;
            var t = root.Find(name);
            if (t == null)
            {
                t = new GameObject(name).transform;
                t.SetParent(root, false);
            }

            var turn = Quaternion.Euler(0f, yaw, 0f);
            t.localPosition = turn * new Vector3(0f, height, outward);
            t.localRotation = Quaternion.Euler(pitch, yaw, 0f);
            return t;
        }

        /// <summary>Is this drawn for the smoke? Then it stays when the donor it hangs on is hidden.</summary>
        internal static bool Is(Transform t, Transform root)
        {
            for (; t != null && t != root; t = t.parent)
                if (t.name.StartsWith(Name, StringComparison.Ordinal)) return true;
            return false;
        }

        // ---- [Test] orders "effect" and "frames" ----

        static readonly List<(float until, AbstractPooledVFX effect)> Playing = new List<(float, AbstractPooledVFX)>();

        static int _places;

        /// <summary>One of the game's effects by its asset id on each n-th of these models, to see what it looks like.</summary>
        internal static void Try(string guid, List<int> members, float seconds, float height, int every, float pitch, int ring, float outward)
        {
            var log = "";
            var all = KingArt.VisualEffects.VisualEffectSystem.ModelInstances;
            int n = 0;
            for (int i = 0; i < members.Count; i += every)
            {
                try
                {
                    if (!all.TryGetValue(members[i], out var mi) || mi == null) { log += " no model;"; continue; }
                    for (int k = 0; k < Math.Max(1, ring); k++)
                    {
                        float yaw = ring > 0 ? 360f * k / ring : i * 137.5f;
                        var e = ModelInstanceVfxController.EffectManager.SpawnVisualEffect(new AssetReferenceGameObject(guid), Anchor(mi.transform, 100 + _places++ % 5000, height, pitch, yaw, outward));
                        if (e == null) { log += " nothing;"; continue; }
                        Playing.Add((Time.time + seconds, e));
                        if (n++ == 0) log += " " + SyncMoves.Trail(e.transform) + " at " + e.transform.position + ";";
                    }
                }
                catch (Exception x)
                {
                    log += " " + x.Message + ";";
                }
            }

            Plugin.Note($"effect {guid}: {n} of {members.Count} models:{log}");
        }

        static float _framesUntil, _framesFrom, _worst;
        static int _frames;
        static string _framesName;

        /// <summary>Order "frames": how long a frame takes on average from now on.</summary>
        internal static void Frames(string name, float seconds)
        {
            _framesName = name;
            _framesFrom = Time.unscaledTime + 3f;   // the change to normal speed (Pace) settles first
            _framesUntil = _framesFrom + seconds;
            _frames = 0;
            _worst = 0f;
            _madeCount = EffectColour.MadeCount;
            _madeMs = EffectColour.MadeMs;
            Took.Clear();
        }

        internal static bool Measuring => _framesName != null;
        static readonly List<float> Took = new List<float>();
        static int _madeCount;
        static double _madeMs;

        static float At(float share)
        {
            Took.Sort();
            return Took.Count == 0 ? 0f : Took[Math.Min(Took.Count - 1, (int)(share * Took.Count))];
        }

        /// <summary>Particle systems at work in the scene, and their particles.</summary>
        static string Busy()
        {
            int n = 0, p = 0;
            foreach (var x in UnityEngine.Object.FindObjectsOfType<ParticleSystem>())
                if (x != null && x.isPlaying && x.particleCount > 0) { n++; p += x.particleCount; }
            return $"{n} with {p} particles";
        }

        internal static void Tick()
        {
            Whole();
            if (_framesName != null && Time.unscaledTime >= _framesFrom)
            {
                _frames++;
                _worst = Math.Max(_worst, Time.unscaledDeltaTime);
                Took.Add(Time.unscaledDeltaTime * 1000f);
                if (Time.unscaledTime >= _framesUntil)
                {
                    Plugin.Note(FormattableString.Invariant($"frames {_framesName}: {_frames} in {Time.unscaledTime - _framesFrom:0.00} s = {(Time.unscaledTime - _framesFrom) * 1000f / _frames:0.00} ms each, the longest {_worst * 1000f:0.0} ms; median {At(0.5f):0.00}, 95 of 100 under {At(0.95f):0.00}, 99 under {At(0.99f):0.00} ms, effects playing {Busy()}, {EffectColour.MadeCount - _madeCount} of ours made in {EffectColour.MadeMs - _madeMs:0.0} ms"));
                    _framesName = null;
                }
            }

            for (int i = Playing.Count - 1; i >= 0; i--)
            {
                if (Time.time < Playing[i].until) continue;
                try { Playing[i].effect?.Stop(); } catch (Exception e) { Plugin.Note("effect: " + e.Message); }
                Playing.RemoveAt(i);
            }
        }
    }
}
