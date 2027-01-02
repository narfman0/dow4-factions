using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Diagnostics;
using Assets.Code.Gameplay.Puppet;
using KingArt.Entities.Components;
using UnityEngine;
using Debug = UnityEngine.Debug;

namespace DoW4Factions
{
    internal enum Anim { Idle, Move, Melee, Fire, Die, Sync, Jump }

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
        /// <summary>The height did not come from the building's own finished object (HeightFor): asked again.</summary>
        public bool HeightProvisional;
        public Transform Root;
        public GameObject Holder;
        /// <summary>Building under construction: grows out of the ground from this time (-1 = finished).</summary>
        public float BuildStart = -1f, BuildFloor;
        /// <summary>How far its door stands open in the pose shown last, 0 to 1 (Doors.cs).</summary>
        public float Door;
        /// <summary>The donor object is the collapse of a destroyed building (bdg_..._destruction): the model sinks into the ground with it.</summary>
        public Assets.Code.Gameplay.Structures.StructureVisualWreck Collapse;
        public float CollapseLeft;
        /// <summary>Of a collapse: what the standing building's overlay was, shown, not shown or none (for DonorWatch).</summary>
        public string Stood;
        public Transform[] Joints;
        public SkinnedMeshRenderer Smr;
        /// <summary>Levels.cs: the step shown now and every step's materials in this slot's colours; null = the model has one mesh only.</summary>
        public int Level;
        public Material[][] LevelMats;
        /// <summary>Test: the way of drawing it has been given (SwarmPerf.cs).</summary>
        public int SwarmStamp;
        public IntPtr SmrPtr;
        /// <summary>Not measured and not skinned while nobody sees it (Overlay.FixedBox), and the box it has now: 0 = measured in every frame, 1 = fixed, 2 = fixed, for a dying one.</summary>
        public bool Boxed;
        public int Box;
        /// <summary>Further renderers of the same model (Lod.cs): thinner levels, one for the shadow alone.</summary>
        public readonly List<Renderer> Also = new List<Renderer>();
        /// <summary>Is any part of it on the screen? One level of a LODGroup hides the others, the first one too.</summary>
        public bool Seen
        {
            get
            {
                if (Smr.isVisible) return true;
                foreach (var r in Also) if (r != null && r.isVisible) return true;
                return false;
            }
        }

        public readonly List<Renderer> Hidden = new List<Renderer>();
        /// <summary>Set when Smoke.cs put its entries into the donor's effect list for this overlay: whose list, and what stood there.</summary>
        public KingArt.Dow.Pool.ModelInstanceVfxController Smoke;
        public List<KingArt.VFX.VisualEffectConfiguration> SmokeWas;
        /// <summary>Lamps and their flares of a donor building that is shown in stages, or of a donor whose model says "lamps": false (Stages.HideLights).</summary>
        public readonly List<Behaviour> HiddenLights = new List<Behaviour>();
        public readonly List<UnityEngine.VFX.VisualEffect> HiddenVfx = new List<UnityEngine.VFX.VisualEffect>();
        public float NextScan;
        public Anim State = (Anim)(-1);
        public Clip Clip;
        public float T;
        public float BlendT = 1f;
        public bool Posed, OneSkin;
        /// <summary>The clip being left, which plays on under the blend (Overlay.Leave); null = its last pose is held.</summary>
        public Clip Prev;
        public float PrevT, PrevRate = 1f, Rate = 1f;
        /// <summary>When the state last changed (Overlay time), for the smoothness report.</summary>
        public float StateAt = -9f;
        public float[] From, Pose;
        /// <summary>This overlay stands on the corpse object the game shows a killed soldier with (Felled): it falls.</summary>
        public bool Falls;
        /// <summary>Where the model stands on that object; it does not hang under it, for the object is switched off a frame before the body is laid.</summary>
        public Vector3 FallPos;
        public Quaternion FallRot;
        /// <summary>A building of many pieces (Stages.cs): what its joints were set to last. Most of them stand still, and setting a joint costs more than looking.</summary>
        public float[] Set;
        public bool[] ScaleSet;
        public int Seed;
        public bool Shown = true;
        /// <summary>The game has switched the donor off where it stands (out of view, or in fog): kept, not drawn (Overlay.IsParked).</summary>
        public bool Parked;
        /// <summary>Instance id of the donor's parent transform; a donor that goes back to the pool gets another one.</summary>
        public int ParentId;
        /// <summary>When the overlay was made (Overlay time): a model is photographed only once it has settled.</summary>
        public float Born;
        public int Logged;
        public Vector3 LastPos;
        /// <summary>Where the model itself was drawn last, in the world. The game shrinks a dying unit's object to nothing at the
        /// map's origin before the overlay lets go of it: its body is laid here instead.</summary>
        public Vector3 BodyPos, BodyScale;
        public Quaternion BodyRot;
        public float Speed, SpeedWas;
        public float LastAttack = -99f;
        public Anim LastAttackKind;
        public bool Ghost;
        public float NextVis;
        public int Skip;
        public float Acc;
        public float GhostT;
        /// <summary>Body of a vehicle whose entity is still there: the donor's wreck stands and blows up later (Overlay.Wrecks).</summary>
        public bool Wreck;
        /// <summary>What the game keeps of the donor here, undrawn (Overlay.RemainsDrawn): the body lies there as long as that does.</summary>
        internal Overlay.Fallen Fallen;
        /// <summary>When a body starts to sink into the ground, seconds after the death.</summary>
        public float SinkAt = 9f;
        /// <summary>A vehicle without a death clip tips over instead: how far down the ground is, where it stood and how.</summary>
        public float Drop = -1f;
        public Vector3 DropFrom;
        public Quaternion DropRot;
        /// <summary>A fallen commander waiting to be revived (the game's DownedHero, an entity and object of its own).</summary>
        public bool Downed;
        /// <summary>Where its death clip starts: the dying model it takes over from had come this far.</summary>
        public float DownT;
        /// <summary>That model, while it still plays a paired death.</summary>
        public Instance DownAfter;
        /// <summary>Pack id + "/" + model name (pictures and reports are counted per pack and model).</summary>
        public string Key;
        /// <summary>Its guns, when mapping.json names them; null for most models.</summary>
        public Aim Aim;
        /// <summary>The donor's guns whose shots start at this model's barrels (Muzzle.cs); null = none.</summary>
        public List<Muzzle.Point> Muzzles;
        public int MuzzleStamp, MuzzleSkip;
        /// <summary>No VisualPuppetController: its attacks are read from the simulation (Combat).</summary>
        public bool Watched;
        /// <summary>The paired melee move being shown (SyncMoves), null otherwise.</summary>
        public SyncMoves.BakedClip Sync;
        /// <summary>The donor's avatar id for SyncMoves; 0 = not asked yet, -1 = none.</summary>
        public int DonorAvatar;
        public int Hand;              // 1 = the donor's moves are shown mirrored, -1 = not, 0 = not asked yet (SyncMoves.Mirrored)
        public string HandDonor;      // which entry of RightHanded or LeftStriking its donor is
        /// <summary>Ghost of a model that died in such a move.</summary>
        public SyncPlay Death;
        public int Logged2;
        /// <summary>The close combat action whose strike is being shown (CodiMoves).</summary>
        public int StrikeUId = -1;
        /// <summary>Which of the action's blows is shown.</summary>
        public int StrikeBlow = -1;
        /// <summary>The fast move clips are in use (mapping.json "run").</summary>
        public bool Running;
        /// <summary>Jump troops: the donor's hips, which carry the whole height of its jump (Jumps.cs); null for everybody else.</summary>
        public Jump Jump;
        /// <summary>A drop pod that comes down and opens (Pods.cs); null for everything else.</summary>
        public Pods.Landing Landing;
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
        internal static float Now => _now;
        static int _seed = 12345;
        static float _nextPhoto = -1f, _galleryDump;
        static int _photoN;
        static readonly Dictionary<string, int> Photographed = new Dictionary<string, int>();
        static readonly List<Vector3> RecentDeaths = new List<Vector3>();
        static readonly Dictionary<int, float> DeadEntities = new Dictionary<int, float>();
        static float _nextCorpseScan, _nextCorpseSweep;
        static float _corpseScanUntil;
        static int _weightLogs;

        public static int Count => Instances.Count;
        internal static int ParkedCount;
        /// <summary>The models that are drawn or could be this moment (not those whose donor is switched off).</summary>
        internal static IEnumerable<Instance> All
        {
            get
            {
                foreach (var i in Instances.Values)
                    if (!i.Parked) yield return i;
            }
        }
        /// <summary>Test: a close picture of a slot's model of that name, dying ones first (debug/[file].png), and what it does, for the log.</summary>
        internal static string PhotoOf(int slot, string model, string file)
        {
            var i = Ghosts.Concat(All).FirstOrDefault(x => x.Slot == slot && x.Spec.Name == model && x.Holder != null && (x.Ghost || x.Shown));
            if (i == null) return $"{file}: {model} is not drawn";
            return $"{GroupShot.Take(new List<Instance> { i }, 30f, 1.4f, 18f, file)}; {(i.Ghost ? $"dying for {i.GhostT:0.0} s" : "alive")}, {i.State}, clip {i.Clip?.Name}, strike {CodiMoves.For(i)?.Strike == true}";
        }

        /// <summary>Test: what stands on the screen for this member of a squad, for the log.</summary>
        internal static string DrawnFor(int member)
        {
            var i = All.FirstOrDefault(x => x.Entity == member);
            return i == null ? "NO PACK MODEL" : $"drawn as {i.Spec.Name}{(i.Holder == null || !i.Shown ? " (not shown now)" : i.Smr != null && i.Seen ? ", on the screen" : "")}{(i.Box > 0 ? ", fixed box" : "")}, donor puppet {i.Id}";
        }

        /// <summary>Test: one picture of these members together (debug/[file].png).</summary>
        internal static string PhotoOf(List<int> members, string file)
        {
            var l = All.Where(x => members.Contains(x.Entity) && x.Holder != null && x.Shown).ToList();
            return l.Count == 0 ? $"{file}: none is drawn" : $"{GroupShot.Take(l, 30f, l.Count == 1 ? 1.6f : 1f, 22f, file)}; {l.Count} of {members.Count} members";
        }

        /// <summary>Test: the pack model nearest to a place, live or dying, for the log.</summary>
        internal static string Nearest(Vector3 at) => Nearest(at, out _);
        internal static float NearestAt(Vector3 at)
        {
            Nearest(at, out float d);
            return d;
        }

        static string Nearest(Vector3 at, out float metres)
        {
            Instance best = null;
            float d = 1e9f;
            bool ghost = false;
            foreach (var i in Instances.Values)
            {
                if (i.Vpc == null || i.Root == null || i.Parked) continue;
                float x = (i.LastPos - at).sqrMagnitude;
                if (x < d) { d = x; best = i; ghost = false; }
            }

            foreach (var g in Ghosts)
            {
                if (g.Holder == null) continue;
                float x = (g.Holder.transform.position - at).sqrMagnitude;
                if (x < d) { d = x; best = g; ghost = true; }
            }

            metres = (float)Math.Sqrt(d);
            return best == null ? "no pack model" : $"nearest pack model {best.Spec.Name} e{best.Entity} {(ghost ? "dying" : "alive")} {Math.Sqrt(d):0.0} m";
        }

        /// <summary>Entities that have had an overlay in this battle: what the game leaves of their donors is ours.</summary>
        static readonly HashSet<int> Entities = new HashSet<int>();
        internal static bool Ours(int entity) => Entities.Contains(entity);
        /// <summary>The pack slot a building belonged to when it was last seen in one.</summary>
        static readonly Dictionary<int, int> Owners = new Dictionary<int, int>();

        /// <summary>Does one of our models die at this place (its unit is gone, or it lies there already)?</summary>
        internal static bool DeadNear(Vector3 at, float radius)
        {
            float r2 = radius * radius;
            foreach (var i in Instances.Values)
                if (i.BuildStart < 0f && !i.Parked && i.Root != null && (i.LastPos - at).sqrMagnitude < r2 && !EntityAlive(i)) return true;
            foreach (var g in Ghosts)
                if (g.Holder != null && g.GhostT < 9f && (g.Holder.transform.position - at).sqrMagnitude < r2) return true;
            return false;
        }

        /// <summary>Test (DonorWatch): what is known of a donor object, and of one of its parts that is drawn.</summary>
        internal static string Known(IntPtr donor, Renderer part)
        {
            bool blank = false;
            if (!Instances.TryGetValue(donor, out var i) && !(blank = Blanks.TryGetValue(donor, out i))) return "no pack model on it" + (Waiting.ContainsKey(donor) ? ", waiting" : Rejected.ContainsKey(donor) ? ", rejected" : "");
            bool had = false;
            foreach (var r in i.Hidden) if (r != null && part != null && r.Pointer == part.Pointer) had = true;
            return $"{(blank ? "blank" : i.Spec.Name)} on it for {_now - i.Born:0.00} s, {(i.Parked ? "parked" : i.Shown ? "shown" : "not shown")}, first part {(had ? "was hidden before" : "is new")}, {i.Hidden.Count} hidden, next look in {i.NextScan - _now:0.00} s";
        }

        internal static Instance Of(IntPtr donor) => Instances.TryGetValue(donor, out var i) ? i : null;
        internal static readonly List<GameObject> Pending = new List<GameObject>();
        static readonly List<GameObject> PendingNow = new List<GameObject>();
        internal static int Hooked, ScanFound, ScanBlank, GoneHidden;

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
                Felled.Reused(t.gameObject);
                if (Pending.Count < 4000) Pending.Add(t.gameObject);
                if (DonorWatch.On) DonorWatch.Add(t.gameObject);
                if (JumpWatch.On) JumpWatch.Add(__instance, t.gameObject);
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
        static bool EntityAlive(Instance inst) => SlotOf(inst.Entity) == inst.Slot ||
            (Felled.Stays && _now - inst.Born < 5f && inst.Donor != null && inst.Donor.name.Contains("_corpse"));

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

            if (Pods.Always(inst)) return false;
            // gallery: the donor's renderers are switched off by the game's culling when off screen; keep ours
            if (Gallery) return false;
            int on = 0;
            foreach (var r in inst.Hidden)
            {
                if (r != null && r.enabled && r.gameObject.activeInHierarchy) on++;
            }

            return inst.Hidden.Count > 0 && on == 0 && !(IsBuilding(inst.Id) ? BuildPerf.NoDonor : SwarmPerf.NoDonor);
        }

        /// <summary>Test (DonorWatch): are any of the donor's meshes switched on by the game, and is the entity in fog (1, 0, ? = the game does not know it)?</summary>
        internal static bool MeshesOn(Instance inst)
        {
            foreach (var r in inst.Hidden) if (r != null && r.enabled && r.gameObject.activeInHierarchy) return true;
            return false;
        }

        internal static char InFog(int entity)
        {
            try
            {
                return !KingArt.Entities.PuppetFactory.Instance.EntityService.IsVisibleInFogOfWar(entity, out bool fog) ? '?' : fog ? '1' : '0';
            }
            catch
            {
                return '?';
            }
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
            if (entity < 0 || Blanks.ContainsKey(ptr)) return;
            if (IsBuilding(info.Identifier) ? BuildPerf.Stock : SwarmPerf.Stock) return;
            if (Rejected.TryGetValue(ptr, out var rej) && rej.entity == entity && _now < rej.until) return;
            var id = Ident(go, info);
            int slot = SlotOf(entity);
            bool falls = Felled.Corpse(ptr, entity, ref slot);
            Census(go, id, slot, entity);
            var pack = PackOf(id, entity, ref slot);
            if (pack != null && Wrecks.ContainsKey(entity))
            {
                // the object the donor's wreck is shown with: our body lies there already, or TickBlanks lays it there
                MakeBlank(go, info, id, slot, entity, pack, true);
                return;
            }

            if (pack == null && slot < 0 && Announce && !falls && Ours(entity) && Packs.OfKey(id) is { } had)
            {
                // the game switches a soldier's object on once more although he has just died (out of a paired move mostly): his body is there or was never seen
                MakeBlank(go, info, id, slot, entity, had, true);
                GoneHidden++;
                return;
            }

            var spec = pack?.Map.For(id);
            if (pack != null && id != null && SpawnTest.ShowcaseOn) SeenIds[pack.Id + "/" + id] = spec == null ? "" : spec.Name;
            if (spec == null)
            {
                Rejected[ptr] = (entity, _now + 2f);
                Tell(ptr, entity, pack == null ? "its slot had no pack" : "no pack model for it");
                return;
            }

            var collapse = IsBuilding(id) && go.name.Contains("destruction") ? go.GetComponent<Assets.Code.Gameplay.Structures.StructureVisualWreck>() : null;
            if (ReferenceEquals(spec, Mapping.None) || (collapse != null && spec.Die.Length > 0)) // (one that dies by a clip of its own lies there already)
            {
                MakeBlank(go, info, id, slot, entity, pack, collapse != null);
                return;
            }

            if (falls && Ghosts.Exists(g => g.Entity == entity))
            {
                MakeBlank(go, info, id, slot, entity, pack, true); // our body lies there already
                return;
            }

            if (!Pods.On && Pods.IsFalling(id)) return;
            spec = Squadmates.Of(pack, spec, entity);
            if (vpc == null) vpc = go.GetComponent<VisualPuppetController>();
            var inst = Create(go, info, vpc, spec, id, slot, entity, collapse);
            if (inst != null)
            {
                if (collapse != null) TakeOver(inst);
                if (falls) Fall(inst);
                Instances[ptr] = inst;
                inst.Key = PhotoKey(inst);
                EverDrawn.Add(inst.Key);
            }
        }

        /// <summary>[Test] KeepFalling: false = as up to 0.7.0, a collapse on Ork rules is not drawn for its first 0.2 s.</summary>
        internal static bool KeepFalling = true;

        /// <summary>
        /// A collapse goes on with what the player saw of the standing building, whose overlay is still there in the frame of the swap.
        /// The game switches the meshes of an Ork collapse on only later in that frame: looked at now, a building in plain view
        /// passes for hidden (Hidden) and stays away until the next look. One that was not shown (fog, out of view) gets the usual look at once.
        /// </summary>
        static void TakeOver(Instance fall)
        {
            fall.Stood = "none";
            foreach (var i in Instances.Values)
            {
                if (i.Entity != fall.Entity || i.Collapse != null || i.Ptr == fall.Ptr) continue;
                bool shown = i.Shown && !i.Parked;
                fall.Stood = shown ? "shown" : "not shown";
                if (DonorWatch.On) fall.Stood += $" (looked at now: {(Hidden(fall) ? "hidden" : "visible")}, donor's meshes {(MeshesOn(fall) ? "on" : "off")}, fog {InFog(fall.Entity)})";
                if (!shown) continue;
                if (KeepFalling) fall.NextVis = _now + 0.2f;
                return;
            }
        }

        // ---------- puppets mapped to "none": hidden, nothing drawn ----------

        static readonly Dictionary<IntPtr, Instance> Blanks = new Dictionary<IntPtr, Instance>();
        static readonly HashSet<string> BlankNoted = new HashSet<string>(StringComparer.Ordinal);
        internal static int BlankCount => Blanks.Count;

        /// <summary>
        /// A puppet whose most specific mapping key says "none" (Mapping.None): its donor is hidden like any
        /// other and no model is drawn in its place. Kept beside the overlays (an Instance without a holder), so
        /// renderers the game adds later are hidden too and the donor is given back when its pooled object goes
        /// to another entity.
        /// </summary>
        static void MakeBlank(GameObject go, EntityInfoComponent info, string id, int slot, int entity, Pack pack, bool wreck = false)
        {
            var inst = new Instance { Donor = go, Ptr = go.Pointer, Info = info, Entity = entity, Slot = slot, Id = id, Spec = Mapping.None, Root = go.transform, Born = _now, LastPos = go.transform.position, ParentId = ParentOf(go.transform) };
            if (DonorEffects.On)
            {
                try
                {
                    var mi = go.GetComponent<KingArt.Dow.Pool.ModelInstance>();
                    if (mi != null && mi.Vfx != null) DonorEffects.FilterOf(mi.Vfx, pack);
                }
                catch
                {
                }
            }

            HideDonor(inst);
            Blanks[inst.Ptr] = inst;
            Tell(inst.Ptr, entity, wreck ? "hidden, a dead one's" : "hidden, mapped to none");
            if (!wreck && BlankNoted.Add(pack.Id + "/" + id))
                Plugin.Note($"overlay: {id} (slot {slot}) is mapped to \"none\": donor hidden ({inst.Hidden.Count} renderers), nothing drawn in its place");
        }

        static void TickBlanks()
        {
            if (Blanks.Count == 0) return;
            Drop.Clear();
            foreach (var kv in Blanks)
            {
                var b = kv.Value;
                try
                {
                    if (b.Donor == null || b.Info == null || b.Info.EntityId != b.Entity)
                    {
                        Drop.Add(kv.Key);
                        continue;
                    }

                    if (!b.Donor.activeInHierarchy)
                    {
                        if (!IsParked(b)) Drop.Add(kv.Key);
                        continue;
                    }

                    if (b.Slot < 0 && SlotOf(b.Entity) >= 0)
                    {
                        Drop.Add(kv.Key); // not gone after all
                        Pending.Add(b.Donor);
                        continue;
                    }

                    if (Announce && Wrecks.ContainsKey(b.Entity) && !Laid.Contains(b.Entity) && !Hidden(b))
                    {
                        Unlaid.Add(b);
                        continue;
                    }

                    if (_now < b.NextScan) continue;
                    b.NextScan = _now + 0.5f;
                    b.ParentId = ParentOf(b.Root);
                    b.LastPos = b.Root.position;
                    HideDonor(b);
                }
                catch
                {
                    Drop.Add(kv.Key);
                }
            }

            foreach (var k in Drop)
            {
                var b = Blanks[k];
                Blanks.Remove(k);
                RestoreDonor(b);
                Tell(k, b.Entity, "hidden before, let go");
                if (Announce) Again(b);
                // its corpse is the donor's too: hidden like those of the models that are drawn
                if (!EntityAlive(b) && !Wargear.TookOut(b.Entity))
                {
                    RecentDeaths.Add(b.LastPos);
                    DeadEntities[b.Entity] = _now + 3f;
                    _corpseScanUntil = _now + 3f;
                }
            }

            if (Unlaid.Count == 0) return;
            foreach (var b in Unlaid)
            {
                try
                {
                    LayLate(b);
                }
                catch (Exception e)
                {
                    Laid.Add(b.Entity); // once is enough
                    Plugin.Note($"body of {b.Id} e{b.Entity}: {e.Message}");
                }
            }

            Unlaid.Clear();
        }

        static Vector3 _camPos;
        static Camera _main;

        /// <summary>Some structures (cover) carry "RuntimeEntityId..." instead of their id: read it off the prefab name for Tyranid slots.</summary>
        internal static string Ident(GameObject go, EntityInfoComponent info)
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
                var cam = _main = Camera.main;
                if (cam != null) _camPos = cam.transform.position;
            }
            catch
            {
                _main = null;
            }

            long t0 = Stopwatch.GetTimestamp();
            Pods.Load();
            TickWrecks();
            TickRemains();
            // new models arrive through the ModelInstance hooks; looking through the whole scene takes 45 to 105 ms, so that is done at the start of a battle only
            if (Pending.Count > 0)
            {
                PendingNow.Clear();
                PendingNow.AddRange(Pending);
                Pending.Clear();
                foreach (var go in PendingNow)
                {
                    try
                    {
                        if (go == null) continue;
                        var info = go.GetComponent<EntityInfoComponent>();
                        if (info == null) continue;
                        if (Instances.TryGetValue(go.Pointer, out var had))
                        {
                            if (had.Entity == info.EntityId) continue;
                            Release(go.Pointer, true); // the object serves another entity now
                        }

                        if (Blanks.TryGetValue(go.Pointer, out var blank))
                        {
                            if (blank.Entity == info.EntityId) continue;
                            Blanks.Remove(go.Pointer); // the object serves another entity now
                            RestoreDonor(blank);
                        }

                        if (!go.activeInHierarchy)
                        {
                            Tell(go.Pointer, info.EntityId, "handed over switched off");
                            Wait(go, info);
                            continue;
                        }

                        if (info.EntityId < 0)
                        {
                            Pending.Add(go); // not linked yet: retry next frame
                            continue;
                        }

                        Try(go, info, null);
                    }
                    catch (Exception e)
                    {
                        if (_handFaults++ < 20) Plugin.Note("overlay of an object handed over failed: " + e.Message);
                    }
                }
            }

            TickWaiting();
            if (BuildPerf.Changed || SwarmPerf.Changed) Redo();
            if (_now >= _nextScan && (_looks > 0 || KeepLooking || SwarmPerf.Look) && !(SwarmPerf.NoScan && Hooked > 0))
            {
                _nextScan = _now + (Hooked > 0 ? 3f : 0.5f);
                Scan();
                if (_looks > 0 && !StillLoading() && --_looks == 0)
                    Plugin.Note($"look through the scene: {(KeepLooking ? "goes on every 3 s ([General] KeepLooking)" : "over for this battle")}; so far {ScanFound} models and {ScanBlank} donors to hide that nobody had announced");
            }

            long t1 = Stopwatch.GetTimestamp();
            Drop.Clear();
            long pose0 = Prof[6] + Prof[7];
            int parked = 0;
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

                    if (inst.Parked)
                    {
                        parked++;
                        continue;
                    }

                    if ((BuildPerf.Still || SwarmPerf.Still) && _now - inst.Born > 1f && (IsBuilding(inst.Id) ? BuildPerf.Still : SwarmPerf.Still)) continue;
                    Update(inst, dt);
                    if (inst.Shown && inst.Spec.Muzzle.Length > 0) Muzzle.Follow(inst);
                }
                catch (Exception e)
                {
                    Plugin.Note("overlay error on " + inst.Id + ": " + e.Message);
                    Drop.Add(kv.Key);
                }
            }

            ParkedCount = parked;
            foreach (var k in Drop) Release(k, true);
            TickBlanks();
            long t2 = Stopwatch.GetTimestamp();
            TickGhosts(dt);
            Levels.Tick(_main, Instances.Values, Ghosts);
            SwarmPerf.Tick(Instances.Values, Ghosts);
            long t3 = Stopwatch.GetTimestamp();
            HideCorpses();
            Cards.PanelTick();
            long t4 = Stopwatch.GetTimestamp();
            Photo();
            SyncMoves.Clock(Time.unscaledDeltaTime);
            SyncFilm.Tick(dt);
            _poseMs = _poseMs * 0.95f + (float)((Prof[6] + Prof[7] - pose0) * 1000.0 / Stopwatch.Frequency) * 0.05f;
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

        /// <summary>Scan's own cost, for the order "perf": how often, how many objects, what finding them and looking at them took.</summary>
        internal static long ScanFind, ScanLook;
        internal static int Scans, ScanObjects, Looks;

        /// <summary>[General] KeepLooking: the look through the whole scene every 3 s for the whole battle, as up to 0.9.0. Finding the objects takes the engine 45 to 105 ms in
        /// one frame, which is seen as a short stutter. The hooks announce every unit, building and wreck by themselves, so it only runs right after a battle has been loaded.</summary>
        internal static bool KeepLooking;
        /// <summary>[Test] Announce: false = as up to 0.9.0, a vehicle that dies out of view or a hidden donor that is let go is left to that look, the vehicle has no
        /// body and its remains are the donor's, and a soldier's object that comes back when he has just died shows the donor.</summary>
        internal static bool Announce = true;
        const int LooksAtStart = 3;
        /// <summary>Looks left in this battle, counted from the end of its loading.</summary>
        static int _looks = LooksAtStart;
        static int _handFaults, _lookNotes;

        static bool StillLoading()
        {
            try
            {
                return KingArt.GameCore.ServiceLocator.GetService<KingArt.Application.ILoadingManager>().IsLoading;
            }
            catch
            {
                return false;
            }
        }

        /// <summary>Census: what became of an object the last time a hook or the overlay had to do with it, to say why the look had to find it.</summary>
        static readonly Dictionary<IntPtr, (int entity, float at, string what)> Fate = new Dictionary<IntPtr, (int, float, string)>();

        static void Tell(IntPtr ptr, int entity, string what)
        {
            if (!Plugin.CensusOn) return;
            if (Fate.Count > 20000) Fate.Clear();
            Fate[ptr] = (entity, _now, what);
        }

        static void Scan()
        {
            try
            {
                // heroes and vehicles have no VisualPuppetController: look for entity infos
                long t0 = Stopwatch.GetTimestamp();
                var all = UnityEngine.Object.FindObjectsByType<EntityInfoComponent>(FindObjectsInactive.Exclude, FindObjectsSortMode.None);
                long t1 = Stopwatch.GetTimestamp();
                foreach (var info in all)
                {
                    var go = info.gameObject;
                    if (Instances.ContainsKey(go.Pointer) || Blanks.ContainsKey(go.Pointer)) continue;
                    int before = Instances.Count, hidden = Blanks.Count;
                    bool named = Fate.TryGetValue(go.Pointer, out var f);
                    var id = Ident(go, info);
                    if (id == null || info.EntityId < 0) continue;
                    // buildings: only Tyranid ones (Ork buildings of Tyranid slots no longer exist)
                    if (id.StartsWith("bdg_", StringComparison.Ordinal) && !Packs.IsTwinPrefix(id, "bdg")) continue;
                    Try(go, info, null);
                    bool model = Instances.Count > before;
                    if (model) ScanFound++;
                    else if (Blanks.Count > hidden) ScanBlank++;
                    else continue;
                    if (Plugin.CensusOn && _lookNotes++ < 300)
                        Plugin.Note($"look: {(model ? "a model for" : "a donor to hide,")} {id} '{go.name}' e{info.EntityId} slot {SlotOf(info.EntityId)}{(Wrecks.TryGetValue(info.EntityId, out var dead) ? $", dead for {_now - dead:0.0} s" : "")}: " +
                                    (named ? $"{f.what}, as e{f.entity} {_now - f.at:0.0} s ago" : "no hook ever named it"));
                }

                Scans++;
                Looks++;
                ScanObjects = all.Length;
                ScanFind += t1 - t0;
                ScanLook += Stopwatch.GetTimestamp() - t1;
            }
            catch (Exception e)
            {
                Plugin.Note("scan failed: " + e.Message);
            }
        }

        static bool Valid(Instance inst)
        {
            if (inst.Donor == null || inst.Holder == null) return false;
            if (inst.Info == null || inst.Info.EntityId != inst.Entity) return false;
            if (!inst.Donor.activeInHierarchy)
            {
                if (inst.Falls || !IsParked(inst)) return false; // (the corpse object is done: our body lies there from now on)
                if (!inst.Parked)
                {
                    inst.Parked = true;
                    inst.Shown = false; // (nobody sees it: no body stays behind when its entity goes meanwhile)
                }

                return true;
            }

            if (inst.Parked)
            {
                inst.Parked = false;
                inst.Shown = inst.Holder.activeSelf;
                inst.NextVis = 0f;
                inst.NextScan = 0f;
                inst.LastPos = inst.Root.position;
            }

            return true;
        }

        /// <summary>[Test] KeepLost: false = as up to 0.6.0, a building that is lost or destroyed while it is out of view gets the donor's look back, and a
        /// building's crew is hidden up to half a second late.</summary>
        internal static bool KeepLost = true;

        /// <summary>A building of a pack by its id alone, whoever owns it: a twin of the donor's, or an altar.</summary>
        internal static bool IsPackBuilding(string id) => IsBuilding(id) && (Packs.ToDonor.ContainsKey(id) || Stages.IsAltar(id));

        static bool IsBuilding(string id) => id != null && id.StartsWith("bdg_", StringComparison.Ordinal);

        /// <summary>The pack a donor object belongs to. A building's id names it even when nobody owns the building any more: then
        /// slot becomes the one it had, for its colours.</summary>
        static Pack PackOf(string id, int entity, ref int slot)
        {
            var pack = Packs.ForSlot(slot);
            if (!KeepLost || !IsPackBuilding(id)) return pack;
            if (pack != null)
            {
                Owners[entity] = slot;
                return pack;
            }

            pack = Packs.OfKey(id);
            if (pack == null) return null;
            if (Owners.TryGetValue(entity, out int was)) slot = was;
            else foreach (int s in pack.Slots) { slot = s; break; }
            return pack;
        }

        /// <summary>Test: false = as before 0.4.5, a donor that is switched off loses its overlay at once.</summary>
        internal static bool KeepParked = true;

        /// <summary>
        /// Has the game only switched this donor off where it stands? It does so with buildings (StructureVisualInstance.Hide)
        /// and vehicles that leave the camera's view or lie in fog, and switches the same object on again later without
        /// handing it out anew: none of the hooks hears of that. Taking the overlay away meanwhile gave the donor its own look
        /// back, and the player saw it on every return until the next scene scan, up to 3 s. So the overlay stays on it, with
        /// the donor's meshes hidden. An object that goes back to the pool (ModelInstance.Disable) gets another parent, and
        /// the entity of a dead one is gone: those are let go as ever.
        /// Not so buildings: one that is lost or destroyed out of view (a generator whose power node changes hands) belongs to
        /// nobody any more, and when the player looks there the game shows the same object once more, for up to a second.
        /// </summary>
        static bool IsParked(Instance inst) =>
            KeepParked && inst.Root != null && !inst.Donor.activeSelf && ParentOf(inst.Root) == inst.ParentId && ((KeepLost && IsBuilding(inst.Id)) || EntityAlive(inst));

        static int ParentOf(Transform t)
        {
            var p = t.parent;
            return p == null ? 0 : p.GetInstanceID();
        }

        // ---------- objects handed to a pack's entity while switched off ----------

        static readonly Dictionary<IntPtr, (GameObject go, EntityInfoComponent info, int entity)> Waiting = new Dictionary<IntPtr, (GameObject, EntityInfoComponent, int)>();
        static float _nextWaitCheck;

        /// <summary>A building finished or upgraded out of view gets its new object switched off: its overlay is made in the
        /// frame it is switched on.</summary>
        static void Wait(GameObject go, EntityInfoComponent info)
        {
            int slot = SlotOf(info.EntityId);
            if (!KeepParked || info.EntityId < 0 || PackOf(Ident(go, info), info.EntityId, ref slot) == null) return;
            Waiting[go.Pointer] = (go, info, info.EntityId);
        }

        /// <summary>A donor that has just been let go while it is switched off but still serves the same entity: when the game switches it on again no hook hears of it.</summary>
        static void Again(Instance i)
        {
            try
            {
                if (i.Donor != null && i.Info != null && i.Info.EntityId == i.Entity && !i.Donor.activeInHierarchy) Wait(i.Donor, i.Info);
            }
            catch
            {
            }
        }

        static void TickWaiting()
        {
            if (Waiting.Count == 0) return;
            bool check = _now >= _nextWaitCheck;
            if (check) _nextWaitCheck = _now + 2f;
            Drop.Clear();
            foreach (var kv in Waiting)
            {
                var (go, info, entity) = kv.Value;
                try
                {
                    if (go == null || info == null || info.EntityId != entity || Instances.ContainsKey(kv.Key) || Blanks.ContainsKey(kv.Key) ||
                        (check && Packs.ForSlot(SlotOf(entity)) == null && !(KeepLost && IsBuilding(Ident(go, info)))))
                    {
                        Drop.Add(kv.Key);
                        continue;
                    }

                    if (!go.activeInHierarchy) continue;
                    Drop.Add(kv.Key);
                    Try(go, info, null);
                }
                catch (Exception e)
                {
                    Drop.Add(kv.Key);
                    Plugin.Note("overlay of a waiting object failed: " + e.Message);
                }
            }

            foreach (var k in Drop) Waiting.Remove(k);
        }

        /// <summary>[Test] StillRoot: false = as up to 0.7.0, a model is drawn relative to its first joint, whatever that one does.</summary>
        internal static bool StillRoot = true;

        /// <summary>[Test] FixedBox: packs whose units have a box of a fixed size (Lod.Room) instead of one measured from all their points in every frame, so that the engine neither measures nor
        /// skins those nobody sees. None by itself: it saved nothing in six comparisons on two machines (docs/swarm-performance.md). The boxes are checked for the Tyranids only.</summary>
        internal static readonly HashSet<string> FixedBoxes = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>(Not in a gallery: its camera takes the distance from the measured box.)</summary>
        internal static bool FixedBox(Instance inst) =>
            FixedBoxes.Count > 0 && StillRoot && !Gallery && !IsBuilding(inst.Id) && Packs.ForSlot(inst.Slot) is { } p && FixedBoxes.Contains(p.Id);

        /// <summary>Which box holds what the model does now? A dying one slides up to two lengths out of its place (Genestealer, Broodlord). A paired move or a jump can carry it
        /// anywhere, so there it is measured, and until the blend out of it is over.</summary>
        internal static int BoxFor(Instance i, int had)
        {
            if (i.Sync != null || i.Death != null || i.State == Anim.Sync || i.State == Anim.Jump || (had == 0 && i.BlendT < Blend)) return 0;
            return i.State == Anim.Die ? 2 : 1;
        }

        internal static void Fence(Instance i)
        {
            int want = i.Boxed ? BoxFor(i, i.Box) : 0;
            if (want == i.Box || i.Smr == null) return;
            i.Box = want;
            if (want > 0) i.Smr.localBounds = Lod.Room(i.M, want);
            i.Smr.updateWhenOffscreen = want == 0;
        }

        /// <summary>The pack model's joints and mesh under a donor object; mats is asked after the model has its shader.</summary>
        static void Skin(Instance inst, GameObject go, Func<Material[]> mats)
        {
            var spec = inst.Spec;
            var m = inst.M;
            var root = inst.Root;
            var holder = new GameObject("fac_overlay_" + spec.Name);
            holder.transform.SetParent(root, false);
            float s = m.Height > 0.01f ? inst.Height / m.Height : 1f;
            holder.transform.localPosition = new Vector3(0f, spec.Lift, 0f);
            holder.transform.localRotation = Quaternion.Euler(0f, Stages.Yaw(inst), 0f);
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
            m.UseUnitShader(go);
            smr.sharedMaterials = mats() ?? m.Materials;
            smr.bones = inst.Joints;
            // The graphics card gets the skin relative to its root joint, and a camera that draws by itself (films, pictures) can have that joint's place from
            // another frame than the skin's. A joint that turns (a fan on a roof) then turned the whole building. So the root is one that never moves.
            smr.rootBone = StillRoot ? skinGo.transform : inst.Joints[0];
            smr.updateWhenOffscreen = true;
            smr.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.On;
            smr.receiveShadows = true;
            inst.Smr = smr;
            inst.SmrPtr = smr.Pointer;
            inst.Boxed = FixedBox(inst);
            Fence(inst);
            var rs = root.GetComponentsInChildren<Renderer>(true);
            foreach (var r in rs)
            {
                if (r.Pointer == smr.Pointer) continue;
                skinGo.layer = r.gameObject.layer;
                holder.layer = r.gameObject.layer;
                smr.renderingLayerMask = inst.Entity < 0 || IsBuilding(inst.Id) ? r.renderingLayerMask : Felled.Layers(go, rs.Where(x => x.Pointer != smr.Pointer).ToArray(), r.renderingLayerMask);
                break;
            }

            inst.Pose = new float[nj * 10];
            inst.From = new float[nj * 10];
            inst.ScaleSet = new bool[nj];
            Array.Copy(m.Rest, inst.Pose, inst.Pose.Length);
            if (spec.Stages is { } st && (st.Works || st.Door != null || st.Build != null) && spec.Aim.Length == 0) inst.Set = (float[])m.Rest.Clone();
            BuildPerf.Dress(inst);
        }

        /// <summary>Test (BuildPerf, SwarmPerf): every building's, or every unit's, model is made anew, in the way it is to be drawn now.</summary>
        static void Redo()
        {
            bool buildings = BuildPerf.Changed, units = SwarmPerf.Changed;
            BuildPerf.Changed = SwarmPerf.Changed = false;
            if (buildings) BuildPerf.GiveBack();
            foreach (var kv in new List<KeyValuePair<IntPtr, Instance>>(Instances))
                if (IsBuilding(kv.Value.Id) ? buildings : units) Release(kv.Key, false);
            Rejected.Clear();
            _looks = Math.Max(_looks, 1); // it finds them again
            _nextScan = 0f;
        }

        /// <summary>A pack model over a donor object that belongs to no entity (the Army Painter's preview): idle only.</summary>
        internal static Instance Stand(GameObject go, ModelSpec spec)
        {
            var inst = new Instance
            {
                Donor = go, Ptr = go.Pointer, Entity = -1, Slot = -1, Id = "painter", Spec = spec, M = spec.Model, Root = go.transform, Seed = 1,
                Height = spec.Height > 0f ? spec.Height : spec.Model.Height,
            };
            Skin(inst, go, () => null);
            inst.State = Anim.Idle;
            inst.Clip = Pick(inst, Anim.Idle);
            HideDonor(inst);
            return inst;
        }

        internal static void StandTick(Instance inst, float dt, bool rehide)
        {
            if (rehide) HideDonor(inst);
            if (inst.Clip == null) return;
            inst.T += dt;
            if (inst.Clip.Length > 0f && inst.T > inst.Clip.Length)
            {
                Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                inst.BlendT = 0f;
                inst.Clip = Pick(inst, Anim.Idle) ?? inst.Clip;
                inst.T = 0f;
            }

            Sample(inst, inst.Clip, inst.T);
            Apply(inst, dt);
        }

        internal static void StandEnd(Instance inst)
        {
            RestoreDonor(inst);
            if (inst.Holder != null) UnityEngine.Object.Destroy(inst.Holder);
        }

        static Instance Create(GameObject go, EntityInfoComponent info, VisualPuppetController vpc, ModelSpec spec, string id, int slot, int entity,
            Assets.Code.Gameplay.Structures.StructureVisualWreck collapse = null)
        {
            var m = BuildPerf.ModelFor(spec.Model, id);
            var root = go.transform;
            var inst = new Instance
            {
                Donor = go, Ptr = go.Pointer, Info = info, Vpc = vpc, Entity = entity, Slot = slot, Id = id, Spec = spec, M = m, Root = root,
                Seed = _seed = _seed * 1103515245 + 12345, LastPos = root.position, Born = _now, ParentId = ParentOf(root),
                Collapse = collapse, CollapseLeft = collapse == null ? 0f : collapse._remainingLifetime,
            };
            inst.Height = HeightFor(go, spec, id, slot, out inst.HeightProvisional);
            // donor status effects that sample the hidden donor's mesh (Waaagh! fire and the like): off
            if (DonorEffects.On)
            {
                try
                {
                    var mi = go.GetComponent<KingArt.Dow.Pool.ModelInstance>();
                    if (mi != null && mi.Vfx != null) DonorEffects.FilterOf(mi.Vfx, Packs.ForSlot(slot));
                }
                catch (Exception e)
                {
                    Plugin.Note("overlay: donor effect filter: " + e.Message);
                }
            }

            try
            {
                // (a ModelInstance is no component of the object, GetComponent never finds one)
                var of = Packs.ForSlot(slot);
                if (DoW4Factions.Smoke.Has(of) && KingArt.VisualEffects.VisualEffectSystem.ModelInstances.TryGetValue(entity, out var mi) && mi != null &&
                    DoW4Factions.Smoke.Laid(mi.Vfx, of, out inst.SmokeWas)) inst.Smoke = mi.Vfx;
            }
            catch (Exception e)
            {
                Plugin.Note("overlay: smoke: " + e.Message);
            }

            Skin(inst, go, () => Paint.For(spec, Packs.ForSlot(slot), slot));
            Levels.Ready(inst);
            var gn = go.name;
            // (an upgraded tier's "_buildup" object is the building itself: nothing to grow)
            if (id.StartsWith("bdg_", StringComparison.Ordinal) && (gn.Contains("_preview") || (gn.Contains("_buildup") && !OnePhaseObject(id))))
            {
                inst.BuildStart = _now;
                inst.BuildFloor = gn.Contains("_preview") ? 0.05f : 0.1f;
                Grow(inst);
            }

            Entities.Add(entity);
            if (IsDowned(entity)) GoDown(inst);
            inst.Aim = Aim.For(spec, m);
            inst.Jump = Jump.For(inst);
            if (vpc == null)
            {
                inst.Watched = true;
                Combat.Watch(entity);
            }

            HideDonor(inst);
            if (Pods.On) Pods.Made(inst);
            if (Plugin.CensusOn && Instances.Count < 3) Plugin.Note($"overlay {spec.Name} on {id} entity {entity} slot {slot}");
            return inst;
        }

        const float DefaultHeight = 1.5f;
        static readonly Dictionary<string, float> DonorHeights = new Dictionary<string, float>(StringComparer.Ordinal);
        static readonly HashSet<string> HeightLogged = new HashSet<string>();

        /// <summary>The height a model is drawn at over this donor: its mapping.json "height" when given, else the
        /// donor object's own height (its mesh renderers' combined bounds, measured once per donor identifier on the
        /// finished building or the unit) times the model's "fit".
        /// A building's placement preview and construction site are other objects than the finished building
        /// (bdg_..._preview, bdg_..._buildup against bdg_..._idle), with scaffolding and cranes in their bounds, and
        /// an upgraded tier has no finished object of its own at all: bdg_spm_production1_s2 is drawn by its
        /// "_buildup" object for as long as it stands (its data lists that one phase object; measured 16.43 m
        /// against 11.06 m for tier 1's finished one). Such an object is never measured for good: the height comes
        /// from the finished object of the building when one has been seen, else from the finished object of the
        /// tier below it, else from the object itself; `provisional` then says to ask again (Remeasure). The object of a
        /// destroyed building's collapse is of that kind too.</summary>
        static float HeightFor(GameObject go, ModelSpec spec, string id, int slot, out bool provisional)
        {
            provisional = false;
            if (spec.Height > 0f) return spec.Height;
            bool measured = true;
            string from = "";
            if (!DonorHeights.TryGetValue(id, out var donor))
            {
                var gn = go.name;
                bool site = id.StartsWith("bdg_", StringComparison.Ordinal) && (gn.Contains("_buildup") || gn.Contains("_preview") || gn.Contains("destruction"));
                if (!site)
                {
                    donor = MeasureHeight(go);
                    measured = donor > 0.05f;
                    if (measured) DonorHeights[id] = donor;
                }
                else
                {
                    provisional = true;
                    if (LowerTierHeight(id, out donor, out var tier)) from = $" (the finished {tier}: this object is a construction site, preview or upgrade stage)";
                    else
                    {
                        donor = MeasureHeight(go);
                        measured = donor > 0.05f;
                        from = " (construction site, preview or upgrade stage measured itself, until a finished object of the building is seen)";
                    }
                }
            }

            // nothing to measure: the old default, as it is
            float h = measured ? donor * (spec.Fit > 0f ? spec.Fit : 1f) : DefaultHeight;
            var pack = Packs.ForSlot(slot)?.Id ?? "-";
            if (HeightLogged.Add(pack + "/" + spec.Name + "|" + id + "|" + from + (measured ? "" : "|none")))
                Plugin.Note(measured
                    ? $"height {pack}/{spec.Name} on {id}: donor {donor:0.00} x fit {spec.Fit:0.00} = {h:0.00}{from} (model's own height {spec.Model?.Height ?? 0f:0.00}, '{go.name}')"
                    : $"height {pack}/{spec.Name} on {id}: donor has no mesh bounds to measure, default {h:0.00} ('{go.name}')");
            return h;
        }

        /// <summary>The finished height of the nearest lower tier of a building (bdg_x_production1_s2 -> ..._s1),
        /// when one has been measured.</summary>
        static bool LowerTierHeight(string id, out float height, out string tier)
        {
            height = 0f;
            tier = null;
            int cut = id.LastIndexOf("_s", StringComparison.Ordinal);
            if (cut < 0 || cut + 2 >= id.Length || !int.TryParse(id.Substring(cut + 2), out int n)) return false;
            for (int t = n - 1; t >= 1; t--)
            {
                tier = id.Substring(0, cut + 2) + t;
                if (DonorHeights.TryGetValue(tier, out height)) return true;
            }

            return false;
        }

        /// <summary>A building whose height did not come from its own finished object: asked again (twice a second)
        /// and drawn at the new size when a better measure is there, i.e. when the finished object of the building or
        /// of its lower tier has been seen in the meantime (on another puppet: a new phase object is a new puppet
        /// and gets its own overlay, measured when it is made).</summary>
        static void Remeasure(Instance inst)
        {
            if (!DonorHeights.ContainsKey(inst.Id) && !LowerTierHeight(inst.Id, out _, out _)) return;
            float h = HeightFor(inst.Donor, inst.Spec, inst.Id, inst.Slot, out bool still);
            inst.HeightProvisional = still;
            if (Math.Abs(h - inst.Height) < 0.01f) return;
            Plugin.Note($"height {Packs.ForSlot(inst.Slot)?.Id ?? "-"}/{inst.Spec.Name} on {inst.Id}: re-measured, {inst.Height:0.00} -> {h:0.00} ('{inst.Donor.name}')");
            inst.Height = h;
            float s = inst.M.Height > 0.01f ? h / inst.M.Height : 1f;
            inst.Holder.transform.localScale = new Vector3(s, s, s);
            if (inst.BuildStart >= 0f) Grow(inst);
        }

        static readonly Dictionary<string, bool> SinglePhase = new Dictionary<string, bool>(StringComparer.Ordinal);

        /// <summary>Is a building drawn by one object for all its phases? An upgraded tier is (its data lists only
        /// its "_buildup" object): that object is the standing building, not a construction site to grow out of the
        /// ground. False when the data cannot be read.</summary>
        static bool OnePhaseObject(string id)
        {
            if (SinglePhase.TryGetValue(id, out var one)) return one;
            one = false;
            try
            {
                if (KingArt.Data.StructureData.TryGetData(id, out var sd) && sd != null)
                {
                    var list = sd.StructurePhases?._list;
                    one = list != null && list.Count == 1;
                }
            }
            catch
            {
                one = false;
            }

            SinglePhase[id] = one;
            return one;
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
            if (Stages.Builds(inst))
            {
                inst.Holder.transform.localPosition = new Vector3(0f, inst.Spec.Lift, 0f); // it is built piece by piece (Stages.Pose)
                return;
            }

            float f = inst.BuildFloor == 0.05f ? 0.05f : Mathf.Clamp(inst.BuildFloor + (_now - inst.BuildStart) / GrowSeconds, inst.BuildFloor, 1f);
            if (f >= 1f) inst.BuildStart = -1f;
            inst.Holder.transform.localPosition = new Vector3(0f, inst.Spec.Lift - inst.Height * (1f - f), 0f);
        }

        /// <summary>A destroyed building goes down over the time the game gives the donor's collapse, slowly at first, in its dust.</summary>
        static void Sink(Instance inst)
        {
            inst.CollapseLeft = Math.Max(inst.CollapseLeft, inst.Collapse._remainingLifetime);
            float p = inst.CollapseLeft > 0.1f ? Mathf.Clamp01(1f - inst.Collapse._remainingLifetime / inst.CollapseLeft) : 0f;
            if (Stages.Falls(inst)) p = Stages.Sunk(inst, inst.Collapse._remainingLifetime);
            inst.Holder.transform.localPosition = new Vector3(0f, inst.Spec.Lift - (inst.Height + inst.Spec.Lift) * p * p, 0f);
        }

        static readonly Dictionary<IntPtr, bool> EffectKeep = new Dictionary<IntPtr, bool>();

        /// <summary>Particle/VFX renderers on the donor that may stay visible, tinted by Tint. Off (KeepDonorEffects): the
        /// Ork status effects (Waaagh! green fire of the stratagem buff) are VFX graphs with baked colours that cannot be
        /// tinted, and muzzle flashes sit at the Ork gun bones, so every donor effect stays hidden.</summary>
        internal static bool KeepDonorEffects;

        static bool KeepEffect(Renderer r, Transform root)
        {
            if (Smoke.Is(r.transform, root)) return true;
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
                if (r.forceRenderingOff || r.name.StartsWith("fac_skin", StringComparison.Ordinal)) continue;
                if (KeepEffect(r, inst.Root))
                {
                    continue;
                }

                // (a collapse, a falling pod: its dust and fire are not the donor's look)
                if ((inst.Collapse != null || Pods.KeepsSmoke(inst)) && r.TryCast<SkinnedMeshRenderer>() == null && r.TryCast<MeshRenderer>() == null) continue;

                r.forceRenderingOff = true;
                inst.Hidden.Add(r);
            }

            BuildPerf.Donor(inst);
            if ((inst.Spec.Stages is { Any: true } && IsBuilding(inst.Id)) || !inst.Spec.Lamps) Stages.HideLights(inst);
            if (inst.Collapse != null || Pods.KeepsSmoke(inst)) return;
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

        /// <summary>
        /// A building goes from one object to the next (site, finished, collapse) within a frame, and the game puts the same crew
        /// (the Gretchins of a listening post, a banner, a barracks) on the new one. They were hidden for the old object, so
        /// letting go of that one has just switched them on again under the new one, where they stood until its next look.
        /// </summary>
        static void HideAgain(Instance old)
        {
            foreach (var i in Instances.Values)
                if (i.Entity == old.Entity && i.Root != null)
                {
                    int had = i.Hidden.Count;
                    HideDonor(i);
                    CrewsHidden += i.Hidden.Count - had;
                }
        }

        internal static int CrewsHidden;

        internal static Dictionary<IntPtr, Instance>.ValueCollection Drawn => Instances.Values;

        static void RestoreDonor(Instance inst)
        {
            Extras.Leave(inst);
            if (inst.Smoke != null)
            {
                try { DoW4Factions.Smoke.Take(inst.Smoke, inst.SmokeWas); } catch { }
                inst.Smoke = null;
            }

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
            Stages.ShowLights(inst);
        }

        /// <summary>Stops drawing over a donor. If its entity died, the model stays behind as a dying ghost.</summary>
        static void Release(IntPtr ptr, bool mayDie, bool wreck = false)
        {
            if (!Instances.TryGetValue(ptr, out var inst)) return;
            Instances.Remove(ptr);
            if (inst.Watched) Combat.Forget(inst.Entity);
            Tell(ptr, inst.Entity, inst.Parked ? "had a model, let go out of view" : "had a model, let go");
            Muzzle.Release(inst);
            RestoreDonor(inst);
            if (KeepLost && IsBuilding(inst.Id)) HideAgain(inst);
            if (mayDie && Wargear.TookOut(inst.Entity))
            {
                mayDie = false; // an upgrade put another model, vehicle or unit in its place
                if (Plugin.CensusOn && _swapNotes++ < 200) Plugin.Note($"replaced: {inst.Spec.Name} e{inst.Entity} ({inst.Id}) slot {inst.Slot}, no body");
            }

            if (Falling.TryGetValue(inst.Entity, out var falling))
            {
                if (ReferenceEquals(falling, inst)) Falling.Remove(inst.Entity);
                else mayDie = false; // it falls on another object already
            }

            // the simulation keeps a killed soldier for a moment longer than the game draws him
            bool alive = !wreck && !inst.Falls && EntityAlive(inst);
            bool early = inst.Falls && mayDie && EntityAlive(inst);
            if (early) Felled.Early++;
            if (!alive) Muzzle.Forget(inst.Entity);
            var death = mayDie ? SyncMoves.TakeDeath(inst, alive) : null;
            if (!mayDie) SyncMoves.Forget(inst);
            bool died = mayDie && !inst.Downed && inst.Holder != null && inst.Shown && (death != null || !alive);
            if (died && (inst.Spec.Die.Length > 0 || death != null || wreck) && Ghosts.Count < 300)
            {
                try
                {
                    var body = inst.Holder.transform;
                    body.SetParent(null, true);
                    // (a wreck: its object may be back in the pool already, somewhere else on the map)
                    if (inst.BodyScale.x > 0.01f && (body.lossyScale.x < 0.01f || ((wreck || inst.Falls) && (body.position - inst.BodyPos).sqrMagnitude > 4f)))
                    {
                        body.position = inst.BodyPos;
                        body.rotation = inst.BodyRot;
                        body.localScale = inst.BodyScale;
                    }
                    else if (inst.Jump != null) body.position += Vector3.down * inst.Jump.Lift;

                    // hidden with the donor's own parts while it still hung under them
                    foreach (var r in inst.Holder.GetComponentsInChildren<Renderer>(true)) r.forceRenderingOff = false;
                    inst.Ghost = true;
                    inst.GhostT = 0f;
                    inst.Wreck = wreck;
                    inst.State = Anim.Die;
                    if (death != null)
                    {
                        // it dies in a paired move: that move goes on, on the game's corpse object
                        inst.Death = death;
                        inst.Sync = death.Baked;
                        inst.T = death.DeathT;
                        inst.BlendT = Blend;
                        if (death.DeathBlend)
                        {
                            Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                            inst.BlendT = 0f;
                        }

                        SyncMoves.StartDeath(inst, death);
                    }
                    else if (!inst.Falls || inst.Clip == null) // (one that falls goes on with its clip)
                    {
                        Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
                        inst.BlendT = 0f;
                        inst.Clip = inst.Spec.Die.Length > 0 ? Pick(inst, Anim.Die) : null;
                        inst.T = 0f;
                        if (inst.Clip == null)
                        {
                            inst.Drop = Math.Max(0f, inst.Spec.Lift + inst.M.BMin.y * inst.Height / Math.Max(0.01f, inst.M.Height));
                            inst.DropFrom = body.position;
                            inst.DropRot = body.rotation;
                        }
                    }

                    if (!inst.Holder.activeSelf) inst.Holder.SetActive(true);
                    Ghosts.Add(inst);
                    if (inst.Falls) Felled.Bodies++;
                    if (Plugin.CensusOn && _bodyNotes++ < 400) Plugin.Note($"body {inst.Spec.Name} e{inst.Entity}: {Where(inst)}{(early ? " (its entity is still there)" : "")}");
                    RecentDeaths.Add(inst.Holder.transform.position);
                    DeadEntities[inst.Entity] = _now + 3f;
                    _corpseScanUntil = _now + (death != null ? 6f : 3f);
                    return;
                }
                catch
                {
                }
            }

            if (inst.Falls && mayDie)
            {
                if (inst.Downed) Felled.Downed++;
                else if (inst.Shown) Felled.Bodiless++;
                else Felled.Unseen++; // killed in the fog or out of view
            }

            if (inst.Falls && mayDie && inst.Shown && !inst.Downed && Plugin.CensusOn && _bodilessNotes++ < 40) Plugin.Note($"fell without a body: {inst.Spec.Name} e{inst.Entity}, shown {inst.Shown}, downed {inst.Downed}");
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
            Wargear.Forget();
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
            foreach (var b in Blanks.Values) RestoreDonor(b);
            Blanks.Clear();
            Combat.Clear();
            Muzzle.Clear();
            Shots.Clear();
            Blasts.Clear();
            Extras.Clear();
            SyncMoves.Clear();
            Entities.Clear();
            Owners.Clear();
            Wrecks.Clear();
            Unlaid.Clear();
            Laid.Clear();
            WreckLog.Clear();
            _fallen = Array.Empty<Fallen>();
            foreach (var r in Remains.Values)
            {
                try
                {
                    if (r.Go != null) ShowRemains(r.Go, true); // the pool outlives the battle
                }
                catch
                {
                }
            }

            Remains.Clear();
            while (Destroyed.TryDequeue(out _)) { }
            CodiMoves.Clear();
            Rejected.Clear();
            Squadmates.Clear();
            RecentDeaths.Clear();
            Waiting.Clear();
            ParkedCount = 0;
            Fate.Clear();
            _looks = LooksAtStart;
            DonorWatch.Clear();
            Falling.Clear();
            Felled.Clear();
        }

        static bool IsDowned(int entity)
        {
            try
            {
                return KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityType(entity) == KingArt.BattleLib.Entities.EntityType.DownedHero;
            }
            catch
            {
                return false;
            }
        }

        /// <summary>
        /// The commander falls: the live unit's object goes, and one of a new entity lies there until he is revived. That one
        /// goes on where the dying model was, which goes away; after a paired death only once that move has been shown.
        /// </summary>
        static void GoDown(Instance inst)
        {
            if (inst.Spec.Die.Length == 0) return;
            inst.Downed = true;
            Instance from = null;
            foreach (var f in Falling.Values)
                if (f.Slot == inst.Slot && ReferenceEquals(f.Spec, inst.Spec) && f.Holder != null && !f.Downed && !ReferenceEquals(f, inst))
                {
                    // he is falling on the corpse object just now: this one goes on, that one leaves no body
                    inst.DownT = f.T;
                    f.Downed = true;
                    f.Holder.SetActive(false);
                    f.Shown = false;
                    f.NextVis = float.MaxValue;
                    Plugin.Note($"downed hero {inst.Spec.Name} e{inst.Entity} slot {inst.Slot}: goes on from e{f.Entity}, which falls, at {f.T:0.00} s");
                    return;
                }

            foreach (var g in Ghosts)
                if (g.Slot == inst.Slot && ReferenceEquals(g.Spec, inst.Spec) && g.GhostT < 2f && (from == null || g.GhostT < from.GhostT)) from = g;
            if (from != null && from.Death != null)
            {
                inst.DownAfter = from;
                inst.DownT = 999f;
            }
            else if (from != null)
            {
                inst.DownT = from.T;
                DropGhost(from);
            }

            Plugin.Note($"downed hero {inst.Spec.Name} e{inst.Entity} slot {inst.Slot}: {(from == null ? "falls from the start" : from.Death != null ? "after the paired death of e" + from.Entity : $"goes on from e{from.Entity} at {inst.DownT:0.00} s")}");
        }

        /// <summary>Killed soldiers whose overlay stands on the game's corpse object, by entity.</summary>
        static readonly Dictionary<int, Instance> Falling = new Dictionary<int, Instance>();

        /// <summary>
        /// The game draws a killed soldier for about a second as a corpse object of its own, thrown by the blow, and only then lets
        /// the entity go. Our model falls on that object at once, from the pose it had.
        /// </summary>
        static void Fall(Instance inst)
        {
            if (inst.Spec.Die.Length == 0) return;
            Falling.TryGetValue(inst.Entity, out var old);
            if (old == null)
                foreach (var i in Instances.Values)
                    if (i.Entity == inst.Entity && ReferenceEquals(i.Spec, inst.Spec)) old = i;
            inst.Falls = true;
            inst.State = Anim.Die;
            inst.Clip = old != null && old.Falls ? old.Clip : Pick(inst, Anim.Die);
            inst.T = old != null && old.Falls ? old.T : 0f;
            if (old != null && old.Pose.Length == inst.From.Length)
            {
                Array.Copy(old.Pose, inst.From, old.Pose.Length);
                inst.BlendT = 0f;
            }

            // Seen or not is settled now: of a dead soldier's entity the game says whatever it likes.
            inst.Shown = old != null ? old.Shown : !Hidden(inst);
            inst.NextVis = float.MaxValue;
            if (!inst.Shown) inst.Holder.SetActive(false);
            var h = inst.Holder.transform;
            inst.FallPos = h.localPosition;
            inst.FallRot = h.localRotation;
            h.SetParent(null, true);
            if (inst.Smr != null) inst.Smr.renderingLayerMask = Felled.Body(inst.Smr.renderingLayerMask);
            Falling[inst.Entity] = inst;
            Felled.Fell++;
            if (Plugin.CensusOn && _fallNotes++ < 120) Plugin.Note($"falls {inst.Spec.Name} e{inst.Entity} slot {inst.Slot}: {(inst.Clip == null ? "no clip" : inst.Clip.Name)} on {inst.Donor.name}, {(old == null ? "no model before it" : old.Falls ? "fell already" : "from its last pose")}, layers {inst.Smr.renderingLayerMask}{(old?.Smr == null ? "" : $" (alive {old.Smr.renderingLayerMask})")}, entity {(EntityAlive(inst) ? "still there" : "gone")}");
        }

        static int _bodyNotes, _swapNotes, _fallNotes, _bodilessNotes;

        /// <summary>Test: where a body lies and whether anything of it is drawn.</summary>
        static string Where(Instance g)
        {
            var t = g.Holder.transform;
            string r = "";
            foreach (var x in g.Holder.GetComponentsInChildren<Renderer>(true)) r += $" {x.name} on {x.enabled} off {x.forceRenderingOff} seen {x.isVisible} box {x.bounds.center.ToString("F1")} {x.bounds.size.ToString("F1")} layer {x.gameObject.layer};";
            return $"clip {(g.Clip == null ? "-" : g.Clip.Name)} t {g.T:0.0} at {t.position.ToString("F2")} scale {t.lossyScale.ToString("F2")} active {g.Holder.activeInHierarchy}{r}";
        }

        /// <summary>
        /// Films only: the engine keeps two skins of a model, of this frame and of the one before, and a camera that draws by itself can get the older one: for one picture
        /// the model stood again as it had before a sudden change. With one skin there is nothing to mix up (and no blur of moving limbs).
        /// </summary>
        internal static void OneSkin()
        {
            foreach (var i in Instances.Values) One(i);
            foreach (var g in Ghosts) One(g);

            static void One(Instance i)
            {
                if (i.OneSkin || i.Smr == null) return;
                i.OneSkin = true;
                i.Smr.skinnedMotionVectors = false;
            }
        }

        static void DropGhost(Instance g)
        {
            Ghosts.Remove(g);
            if (g.Death != null) SyncMoves.EndDeath(g.Death);
            if (g.Holder != null) UnityEngine.Object.Destroy(g.Holder);
        }

        static void TickGhosts(float dt)
        {
            for (int i = Ghosts.Count - 1; i >= 0; i--)
            {
                var g = Ghosts[i];
                g.GhostT += dt;
                try
                {
                    if (Wargear.TookOut(g.Entity) && !g.Wreck)
                    {
                        // the drawing was quicker than the simulation's word that it was replaced
                        Plugin.Note($"replaced: {g.Spec.Name} e{g.Entity} slot {g.Slot}, body taken away after {g.GhostT:0.00} s");
                        DropGhost(g);
                        continue;
                    }

                    if (g.Wreck && Wrecks.ContainsKey(g.Entity)) Stages.NoWreckFire(g);
                    // a vehicle lies there until the donor's wreck has blown up
                    // and as long as its remains, a real obstacle, are on the field: they are not drawn, our body stands for them
                    if (g.Wreck && g.GhostT > g.SinkAt - 2f && g.GhostT <= g.SinkAt && ((g.GhostT < 60f && Wrecks.ContainsKey(g.Entity)) || g.Fallen?.Lies() == true)) g.SinkAt = g.GhostT + 2f;
                    if (g.Holder == null || g.GhostT > g.SinkAt + 5f)
                    {
                        if (g.Death != null) SyncMoves.EndDeath(g.Death);
                        if (g.Holder != null) UnityEngine.Object.Destroy(g.Holder);
                        Ghosts.RemoveAt(i);
                        continue;
                    }

                    if (g.Death != null)
                    {
                        SyncMoves.FollowCorpse(g, g.Death);
                        var dc = SyncMoves.DeathClip(g, g.Death, dt);
                        dc.Need(g.T);
                        Sample(g, dc.Clip, g.T);
                        Apply(g, dt);
                        if (Plugin.CensusOn) NoteAround(g);
                    }
                    else if (g.Clip != null)
                    {
                        g.T += dt;
                        if (!g.Wreck || g.T < g.Clip.Length + 1f) // it may lie there for the rest of the battle: no work for that
                        {
                            Sample(g, g.Clip, Math.Min(g.T, g.Clip.Length));
                            // it stays, and stands for the donor's remains: neither in the air nor under the ground (flyers; they may dig in a little)
                            if (g.Wreck) g.M.RestOnFloor(g.Pose, g.Clip, Math.Min(g.T, g.Clip.Length), g.Spec.Lift * g.M.Height / Math.Max(0.01f, g.Height), 0.2f * g.M.Height);
                            Apply(g, dt);
                        }
                    }
                    else if (g.Drop >= 0f && g.GhostT <= g.SinkAt) Topple(g);

                    if (Plugin.CensusOn && g.GhostT > 1f && g.GhostT - dt <= 1f && _bodyNotes++ < 80) Plugin.Note($"body {g.Spec.Name} e{g.Entity} after 1 s: {Where(g)}");
                    if (g.GhostT > g.SinkAt)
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

        /// <summary>A vehicle without a death clip: down on the ground and over on its side a little, within a second.</summary>
        static void Topple(Instance g)
        {
            float t = Mathf.Clamp01(g.GhostT / 0.9f);
            t *= t; // it falls: slow at first
            g.Holder.transform.position = g.DropFrom + Vector3.down * (g.Drop * t);
            g.Holder.transform.rotation = g.DropRot * Quaternion.Euler(6f * t, 0f, 14f * t);
        }

        // ---------- vehicles: the entity outlives the death ----------

        /// <summary>[Test] VehicleDeaths: false = as before 0.5.1: a vehicle's model stood idle until the donor's wreck had blown up.</summary>
        internal static bool VehicleDeaths = true;
        /// <summary>Vehicles that are dead while their entity and object are still there -> since when (Overlay time).</summary>
        static readonly Dictionary<int, float> Wrecks = new Dictionary<int, float>();
        static readonly Dictionary<int, (string id, int slot, float at)> WreckLog = new Dictionary<int, (string, int, float)>();
        static readonly ConcurrentQueue<(int entity, bool skip, float offset, int type, float seconds)> Destroyed = new ConcurrentQueue<(int, bool, float, int, float)>();
        static float _nextWreckLook;
        internal static int WrecksLaid;
        internal static int WrecksOpen => WreckLog.Count;

        /// <summary>
        /// VehicleVisualPuppet.StartDestruction postfix. A dead vehicle keeps its entity: the game plays the wreck animation of its
        /// model, blows it up at the end and only then removes it, seconds later. This call is the moment it dies.
        /// </summary>
        public static unsafe void DestructionStarted(Assets.Code.Gameplay.Vehicles.VehicleVisualPuppet __instance, bool __0, float __1)
        {
            try
            {
                var p = (byte*)__instance.Pointer;
                Destroyed.Enqueue((*(int*)(p + 0xF0), __0, __1, *(int*)(p + 0x1CC), *(float*)(p + 0x1D4)));
            }
            catch
            {
            }
        }

        static void TickWrecks()
        {
            while (Destroyed.TryDequeue(out var d))
            {
                int slot = SlotOf(d.entity);
                string id = "?";
                try { id = KingArt.Entities.PuppetFactory.Instance.EntityService.GetEntityIdentifier(d.entity); } catch { }
                if (Plugin.CensusOn)
                {
                    Plugin.Note($"vehicle dies: {id} e{d.entity} slot {slot}, donor's wreck {(d.type == 1 ? "timed" : d.type == 2 ? "animated" : "none")} {d.seconds:0.00} s{(d.skip ? ", animation skipped" : "")}{(d.offset > 0f ? $", from {d.offset:0.00} s" : "")}{DeathTest.Clock}");
                    WreckLog[d.entity] = (id, slot, _now);
                }

                if (!VehicleDeaths || Packs.ForSlot(slot) == null) continue;
                Wrecks[d.entity] = _now;
                LayDown(d.entity, slot);
            }

            if (_now < _nextWreckLook || (Wrecks.Count == 0 && WreckLog.Count == 0)) return;
            _nextWreckLook = _now + 0.1f;
            foreach (var e in new List<int>(Wrecks.Keys))
                if (SlotOf(e) < 0)
                {
                    Wrecks.Remove(e);
                    Laid.Remove(e);
                    foreach (var f in _fallen)
                        if (f.Entity == e) f.Open = false;
                }

            foreach (var kv in new List<KeyValuePair<int, (string id, int slot, float at)>>(WreckLog))
            {
                if (SlotOf(kv.Key) >= 0) continue;
                WreckLog.Remove(kv.Key);
                Plugin.Note($"vehicle gone: {kv.Value.id} e{kv.Key} slot {kv.Value.slot}, {_now - kv.Value.at:0.0} s after its death{DeathTest.Clock}");
            }
        }

        /// <summary>Vehicles whose model has been laid down.</summary>
        static readonly HashSet<int> Laid = new HashSet<int>();

        static readonly List<Instance> Unlaid = new List<Instance>();

        /// <summary>A vehicle that died out of view had no model to fall: it is laid down as soon as the object the donor's wreck is shown with is seen. Without it nothing of ours
        /// lay there, and the donor's remains, which the game leaves when the wreck blows up, were drawn.</summary>
        static void LayLate(Instance blank)
        {
            int entity = blank.Entity;
            float late = _now - Wrecks[entity];
            var spec = Packs.ForSlot(blank.Slot)?.Map.For(blank.Id);
            if (spec == null || ReferenceEquals(spec, Mapping.None) || Wargear.TookOut(entity))
            {
                Laid.Add(entity); // nothing to lay
                return;
            }

            Blanks.Remove(blank.Ptr);
            RestoreDonor(blank);
            var inst = Create(blank.Donor, blank.Info, blank.Donor.GetComponent<VisualPuppetController>(), spec, blank.Id, blank.Slot, entity);
            inst.Key = PhotoKey(inst);
            Instances[inst.Ptr] = inst;
            LayDown(entity, blank.Slot); // (and hides the donor again)
            Laid.Add(entity);
            if (Plugin.CensusOn) Plugin.Note($"vehicle laid late: {spec.Name} e{entity} on '{blank.Donor.name}', {late:0.0} s after its death{(inst.Ghost ? "" : ", NO BODY")}");
            if (!inst.Ghost || late < 0.5f) return;
            inst.T = late; // it has been lying there
            inst.BlendT = Blend;
        }

        /// <summary>The model of a vehicle that has just died falls where it stands; the donor under it stays hidden while its wreck
        /// is shown (Try does the same for an object the game brings for that).</summary>
        static void LayDown(int entity, int slot)
        {
            var mine = new List<Instance>();
            foreach (var i in Instances.Values)
                if (i.Entity == entity && !i.Downed) mine.Add(i);
            mine.Sort((a, b) => a.Born.CompareTo(b.Born)); // the one shown longest is the one the player looks at
            bool laid = false;
            foreach (var i in mine)
            {
                int before = Ghosts.Count;
                Release(i.Ptr, !laid, true);
                if (Ghosts.Count > before)
                {
                    laid = true;
                    Laid.Add(entity);
                    WrecksLaid++;
                    var f = new Fallen { Entity = entity, Pos = i.Holder.transform.position, At = _now, Word = Packs.ForSlot(slot)?.DonorWord + "_" };
                    i.Fallen = f;
                    var l = new List<Fallen>(_fallen);
                    l.RemoveAll(x => _now - x.At > 60f);
                    l.Add(f);
                    _fallen = l.ToArray();
                    if (Plugin.CensusOn) Plugin.Note($"vehicle falls: {i.Spec.Name} e{entity} slot {slot}, clip {(i.Death != null ? "of its paired move" : i.Clip == null ? $"none, tips over ({i.Drop:0.0} m down)" : i.Clip.Name + $" {i.Clip.Length:0.0} s")}{DeathTest.Clock}");
                }

                if (i.Donor != null && i.Donor.activeInHierarchy && i.Info != null && i.Info.EntityId == entity)
                    MakeBlank(i.Donor, i.Info, i.Id, slot, entity, Packs.ForSlot(slot), true);
                else if (Announce) Again(i); // it died out of view
            }
        }

        // ---------- what the game leaves of the donor vehicle ----------

        /// <summary>Where a pack's vehicle fell. The donor's wreck throws parts about, and when it blows up the game puts the donor's
        /// remains there: a destructible of the simulation, an obstacle until something destroys it. None of that is drawn here.</summary>
        internal sealed class Fallen
        {
            public int Entity;
            public Vector3 Pos;
            public float At;
            public string Word;
            /// <summary>The destruction set of its donor, known with the first of its remains.</summary>
            public string Set;
            /// <summary>False once the donor's entity is gone: what comes after that is another wreck's.</summary>
            public volatile bool Open = true;
            public readonly List<GameObject> Left = new List<GameObject>();

            public bool Lies()
            {
                for (int k = Left.Count - 1; k >= 0; k--)
                    if (Left[k] == null || !Left[k].activeInHierarchy) Left.RemoveAt(k);
                return Left.Count > 0;
            }
        }

        /// <summary>Replaced as a whole: the hooks may run on another thread.</summary>
        static volatile Fallen[] _fallen = Array.Empty<Fallen>();
        /// <summary>Remains that are not drawn, by object. The game uses the objects again for other places.</summary>
        static readonly Dictionary<IntPtr, Hid> Remains = new Dictionary<IntPtr, Hid>();

        sealed class Hid
        {
            public GameObject Go;
            public Fallen F;
            public Vector3 Pos;
            public float At;
        }

        internal static int RemainsHidden, PartsHidden;
        /// <summary>Test: every remains object the game has made (DeathTest clears the field with them).</summary>
        internal static readonly List<GameObject> AllRemains = new List<GameObject>();

        static Fallen FallenAt(Vector3 at, string id)
        {
            Fallen best = null;
            float d = 64f; // 8 m: the set is spread about the place, and the wreck may have rolled on
            foreach (var f in _fallen)
            {
                if (!f.Open || (id != null && (f.Set != null ? id != f.Set : !id.StartsWith(f.Word, StringComparison.Ordinal)))) continue;
                float x = at.x - f.Pos.x, z = at.z - f.Pos.z, r = x * x + z * z;
                if (r < d) { d = r; best = f; }
            }

            if (best != null && id != null) best.Set = id;
            return best;
        }

        /// <summary>
        /// Remains with several levels of detail are no renderers but models of the game's entity renderer, made from the object by
        /// ArmyPainterDestructible.SetVisibility(true) (RemainsShown); what renderers there are beside it are switched off here.
        /// </summary>
        static void ShowRemains(GameObject go, bool on)
        {
            foreach (var r in go.GetComponentsInChildren<Renderer>(true))
                if (r.TryCast<MeshRenderer>() != null || r.TryCast<SkinnedMeshRenderer>() != null) r.forceRenderingOff = !on; // its fire may burn
        }

        static float _nextRemains;

        static void TickRemains()
        {
            if (Remains.Count == 0 || _now < _nextRemains) return;
            _nextRemains = _now + 0.25f;
            foreach (var kv in new List<KeyValuePair<IntPtr, Hid>>(Remains))
            {
                var h = kv.Value;
                if (h.Go == null) Remains.Remove(kv.Key);
                else if (h.Go.activeInHierarchy) ShowRemains(h.Go, false);
                else if (_now - h.At > 1f)
                {
                    // back in the pool: the next wreck it stands for may be a stock vehicle's
                    Remains.Remove(kv.Key);
                    ShowRemains(h.Go, true);
                }
            }
        }

        /// <summary>One of the donor's remains at the place where a pack's vehicle lies? Then it is not drawn.</summary>
        static bool HideRemains(GameObject go)
        {
            var at = go.transform.position;
            string id = go.GetComponent<EntityInfoComponent>()?.Identifier;
            if (string.IsNullOrEmpty(id)) id = null;
            if (Remains.TryGetValue(go.Pointer, out var h))
            {
                if ((at - h.Pos).sqrMagnitude < 9f)
                {
                    if (id != null && !h.F.Left.Exists(x => x != null && x.Pointer == go.Pointer)) h.F.Left.Add(go);
                    return true;
                }

                Remains.Remove(go.Pointer);
                h.F.Left.RemoveAll(x => x == null || x.Pointer == go.Pointer);
                ShowRemains(go, true);
            }

            // without a name of a destruction set only the scrap that belongs to one: weapons and limbs of soldiers come this way too
            if (_fallen.Length == 0 || (id == null && !go.name.StartsWith("misc_wrecks", StringComparison.Ordinal))) return false;
            var f = FallenAt(at, id);
            if (Plugin.CensusOn) Plugin.Note($"remains: {id ?? go.name} at {at.ToString("F1")}: {(f == null ? "drawn" : $"not drawn, e{f.Entity} lies {(at - f.Pos).magnitude:0.0} m away since {_now - f.At:0.0} s")}{DeathTest.Clock}");
            if (f == null) return false;
            ShowRemains(go, false);
            if (id != null) f.Left.Add(go); // the obstacle; the others are loose parts, which nothing ever takes away
            Remains[go.Pointer] = new Hid { Go = go, F = f, Pos = at, At = _now };
            RemainsHidden++;
            go.GetComponent<KingArt.Dow.Pool.ArmyPainterDestructible>()?.SetVisibility(false, false); // if it was shown already
            return true;
        }

        /// <summary>ArmyPainterDestructible.SetVisibility prefix: the donor's wreck comes into the picture.</summary>
        public static bool RemainsShown(KingArt.Dow.Pool.ArmyPainterDestructible __instance, bool __0)
        {
            try
            {
                if (Felled.PieceHidden(__instance.gameObject, __0)) return false;
                return !__0 || !HideRemains(__instance.gameObject);
            }
            catch (Exception e)
            {
                Plugin.Note("remains: " + e.Message);
                return true;
            }
        }

        /// <summary>ChangeDestructibleCompleteModel.Execute prefix: another drawn part for the same destructible. For an object made
        /// just now it comes before SpawnRuntimeCompleteModel.</summary>
        public static bool RemainsChanged(GameObject __0)
        {
            try
            {
                return __0 == null || !HideRemains(__0);
            }
            catch (Exception e)
            {
                Plugin.Note("remains: " + e.Message);
                return true;
            }
        }

        /// <summary>DestructiblesSystemNonSimHandler.EnqueueDestruction prefix: loose parts and scorch marks of a destruction set.</summary>
        public static bool PartsThrown(string __0, Vector3 __1)
        {
            try
            {
                if (_fallen.Length == 0 || FallenAt(__1, __0) == null) return true;
                PartsHidden++;
                return false;
            }
            catch
            {
                return true;
            }
        }

        /// <summary>SpawnSimpleDestructibleTimelineReceiver.SpawnDestructible prefix: parts that fly off during the wreck animation.</summary>
        public static bool PartFlies(Vector3 __2)
        {
            try
            {
                if (_fallen.Length == 0 || FallenAt(__2, null) == null) return true;
                PartsHidden++;
                return false;
            }
            catch
            {
                return true;
            }
        }

        /// <summary>SimpleDestructible.SpawnRuntimeCompleteModel prefix: the drawn part of a destructible the battle has just made.</summary>
        public static bool RemainsDrawn(KingArt.Destruction.SimpleDestructible __instance)
        {
            try
            {
                var go = __instance.gameObject;
                if (DeathTest.On) AllRemains.Add(go);
                return !Felled.PieceHidden(go, true) && !HideRemains(go);
            }
            catch (Exception e)
            {
                Plugin.Note("remains: " + e.Message);
                return true;
            }
        }

        /// <summary>A sync death travels: the last place counts for hiding what the game leaves there.</summary>
        internal static void DeathAt(Vector3 at)
        {
            foreach (var d in RecentDeaths)
                if ((d - at).sqrMagnitude < 0.25f) return;
            if (RecentDeaths.Count < 200) RecentDeaths.Add(at);
        }

        static int _aroundNotes;

        /// <summary>Test: which other visible objects lie at a sync death, 1 s and 3 s after it.</summary>
        static void NoteAround(Instance g)
        {
            int step = g.GhostT > 3f ? 3 : g.GhostT > 1f ? 2 : g.GhostT > 0.4f ? 1 : 0;
            if (step <= g.Logged2 || _aroundNotes >= 24) return;
            g.Logged2 = step;
            _aroundNotes++;
            var at = g.Holder.transform.position;
            var names = new SortedSet<string>(StringComparer.Ordinal);
            foreach (var r in UnityEngine.Object.FindObjectsOfType<Renderer>(false))
            {
                if (r == null || !r.enabled || (r.forceRenderingOff && step > 1)) continue;
                var c = r.bounds.center - at;
                if (c.x * c.x + c.z * c.z > 6f || r.bounds.size.magnitude > 8f) continue;
                names.Add((r.forceRenderingOff ? "(off) " : "") + SyncMoves.Trail(r.transform));
            }

            Plugin.Note($"around sync death {g.Spec.Name} e{g.Entity} after {g.GhostT:0.0} s: {string.Join(" | ", names)}");
        }

        /// <summary>For the order "perf": the look for the donor's corpses once a second while somebody has just died, what finding all skins of the scene took, and what it hid.</summary>
        internal static int CorpseLooks, CorpsesFound;
        internal static long CorpseFind, CorpseLongest;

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
                        if (Instances.ContainsKey(root.gameObject.Pointer)) continue; // one of ours falls on it: hidden already, and given back with the object
                        foreach (var rr in root.GetComponentsInChildren<Renderer>(true)) rr.forceRenderingOff = true;
                    }
                }

                if (_now < _nextCorpseSweep) return;
                _nextCorpseSweep = _now + 1f;
                long t0 = Stopwatch.GetTimestamp();
                var all = UnityEngine.Object.FindObjectsOfType<SkinnedMeshRenderer>(false);
                long t1 = Stopwatch.GetTimestamp() - t0;
                CorpseLooks++;
                CorpseFind += t1;
                CorpseLongest = Math.Max(CorpseLongest, t1);
                foreach (var r in all)
                {
                    if (r.forceRenderingOff) continue;
                    var root = r.transform.root;
                    if (root.name.IndexOf("corpse", StringComparison.OrdinalIgnoreCase) < 0 && root.name.IndexOf("wreck", StringComparison.OrdinalIgnoreCase) < 0) continue;
                    if (Instances.ContainsKey(root.gameObject.Pointer)) continue;
                    var p = r.bounds.center;
                    foreach (var d in RecentDeaths)
                    {
                        var dx = p.x - d.x;
                        var dz = p.z - d.z;
                        if (dx * dx + dz * dz < 4f)
                        {
                            foreach (var rr in root.GetComponentsInChildren<Renderer>(true)) rr.forceRenderingOff = true;
                            CorpsesFound++;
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
            var step = pos - inst.LastPos;
            float sp = dt > 1e-4f ? step.magnitude / dt : 0f;
            if (Plugin.CensusOn && sp > 1.5f && sp < 30f && (inst.Skip & 7) == 0) NoteFacing(inst, step);
            inst.LastPos = pos;
            inst.SpeedWas = inst.Speed;
            inst.Speed = inst.Speed * 0.85f + Math.Min(sp, 30f) * 0.15f;
            if (inst.Watched && Combat.TryGet(inst.Entity, out var weapons))
            {
                // only what the model can show: a tank has no melee clips, a turret may have none at all
                if (weapons.Ranged && inst.Spec.Fire.Length > 0) ranged = 1f;
                if (weapons.Melee && inst.Spec.Melee.Length > 0) melee = 1f;
            }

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

            // close combat: what the director plays counts, the donor's layers and weapons say nothing meanwhile
            var codi = CodiMoves.For(inst);
            if (codi != null && inst.Spec.Melee.Length > 0)
            {
                if (codi.Strike && (!CodiMoves.ManyBlows || BlowNow(inst, codi) >= 0)) return Anim.Melee;
                return inst.Speed > 1.5f ? Anim.Move : Anim.Idle;
            }

            bool moving = cycle == 3 || cycle == 4 || cycle == 5 || (cycle < 0 && inst.Speed > 0.6f) || inst.Speed > 1.2f;
            if (_now - inst.LastAttack < 0.6f && inst.LastAttackKind == Anim.Melee) return Anim.Melee;
            // a hull without a move clip goes on firing while it drives
            if (moving && !(inst.Watched && inst.Spec.Move.Length == 0)) return Anim.Move;
            // a single shot of a big gun: its clip is played to the end
            float show = inst.Watched && inst.State == Anim.Fire && inst.Clip != null ? Mathf.Clamp(inst.Clip.Length, 1.2f, 4f) : 1.2f;
            if (_now - inst.LastAttack < show && inst.LastAttackKind == Anim.Fire) return Anim.Fire;
            if (cycle == 2 && inst.Spec.Fire.Length > 0 && _now - inst.LastAttack < 4f) return Anim.Fire;
            return Anim.Idle;
        }

        /// <summary>The blow of this action that is on now, -1 between blows and after the last one.</summary>
        static int BlowNow(Instance inst, CodiPlay play)
        {
            if (play.Blows == null)
            {
                play.Blows = CodiMoves.Plan(play, () => Pick(inst, Anim.Melee), c => CodiMoves.Lands(inst.M, c));
                if (Plugin.CensusOn && BlowsTold.Count < 60 && BlowsTold.Add(inst.Spec.Name + "/" + play.Action))
                    Plugin.Note($"blows {inst.Spec.Name} e{inst.Entity}: {play.Action}, {play.Duration:0.00} s: {string.Join(", ", play.Blows.Select(b => $"{b.Clip.Name} {b.At:0.00}-{b.End:0.00} x{b.Rate:0.00} lands {b.At + (CodiMoves.Lands(inst.M, b.Clip) - b.From) / b.Rate:0.00}"))}");
            }

            float t = Time.time - play.Since;
            for (int i = play.Blows.Length - 1; i >= 0; i--)
                if (t >= play.Blows[i].At) return t < play.Blows[i].End ? i : -1;
            return -1;
        }

        static readonly HashSet<string> BlowsTold = new HashSet<string>(StringComparer.Ordinal);

        sealed class Facing
        {
            public double Sum;
            public int N;
        }

        static readonly Dictionary<string, Facing> Facings = new Dictionary<string, Facing>(StringComparer.Ordinal);
        const int FacingSamples = 40;

        /// <summary>
        /// Census: does a model travel along its own front? The drawn model's forward (the donor's facing turned
        /// by the mapping's yaw) against the direction its puppet moves in, averaged over FacingSamples samples
        /// while it moves; said once per pack model ("facing ..." line). About -1 means the yaw turns the model away
        /// from its way. The mesh is not looked at: a model whose source faces backwards reads +1 with yaw 0, so
        /// check a new model's head and tail in the file (it must look along +Z) and watch it walk.
        /// </summary>
        static void NoteFacing(Instance inst, Vector3 step)
        {
            if (inst.Holder == null || inst.Key == null) return;
            if (!Facings.TryGetValue(inst.Key, out var f)) Facings[inst.Key] = f = new Facing();
            if (f.N >= FacingSamples) return;
            var fwd = inst.Holder.transform.forward;
            fwd.y = 0f;
            step.y = 0f;
            if (fwd.sqrMagnitude < 1e-6f || step.sqrMagnitude < 1e-8f) return;
            f.Sum += Vector3.Dot(fwd.normalized, step.normalized);
            if (++f.N < FacingSamples) return;
            float mean = (float)(f.Sum / f.N);
            string what = mean > 0.6f ? "moves along its front"
                : mean < -0.6f ? $"moves BACKWARDS: mapping.json \"yaw\": {(inst.Spec.Yaw + 180f) % 360f:0} wanted (it has {inst.Spec.Yaw:0})"
                : "moves neither along its front nor its back (sideways, or it turns while it moves)";
            Plugin.Note($"facing {inst.Key} ({inst.Id}): {what}; mean {mean:+0.00;-0.00} over {f.N} samples");
        }

        /// <summary>Census: which of a pack's models have had an overlay in this launch.</summary>
        internal static string DrawnReport(Pack p)
        {
            var drawn = new List<string>();
            var never = new List<string>();
            foreach (var m in p.Map.Models.Keys)
                (EverDrawn.Contains(p.Id + "/" + m) ? drawn : never).Add(m);
            drawn.Sort(StringComparer.Ordinal);
            never.Sort(StringComparer.Ordinal);
            return $"models {p.Id}: drawn {drawn.Count} of {p.Map.Models.Count} [{string.Join(" ", drawn)}]; never drawn [{string.Join(" ", never)}]";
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

        static readonly HashSet<string> ClipNoted = new HashSet<string>(StringComparer.Ordinal);

        /// <summary>
        /// A clip for a state, picked at random among the names the mapping lists for it. A name that is not in the
        /// model file is passed over for the next one (and said once per model): taking it gave no clip at all, and
        /// that member of a squad then stood in its bind pose, arms out, while the others played theirs. With none
        /// of the state's names in the file the idle clips are tried, so only a model without any usable clip
        /// stays in the bind pose.
        /// </summary>
        internal static Clip Pick(Instance inst, Anim a)
        {
            if (a == Anim.Idle && Stages.Idle(inst) is { } tolls) return tolls;
            var names = a == Anim.Move && inst.Running && inst.Spec.Run.Length > 0 ? inst.Spec.Run : ClipsFor(inst.Spec, a);
            for (int round = 0; round < 2; round++)
            {
                if (names.Length > 0)
                {
                    inst.Seed = inst.Seed * 1103515245 + 12345;
                    int start = (int)(((uint)inst.Seed >> 16) % (uint)names.Length);
                    for (int k = 0; k < names.Length; k++)
                    {
                        var n = names[(start + k) % names.Length];
                        if (inst.M.Clips.TryGetValue(n, out var c) && c != null) return c;
                        if (ClipNoted.Add(PhotoKey(inst) + "/" + n))
                            Plugin.Note($"model {PhotoKey(inst)}: mapping.json lists clip '{n}' for {a} but the model file has no such clip (it has: {string.Join(" ", inst.M.Clips.Keys)}); another one is played");
                    }
                }

                if (a == Anim.Idle || ReferenceEquals(names, inst.Spec.Idle)) break;
                names = inst.Spec.Idle;
            }

            if (ClipNoted.Add(PhotoKey(inst) + "//" + a))
                Plugin.Note($"model {PhotoKey(inst)}: no clip to play for {a} (mapping.json lists {names.Length} idle names, the model file has {inst.M.Clips.Count} clips): it stands in its bind pose");
            return null;
        }

        /// <summary>[Test] Smooth: false = poses as in 0.4.6 (every 2nd or 3rd frame at the usual camera distance, straight
        /// lines between the keys, blends out of a frozen pose), for comparing.</summary>
        internal static bool Smooth = true;

        /// <summary>
        /// Starts a blend out of what is shown now. The clip being left plays on under the blend: out of its frozen last
        /// pose the body stopped dead for a moment at every change. A blend cut short by the next one does hold its pose.
        /// </summary>
        static void Leave(Instance inst)
        {
            bool live = Smooth && inst.BlendT >= Blend && inst.Clip != null && inst.Sync == null && inst.State >= 0 && !inst.Downed;
            inst.Prev = live ? inst.Clip : null;
            inst.PrevT = inst.T;
            inst.PrevRate = inst.Rate;
            Array.Copy(inst.Pose, inst.From, inst.Pose.Length);
            inst.BlendT = 0f;
        }

        /// <summary>Another clip for the same state, blended in.</summary>
        static void Restart(Instance inst, Anim a)
        {
            Leave(inst);
            inst.Clip = Pick(inst, a) ?? inst.Clip;
            inst.T = 0f;
        }

        static void Update(Instance inst, float dt)
        {
            var body = inst.Holder.transform;
            if (inst.Falls && inst.Root.lossyScale.x > 0.01f && inst.Root.position.sqrMagnitude > 0.01f)
                body.SetPositionAndRotation(inst.Root.TransformPoint(inst.FallPos), inst.Root.rotation * inst.FallRot);
            var size = body.lossyScale;
            if (size.x > 0.01f)
            {
                inst.BodyPos = body.position;
                if (inst.Jump != null) inst.BodyPos.y -= inst.Jump.Lift;   // whoever dies in the air lies on the ground
                inst.BodyRot = body.rotation;
                inst.BodyScale = size;
            }

            bool vis = inst.Shown;
            if (_now >= inst.NextVis)
            {
                inst.NextVis = _now + 0.2f;
                vis = !Hidden(inst);
            }

            if (inst.DownAfter != null)
            {
                if (Ghosts.Contains(inst.DownAfter) && inst.DownAfter.GhostT < 4f) vis = false;
                else
                {
                    DropGhost(inst.DownAfter);
                    inst.DownAfter = null;
                    inst.NextVis = 0f;
                }
            }

            if (vis != inst.Shown)
            {
                inst.Holder.SetActive(vis);
                inst.Shown = vis;
            }

            long d0 = Stopwatch.GetTimestamp();
            bool lies = inst.Downed || inst.Falls;
            var a = lies ? Anim.Die : Decide(inst, dt);
            Prof[5] += Stopwatch.GetTimestamp() - d0;
            // a paired melee move of the Combat Director goes over everything else
            SyncPlay play = null;
            var sync = lies ? null : SyncMoves.For(inst, out play);
            if (sync != null) a = Anim.Sync;
            if (inst.Jump != null && inst.Jump.Update(inst, dt, sync != null || lies)) a = Anim.Jump;
            if (!vis)
            {
                inst.Sync = sync;
                return;
            }

            if (_now >= inst.NextScan)
            {
                inst.NextScan = _now + 0.5f;
                inst.ParentId = ParentOf(inst.Root);
                if (!SwarmPerf.NoLook) HideDonor(inst);
                if (inst.HeightProvisional) Remeasure(inst);
            }

            if (inst.BuildStart >= 0f) Grow(inst);
            if (inst.Collapse != null) Sink(inst);
            var stage = Stages.Pose(inst, dt, out float stageT);
            if (stage != null)
            {
                Sample(inst, stage, stageT);
                if (inst.Collapse != null) Stages.Fill(inst, dt);
                Apply(inst, dt);
                return;
            }

            // an ability with a clip of its own is shown in the place of a shot
            var cast = Stages.Cast(inst, _now);
            if (cast != null && sync == null && a != Anim.Jump && !inst.Falls) a = Anim.Fire;
            else if (a == Anim.Jump || inst.Falls) cast = null;
            bool other = a == Anim.Idle && inst.State == Anim.Idle && inst.Clip != null && Stages.Idle(inst) is { } full && !ReferenceEquals(full, inst.Clip);
            if (a != inst.State || other)
            {
                if (inst.Logged < 8 && Plugin.CensusOn && Instances.Count <= 40)
                {
                    inst.Logged++;
                    Plugin.Note($"state {inst.Id} e{inst.Entity} slot {inst.Slot}: {inst.State} -> {a} (cycle {Cycle(inst)}, speed {inst.Speed:0.0})");
                }

                Leave(inst);
                if (inst.State < 0) inst.BlendT = Blend;
                else NoteChange(inst);
                inst.State = a;
                if (sync == null) inst.Clip = cast ?? (a == Anim.Jump ? inst.Jump.Clip ?? inst.Clip ?? Pick(inst, Anim.Move) : Pick(inst, a));
                inst.T = inst.Downed ? inst.DownT : 0f;
            }

            // between two such moves the game cuts, their poses meet; clips of the model's own do not, nor does a mirrored move meet one that is not
            if (sync != null && inst.Sync != null && !ReferenceEquals(sync, inst.Sync) && (play.Own || sync.Mirrored != inst.Sync.Mirrored))
            {
                Leave(inst);
            }

            // up, down and landing are clips of their own
            if (a == Anim.Jump && inst.Jump.Clip != null && !ReferenceEquals(inst.Jump.Clip, inst.Clip))
            {
                Leave(inst);
                inst.Clip = inst.Jump.Clip;
                inst.T = 0f;
            }

            inst.Sync = sync;
            if (sync != null)
            {
                inst.Clip = sync.Clip;
                inst.T = play.ShowT;
            }

            // one blow after the other: each action starts its own
            var strike = a == Anim.Melee ? CodiMoves.For(inst) : null;
            int blow = strike != null && strike.Strike && CodiMoves.ManyBlows ? BlowNow(inst, strike) : -1;
            if (blow >= 0)
            {
                if (strike.UId != inst.StrikeUId || blow != inst.StrikeBlow)
                {
                    if (inst.T > 0f) Leave(inst);
                    inst.Clip = strike.Blows[blow].Clip;
                    inst.T = strike.Blows[blow].From;
                    inst.StrikeUId = strike.UId;
                    inst.StrikeBlow = blow;
                }
            }
            else if (strike != null && strike.Strike && strike.UId != inst.StrikeUId)
            {
                if (inst.T > 0f) Restart(inst, a);
                inst.StrikeUId = strike.UId;
            }

            // a run is another clip than a walk (with some room between, so that it does not flicker)
            if (a == Anim.Move && inst.Spec.Run.Length > 0)
            {
                float mid = (inst.Spec.MoveSpeed + inst.Spec.RunSpeed) * 0.5f * 1.3f;
                bool run = inst.Speed > (inst.Running ? mid * 0.8f : mid);
                if (run != inst.Running)
                {
                    inst.Running = run;
                    float at = inst.Clip != null && inst.Clip.Length > 0f ? inst.T / inst.Clip.Length : 0f;
                    Restart(inst, a);
                    if (inst.Clip != null) inst.T = at * inst.Clip.Length;
                }
            }

            var clip = inst.Clip;
            if (clip == null)
            {
                // no clip for this state: from the last clip's pose back to the bind pose
                if (inst.BlendT < Blend)
                {
                    Array.Copy(inst.M.Rest, inst.Pose, inst.Pose.Length);
                    Apply(inst, dt);
                }

                // a static building: posed only while its door moves
                if (inst.Spec.Stages?.Door != null || inst.Spec.Stages is { Works: true })
                {
                    Array.Copy(inst.M.Rest, inst.Pose, inst.Pose.Length);
                    Work.Pose(inst);
                    if (Doors.Pose(inst) || inst.Spec.Stages.Works) Apply(inst, dt);
                }

                // a turret without any clip still turns its guns
                if (inst.Aim != null && inst.BuildStart < 0f) inst.Aim.Apply(inst, _now, dt, true);
                return;
            }

            float rate = 1f;
            if (a == Anim.Move && inst.Spec.MoveSpeed > 0.01f)
            {
                float own = inst.Running && inst.Spec.Run.Length > 0 ? inst.Spec.RunSpeed : inst.Spec.MoveSpeed;
                // 0.45: the longest run clips are made for 12 m/s and their units do 4.5
                rate = inst.Speed > 0.3f ? Mathf.Clamp(inst.Speed / own, 0.45f, inst.Spec.MaxRate) : 1f;
            }
            else if (a == Anim.Jump)
            {
                rate = inst.Jump.Rate(inst);
            }
            else if (blow >= 0)
            {
                rate = strike.Blows[blow].Rate;
            }
            else if (strike != null && strike.Strike && strike.Duration > 0.1f)
            {
                rate = Mathf.Clamp(clip.Length / strike.Duration, 0.6f, 2.2f);
            }

            if (a == Anim.Idle && inst.Spec.Stages != null) rate = Work.Pace(inst);
            inst.Rate = rate;
            if (sync == null) inst.T += dt * rate;
            if (sync == null && clip.Length > 0 && inst.T > clip.Length)
            {
                if (a == Anim.Idle || a == Anim.Melee)
                {
                    var next = Pick(inst, a) ?? clip;
                    if (Smooth && a == Anim.Idle && ReferenceEquals(next, clip) && clip.Closed(inst.M.JointCount))
                    {
                        inst.T %= clip.Length; // the same idle again: it joins up by itself, a blend only makes it falter
                    }
                    else
                    {
                        Leave(inst);
                        inst.Clip = clip = next;
                        inst.T = 0f;
                    }
                }
                else if (a == Anim.Jump && !inst.Jump.Loops)
                {
                    inst.T = clip.Length;
                }
                else if (a != Anim.Die)
                {
                    inst.T %= clip.Length;
                }
            }

            // How often the pose is set: every frame for all that is on screen. The usual game camera stands further than 45 m
            // from the units, so the old steps (every 2nd frame from 45 m or in a crowd, every 3rd from 90 m) applied to nearly
            // everything the player looks at: bodies glided at the full rate while their limbs moved at half or a third of it.
            // Only when posing costs more than PoseBudget a frame do the far ones take turns.
            inst.Skip++;
            inst.Acc += dt;
            int every = 1;
            bool seen = inst.Seen;
            float far = (inst.Root.position - _camPos).sqrMagnitude;
            if (!seen) every = 4;
            else if (!Smooth)
            {
                if (far > 90f * 90f) every = 3;
                else if (far > 45f * 45f || Instances.Count - ParkedCount > 60) every = 2;
            }
            else if (_poseMs > PoseBudget && far > _farHalf) every = 2;

            if (seen) NotePose(inst, every, far, a);
            // one that has just come is on no camera yet: it was drawn once as it was built, before its first pose (an altar empty whatever its meter said)
            if (inst.BlendT < Blend || !inst.Posed) every = 1;
            inst.Posed = true;
            if (every > 1 && ((inst.Skip + inst.Seed) & 0xffff) % every != 0) return; // not all in the same frame
            float step = inst.Acc;
            inst.Acc = 0f;
            if (sync != null) sync.Need(inst.T);
            long s0 = Stopwatch.GetTimestamp();
            if (inst.Prev != null)
            {
                if (inst.BlendT < Blend)
                {
                    inst.PrevT += step * inst.PrevRate;
                    if (inst.Prev.Loop && inst.Prev.Length > 0f) inst.PrevT %= inst.Prev.Length;
                    Sample(inst, inst.Prev, inst.PrevT, inst.From);
                }
                else inst.Prev = null;
            }

            Sample(inst, clip, a == Anim.Die ? Math.Min(inst.T, clip.Length) : inst.T);
            if (inst.Downed) inst.M.RestOnFloor(inst.Pose, clip, Math.Min(inst.T, clip.Length));
            Stages.Fill(inst, step);
            Work.Pose(inst);
            Doors.Pose(inst);
            long s1 = Stopwatch.GetTimestamp();
            Apply(inst, step);
            if (inst.Aim != null && inst.BuildStart < 0f && sync == null && !inst.Falls) inst.Aim.Apply(inst, _now, step, inst.Spec.Fire.Length == 0);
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

        static float _poseMs, _farHalf = 60f * 60f;
        const float PoseBudget = 3f;
        static int _seen, _seen2, _seen3, _changes, _flickers, _movers;
        static double _dist, _wobble;

        static void NotePose(Instance inst, int every, float far, Anim a)
        {
            _seen++;
            if (every == 2) _seen2++;
            else if (every > 2) _seen3++;
            _dist += Math.Sqrt(far);
            if (a != Anim.Move || _now - inst.StateAt < 1f) return;
            _movers++;
            if (inst.Speed > 0.3f) _wobble += Math.Abs(inst.Speed - inst.SpeedWas) / inst.Speed;
        }

        static void NoteChange(Instance inst)
        {
            _changes++;
            if (_now - inst.StateAt < 0.3f) _flickers++;
            inst.StateAt = _now;
        }

        /// <summary>For the status line: how smoothly the pack models on screen were posed since the last one.</summary>
        internal static string SmoothReport(int frames)
        {
            double n = Math.Max(1, _seen);
            var r = $"poses {(Smooth ? "smooth" : "old way")}: {_seen / (double)Math.Max(1, frames):0.0} on screen a frame, {100 * _seen2 / n:0}% every 2nd frame, {100 * _seen3 / n:0}% every 3rd, " +
                    $"camera {_dist / n:0} m away, state changes {_changes} ({_flickers} within 0.3 s), speed change a frame {100 * _wobble / Math.Max(1, _movers):0.0}%";
            _seen = _seen2 = _seen3 = _changes = _flickers = _movers = 0;
            _dist = _wobble = 0;
            return r;
        }

        static void Sample(Instance inst, Clip c, float t, float[] into = null)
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
            var pose = into ?? inst.Pose;
            int b0 = i0 * nj * 10, b1 = i1 * nj * 10;
            // a curve through the keys instead of straight lines. Not for the paired moves: theirs are baked as they are needed
            if (Smooth && w > 0f && c.Frames > 3 && (into != null || (inst.Sync == null && inst.Death == null)))
            {
                bool round = loop && c.Closed(nj);
                int im = i0 > 0 ? i0 - 1 : round ? last - 1 : 0;
                int i2 = i1 < last ? i1 + 1 : round ? 1 : last;
                int bm = im * nj * 10, b2 = i2 * nj * 10;
                for (int j = 0; j < nj; j++)
                {
                    int o = j * 10;
                    Curve3(d, bm + o, b0 + o, b1 + o, b2 + o, w, pose, o);
                    Curve4(d, bm + o + 3, b0 + o + 3, b1 + o + 3, b2 + o + 3, w, pose, o + 3);
                    for (int k = 7; k < 10; k++) pose[o + k] = d[b0 + o + k] + (d[b1 + o + k] - d[b0 + o + k]) * w;
                }

                return;
            }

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

        // Hermite curves with the tangents of the neighbouring keys, held to 1.5 times the step itself: a pose that is held stays
        // still and a jump in the clip does not swing past its end.
        static void Curve3(float[] d, int m, int a, int b, int n, float w, float[] to, int o)
        {
            float w2 = w * w, w3 = w2 * w, h1 = 3f * w2 - 2f * w3, g0 = w3 - 2f * w2 + w, g1 = w3 - w2;
            float x = d[b] - d[a], y = d[b + 1] - d[a + 1], z = d[b + 2] - d[a + 2];
            float s = x * x + y * y + z * z;
            if (s < 1e-14f)
            {
                to[o] = d[a]; to[o + 1] = d[a + 1]; to[o + 2] = d[a + 2];
                return;
            }

            float x0 = (d[b] - d[m]) * 0.5f, y0 = (d[b + 1] - d[m + 1]) * 0.5f, z0 = (d[b + 2] - d[m + 2]) * 0.5f;
            float x1 = (d[n] - d[a]) * 0.5f, y1 = (d[n + 1] - d[a + 1]) * 0.5f, z1 = (d[n + 2] - d[a + 2]) * 0.5f;
            g0 *= Hold(s, x0 * x0 + y0 * y0 + z0 * z0);
            g1 *= Hold(s, x1 * x1 + y1 * y1 + z1 * z1);
            to[o] = d[a] + x * h1 + x0 * g0 + x1 * g1;
            to[o + 1] = d[a + 1] + y * h1 + y0 * g0 + y1 * g1;
            to[o + 2] = d[a + 2] + z * h1 + z0 * g0 + z1 * g1;
        }

        static float Hold(float step2, float tangent2) =>
            tangent2 <= 2.25f * step2 ? 1f : (float)Math.Sqrt(2.25f * step2 / tangent2);

        static void Curve4(float[] d, int m, int a, int b, int n, float w, float[] to, int o)
        {
            float ax = d[a], ay = d[a + 1], az = d[a + 2], aw = d[a + 3];
            // the neighbours on the same side as the first key (q and -q are the same turn)
            float f = d[b] * ax + d[b + 1] * ay + d[b + 2] * az + d[b + 3] * aw < 0f ? -1f : 1f;
            float bx = d[b] * f, by = d[b + 1] * f, bz = d[b + 2] * f, bw = d[b + 3] * f;
            float x = bx - ax, y = by - ay, z = bz - az, q = bw - aw;
            float s = x * x + y * y + z * z + q * q;
            if (s < 1e-14f)
            {
                to[o] = ax; to[o + 1] = ay; to[o + 2] = az; to[o + 3] = aw;
                return;
            }

            float w2 = w * w, w3 = w2 * w, h1 = 3f * w2 - 2f * w3, g0 = w3 - 2f * w2 + w, g1 = w3 - w2;
            f = d[m] * ax + d[m + 1] * ay + d[m + 2] * az + d[m + 3] * aw < 0f ? -1f : 1f;
            float x0 = (bx - d[m] * f) * 0.5f, y0 = (by - d[m + 1] * f) * 0.5f, z0 = (bz - d[m + 2] * f) * 0.5f, q0 = (bw - d[m + 3] * f) * 0.5f;
            f = d[n] * bx + d[n + 1] * by + d[n + 2] * bz + d[n + 3] * bw < 0f ? -1f : 1f;
            float x1 = (d[n] * f - ax) * 0.5f, y1 = (d[n + 1] * f - ay) * 0.5f, z1 = (d[n + 2] * f - az) * 0.5f, q1 = (d[n + 3] * f - aw) * 0.5f;
            g0 *= Hold(s, x0 * x0 + y0 * y0 + z0 * z0 + q0 * q0);
            g1 *= Hold(s, x1 * x1 + y1 * y1 + z1 * z1 + q1 * q1);
            x = ax + x * h1 + x0 * g0 + x1 * g1;
            y = ay + y * h1 + y0 * g0 + y1 * g1;
            z = az + z * h1 + z0 * g0 + z1 * g1;
            q = aw + q * h1 + q0 * g0 + q1 * g1;
            float l = (float)Math.Sqrt(x * x + y * y + z * z + q * q);
            if (l < 1e-6f) l = 1f;
            to[o] = x / l; to[o + 1] = y / l; to[o + 2] = z / l; to[o + 3] = q / l;
        }

        static void Apply(Instance inst, float dt)
        {
            Fence(inst);
            int nj = inst.M.JointCount;
            var pose = inst.Pose;
            float bw = 1f;
            if (inst.BlendT < Blend)
            {
                inst.BlendT += dt;
                bw = Mathf.Clamp01(inst.BlendT / Blend);
                if (Smooth) bw = bw * bw * (3f - 2f * bw);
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

                if (inst.Set != null)
                {
                    var was = inst.Set;
                    if (was[o] == px && was[o + 1] == py && was[o + 2] == pz && was[o + 3] == qx && was[o + 4] == qy && was[o + 5] == qz && was[o + 6] == qw && was[o + 7] == sx && was[o + 8] == sy && was[o + 9] == sz) continue;
                    was[o] = px; was[o + 1] = py; was[o + 2] = pz; was[o + 3] = qx; was[o + 4] = qy; was[o + 5] = qz; was[o + 6] = qw; was[o + 7] = sx; was[o + 8] = sy; was[o + 9] = sz;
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
                Units.CombatCensus(id, entity);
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

        /// <summary>Share of the picture's height the subject's box should take (the box is a little larger than the
        /// model, so the model itself ends up around 60-70 %).</summary>
        const float PhotoFill = 0.7f;
        const float PhotoFov = 30f, PhotoAspect = 16f / 9f;
        // camera headings around the model, measured from its front: the front three-quarter views first, then the
        // other front views and the sides; from behind only when everything in front is blocked several times over
        static readonly float[] PhotoHeadings = { 35f, -35f, 55f, -55f, 15f, -15f, 80f, -80f, 110f, -110f, 145f, -145f, 180f };
        // camera pitches (degrees down): the usual one, then higher ones that look over a neighbour. A higher pitch
        // costs less than leaving the front quarter, so both front quarters are tried at every pitch before a side.
        static readonly float[] PhotoPitches = { 25f, 40f, 55f };
        static readonly float[] PitchCost = { 0f, 0.07f, 0.15f };

        /// <summary>Something that can stand between the photo camera and its subject: a world-space box.</summary>
        struct Block
        {
            public Bounds B;
            public string Name;
        }

        static readonly List<Block> SceneBlocks = new List<Block>();
        static float _blocksAt = -1f;
        static Vector3 _blocksAround;

        /// <summary>
        /// Scenery and puppets that can hide a photo subject: every drawn mesh renderer within reach of it, by its
        /// real bounds. Left out: our own overlays (taken from Instances, see Frame), hidden donors, layers the game
        /// camera does not draw, decals, flat things (floors, markings: under 1 m high) and pieces so large that
        /// their box says nothing (ground, backdrops: over 80 m). Gathered once per picture.
        /// </summary>
        static void GatherBlocks(Vector3 around, float reach)
        {
            // the members of one squad are looked at in the same frame, a few metres apart: one gathering for all
            if (_blocksAt == _now && (_blocksAround - around).sqrMagnitude < 100f) return;
            _blocksAt = _now;
            _blocksAround = around;
            reach += 10f;
            SceneBlocks.Clear();
            try
            {
                int mask = Camera.main != null ? Camera.main.cullingMask : -1;
                foreach (var r in UnityEngine.Object.FindObjectsOfType<Renderer>())
                {
                    if (r == null) continue;
                    var b = r.bounds;
                    if ((b.center - around).sqrMagnitude > reach * reach) continue;
                    var sz = b.size;
                    if (sz.y < 1f || sz.x > 80f || sz.z > 80f) continue;
                    if (!r.enabled || r.forceRenderingOff) continue;
                    if (r.TryCast<MeshRenderer>() == null && r.TryCast<SkinnedMeshRenderer>() == null) continue;
                    var go = r.gameObject;
                    if ((mask & (1 << go.layer)) == 0) continue;
                    var n = go.name;
                    if (n == "fac_skin" || n.IndexOf("Invisible", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                    var m = r.sharedMaterial;
                    if (m != null && m.shader != null && m.shader.name.IndexOf("Decal", StringComparison.OrdinalIgnoreCase) >= 0) continue;
                    SceneBlocks.Add(new Block { B = b, Name = n });
                }
            }
            catch (Exception e)
            {
                Plugin.Note("photo: scenery not read for the line of sight (" + e.Message + "); only other models are checked");
            }
        }

        /// <summary>Does the segment from a to b pass through the box before it gets within `margin` of b? (slab
        /// test; the last `margin` metres belong to the subject itself)</summary>
        internal static bool SegmentHitsBox(Vector3 a, Vector3 b, Vector3 lo, Vector3 hi, float margin)
        {
            var d = b - a;
            float len = d.magnitude;
            if (len <= margin + 1e-4f) return false;
            float t0 = 0f, t1 = (len - margin) / len;
            for (int k = 0; k < 3; k++)
            {
                float o = k == 0 ? a.x : k == 1 ? a.y : a.z;
                float dk = k == 0 ? d.x : k == 1 ? d.y : d.z;
                float l = k == 0 ? lo.x : k == 1 ? lo.y : lo.z;
                float h = k == 0 ? hi.x : k == 1 ? hi.y : hi.z;
                if (Math.Abs(dk) < 1e-6f)
                {
                    if (o < l || o > h) return false;
                    continue;
                }

                float ta = (l - o) / dk, tb = (h - o) / dk;
                if (ta > tb) (ta, tb) = (tb, ta);
                if (ta > t0) t0 = ta;
                if (tb < t1) t1 = tb;
                if (t0 > t1) return false;
            }

            return true;
        }

        /// <summary>
        /// Gallery framing: one model, from the bounds of its own renderers (the pack model as it is posed now; the
        /// hidden donor does not count), seen from its front three-quarter side with the camera pitched down, at the
        /// distance where that box takes PhotoFill of the picture's height (or nine tenths of its width, for long
        /// models). The front is the model's forward as it is drawn: the donor's facing turned by the mapping's yaw.
        /// Every heading is tried at every pitch (25, 40, 55 degrees) and the line of sight is tested: three rays
        /// from the camera to the subject's middle, upper and lower part, against the real bounds of every other
        /// pack model and of the scenery and puppets around (GatherBlocks). A view with something in the way is
        /// passed over for the next: the other front quarter, a higher pitch, then the sides; a view from behind
        /// costs as much as two and a half things in the way (in a squad the members further back used to be taken
        /// from behind, because only there nobody stood between them and the camera).
        /// Returns the score of the view chosen (lower is better; under 1 = nothing in the way, from the front or
        /// side), its heading and pitch, the number of things in its line of sight and their names.
        /// </summary>
        static float Frame(Instance best, out Vector3 target, out Vector3 camPos, out float heading, out float pitch, out int blocked, out string blockedBy) =>
            Frame(best, out target, out camPos, out heading, out pitch, out blocked, out blockedBy, out _, out _);

        /// <summary>What a camera place inside a box or under the ground costs: more than a view from behind (2.5)
        /// and more than two things in the line of sight, so it is taken only when every view has that fault.</summary>
        const float InsideCost = 4f;
        static bool _groundFailed;

        /// <summary>
        /// Is there ground (or a roof, a wall top) above this place? A ray straight down from 200 m above it
        /// against the scene's colliders; what it meets first within 40 m above the place counts. False when the
        /// scene has no collider there (then only the subject's own floor height is known, see Frame).
        /// </summary>
        static bool Buried(Vector3 p, out float groundY)
        {
            groundY = float.NaN;
            if (_groundFailed) return false;
            try
            {
                if (!Physics.Raycast(new Vector3(p.x, p.y + 200f, p.z), Vector3.down, out var hit, 400f, -1, QueryTriggerInteraction.Ignore)) return false;
                groundY = hit.point.y;
                return groundY > p.y - 0.3f && groundY < p.y + 40f;
            }
            catch (Exception e)
            {
                _groundFailed = true;
                Plugin.Note("photo: the ground under the camera cannot be asked for (" + e.Message + "); only the model's own floor height is used");
                return false;
            }
        }

        /// <summary>
        /// The same, with the faults of the camera place chosen: `inside` = number of boxes it sits in (other pack
        /// models, scenery; never the subject's own: the camera stays outside the sphere around the subject's box
        /// by a margin) plus one when it is under the ground, and `detail` = box size, distance, what it is
        /// inside of, the ground's height there.
        /// </summary>
        static float Frame(Instance best, out Vector3 target, out Vector3 camPos, out float heading, out float pitch, out int blocked, out string blockedBy, out int inside, out string detail)
        {
            float h0 = Math.Max(best.Height, 1f);
            var b = new Bounds(best.Root.position + Vector3.up * (0.5f * h0), Vector3.one * h0);
            bool any = false;
            RendererBounds(best, ref b, ref any);
            target = b.center;
            var ext = b.extents;
            float radius = Math.Max(ext.magnitude, 0.5f);
            float reach = 8f * radius + 30f;
            // obstacles: every other pack model by its own bounds, then the scenery
            var obst = new List<Block>();
            foreach (var o in Instances.Values)
            {
                if (!o.Shown || o.Root == null || ReferenceEquals(o, best)) continue;
                var c = o.Root.position;
                if ((c - target).sqrMagnitude > reach * reach) continue;
                float h = Math.Max(o.Height, 0.5f);
                var ob = new Bounds(c + Vector3.up * (0.5f * h), new Vector3(0.6f * h, h, 0.6f * h));
                bool oany = false;
                RendererBounds(o, ref ob, ref oany);
                obst.Add(new Block { B = ob, Name = o.Spec.Name });
            }

            GatherBlocks(target, reach);
            var subject = b;
            subject.Expand(0.2f);
            // boxes the subject itself stands in (a hall, a walled yard, a platform under it): a camera in the same
            // box is in the same room; one outside looks in through whatever the box is
            var rooms = new List<Block>();
            foreach (var sb in SceneBlocks)
            {
                if ((sb.B.center - target).sqrMagnitude > reach * reach) continue;
                if (subject.Contains(sb.B.min) && subject.Contains(sb.B.max)) continue;
                if (sb.B.Contains(target)) rooms.Add(sb);
                else obst.Add(sb);
            }

            float floorY = best.Root.position.y;
            inside = 0;
            string insideOf = "";
            float camDist = 0f, groundAt = float.NaN;

            // the model's own front: the holder carries the mapping's yaw on top of the donor's facing
            var fwd = best.Holder != null ? best.Holder.transform.forward : best.Root.forward;
            fwd.y = 0f;
            if (fwd.sqrMagnitude < 1e-4f) fwd = Vector3.forward;
            fwd.Normalize();
            float tan = Mathf.Tan(0.5f * PhotoFov * Mathf.Deg2Rad);
            float bestScore = float.MaxValue;
            camPos = target + fwd * (4f * radius);
            heading = 0f;
            pitch = PhotoPitches[0];
            blocked = 0;
            blockedBy = "";
            var aims = new[] { target, target + Vector3.up * (0.6f * ext.y), target - Vector3.up * (0.5f * ext.y) };
            for (int pi = 0; pi < PhotoPitches.Length; pi++)
            {
                float cp_ = Mathf.Cos(PhotoPitches[pi] * Mathf.Deg2Rad), sp_ = Mathf.Sin(PhotoPitches[pi] * Mathf.Deg2Rad);
                for (int k = 0; k < PhotoHeadings.Length; k++)
                {
                    float score = k * 0.02f + PitchCost[pi] + (Mathf.Abs(PhotoHeadings[k]) > 90f ? 2.5f : 0f);
                    if (score >= bestScore) continue; // cannot beat what there is, whatever stands in the way
                    var hd = Quaternion.AngleAxis(PhotoHeadings[k], Vector3.up) * fwd;
                    var dir = (hd * cp_ + Vector3.up * sp_).normalized; // from the subject to the camera
                    var right = Vector3.Cross(Vector3.up, -dir).normalized;
                    var up = Vector3.Cross(-dir, right);
                    // half sizes of the box as the camera sees it: up the picture, across it, and towards the camera
                    float eh = Mathf.Abs(up.x) * ext.x + Mathf.Abs(up.y) * ext.y + Mathf.Abs(up.z) * ext.z;
                    float ew = Mathf.Abs(right.x) * ext.x + Mathf.Abs(right.y) * ext.y + Mathf.Abs(right.z) * ext.z;
                    float ed = Mathf.Abs(dir.x) * ext.x + Mathf.Abs(dir.y) * ext.y + Mathf.Abs(dir.z) * ext.z;
                    float dist = Math.Max(eh / (PhotoFill * tan), ew / (0.9f * tan * PhotoAspect));
                    // never inside the subject: outside the sphere around its box, by a margin
                    dist = Math.Max(dist, radius + Math.Max(1f, 0.15f * radius));
                    var cp = target + dir * dist;
                    int hit = 0, ins = 0;
                    string names = "", insNames = "";
                    // a place under the ground, or under the floor the subject stands on
                    float gy = float.NaN;
                    if (cp.y < floorY + 0.3f || Buried(cp, out gy))
                    {
                        ins++;
                        insNames = "the ground";
                        score += InsideCost;
                    }

                    foreach (var rm in rooms)
                        if (!rm.B.Contains(cp)) score += 0.4f;
                    foreach (var o in obst)
                    {
                        if (score >= bestScore) break;
                        // the camera inside a box (a neighbour's model, a building, a piece of scenery) sees its
                        // inside or nothing: such a place is refused unless every view has one
                        if (o.B.Contains(cp))
                        {
                            ins++;
                            if (ins <= 3) insNames += (insNames.Length > 0 ? ", " : "") + o.Name;
                            score += InsideCost;
                            continue;
                        }

                        int rays = 0;
                        var lo = o.B.min;
                        var hi = o.B.max;
                        foreach (var aim in aims)
                            if (SegmentHitsBox(cp, aim, lo, hi, ed + 0.3f)) rays++;
                        if (rays == 0) continue;
                        score += 1f + rays / 3f;
                        hit++;
                        if (hit <= 3) names += (names.Length > 0 ? ", " : "") + o.Name;
                        if (score >= bestScore) break;
                    }

                    if (score < bestScore)
                    {
                        bestScore = score;
                        camPos = cp;
                        heading = PhotoHeadings[k];
                        pitch = PhotoPitches[pi];
                        blocked = hit;
                        blockedBy = names;
                        inside = ins;
                        insideOf = insNames;
                        camDist = dist;
                        groundAt = gy;
                    }
                }
            }

            var sz = b.size;
            detail = $"box {sz.x:0.0}x{sz.y:0.0}x{sz.z:0.0} m{(any ? "" : " (no renderer bounds: guessed from the height)")}, camera {camDist:0.0} m from its middle at height {camPos.y:0.0} (floor {floorY:0.0}" +
                     (float.IsNaN(groundAt) ? "" : $", ground under the camera {groundAt:0.0}") + $"), {rooms.Count} scenery boxes around the subject, " +
                     (inside > 0 ? $"camera INSIDE {inside} ({insideOf}{(inside > 3 ? ", ..." : "")})" : "camera inside nothing");
            return bestScore;
        }

        static GameObject _camGo;
        static Camera _cam;
        static RenderTexture _rt;
        /// <summary>Seconds an overlay must have existed before its picture is taken (first pose blended in).</summary>
        const float PhotoSettle = 1.5f;
        /// <summary>Seconds a new overlay in view is waited for (to finish spawning and stand still) before the
        /// showcase camera moves on.</summary>
        const float PhotoGrace = 6f;
        /// <summary>Showcase: how often the photo code looks for a model that is ready, and the shortest time
        /// between two pictures (config PhotoEvery, when shorter, still spaces them).</summary>
        const float ShowcaseLook = 0.25f, ShowcaseGap = 0.5f;
        /// <summary>Seconds a model that does not stand still is waited for before it is photographed as it is
        /// (the slot's AI walks units off); a later idle one replaces that picture once.</summary>
        const float MovePatience = 4f;
        static readonly Dictionary<string, float> MovingSince = new Dictionary<string, float>(StringComparer.Ordinal);
        static readonly HashSet<string> IdleShot = new HashSet<string>(StringComparer.Ordinal);
        static readonly HashSet<string> Retaken = new HashSet<string>(StringComparer.Ordinal);
        /// <summary>Showcase: pack/puppet identifier -> the model it was drawn as ("" = mapping.json gave none).</summary>
        internal static readonly Dictionary<string, string> SeenIds = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase);

        static void SetBit(ref UnityEngine.Rendering.BitArray128 bits, uint index, bool on)
        {
            if (index < 64)
            {
                ulong m = 1UL << (int)index;
                bits.data1 = on ? bits.data1 | m : bits.data1 & ~m;
            }
            else
            {
                ulong m = 1UL << (int)(index - 64);
                bits.data2 = on ? bits.data2 | m : bits.data2 & ~m;
            }
        }

        /// <summary>
        /// The photo camera's own HDRP settings: depth of field and motion blur off for this camera only (the game's
        /// volumes blur everything away from the game camera's focus, which is not where a photo looks). A camera
        /// without this component takes the pipeline's default frame settings and every volume; with it, it still
        /// takes every volume (exposure, fog, colour grading stay the game's) but two frame settings are overridden.
        /// Never a copy of the game camera's component: that brought motion blur into the pictures.
        /// Fields are written directly (no property or method of the component is called).
        /// </summary>
        internal static void SharpPhotoCamera(GameObject camGo)
        {
            try
            {
                var hd = camGo.AddComponent<UnityEngine.Rendering.HighDefinition.HDAdditionalCameraData>();
                if (hd == null)
                {
                    Plugin.Note("photo camera: no HDRP camera data, depth of field stays");
                    return;
                }

                // a camera without the component sees the volumes of every layer; keep that
                var all = hd.volumeLayerMask;
                all.m_Mask = -1;
                hd.volumeLayerMask = all;
                uint dof = (uint)UnityEngine.Rendering.HighDefinition.FrameSettingsField.DepthOfField;
                uint blur = (uint)UnityEngine.Rendering.HighDefinition.FrameSettingsField.MotionBlur;
                var mask = hd.renderingPathCustomFrameSettingsOverrideMask;
                var bits = mask.mask;
                SetBit(ref bits, dof, true);
                SetBit(ref bits, blur, true);
                mask.mask = bits;
                hd.renderingPathCustomFrameSettingsOverrideMask = mask;
                var fs = hd.m_RenderingPathCustomFrameSettings;
                var on = fs.bitDatas;
                SetBit(ref on, dof, false);
                SetBit(ref on, blur, false);
                fs.bitDatas = on;
                hd.m_RenderingPathCustomFrameSettings = fs;
                hd.customRenderingSettings = true;
                Plugin.Note($"photo camera: own HDRP frame settings, depth of field (bit {dof}) and motion blur (bit {blur}) off");
            }
            catch (Exception e)
            {
                Plugin.Note("photo camera: could not switch depth of field off: " + e.Message);
            }
        }

        /// <summary>Two packs can both have a model called bld_hq: pictures are counted per pack and model.</summary>
        static string PhotoKey(Instance inst) => (Packs.ForSlot(inst.Slot)?.Id ?? "-") + "/" + inst.Spec.Name;

        /// <summary>Pack/model keys that have had an overlay at some time in this launch (a model can be drawn and
        /// then pooled away again when the game's camera no longer sees its unit).</summary>
        static readonly HashSet<string> EverDrawn = new HashSet<string>(StringComparer.Ordinal);

        internal static bool WasPhotographed(Pack p, string model) => model != null && Photographed.ContainsKey(p.Id + "/" + model);

        /// <summary>Showcase: which of a pack's models have been drawn and photographed so far.</summary>
        internal static string ShowcaseReport(Pack p)
        {
            var live = new HashSet<string>();
            foreach (var i in Instances.Values)
                if (Packs.ForSlot(i.Slot) == p) live.Add(i.Spec.Name);
            var shot = new List<string>();
            var waiting = new List<string>();
            var gone = new List<string>();
            var unseen = new List<string>();
            foreach (var m in p.Map.Models.Keys)
            {
                if (Photographed.ContainsKey(p.Id + "/" + m)) shot.Add(m);
                else if (live.Contains(m)) waiting.Add(m);
                else if (EverDrawn.Contains(p.Id + "/" + m)) gone.Add(m);
                else unseen.Add(m);
            }

            shot.Sort(StringComparer.Ordinal);
            waiting.Sort(StringComparer.Ordinal);
            gone.Sort(StringComparer.Ordinal);
            unseen.Sort(StringComparer.Ordinal);
            return $"photographed {shot.Count} of {p.Map.Models.Count} models [{string.Join(" ", shot)}]; drawn but not photographed [{string.Join(" ", waiting)}]; " +
                   $"drawn earlier, gone before a picture [{string.Join(" ", gone)}]; never drawn [{string.Join(" ", unseen)}]";
        }

        static bool OnScreen(Vector3 world)
        {
            var cam = Camera.main;
            if (cam == null) return false;
            var v = cam.WorldToViewportPoint(world);
            return v.z > 0f && v.x >= 0f && v.x <= 1f && v.y >= 0f && v.y <= 1f;
        }

        /// <summary>
        /// Showcase: why a roster entry (a spawned unit or building, drawn with pack model `model`) has no picture
        /// yet. One of: the pack has no built model for it; no puppet of it in the scene (not spawned, or outside
        /// what the game's camera sees: the game only makes puppets for those); puppet there but no overlay; overlay
        /// there but hidden, still spawning, not idle or off the game camera's screen.
        /// </summary>
        internal static string WhyNoPhoto(Pack p, string id, string model, bool building, float x, float y, int puppets)
        {
            if (model == null) return "no pack model is mapped to it or the model is not built (donor look kept)";
            Instance best = null;
            foreach (var i in Instances.Values)
            {
                if (Packs.ForSlot(i.Slot) != p || i.Spec.Name != model) continue;
                // x, y are map coordinates: world x = map x, world z = -map y
                if (best == null || (i.Root != null && best.Root != null &&
                                     (new Vector2(i.Root.position.x - x, i.Root.position.z + y)).sqrMagnitude < (new Vector2(best.Root.position.x - x, best.Root.position.z + y)).sqrMagnitude))
                    best = i;
            }

            if (best == null)
            {
                bool seen = OnScreen(new Vector3(x, 5f, -y));
                if (puppets > 0) return $"spawned ({puppets} puppets of it in the scene) but no overlay: the model failed to load or its puppets were refused (see 'model ... failed' lines)";
                return (EverDrawn.Contains(p.Id + "/" + model) ? "was drawn earlier, now " : "") +
                       $"no puppet of it in the scene: not spawned, or pooled away because its place is {(seen ? "ON" : "off")} the game camera's screen";
            }

            var where = best.Root == null ? "-" : $"map {best.Root.position.x:0},{-best.Root.position.z:0}";
            if (!best.Shown) return $"overlay hidden with its donor (fog of war or pooled) at {where}";
            if (best.BuildStart >= 0f) return $"overlay still being built at {where}";
            if (_now - best.Born < PhotoSettle) return $"overlay just made at {where}";
            if (best.State != Anim.Idle) return $"overlay not idle (state {best.State}, speed {best.Speed:0.0}) at {where}";
            if (best.Root != null && !OnScreen(best.Root.position)) return $"overlay idle but off the game camera's screen at {where}";
            return $"overlay ready at {where}, waiting for its turn";
        }

        /// <summary>The overlay of a pack model nearest to a map position: where it stands (world) and whether it is
        /// ready for its picture (finished, settled and idle). False when none is drawn.</summary>
        internal static bool Find(Pack p, string model, float x, float y, out Vector3 at, out bool ready)
        {
            at = default;
            ready = false;
            if (model == null) return false;
            Instance best = null;
            float bd = float.MaxValue;
            foreach (var i in Instances.Values)
            {
                if (i.Root == null || !i.Shown || i.Spec.Name != model || Packs.ForSlot(i.Slot) != p) continue;
                var q = i.Root.position;
                float d = (q.x - x) * (q.x - x) + (q.z + y) * (q.z + y);
                if (d < bd)
                {
                    bd = d;
                    best = i;
                }
            }

            if (best == null) return false;
            at = best.Root.position;
            ready = best.BuildStart < 0f && _now - best.Born >= PhotoSettle && best.State == Anim.Idle;
            return true;
        }

        /// <summary>
        /// Showcase: what became of the puppets of one roster entry, by the identifiers they carry. Tells a mapping
        /// fault (the puppet came, mapping.json gave it no model) from a puppet that never came (the game makes them
        /// only for what its camera shows).
        /// </summary>
        internal static string SeenReport(Pack p, string[] ids)
        {
            if (ids == null || ids.Length == 0) return "its puppet identifiers are not known";
            var parts = new List<string>();
            foreach (var id in ids)
            {
                if (!SeenIds.TryGetValue(p.Id + "/" + id, out var m))
                    parts.Add($"{id}: no puppet of it ever appeared{(p.Map.ModelNameFor(id) == null ? ", and mapping.json has no model for that identifier" : "")}");
                else if (m.Length == 0) parts.Add($"{id}: puppet appeared, NO model mapped to it (mapping fault: no key of mapping.json fits it, or the model is not built)");
                else parts.Add($"{id}: puppet appeared, drawn as {m}");
            }

            return "puppets [" + string.Join("; ", parts) + "]";
        }

        /// <summary>
        /// Census, at a picture: the donor effects PLAYING now ("photo effects" line): on the model in the picture,
        /// and counted over every overlay of its pack, so an effect seen in the picture can be named for
        /// pack.json "hideEffects" (the names are those of the "donor effects:" lines).
        /// </summary>
        static void NotePlayingEffects(Instance subject)
        {
            try
            {
                var own = DonorEffects.Playing(subject.Donor);
                var pack = Packs.ForSlot(subject.Slot);
                var count = new Dictionary<string, int>(StringComparer.Ordinal);
                int donors = 0, withAny = 0;
                foreach (var i in Instances.Values)
                {
                    if (Packs.ForSlot(i.Slot) != pack) continue;
                    var l = DonorEffects.Playing(i.Donor);
                    if (l == null) continue;
                    donors++;
                    if (l.Count > 0) withAny++;
                    foreach (var n in l)
                    {
                        count.TryGetValue(n, out var c);
                        count[n] = c + 1;
                    }
                }

                var parts = new List<string>();
                foreach (var kv in count) parts.Add($"{kv.Key} x{kv.Value}");
                parts.Sort(StringComparer.Ordinal);
                Plugin.Note($"photo effects: {subject.Key} ({subject.Id}) plays [{(own == null ? "no effect controller" : string.Join(", ", own))}]; " +
                            $"over the pack's {donors} donors with an effect controller ({withAny} playing something): [{string.Join(", ", parts)}]");
            }
            catch (Exception e)
            {
                Plugin.Note("photo effects: " + e.Message);
            }
        }

        /// <summary>Close-up pictures of overlays for checking (config PhotoEvery seconds, 0 = off).</summary>
        static void Photo()
        {
            // showcase: the tour has to go on when nothing is drawn (a camera sent to an empty place sees no model:
            // returning here left it standing there for the rest of the run)
            bool show = Gallery && SpawnTest.ShowcaseOn;
            // (not before the first model of the battle: PhotoFirst counts from there, as it always did)
            if (Plugin.PhotoEvery <= 0f || (Instances.Count == 0 && (!show || _nextPhoto < 0f))) return;
            if (_nextPhoto < 0f) _nextPhoto = _now + Plugin.PhotoFirst;
            if (_now < _nextPhoto || _photoN >= Plugin.PhotoMax) return;
            // showcase: a model is photographed as soon as it is ready, not on the next beat of a slow clock
            _nextPhoto = _now + (show ? ShowcaseLook : Plugin.PhotoEvery);
            // prefer the model with the fewest pictures so far
            Instance best = null;
            int bestN = int.MaxValue;
            var ready = new List<Instance>();
            foreach (var inst in Instances.Values)
            {
                if (!inst.Shown || inst.Holder == null) continue;
                // showcase: only the pack that is being shown
                if (SpawnTest.ShowcaseOn && Packs.ForSlot(inst.Slot)?.Id != SpawnTest.Showcase) continue;
                var key = PhotoKey(inst);
                Photographed.TryGetValue(key, out var n);
                if (Gallery)
                {
                    // gallery: fully spawned models only (a building grown to full height, an overlay that has had
                    // time to settle into its first pose), one picture per model, standing still when it can be had
                    if (inst.BuildStart >= 0f || _now - inst.Born < PhotoSettle) continue;
                    bool idle = inst.State == Anim.Idle;
                    if (n > 0)
                    {
                        // one more picture only to replace a moving one by an idle one
                        if (!idle || IdleShot.Contains(key) || Retaken.Contains(key)) continue;
                    }
                    else if (!idle)
                    {
                        // a model that will not stand still: taken as it is after MovePatience seconds
                        if (!MovingSince.TryGetValue(key, out var since)) MovingSince[key] = since = _now;
                        if (_now - since < MovePatience) continue;
                    }

                    ready.Add(inst);
                }

                // units before buildings: a unit can walk off or be pooled away, a building waits
                bool unit = !inst.Id.StartsWith("bdg_", StringComparison.Ordinal) && !inst.Id.StartsWith("tls_bdg_", StringComparison.Ordinal);
                int rank = n * 2 + (Gallery && !unit ? 1 : 0);
                // of two that are due alike, the one standing still
                if (rank < bestN || (rank == bestN && Gallery && best != null && best.State != Anim.Idle && inst.State == Anim.Idle))
                {
                    bestN = rank;
                    best = inst;
                }
            }

            if (best != null) bestN /= 2;
            // showcase: nothing ready in what the game's camera sees: take the camera to the next roster entry
            // without a picture, so the game makes its puppet (it only does for what is on screen). Not while an
            // overlay made in the last few seconds is still on screen: it will be ready for its picture shortly.
            if (show && (best == null || bestN > 0))
            {
                bool settling = false;
                foreach (var inst in Instances.Values)
                {
                    if (!inst.Shown || inst.Holder == null || inst.Root == null || _now - inst.Born >= PhotoGrace) continue;
                    if (Packs.ForSlot(inst.Slot)?.Id != SpawnTest.Showcase || Photographed.ContainsKey(PhotoKey(inst))) continue;
                    if (!OnScreen(inst.Root.position)) continue;
                    settling = true;
                    break;
                }

                // a second (idle) picture of a model that has one is taken on the way; it does not hold the tour up
                if (best == null && (settling || SpawnTest.Tour(_now))) return;
                if (best != null && !settling) SpawnTest.Tour(_now);
            }

            if (Gallery && best == null && Instances.Count > 0 && _now > _galleryDump)
            {
                _galleryDump = _now + 15f;
                var seen = new HashSet<string>();
                var sb = new System.Text.StringBuilder("gallery: waiting; not yet taken:");
                foreach (var inst in Instances.Values)
                    if (!Photographed.ContainsKey(PhotoKey(inst)) && seen.Add(PhotoKey(inst)))
                        sb.Append($" {inst.Spec.Name}(shown {inst.Shown}, holder {inst.Holder != null}, state {inst.State}, at {(inst.Root == null ? "-" : inst.Root.position.ToString("F0"))})");
                Plugin.Note(sb.ToString());
            }

            if (best == null) return;
            // of a squad, the member with the clearest view from the front (the first one found may stand at the back)
            float heading = 0f, pitch = 0f;
            int blocked = 0;
            string blockedBy = "";
            Vector3 target = default, camPos = default;
            int inside = 0;
            string detail = "";
            if (Gallery)
            {
                var key = PhotoKey(best);
                float bestScore = float.MaxValue;
                foreach (var c in ready)
                {
                    if (c.Root == null || PhotoKey(c) != key || (c.State == Anim.Idle) != (best.State == Anim.Idle)) continue;
                    float sc = Frame(c, out var tg, out var cp, out var hd, out var pt, out var bl, out var by, out var ins, out var dt2);
                    if (sc < bestScore)
                    {
                        bestScore = sc;
                        best = c;
                        target = tg;
                        camPos = cp;
                        heading = hd;
                        pitch = pt;
                        blocked = bl;
                        blockedBy = by;
                        inside = ins;
                        detail = dt2;
                    }
                }

                if (bestScore == float.MaxValue) Frame(best, out target, out camPos, out heading, out pitch, out blocked, out blockedBy, out inside, out detail);
                // every heading at every pitch has something between the camera and the model: said, so the picture
                // is not taken for a clear one
                if (blocked > 0)
                    Plugin.Note($"view blocked: {key} ({best.Id}) at map {best.Root.position.x:0},{-best.Root.position.z:0}: none of {PhotoHeadings.Length * PhotoPitches.Length} views is clear; " +
                                $"taken {heading:+0;-0;0} degrees off its front, pitched {pitch:0} down, with {blocked} in the line of sight ({blockedBy}{(blocked > 3 ? ", ..." : "")})");
                if (inside > 0)
                    Plugin.Note($"view blocked: {key} ({best.Id}) at map {best.Root.position.x:0},{-best.Root.position.z:0}: every one of {PhotoHeadings.Length * PhotoPitches.Length} camera places is inside something; {detail}");
                if (bestN > 0) Retaken.Add(key);
                if (best.State == Anim.Idle) IdleShot.Add(key);
                if (show) _nextPhoto = _now + Math.Min(Plugin.PhotoEvery, ShowcaseGap);
            }

            Photographed[PhotoKey(best)] = bestN + 1;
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
                    if (Plugin.PhotoNoBlur) SharpPhotoCamera(_camGo);
                }

                // the game camera's layers: helper meshes (InvisibleFloorHeight placeholders under Ork buildings) sit
                // on layers it never draws; with everything on they came out as white quads
                if (Camera.main != null) _cam.cullingMask = Camera.main.cullingMask;

                if (!Gallery)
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
                    OutlineOff.Render(cam);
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
                Plugin.Note($"photo {file} ({best.Id}, slot {best.Slot}, state {best.State}, at {target}, {Instances.Count} overlays, {Ghosts.Count} ghosts)" +
                            (Gallery ? $"; yaw {best.Spec.Yaw:0}, camera {heading:+0;-0;0} degrees off the model's front, pitched {pitch:0} down, {blocked} things in the line of sight{(blocked > 0 ? " (" + blockedBy + ")" : "")}, clip {(best.Clip == null ? "NONE (bind pose)" : best.Clip.Name)}; {detail}" : ""));
                if (Plugin.CensusOn) NotePlayingEffects(best);
            }
            catch (Exception e)
            {
                Plugin.Note("photo failed: " + e);
                Plugin.PhotoEvery = 0f;
            }
        }
    }
}
