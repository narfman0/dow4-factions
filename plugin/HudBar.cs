using System;
using System.Collections.Generic;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using Assets.Code.UI.com.kingart.dow.ui.Components;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// The frame of the unit bar (eagle, skull or cog in its middle). It is no Image but one LayeredStateImage that draws all
    /// its layers from one atlas texture (SPM_UnitBar_Atlas, ORK_UnitBar_Atlas, 2048x4096), so single sprites cannot be
    /// swapped: the frame gets a recoloured copy of the whole atlas. Only the frame, by handing its CanvasRenderer the copy;
    /// the unit cards use the same atlas and keep theirs. Done when the pack's "hud" sprites name the atlas. The pixels are
    /// worked out on another thread (8 million of them), the frame changes colour a moment later.
    /// </summary>
    internal static class HudBar
    {
        static readonly Dictionary<string, Texture2D> Done = new Dictionary<string, Texture2D>(StringComparer.Ordinal);
        static readonly List<LayeredStateImage> Frames = new List<LayeredStateImage>();
        static Texture2D _shown, _work;
        static byte[] _px;
        static Task _task;
        static string _key;

        internal static void Reset()
        {
            Frames.Clear();
            _shown = null;
        }

        internal static void Scan(Pack pack, HudSkin k, GameObject root, Func<Texture, Texture2D> readBack, Func<string, bool> named)
        {
            if (k == null || _shown != null || _task != null) return;
            Texture atlas = null;
            Frames.Clear();
            foreach (var g in root.GetComponentsInChildren<LayeredStateImage>(true))
            {
                if (g.transform.parent == null || g.transform.parent.name != "UnitBar") continue;
                var t = g.mainTexture;
                if (t == null || !named(t.name)) continue;
                atlas = t;
                Frames.Add(g);
            }

            if (atlas == null) return;
            _key = pack.Id + "|" + atlas.name;
            if (Done.TryGetValue(_key, out _shown) && _shown != null) return;
            _shown = null;
            _work = readBack(atlas);
            _px = new byte[_work.width * _work.height * 4];
            Marshal.Copy(_work.GetWritableImageData(0), _px, 0, _px.Length);
            var px = _px;
            _task = Task.Run(() => Turn(k, px));
        }

        /// <summary>Every frame: the renderer goes back to the game's texture whenever the frame is drawn anew.</summary>
        internal static void Tick()
        {
            if (_task != null)
            {
                if (!_task.IsCompleted) return;
                if (_task.IsFaulted) Plugin.Note("hud unit bar: " + _task.Exception?.InnerException?.Message);
                else
                {
                    Marshal.Copy(_px, 0, _work.GetWritableImageData(0), _px.Length);
                    _work.Apply(false);
                    _work.name = "fac_hud_unitbar";
                    Done[_key] = _shown = _work;
                    Plugin.Note($"hud unit bar: frame recoloured ({_key}, {_work.width}x{_work.height})");
                }

                _task = null;
                _px = null;
                _work = null;
            }

            if (_shown == null) return;
            foreach (var g in Frames)
                if (g != null && g.isActiveAndEnabled) g.canvasRenderer.SetTexture(_shown);
        }

        /// <summary>Hud.Shift for raw RGBA bytes, without calls into the game (it runs on a thread of ours).</summary>
        static void Turn(HudSkin k, byte[] p)
        {
            for (int i = 0; i < p.Length; i += 4)
            {
                if (p[i + 3] < 2) continue;
                float r = p[i] / 255f, g = p[i + 1] / 255f, b = p[i + 2] / 255f;
                float max = Math.Max(r, Math.Max(g, b)), min = Math.Min(r, Math.Min(g, b)), d = max - min;
                if (max <= 0f) continue;
                float s = d / max, h = 0f;
                if (d > 0f)
                {
                    h = max == r ? (g - b) / d : max == g ? 2f + (b - r) / d : 4f + (r - g) / d;
                    h *= 60f;
                    if (h < 0f) h += 360f;
                }

                bool band = k.FromLo <= k.FromHi ? h > k.FromLo && h < k.FromHi : h > k.FromLo || h < k.FromHi;
                if (s > k.MinSat && band) Put(p, i, k.To, Math.Min(1f, s * k.Sat), Math.Min(1f, max * k.Val));
                else if (k.Wash && s < k.WashBelow) Put(p, i, k.WashTo, Math.Min(1f, k.WashSat), Math.Min(1f, max * k.WashVal));
            }
        }

        static void Put(byte[] p, int i, float h, float s, float v)
        {
            h = ((h % 360f) + 360f) % 360f / 60f;
            int n = (int)h;
            float f = h - n, a = v * (1f - s), q = v * (1f - s * f), t = v * (1f - s * (1f - f));
            float r = n == 0 || n == 5 ? v : n == 1 ? q : n == 4 ? t : a;
            float g = n == 1 || n == 2 ? v : n == 0 ? t : n == 3 ? q : a;
            float b = n == 3 || n == 4 ? v : n == 2 ? t : n == 5 ? q : a;
            p[i] = (byte)(r * 255f + 0.5f);
            p[i + 1] = (byte)(g * 255f + 0.5f);
            p[i + 2] = (byte)(b * 255f + 0.5f);
        }
    }
}
