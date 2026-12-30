using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using KingArt.BattleLib.Combat;
using KingArt.BattleLib.Data;
using KingArt.Data;
using KingArt.ListWrapper;

namespace DoW4Factions
{
    /// <summary>
    /// How a squad fights and hides, units.json keys of a unit or a stats rule:
    ///   "stealth"  true / false / [invisible, concealed]: the ranges the game's own Stealth units have (40 and 15 m), or none.
    ///              Both sides of it: the ranges in the combat data and the "Stealth" entry in the unit panel. A commander loses
    ///              the upgrade that hides the squad he has joined too, unless the pack puts another ability into it.
    ///   "style"    "melee" / "ranged": what the squad does when it appears, before anybody switches it.
    ///   "silent"   true, or donor weapon id prefixes: guns the model does not carry never fire. true = every gun the squad comes
    ///              with, not what it buys later and not the weapons of its abilities.
    /// A squad that starts in melee and has no gun left that fires cannot be switched to shooting: it would stand there.
    /// </summary>
    internal static class Fighting
    {
        const string Shown = "upg_spm_phoboscptuniq_stealth", Shared = "upg_spm_phoboscptuniq_attach_buff_stealth", SharedAbility = "abi_spm_phoboscptuniq_attach_buff_stealth";
        internal const float Invisible = 40f, Concealed = 15f;

        internal static void Read(JsonElement e, Units.Spec s, Action<string, string> bad)
        {
            if (e.TryGetProperty("stealth", out var st))
            {
                bool Metres(JsonElement x) => x.ValueKind == JsonValueKind.Number && x.GetSingle() > 0f && x.GetSingle() <= 200f;
                if (st.ValueKind == JsonValueKind.True) s.Stealth = new[] { Invisible, Concealed };
                else if (st.ValueKind == JsonValueKind.False) s.Stealth = Array.Empty<float>();
                else if (st.ValueKind == JsonValueKind.Array && st.GetArrayLength() == 2 && Metres(st[0]) && Metres(st[1])) s.Stealth = new[] { st[0].GetSingle(), st[1].GetSingle() };
                else bad("stealth", "must be true, false or [invisible, concealed] in metres");
            }

            if (e.TryGetProperty("style", out var y))
            {
                var name = y.ValueKind == JsonValueKind.String ? y.GetString() : null;
                if (name == "melee") s.Style = CombatStyle.Melee;
                else if (name == "ranged") s.Style = CombatStyle.Ranged;
                else bad("style", "must be \"melee\" or \"ranged\"");
            }

            if (e.TryGetProperty("silent", out var q))
            {
                if (q.ValueKind == JsonValueKind.True) s.Silent = new[] { "*" };
                else if (q.ValueKind == JsonValueKind.Array && q.EnumerateArray().All(x => x.ValueKind == JsonValueKind.String)) s.Silent = q.EnumerateArray().Select(x => x.GetString()).ToArray();
                else if (q.ValueKind != JsonValueKind.False) bad("silent", "must be true or a list of donor weapon ids");
            }
        }

        /// <summary>The stealth ranges in one combat data entry of a clone. A unit's own entry gets them, others only lose them.</summary>
        internal static void Ranges(Units.Spec spec, CombatSimulationData cs, bool unit, List<string> parts)
        {
            if (spec.Stealth == null) return;
            bool none = spec.Stealth.Length == 0;
            if (none ? cs.InvisibleRange <= 0f && cs.ConcealedRange <= 0f : !unit) return;
            float i0 = cs.InvisibleRange, c0 = cs.ConcealedRange;
            cs.InvisibleRange = none ? -1f : spec.Stealth[0];
            cs.ConcealedRange = none ? -1f : spec.Stealth[1];
            // hit while hidden: 30 % less, as every Stealth unit of the game has it
            if (!none && Math.Abs(cs.ConcealedIncomingDamageModifier) < 1e-6f) cs.ConcealedIncomingDamageModifier = -0.3f;
            parts.Add($"stealth {i0:0.#}/{c0:0.#}->{cs.InvisibleRange:0.#}/{cs.ConcealedRange:0.#}");
        }

        /// <summary>The unit panel's side of Stealth. The ids in the clone are still the game's.</summary>
        internal static void Panel(Pack pack, Units.Spec spec, UnitData u, List<string> log)
        {
            if (spec.Stealth == null) return;
            var slots = Units.Find<UpgradeSlotsData>(u.UnitySystemData).FirstOrDefault()?.UpgradeSlots?._list;
            if (slots == null)
            {
                if (spec.Stealth.Length > 0) log.Add("stealth: no upgrade slots, so nothing in the panel says so");
                return;
            }

            int shown = -1;
            for (int i = 0; i < slots.Count; i++)
                if (slots[i]?.PreInstalledUpgradeData?._identifier == Shown) shown = i;
            if (spec.Stealth.Length > 0)
            {
                if (shown >= 0) return;
                var slot = UpgradeData.TryGetData(Shown, out var g) && g != null ? Abilities.NewSlot(g) : null;
                if (slot == null) return;
                slots.Add(slot);
                log.Add("stealth shown in slot " + slots.Count);
                return;
            }

            if (shown >= 0)
            {
                slots.RemoveAt(shown);
                log.Add("stealth taken out of the panel");
            }

            if (pack.Abilities.Exists(r => r.Id == SharedAbility && r.Like != null)) return;
            foreach (var slot in slots)
            {
                var o = slot?.AvailableUpgradeOptions?._list;
                for (int k = (o?.Count ?? 0) - 1; k >= 0; k--)
                    if (o[k]?.Upgrade?._identifier == Shared)
                    {
                        o.RemoveAt(k);
                        log.Add("does not offer to hide his squad");
                    }
            }
        }

        /// <summary>Guns that never fire: their entries in the clone's list start switched off, as the game has it for some of its own.</summary>
        internal static void Silence(Units.Spec spec, SystemDataList list, SystemDataList srcList, string where, bool bought, List<string> log)
        {
            if (spec.Silent == null || list == null) return;
            var donor = new HashSet<IntPtr>();
            foreach (var w in Units.Find<WeaponData>(srcList))
                if (w.SimulationData != null) donor.Add(w.SimulationData.Pointer);
            foreach (var w in Units.Find<WeaponData>(list))
            {
                var ws = w.WeaponSharedData;
                var sim = w.SimulationData;
                if (ws == null || sim == null) continue;
                bool all = spec.Silent.Length == 1 && spec.Silent[0] == "*";
                if (all ? bought || !Gun(ws) : !spec.Silent.Any(x => ws._identifier.StartsWith(x, StringComparison.Ordinal))) continue;
                if (donor.Contains(sim.Pointer))
                {
                    log.Add($"{where}: {ws._identifier} is shared with the donor: goes on firing");
                    continue;
                }

                sim.Enabled = false;
                log.Add($"{where}: {ws._identifier} silent");
            }
        }

        static bool Gun(WeaponSharedData ws)
        {
            var t = ws.SimulationData?.Type;
            return t == CombatInteractionType.Ranged || t == CombatInteractionType.SecondaryRanged;
        }

        /// <summary>
        /// After the models are made: what the squad starts as, and whether it can be switched. The latter stands in the object itself:
        /// UnitData.Register copies that field over the one in the simulation data.
        /// </summary>
        internal static void Style(Units.Spec spec, UnitData u, List<string> log)
        {
            if (spec.Style == null) return;
            var s = u.SimulationData;
            var (d0, c0) = (s.DefaultStyle, u.CombatStyleChange);
            s.DefaultStyle = spec.Style.Value;
            bool fires = false;
            void Look(SystemDataList list)
            {
                foreach (var w in Units.Find<WeaponData>(list))
                    if (w.WeaponSharedData != null && Gun(w.WeaponSharedData) && w.SimulationData?.Enabled != false) fires = true;
            }

            for (int i = 0; i < u.Models.Count; i++) Look(u.Models[i]?.Model?.UnitySystemData);
            for (int i = 0; i < u.Vehicles.Count; i++) Look(u.Vehicles[i]?.Vehicle?.UnitySystemData);
            if (spec.Style == CombatStyle.Melee && !fires) u.CombatStyleChange = CombatStyleChange.Forbidden;
            // the other way round the donor may forbid what the pack wants
            else if (spec.Style != d0 && c0 == CombatStyleChange.Forbidden) u.CombatStyleChange = CombatStyleChange.DependingOnWeapons;
            s.CombatStyleChange = u.CombatStyleChange;
            log.Add($"starts {d0}->{s.DefaultStyle}, switching {c0}->{u.CombatStyleChange}");
        }

        internal static string Describe(Units.Spec s) =>
            (s.Stealth == null ? "" : s.Stealth.Length == 0 ? " stealth none" : $" stealth {s.Stealth[0]:0.#}/{s.Stealth[1]:0.#}") +
            (s.Style == null ? "" : " starts " + s.Style) + (s.Silent == null ? "" : " silent " + string.Join(",", s.Silent));

        /// <summary>Census and the test order "members": what hides the squad, its style and which of its weapons may fire, from the live battle.</summary>
        internal static string Live(int unit)
        {
            var b = KingArt.BattleLib.Battle.BehaviourSystem.GetBehaviour(unit);
            var cs = KingArt.BattleLib.Battle.CombatSystem;
            var guns = new Il2CppSystem.Collections.Generic.List<WeaponModelId>();
            cs.FillAllWeaponIdsInto(unit, WeaponIterationMode.IncludeMembers, guns);
            var n = new SortedDictionary<string, int>(StringComparer.Ordinal);
            for (int i = 0; i < guns.Count; i++)
            {
                var w = cs.GetWeapon(guns[i]);
                var key = w.Identifier + (w._disableRequestCount > 0 ? " off" : " on");
                n[key] = n.TryGetValue(key, out int had) ? had + 1 : 1;
            }

            var hidden = "";
            if (cs.TryGetDamageModelId(unit, out var id) && cs.TryGetDamageModel(id, out var dm) && dm != null)
            {
                dm.DetermineVisibilityStatUsage(out float conc, out float inv);
                hidden = inv > 0f || conc > 0f ? $"stealth {inv:0.#}/{conc:0.#}, " : "no stealth, ";
            }

            return hidden + $"style {b?.CurrentCombatStyle}{(b?.CanChangeCombatStyle == true ? "" : " (fixed)")}, weapons {string.Join(", ", n.Select(x => x.Value + " " + x.Key))}";
        }
    }
}
