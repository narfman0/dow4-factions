using System;
using System.Collections.Generic;
using UnityEngine;

namespace DoW4Factions
{
    /// <summary>
    /// Test (PlayerOrders "film"): a camera of its own looks at a place or follows a unit or building of the script for some seconds of play, at
    /// normal speed (Pace). A name that begins with "each-": the game goes on by 1/60 s a frame, however long that takes, and every frame is a picture. Several can run one after the other or at once; orders go on meanwhile. Frames: debug/uf_NN_name_mmmmmm.rgbz, as UnitFilm's.
    /// </summary>
    internal static class StageFilm
    {
        sealed class Take
        {
            public string Name;
            public float Length, T, Next, Dist, Up, Heading, Aim;
            public int Follow = -1, Member = -1, N, Frames;
            public Vector3 At;
            public bool Placed;
        }

        static readonly List<Take> Takes = new List<Take>();
        static int _n = 60;      // UnitFilm counts from 0

        internal static bool Busy => Takes.Count > 0 || UnitFilm.Unwritten > 0;

        /// <summary>follow, member = a unit or building and its first model, or -1 for the map point x, y.</summary>
        internal static void Start(string name, float seconds, int follow, int member, float x, float y, float dist, float up, float heading, float aim) =>
            Takes.Add(new Take { Name = name.Replace("_", "-"), Length = seconds, Follow = follow, Member = member, At = new Vector3(x, 0f, -y), Dist = dist, Up = up, Heading = heading, Aim = aim, N = _n++ });

        internal static void Reset() => Takes.Clear();

        internal static void Tick(float dt)
        {
            if (Takes.Count == 0) return;
            var k = Takes[0];
            if (!Pace.Ready && k.T <= 0f) return;
            bool each = k.Name.StartsWith("each-", StringComparison.Ordinal);
            if (each) Time.captureDeltaTime = 1f / 60f;
            k.T += dt;
            if (k.T >= k.Next)
            {
                bool duo = k.Name.StartsWith("duo-", StringComparison.Ordinal);
                k.Next = each ? k.T : k.T + UnitFilm.Step * (duo ? 0.45f : 0.9f);
                if (k.Follow >= 0)
                    foreach (var i in Overlay.All)
                        if ((i.Entity == k.Follow || i.Entity == k.Member) && i.Holder != null && i.Root != null)
                        {
                            var p = i.Root.position;
                            k.At = k.Placed ? Vector3.Lerp(k.At, p, 0.08f) : p;
                            k.Placed = true;
                            break;
                        }

                if (!k.Placed)
                {
                    // the ground: where the nearest of our models stands (a ray from above hits roofs and unseen boxes)
                    float best = float.MaxValue;
                    foreach (var i in Overlay.All)
                    {
                        if (i.Root == null) continue;
                        var p = i.Root.position;
                        float d = (p.x - k.At.x) * (p.x - k.At.x) + (p.z - k.At.z) * (p.z - k.At.z);
                        if (d >= best) continue;
                        best = d;
                        k.At.y = p.y;
                    }

                    // nothing of ours there (the game's own factions): any unit or building of the game
                    if (best > 40f * 40f)
                        foreach (var i in UnityEngine.Object.FindObjectsOfType<KingArt.Entities.Components.EntityInfoComponent>())
                        {
                            if (i == null || i.EntityId < 0) continue;
                            var p = i.transform.position;
                            float d = (p.x - k.At.x) * (p.x - k.At.x) + (p.z - k.At.z) * (p.z - k.At.z);
                            if (d >= best) continue;
                            best = d;
                            k.At.y = p.y;
                        }
                }

                k.Placed = true;
                var name = k.Name;
                if (duo)
                {
                    var shows = Levels.Turn(false);
                    if (shows.Length == 0) return;
                    name = k.Name.Substring(4) + "-" + shows;
                }

                float a = k.Heading * Mathf.Deg2Rad;
                UnitFilm.Frame(k.At + new Vector3(Mathf.Sin(a) * k.Dist, k.Up, Mathf.Cos(a) * k.Dist), k.At + Vector3.up * k.Aim, k.N, name, (int)(k.T * 1000f));
                k.Frames++;
                EffectWatch.Tick(k.T, k.At);
            }

            if (k.T < k.Length) return;
            if (each) Time.captureDeltaTime = 0f;
            if (k.Name.StartsWith("duo-", StringComparison.Ordinal)) Levels.Turn(true);
            Plugin.Note($"film {k.N} {k.Name}: {k.Frames} frames in {k.T:0.0} s ({UnitFilm.Dropped} dropped so far), at {k.At}");
            Takes.RemoveAt(0);
        }
    }
}
