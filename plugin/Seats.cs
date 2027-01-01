using System;
using System.Collections.Generic;
using KingArt.UI.DynamicElements.HealthBars;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// How full a transport is, under the bar over the player's own carriers: one figure for each squad it has room for, filled for a squad that is
    /// inside, an outline for a free place. The bar of the game has a number for the men of a squad (UnitCountText), but no bar over a unit draws
    /// it; it does draw a row of small pictures for bought upgrades (Attachments), and the places go into that row.
    /// Drawing only, on the main thread. An enemy's passengers are not shown.
    /// </summary>
    internal static class Seats
    {
        /// <summary>[General] TransportSeats.</summary>
        internal static bool On = true;
        const string Prefix = "dow4factions_seat_", Taken = Prefix + "taken", Free = Prefix + "free";
        static readonly Dictionary<string, Sprite> Sprites = new Dictionary<string, Sprite>(StringComparer.Ordinal);
        static readonly Dictionary<int, (int used, int room)> Told = new Dictionary<int, (int, int)>();
        static float _next;
        static int _errors;

        internal static void Reset() => Told.Clear();

        internal static void Tick(Dictionary<int, (int slot, int used, int room)> seats)
        {
            if (!On || seats.Count == 0 || Time.unscaledTime < _next) return;
            _next = Time.unscaledTime + 0.2f;
            try
            {
                var bars = KingArt.GameCore.ServiceLocator.GetService<KingArt.Health.IHealthBarManager>()?.TryCast<KingArt.Health.HealthBarManager>()?._healthBarViewModelsByEntityId;
                if (bars == null) return;
                int me = Lobby.LocalSlot;
                foreach (var kv in seats)
                {
                    if (kv.Value.slot != me || !bars.TryGetValue(kv.Key, out var l) || l == null) continue;
                    int drawn = 0;
                    for (int i = 0; i < l.Count; i++)
                        if (l[i]?.TryCast<UnitHealthBarViewModel>() is { } bar && Put(bar, kv.Value.used, kv.Value.room)) drawn++;
                    if (drawn == 0 || (Told.TryGetValue(kv.Key, out var t) && t == (kv.Value.used, kv.Value.room))) continue;
                    Told[kv.Key] = (kv.Value.used, kv.Value.room);
                    Plugin.Note($"transport: the bar over #{kv.Key} shows {kv.Value.used} of {kv.Value.room} places taken");
                }
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note("seats: " + e);
            }
        }

        static bool Put(UnitHealthBarViewModel bar, int used, int room)
        {
            var l = bar.Attachments;
            if (l == null) return false;
            int have = 0, taken = 0;
            for (int i = 0; i < l.Count; i++)
            {
                var k = l[i]?.AttachmentIcon;
                if (k == null || !k.StartsWith(Prefix, StringComparison.Ordinal)) continue;
                have++;
                if (k == Taken) taken++;
            }

            if (have == room && taken == used) return false;
            for (int i = l.Count - 1; i >= 0; i--)
                if (l[i]?.AttachmentIcon?.StartsWith(Prefix, StringComparison.Ordinal) == true) l.RemoveAt(i);
            for (int i = 0; i < room; i++) l.Add(new UnitHealthBarAttachmentsViewModel(i < used ? Taken : Free, Color.white));
            return true;
        }

        /// <summary>Cards: the picture for one of these keys; the game asks for "..._BG" behind it as well.</summary>
        internal static Sprite For(string key)
        {
            if (!key.StartsWith(Prefix, StringComparison.Ordinal)) return null;
            if (!Sprites.TryGetValue(key, out var s) || s == null) Sprites[key] = s = Draw(key);
            return s;
        }

        static Sprite Draw(string key)
        {
            const int N = 64;
            bool ground = key.EndsWith("_BG", StringComparison.Ordinal), taken = key == Taken;
            var tex = new Texture2D(N, N, TextureFormat.RGBA32, true) { name = key, hideFlags = HideFlags.DontUnloadUnusedAsset };
            var px = new Color32[N * N];
            for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++)
            {
                float u = x + 0.5f - N / 2f, v = y + 0.5f;
                // a head and shoulders; d = pixels from their edge, negative inside
                float head = Mathf.Sqrt(u * u + (v - 45f) * (v - 45f)) - 12f;
                float round = Mathf.Sqrt(u * u + Mathf.Max(0f, v - 12f) * Mathf.Max(0f, v - 12f)) - 20f;
                float d = Mathf.Min(head, Mathf.Max(round, 5f - v));
                byte a;
                byte c = 255;
                if (ground)
                {
                    c = 0;
                    a = (byte)(190f * Mathf.Clamp01(4f - d));          // a dark rim, so that it can be read on snow
                }
                else if (taken) a = (byte)(255f * Mathf.Clamp01(0.5f - d));
                else a = (byte)(230f * Mathf.Clamp01(0.5f - d) * Mathf.Clamp01(d + 5f));
                px[y * N + x] = new Color32(c, c, c, a);
            }

            tex.SetPixels32(px);
            tex.Apply(true);
            var s = Sprite.Create(tex, new Rect(0, 0, N, N), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
            s.name = key;
            s.hideFlags = HideFlags.DontUnloadUnusedAsset;
            return s;
        }
    }
}
