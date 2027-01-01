using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using UnityEngine;
using UnityEngine.Rendering;

namespace DoW4Factions
{
    /// <summary>
    /// Test ([Test] BuildingLook, order "buildings"): what the packs' buildings cost a frame (docs/building-performance.md). The same standing buildings are
    /// drawn in another way from one moment to the next, so that one launch compares all ways over the same ground. Words, any number of them, each
    /// order starting from how the plugin draws buildings when this is off:
    ///   now                     as the plugin draws them
    ///   hidden                  our models not drawn (the donor stays hidden too)        stock      the donor's own look instead of our models
    ///   plain                   a plain renderer for models with one joint               plainall   for all of them, in their rest pose (the most it could save)
    ///   onscreen                no skinning and no bounds for models nobody sees (updateWhenOffscreen off, a fixed box round the model)
    ///   noshadow                they cast none                                           thinshadow=v   the shadow is cast by the model's variant v
    ///   variant=v               the model file [name]~v.tyrm in place of [name].tyrm, where there is one
    ///   lodgroup=v1@m1,v2@m2    UnityEngine.LODGroup: variant v1 from m1 metres away, v2 from m2
    ///   lodswap=v1@m1,v2@m2     the same by changing the mesh in the plugin
    ///   nodonor                 the hidden donor's renderers and animators switched off altogether       nolights   the donor's lamps off
    ///   still                   our models are not posed any more
    /// Order "perf name seconds" measures like "frames" and adds the processor's and the graphics card's share and what was drawn.
    /// </summary>
    internal static class BuildPerf
    {
        static bool _on, _hidden, _plain, _plainAll, _noDonor, _noLights, _census;
        internal static bool Stock, Still, Changed;
        internal static bool NoDonor => _noDonor;
        static bool _offscreen = true;
        static string _shadow = "", _variant = "", _lod = "";
        static readonly List<(string v, float from)> Levels = new List<(string, float)>();

        internal static void Set(string words)
        {
            _hidden = _plain = _plainAll = _noDonor = _noLights = Stock = Still = false;
            _offscreen = true;
            _shadow = _variant = _lod = "";
            Levels.Clear();
            foreach (var word in words.Split(new[] { ' ', '+' }, StringSplitOptions.RemoveEmptyEntries))
            {
                int eq = word.IndexOf('=');
                string k = eq < 0 ? word : word.Substring(0, eq), v = eq < 0 ? "" : word.Substring(eq + 1);
                switch (k)
                {
                    case "now": break;
                    case "hidden": _hidden = true; break;
                    case "stock": Stock = true; break;
                    case "plain": _plain = true; break;
                    case "plainall": _plain = _plainAll = true; break;
                    case "onscreen": _offscreen = false; break;
                    case "noshadow": _shadow = "off"; break;
                    case "thinshadow": _shadow = v; break;
                    case "variant": _variant = v; break;
                    case "nodonor": _noDonor = true; break;
                    case "nolights": _noLights = true; break;
                    case "still": Still = true; break;
                    case "lodgroup":
                    case "lodswap":
                        _lod = k;
                        foreach (var l in v.Split(',')) Levels.Add((l.Split('@')[0], float.Parse(l.Split('@')[1], CultureInfo.InvariantCulture)));
                        break;
                    default: Plugin.Note("buildings: no such word: " + word); break;
                }
            }

            _on = words.Trim().Length > 0 && words.Trim() != "now";
            Changed = true; // Overlay.Tick makes the buildings anew
            Plugin.Note("buildings: " + words);
        }

        // ---------- the models ----------

        static readonly Dictionary<string, TyrModel> Variants = new Dictionary<string, TyrModel>(StringComparer.Ordinal);

        /// <summary>A model's variant, null when it has none. One without pictures of its own takes those of the model.</summary>
        static TyrModel VariantOf(TyrModel m, string v)
        {
            if (v.Length == 0) return null;
            var path = Path.Combine(Path.GetDirectoryName(m.FilePath), m.Name + "~" + v + ".tyrm");
            if (!Variants.TryGetValue(path, out var x))
            {
                try
                {
                    if (File.Exists(path))
                    {
                        x = TyrModel.Load(path);
                        x.Build();
                        int t = 0, t0 = 0;
                        foreach (var s in x.Subs) t += s.idx.Length / 3;
                        foreach (var s in m.Subs) t0 += s.idx.Length / 3;
                        Plugin.Note($"buildings: variant {x.Name}: {t} triangles of {t0}, {x.Pos.Length} points of {m.Pos.Length}, {x.Textures.Count} pictures of its own");
                    }
                }
                catch (Exception e)
                {
                    x = null;
                    Plugin.Note("buildings: variant " + path + ": " + e.Message);
                }

                Variants[path] = x;
            }

            return x;
        }

        internal static TyrModel ModelFor(TyrModel m, string id) => !_on || _variant.Length == 0 || !IsBuilding(id) ? m : VariantOf(m, _variant) ?? m;

        static bool IsBuilding(string id) => id != null && id.StartsWith("bdg_", StringComparison.Ordinal);

        static readonly Dictionary<IntPtr, Mesh> Baked = new Dictionary<IntPtr, Mesh>();

        static SkinnedMeshRenderer Twin(Instance inst, string name, Mesh mesh, ShadowCastingMode shadows)
        {
            var of = inst.Smr;
            var go = new GameObject(name) { layer = of.gameObject.layer };
            go.transform.SetParent(of.transform.parent, false);
            var r = go.AddComponent<SkinnedMeshRenderer>();
            r.sharedMesh = mesh;
            r.sharedMaterials = of.sharedMaterials;
            r.bones = inst.Joints;
            r.rootBone = of.rootBone;
            r.updateWhenOffscreen = of.updateWhenOffscreen;
            if (!_offscreen) r.localBounds = of.localBounds;
            r.shadowCastingMode = shadows;
            r.receiveShadows = true;
            r.renderingLayerMask = of.renderingLayerMask;
            return r;
        }

        /// <summary>Called at the end of Overlay.Skin for every building.</summary>
        internal static void Dress(Instance inst)
        {
            if (!_on || !IsBuilding(inst.Id)) return;
            try
            {
                var smr = inst.Smr;
                var m = inst.M;
                if (!ReferenceEquals(m, inst.Spec.Model) && m.Textures.Count == 0)
                {
                    inst.Spec.Model.UseUnitShader(inst.Donor);
                    smr.sharedMaterials = Paint.For(inst.Spec, Packs.ForSlot(inst.Slot), inst.Slot) ?? inst.Spec.Model.Materials;
                }

                if (!_offscreen)
                {
                    smr.updateWhenOffscreen = false;
                    smr.localBounds = Box(m);
                }

                if (_shadow == "off") smr.shadowCastingMode = ShadowCastingMode.Off;
                else if (_shadow.Length > 0 && VariantOf(inst.Spec.Model, _shadow) is { } thin)
                {
                    smr.shadowCastingMode = ShadowCastingMode.Off;
                    Twin(inst, "fac_skin_shadow", thin.Mesh, ShadowCastingMode.ShadowsOnly);
                }

                if (_lod == "lodgroup")
                {
                    var g = inst.Holder.AddComponent<LODGroup>();
                    var lods = new Il2CppReferenceArray<LOD>(Levels.Count + 1);
                    float size = m.Height; // the group's size is that of its box: set below
                    var box = Box(m);
                    size = Math.Max(box.size.x, Math.Max(box.size.y, box.size.z));
                    float world = size * inst.Holder.transform.lossyScale.y, tan = (float)Math.Tan((Camera.main?.fieldOfView ?? 30f) * Math.PI / 360.0);
                    float At(float metres) => world / (2f * metres * tan) * QualitySettings.lodBias;
                    for (int i = 0; i <= Levels.Count; i++)
                    {
                        var v = i == 0 ? null : VariantOf(inst.Spec.Model, Levels[i - 1].v);
                        Renderer r = i == 0 ? smr : Twin(inst, "fac_skin_lod" + i, (v ?? m).Mesh, ShadowCastingMode.On);
                        lods[i] = new LOD { screenRelativeTransitionHeight = i < Levels.Count ? At(Levels[i].from) : 0.0001f, renderers = new Il2CppReferenceArray<Renderer>(new[] { r }) };
                    }

                    g.SetLODs(lods);
                    g.localReferencePoint = box.center;
                    g.size = size;
                }

                if (_plain && (m.JointCount == 1 || _plainAll))
                {
                    var go = new GameObject("fac_skin_plain") { layer = smr.gameObject.layer };
                    Mesh mesh;
                    if (m.JointCount == 1)
                    {
                        // the joint moves it; what skinning would do to the points before that is the same for all of them
                        mesh = m.Mesh;
                        go.transform.SetParent(inst.Joints[0], false);
                        var b = m.Bindposes[0];
                        go.transform.localPosition = new Vector3(b.m03, b.m13, b.m23);
                        go.transform.localRotation = b.rotation;
                        go.transform.localScale = b.lossyScale;
                    }
                    else
                    {
                        if (!Baked.TryGetValue(m.Mesh.Pointer, out mesh))
                        {
                            mesh = new Mesh { name = m.Mesh.name + "_still", hideFlags = HideFlags.DontUnloadUnusedAsset };
                            smr.BakeMesh(mesh, true);
                            Baked[m.Mesh.Pointer] = mesh;
                        }

                        go.transform.SetParent(smr.transform, false);
                    }

                    go.AddComponent<MeshFilter>().sharedMesh = mesh;
                    var r = go.AddComponent<MeshRenderer>();
                    r.sharedMaterials = smr.sharedMaterials;
                    r.shadowCastingMode = smr.shadowCastingMode;
                    r.receiveShadows = true;
                    r.renderingLayerMask = smr.renderingLayerMask;
                    smr.enabled = false;
                }

                if (_hidden)
                    foreach (var r in inst.Holder.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            }
            catch (Exception e)
            {
                Plugin.Note($"buildings: {inst.Spec.Name}: {e}");
            }
        }

        /// <summary>The model's box in its rest pose, with room for doors, guns and turning parts.</summary>
        static Bounds Box(TyrModel m)
        {
            var b = new Bounds((m.BMin + m.BMax) * 0.5f, m.BMax - m.BMin);
            b.Expand(0.3f * Math.Max(b.size.x, Math.Max(b.size.y, b.size.z)));
            return b;
        }

        /// <summary>After HideDonor: what of the hidden donor is switched off besides its picture.</summary>
        internal static void Donor(Instance inst)
        {
            if (!_on || !IsBuilding(inst.Id)) return;
            if (_noDonor)
            {
                foreach (var r in inst.Hidden) if (r != null && r.enabled) { r.enabled = false; Off.Add(r); }
                foreach (var a in inst.Root.GetComponentsInChildren<Animator>(true)) if (a != null && a.enabled) { a.enabled = false; OffB.Add(a); }
            }

            if (_noLights)
                foreach (var l in inst.Root.GetComponentsInChildren<Light>(true)) if (l != null && l.enabled) { l.enabled = false; OffB.Add(l); }
        }

        static readonly List<Renderer> Off = new List<Renderer>();
        static readonly List<Behaviour> OffB = new List<Behaviour>();

        /// <summary>Before the buildings are made anew: the donors get back what was switched off.</summary>
        internal static void GiveBack()
        {
            foreach (var r in Off) if (r != null) r.enabled = true;
            foreach (var b in OffB) if (b != null) b.enabled = true;
            Off.Clear();
            OffB.Clear();
        }

        // ---------- every frame ----------

        static readonly Dictionary<IntPtr, int> LevelOf = new Dictionary<IntPtr, int>();

        internal static void Tick()
        {
            if (_lod == "lodswap")
            {
                var cam = Camera.main;
                if (cam != null)
                {
                    var at = cam.transform.position;
                    foreach (var i in Overlay.All)
                    {
                        if (i.Smr == null || !IsBuilding(i.Id)) continue;
                        float d = Vector3.Distance(at, i.Root.position);
                        int l = 0;
                        while (l < Levels.Count && d >= Levels[l].from) l++;
                        if (LevelOf.TryGetValue(i.SmrPtr, out int was) && was == l) continue;
                        LevelOf[i.SmrPtr] = l;
                        i.Smr.sharedMesh = l == 0 ? i.M.Mesh : (VariantOf(i.Spec.Model, Levels[l - 1].v) ?? i.M).Mesh;
                    }
                }
            }
            else if (LevelOf.Count > 0) LevelOf.Clear();

            Sample();
        }

        // ---------- measuring ----------

        static readonly (string stat, Unity.Profiling.ProfilerCategory cat, string label)[] Stats =
        {
            ("Triangles Count", Unity.Profiling.ProfilerCategory.Render, "triangles"), ("Vertices Count", Unity.Profiling.ProfilerCategory.Render, "points"),
            ("Draw Calls Count", Unity.Profiling.ProfilerCategory.Render, "draws"), ("SetPass Calls Count", Unity.Profiling.ProfilerCategory.Render, "passes"),
            ("Shadow Casters Count", Unity.Profiling.ProfilerCategory.Render, "casters"), ("Visible Skinned Meshes Count", Unity.Profiling.ProfilerCategory.Render, "skinned"),
            ("CPU Main Thread Frame Time", Unity.Profiling.ProfilerCategory.Render, "main_ns"), ("CPU Render Thread Frame Time", Unity.Profiling.ProfilerCategory.Render, "render_ns"),
            ("GPU Frame Time", Unity.Profiling.ProfilerCategory.Render, "gpu_ns"), ("Gfx Used Memory", Unity.Profiling.ProfilerCategory.Memory, "gfx_bytes"),
        };

        static Unity.Profiling.ProfilerRecorder[] _rec;
        static double[] _sum;
        static int[] _count;
        static readonly List<double>[] Times = { new List<double>(), new List<double>(), new List<double>(), new List<double>() }; // main, wait, render, gpu
        static Il2CppStructArray<FrameTiming> _ft;
        static string _name;
        static float _from, _until;
        static int _frame0;
        static bool _started, _timing = true;

        internal static void Measure(string name, float seconds)
        {
            Smoke.Frames(name, seconds);
            _name = name;
            _from = Time.unscaledTime + 3f;
            _until = _from + seconds;
            _started = false;
            if (!_census) Census();
        }

        static void Sample()
        {
            if (_name == null || Time.unscaledTime < _from) return;
            try
            {
                if (!_started)
                {
                    _started = true;
                    _frame0 = Time.frameCount;
                    foreach (var l in Times) l.Clear();
                    _sum = new double[Stats.Length];
                    _count = new int[Stats.Length];
                    Overlay.ProfReport(1); // (empties it)
                    if (_rec == null)
                    {
                        _rec = new Unity.Profiling.ProfilerRecorder[Stats.Length];
                        for (int i = 0; i < Stats.Length; i++)
                        {
                            try { _rec[i] = Unity.Profiling.ProfilerRecorder.StartNew(Stats[i].cat, Stats[i].stat); }
                            catch (Exception e) { Plugin.Note($"perf: no counter {Stats[i].stat}: {e.Message}"); }
                        }

                        try { Plugin.Note($"perf: frame timing {(FrameTimingManager.IsFeatureEnabled() ? "on" : "off")} in this build, {SystemInfo.graphicsDeviceName}, {SystemInfo.graphicsDeviceType}, {Screen.width}x{Screen.height}, vsync {QualitySettings.vSyncCount}, cap {Application.targetFrameRate}, lod bias {QualitySettings.lodBias}, quality {QualitySettings.names[QualitySettings.GetQualityLevel()]}"); }
                        catch (Exception e) { Plugin.Note("perf: " + e.Message); }
                    }
                }

                if (_timing)
                {
                    try
                    {
                        _ft ??= new Il2CppStructArray<FrameTiming>(1);
                        FrameTimingManager.CaptureFrameTimings();
                        if (FrameTimingManager.GetLatestTimings(1, _ft) > 0)
                        {
                            var f = _ft[0];
                            Times[0].Add(f.cpuMainThreadFrameTime);
                            Times[1].Add(f.cpuMainThreadPresentWaitTime);
                            Times[2].Add(f.cpuRenderThreadFrameTime);
                            Times[3].Add(f.gpuFrameTime);
                        }
                    }
                    catch (Exception e)
                    {
                        _timing = false;
                        Plugin.Note("perf: no frame timing: " + e.Message);
                    }
                }

                for (int i = 0; i < Stats.Length; i++)
                {
                    try
                    {
                        if (!_rec[i].Valid) continue;
                        long v = _rec[i].LastValue;
                        if (v <= 0) continue;
                        _sum[i] += v;
                        _count[i]++;
                    }
                    catch
                    {
                    }
                }

                if (Time.unscaledTime < _until) return;
                int frames = Math.Max(1, Time.frameCount - _frame0), seen = 0, drawn = 0, parked = 0;
                foreach (var i in Overlay.Drawn)
                {
                    if (!IsBuilding(i.Id)) continue;
                    if (i.Parked) { parked++; continue; }
                    drawn++;
                    if (i.Smr != null && i.Smr.isVisible) seen++;
                }

                var b = new StringBuilder();
                string[] t = { "main", "wait", "render", "gpu" };
                for (int i = 0; i < 4; i++) b.Append(string.Create(CultureInfo.InvariantCulture, $" {t[i]} {Mid(Times[i]):0.000}"));
                for (int i = 0; i < Stats.Length; i++) if (_count[i] > 0) b.Append(string.Create(CultureInfo.InvariantCulture, $" {Stats[i].label} {_sum[i] / _count[i]:0}"));
                Plugin.Note($"perf {_name}:{b} | buildings of ours {drawn}, on screen {seen}, switched off by the game {parked} | overlay ms a frame: {Overlay.ProfReport(frames)}");
                _name = null;
            }
            catch (Exception e)
            {
                Plugin.Note("perf: " + e);
                _name = null;
            }
        }

        static double Mid(List<double> l)
        {
            if (l.Count == 0) return 0;
            l.Sort();
            return l[l.Count / 2];
        }

        /// <summary>What the hidden donors still have in the scene, once.</summary>
        static void Census()
        {
            _census = true;
            try
            {
                int n = 0, rs = 0, on = 0, an = 0, li = 0, sh = 0, ve = 0, ps = 0, lg = 0;
                foreach (var i in Overlay.All)
                {
                    if (!IsBuilding(i.Id)) continue;
                    n++;
                    foreach (var r in i.Hidden) if (r != null) { rs++; if (r.enabled && r.gameObject.activeInHierarchy) on++; }
                    foreach (var a in i.Root.GetComponentsInChildren<Animator>(false)) if (a.enabled) an++;
                    foreach (var l in i.Root.GetComponentsInChildren<Light>(false)) if (l.enabled) { li++; if (l.shadows != LightShadows.None) sh++; }
                    foreach (var v in i.Root.GetComponentsInChildren<UnityEngine.VFX.VisualEffect>(false)) if (v.enabled) ve++;
                    foreach (var p in i.Root.GetComponentsInChildren<ParticleSystem>(false)) if (p.isPlaying) ps++;
                    lg += i.Root.GetComponentsInChildren<LODGroup>(false).Length;
                }

                if (n == 0) { _census = false; return; }
                Plugin.Note($"buildings: under {n} models the donors still have {rs} hidden renderers ({on} switched on), {an} animators, {li} lamps ({sh} with shadows), {ve} effect graphs, {ps} particle systems, {lg} LOD groups");
            }
            catch (Exception e)
            {
                Plugin.Note("buildings: census: " + e.Message);
            }
        }
    }
}
