using System;
using System.Collections.Generic;
using System.Linq;
using Assets.Code.Configs;
using Assets.Code.Gameplay.Puppet;
using KingArt.Data;
using UnityEngine;
using UnityEngine.AddressableAssets;

namespace DoW4Factions
{
    /// <summary>
    /// [Test] RealModel=&lt;texts in a model id, with commas between&gt;: trial, in no released pack (docs/native-faction.md, section 4c). The copies of the donor's ModelData whose
    /// id holds the text point to a prefab, clips and a corpse in a content folder of ours (Addressables/RealModel, spikes/real-model/build.py)
    /// instead of the donor's. The game then makes, draws, animates, hides and removes the model by itself; no overlay is made for it.
    /// </summary>
    internal static class RealModel
    {
        internal static string Wanted = "";
        internal static readonly Dictionary<int, string> Schemes = new Dictionary<int, string>();
        internal static readonly List<string> Made = new List<string>();

        /// <summary>The key of an asset in our catalog, as build.py makes it.</summary>
        static string Key(string name)
        {
            using var md5 = System.Security.Cryptography.MD5.Create();
            return BitConverter.ToString(md5.ComputeHash(System.Text.Encoding.ASCII.GetBytes("dow4-real-model/" + name))).Replace("-", "").ToLowerInvariant();
        }

        internal static bool Is(string id) => Wanted.Length > 0 && id != null && Wanted.Split(',').Any(w => id.IndexOf(w.Trim(), StringComparison.OrdinalIgnoreCase) >= 0);

        static int _n;

        /// <summary>
        /// Which of our assets stands for one of the donor's, by the place it is named at. Never nothing: the game's CombatLayer and WalkCycle take
        /// the length of every clip the donor has, a melee unit's RangedAttack too, and a missing one ends the model without a line in the log.
        /// </summary>
        static string Clip(string path)
        {
            _n++;
            if (path.Contains(".Corpse")) return "lying/die_normal_b";
            if (path.Contains(".Movement")) return path.Contains("Stopping") || path.Contains(".Turn") ? "clip/pause" : "clip/run";
            if (path.Contains("MeleeAttack")) return path.Contains("Left") ? "clip/melee_attack_01" : "clip/melee_attack_02";
            if (path.Contains(".Combat.") || path.Contains(".Reactions") || path.Contains("Into") || path.Contains("CombatTurn") || path.Contains("Aim")) return "clip/pause";
            return "clip/idle_stand_0" + (1 + _n % 3);
        }

        /// <summary>Once per pack, when its copies are registered and before the battle makes its pools.</summary>
        internal static void Apply(Pack pack)
        {
            if (Wanted.Length == 0) return;
            foreach (var kv in ModelData.DataByName)
            {
                var id = kv.Key;
                if (!Is(id) || id.IndexOf(pack.Infix, StringComparison.Ordinal) < 0 || Made.Contains(id)) continue;
                try
                {
                    One(kv.Value, id);
                    Made.Add(id);
                }
                catch (Exception e)
                {
                    Plugin.Note($"real model: {id} FAILED: {e}");
                }
            }

            if (Made.Count > 0) Census();
            if (Made.Count == 0) Plugin.Note($"real model: no model id of {pack.Id} holds '{Wanted}'");
        }

        static int Swap(Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase root, string at, Func<string, string> rule)
        {
            string last = "";
            var v = new Graph.Visitor { Seen = (p, _) => last = p };
            v.Text = s =>
            {
                if (s.Length == 0 || !last.EndsWith("m_AssetGUID", StringComparison.Ordinal)) return s;
                var n = rule(last);
                return n == null ? s : n.Length == 0 ? "" : Key(n);
            };
            Graph.Walk(root, v, at);
            return v.Changed;
        }

        static void One(ModelData m, string id)
        {
            m.PuppetPrefab = new AssetReferenceGameObject(Key("prefab"));
            m.PuppetPrefabVariants = new();
            m.Bones.BodyHitZone = "spline03_JNT";
            int clips = Swap(m.Animations, "", Clip);
            var mv = m.Animations.Movement;
            string speeds = $"{mv.Run.Speed}/{mv.Charge.Speed}/{mv.Combat.Speed}";
            foreach (var p in new[] { "Run", "Charge", "Combat", "Retreat" })
            {
                var pi = typeof(MotionData).GetProperty(p);
                var w = (WalkCycleData)pi.GetValue(mv);
                w.Speed = 3.85f;
                pi.SetValue(mv, w);
            }

            string mask = "no mask";
            try
            {
                var h = Addressables.LoadAssetAsync<AvatarMask>(Key("mask"));
                var a = h.WaitForCompletion();
                if (a != null)
                {
                    m.Animations.Combat.UpperBodyMask = a;
                    mask = a.name;
                }
            }
            catch (Exception e)
            {
                mask = "mask failed: " + e.Message;
            }

            // CombatDirectorConfig stays the donor's: the simulation pairs fighters by their tags whatever is set here, and a model without the donor's moves ends the battle
            int dead = 0;
            var own = new Dictionary<IntPtr, AnimatedCorpseData>();
            foreach (var c in m.Corpses)
            {
                if (c?.CorpseData == null) continue;
                if (!own.TryGetValue(c.CorpseData.Pointer, out var d))
                {
                    own[c.CorpseData.Pointer] = d = (AnimatedCorpseData)Graph.Runtime(UnityEngine.Object.Instantiate(c.CorpseData));
                    d.hideFlags = HideFlags.DontUnloadUnusedAsset;
                    d.CorpsePrefab = new AssetReferenceGameObject(Key("corpse"));
                    d.CorpsePrefabVariants?.Clear();
                    for (int i = 0; i < d.KillReactions.Count; i++)
                    {
                        var k = d.KillReactions[i];
                        var die = k.Direction > 135f && k.Direction < 225f ? "die_normal_b" : k.Direction > 45f && k.Direction < 315f ? "die_normal_l" : "die_normal_f";
                        // the keys are changed inside the references (they came along with the copy): putting a struct with references back into an
                        // Il2Cpp list writes it 16 bytes off, Corpse then holds Landing and the game dies at the first body
                        k.Flight.m_AssetGUID = Key("clip/" + die);
                        k.Landing.m_AssetGUID = Key("clip/" + die + "_lie");
                        k.Corpse.m_AssetGUID = Key("lying/" + die);
                        dead++;
                    }
                }

                c.CorpseData = d;
                c.AdditionalCorpseDebris?.Clear();
            }

            Plugin.Note($"real model: {id}: prefab {Key("prefab")}, {clips} clips, speeds were {speeds}, {mask}, {own.Count} corpse sets with {dead} ways to fall");
        }

        static readonly HashSet<(IntPtr, bool)> InPair = new HashSet<(IntPtr, bool)>();
        static float _pairFilm = -99f;
        static int _pairFilms;

        /// <summary>A model of ours in one of the game's paired moves (SyncPuppet.UpdateFrame, every frame): noted once, the first four filmed for 4 s.</summary>
        internal static void Paired(IntPtr puppet, GameObject go, bool corpse)
        {
            if (!go.name.StartsWith("hormagaunt", StringComparison.Ordinal) || !InPair.Add((puppet, corpse))) return;
            var at = go.transform.position;
            Plugin.Note($"real model: paired move {InPair.Count}: {go.name}, corpse {corpse}, at {at.x:0.0} {-at.z:0.0}");
            if (_pairFilms >= 4 || Time.time - _pairFilm < 5f) return;
            _pairFilm = Time.time;
            StageFilm.Start("pair" + ++_pairFilms, 4f, -1, -1, at.x, -at.z, 6f, 4f, 60f, 0.7f);
        }

        static string R(Renderer r)
        {
            var sk = r.TryCast<SkinnedMeshRenderer>();
            var mesh = sk != null ? sk.sharedMesh : r.GetComponent<MeshFilter>()?.sharedMesh;
            var mt = r.sharedMaterial;
            string tex = mt == null ? "" : string.Join(",", new[] { "_BaseColorMap", "_MaskMap", "_NormalMap" }.Select(k => mt.HasProperty(k) ? mt.GetTexture(k)?.name + "" : "-"));
            return $"{r.name} on {r.enabled} active {r.gameObject.activeInHierarchy} off {r.forceRenderingOff} seen {r.isVisible} layers {r.renderingLayerMask} box {r.bounds.center.ToString("F1")} {r.bounds.size.ToString("F1")}, mesh {(mesh == null ? "NONE" : mesh.name + " " + mesh.vertexCount + " verts " + mesh.bindposeCount + " bones")}, material {(mt == null ? "NONE" : mt.name + " / " + mt.shader?.name + " " + mt.shader?.isSupported + " [" + tex + "]")}";
        }

        static string A(Animator a) => a == null ? "no animator" : $"avatar {a.avatar?.name} valid {a.avatar?.isValid} human {a.avatar?.isHuman}, on {a.enabled}, bound {a.hasBoundPlayables}, optimised {!a.hasTransformHierarchy}, culling {a.cullingMode}";

        /// <summary>Everything of the content folder loaded by itself, before the game uses it.</summary>
        internal static void Census()
        {
            void Try(string what, Func<string> f)
            {
                string r;
                try { r = f(); } catch (Exception e) { r = "FAILED " + e.Message; }
                Plugin.Note($"real model: {what}: {r}");
            }

            T Load<T>(string k) where T : UnityEngine.Object => Addressables.LoadAssetAsync<T>(Key(k)).WaitForCompletion();
            foreach (var k in new[] { "prefab", "corpse", "lod/near", "lod/far", "lying/die_normal_b" })
                Try(k, () =>
                {
                    var g = Load<GameObject>(k);
                    return g == null ? "NOT LOADED" : g.name + ": " + string.Join(" ", g.GetComponents<Component>().Select(c => c == null ? "?" : c.GetIl2CppType().Name)) + "; " + A(g.GetComponent<Animator>()) + "; " +
                        string.Join("; ", g.GetComponentsInChildren<Renderer>(true).Select(R));
                });
            foreach (var k in new[] { "clip/run", "clip/idle_stand_01", "clip/die_normal_b", "clip/pause" })
                Try(k, () =>
                {
                    var c = Load<AnimationClip>(k);
                    return c == null ? "NOT LOADED" : $"{c.name} {c.length:F2} s, {c.frameRate} fps, loop {c.isLooping}, legacy {c.legacy}, empty {c.empty}, root {c.hasRootCurves} {c.hasMotionCurves}";
                });
            foreach (var k in new[] { "painter/near", "painter/far" })
                Try(k, () =>
                {
                    var d = Load<KingArt.Dow.ArmyPainter.ArmyPainterModelData>(k);
                    return d == null ? "NOT LOADED" : $"{d.name}: {d._material?.name} {d._material?.shader?.name} mesh {d._mesh?.name} {d._mesh?.subMeshCount}, library {d._library?.m_AssetGUID}";
                });
            Try("body", () =>
            {
                // does the skeleton move the mesh: one copy, one clip, one look
                var g = UnityEngine.Object.Instantiate(Load<GameObject>("prefab"));
                var an = g.GetComponent<Animator>();
                var gr = UnityEngine.Playables.PlayableGraph.Create("realmodel");
                var o = UnityEngine.Animations.AnimationPlayableOutput.Create(gr, "o", an);
                var c = UnityEngine.Animations.AnimationClipPlayable.Create(gr, Load<AnimationClip>("clip/run"));
                UnityEngine.Playables.PlayableOutputExtensions.SetSourcePlayable(o, c);
                string r = "";
                foreach (var t in new[] { 0.0, 0.3 })
                {
                    UnityEngine.Playables.PlayableExtensions.SetTime(c, t);
                    gr.Evaluate(0f);
                    r += $" at {t}: " + string.Join(" ", new[] { "root_JNT", "att_L_hand", "spline03_JNT" }.Select(n => n + g.transform.Find(n)?.position.ToString("F2")));
                }

                gr.Destroy();
                UnityEngine.Object.Destroy(g);
                return r;
            });
        }

        static readonly List<(float at, GameObject go)> Watch = new List<(float, GameObject)>();
        static int _told;

        /// <summary>A pooled object went to an entity: looked at again a little later.</summary>
        internal static void Ready(GameObject go)
        {
            if (Wanted.Length == 0 || go == null) return;
            if (Names.Add(go.name) && Names.Count < 60) Plugin.Note("real model: pool hands out " + go.name);
            if (_told >= 20 || !go.name.StartsWith("hormagaunt", StringComparison.Ordinal)) return;
            _told++;
            foreach (var d in new[] { 0.5f, 22f }) Watch.Add((Time.time + d, go));
        }

        static readonly HashSet<string> Names = new HashSet<string>();
        internal static void Tick()
        {
            if (Wanted.Length == 0) return;
            for (int i = Watch.Count - 1; i >= 0; i--)
            {
                if (Time.time < Watch[i].at) continue;
                var go = Watch[i].go;
                Watch.RemoveAt(i);
                try
                {
                    if (go == null) { Plugin.Note("real model: seen object is gone"); continue; }
                    Plugin.Note($"real model: seen {go.name} at {go.transform.position.ToString("F1")} active {go.activeInHierarchy}, hand {go.transform.Find("att_L_hand")?.localPosition.ToString("F2")}: {A(go.GetComponent<Animator>())}; " +
                        string.Join("; ", go.GetComponentsInChildren<Renderer>(true).Select(R)));
                }
                catch (Exception e)
                {
                    Plugin.Note("real model: look failed: " + e.Message);
                }
            }
        }
    }
}
