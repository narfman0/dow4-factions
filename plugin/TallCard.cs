using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// The unit bar's cards are tall pictures (the game has "Icon_UnitCard_..." beside "Square_UnitCard_..."); a pack has only
    /// square ones. This makes the tall one from the unit's cut-out figure (cards/cut/&lt;model&gt;.png): the figure from the head
    /// down fills the card, on a dark ground in the pack's HUD colour. Key: the pack's card prefix + "tall/" + model.
    /// </summary>
    internal static class TallCard
    {
        internal const string Prefix = "tall/";
        const int W = 192, H = 352;   // the bar's slot is 122 x 224, its top tenth lies under the health bar

        /// <summary>null = no usable cut-out: the caller shows the square card.</summary>
        internal static Texture2D Make(Pack pack, string cutFile)
        {
            if (!File.Exists(cutFile)) return null;
            var src = new Texture2D(2, 2, TextureFormat.RGBA32, false);
            byte[] p;
            int w, h;
            try
            {
                if (!ImageConversion.LoadImage(src, File.ReadAllBytes(cutFile), false)) return null;
                w = src.width;
                h = src.height;
                var c = src.GetPixels32();
                p = new byte[w * h * 4];
                for (int i = 0; i < w * h; i++)
                {
                    var q = c[i];
                    p[i * 4] = q.r;
                    p[i * 4 + 1] = q.g;
                    p[i * 4 + 2] = q.b;
                    p[i * 4 + 3] = q.a;
                }
            }
            finally
            {
                UnityEngine.Object.Destroy(src);
            }

            // the figure: its box, and the middle of its lower half (wings and long weapons must not push the body out of the card);
            // row 0 is the bottom
            int x0 = w, x1 = -1, y0 = h, y1 = -1;
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    int a = p[(y * w + x) * 4 + 3];
                    if (a < 40) continue;
                    x0 = Math.Min(x0, x);
                    x1 = Math.Max(x1, x);
                    y0 = Math.Min(y0, y);
                    y1 = Math.Max(y1, y);
                }

            if (x1 < x0) return null;
            double sum = 0, at = 0;
            for (int y = y0; y <= y0 + (y1 - y0) * 0.45f; y++)
                for (int x = x0; x <= x1; x++)
                {
                    int a = p[(y * w + x) * 4 + 3];
                    if (a < 40) continue;
                    sum += a;
                    at += (double)a * x;
                }

            if (sum <= 0) return null;
            float bw = x1 - x0 + 1, bh = y1 - y0 + 1, aspect = (float)W / H;
            // the part shown: from above the head down, most of the figure; more when it is wide (tanks, wings)
            float vh = Math.Max(bh * 0.95f, bw * 0.55f / aspect), vw = vh * aspect;
            float cx = (float)(at / sum);
            if (vw >= bw) cx = (x0 + x1) * 0.5f;
            else cx = Math.Max(x0 + vw * 0.5f, Math.Min(x1 - vw * 0.5f, cx));
            float top = y1 + vh * 0.12f;
            if (vh > bh) top = (y0 + y1) * 0.5f + vh * 0.5f - (vh - bh) * 0.15f;   // a wide one stands a little low, under the health bar

            float hue = 300f, sat = 0.55f;
            var k = pack.Hud;
            if (k != null)
            {
                hue = k.Wash ? k.WashTo : k.To;
                sat = 0.7f;
            }

            var ground = Color.HSVToRGB(((hue % 360f) + 360f) % 360f / 360f, sat, 1f);
            var o = new byte[W * H * 4];
            for (int y = 0; y < H; y++)
                for (int x = 0; x < W; x++)
                {
                    float u = (x + 0.5f) / W, v = (y + 0.5f) / H;
                    float dx = (u - 0.5f) * 1.5f, dy = v - 0.6f, glow = Math.Max(0f, 1f - (dx * dx + dy * dy) * 2.6f);
                    float l = 0.07f + 0.10f * v + 0.20f * glow * glow;
                    float r = ground.r * l * 255f, g = ground.g * l * 255f, b = ground.b * l * 255f;
                    Sample(p, w, h, cx + (u - 0.5f) * vw, top - (1f - v) * vh, vw / W, out var sr, out var sg, out var sb, out var sa);
                    int i = (y * W + x) * 4;
                    o[i] = Put(sr + r * (1f - sa));
                    o[i + 1] = Put(sg + g * (1f - sa));
                    o[i + 2] = Put(sb + b * (1f - sa));
                    o[i + 3] = 255;
                }

            // mip levels: the card is drawn at a third of this size
            var tex = new Texture2D(W, H, TextureFormat.RGBA32, true) { hideFlags = HideFlags.DontUnloadUnusedAsset, filterMode = FilterMode.Trilinear, wrapMode = TextureWrapMode.Clamp };
            Marshal.Copy(o, 0, tex.GetWritableImageData(0), o.Length);
            tex.Apply(true);
            return tex;
        }

        static byte Put(float v) => (byte)Math.Max(0f, Math.Min(255f, v + 0.5f));

        /// <summary>Mean of the source pixels one card pixel covers (at least a bilinear pair), colours times alpha.</summary>
        static void Sample(byte[] p, int w, int h, float x, float y, float step, out float r, out float g, out float b, out float a)
        {
            r = g = b = a = 0f;
            float half = Math.Max(0.5f, step * 0.5f), n = 0f;
            for (int j = (int)Math.Floor(y - half); j <= (int)Math.Floor(y + half); j++)
                for (int i = (int)Math.Floor(x - half); i <= (int)Math.Floor(x + half); i++)
                {
                    float cover = Math.Max(0f, Math.Min(i + 1f, x + half) - Math.Max(i, x - half)) * Math.Max(0f, Math.Min(j + 1f, y + half) - Math.Max(j, y - half));
                    if (cover <= 0f) continue;
                    n += cover;
                    if (i < 0 || j < 0 || i >= w || j >= h) continue;
                    int k = (j * w + i) * 4;
                    float s = p[k + 3] / 255f * cover;
                    r += p[k] * s;
                    g += p[k + 1] * s;
                    b += p[k + 2] * s;
                    a += s;
                }

            if (n <= 0f) return;
            r /= n;
            g /= n;
            b /= n;
            a /= n;
        }
    }
}
