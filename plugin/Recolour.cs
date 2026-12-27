using System;
using System.IO;
using System.Threading.Tasks;

namespace DoW4Factions
{
    /// <summary>
    /// The colour picture of a model in another scheme (Paint.cs): DXT blocks in, DXT blocks out, every stored size.
    /// Nothing of the game or Unity in here, so tools/paint_check runs it on its own.
    /// </summary>
    internal static class Recolour
    {
        /// <summary>pic: DXT1 or DXT5 with its smaller sizes; share: DXT1 with its smaller sizes; d: the nine colour
        /// differences (primary r g b, secondary r g b, trim r g b). Blocks without army colour stay as they are.</summary>
        public static byte[] Mix(byte[] pic, byte[] share, float[] d)
        {
            Head(pic, out int w, out int h, out int mips, out int size);
            Head(share, out int sw, out int sh, out int smips, out int ssize);
            if (ssize != 8) throw new InvalidDataException("the shares are not DXT1");
            int so = 128;
            while (sw > w && smips > 1) // the model was built with a smaller picture
            {
                so += Blocks(sw) * Blocks(sh) * 8;
                sw = Math.Max(1, sw / 2);
                sh = Math.Max(1, sh / 2);
                smips--;
            }

            if (sw != w || sh != h) throw new InvalidDataException($"picture {w} x {h}, shares {sw} x {sh}");
            if (smips < mips) throw new InvalidDataException("shares without their smaller sizes");
            var o = (byte[])pic.Clone();
            int po = 128;
            for (int l = 0; l < mips; l++)
            {
                int bw = Blocks(w), bh = Blocks(h), p0 = po, s0 = so;
                Parallel.For(0, bh, y => Row(pic, share, o, d, bw, size, p0 + y * bw * size, s0 + y * bw * 8));
                po += bw * bh * size;
                so += bw * bh * 8;
                w = Math.Max(1, w / 2);
                h = Math.Max(1, h / 2);
            }

            return o;
        }

        static void Row(byte[] pic, byte[] share, byte[] o, float[] d, int bw, int size, int p0, int s0)
        {
            var c = new float[48];
            var k = new float[48];
            var p = new float[12];
            for (int x = 0; x < bw; x++)
            {
                int sa = s0 + x * 8, pa = p0 + x * size + size - 8;
                // both ends black: no army colour in this block
                if (share[sa] == 0 && share[sa + 1] == 0 && share[sa + 2] == 0 && share[sa + 3] == 0) continue;
                Decode(share, sa, k, p, true);
                Decode(pic, pa, c, p, size == 8);
                for (int i = 0; i < 48; i += 3)
                {
                    float r = c[i], g = c[i + 1], b = c[i + 2], was = Math.Max(r, Math.Max(g, b));
                    r = Math.Max(0f, r + k[i] * d[0] + k[i + 1] * d[3] + k[i + 2] * d[6]);
                    g = Math.Max(0f, g + k[i] * d[1] + k[i + 1] * d[4] + k[i + 2] * d[7]);
                    b = Math.Max(0f, b + k[i] * d[2] + k[i + 1] * d[5] + k[i + 2] * d[8]);
                    // the light end pulled in where the scheme goes beyond what the model had (tools/pack_paint.py knee)
                    float top = Math.Max(r, Math.Max(g, b)), lim = Math.Max(.62f, was);
                    if (top > lim)
                    {
                        float room = (1f - lim) * .5f, f = (lim + room * (1f - MathF.Exp(-(top - lim) / (room + 1e-3f)))) / top;
                        r *= f;
                        g *= f;
                        b *= f;
                    }

                    c[i] = r;
                    c[i + 1] = g;
                    c[i + 2] = b;
                }

                Encode(c, p, o, pa);
            }
        }

        static int Blocks(int n) => Math.Max(1, (n + 3) / 4);

        static void Head(byte[] b, out int w, out int h, out int mips, out int size)
        {
            if (b == null || b.Length < 136 || b[0] != 'D' || b[1] != 'D' || b[2] != 'S') throw new InvalidDataException("the picture is not in DXT blocks");
            h = BitConverter.ToInt32(b, 12);
            w = BitConverter.ToInt32(b, 16);
            mips = Math.Max(1, BitConverter.ToInt32(b, 28));
            size = b[87] == '5' ? 16 : 8;
        }

        static void Rgb(int v, float[] p, int o)
        {
            p[o] = ((v >> 11) & 31) / 31f;
            p[o + 1] = ((v >> 5) & 63) / 63f;
            p[o + 2] = (v & 31) / 31f;
        }

        static void Between(float[] p, bool four)
        {
            for (int i = 0; i < 3; i++)
            {
                p[6 + i] = four ? (2f * p[i] + p[3 + i]) / 3f : (p[i] + p[3 + i]) / 2f;
                p[9 + i] = four ? (p[i] + 2f * p[3 + i]) / 3f : 0f;
            }
        }

        static void Decode(byte[] b, int o, float[] c, float[] p, bool dxt1)
        {
            int c0 = b[o] | b[o + 1] << 8, c1 = b[o + 2] | b[o + 3] << 8;
            Rgb(c0, p, 0);
            Rgb(c1, p, 3);
            Between(p, c0 > c1 || !dxt1);
            uint bits = BitConverter.ToUInt32(b, o + 4);
            for (int i = 0; i < 48; i += 3, bits >>= 2)
            {
                int k = (int)(bits & 3) * 3;
                c[i] = p[k];
                c[i + 1] = p[k + 1];
                c[i + 2] = p[k + 2];
            }
        }

        static int To565(float r, float g, float b) =>
            (int)(Math.Clamp(r, 0f, 1f) * 31f + .5f) << 11 | (int)(Math.Clamp(g, 0f, 1f) * 63f + .5f) << 5 | (int)(Math.Clamp(b, 0f, 1f) * 31f + .5f);

        /// <summary>Sixteen colours as one block: its ends on the line through them, every point the nearest of the four.</summary>
        static void Encode(float[] c, float[] p, byte[] o, int at)
        {
            float mr = 0, mg = 0, mb = 0;
            for (int i = 0; i < 48; i += 3)
            {
                mr += c[i] / 16f;
                mg += c[i + 1] / 16f;
                mb += c[i + 2] / 16f;
            }

            float rr = 0, rg = 0, rb = 0, gg = 0, gb = 0, bb = 0;
            for (int i = 0; i < 48; i += 3)
            {
                float r = c[i] - mr, g = c[i + 1] - mg, b = c[i + 2] - mb;
                rr += r * r;
                rg += r * g;
                rb += r * b;
                gg += g * g;
                gb += g * b;
                bb += b * b;
            }

            // the longest direction of the cloud: a few steps of the power method, from its strongest channel
            float ax = rr >= gg && rr >= bb ? rr : gg >= bb ? rg : rb, ay = rr >= gg && rr >= bb ? rg : gg >= bb ? gg : gb, az = rr >= gg && rr >= bb ? rb : gg >= bb ? gb : bb;
            for (int n = 0; n < 5; n++)
            {
                float x = rr * ax + rg * ay + rb * az, y = rg * ax + gg * ay + gb * az, z = rb * ax + gb * ay + bb * az;
                float len = MathF.Sqrt(x * x + y * y + z * z);
                if (len < 1e-12f) break;
                ax = x / len;
                ay = y / len;
                az = z / len;
            }

            float lo = float.MaxValue, hi = float.MinValue;
            for (int i = 0; i < 48; i += 3)
            {
                float t = (c[i] - mr) * ax + (c[i + 1] - mg) * ay + (c[i + 2] - mb) * az;
                lo = Math.Min(lo, t);
                hi = Math.Max(hi, t);
            }

            float inset = (hi - lo) / 32f;
            lo += inset;
            hi -= inset;
            int c0 = To565(mr + ax * hi, mg + ay * hi, mb + az * hi), c1 = To565(mr + ax * lo, mg + ay * lo, mb + az * lo);
            if (c0 < c1) (c0, c1) = (c1, c0); // the first end higher = four colours
            uint bits = 0;
            if (c0 != c1)
            {
                Rgb(c0, p, 0);
                Rgb(c1, p, 3);
                Between(p, true);
                for (int i = 0; i < 16; i++)
                {
                    int best = 0;
                    float least = float.MaxValue;
                    for (int k = 0; k < 4; k++)
                    {
                        float r = c[i * 3] - p[k * 3], g = c[i * 3 + 1] - p[k * 3 + 1], b = c[i * 3 + 2] - p[k * 3 + 2], e = r * r + g * g + b * b;
                        if (e >= least) continue;
                        least = e;
                        best = k;
                    }

                    bits |= (uint)best << (2 * i);
                }
            }

            o[at] = (byte)c0;
            o[at + 1] = (byte)(c0 >> 8);
            o[at + 2] = (byte)c1;
            o[at + 3] = (byte)(c1 >> 8);
            for (int i = 0; i < 4; i++) o[at + 4 + i] = (byte)(bits >> (8 * i));
        }
    }
}
