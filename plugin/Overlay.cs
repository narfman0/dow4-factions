using System;
using System.Collections.Generic;
using System.IO;
using System.Diagnostics;
using Assets.Code.Gameplay.Puppet;
using KingArt.Entities.Components;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace DoW4Factions
{
    internal enum Anim { Idle, Move, Melee, Fire, Die }

    /// <summary>A Tyranid model drawn over one unit model (the donor keeps running the game, hidden).</summary>
    internal sealed class Instance
    {
        public GameObject Donor;
        public IntPtr Ptr;
        public EntityInfoComponent Info;
        public VisualPuppetController Vpc;
        public int Entity;
        public int Slot;
        public string Id;
        public ModelSpec Spec;
        public TyrModel M;
        /// <summary>Height in metres the model is drawn at: mapping.json "height", else the donor's own height times "fit".</summary>
        public float Height = 1.5f;
        public Transform Root;
        public GameObject Holder;
        /// <summary>Building under construction: grows out of the ground from this time (-1 = finished).</summary>
        public float BuildStart = -1f, BuildFloor;
        public Transform[] Joints;
        public SkinnedMeshRenderer Smr;
        public IntPtr SmrPtr;
        public readonly List<Renderer> Hidden = new List<Renderer>();
        public readonly List<UnityEngine.VFX.VisualEffect> HiddenVfx = new List<UnityEngine.VFX.VisualEffect>();
        public float NextScan;
        public Anim State = (Anim)(-1);
        public Clip Clip;
        public float T;
        public float BlendT = 1f;
        public float[] From, Pose;
        public bool[] ScaleSet;
        public int Seed;
        public bool Shown = true;
        public int Logged;
        public Vector3 LastPos;
        public float Speed;
        public float LastAttack = -99f;
        public Anim LastAttackKind;
        public bool Ghost;
        public float NextVis;
        public int Skip;
        public float Acc;
        public float GhostT;
    }

    /// <summary>
    /// Finds unit models (GameObjects with EntityInfoComponent + VisualPuppetController) of Tyranid players, hides them
    /// and draws a Tyranid model in their place, animated from the donor's own animation state
    /// (VisualPuppetController.WalkCycle / CombatLayer weights).
    /// </summary>
    internal static class Overlay
    {
        const float Blend = 0.2f;
        static readonly Dictionary<IntPtr, Instance> Instances = new Dictionary<IntPtr, Instance>();
        static readonly List<Instance> Ghosts = new List<Instance>();
        static readonly Dictionary<IntPtr, (int entity, float until)> Rejected = new Dictionary<IntPtr, (int, float)>();
        static readonly HashSet<string> Censused = new HashSet<string>();
        static readonly List<IntPtr> Drop = new List<IntPtr>();
        static float _now, _nextScan;
        static int _seed = 12345;
        static float _nextPhoto = -1f, _galleryPatience = -1f, _galleryDump;
        static int _photoN;
        static readonly Dictionary<string, int> Photographed = new Dictionary<string, int>();
        static readonly List<Vector3> RecentDeaths = new List<Vector3>();
        static readonly Dictionary<int, float> DeadEntities = new Dictionary<int, float>();
        static float _nextCorpseScan, _nextCorpseSweep;
        static float _corpseScanUntil;
        static int _weightLogs;

        public static int Count => Instances.Count;
        internal static IEnumerable<Instance> All => Instances.Values;
        internal static readonly List<GameObject> Pending = new List<GameObject>();
        static readonly List<GameObject> PendingNow = new List<GameObject>();
        internal static int Hooked, ScanFound;

        internal static int LinkedCount;

        /// <summary>EntityInfoComponent.LinkEntity postfix: any model (units, heroes, vehicles) got its entity.</summary>
        public static void Linked(EntityInfoComponent __instance)
        {
            try
            {
                LinkedCount++;
                if (__instance != null && Pending.Count < 4000) Pending.Add(__instance.gameObject);
            }
            catch
            {
            }
        }

        /// <summary>ModelInstance.RefreshID / OnRetrieveInstance postfix: a pooled model was handed to an entity.</summary>
        public static void ModelReady(KingArt.Dow.Pool.ModelInstance __instance)
        {
            try
            {
                if (__instance == null) return;
                var t = __instance.transform;
                if (t == null) return;
                Hooked++;
                if (Pending.Count < 4000) Pending.Add(t.gameObject);
            }
            catch
            {
            }
        }
        public static int GhostCount => Ghosts.Count;

        internal static int SlotOf(int entity)
        {
            try
            {
                return (int)KingArt.Entities.PuppetFactory.Instance.EntityService.GetBattleSlotId(entity);
            }
            catch
            {
                return -100;
            }
        }

        /// <summary>A dead entity's id no longer resolves to a battle slot (corpses report -100).</summary>
        static bool EntityAlive(Instance inst) => SlotOf(inst.Entity) == inst.Slot;

        /// <summary>Hidden by fog of war (game API, when it knows the entity) or by the game turning the donor's renderers off.</summary>
        static bool Hidden(Instance inst)
        {
            try
            {
                if (KingArt.Entities.PuppetFactory.Instance.EntityService.IsVisibleInFogOfWar(inst.Entity, out bool fog))
                {
                    if (fog) return true;
                }
            }
            catch
            {
            }

            // gallery: the donor's renderers are switched off by the game's culling when off screen; keep ours
            if (Gallery) return false;
            int on = 0;
            foreach (var r in inst.Hidden)
            {
                if (r != null && r.enabled && r.gameObject.activeInHierarchy) on++;
            }

            return inst.Hidden.Count > 0 && on == 0;
        }

        /// <summary>Called for a puppet controller the game just started playing (VisualPuppetController.Play hook).</summary>
        public static void Consider(VisualPuppetController vpc)
        {
            if (vpc == null) return;
            try
            {
                var go = vpc.gameObject;
                if (go == null || Instances.ContainsKey(go.Pointer)) return;
                var info = go.GetComponent<EntityInfoComponent>();
                if (info == null) return;
                Try(go, info, vpc);
            }
            catch (Exception e)
            {
                Plugin.Note("consider failed: " + e.Message);
            }
        }

        static void Try(GameObject go, EntityInfoComponent info, VisualPuppetController vpc)
        {
            var ptr = go.Pointer;
            int entity = info.EntityId;
            if (entity < 0) return;
            if (Rejected.TryGetValue(ptr, out var rej) && rej.entity == entity && _now < rej.until) return;
            var id = Ident(go, info);
            int slot = SlotOf(entity);
            Census(go, id, slot, entity);
            var spec = Packs.ForSlot(slot)?.Map.For(id);
            if (spec == null)
            {
                Rejected[ptr] = (entity, _now + 2f);
                return;
            }

            if (vpc == null) vpc = go.GetComponent<VisualPuppetController>();
            var inst = Create(go, info, vpc, spec, id, slot, entity);
            if (inst != null) Instances[ptr] = inst;
        }

        static Vector3 _camPos;

        /// <summary>Some structures (cover) carry "RuntimeEntityId..." instead of their id: read it off the prefab name for Tyranid slots.</summary>
        static string Ident(GameObject go, EntityInfoComponent info)
        {
            var id = info.Identifier;
            if (id == null || !id.StartsWith("RuntimeEntityId", StringComparison.Ordinal)) return id;
            var n = go.name;
            if (!n.StartsWith("bdg_", StringComparison.Ordinal) || info.EntityId < 0) return id;
            var pack = Packs.ForSlot(SlotOf(info.EntityId));
            if (pack == null || !n.StartsWith("bdg" + pack.DonorInfix, StringComparison.Ordinal)) return id;
            int cut = n.IndexOf("_s1", StringComparison.Ordinal);
            if (cut < 0) cut = n.IndexOf('(');
            if (cut < 0) return id;
            int skip = 3 + pack.DonorInfix.Length;
            return "bdg" + pack.Infix + n.Substring(skip, cut - skip) + (n.IndexOf("_s1", StringComparison.Ordinal) >= 0 ? "_s1" : "");
        }

        public static void Tick(float dt)
        {
            _now += dt;
            try
            {
                var cam = Camera.main;
                if (cam != null) _camPos = cam.transform.position;
            }
            catch
            {
            }

            long t0 = Stopwatch.GetTimestamp();
            // new models arrive through the ModelInstance hooks; a full scene scan is expensive (~70 ms) so it is rare
            if (Pending.Count > 0)
            {
                PendingNow.Clear();
                PendingNow.AddRange(Pending);
                Pending.Clear();
                foreach (var go in PendingNow)
                {
                    try
                    {
                        if (go == null || !go.activeInHierarchy || Instances.ContainsKey(go.Pointer)) continue;
                        var info = go.GetComponent<EntityInfoComponent>();
                        if (info == null) continue;
                        if (info.EntityId < 0)
                        {
                            Pending.Add(go); // not linked yet: retry next frame
                            continue;
                        }

                        Try(go, info, null);
                    }
                    catch
                    {
                    }
                }
            }

            if (_now >= _nextScan)
            {
                _nextScan = _now + (Hooked > 0 ? 3f : 0.5f);
                Scan();
            }

            long t1 = Stopwatch.GetTimestamp();
            Drop.Clear();
            foreach (var kv in Instances)
            {
                var inst = kv.Value;
                try
                {
                    long v0 = Stopwatch.GetTimestamp();
                    bool ok = Valid(inst);
                    Prof[4] += Stopwatch.GetTimestamp() - v0;
                    if (!ok)
                    {
                        Drop.Add(kv.Key);
                        continue;
                    }

                    Update(inst, dt);
                }
                catch (Exception e)
                {
                    Plugin.Note("overlay error on " + inst.Id + ": " + e.Message);
                    Drop.Add(kv.Key);
                }
            }

            foreach (var k in Drop) Release(k, true);
            long t2 = Stopwatch.GetTimestamp();
            TickGhosts(dt);
            long t3 = Stopwatch.GetTimestamp();
            HideCorpses();
            long t4 = Stopwatch.GetTimestamp();
            Photo();
            Prof[0] += t1 - t0;
            Prof[1] += t2 - t1;
            Prof[2] += t3 - t2;
            Prof[3] += t4 - t3;
        }

        internal static readonly long[] Prof = new long[8];

        internal static string ProfReport(int frames)
        {
            if (frames <= 0) return "";
            double f = 1000.0 / Stopwatch.Frequency / frames;
            var r = $"scan {Prof[0] * f:0.00} update {Prof[1] * f:0.00} [valid {Prof[4] * f:0.00} decide {Prof[5] * f:0.00} sample {Prof[6] * f:0.00} apply {Prof[7] * f:0.00}] ghosts {Prof[2] * f:0.00} corpses {Prof[3] * f:0.00}";
            Array.Clear(Prof, 0, Prof.Length);
            return r;
        }

        static void Scan()
        {
            try
            {
                // heroes and vehicles have no VisualPuppetController: look for entity infos
                var all = UnityEngine.Object.FindObjectsByType<EntityInfoComponent>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
                foreach (var info in all)
                {
                    var go = info.gameObject;
                    if (Instances.ContainsKey(go.Pointer)) continue;
                    int before = Instances.Count;
                    var id = Ident(go, info);
                    if (id == null || info.EntityId < 0) continue;
                    // buildings: only Tyranid ones (Ork buildings of Tyranid slots no longer exist)
                    if (id.StartsWith("bdg_", StringComparison.Ordinal) && !Packs.IsTwinPrefix(id, "bdg")) continue;
                    Try(go, info, null);
                    if (Instances.Count > before) ScanFound++;
                }
            }
            catch (Exception e)
            {
                Plugin.Note("scan failed: " + e.Message);
            }
        }

        static bool Valid(Instance inst)
        {
            if (inst.Donor == null || inst.Holder == null) return false;
            if (!inst.Donor.activeInHierarchy) return false;
            if (inst.Info == null || inst.Info.EntityId != inst.Entity) return false;
            return true;
        }

        static Instance Create(GameObject go, EntityInfoComponent info, VisualPuppetController vpc, ModelSpec spec, string id, int slot, int entity)
        {
            var m = spec.Model;
            var root = go.transform;
            var inst = new Instance
            {
                Donor = go, Ptr = go.Pointer, Info = info, Vpc = vpc, Entity = entity, Slot = slot, Id = id, Spec = spec, M = m, Root = root,
                Seed = _seed = _seed * 1103515245 + 12345, LastPos = root.position,
            };
            inst.Height = HeightFor(go, spec, id, slot);
            // donor status effects that sample the hidden donor's mesh (Waaagh! fire and the like): off
            if (DonorEffects.On)
            {
                try
                {
                    var mi = go.GetComponent<KingArt.Dow.Pool.ModelInstance>();
                    if (mi != null && mi.Vfx != null) DonorEffects.FilterOf(mi.Vfx, true);
                }
                catch (Exception e)
                {
                    Plugin.Note("overlay: donor effect filter: " + e.Message);
                }
            }

            var holder = new GameObject("fac_overlay_" + spec.Name);
            holder.transform.SetParent(root, false);
            float s = m.Height > 0.01f ? inst.Height / m.Height : 1f;
            holder.transform.localPosition = new Vector3(0f, spec.Lift, 0f);
            holder.transform.localRotation = Quaternion.Euler(0f, spec.Yaw, 0f);
            holder.transform.localScale = new Vector3(s, s, s);
            inst.Holder = holder;
            int nj = m.JointCount;
            inst.Joints = new Transform[nj];
            for (int j = 0; j < nj; j++)
            {
                var jgo = new GameObject(m.JointNames[j]);
                var t = jgo.transform;
                t.SetParent(m.Parents[j] >= 0 ? inst.Joints[m.Parents[j]] : holder.transform, false);
                int o = j * 10;
                t.localPosition = new Vector3(m.Rest[o], m.Rest[o + 1], m.Rest[o + 2]);
                t.localRotation = new Quaternion(m.Rest[o + 3], m.Rest[o + 4], m.Rest[o + 5], m.Rest[o + 6]);
                t.localScale = new Vector3(m.Rest[o + 7], m.Rest[o + 8], m.Rest[o + 9]);
                inst.Joints[j] = t;
            }

            var skinGo = new GameObject("fac_skin");
            skinGo.transform.SetParent(holder.transform, false);
            var smr = skinGo.AddComponent<SkinnedMeshRenderer>();
            smr.sharedMesh = m.Mesh;
            smr.sharedMaterials = m.Materials;
            smr.bones = inst.Joints;
            smr.rootBone = inst.Joints[0];
            smr.updateWhenOffscreen = true;
            smr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            smr.receiveShadows = true;
            inst.Smr = smr;
            inst.SmrPtr = smr.Pointer;
            var rs = root.GetComponentsInChildren<Renderer>(true);
            foreach (var r in rs)
            {
                if (r.Pointer == smr.Pointer) continue;
                skinGo.layer = r.gameObject.layer;
                holder.layer = r.gameObject.layer;
                smr.renderingLayerMask = r.renderingLayerMask;
                break;
            }

            inst.Pose = new float[nj * 10];
            inst.From = new float[nj * 10];
            inst.ScaleSet = new bool[nj];
            Array.Copy(m.Rest, inst.Pose, inst.Pose.Length);
            var gn = go.name;
            if (id.StartsWith("bdg_", StringComparison.Ordinal) && (gn.Contains("_buildup") || gn.Contains("_preview")))
            {
                inst.BuildStart = _now;
                inst.BuildFloor = gn.Contains("_preview") ? 0.05f : 0.1f;
                Grow(inst);
            }

            HideDonor(inst);
            if (Plugin.CensusOn && Instances.Count < 3) Plugin.Note($"overlay {spec.Name} on {id} entity {entity} slot {slot}");
            return inst;
        }

        const float DefaultHeight = 1.5f;
        static readonly Dictionary<string, float> DonorHeights = new Dictionary<string, float>(StringComparer.Ordinal);
        static readonly HashSet<string> HeightLogged = new HashSet<string>();

        /// <summary>The height a model is drawn at over this donor: its mapping.json "height" when given, else the
        /// donor object's own height (its mesh renderers' combined bounds, measured once per donor identifier) times
        /// the model's "fit".</summary>
        static float HeightFor(GameObject go, ModelSpec spec, string id, int slot)
        {
            if (spec.Height > 0f) return spec.Height;
            bool measured = true, site = false;
            if (!DonorHeights.TryGetValue(id, out var donor))
            {
                donor = MeasureHeight(go);
                measured = donor > 0.05f;
                // a building is first seen as a placement preview or a construction site, whose mesh is not the
                // finished building's: use it for now, remember only the finished one
                var gn = go.name;
                site = id.StartsWith("bdg_", StringComparison.Ordinal) && (gn.Contains("_buildup") || gn.Contains("_preview"));
                if (measured && !site) DonorHeights[id] = donor;
            }

            // nothing to measure: the old default, as it is
            float h = measured ? donor * (spec.Fit > 0f ? spec.Fit : 1f) : DefaultHeight;
            var pack = Packs.ForSlot(slot)?.Id ?? "-";
            if (HeightLogged.Add(pack + "/" + spec.Name + "|" + id + (site ? "|site" : "") + (measured ? "" : "|none")))
                Plugin.Note(measured
                    ? $"height {pack}/{spec.Name} on {id}: donor {donor:0.00} x fit {spec.Fit:0.00} = {h:0.00}{(site ? " (construction site or preview, until the finished building is seen)" : "")} (model's own height {spec.Model?.Height ?? 0f:0.00}, '{go.name}')"
                    : $"height {pack}/{spec.Name} on {id}: donor has no mesh bounds to measure, default {h:0.00} ('{go.name}')");
            return h;
        }

        /// <summary>Height of a donor object: its skinned and static mesh renderers' combined world bounds (effects,
        /// trails and empty renderers left out). 0 when there is nothing to measure.</summary>
        static float MeasureHeight(GameObject go)
        {
            try
            {
                var b = new Bounds();
                bool any = false;
                foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                {
                    if (r == null) continue;
                    if (r.TryCast<SkinnedMeshRenderer>() == null && r.TryCast<MeshRenderer>() == null) continue;
                    // helper meshes the game never draws (InvisibleFloorHeight under buildings)
                    var rn = r.gameObject.name;
                    if (rn.IndexOf("Invisible", StringComparison.OrdinalIgnoreCase) >= 0 || rn == "fac_skin") continue;
                    var rb = r.bounds;
                    if (rb.size.sqrMagnitude < 1e-6f) continue;
                    if (!any)
                    {
                        b = rb;
                        any = true;
                    }
                    else b.Encapsulate(rb);
                }

                return any ? b.size.y : 0f;
            }
            catch
            {
                return 0f;
            }
        }

        const float GrowSeconds = 35f;

        static void Grow(Instance inst)
        {
            float f = inst.BuildFloor == 0.05f ? 0.05f : Mathf.Clamp(inst.BuildFloor + (_now - inst.BuildStart) / GrowSeconds, inst.BuildFloor, 1f);
            if (f >= 1f) inst.BuildStart = -1f;
            inst.Holder.transform.localPosition = new Vector3(0f, inst.Spec.Lift - inst.Height * (1f - f), 0f);
        }

        static readonly Dictionary<IntPtr, bool> EffectKeep = new Dictionary<IntPtr, bool>();

        /// <summary>Particle/VFX renderers on the donor that may stay visible, tinted by Tint. Off (KeepDonorEffects): the
        /// Ork status effects (Waaagh! green fire of the stratagem buff) are VFX graphs with baked colours that cannot be
        /// tinted, and muzzle flashes sit at the Ork gun bones, so every donor effect stays hidden.</summary>
        internal static bool KeepDonorEffects;

        static bool KeepEffect(Renderer r, Transform root)
        {
            if (!KeepDonorEffects) return false;
            if (EffectKeep.TryGetValue(r.Pointer, out var keep)) return keep;
            var tn = r.GetIl2CppType().Name;
            keep = false;
            if (tn == "ParticleSystemRenderer" || tn == "VFXRenderer")
            {
                keep = true;
                for (var t = r.transform; t != null && t != root; t = t.parent)
                {
                    var n = t.name.ToLowerInvariant();
                    if (n.Contains("exhaust") || n.Contains("smoke") || n.Contains("skid") || n.Contains("trail") || n.Contains("tire") ||
                        n.Contains("tyre") || n.Contains("dust") || n.Contains("_vfx_config") || n.Contains("wheel") || n.Contains("track"))
                    {
                        keep = false;
                        break;
                    }
                }
            }

            if (EffectKeep.Count > 20000) EffectKeep.Clear();
            EffectKeep[r.Pointer] = keep;
            return keep;
        }

        static void HideDonor(Instance inst)
        {
            var rs = inst.Root.GetComponentsInChildren<Renderer>(true);
            foreach (var r in rs)
            {
                if (r == null || r.Pointer == inst.SmrPtr) continue;
                if (r.forceRenderingOff) continue;
                if (KeepEffect(r, inst.Root))
                {
                    continue;
                }

                r.forceRenderingOff = true;
                inst.Hidden.Add(r);
            }

            // vehicle VFX graphs (exhaust, tyre skid marks: their decal output ignores forceRenderingOff and drew white quads)
            foreach (var ve in inst.Root.GetComponentsInChildren<UnityEngine.VFX.VisualEffect>(true))
            {
                if (ve == null || !ve.enabled) continue;
                var r = ve.GetComponent<Renderer>();
                if (r != null && KeepEffect(r, inst.Root)) continue;
                ve.enabled = false;
                inst.HiddenVfx.Add(ve);
            }
        }

        static void RestoreDonor(Instance inst)
        {
            foreach (var r in inst.Hidden)
            {
                try
                {
                    if (r != null) r.forceRenderingOff = false;
                }
                catch
                {
                }
            }

            inst.Hidden.Clear();
            foreach (var ve in inst.HiddenVfx)
            {
                try
                {
                    if (ve != null) ve.enabled = true;
                }
                catch
                {
                }
            }

            inst.HiddenVfx.Clear();
        }

        /// <summary>Stops drawing over a donor. If its entity died, the model stays behind as a dying ghost.</summary>
        static void Release(IntPtr ptr, bool mayDie)
        {
            if (!Instances.TryGetValue(ptr, out var inst)) return;
            Instances.Remove(ptr);
            RestoreDonor(inst);
            bool died = mayDie && inst.Holder != null && inst.Shown && !EntityAlive(inst);
            if (died && inst.Spec.Die.Length > 0 && Ghosts.Count < 300)
            {
                try
                {
                    inst.Holder.transform.SetParent(null, true);
                    inst.Ghost = true;
                    inst.GhostT = 0f;
                    Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                    inst.BlendT = 0f;
                    inst.State = Anim.Die;
                    inst.Clip = Pick(inst, Anim.Die);
                    inst.T = 0f;
                    if (!inst.Holder.activeSelf) inst.Holder.SetActive(true);
                    Ghosts.Add(inst);
                    RecentDeaths.Add(inst.Holder.transform.position);
                    DeadEntities[inst.Entity] = _now + 3f;
                    _corpseScanUntil = _now + 3f;
                    return;
                }
                catch
                {
                }
            }

            try
            {
                if (inst.Holder != null) UnityEngine.Object.Destroy(inst.Holder);
            }
            catch
            {
            }
        }

        public static void ReleaseAll()
        {
            var keys = new List<IntPtr>(Instances.Keys);
            foreach (var k in keys) Release(k, false);
            foreach (var g in Ghosts)
            {
                try
                {
                    if (g.Holder != null) UnityEngine.Object.Destroy(g.Holder);
                }
                catch
                {
                }
            }

            Ghosts.Clear();
            Rejected.Clear();
            RecentDeaths.Clear();
        }

        static void TickGhosts(float dt)
        {
            for (int i = Ghosts.Count - 1; i >= 0; i--)
            {
                var g = Ghosts[i];
                g.GhostT += dt;
                try
                {
                    if (g.Holder == null || g.GhostT > 14f)
                    {
                        if (g.Holder != null) UnityEngine.Object.Destroy(g.Holder);
                        Ghosts.RemoveAt(i);
                        continue;
                    }

                    if (g.Clip != null)
                    {
                        g.T += dt;
                        Sample(g, g.Clip, Math.Min(g.T, g.Clip.Length));
                        Apply(g, dt);
                    }

                    if (g.GhostT > 9f)
                    {
                        g.Holder.transform.position += Vector3.down * (dt * 0.35f * Math.Max(1f, g.Height));
                    }
                }
                catch
                {
                    Ghosts.RemoveAt(i);
                }
            }
        }

        /// <summary>The game drops an Ork corpse/ragdoll where a donor died: hide those next to our dying Tyranids.</summary>
        static void HideCorpses()
        {
            if (RecentDeaths.Count == 0 && DeadEntities.Count == 0) return;
            if (_now > _corpseScanUntil)
            {
                RecentDeaths.Clear();
                DeadEntities.Clear();
                return;
            }

            if (_now < _nextCorpseScan) return;
            _nextCorpseScan = _now + 0.25f;
            try
            {
                // ragdoll corpses have colliders: look around each fresh death only
                foreach (var d in RecentDeaths)
                {
                    var hits = Physics.OverlapSphere(d, 2.5f, -1, QueryTriggerInteraction.Collide);
                    foreach (var c in hits)
                    {
                        var root = c.transform.root;
                        if (root.name.IndexOf("corpse", StringComparison.OrdinalIgnoreCase) < 0 && root.name.IndexOf("wreck", StringComparison.OrdinalIgnoreCase) < 0) continue;
                        foreach (var rr in root.GetComponentsInChildren<Renderer>(true)) rr.forceRenderingOff = true;
                    }
                }

                if (_now < _nextCorpseSweep) return;
                _nextCorpseSweep = _now + 1f;
                var all = UnityEngine.Object.FindObjectsOfType<SkinnedMeshRenderer>(false);
                foreach (var r in all)
                {
                    if (r.forceRenderingOff) continue;
                    var root = r.transform.root;
                    if (root.name.IndexOf("corpse", StringComparison.OrdinalIgnoreCase) < 0 && root.name.IndexOf("wreck", StringComparison.OrdinalIgnoreCase) < 0) continue;
                    var p = r.bounds.center;
                    foreach (var d in RecentDeaths)
                    {
                        var dx = p.x - d.x;
                        var dz = p.z - d.z;
                        if (dx * dx + dz * dz < 4f)
                        {
                            foreach (var rr in root.GetComponentsInChildren<Renderer>(true)) rr.forceRenderingOff = true;
                            break;
                        }
                    }
                }
            }
            catch
            {
            }
        }

        static Anim Decide(Instance inst, float dt)
        {
            // locomotion from the donor's walk cycle, attacks from its combat layer
            int cycle = -1;
            float melee = 0f, ranged = 0f;
            try
            {
                var vpc = inst.Vpc;
                if (vpc != null)
                {
                    var wc = vpc.WalkCycle;
                    if (wc != null) cycle = wc.Current;
                    var cl = vpc.CombatLayer;
                    if (cl != null)
                    {
                        var w = cl.GetAppliedWeights();
                        if (w != null && w.Length >= 11)
                        {
                            melee = Max0(Max0(w[1], w[2]), w[9]);
                            for (int k = 3; k <= 8; k++) ranged = Max0(ranged, w[k]);
                            ranged = Max0(ranged, w[10]);
                        }
                    }
                }
            }
            catch
            {
            }

            if (Plugin.CensusOn && cycle == 2 && (melee > 0.01f || ranged > 0.01f) && _weightLogs < 40)
            {
                _weightLogs++;
                Plugin.Note($"weights {inst.Id} e{inst.Entity}: melee {melee:0.00} ranged {ranged:0.00}");
            }

            var pos = inst.Root.position;
            float sp = dt > 1e-4f ? (pos - inst.LastPos).magnitude / dt : 0f;
            inst.LastPos = pos;
            inst.Speed = inst.Speed * 0.85f + Math.Min(sp, 30f) * 0.15f;
            // shooters report melee weight too while firing: a ranged weight wins when the model has a firing clip
            bool hasFire = inst.Spec.Fire.Length > 0;
            if (ranged > 0.2f && (hasFire || melee <= 0.2f))
            {
                inst.LastAttack = _now;
                inst.LastAttackKind = hasFire ? Anim.Fire : Anim.Melee;
            }
            else if (melee > 0.2f)
            {
                inst.LastAttack = _now;
                inst.LastAttackKind = Anim.Melee;
            }

            bool moving = cycle == 3 || cycle == 4 || cycle == 5 || (cycle < 0 && inst.Speed > 0.6f) || inst.Speed > 1.2f;
            if (_now - inst.LastAttack < 0.6f && inst.LastAttackKind == Anim.Melee) return Anim.Melee;
            if (moving) return Anim.Move;
            if (_now - inst.LastAttack < 1.2f && inst.LastAttackKind == Anim.Fire) return Anim.Fire;
            if (cycle == 2 && inst.Spec.Fire.Length > 0 && _now - inst.LastAttack < 4f) return Anim.Fire;
            return Anim.Idle;
        }

        /// <summary>Max that ignores NaN (unused combat layer inputs report NaN weights).</summary>
        static float Max0(float a, float b)
        {
            if (float.IsNaN(a)) a = 0f;
            if (float.IsNaN(b)) b = 0f;
            return a > b ? a : b;
        }

        static string[] ClipsFor(ModelSpec s, Anim a)
        {
            switch (a)
            {
                case Anim.Move: return s.Move.Length > 0 ? s.Move : s.Idle;
                case Anim.Melee: return s.Melee.Length > 0 ? s.Melee : s.Idle;
                case Anim.Fire: return s.Fire.Length > 0 ? s.Fire : s.Idle;
                case Anim.Die: return s.Die.Length > 0 ? s.Die : s.Idle;
                default: return s.Idle;
            }
        }

        static Clip Pick(Instance inst, Anim a)
        {
            var names = ClipsFor(inst.Spec, a);
            if (names.Length == 0) return null;
            inst.Seed = inst.Seed * 1103515245 + 12345;
            var n = names[(int)((uint)inst.Seed >> 16) % names.Length];
            inst.M.Clips.TryGetValue(n, out var c);
            return c;
        }

        static void Update(Instance inst, float dt)
        {
            bool vis = inst.Shown;
            if (_now >= inst.NextVis)
            {
                inst.NextVis = _now + 0.2f;
                vis = !Hidden(inst);
            }

            if (vis != inst.Shown)
            {
                inst.Holder.SetActive(vis);
                inst.Shown = vis;
            }

            long d0 = Stopwatch.GetTimestamp();
            var a = Decide(inst, dt);
            Prof[5] += Stopwatch.GetTimestamp() - d0;
            if (!vis) return;
            if (_now >= inst.NextScan)
            {
                inst.NextScan = _now + 0.5f;
                HideDonor(inst);
            }

            if (inst.BuildStart >= 0f) Grow(inst);

            if (a != inst.State)
            {
                if (inst.Logged < 8 && Plugin.CensusOn && Instances.Count <= 40)
                {
                    inst.Logged++;
                    Plugin.Note($"state {inst.Id} e{inst.Entity} slot {inst.Slot}: {inst.State} -> {a} (cycle {Cycle(inst)}, speed {inst.Speed:0.0})");
                }

                Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                inst.BlendT = inst.State < 0 ? Blend : 0f;
                inst.State = a;
                inst.Clip = Pick(inst, a);
                inst.T = 0f;
            }

            var clip = inst.Clip;
            if (clip == null) return;
            float rate = 1f;
            if (a == Anim.Move && inst.Spec.MoveSpeed > 0.01f)
            {
                rate = inst.Speed > 0.3f ? Mathf.Clamp(inst.Speed / inst.Spec.MoveSpeed, 0.6f, 2.2f) : 1f;
            }

            inst.T += dt * rate;
            if (clip.Length > 0 && inst.T > clip.Length)
            {
                if (a == Anim.Idle || a == Anim.Melee)
                {
                    var next = Pick(inst, a) ?? clip;
                    Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                    inst.BlendT = 0f;
                    inst.Clip = clip = next;
                    inst.T = 0f;
                }
                else if (a != Anim.Die)
                {
                    inst.T %= clip.Length;
                }
            }

            // level of detail for the pose update: every frame up close, less often far away, off screen or in crowds
            inst.Skip++;
            inst.Acc += dt;
            int every = 1;
            if (!inst.Smr.isVisible) every = 4;
            else
            {
                var d2 = (inst.Root.position - _camPos).sqrMagnitude;
                if (d2 > 90f * 90f) every = 3;
                else if (d2 > 45f * 45f || Instances.Count > 60) every = 2;
            }

            if (inst.BlendT < Blend) every = 1;
            if (every > 1 && (inst.Skip % every) != 0) return;
            float step = inst.Acc;
            inst.Acc = 0f;
            long s0 = Stopwatch.GetTimestamp();
            Sample(inst, clip, a == Anim.Die ? Math.Min(inst.T, clip.Length) : inst.T);
            long s1 = Stopwatch.GetTimestamp();
            Apply(inst, step);
            Prof[6] += s1 - s0;
            Prof[7] += Stopwatch.GetTimestamp() - s1;
        }

        static int Cycle(Instance inst)
        {
            try
            {
                return inst.Vpc?.WalkCycle?.Current ?? -1;
            }
            catch
            {
                return -2;
            }
        }

        static void Sample(Instance inst, Clip c, float t)
        {
            int nj = inst.M.JointCount;
            float f = t * c.Fps;
            int i0 = (int)Math.Floor(f);
            float w = f - i0;
            int last = c.Frames - 1;
            int i1;
            bool loop = c.Loop && inst.State != Anim.Die;
            if (loop)
            {
                i0 = ((i0 % c.Frames) + c.Frames) % c.Frames;
                i1 = (i0 + 1) % c.Frames;
            }
            else
            {
                if (i0 >= last)
                {
                    i0 = last;
                    w = 0f;
                }

                if (i0 < 0) i0 = 0;
                i1 = Math.Min(i0 + 1, last);
            }

            var d = c.Data;
            var pose = inst.Pose;
            int b0 = i0 * nj * 10, b1 = i1 * nj * 10;
            for (int j = 0; j < nj; j++)
            {
                int o = j * 10;
                int a0 = b0 + o, a1 = b1 + o;
                for (int k = 0; k < 3; k++) pose[o + k] = d[a0 + k] + (d[a1 + k] - d[a0 + k]) * w;
                for (int k = 7; k < 10; k++) pose[o + k] = d[a0 + k] + (d[a1 + k] - d[a0 + k]) * w;
                float x0 = d[a0 + 3], y0 = d[a0 + 4], z0 = d[a0 + 5], w0 = d[a0 + 6];
                float x1 = d[a1 + 3], y1 = d[a1 + 4], z1 = d[a1 + 5], w1 = d[a1 + 6];
                if (x0 * x1 + y0 * y1 + z0 * z1 + w0 * w1 < 0f)
                {
                    x1 = -x1; y1 = -y1; z1 = -z1; w1 = -w1;
                }

                float x = x0 + (x1 - x0) * w, y = y0 + (y1 - y0) * w, z = z0 + (z1 - z0) * w, ww = w0 + (w1 - w0) * w;
                float n = (float)Math.Sqrt(x * x + y * y + z * z + ww * ww);
                if (n < 1e-6f) n = 1f;
                pose[o + 3] = x / n; pose[o + 4] = y / n; pose[o + 5] = z / n; pose[o + 6] = ww / n;
            }
        }

        static void Apply(Instance inst, float dt)
        {
            int nj = inst.M.JointCount;
            var pose = inst.Pose;
            float bw = 1f;
            if (inst.BlendT < Blend)
            {
                inst.BlendT += dt;
                bw = Mathf.Clamp01(inst.BlendT / Blend);
            }

            var from = inst.From;
            for (int j = 0; j < nj; j++)
            {
                int o = j * 10;
                float px = pose[o], py = pose[o + 1], pz = pose[o + 2];
                float qx = pose[o + 3], qy = pose[o + 4], qz = pose[o + 5], qw = pose[o + 6];
                float sx = pose[o + 7], sy = pose[o + 8], sz = pose[o + 9];
                if (bw < 1f)
                {
                    px = from[o] + (px - from[o]) * bw;
                    py = from[o + 1] + (py - from[o + 1]) * bw;
                    pz = from[o + 2] + (pz - from[o + 2]) * bw;
                    float fx = from[o + 3], fy = from[o + 4], fz = from[o + 5], fw = from[o + 6];
                    if (fx * qx + fy * qy + fz * qz + fw * qw < 0f)
                    {
                        qx = -qx; qy = -qy; qz = -qz; qw = -qw;
                    }

                    qx = fx + (qx - fx) * bw; qy = fy + (qy - fy) * bw; qz = fz + (qz - fz) * bw; qw = fw + (qw - fw) * bw;
                    float n = (float)Math.Sqrt(qx * qx + qy * qy + qz * qz + qw * qw);
                    if (n > 1e-6f)
                    {
                        qx /= n; qy /= n; qz /= n; qw /= n;
                    }

                    sx = from[o + 7] + (sx - from[o + 7]) * bw;
                    sy = from[o + 8] + (sy - from[o + 8]) * bw;
                    sz = from[o + 9] + (sz - from[o + 9]) * bw;
                    pose[o] = px; pose[o + 1] = py; pose[o + 2] = pz;
                    pose[o + 3] = qx; pose[o + 4] = qy; pose[o + 5] = qz; pose[o + 6] = qw;
                    pose[o + 7] = sx; pose[o + 8] = sy; pose[o + 9] = sz;
                }

                var t = inst.Joints[j];
                t.SetLocalPositionAndRotation(new Vector3(px, py, pz), new Quaternion(qx, qy, qz, qw));
                bool unit = Math.Abs(sx - 1f) < 1e-4f && Math.Abs(sy - 1f) < 1e-4f && Math.Abs(sz - 1f) < 1e-4f;
                if (!unit || inst.ScaleSet[j])
                {
                    t.localScale = new Vector3(sx, sy, sz);
                    inst.ScaleSet[j] = !unit;
                }
            }
        }

        // ---------- diagnostics ----------

        static void Census(GameObject go, string id, int slot, int entity)
        {
            if (!Plugin.CensusOn) return;
            var key = id + "|" + slot;
            if (Censused.Contains(key)) return;
            Censused.Add(key);
            try
            {
                var rs = go.GetComponentsInChildren<Renderer>(true);
                var b = new Bounds();
                bool any = false;
                foreach (var r in rs)
                {
                    if (!any)
                    {
                        b = r.bounds;
                        any = true;
                    }
                    else b.Encapsulate(r.bounds);
                }

                var spec = Packs.ForSlot(slot)?.Map.For(id);
                Plugin.Note($"census {id} slot {slot} entity {entity} '{go.name}' renderers {rs.Length} size {b.size.x:0.00}x{b.size.y:0.00}x{b.size.z:0.00} " +
                            $"forward {go.transform.forward.ToString("F2")} pack {(Packs.ForSlot(slot)?.Id ?? "-")} model {(spec == null ? "-" : spec.Name)}");
            }
            catch (Exception e)
            {
                Plugin.Note("census " + id + " failed: " + e.Message);
            }
        }

        internal static bool Gallery;

        static bool RendererBounds(Instance i, ref Bounds b, ref bool any)
        {
            if (i.Holder == null) return false;
            foreach (var r in i.Holder.GetComponentsInChildren<Renderer>(false))
            {
                if (r == null || !r.enabled) continue;
                if (!any)
                {
                    b = r.bounds;
                    any = true;
                }
                else b.Encapsulate(r.bounds);
            }

            return any;
        }

        /// <summary>Gallery framing: the model (or its whole squad) from its renderer bounds, from the side with the
        /// fewest other Tyranid models in the line of sight, 25 degrees up.</summary>
        static void Frame(Instance best, out Vector3 target, out Vector3 camPos)
        {
            var squad = new List<Instance>();
            foreach (var o in Instances.Values)
                if (o.Shown && o.Root != null && o.Spec == best.Spec && (o.Root.position - best.Root.position).sqrMagnitude < 144f)
                    squad.Add(o);
            var b = new Bounds(best.Root.position, Vector3.one * Math.Max(best.Height, 1f));
            bool any = false;
            foreach (var o in squad) RendererBounds(o, ref b, ref any);
            target = b.center;
            float radius = Math.Max(b.extents.magnitude, 1f);
            float dist = radius / Mathf.Sin(15f * Mathf.Deg2Rad) * 0.72f;
            // obstacles: every other overlay as a sphere
            var obst = new List<(Vector3 c, float r)>();
            foreach (var o in Instances.Values)
            {
                if (!o.Shown || o.Root == null || squad.Contains(o)) continue;
                var c = o.Root.position;
                if ((c - target).sqrMagnitude > (dist + 30f) * (dist + 30f)) continue;
                float h = Math.Max(o.Height, 0.5f);
                obst.Add((c + Vector3.up * (0.5f * h), 0.6f * h + 0.5f));
            }

            var fwd = best.Root.forward;
            fwd.y = 0f;
            if (fwd.sqrMagnitude < 1e-4f) fwd = Vector3.forward;
            fwd.Normalize();
            float bestScore = float.MaxValue;
            camPos = target + fwd * dist;
            for (int k = 0; k < 16; k++)
            {
                float ang = 35f + k * 22.5f; // start front-right three-quarter view
                var hd = Quaternion.AngleAxis(ang, Vector3.up) * fwd;
                var dir = (hd * Mathf.Cos(25f * Mathf.Deg2Rad) + Vector3.up * Mathf.Sin(25f * Mathf.Deg2Rad)).normalized;
                var cp = target + dir * dist;
                float score = k * 0.01f;
                foreach (var (c, r) in obst)
                {
                    // distance from the obstacle centre to the camera->target segment
                    var seg = target - cp;
                    float t = Mathf.Clamp01(Vector3.Dot(c - cp, seg) / seg.sqrMagnitude);
                    float d = (cp + seg * t - c).magnitude;
                    if (d < r + 0.3f * radius) score += 1f + (r - d) / r;
                }

                if (score < bestScore)
                {
                    bestScore = score;
                    camPos = cp;
                }
            }
        }
        static GameObject _camGo;
        static Camera _cam;
        static RenderTexture _rt;

        /// <summary>Two packs can both have a model called bld_hq: pictures are counted per pack and model.</summary>
        static string PhotoKey(Instance inst) => (Packs.ForSlot(inst.Slot)?.Id ?? "-") + "/" + inst.Spec.Name;

        /// <summary>Showcase: which of a pack's models have been drawn and photographed so far.</summary>
        internal static string ShowcaseReport(Pack p)
        {
            var live = new HashSet<string>();
            foreach (var i in Instances.Values)
                if (Packs.ForSlot(i.Slot) == p) live.Add(i.Spec.Name);
            var shot = new List<string>();
            var waiting = new List<string>();
            var unseen = new List<string>();
            foreach (var m in p.Map.Models.Keys)
            {
                if (Photographed.ContainsKey(p.Id + "/" + m)) shot.Add(m);
                else if (live.Contains(m)) waiting.Add(m);
                else unseen.Add(m);
            }

            shot.Sort(StringComparer.Ordinal);
            waiting.Sort(StringComparer.Ordinal);
            unseen.Sort(StringComparer.Ordinal);
            return $"photographed {shot.Count} of {p.Map.Models.Count} models [{string.Join(" ", shot)}]; drawn but not photographed [{string.Join(" ", waiting)}]; " +
                   $"never drawn (not spawned, off screen, or the model failed) [{string.Join(" ", unseen)}]";
        }

        /// <summary>Close-up pictures of overlays for checking (config PhotoEvery seconds, 0 = off).</summary>
        static void Photo()
        {
            if (Plugin.PhotoEvery <= 0f || Instances.Count == 0) return;
            if (_nextPhoto < 0f) _nextPhoto = _now + Plugin.PhotoFirst;
            if (_now < _nextPhoto || _photoN >= Plugin.PhotoMax) return;
            _nextPhoto = _now + Plugin.PhotoEvery;
            // prefer the model with the fewest pictures so far
            Instance best = null;
            int bestN = int.MaxValue;
            foreach (var inst in Instances.Values)
            {
                if (!inst.Shown || inst.Holder == null) continue;
                // showcase: only the pack that is being shown
                if (SpawnTest.ShowcaseOn && Packs.ForSlot(inst.Slot)?.Id != SpawnTest.Showcase) continue;
                // gallery: only models not yet taken, standing still (moving ones are taken in a second round)
                if (Gallery && Photographed.ContainsKey(PhotoKey(inst))) continue;
                if (Gallery && inst.State != Anim.Idle && (_galleryPatience < 0f || _now < _galleryPatience)) continue;
                Photographed.TryGetValue(PhotoKey(inst), out var n);
                if (n < bestN)
                {
                    bestN = n;
                    best = inst;
                }
            }

            if (Gallery && best == null && _galleryPatience < 0f) _galleryPatience = _now + 20f;
            if (Gallery && best == null && _now > _galleryDump)
            {
                _galleryDump = _now + 15f;
                var seen = new HashSet<string>();
                var sb = new System.Text.StringBuilder("gallery: waiting; not yet taken:");
                foreach (var inst in Instances.Values)
                    if (!Photographed.ContainsKey(PhotoKey(inst)) && seen.Add(PhotoKey(inst)))
                        sb.Append($" {inst.Spec.Name}(shown {inst.Shown}, holder {inst.Holder != null}, state {inst.State}, at {(inst.Root == null ? "-" : inst.Root.position.ToString("F0"))})");
                Plugin.Note(sb.ToString());
            }
            if (best != null) Photographed[PhotoKey(best)] = bestN + 1;
            if (best == null) return;
            try
            {
                if (_cam == null)
                {
                    _camGo = new GameObject("fac_photo_cam");
                    UnityEngine.Object.DontDestroyOnLoad(_camGo);
                    _cam = _camGo.AddComponent<Camera>();
                    _cam.enabled = false;
                    _cam.fieldOfView = 30f;
                    _cam.nearClipPlane = 0.1f;
                    _cam.farClipPlane = 600f;
                    _rt = Gallery ? new RenderTexture(1920, 1080, 24, RenderTextureFormat.ARGB32) : new RenderTexture(1280, 720, 24, RenderTextureFormat.ARGB32);
                    if (Gallery) _rt.antiAliasing = 4;
                    _rt.Create();
                    _cam.targetTexture = _rt;
                }

                // the game camera's layers: helper meshes (InvisibleFloorHeight placeholders under Ork buildings) sit
                // on layers it never draws; with everything on they came out as white quads
                if (Camera.main != null) _cam.cullingMask = Camera.main.cullingMask;

                Vector3 target, camPos;
                if (Gallery) Frame(best, out target, out camPos);
                else
                {
                    target = best.Root.position;
                    float h = Math.Max(best.Height, 1f);
                    var fwd = best.Root.forward;
                    var side = best.Root.right;
                    var dir = (fwd * 0.8f + side * 0.6f).normalized;
                    if ((_photoN & 1) == 1) dir = (side * 1f - fwd * 0.2f).normalized;
                    float dist = 3.5f * h + 4f;
                    camPos = target + dir * dist + Vector3.up * (1.2f * h + 2f);
                    target += Vector3.up * (0.45f * h);
                }

                // gallery: the game's own camera (its HDRP settings draw decals and lighting right), put back at once
                var main = Gallery && Plugin.PhotoMainCam ? Camera.main : null;
                Camera cam = main != null ? main : _cam;
                Vector3 oldPos = default;
                Quaternion oldRot = default;
                RenderTexture oldRt = null;
                float oldFov = 0f;
                if (main != null)
                {
                    oldPos = main.transform.position;
                    oldRot = main.transform.rotation;
                    oldRt = main.targetTexture;
                    oldFov = main.fieldOfView;
                    main.targetTexture = _rt;
                    main.fieldOfView = 30f;
                }

                cam.transform.position = camPos;
                cam.transform.LookAt(target);
                // gallery: decal meshes draw as white quads in our camera (no decal pass): off for the shot
                var decals = new List<Renderer>();
                if (Gallery && main == null)
                    foreach (var r in UnityEngine.Object.FindObjectsOfType<MeshRenderer>())
                    {
                        if (r == null || !r.enabled) continue;
                        var m = r.sharedMaterial;
                        if (m == null || m.shader == null || m.shader.name.IndexOf("Decal", StringComparison.OrdinalIgnoreCase) < 0) continue;
                        if ((r.bounds.center - target).sqrMagnitude > 120f * 120f) continue;
                        r.enabled = false;
                        decals.Add(r);
                    }

                var projectors = new List<UnityEngine.Rendering.HighDefinition.DecalProjector>();
                if (Gallery && main == null)
                    foreach (var dp in UnityEngine.Object.FindObjectsOfType<UnityEngine.Rendering.HighDefinition.DecalProjector>())
                    {
                        if (dp == null || !dp.enabled || (dp.transform.position - target).sqrMagnitude > 120f * 120f) continue;
                        dp.enabled = false;
                        projectors.Add(dp);
                    }

                try
                {
                    cam.Render();
                }
                finally
                {
                    foreach (var r in decals)
                        if (r != null) r.enabled = true;
                    foreach (var dp in projectors)
                        if (dp != null) dp.enabled = true;
                    if (main != null)
                    {
                        main.transform.position = oldPos;
                        main.transform.rotation = oldRot;
                        main.targetTexture = oldRt;
                        main.fieldOfView = oldFov;
                    }
                }

                var prev = RenderTexture.active;
                RenderTexture.active = _rt;
                var tex = new Texture2D(_rt.width, _rt.height, TextureFormat.RGB24, false);
                tex.ReadPixels(new Rect(0, 0, _rt.width, _rt.height), 0, 0);
                tex.Apply();
                RenderTexture.active = prev;
                var png = ImageConversion.EncodeToPNG(tex);
                UnityEngine.Object.Destroy(tex);
                _photoN++;
                var file = Path.Combine(Plugin.DebugDir, $"photo_{_photoN:00}_{Packs.ForSlot(best.Slot)?.Id ?? "x"}_{best.Spec.Name}_{best.State}.png");
                File.WriteAllBytes(file, png);
                Plugin.Note($"photo {file} ({best.Id}, slot {best.Slot}, state {best.State}, at {target}, {Instances.Count} overlays, {Ghosts.Count} ghosts)");
            }
            catch (Exception e)
            {
                Plugin.Note("photo failed: " + e);
                Plugin.PhotoEvery = 0f;
            }
        }
    }
}
