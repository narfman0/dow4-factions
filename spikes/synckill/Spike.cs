using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using Assets.Code.Gameplay.CombatDirector;
using BepInEx;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using KingArt.combatdirectordata;
using UnityEngine;

namespace DoW4SyncSpike
{
    /// <summary>
    /// Probe for docs/sync-kills.md. Logs every action the Combat Director plays on a visible model: which clip, where the
    /// GameObject stands at its start and end, what the donor's exposed bones do meanwhile, and which clip the
    /// DoW4Factions overlay shows. deopt=1 also tries AnimatorUtility.DeoptimizeTransformHierarchy (native only, the managed
    /// class is stripped) on a throwaway copy and samples a kill clip on it. Off without BepInEx/syncspike/flags.txt.
    /// </summary>
    [BepInPlugin("narfman0.dow4.syncspike", "DoW4 Sync Spike", "0.0.1")]
    public sealed unsafe class Plugin : BasePlugin
    {
        // SyncPuppet._sharedState is at 0x48; PlayingAction (QueuedAction) sits at +0x100 in it, Progress at +0x1D0.
        // Read raw: the interop getter boxes and copies ~0x2E0 bytes with references in it on every call.
        const int Shared = 0x48, Act = Shared + 0x100, Prog = Shared + 0x1D0;

        static string _dir, _log;
        static readonly Dictionary<string, string> Flags = new Dictionary<string, string>();
        static bool On(string k) => Flags.TryGetValue(k, out var v) && v == "1";

        static void Note(string s)
        {
            try { File.AppendAllText(_log, $"{DateTime.Now:HH:mm:ss.fff} {s}\n"); } catch { }
        }

        public override void Load()
        {
            _dir = Path.Combine(Paths.BepInExRootPath, "syncspike");
            _log = Path.Combine(_dir, "spike.log");
            var f = Path.Combine(_dir, "flags.txt");
            if (!File.Exists(f)) return;
            foreach (var line in File.ReadAllLines(f))
            {
                int i = line.IndexOf('=');
                if (i > 0) Flags[line.Substring(0, i).Trim()] = line.Substring(i + 1).Trim();
            }

            try { File.Delete(_log); } catch { }
            Note("flags: " + string.Join(" ", Flags));
            var h = new Harmony("narfman0.dow4.syncspike");
            h.Patch(AccessTools.Method(typeof(SyncPuppet), "UpdateFrame"), postfix: new HarmonyMethod(typeof(Plugin), nameof(Frame)));
            Note("hooked SyncPuppet.UpdateFrame");
        }

        sealed class Seen
        {
            public int UId = -1;
            public string Name, Overlay = "";
            public float MaxBone;
            public Vector3 Root0, Bone0;
            public Transform Bone;
            public string BoneName;
        }

        static readonly Dictionary<IntPtr, Seen> All = new Dictionary<IntPtr, Seen>();
        static readonly Dictionary<string, int> Counts = new Dictionary<string, int>();
        static int _lines, _errors, _deopts;
        static float _nextSum, _first = -1f;

        public static void Frame(SyncPuppet __instance)
        {
            try { Look(__instance); }
            catch (Exception e) { if (_errors++ < 10) Note("frame: " + e); }
        }

        static void Look(SyncPuppet p)
        {
            byte* o = (byte*)p.Pointer;
            int id = *(int*)(o + Act);
            IntPtr bucket = *(IntPtr*)(o + Act + 8);
            int uid = *(int*)(o + Act + 16);
            var model = p._model;
            var root = model == null ? null : model.transform;
            if (!All.TryGetValue(p.Pointer, out var s)) All[p.Pointer] = s = new Seen();
            if (uid != s.UId)
            {
                if (s.Name != null && root != null && _lines < 6000)
                {
                    _lines++;
                    var d = root.position - s.Root0;
                    Note($"end   {s.Name} e{p.EntityId}: object moved {d.magnitude:0.00}, {s.BoneName} at most {s.MaxBone:0.00} from the object; overlay {s.Overlay}");
                }

                s.UId = uid;
                s.Name = null;
                s.Overlay = "";
                s.MaxBone = 0f;
                if (bucket == IntPtr.Zero || id < 0) return;
                var b = new ActionDataBucket(bucket);
                int type = (int)b.Type;
                if ((type & 568) == 0) return; // SyncParent, SyncChild, Coupled, Optional
                s.Name = b.Name[id];
                var die = b.CanDie[id];
                var key = s.Name + " " + die;
                Counts[key] = Counts.TryGetValue(key, out var n) ? n + 1 : 1;
                if (root == null || _lines >= 6000) return;
                s.Root0 = root.position;
                if (s.Bone == null || s.Bone.root != root.root) FindBone(s, root);
                float* sp = (float*)(o + Act + 0x18), ep = (float*)(o + Act + 0x24);
                _lines++;
                Note($"start {s.Name} e{p.EntityId} slot {(int)p.BattleSlotId} type {type} {die} {b.Duration[id]:0.00}s start {sp[0]:0.0},{sp[1]:0.0},{sp[2]:0} end {ep[0]:0.0},{ep[1]:0.0},{ep[2]:0} object {root.position.x:0.0},{root.position.z:0.0} yaw {root.eulerAngles.y:0} go {root.name} flags {(model.Animator == null ? "-" : "rm " + model.Animator.RootMotion)}");
                if (_first < 0f) _first = Time.unscaledTime;
                // late, so a native crash in it does not cost the rest of the log
                if (On("deopt") && _deopts < 3 && Time.unscaledTime > _first + 60f && die == CanDieType.Killing) Deopt(root, ActionDataBucket.GetAnimation(ActionId(o)), s.Name);
            }
            else if (s.Name != null && root != null && s.Bone != null)
            {
                var v = s.Bone.position - root.position;
                v.y = 0f;
                if (v.magnitude > s.MaxBone) s.MaxBone = v.magnitude;
                var ov = OverlayOf(root);
                if (ov != null && !s.Overlay.EndsWith(ov) && s.Overlay.Length < 160) s.Overlay += (s.Overlay.Length > 0 ? " > " : "") + ov;
            }

            if (Time.unscaledTime > _nextSum)
            {
                _nextSum = Time.unscaledTime + 30f;
                var l = new List<string>();
                int kills = 0, all = 0;
                foreach (var kv in Counts) { all += kv.Value; if (kv.Key.EndsWith("Killing")) { kills += kv.Value; l.Add(kv.Value + "x " + kv.Key); } }
                Note($"sum: {all} sync actions, {kills} kills: " + string.Join("; ", l));
            }
        }

        static ActionDataId ActionId(byte* o) => new ActionDataId(*(int*)(o + Act), new ActionDataBucket(*(IntPtr*)(o + Act + 8)));

        static void FindBone(Seen s, Transform root)
        {
            var names = new List<string>();
            s.Bone = null;
            foreach (var t in root.GetComponentsInChildren<Transform>(true))
            {
                var n = t.name;
                if (n.StartsWith("fac_") || t == root) continue;
                bool own = false;
                for (var q = t; q != null && q != root; q = q.parent) if (q.name.StartsWith("fac_")) { own = true; break; }
                if (own) continue;
                names.Add(n);
                if (s.Bone == null && (n == "att_R_hand" || n == "eff_R_hand" || n == "att_L_hand" || n == "eff_L_hand" || n.Contains("spine") || n.Contains("spline"))) s.Bone = t;
            }

            s.BoneName = s.Bone == null ? "(no bone)" : s.Bone.name;
            if (Once.Add(root.name)) Note($"exposed on {root.name}: {string.Join(" ", names)}");
        }

        static readonly HashSet<string> Once = new HashSet<string>();

        // ---- what does the pack plugin draw on this model? (its classes are internal: reflection)
        static IDictionaryLookup _ov;
        delegate object IDictionaryLookup(IntPtr p);
        static FieldInfo _state, _clip, _clipName;
        static bool _tried;

        static string OverlayOf(Transform root)
        {
            if (!_tried)
            {
                _tried = true;
                foreach (var a in AppDomain.CurrentDomain.GetAssemblies())
                {
                    if (a.GetName().Name != "DoW4Factions") continue;
                    var f = a.GetType("DoW4Factions.Overlay").GetField("Instances", BindingFlags.NonPublic | BindingFlags.Static);
                    var dict = (System.Collections.IDictionary)f.GetValue(null);
                    _ov = k => dict.Contains(k) ? dict[k] : null;
                    var it = a.GetType("DoW4Factions.Instance");
                    _state = it.GetField("State");
                    _clip = it.GetField("Clip");
                    _clipName = _clip.FieldType.GetField("Name");
                }

                Note("pack plugin " + (_ov == null ? "not there" : "found"));
            }

            if (_ov == null) return null;
            var inst = _ov(root.gameObject.Pointer);
            if (inst == null) return "none";
            var c = _clip.GetValue(inst);
            return _state.GetValue(inst) + "/" + (c == null ? "-" : _clipName?.GetValue(c));
        }

        // ---- full donor skeleton on a throwaway copy
        [UnmanagedFunctionPointer(CallingConvention.Cdecl)]
        delegate void DeoptFn(IntPtr go);

        static void Deopt(Transform root, AnimationClip clip, string name)
        {
            _deopts++;
            try
            {
                var fn = IL2CPP.ResolveICall<DeoptFn>("UnityEngine.AnimatorUtility::DeoptimizeTransformHierarchy_Injected");
                var park = new GameObject("syncspike_park");
                park.SetActive(false);
                var animator = root.GetComponentInChildren<Animator>(true);
                var copy = UnityEngine.Object.Instantiate(animator.gameObject, park.transform);
                foreach (var c in copy.GetComponentsInChildren<MonoBehaviour>(true)) UnityEngine.Object.DestroyImmediate(c);
                int before = copy.GetComponentsInChildren<Transform>(true).Length;
                fn(copy.GetComponent<Animator>().gameObject.m_CachedPtr);
                var ts = copy.GetComponentsInChildren<Transform>(true);
                Note($"deopt {copy.name}: {before} transforms before, {ts.Length} after");
                copy.transform.SetParent(null, false);
                copy.transform.SetPositionAndRotation(new Vector3(0f, -500f, 0f), Quaternion.identity);
                foreach (var r in copy.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
                copy.SetActive(true);
                foreach (var t in new[] { 0f, clip.length * 0.5f, clip.length })
                {
                    clip.SampleAnimation(copy, t);
                    var line = $"  {name} at {t:0.00}s:";
                    foreach (var x in ts)
                        if (x.name == "ROOT" || x.name == "Hip_JNT" || x.name == "head_JNT" || x.name == "R_hand_JNT")
                        {
                            var q = copy.transform.InverseTransformPoint(x.position);
                            line += $" {x.name} {q.x:0.00},{q.y:0.00},{q.z:0.00}";
                        }

                    Note(line);
                }

                UnityEngine.Object.Destroy(copy);
                UnityEngine.Object.Destroy(park);
            }
            catch (Exception e) { Note("deopt failed: " + e); }
        }
    }
}
