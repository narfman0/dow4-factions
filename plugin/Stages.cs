using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Text.Json;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Systems;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// A building that shows what it is doing, and a unit that shows its ability. mapping.json, both optional:
    ///
    ///   "stages": { "build": clip, "fill": clip, "full": clip, "fall": clip, "door": clip }
    ///        build = shown by how far the construction is, in place of growing out of the ground; fill = only the joints this clip moves or makes
    ///        larger, by how full an altar's meter is (Altars.cs), over whatever else plays; full = the idle clip while its bell tolls; fall = played where it is
    ///        destroyed, then the rubble sinks; door = Doors.cs; work, make, study, pace = Work.cs
    ///   "cast": { ability id: clip }
    ///   "quiet": true        a creature on a vehicle donor: the donor's wreck does not blow up in a ball of fire where its body lies
    ///
    /// Only looks: the simulation is read on its own thread, once every few ticks, and never changed.
    /// </summary>
    internal sealed class StageSpec
    {
        string _build;
        public string Fill, Full, Fall, Door, Work, Make, Study;
        /// <summary>How fast the idle clip goes while it makes something, while it studies (Work.cs); null = always the same.</summary>
        public float[] Pace;
        /// <summary>The door waits for the unit's own lift clip until so many seconds of it are left (Doors.cs); below 0 = it does not wait.</summary>
        public float Lift = -1f;
        /// <summary>The door begins to open so many seconds before the unit is finished (Doors.cs).</summary>
        public float Early;
        /// <summary>With OwnEffects = false a building grows out of the ground as it always did. The altars have no other look than their own.</summary>
        public string Build => Shots.On || (Fill ?? Full ?? Fall) != null ? _build : null;
        internal bool Works => (Work ?? Make ?? Study) != null || Pace != null;
        public Dictionary<string, string> Cast;
        public bool Quiet;
        /// <summary>It is built, filled or falls by clips of its own; a door alone (Doors.cs) leaves the building as it was.</summary>
        internal bool Any => (Build ?? Fill ?? Full ?? Fall ?? (Cast != null || Quiet ? "" : null)) != null;

        internal static StageSpec Read(JsonElement v)
        {
            bool st = v.TryGetProperty("stages", out var s), ca = v.TryGetProperty("cast", out var c);
            bool quiet = v.TryGetProperty("quiet", out var q) && q.ValueKind == JsonValueKind.True;
            if (!st && !ca && !quiet) return null;
            string S(string k) => st && s.TryGetProperty(k, out var x) ? x.GetString() : null;
            var r = new StageSpec { _build = S("build"), Fill = S("fill"), Full = S("full"), Fall = S("fall"), Door = S("door"), Work = S("work"), Make = S("make"), Study = S("study"), Quiet = quiet };
            if (st && s.TryGetProperty("pace", out var pc)) r.Pace = new[] { pc[0].GetSingle(), pc[1].GetSingle() };
            if (st && s.TryGetProperty("lift", out var li)) r.Lift = li.GetSingle();
            if (st && s.TryGetProperty("early", out var ea)) r.Early = ea.GetSingle();
            if (!ca) return r;
            r.Cast = new Dictionary<string, string>(StringComparer.Ordinal);
            foreach (var e in c.EnumerateObject()) r.Cast[e.Name] = e.Value.GetString();
            return r;
        }
    }

    internal static class Stages
    {
        const int Every = 4;            // ticks between two looks
        const float FillSpeed = 0.25f;  // of the whole meter a second: the water rises, it does not jump
        const float SinkSeconds = 4f;

        struct Seen
        {
            public float Built, Fill;
            public bool Full;
        }

        static readonly ConcurrentDictionary<int, byte> Asked = new ConcurrentDictionary<int, byte>();
        static readonly ConcurrentDictionary<int, Seen> Now = new ConcurrentDictionary<int, Seen>();
        static readonly ConcurrentQueue<(int entity, string ability)> Casts = new ConcurrentQueue<(int, string)>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static readonly Dictionary<int, (string ability, float at)> Casting = new Dictionary<int, (string, float)>();
        static readonly Dictionary<int, (float built, float fill)> Shown = new Dictionary<int, (float, float)>();
        static readonly HashSet<string> CastIds = new HashSet<string>(StringComparer.Ordinal);
        static readonly Dictionary<Clip, (bool[] moved, bool[] resized)> Moved = new Dictionary<Clip, (bool[], bool[])>();
        static int _errors;

        internal static void Install(Harmony h)
        {
            bool stages = false;
            foreach (var p in Packs.All)
                foreach (var m in p.Map.Models.Values)
                {
                    if (m.Stages == null) continue;
                    stages |= m.Stages.Build != null || m.Stages.Fill != null || m.Stages.Full != null;
                    if (m.Stages.Cast != null) CastIds.UnionWith(m.Stages.Cast.Keys);
                }

            try
            {
                if (stages) h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process"), postfix: new HarmonyMethod(typeof(Stages), nameof(EachTick)));
                if (CastIds.Count > 0) h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.Public.Abilities.AutoAbilitySystem), "HandleAbilityStartedMessage"), postfix: new HarmonyMethod(typeof(Stages), nameof(Started)));
                if (stages || CastIds.Count > 0) Plugin.Note($"stages: buildings {(stages ? "followed" : "none")}, abilities with a clip {CastIds.Count}");
            }
            catch (Exception e)
            {
                Plugin.Note("stages: no hook, those models only stand: " + e.Message);
            }
        }

        /// <summary>An altar of any pack: a building of ours without a twin (Packs.ToDonor), so its fall has to be known by this.</summary>
        internal static bool IsAltar(string id) => Packs.All.Exists(p => p.Native.Altars.Exists(a => a.Id == id));

        internal static void Reset()
        {
            Asked.Clear();
            Now.Clear();
            Casting.Clear();
            Shown.Clear();
            Fronts.Clear();
            GiveBack(true);
            while (Casts.TryDequeue(out _)) { }
        }

        // ---- simulation thread

        public static void EachTick()
        {
            if (Battle.Instance.CurrentTick % Every != 0) return;
            try
            {
                Seek();
                foreach (int e in Asked.Keys)
                {
                    if (!SimRead.Alive(e) || !Battle.StructureSystem.IsStructure(e, out var s)) continue;     // the last state stays: the fall starts from it
                    var phase = Battle.StructureSystem.GetCurrentPhase(s);
                    var n = new Seen { Built = phase == StructurePhase.FinishedStructure ? 1f : phase == StructurePhase.ConstructionSite ? Math.Clamp(Battle.StructureSystem.GetPhaseProgressNormalized(s), 0f, 1f) : 0f };
                    if (n.Built >= 1f) Meter(e, ref n);
                    if (Plugin.CensusOn && (!Now.TryGetValue(e, out var was) || was.Full != n.Full || was.Built < 1f != n.Built < 1f || Math.Abs(was.Fill - n.Fill) > 0.001f))
                        Notes.Enqueue(FormattableString.Invariant($"stages, tick {Battle.Instance.CurrentTick}: {SimRead.Name(e)} built {n.Built:0.00}, full to {n.Fill:0.00}{(n.Full ? ", the bell tolls" : "")}"));
                    Now[e] = n;
                }
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Notes.Enqueue("stages FAILED: " + x);
            }
        }

        static readonly ConcurrentDictionary<string, bool> Follows = new ConcurrentDictionary<string, bool>(StringComparer.Ordinal);

        /// <summary>
        /// Every such building of a pack's is asked for from the moment it is there, also in a loaded battle: the answer takes some ticks, and one that was asked for only when
        /// it was first drawn stood there empty for the player's first look.
        /// </summary>
        static void Seek()
        {
            for (int slot = 1; slot <= 8; slot++)
            {
                if (Packs.ForSlot(slot) == null) continue;
                foreach (int e in SimRead.Structures(slot))
                    if (!Asked.ContainsKey(e) && Follows.GetOrAdd(SimRead.Id(e), Followed)) Asked.TryAdd(e, 0);
            }
        }

        static bool Followed(string id) => Of(id) is { } m && (m.Build ?? m.Fill ?? m.Full) != null;

        static StageSpec Of(string id)
        {
            var map = Packs.OfKey(id)?.Map;
            var name = map?.ModelNameFor(id);
            return name != null && map.Models.TryGetValue(name, out var m) ? m.Stages : null;
        }

        /// <summary>The meter is the production of the altar's unit: "full" points of it, then the bell's seconds (Altar).</summary>
        static void Meter(int e, ref Seen n)
        {
            var id = SimRead.Id(e);
            var rule = Packs.ForSlot(SimRead.Slot(e))?.Native.Altars.Find(a => a.Id == id);
            if (rule == null) return;
            var ps = Battle.ProductionSystem;
            var ids = ps._productionProgress._activeList;
            for (int i = 0; i < ids.Count; i++)
            {
                if (!ps.TryGetActiveProductionProgressModel(ids[i], out var m) || m == null || m.ProducerEntityId != e || m.UnitIdentifier != rule.Unit) continue;
                float points = m.ProductionTime - rule.Bell * 16f;
                if (points <= 0f) return;
                n.Fill = Math.Clamp(m._ProductionProgress_k__BackingField / points, 0f, 1f);
                n.Full = n.Fill >= 1f;
                return;
            }
        }

        public static void Started(KingArt.BattleLib.Messages.Public.AbilityStartedMessage __0)
        {
            try
            {
                if (!CastIds.Contains(__0.AbilityIdentifier)) return;
                Casts.Enqueue((__0.EntityId, __0.AbilityIdentifier));
                foreach (var (m, _) in SimRead.Members(__0.EntityId)) Casts.Enqueue((m, __0.AbilityIdentifier));
            }
            catch (Exception x)
            {
                if (_errors++ < 5) Notes.Enqueue("stages, ability FAILED: " + x);
            }
        }

        // ---- main thread

        internal static void Tick(float now)
        {
            while (Notes.TryDequeue(out var s)) Plugin.Note(s);
            GiveBack(false);
            while (Casts.TryDequeue(out var c)) Casting[c.entity] = (c.ability, now);
        }

        /// <summary>The clip of an ability it is using, or null.</summary>
        internal static Clip Cast(Instance inst, float now)
        {
            var names = inst.Spec.Stages?.Cast;
            if (names == null || !Casting.TryGetValue(inst.Entity, out var c) || !names.TryGetValue(c.ability, out var n) || !inst.M.Clips.TryGetValue(n, out var clip)) return null;
            if (now - c.at < clip.Length) return clip;
            Casting.Remove(inst.Entity);
            return null;
        }

        static Clip Of(Instance inst, string name) => name != null && inst.M.Clips.TryGetValue(name, out var c) ? c : null;

        internal static bool Builds(Instance inst) => Of(inst, inst.Spec.Stages?.Build) != null;

        internal static bool Falls(Instance inst) => Of(inst, inst.Spec.Stages?.Fall) != null || inst.Spec.Stages != null && NeverStood(inst, out _);

        /// <summary>How far its construction is as shown, 0 to 1; -1 when it is no building site or has no clip for it.</summary>
        internal static float Built(Instance inst) => inst.BuildStart >= 0f && Builds(inst) && Shown.TryGetValue(inst.Entity, out var s) ? s.built : -1f;

        static readonly Dictionary<Clip, (float at, int joint)[]> Landings = new Dictionary<Clip, (float, int)[]>();

        /// <summary>The joints of the building clip that are being set down now, for the sparks: each from a moment before it comes to rest until a moment after.</summary>
        internal static void Landing(Instance inst, float built, float before, float after, List<int> into)
        {
            into.Clear();
            var c = Of(inst, inst.Spec.Stages?.Build);
            if (c == null) return;
            if (!Landings.TryGetValue(c, out var all))
            {
                int nj = inst.M.JointCount, last = (c.Frames - 1) * nj * 10;
                var l = new List<(float, int)>();
                for (int j = 0; j < nj; j++)
                {
                    int f = c.Frames - 1;
                    float size = 1f;
                    for (; f >= 0; f--)
                    {
                        bool same = true;
                        for (int k = 0; k < 10 && same; k++) same = Math.Abs(c.Data[(f * nj + j) * 10 + k] - c.Data[last + j * 10 + k]) < 0.004f;
                        if (same) continue;
                        size = c.Data[(f * nj + j) * 10 + 7];
                        break;
                    }

                    // (what is there from one picture to the next is a lamp that comes on, nothing was set down)
                    if (f > 0 && size > 0.9f) l.Add(((f + 1f) / (c.Frames - 1), j));
                }

                l.Sort();
                Landings[c] = all = l.ToArray();
                Plugin.Note($"stages: {inst.Spec.Name}: {all.Length} pieces are set down while it is built");
            }

            foreach (var (at, j) in all)
                if (built > at - before && built < at + after) into.Add(j);
        }

        /// <summary>Which way a "front": "camera" building was turned, by entity: building site, finished building and ruin are objects of their own.</summary>
        static readonly Dictionary<int, float> Fronts = new Dictionary<int, float>();

        /// <summary>The model's turn against the donor. Building places lie every way round, so a building with a face gets the quarter turn (a round one the exact turn) that shows it to this player's camera. Looks only, each player's own.</summary>
        internal static float Yaw(Instance inst)
        {
            if (!inst.Spec.FrontToCamera) return inst.Spec.Yaw;
            if (inst.Entity >= 0 && Fronts.TryGetValue(inst.Entity, out float y)) return y;
            var cam = Camera.main;
            if (cam == null) return inst.Spec.Yaw;
            var d = inst.Root.InverseTransformDirection(-cam.transform.forward);
            y = Mathf.Atan2(d.x, d.z) * Mathf.Rad2Deg;
            y = (inst.Spec.FrontFree ? y : Mathf.Round((y - inst.Spec.FrontAt) / 90f) * 90f) + inst.Spec.Yaw;
            if (inst.Entity < 0) return y;
            Fronts[inst.Entity] = y;
            Plugin.Note(FormattableString.Invariant($"stages: {inst.Spec.Name} e{inst.Entity} turned by {y:0} to the camera, which looks {cam.transform.eulerAngles.y:0}"));
            return y;
        }

        /// <summary>How full its meter is, 0 to 1; -1 while it is still being built or nothing is known of it.</summary>
        internal static float Filled(Instance inst) => inst.BuildStart < 0f && Now.TryGetValue(inst.Entity, out var n) && n.Built >= 1f ? n.Fill : -1f;

        /// <summary>A building of a pack's that is shown in stages, by the id the game's effects know it by: nothing of the donor's shape is left of it (DonorEffects).</summary>
        internal static bool Staged(string id)
        {
            if (id == null || !id.StartsWith("bdg_", StringComparison.Ordinal)) return false;
            return Of(id) is { Any: true };
        }

        /// <summary>A building's idle clip while its bell tolls, else null.</summary>
        internal static Clip Idle(Instance inst) => inst.Spec.Stages?.Full != null && Now.TryGetValue(inst.Entity, out var n) && n.Full ? Of(inst, inst.Spec.Stages.Full) : null;

        static (float built, float fill) Follow(Instance inst, float dt)
        {
            Asked.TryAdd(inst.Entity, 0);
            if (!Now.TryGetValue(inst.Entity, out var n)) return Shown.TryGetValue(inst.Entity, out var old) ? old : (0f, 0f);
            var s = Shown.TryGetValue(inst.Entity, out var x) ? x : (built: n.Built, fill: n.Fill);
            s.built = n.Built < s.built ? n.Built : s.built + (n.Built - s.built) * Math.Min(1f, dt * 5f);
            s.fill = Mathf.MoveTowards(s.fill, n.Fill, dt * FillSpeed);
            Shown[inst.Entity] = s;
            return s;
        }

        /// <summary>Building site and fall have a pose of their own: clip and time; null = the usual way.</summary>
        internal static Clip Pose(Instance inst, float dt, out float t)
        {
            t = 0f;
            if (inst.Landing != null && inst.Collapse == null) return Pods.Pose(inst, out t);
            if (inst.Spec.Stages == null) return null;
            if (inst.Collapse != null)
            {
                var fall = Of(inst, inst.Spec.Stages.Fall);
                bool never = NeverStood(inst, out float built);
                if (fall == null && !never) return null;
                NoFire(inst, Overlay.Now - inst.Born);
                if (never)
                {
                    var site = Of(inst, inst.Spec.Stages.Build);
                    t = built * site.Length;
                    return site;
                }

                float room = inst.CollapseLeft - Sinking(inst);
                inst.T += dt * (room > 0.5f ? Math.Max(1f, fall.Length / room) : 1f);
                t = Math.Min(inst.T, fall.Length);
                return fall;
            }

            if (inst.BuildStart < 0f || !Builds(inst)) return null;
            var build = Of(inst, inst.Spec.Stages.Build);
            t = Follow(inst, dt).built * build.Length;
            return build;
        }

        static readonly HashSet<string> Told = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>The donor building's lamps shine on our model, a flare hangs where its fire was: off, until the donor is given back.</summary>
        internal static void HideLights(Instance inst)
        {
            void Off(Behaviour b)
            {
                if (b == null || !b.enabled || b.name == Extras.Name) return;      // (our own lamp, effects.json "work": switched off twice a second it flickered)
                b.enabled = false;
                inst.HiddenLights.Add(b);
            }

            foreach (var l in inst.Root.GetComponentsInChildren<Light>(true)) Off(l);
            foreach (var l in inst.Root.GetComponentsInChildren<UnityEngine.Rendering.LensFlareComponentSRP>(true)) Off(l);
            if (!Plugin.CensusOn || !Told.Add(inst.Donor.name)) return;
            var lamps = new List<string>();
            foreach (var b in inst.HiddenLights)
                if (b.TryCast<Light>() is { } l) lamps.Add(FormattableString.Invariant($"{l.transform.parent?.name}/{l.name} {ColorUtility.ToHtmlStringRGB(l.color)} x{l.intensity:0.#} to {l.range:0.#} m"));
            var parts = new List<string>();
            foreach (var r in inst.Root.GetComponentsInChildren<Renderer>(true))
                if (r.TryCast<MeshRenderer>() == null && r.TryCast<SkinnedMeshRenderer>() == null) parts.Add(r.transform.parent?.name + "/" + r.name + ":" + r.GetIl2CppType().Name);
            Plugin.Note($"stages: {inst.Donor.name}: {inst.HiddenLights.Count} lamps and flares off ({string.Join(", ", lamps)}); effects under it: {string.Join(", ", parts)}{(inst.Collapse != null ? $"; it lasts {inst.CollapseLeft:0.0} s" : "")}");
        }

        internal static void ShowLights(Instance inst)
        {
            foreach (var b in inst.HiddenLights)
            {
                try
                {
                    if (b != null) b.enabled = true;
                }
                catch
                {
                }
            }

            inst.HiddenLights.Clear();
        }

        static readonly Dictionary<IntPtr, (Renderer r, Light l, ParticleSystem p, float until)> Quiet = new Dictionary<IntPtr, (Renderer, Light, ParticleSystem, float)>();
        static float _nextQuiet;
        static int _quieted;

        /// <summary>
        /// The game blows a falling donor building up with explosions made for its fuel and ammunition, objects of their own beside the collapse.
        /// Where a model falls by a clip of its own their fire and flashes are not drawn, dust and splinters stay. The effects are pooled: each is
        /// given back some seconds later.
        /// </summary>
        static void NoFire(Instance inst, float age)
        {
            if (age <= 0.6f) Late(inst.Root.position, inst.Root);
            else if (age <= 3f && Overlay.Now >= _nextQuiet) NoFire(inst.Root.position, inst.Root);
        }

        static readonly List<(Vector3 at, Transform root)> Lates = new List<(Vector3, Transform)>();
        static Canvas.WillRenderCanvases _beforeDrawing;
        static bool _neverCalled;

        /// <summary>
        /// The game starts such an explosion after the plugin's turn in a frame, so the player saw it for one frame, all over the screen, before the next turn took it away.
        /// The films' cameras draw in the plugin's turn and never showed it. So in the moments when one is due the look round comes last of all, right before the picture is drawn.
        /// </summary>
        static void Late(Vector3 at, Transform root)
        {
            if (_beforeDrawing == null && !_neverCalled)
                try
                {
                    _beforeDrawing = (Canvas.WillRenderCanvases)new Action(BeforeDrawing);      // (Application.onBeforeRender is stripped from the game)
                    Canvas.add_willRenderCanvases(_beforeDrawing);
                }
                catch (Exception e)
                {
                    _neverCalled = true;
                    Plugin.Note("stages: nothing can be done right before the picture is drawn: " + e.Message);
                }

            if (Lates.Count > 20)
            {
                // it was never called: as before, in the plugin's turn
                _neverCalled = true;
                Lates.Clear();
                Plugin.Note("stages: the game does not say when it draws");
            }

            if (_neverCalled) NoFire(at, root);
            else Lates.Add((at, root));
        }

        static void BeforeDrawing()
        {
            if (Lates.Count == 0) return;
            if (Plugin.CensusOn && Told.Add("before drawing")) Plugin.Note("stages: looks round for the donor's explosion right before the picture is drawn");
            try
            {
                foreach (var (at, root) in Lates) NoFire(at, root);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("stages, before drawing: " + e.Message);
            }

            Lates.Clear();
        }

        /// <summary>The body of a "quiet" model, while the donor's wreck has not blown up yet.</summary>
        internal static void NoWreckFire(Instance g)
        {
            // a small one comes at once, the big explosion 5.9 s later, and its light fills the screen: there no frame is left out
            if (g.Spec.Stages?.Quiet != true) return;
            if (g.GhostT < 0.4f || (g.GhostT > 5.5f && g.GhostT < 6.5f)) Late(g.Holder.transform.position, null);
            else if (Overlay.Now >= _nextQuiet) NoFire(g.Holder.transform.position, null);
        }

        static void NoFire(Vector3 at, Transform root)
        {
            _nextQuiet = Overlay.Now + 0.1f;
            bool Fire(Transform t)
            {
                if ((t.position - at).sqrMagnitude > 18f * 18f) return false;
                for (int n = 0; t != null && n < 7; t = t.parent, n++)
                    if (t.name.StartsWith("Explosion_", StringComparison.Ordinal) && t.name.EndsWith("(Clone)", StringComparison.Ordinal)) return true;
                return false;
            }

            static bool Burns(Transform t, Transform root)
            {
                for (; t != null && t != root; t = t.parent)
                    if (t.name.Contains("Fire") || t.name.Contains("Flame") || t.name.Contains("Explosion") || t.name.Contains("Spark")) return true;
                return false;
            }

            // what the collapse's own timeline starts hangs under it, and no search of the scene finds it
            var all = new List<(ParticleSystemRenderer r, bool own)>();
            if (root != null)
                foreach (var r in root.GetComponentsInChildren<ParticleSystemRenderer>(true)) all.Add((r, true));
            foreach (var r in UnityEngine.Object.FindObjectsOfType<ParticleSystemRenderer>()) all.Add((r, false));
            foreach (var (r, own) in all)
            {
                if (r == null) continue;
                if (own && Plugin.CensusOn && Told.Add("fall " + r.transform.parent?.name + "/" + r.name)) Plugin.Note($"stages: in the fall: {r.transform.parent?.parent?.name}/{r.transform.parent?.name}/{r.name}");
                // dust and splinters of a falling building stay; a body that is no building's (root == null) is a creature's: no scrap and no smoke of the donor's wreck comes off it
                if (r.forceRenderingOff || (root != null && (r.name.StartsWith("Debris", StringComparison.Ordinal) || r.name.StartsWith("Smoke_Explosion", StringComparison.Ordinal) || r.name.StartsWith("Dust", StringComparison.Ordinal)))) continue;
                if (own ? !Burns(r.transform, root) : !Fire(r.transform)) continue;
                r.forceRenderingOff = true;
                var ps = r.GetComponent<ParticleSystem>();
                bool shone = EffectColour.Shine(ps, false);
                Quiet[r.Pointer] = (r, null, shone ? ps : null, Overlay.Now + 8f);
                if (Plugin.CensusOn && Told.Add("off " + r.name)) Plugin.Note($"stages: not drawn: {r.transform.root.name} ... {r.name}{(shone ? ", its lights off" : "")}");
                _quieted++;
            }

            var lights = new List<Light>();
            if (root != null) lights.AddRange(root.GetComponentsInChildren<Light>(true));
            foreach (var l in UnityEngine.Object.FindObjectsOfType<Light>())
                if (l != null && Fire(l.transform)) lights.Add(l);
            foreach (var l in lights)
            {
                if (l == null || !l.enabled) continue;
                l.enabled = false;
                Quiet[l.Pointer] = (null, l, null, Overlay.Now + 8f);
                _quieted++;
            }
        }

        static void GiveBack(bool all)
        {
            if (Quiet.Count == 0) return;
            foreach (var kv in new List<KeyValuePair<IntPtr, (Renderer r, Light l, ParticleSystem p, float until)>>(Quiet))
            {
                if (!all && Overlay.Now < kv.Value.until) continue;
                Quiet.Remove(kv.Key);
                try
                {
                    if (kv.Value.r != null) kv.Value.r.forceRenderingOff = false;
                    if (kv.Value.l != null) kv.Value.l.enabled = true;
                    if (kv.Value.p != null) EffectColour.Shine(kv.Value.p, true);
                }
                catch
                {
                }
            }

            if (Quiet.Count == 0 && Plugin.CensusOn) Plugin.Note($"stages: {_quieted} fires and flashes of falling donors were not drawn, all given back");
        }

        /// <summary>Destroyed while it was being built: it keeps the pose of that moment and goes down in the dust at once (Sunk).</summary>
        static readonly List<int> Gone = new List<int>();

        /// <summary>A building site that falls: what was still on its way to its place is gone at once, else it would hang in the air over the rubble.</summary>
        static void Loose(Instance inst)
        {
            if (inst.Collapse == null || !NeverStood(inst, out float built)) return;
            Landing(inst, 0f, 0f, 0f, Gone);        // makes the list
            if (!Landings.TryGetValue(Of(inst, inst.Spec.Stages.Build), out var all)) return;
            foreach (var (at, j) in all)
                if (at > built)
                    for (int k = 7; k < 10; k++) inst.Pose[j * 10 + k] = 0.001f;
        }

        static bool NeverStood(Instance inst, out float built)
        {
            built = Now.TryGetValue(inst.Entity, out var n) ? n.Built : 1f;
            return built < 0.95f && Builds(inst);
        }

        static float Sinking(Instance inst) => Math.Min(SinkSeconds, inst.CollapseLeft * 0.35f);

        /// <summary>How far the rubble has gone down, 0 to 1: only at the end of the time the game gives the collapse; a building site from the start.</summary>
        internal static float Sunk(Instance inst, float left)
        {
            if (NeverStood(inst, out _)) return Mathf.Clamp01((inst.CollapseLeft - left) / Math.Max(0.1f, Math.Min(SinkSeconds, inst.CollapseLeft)));

            float s = Sinking(inst);
            return s > 0.05f ? Mathf.Clamp01(1f - left / s) : 0f;
        }

        /// <summary>Lays the meter's joints over the pose just sampled.</summary>
        internal static void Fill(Instance inst, float dt)
        {
            Loose(inst);
            var c = Of(inst, inst.Spec.Stages?.Fill);
            if (c == null || inst.BuildStart >= 0f) return;
            float share = 1f;
            if (inst.Collapse != null)
            {
                // what the meter had lifted sinks back in the fall's first moments, it does not jump
                share = 1f - Mathf.Clamp01(inst.T / 0.4f);
                if (share <= 0f || !Shown.ContainsKey(inst.Entity)) return;
            }

            int nj = inst.M.JointCount, last = (c.Frames - 1) * nj * 10;
            if (!Moved.TryGetValue(c, out var does))
            {
                does = (new bool[nj], new bool[nj]);
                for (int j = 0; j < nj; j++)
                    for (int k = 0; k < 10; k++)
                        if ((k < 3 || k > 6) && Math.Abs(c.Data[j * 10 + k] - c.Data[last + j * 10 + k]) > 1e-4f) (k < 3 ? does.moved : does.resized)[j] = true;
                Moved[c] = does;
                Plugin.Note($"stages: {inst.Spec.Name}: its fill clip moves {Array.FindAll(does.moved, x => x).Length} joints and resizes {Array.FindAll(does.resized, x => x).Length}");
            }

            float f = (inst.Collapse != null ? Shown[inst.Entity].fill : Follow(inst, dt).fill) * (c.Frames - 1);
            int a = Math.Min((int)f, c.Frames - 1), b = Math.Min(a + 1, c.Frames - 1);
            float w = f - a;
            for (int j = 0; j < nj; j++)
            {
                if (!does.moved[j] && !does.resized[j]) continue;
                int p = a * nj * 10 + j * 10, q = b * nj * 10 + j * 10;
                for (int k = 0; k < 10; k++)
                    if (k < 3 ? does.moved[j] : k > 6 && does.resized[j])     // its place, and its size only where the clip changes it: the water goes on turning, a mirror goes on flashing by its size
                        inst.Pose[j * 10 + k] = Mathf.Lerp(inst.Pose[j * 10 + k], Mathf.Lerp(c.Data[p + k], c.Data[q + k], w), share);
            }
        }
    }
}
