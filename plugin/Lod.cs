using System;
using System.Collections.Generic;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using UnityEngine;
using UnityEngine.Rendering;

namespace DoW4Factions
{
    /// <summary>
    /// Thinner meshes for a pack model that is small on the screen, for any Instance, building or unit (docs/building-performance.md, "LODs"). Nothing uses it in
    /// the game yet but the test orders of BuildPerf. Two ways, both keep the one set of joints that the overlay poses:
    ///   Group   Unity's LODGroup: a renderer for every level, the engine picks by the size on the screen, zoom included, without any work of ours a frame
    ///   Swap    one renderer whose mesh is changed by distance; has to be called every frame (or a few times a second)
    /// A level's mesh has to have the model's joints in the same order and its picture layout (tools/thin_tyrm.py makes such ones).
    /// </summary>
    internal static class Lod
    {
        /// <summary>A second skin on the joints of an overlay: another level, or one that only casts the shadow.</summary>
        internal static SkinnedMeshRenderer Twin(Instance inst, string name, Mesh mesh, ShadowCastingMode shadows)
        {
            var of = inst.Smr;
            var go = new GameObject(name) { layer = of.gameObject.layer }; // (named "fac_skin...": HideDonor leaves those alone)
            go.transform.SetParent(of.transform.parent, false);
            var r = go.AddComponent<SkinnedMeshRenderer>();
            r.sharedMesh = mesh;
            r.sharedMaterials = of.sharedMaterials;
            r.bones = inst.Joints;
            r.rootBone = of.rootBone;
            r.updateWhenOffscreen = of.updateWhenOffscreen;
            if (!of.updateWhenOffscreen) r.localBounds = of.localBounds;
            r.shadowCastingMode = shadows;
            r.receiveShadows = true;
            r.renderingLayerMask = of.renderingLayerMask;
            inst.Also.Add(r);
            return r;
        }

        /// <summary>The model's box in its rest pose, with room for doors, guns, limbs and turning parts.</summary>
        internal static Bounds Box(TyrModel m)
        {
            var b = new Bounds((m.BMin + m.BMax) * 0.5f, m.BMax - m.BMin);
            b.Expand(0.3f * Math.Max(b.size.x, Math.Max(b.size.y, b.size.z)));
            return b;
        }

        /// <summary>The same for a unit: room on every side for what its own clips do (tools/box_check.py), in lengths of the model. kind 2 = it is dying.</summary>
        internal static Bounds Room(TyrModel m, int kind)
        {
            var b = new Bounds((m.BMin + m.BMax) * 0.5f, m.BMax - m.BMin);
            b.Expand(2f * (kind == 2 ? 2.25f : 1.25f) * Math.Max(b.size.x, Math.Max(b.size.y, b.size.z)));
            return b;
        }

        /// <summary>levels: mesh, and the distance in metres from which it is shown at the camera's present zoom; nearest first. The engine turns that into a size
        /// on the screen, so a closer zoom brings the full model back.</summary>
        internal static LODGroup Group(Instance inst, IReadOnlyList<(Mesh mesh, float from)> levels)
        {
            // With updateWhenOffscreen on, the levels that are not shown are skinned all the same, every frame: that ate the whole gain.
            var box = Box(inst.M);
            inst.Smr.updateWhenOffscreen = false;
            inst.Smr.localBounds = box;
            float size = Math.Max(box.size.x, Math.Max(box.size.y, box.size.z));
            float world = size * inst.Holder.transform.lossyScale.y, tan = (float)Math.Tan((Camera.main?.fieldOfView ?? 30f) * Math.PI / 360.0);
            float At(float metres) => world / (2f * metres * tan) * QualitySettings.lodBias;
            var lods = new Il2CppReferenceArray<LOD>(levels.Count + 1);
            for (int i = 0; i <= levels.Count; i++)
            {
                Renderer r = i == 0 ? inst.Smr : Twin(inst, "fac_skin_lod" + i, levels[i - 1].mesh, ShadowCastingMode.On);
                lods[i] = new LOD { screenRelativeTransitionHeight = i < levels.Count ? At(levels[i].from) : 0.0001f, renderers = new Il2CppReferenceArray<Renderer>(new[] { r }) };
            }

            var g = inst.Holder.AddComponent<LODGroup>();
            g.SetLODs(lods);
            g.localReferencePoint = box.center;
            g.size = size;
            return g;
        }

        /// <summary>Shows the level for this distance; was = the level shown now (-1 at first). Returns the level, to be handed in again.</summary>
        internal static int Swap(Instance inst, IReadOnlyList<(Mesh mesh, float from)> levels, float metres, int was)
        {
            int l = 0;
            while (l < levels.Count && metres >= levels[l].from) l++;
            if (l != was) inst.Smr.sharedMesh = l == 0 ? inst.M.Mesh : levels[l - 1].mesh;
            return l;
        }
    }
}
