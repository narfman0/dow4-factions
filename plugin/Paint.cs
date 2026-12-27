using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Text.Json;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>One colour scheme of a pack (pack/schemes.json), colours sRGB 0..1.</summary>
    internal sealed class Scheme
    {
        public string Id, Name;
        /// <summary>primary r g b, secondary r g b, trim r g b.</summary>
        public float[] C;
    }

    /// <summary>
    /// A pack's own colour schemes. The pack never takes the paint of the faction it borrows its rules from: its models
    /// are drawn in the pack's scheme, the first of schemes.json unless the player names another one in the config.
    /// A .paint file beside a .tyrm (tools/pack_paint.py) holds, per point, the share each of the three colours has in the
    /// model's colour picture; another scheme is that picture plus share x colour difference, mixed once per model and
    /// scheme when it is first drawn. The first scheme is the model's own picture, untouched.
    /// </summary>
    internal static class Paint
    {
        internal static bool On = true;
        /// <summary>Test: slot -> scheme id, whatever the config of the pack says.</summary>
        internal static readonly Dictionary<int, string> Force = new Dictionary<int, string>();

        static readonly Dictionary<string, Texture2D> Pictures = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
        static readonly Dictionary<string, (Material[] of, Material[] made)> Made = new Dictionary<string, (Material[], Material[])>(StringComparer.Ordinal);
        static readonly HashSet<string> Said = new HashSet<string>(StringComparer.Ordinal);

        static void Once(string key, string line)
        {
            if (Said.Add(key)) Plugin.Note("paint: " + line);
        }

        internal static List<Scheme> Read(string dir)
        {
            var l = new List<Scheme>();
            var f = Path.Combine(dir, "schemes.json");
            if (!File.Exists(f)) return l;
            using var doc = JsonDocument.Parse(File.ReadAllText(f), new JsonDocumentOptions { CommentHandling = JsonCommentHandling.Skip, AllowTrailingCommas = true });
            foreach (var e in doc.RootElement.EnumerateArray())
            {
                var s = new Scheme { Id = e.GetProperty("id").GetString(), Name = e.GetProperty("name").GetString(), C = new float[9] };
                int at = 0;
                foreach (var k in new[] { "primary", "secondary", "trim" })
                {
                    var c = e.GetProperty(k);
                    if (c.GetArrayLength() != 3) throw new InvalidDataException($"{s.Id}: {k} needs three numbers");
                    foreach (var x in c.EnumerateArray()) s.C[at++] = Mathf.Clamp(x.GetSingle(), 0f, 255f) / 255f;
                }

                l.Add(s);
            }

            return l;
        }

        /// <summary>A scheme by its id or its shown name; only letters and digits count.</summary>
        internal static Scheme Find(Pack p, string name)
        {
            var n = Plain(name);
            if (n.Length == 0) return null;
            foreach (var s in p.Schemes)
                if (Plain(s.Id) == n || Plain(s.Name) == n) return s;
            return null;
        }

        static string Plain(string s)
        {
            var b = new StringBuilder();
            foreach (var c in s ?? "")
                if (char.IsLetterOrDigit(c)) b.Append(char.ToLowerInvariant(c));
            return b.ToString();
        }

        /// <summary>The [Colours] entry of a pack: "yours" or "yours, theirs".</summary>
        internal static void Configure(Pack p, string value)
        {
            var parts = (value ?? "").Split(',');
            for (int i = 0; i < parts.Length && i < 2; i++)
            {
                if (parts[i].Trim().Length == 0) continue;
                var s = Find(p, parts[i]);
                if (s == null) Plugin.Note($"paint: {p.Name} has no colour scheme '{parts[i].Trim()}'; the first one is used");
                else if (i == 0) p.Mine = s;
                else p.Theirs = s;
            }
        }

        static Scheme Of(Pack p, int slot)
        {
            if (Force.TryGetValue(slot, out var f))
            {
                var s = Find(p, f);
                if (s != null) return s;
                Once("force" + slot, $"{p.Name} has no colour scheme '{f}'");
            }

            return (slot == Lobby.LocalSlot ? p.Mine : p.Theirs) ?? p.Schemes[0];
        }

        /// <summary>The materials for this model in the colours of its slot, or null: its own.</summary>
        public static Material[] For(TyrModel m, Pack p, int slot)
        {
            if (!On || p == null || p.Schemes.Count == 0 || m.Materials == null) return null;
            try
            {
                var s = Of(p, slot);
                Once(p.Id + slot + s.Id, $"slot {slot} plays {p.Name} in the colours of {s.Name}");
                if (ReferenceEquals(s, p.Schemes[0])) return null;
                if (m.PaintFile == null)
                {
                    Once("no" + p.Id + m.Name, $"{p.Id}/{m.Name} has no .paint file: it keeps its own colours");
                    return null;
                }

                var key = m.PaintFile + "|" + s.Id;
                if (Made.TryGetValue(key, out var was) && ReferenceEquals(was.of, m.Materials)) return was.made;
                if (!Pictures.TryGetValue(key, out var pic) || pic == null)
                {
                    var t0 = System.Diagnostics.Stopwatch.StartNew();
                    pic = Mix(m, p.Schemes[0], s);
                    Pictures[key] = pic;
                    Plugin.Note($"paint: {p.Id}/{m.Name} in {s.Name}: {pic.width} px, {t0.ElapsedMilliseconds} ms");
                }

                var mats = new Material[m.Materials.Length];
                for (int i = 0; i < mats.Length; i++)
                {
                    mats[i] = m.Materials[i];
                    if (m.Subs[i].tex != m.Subs[0].tex) continue;
                    mats[i] = new Material(m.Materials[i]) { hideFlags = HideFlags.DontUnloadUnusedAsset };
                    mats[i].SetTexture("_BaseColorMap", pic);
                }

                Made[key] = (m.Materials, mats);
                return mats;
            }
            catch (Exception e)
            {
                Once("ex" + p.Id + m.Name, $"{p.Id}/{m.Name}: not recoloured: {e}");
                return null;
            }
        }

        static Texture2D Mix(TyrModel m, Scheme from, Scheme to)
        {
            byte[] share;
            using (var fs = File.OpenRead(m.PaintFile))
            using (var gz = new GZipStream(fs, CompressionMode.Decompress))
            using (var ms = new MemoryStream())
            {
                gz.CopyTo(ms);
                var b = ms.ToArray();
                if (b.Length < 136 || Encoding.ASCII.GetString(b, 0, 4) != "PNT2") throw new InvalidDataException("not a paint file of this version");
                share = new byte[BitConverter.ToInt32(b, 4)];
                Buffer.BlockCopy(b, 8, share, 0, share.Length);
            }

            var d = new float[9];
            for (int i = 0; i < 9; i++) d[i] = to.C[i] - from.C[i];
            var name = TyrModel.PictureBytes(m.FilePath, m.Subs[0].tex, out var pic);
            var t = TyrModel.Picture(Recolour.Mix(pic, share, d), false);
            t.name = "fac_" + name + "_" + to.Id;
            t.wrapMode = TextureWrapMode.Repeat;
            t.anisoLevel = 4;
            t.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return t;
        }
    }
}
