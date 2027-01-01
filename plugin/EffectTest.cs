using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using KingArt.BattleLib;
using KingArt.BattleLib.Combat;
using KingArt.Config;
using KingArt.Dow.Pool;
using KingArt.Effects;
using KingArt.VFX.Pooling;
using KingArt.VisualWeapon;
using UnityEngine;
using UnityEngine.AddressableAssets;

namespace DoW4Factions
{
    /// <summary>
    /// Test: the catalogue of the game's effects (docs/effects-plan.md), by PlayerOrders.
    ///   guns a,b,c x y seconds   each gun of the game (id or look; "~#rrggbb" after it = in that colour, "~noflash") fires along a lane of its own, 24 m from left to right, with its hit
    ///   "=name/gun" in place of a gun: that gun as the line of a pack's effects.json shows it whose "gun" is that name (what a look costs: tools/effect_price.py); "~every1.2" = seconds from shot to shot
    ///   fx a,b,c x y seconds [size]   effects by asset id ("~#rrggbb", "~x0.5" and "~form:light=0_rate=0.5" after it = colour, size and form), six in a row, started again every 1.5 s
    /// The log says where on the screen each one stands, for the captions (tools/effect_sheet.py).
    /// </summary>
    internal static class EffectTest
    {
        /// <summary>The script has "guns" in it: Shots is hooked without a pack that has shots of its own.</summary>
        internal static bool Asked => PlayerOrders.Script.Contains(" guns ");
        /// <summary>For Pace: something is being shown.</summary>
        internal static bool Busy => Lanes.Count > 0 || Spots.Count > 0;
        const float Long = 24f, Apart = 3.6f, Grid = 9f;

        sealed class Lane
        {
            public string Name;
            public VisualWeaponProjectile Look;
            public bool Beam;
            public Transform From;
            public Vector3 To;
            public float Next, HitAt = -1f, Until, Every;
            /// <summary>A single shot shown as a beam: it stands so long, then there is nothing until the next one.</summary>
            public float Stands;
            public int Id;
        }

        sealed class Spot
        {
            public AssetReferenceGameObject What;
            public Vector3 At;
            public float Next, Until, Size;
            public AbstractPooledVFX Now;
        }

        static readonly List<Lane> Lanes = new List<Lane>();
        static readonly List<Spot> Spots = new List<Spot>();
        static int _id = 1900000000, _errors;

        /// <summary>A place on the ground seen from the camera: metres to the right and up the screen from a point a little above its middle.</summary>
        static Vector3 World(float right, float up)
        {
            var c = Camera.main;
            float floor = 0f;
            foreach (var i in Overlay.Drawn) if (i.Root != null && !i.Ghost) { floor = i.Root.position.y; break; }
            var ray = c.ViewportPointToRay(new Vector3(0.52f, 0.56f, 0f));
            var mid = ray.origin + ray.direction * ((floor - ray.origin.y) / ray.direction.y);
            var r = c.transform.right;
            r.y = 0f;
            r.Normalize();
            var f = Vector3.Cross(r, Vector3.up);
            return mid + r * right + f * up;
        }

        static string Screen(Vector3 p)
        {
            var c = Camera.main;
            if (c == null) return "?";
            var s = c.WorldToScreenPoint(p);
            return FormattableString.Invariant($"{s.x / c.pixelWidth:0.000};{1f - s.y / c.pixelHeight:0.000}");
        }

        internal static void Guns(string names, float x, float y, float seconds)
        {
            Stop();
            int n = 0;
            var l = names.Split(',');
            foreach (var name in l)
            {
                try
                {
                    var p = name.Split('~');
                    ShotRule rule = null;
                    if (p[0][0] == '=')
                    {
                        var q = p[0].Substring(1).Split('/');
                        rule = Packs.All.SelectMany(k => k.Effects.Shots).FirstOrDefault(r => r.Guns.Any(g => g.IsMatch(q[0])));
                        if (rule == null) { Plugin.Note($"effect test: no line {q[0]}"); continue; }
                        p[0] = q[1];
                    }

                    float every = 0f;
                    var w = Shots.Weapon(p[0]);
                    if (w?.VisualWeapon == null) { Plugin.Note($"effect test: no gun {p[0]}"); continue; }
                    EffectColour.Tone tone = null;
                    bool flash = true;
                    foreach (var o in p.Skip(1)) if (o == "noflash") flash = false; else if (o.StartsWith("every", StringComparison.Ordinal)) every = float.Parse(o.Substring(5), CultureInfo.InvariantCulture); else tone = EffectColour.Parse(o.Replace('_', ' '));
                    var look = rule != null ? Shots.Look(rule, (rule.Like == null ? w : Shots.Weapon(rule.Like)).VisualWeapon, w.VisualWeapon) : tone == null && flash ? w.VisualWeapon : Shots.Wear(w.VisualWeapon, tone, flash, null, null);
                    float yy = ((l.Length - 1) / 2f - n) * Apart;
                    var go = new GameObject("dow4f_test_gun");
                    go.transform.position = World(-Long / 2f, yy) + Vector3.up * 1.4f;
                    var to = World(Long / 2f, yy) + Vector3.up * 1.2f;
                    go.transform.rotation = Quaternion.LookRotation(to - go.transform.position);
                    Lanes.Add(new Lane { Name = name, Look = look, Beam = look.TryCast<VisualWeaponBeam>() != null, From = go.transform, To = to, Next = Time.time + 0.03f * n, Until = Time.time + seconds, Id = _id++, Every = every, Stands = every > 0f && rule != null ? rule.BeamMax : 0f });
                    Plugin.Note($"effect test: gun {name} ({w.VisualWeapon.name}) at {Screen(go.transform.position)} to {Screen(to)}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"effect test: gun {name}: {e}");
                }

                n++;
            }
        }

        internal static void Fx(string ids, float x, float y, float seconds, float size)
        {
            Stop();
            int n = 0;
            var l = ids.Split(',');
            int rows = (l.Length + 5) / 6;
            foreach (var id in l)
            {
                try
                {
                    var p = id.Split('~');
                    var r = new AssetReferenceGameObject(p[0]);
                    EffectColour.Tone tone = null;
                    float by = 1f;
                    EffectColour.Form form = null;
                    foreach (var o in p.Skip(1)) if (o.StartsWith("form:", StringComparison.Ordinal)) form = EffectColour.Form.Parse(o.Substring(5).Replace('_', ' ')); else if (o[0] == 'x') by = float.Parse(o.Substring(1), CultureInfo.InvariantCulture); else tone = EffectColour.Parse(o.Replace('_', ' '));
                    r = EffectColour.Of(r, tone, form ?? EffectColour.Form.Scale(by));
                    var at = World((n % 6 - 2.5f) * Grid, ((rows - 1) / 2f - n / 6) * Grid);
                    Spots.Add(new Spot { What = r, At = at, Next = Time.time, Until = Time.time + seconds, Size = size });
                    Plugin.Note($"effect test: fx {id} at {Screen(at)}");
                }
                catch (Exception e)
                {
                    Plugin.Note($"effect test: fx {id}: {e.Message}");
                }

                n++;
            }
        }

        static void Stop()
        {
            foreach (var l in Lanes) End(l);
            Lanes.Clear();
            foreach (var s in Spots) End(s);
            Spots.Clear();
        }

        static EffectManager Manager => ModelInstanceVfxController.EffectManager.Cast<EffectManager>();

        static VisualWeaponSourceId Source(Lane l) => new VisualWeaponSourceId((WeaponModelId)l.Id, l.Id, 0);

        static void End(Lane l)
        {
            try
            {
                if (l.Beam && l.HitAt >= 0f) Manager.StopPersistentAttack(Source(l), -1f);
                if (l.From != null) UnityEngine.Object.Destroy(l.From.gameObject, 3f);
            }
            catch (Exception e) { Fail(e); }
        }

        static void End(Spot s)
        {
            try { s.Now?.Stop(); } catch (Exception e) { Fail(e); }
            s.Now = null;
        }

        static void Fail(Exception e)
        {
            if (_errors++ < 10) Plugin.Note("effect test: " + e);
        }

        internal static void Tick()
        {
            if (Lanes.Count == 0 && Spots.Count == 0) return;
            float t = Time.time;
            for (int i = Lanes.Count - 1; i >= 0; i--)
            {
                var l = Lanes[i];
                try
                {
                    if (t > l.Until)
                    {
                        End(l);
                        Lanes.RemoveAt(i);
                        continue;
                    }

                    var way = l.To - l.From.position;
                    if (l.Beam)
                    {
                        if (l.Stands > 0f && l.HitAt >= 0f && t > l.HitAt + l.Stands)
                        {
                            Manager.StopPersistentAttack(Source(l), -1f);
                            l.HitAt = -1f;
                            l.Next = Math.Max(t + 0.02f, l.Next);
                        }

                        if (l.HitAt < 0f && (l.Stands == 0f || t >= l.Next))
                        {
                            if (l.Stands > 0f)
                            {
                                l.Next = t + l.Every;
                                Hit(l, way);
                            }

                            Manager.StartPersistentAttack(Source(l), l.From, l.To, l.Look, 60f);
                            l.HitAt = t;
                        }
                    }
                    else
                    {
                        if (l.HitAt >= 0f && t >= l.HitAt)
                        {
                            l.HitAt = -1f;
                            Hit(l, way);
                        }

                        if (t >= l.Next)
                        {
                            float v = Math.Max(20f, l.Look.ProjectileVelocity);
                            Manager.TriggerProjectileWeapon(l.Look, l.From, way, v, way.magnitude / v, WeaponEffectType.Projectile);
                            l.HitAt = t + way.magnitude / v;
                            l.Next = t + (l.Every > 0f ? l.Every : 0.3f);
                        }
                    }

                    if (l.Beam && l.Stands == 0f && t >= l.Next)
                    {
                        l.Next = t + 0.4f;
                        Hit(l, way);
                    }
                }
                catch (Exception e)
                {
                    Fail(e);
                    Lanes.RemoveAt(i);
                }
            }

            for (int i = Spots.Count - 1; i >= 0; i--)
            {
                var s = Spots[i];
                try
                {
                    if (t > s.Until)
                    {
                        End(s);
                        Spots.RemoveAt(i);
                        continue;
                    }

                    if (t < s.Next) continue;
                    s.Next = t + 1.5f;
                    if (s.Now != null && s.Now.gameObject.activeInHierarchy) continue;
                    s.Now = ModelInstanceVfxController.EffectManager.SpawnVisualEffect(s.What, s.At, Vector3.forward, Vector3.one * s.Size, -1f);
                }
                catch (Exception e)
                {
                    Fail(e);
                    Spots.RemoveAt(i);
                }
            }
        }

        static void Hit(Lane l, Vector3 way)
        {
            var a = l.Look.ShurikenImpactEffectsAssignments ?? l.Look.VisualEffectImpactAssignments;
            var r = a?.GetAssetReferenceNonRandom(KingArt.Config.MaterialType.ENV_Metal);
            if (r != null) Manager.SpawnImpactEffect(r, l.To, -way.normalized, 0f, false);
        }
    }
}
