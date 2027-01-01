using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Text.Json;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Combat;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Data.Overrides;
using KingArt.BattleLib.Entities;
using KingArt.BattleLib.Factions;
using KingArt.VFX;
using KingArt.Data;
using KingArt.Dow.Pool;
using UnityEngine;
using UnityEngine.AddressableAssets;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// What an avatar does that no weapon and no ability of the game does (docs/avatars-plan.md, step 6). Keys of a unit in units.json:
    ///
    ///   "sweep": { "radius": 9, "damage": 120, "every": 1.5, "ap": 6, "buildings": 4, "heavy": 0.2 }
    ///        while he strikes, every so many seconds each enemy fighter within the radius takes that damage; a building takes it that many times,
    ///        heavy infantry, vehicles, monsters and heroes that share
    ///   "fall":  { "radius": 20, "seconds": 30, "damage": 12, "ap": 4 }
    ///        where he dies the ground hurts everybody, his own side too: damage a second to each fighter
    ///
    /// Both are the game's own areas of effect (a copy of one of its circles under an id of the pack's), so armour, garrisons, kills and saved
    /// games are the game's business. A melee weapon cannot carry such an area itself: the game takes the area's look from a gun's projectile.
    /// Worked out on the simulation thread from its state alone, the same on every client.
    /// </summary>
    internal sealed class Giant
    {
        public float SweepRadius, SweepDamage, Every = 1.5f, Buildings = 1f, Heavy = 1f, FallRadius, FallSeconds, FallDamage;
        public int SweepAp, FallAp;
        public string SweepId, FallId;

        /// <summary>null when the unit has neither key.</summary>
        internal static Giant Read(JsonElement e, Action<string, string> bad)
        {
            Giant g = null;
            float N(JsonElement o, string k, float or) => o.TryGetProperty(k, out var v) && v.ValueKind == JsonValueKind.Number ? v.GetSingle() : or;
            if (e.TryGetProperty("sweep", out var s))
            {
                if (s.ValueKind == JsonValueKind.Object && N(s, "radius", 0) > 0 && N(s, "damage", 0) > 0 && N(s, "every", 1.5f) >= 0.25f && N(s, "buildings", 1) > 0 && N(s, "heavy", 1) > 0)
                {
                    g = new Giant { SweepRadius = N(s, "radius", 0), SweepDamage = N(s, "damage", 0), Every = N(s, "every", 1.5f), SweepAp = (int)N(s, "ap", 0), Buildings = N(s, "buildings", 1), Heavy = N(s, "heavy", 1) };
                }
                else bad("sweep", "must be { \"radius\": metres, \"damage\": a blow, \"every\": seconds (0.25 or more), \"ap\": n, \"buildings\": times, \"heavy\": times }");
            }

            if (e.TryGetProperty("fall", out var f))
            {
                if (f.ValueKind == JsonValueKind.Object && N(f, "radius", 0) > 0 && N(f, "damage", 0) > 0 && N(f, "seconds", 0) > 0)
                {
                    g ??= new Giant();
                    g.FallRadius = N(f, "radius", 0);
                    g.FallDamage = N(f, "damage", 0);
                    g.FallSeconds = N(f, "seconds", 0);
                    g.FallAp = (int)N(f, "ap", 0);
                }
                else bad("fall", "must be { \"radius\": metres, \"seconds\": s, \"damage\": a second, \"ap\": n }");
            }

            return g;
        }
    }

    internal static class Giants
    {
        const string Circle = "aed_adm_tchnoarchuniq_electricity";   // one of the game's circles: only its shape is kept
        const string Cloud = "d55bca52b661e7f47960148102ab9343";     // Steam_Pressurised_falling_wide, as in Smoke.cs
        const int Slots = 8, Every = 4, PerSecond = 16;

        sealed class One
        {
            public int Slot, Next, At, Body = -1;
            public Vector2D Where;
            public Giant Rule;
            public string Unit;
            public bool Fallen, Strikes;
        }

        static readonly Dictionary<string, Giant> Rules = new Dictionary<string, Giant>(StringComparer.Ordinal);
        static readonly SortedDictionary<int, One> Alive = new SortedDictionary<int, One>();
        static readonly ConcurrentQueue<(string log, int model, int slot, Vector2D at, float radius, float seconds)> Views = new ConcurrentQueue<(string, int, int, Vector2D, float, float)>();
        static Il2CppSystem.Collections.Generic.List<WeaponModelId> _ids;
        static int _errors;

        /// <summary>While the pack is prepared: the unit's areas are made and registered.</summary>
        internal static void Make(string unit, Giant g, List<string> log)
        {
            if (g == null) return;
            if (!AreaEffectData.TryGetData(Circle, out var like) || like == null)
            {
                log.Add($"no area {Circle} in the game: neither sweep nor fall");
                return;
            }

            var short_ = unit.StartsWith("unit_", StringComparison.Ordinal) ? unit.Substring(5) : unit;
            if (g.SweepRadius > 0f)
            {
                g.SweepId = Area(like, "aed_" + short_ + "_sweep", g.SweepRadius, g.SweepDamage, g.SweepAp, 0f, CombatAreaOfEffect.AffiliationType.Enemies, g.Buildings, g.Heavy);
                log.Add($"sweeps {g.SweepRadius:0.#} m for {g.SweepDamage:0.#} (AP {g.SweepAp}) every {g.Every:0.##} s, buildings x{g.Buildings:0.##}, heavy infantry and vehicles x{g.Heavy:0.##}");
            }

            if (g.FallRadius > 0f)
            {
                // an area that lasts deals its whole damage in every tick
                g.FallId = Area(like, "aed_" + short_ + "_fall", g.FallRadius, g.FallDamage / PerSecond, g.FallAp, g.FallSeconds, CombatAreaOfEffect.AffiliationType.All, 1f, 1f);
                log.Add($"leaves {g.FallRadius:0.#} m of blight for {g.FallSeconds:0.#} s, {g.FallDamage:0.#} a second (AP {g.FallAp}) to everybody");
            }

            Rules[unit] = g;
        }

        static string Area(AreaEffectData like, string id, float radius, float damage, int ap, float seconds, CombatAreaOfEffect.AffiliationType whom, float buildings, float heavy)
        {
            var c = (AreaEffectData)Graph.Runtime(UnityEngine.Object.Instantiate(like));
            var s = c.SimulationData;
            if (s == null || s.Pointer == like.SimulationData.Pointer) throw new Exception("shallow area copy");
            c.name = c._identifier = id;
            c.ImpactEffect = null;
            c.AffectedUnitsImpactEffects = null;
            c.DecalEffect = null;
            c.DecalVFXAssignments = null;
            c.ImpactSFX = null;
            s._skirmishOverrides = new SkirmishOverrideCollection();
            s._impactRadius = radius;
            s.DestructionRadius = 0f;
            s._impactDamage = 0f;
            s._blastDamage = damage;
            s._armorPenetration = ap;
            s.Duration = seconds;
            s.Delay = 0f;
            s.DamageTarget = whom;
            s.DisablesVehicles = false;
            s.DisableDuration = 0f;
            var eff = new Il2CppSystem.Collections.Generic.List<DamageEfficiencyEntry>();
            if (buildings != 1f) eff.Add(new DamageEfficiencyEntry(DamageModel.DamageModelTag.Structure, buildings));
            if (heavy != 1f)
                foreach (var tag in new[] { DamageModel.DamageModelTag.HeavyInfantry, DamageModel.DamageModelTag.LightVehicle, DamageModel.DamageModelTag.Vehicle, DamageModel.DamageModelTag.HeavyVehicle,
                    DamageModel.DamageModelTag.Monster, DamageModel.DamageModelTag.Hero }) eff.Add(new DamageEfficiencyEntry(tag, heavy));
            s._damageEfficiencies = eff;
            s._cachedCombinedDamageEfficiencies = null;
            c.Register();
            return id;
        }

        internal static void Install(Harmony h)
        {
            if (!Packs.All.Exists(p => p.Native.Extra.Exists(x => x.Giant != null) || p.Specs.Exists(x => x.Giant != null))) return;
            try
            {
                h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process"), postfix: new HarmonyMethod(typeof(Giants), nameof(EachTick)));
                h.Patch(AccessTools.Method(typeof(CombatSystem), nameof(CombatSystem.FinalizeTick)), postfix: new HarmonyMethod(typeof(Giants), nameof(Fought)));
                Plugin.Note("hooked ActionLauncher.Process and CombatSystem.FinalizeTick (giants)");
            }
            catch (Exception e)
            {
                Plugin.Note("could not hook ActionLauncher.Process: " + e.Message + " (giants: no sweep, no blight)");
            }
        }

        internal static void Reset()
        {
            Alive.Clear();
            Views.Clear();
            Clear();
        }

        static void Note(string s) => Views.Enqueue(($"giant, tick {Battle.Instance.CurrentTick}: {s}", -1, 0, default, 0f, 0f));

        /// <summary>Simulation thread, once a tick, in front of the tick's actions.</summary>
        public static void EachTick()
        {
            if (Rules.Count == 0) return;
            try
            {
                int now = Battle.Instance.CurrentTick;
                for (int slot = 1; slot <= Slots && now % Every == 0; slot++)
                    foreach (int e in SimRead.Units(slot))
                    {
                        if (Alive.ContainsKey(e) || !Rules.TryGetValue(SimRead.Id(e), out var rule)) continue;
                        Alive[e] = new One { Slot = slot, Rule = rule, Unit = SimRead.Id(e) };
                    }

                List<int> gone = null;
                foreach (var kv in Alive)
                {
                    int e = kv.Key;
                    var o = kv.Value;
                    if (!SimRead.Alive(e))
                    {
                        (gone ??= new List<int>()).Add(e);
                        if (!o.Fallen) continue;
                        Note($"{o.Unit} #{e} of slot {o.Slot} falls at {o.Where.X:0.0},{o.Where.Y:0.0}, {now - o.At} ticks after his health was gone" + (o.Rule.FallId == null ? "" : $": {o.Rule.FallRadius:0.#} m of blight for {o.Rule.FallSeconds:0.#} s"));
                        if (o.Rule.FallId == null) continue;
                        Battle.CombatSystem.CreateAreaOfEffect(e, o.Rule.FallId, o.Where, new Vector2D(1f, 0f), (BattleSlotId)o.Slot);
                        Views.Enqueue((null, o.Body, o.Slot, o.Where, o.Rule.FallRadius, o.Rule.FallSeconds));
                        continue;
                    }

                    if (!Battle.SpatialSystem.TryGetPosition(e, out var at)) continue;
                    o.Where = at;
                    if (Dead(e))
                    {
                        // He may strike on for some seconds: the game holds a death back until the paired blow is over (DirectedDeath.KillDyingMembers).
                        // The blight comes where and when he falls, not where he lost his health.
                        if (o.Fallen) continue;
                        o.Fallen = true;
                        o.At = now;
                        var m = SimRead.Members(e);
                        if (m.Count > 0) o.Body = m[0].id;
                        continue;
                    }

                    if (o.Fallen)
                    {
                        Note($"{SimRead.Name(e)} has health again, {now - o.At} ticks after he had none");
                        o.Fallen = false;
                    }

                    if (o.Rule.SweepId == null || now < o.Next || !o.Strikes) continue;
                    if (o.Next == 0) Note($"{SimRead.Name(e)} of slot {o.Slot} strikes for the first time");
                    o.Next = now + (int)Math.Round(o.Rule.Every * PerSecond);
                    Battle.CombatSystem.CreateAreaOfEffect(e, o.Rule.SweepId, at, new Vector2D(1f, 0f), (BattleSlotId)o.Slot);
                }

                if (gone != null)
                    foreach (int e in gone) Alive.Remove(e);
            }
            catch (Exception x)
            {
                if (_errors++ < 10) Views.Enqueue(("giant FAILED: " + x, -1, 0, default, 0f, 0f));
            }
        }

        static bool Dead(int e) => Battle.CombatSystem.TryGetDamageModelId(e, out var dm) && Battle.CombatSystem.IsDead(dm, UnitAttachmentTargeting.Both);

        /// <summary>CombatSystem.FinalizeTick postfix, the tick's blows are done: who has struck? By the next tick's actions the targets are cleared again.</summary>
        public static void Fought()
        {
            if (Alive.Count == 0) return;
            try
            {
                foreach (var kv in Alive)
                    if (kv.Value.Rule.SweepId != null) kv.Value.Strikes = !kv.Value.Fallen && SimRead.Alive(kv.Key) && Strikes(kv.Key);
            }
            catch (Exception x)
            {
                if (_errors++ < 10) Views.Enqueue(("giant FAILED: " + x, -1, 0, default, 0f, 0f));
            }
        }

        /// <summary>Has a melee weapon of his somebody in reach? (Its state says nothing: a walker's blows are led by the game's combat director and the weapon
        /// stays Idle. A melee weapon keeps every squad and building in reach as a target.)</summary>
        static bool Strikes(int e)
        {
            var cs = Battle.CombatSystem;
            _ids ??= new Il2CppSystem.Collections.Generic.List<WeaponModelId>();
            _ids.Clear();
            cs.FillAllWeaponIdsInto(e, WeaponIterationMode.IncludeMembers, _ids);
            for (int i = 0; i < _ids.Count; i++)
            {
                var w = cs.GetWeapon(_ids[i]);
                if (w == null || (w.WeaponType & CombatInteractionType.Melee) == 0 || (w.WeaponType & CombatInteractionType.Ranged) != 0) continue;
                if ((w.State & WeaponState.Disabled) == 0 && w.HasTargets()) return true;
            }

            return false;
        }

        // ------------------------------------------------------------------------------------------ main thread

        static readonly List<(float until, GameObject at, List<KingArt.VFX.Pooling.AbstractPooledVFX> effects)> Shown = new List<(float, GameObject, List<KingArt.VFX.Pooling.AbstractPooledVFX>)>();

        internal static void Tick()
        {
            while (Views.TryDequeue(out var v))
            {
                if (v.log != null) Plugin.Note(v.log);
                if (v.seconds > 0f) Show(v.model, v.slot, v.at, v.radius, v.seconds);
            }

            for (int i = Shown.Count - 1; i >= 0; i--)
                if (Time.time >= Shown[i].until) Thin(i);
            for (int i = Thinning.Count - 1; i >= 0; i--)
                if (Time.time >= Thinning[i].until)
                {
                    Stop(Thinning[i].at, Thinning[i].effects);
                    Thinning.RemoveAt(i);
                }
        }

        /// <summary>The blighted ground is seen as low vapour, as wide as it hurts, in the colour the pack gives it (effects.json "fall"): the steam itself is pale grey.</summary>
        static void Show(int model, int slot, Vector2D at, float radius, float seconds)
        {
            try
            {
                var all = KingArt.VisualEffects.VisualEffectSystem.ModelInstances;
                float y = all.TryGetValue(model, out var mi) && mi != null ? mi.transform.position.y : 0f;
                var look = Packs.ForSlot(slot)?.Effects;
                var cloud = new AssetReferenceGameObject(look?.FallEffect ?? Cloud);
                if (look != null) cloud = EffectColour.Of(cloud, look.FallColour, look.FallForm);
                var root = new GameObject("dow4f_blight");
                root.transform.position = new Vector3(at.X, y, -at.Y);
                var l = new List<KingArt.VFX.Pooling.AbstractPooledVFX>();
                var rings = look?.FallRings ?? new[] { 1, 6, 12 };
                for (int ring = 0; ring < rings.Length; ring++)
                    for (int k = 0; k < rings[ring]; k++)
                    {
                        // no two rings in step, and none quite round: fog has no pattern
                        var t = new GameObject("p").transform;
                        t.SetParent(root.transform, false);
                        float share = ring == 0 && rings[0] == 1 ? 0f : 0.9f * (ring + (rings[0] == 1 ? 0f : 0.5f)) / (rings.Length - (rings[0] == 1 ? 1f : 0.5f)) - 0.05f * (k % 3);
                        t.localPosition = Quaternion.Euler(0f, 360f * (k + 0.5f * (ring % 2)) / rings[ring], 0f) * new Vector3(0f, look?.FallEffect != null ? 0.3f : 1.5f, share * radius);
                        var e = ModelInstanceVfxController.EffectManager.SpawnVisualEffect(cloud, t);
                        if (e != null) l.Add(e);
                    }

                Shown.Add((Time.time + seconds, root, l));
                Plugin.Note($"giant: blight shown with {l.Count} clouds at {root.transform.position}");
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Plugin.Note("giant: blight not shown: " + e.Message);
            }
        }

        static readonly List<(float until, GameObject at, List<KingArt.VFX.Pooling.AbstractPooledVFX> effects)> Thinning = new List<(float, GameObject, List<KingArt.VFX.Pooling.AbstractPooledVFX>)>();

        /// <summary>Its time is over: nothing new comes, what is there fades. The game's own Stop, which takes it off the screen in one picture, comes later.</summary>
        static void Thin(int i)
        {
            var (_, root, l) = Shown[i];
            Shown.RemoveAt(i);
            foreach (var e in l)
                try
                {
                    if (e == null || root == null || e.transform.parent == null || !e.transform.IsChildOf(root.transform)) continue;
                    foreach (var ps in e.GetComponentsInChildren<ParticleSystem>(true)) ps?.Stop(false, ParticleSystemStopBehavior.StopEmitting);
                }
                catch (Exception x)
                {
                    if (_errors++ < 10) Plugin.Note("giant: " + x.Message);
                }

            Thinning.Add((Time.time + 6f, root, l));
        }

        static void Stop(GameObject root, List<KingArt.VFX.Pooling.AbstractPooledVFX> l)
        {
            foreach (var e in l)
                try { e?.Stop(); } catch (Exception x) { if (_errors++ < 10) Plugin.Note("giant: " + x.Message); }
            if (root != null) UnityEngine.Object.Destroy(root, 5f);
        }

        static void Clear()
        {
            foreach (var (_, at, l) in Shown) Stop(at, l);
            foreach (var (_, at, l) in Thinning) Stop(at, l);
            Shown.Clear();
            Thinning.Clear();
        }
    }
}
