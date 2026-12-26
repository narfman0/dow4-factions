using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Runtime.InteropServices;
using System.Text;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>One clip: frames x joints x (pos3, rot4, scale3), Unity space.</summary>
    internal sealed class Clip
    {
        public string Name;
        public float Fps;
        public int Frames;
        public bool Loop;
        public float[] Data; // Frames * Joints * 10
        public float Length => Frames <= 1 ? 0f : (Frames - 1) / Fps;
    }

    /// <summary>A model loaded from a .tyrm file (see tools/glb2tyrm.py), with Unity objects built lazily.</summary>
    internal sealed class TyrModel
    {
        public string Name;
        public string[] JointNames;
        public int[] Parents;
        public float[] Rest; // joints * 10
        public List<(string name, byte[] png)> Textures = new List<(string, byte[])>();
        public Vector3[] Pos, Nrm;
        public Vector2[] Uv;
        public ushort[] BoneIdx; // 4 per vertex
        public float[] BoneW;    // 4 per vertex
        public Matrix4x4[] Bindposes;
        public List<(int tex, int[] idx)> Subs = new List<(int, int[])>();
        public (int normal, int mask)[] Maps; // per submesh, texture indices or -1; null = colour pictures only
        public Vector3 BMin, BMax;
        public Dictionary<string, Clip> Clips = new Dictionary<string, Clip>(StringComparer.OrdinalIgnoreCase);

        public Mesh Mesh;
        public Material[] Materials;
        Texture2D[] _texes;
        bool _unitShader, _noUnitShader;
        public int JointCount => JointNames.Length;
        public float Height => BMax.y - BMin.y;

        public static TyrModel Load(string path)
        {
            byte[] raw;
            using (var fs = File.OpenRead(path))
            using (var gz = new GZipStream(fs, CompressionMode.Decompress))
            using (var ms = new MemoryStream())
            {
                gz.CopyTo(ms);
                raw = ms.ToArray();
            }

            var r = new BinaryReader(new MemoryStream(raw));
            if (Encoding.ASCII.GetString(r.ReadBytes(4)) != "TYRM") throw new InvalidDataException("not a tyrm file");
            var ver = r.ReadUInt32();
            if (ver != 1) throw new InvalidDataException("tyrm version " + ver);
            var m = new TyrModel { Name = Path.GetFileNameWithoutExtension(path) };
            int nj = (int)r.ReadUInt32();
            m.JointNames = new string[nj];
            m.Parents = new int[nj];
            m.Rest = new float[nj * 10];
            for (int i = 0; i < nj; i++)
            {
                m.JointNames[i] = Str(r);
                m.Parents[i] = r.ReadInt32();
                for (int k = 0; k < 10; k++) m.Rest[i * 10 + k] = r.ReadSingle();
            }

            int nt = (int)r.ReadUInt32();
            for (int i = 0; i < nt; i++)
            {
                var name = Str(r);
                var n = (int)r.ReadUInt32();
                m.Textures.Add((name, r.ReadBytes(n)));
            }

            int nv = (int)r.ReadUInt32();
            m.Pos = Floats3(r, nv);
            m.Nrm = Floats3(r, nv);
            m.Uv = new Vector2[nv];
            var uvf = Floats(r, nv * 2);
            for (int i = 0; i < nv; i++) m.Uv[i] = new Vector2(uvf[2 * i], uvf[2 * i + 1]);
            m.BoneIdx = new ushort[nv * 4];
            var bi = r.ReadBytes(nv * 8);
            Buffer.BlockCopy(bi, 0, m.BoneIdx, 0, bi.Length);
            m.BoneW = Floats(r, nv * 4);
            m.Bindposes = new Matrix4x4[nj];
            for (int i = 0; i < nj; i++)
            {
                var f = Floats(r, 16);
                var mm = new Matrix4x4();
                for (int c = 0; c < 4; c++)
                for (int rr = 0; rr < 4; rr++)
                    mm[rr, c] = f[c * 4 + rr];
                m.Bindposes[i] = mm;
            }

            int ns = (int)r.ReadUInt32();
            for (int i = 0; i < ns; i++)
            {
                int tex = r.ReadInt32();
                int n = (int)r.ReadUInt32();
                var b = r.ReadBytes(n * 4);
                var idx = new int[n];
                Buffer.BlockCopy(b, 0, idx, 0, b.Length);
                m.Subs.Add((tex, idx));
            }

            var bmin = Floats(r, 3);
            var bmax = Floats(r, 3);
            m.BMin = new Vector3(bmin[0], bmin[1], bmin[2]);
            m.BMax = new Vector3(bmax[0], bmax[1], bmax[2]);
            int nc = (int)r.ReadUInt32();
            for (int i = 0; i < nc; i++)
            {
                var c = new Clip { Name = Str(r), Fps = r.ReadSingle(), Frames = (int)r.ReadUInt32(), Loop = r.ReadByte() != 0 };
                c.Data = Floats(r, c.Frames * nj * 10);
                m.Clips[c.Name] = c;
            }

            // optional last part: normal and mask maps (tools/glb2tyrm.py)
            var tag = r.ReadBytes(4);
            if (tag.Length == 4 && Encoding.ASCII.GetString(tag) == "MAPS")
            {
                var maps = new (int, int)[(int)r.ReadUInt32()];
                for (int i = 0; i < maps.Length; i++) maps[i] = (r.ReadInt32(), r.ReadInt32());
                if (maps.Length == ns) m.Maps = maps;
            }

            return m;
        }

        static string Str(BinaryReader r)
        {
            int n = r.ReadUInt16();
            return Encoding.UTF8.GetString(r.ReadBytes(n));
        }

        static float[] Floats(BinaryReader r, int n)
        {
            var b = r.ReadBytes(n * 4);
            var f = new float[n];
            Buffer.BlockCopy(b, 0, f, 0, b.Length);
            return f;
        }

        static Vector3[] Floats3(BinaryReader r, int n)
        {
            var f = Floats(r, n * 3);
            var v = new Vector3[n];
            for (int i = 0; i < n; i++) v[i] = new Vector3(f[3 * i], f[3 * i + 1], f[3 * i + 2]);
            return v;
        }

        /// <summary>
        /// HDRP/Lit is in the game without the variants a unit with normal and mask maps needs: it draws the colour picture
        /// only. So a submesh that has both maps takes a copy of the donor's own unit material the first time the model is
        /// put on a donor that has one; everything else keeps HDRP/Lit.
        /// </summary>
        public void UseUnitShader(GameObject donor)
        {
            if (_unitShader || _noUnitShader || Maps == null || Materials == null) return;
            try
            {
                var unit = Mat.UnitMaterial(donor);
                if (unit == null) return; // another donor may have one
                Texture2D Tex(int i) => i >= 0 && i < _texes.Length ? _texes[i] : null;
                int n = 0;
                var mats = new Material[Materials.Length];
                for (int s = 0; s < mats.Length; s++)
                {
                    mats[s] = Materials[s];
                    Texture2D c = Tex(Subs[s].tex), nm = Tex(Maps[s].normal), k = Tex(Maps[s].mask);
                    if (c == null || nm == null || k == null) continue;
                    mats[s] = Mat.FromUnit(unit, c, nm, k);
                    n++;
                }

                Materials = mats;
                _unitShader = true;
                Plugin.Note($"material {Name}: {n} of {mats.Length} with the unit shader '{unit.shader.name}' of '{unit.name}' on {donor.name}, keywords [{string.Join(" ", unit.shaderKeywords)}]");
            }
            catch (Exception e)
            {
                _noUnitShader = true;
                Plugin.Note($"material {Name}: unit shader not used: {e.Message}");
            }
        }

        /// <summary>Builds the Unity mesh and materials (main thread only).</summary>
        public void Build()
        {
            if (Mesh != null) return;
            var mesh = new Mesh { name = "tyr_" + Name };
            if (Pos.Length > 65000) mesh.indexFormat = UnityEngine.Rendering.IndexFormat.UInt32;
            mesh.vertices = Pos;
            mesh.normals = Nrm;
            mesh.uv = Uv;
            var bw = new BoneWeight[Pos.Length];
            for (int i = 0; i < Pos.Length; i++)
            {
                bw[i] = new BoneWeight
                {
                    boneIndex0 = BoneIdx[4 * i], boneIndex1 = BoneIdx[4 * i + 1], boneIndex2 = BoneIdx[4 * i + 2], boneIndex3 = BoneIdx[4 * i + 3],
                    weight0 = BoneW[4 * i], weight1 = BoneW[4 * i + 1], weight2 = BoneW[4 * i + 2], weight3 = BoneW[4 * i + 3],
                };
            }

            mesh.boneWeights = bw;
            mesh.bindposes = Bindposes;
            mesh.subMeshCount = Subs.Count;
            for (int s = 0; s < Subs.Count; s++) mesh.SetTriangles(Subs[s].idx, s);
            mesh.RecalculateBounds();
            mesh.RecalculateTangents();
            mesh.hideFlags = HideFlags.DontUnloadUnusedAsset;
            mesh.UploadMeshData(false);
            Mesh = mesh;

            // normal and mask maps hold numbers, not colours: they must not go through the sRGB curve
            var linear = new HashSet<int>();
            if (Maps != null)
                foreach (var (n, k) in Maps) { linear.Add(n); linear.Add(k); }
            var texes = new Texture2D[Textures.Count];
            for (int i = 0; i < Textures.Count; i++)
            {
                var t = new Texture2D(2, 2, TextureFormat.RGBA32, true, linear.Contains(i));
                ImageConversion.LoadImage(t, Textures[i].png, false);
                t.name = "tyr_" + Textures[i].name;
                t.wrapMode = TextureWrapMode.Repeat;
                t.anisoLevel = 4;
                t.hideFlags = HideFlags.DontUnloadUnusedAsset;
                texes[i] = t;
            }

            _texes = texes;
            Materials = new Material[Subs.Count];
            for (int s = 0; s < Subs.Count; s++)
            {
                Texture2D Tex(int i) => i >= 0 && i < texes.Length ? texes[i] : null;
                Materials[s] = Maps == null ? Mat.Make(Tex(Subs[s].tex)) : Mat.Make(Tex(Subs[s].tex), Tex(Maps[s].normal), Tex(Maps[s].mask));
            }
        }
    }

    internal static class Mat
    {
        /// <summary>
        /// The game's own unit material out of a donor's renderers, or null: an opaque one of the unit shader (it has the
        /// three pictures and a model state), not the variant with other picture packing.
        /// </summary>
        public static Material UnitMaterial(GameObject donor)
        {
            foreach (var r in donor.GetComponentsInChildren<SkinnedMeshRenderer>(true))
            {
                var mats = r.sharedMaterials;
                if (mats == null) continue;
                foreach (var m in mats)
                {
                    if (m == null || m.shader == null) continue;
                    if (!m.HasProperty("_MODEL_STATE") || !m.HasProperty("_BaseColorMap") || !m.HasProperty("_NormalMap") || !m.HasProperty("_MaskMap")) continue;
                    if (m.HasProperty("_SurfaceType") && m.GetFloat("_SurfaceType") > 0f) continue;
                    if (m.IsKeywordEnabled("_PACKEDTEXTURES") || m.IsKeywordEnabled("_ALPHATEST_ON")) continue;
                    if (m.GetTexture("_NormalMap") == null || m.GetTexture("_MaskMap") == null) continue;
                    return m;
                }
            }

            return null;
        }

        /// <summary>A copy of a donor's unit material that shows other pictures; its burn, dissolve and glow are off.</summary>
        public static Material FromUnit(Material unit, Texture2D baseColor, Texture2D normal, Texture2D mask)
        {
            var m = new Material(unit) { name = "tyr_unit_mat" };
            m.SetTexture("_BaseColorMap", baseColor);
            m.SetTexture("_NormalMap", normal);
            m.SetTexture("_MaskMap", mask);
            foreach (var k in new[] { "_Dissolve", "_Burned_Effect", "_FresnelPower" })
                if (m.HasProperty(k)) m.SetFloat(k, 0f);
            foreach (var k in new[] { "_Fresnel_Color", "_Emission_Color", "_DissolveColor" })
                if (m.HasProperty(k)) m.SetColor(k, new Color(0f, 0f, 0f, 0f));
            if (m.HasProperty("_ColorTint")) m.SetColor("_ColorTint", new Color(1f, 1f, 1f, 0f));
            m.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return m;
        }

        static Shader _lit;

        /// <summary>mask = HDRP's mask map: R metallic, G occlusion, A smoothness.</summary>
        public static Material Make(Texture2D baseColor, Texture2D normal = null, Texture2D mask = null)
        {
            if (_lit == null) _lit = Shader.Find("HDRP/Lit");
            if (_lit == null) throw new Exception("HDRP/Lit shader not found");
            var m = new Material(_lit) { name = "tyr_mat" };
            m.SetColor("_BaseColor", Color.white);
            if (baseColor != null) m.SetTexture("_BaseColorMap", baseColor);
            m.SetFloat("_Metallic", 0f);
            m.SetFloat("_Smoothness", 0.35f);
            m.SetFloat("_SmoothnessRemapMax", 0.35f);
            // ValidateMaterial below switches on the shader keywords for the maps that are set
            if (normal != null)
            {
                m.SetTexture("_NormalMap", normal);
                m.SetFloat("_NormalScale", 1f);
            }

            if (mask != null)
            {
                m.SetTexture("_MaskMap", mask);
                // _Metallic stays 0: with the mask map on, the shader reads the map instead, and where the game's build
                // has no such shader variant a 1 would turn the whole model into dark bare metal
                m.SetFloat("_MetallicRemapMin", 0f);
                m.SetFloat("_MetallicRemapMax", 1f);
                m.SetFloat("_SmoothnessRemapMin", 0f);
                m.SetFloat("_SmoothnessRemapMax", 1f);
                m.SetFloat("_AORemapMin", 0f);
                m.SetFloat("_AORemapMax", 1f);
            }

            try
            {
                UnityEngine.Rendering.HighDefinition.HDMaterial.ValidateMaterial(m);
            }
            catch (Exception e)
            {
                Plugin.Log.LogWarning("ValidateMaterial: " + e.Message);
            }

            m.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return m;
        }
    }
}
