using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using KingArt.Data;

namespace DoW4Factions
{
    /// <summary>
    /// Test (written by Arena): debug/unitcards.json, the numbers and prices of every unit the game knows, stock and pack
    /// copies alike, read through the game's own getters in a running skirmish (so its skirmish values count).
    /// </summary>
    internal static class UnitCards
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        static string F(float v) => float.IsNaN(v) || float.IsInfinity(v) ? "null" : v.ToString("0.####", Inv);
        static string S(string s) => s == null ? "null" : "\"" + s.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\"";
        static string B(bool b) => b ? "true" : "false";

        internal static void Write(string path)
        {
            int units = 0, options = 0, failed = 0;
            using var w = new StreamWriter(path, false);
            w.WriteLine("{\"options\":[");
            bool first = true;
            foreach (var kv in StructureData.DataByName)
            {
                var s = kv.Value;
                if (s == null) continue;
                foreach (var b in Units.Find<UnitBuildOptionData>(s.UnitySystemData))
                {
                    try
                    {
                        var sim = b.SimulationData;
                        if (sim == null) continue;
                        var id = b.Unit != null ? b.Unit._identifier : sim.UnitIdentifier;
                        var cost = new List<string>();
                        var c = sim.BuildCost;
                        if (c != null)
                            for (int i = 0; i < c.Length; i++) cost.Add($"{S(c[i].TypeOfResource.ToString())}:{F(c[i].Amount)}");
                        w.WriteLine($"{(first ? "" : ",")}{{\"building\":{S(kv.Key)},\"unit\":{S(id)},\"time\":{F(sim.BuildTime)},\"cost\":{{{string.Join(",", cost)}}},\"conditions\":{sim.Conditions?.Length ?? 0},\"hidden\":{B(b.AlwaysHide)}}}");
                        first = false;
                        options++;
                    }
                    catch (Exception e)
                    {
                        if (failed++ < 5) Plugin.Note($"unit cards: option of {kv.Key}: {e.Message}");
                    }
                }
            }

            w.WriteLine("],\"units\":[");
            first = true;
            foreach (var kv in UnitData.DataByName)
            {
                try
                {
                    var line = Unit(kv.Key, kv.Value);
                    if (line == null) continue;
                    w.WriteLine((first ? "" : ",") + line);
                    first = false;
                    units++;
                }
                catch (Exception e)
                {
                    if (failed++ < 5) Plugin.Note($"unit cards: {kv.Key}: {e.Message}");
                }
            }

            w.WriteLine("]}");
            Plugin.Note($"unit cards: {units} units, {options} build options, {failed} failed -> {path}");
        }

        static string Unit(string id, UnitData u)
        {
            var d = u?.SimulationData;
            if (d == null) return null;
            Packs.ToDonor.TryGetValue(id, out var donor);
            var sb = new StringBuilder();
            sb.Append($"{{\"id\":{S(id)},\"donor\":{S(donor)},\"faction\":{S(d.Faction.ToString())},\"hero\":{B(d.IsHeroUnit)},\"armor\":{d.Armor},\"invuln\":{F(d.InvulnerabilitySave)}," +
                      $"\"rating\":{d.Rating},\"vision\":{F(d.VisionRange)},\"range\":{F(d.RangedCombatRange)},\"meleeSpecialist\":{B(d.IsMeleeSpecialist)},\"style\":{S(d.DefaultStyle.ToString())}," +
                      $"\"upkeepReq\":{F(d.RequisitionUpkeep)},\"upkeepPow\":{F(d.PowerUpkeep)},\"flying\":{S(d.FlyingType.ToString())},\"tag\":{S(Tag(u.UnitySystemData))},\"members\":[");
            bool first = true;
            if (u.Models != null)
                for (int i = 0; i < u.Models.Count; i++)
                {
                    var m = u.Models[i]?.Model;
                    if (m?.SimulationData == null || u.Models[i].Amount <= 0) continue;
                    var s = m.SimulationData;
                    Member(sb, ref first, "model", m._identifier, u.Models[i].Amount, s.MaxHealth, s.RunSpeed, Tag(m.UnitySystemData), m.UnitySystemData);
                }

            if (u.Vehicles != null)
                for (int i = 0; i < u.Vehicles.Count; i++)
                {
                    var m = u.Vehicles[i]?.Vehicle;
                    if (m?.SimulationData == null || u.Vehicles[i].Amount <= 0) continue;
                    var s = m.SimulationData;
                    Member(sb, ref first, "vehicle", m._identifier, u.Vehicles[i].Amount, s.MaxHealth, s.MotionSpeed, Tag(m.UnitySystemData), m.UnitySystemData);
                }

            sb.Append("]}");
            return sb.ToString();
        }

        static string Tag(KingArt.ListWrapper.SystemDataList list)
        {
            foreach (var c in Units.Find<CombatData>(list))
                if (c.SimulationData != null) return c.SimulationData.Tag.ToString();
            return null;
        }

        static void Member(StringBuilder sb, ref bool first, string kind, string id, int n, float hp, float speed, string tag, KingArt.ListWrapper.SystemDataList list)
        {
            if (!first) sb.Append(',');
            first = false;
            sb.Append($"{{\"kind\":{S(kind)},\"id\":{S(id)},\"n\":{n},\"hp\":{F(hp)},\"speed\":{F(speed)},\"tag\":{S(tag)},\"weapons\":[");
            bool fw = true;
            foreach (var wd in Units.Find<WeaponData>(list))
            {
                var shared = wd.WeaponSharedData;
                var s = shared?.SimulationData;
                if (s == null) continue;
                if (!fw) sb.Append(',');
                fw = false;
                var eff = new List<string>();
                var l = s.DamageEfficiency;
                if (l != null)
                    for (int i = 0; i < l.Count; i++) eff.Add(F(l[i]));
                sb.Append($"{{\"id\":{S(shared._identifier)},\"usage\":{(wd.SimulationData == null ? 0 : System.Runtime.InteropServices.Marshal.ReadInt32(wd.SimulationData.Pointer, 0x38))},\"type\":{S(s.Type.ToString())},\"state\":{(int)s.EnablingState},\"main\":{B(s.MainWeapon)},\"damage\":{F(s.Damage)},\"perMinute\":{B(s.DamagePerMinute)}," +
                          $"\"blast\":{F(s.AreaBlastDamage)},\"radius\":{F(s.AreaDamageRadius)},\"perSec\":{F(s.DamagePerSec)},\"ap\":{s.ArmorPenetration},\"savePen\":{F(s.InvulnerabilitySavePenetration)}," +
                          $"\"min\":{F(s.MinRange)},\"max\":{F(s.MaxRange)},\"cooldown\":{F(s.CooldownDuration)},\"charge\":{F(s.ChargeDuration)},\"shoot\":{F(s.ShootDuration)},\"eff\":[{string.Join(",", eff)}]");
                var p = shared.Projectile?.SimulationData;
                if (p != null) sb.Append($",\"projectile\":{{\"impact\":{F(p.ImpactDamage)},\"blast\":{F(p.BlastDamage)},\"radius\":{F(p.ImpactRadius)},\"ap\":{p.ArmorPenetration}}}");
                sb.Append('}');
            }

            sb.Append("]}");
        }
    }
}
