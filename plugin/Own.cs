using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.Json;
using Assets.Code.Data.EntityOrders;
using KingArt.BattleLib.Data;
using KingArt.BattleLib.Data.Overrides;
using KingArt.Code.Data;
using KingArt.Data;
using U = UnityEngine.Object;

namespace DoW4Factions
{
    /// <summary>
    /// units.json "own": numbers of the pack's own for a unit, in place of the donor's. Without it a unit has whatever its donor has when the
    /// battle is set up, so another mod that changes the donor (a balance mod for the Lion) changes our primarchs too.
    ///
    ///   body      hp, contempt (Armour of Contempt), speed, turn            of the vehicle a commander is; of the models when there is none
    ///   unit      armor, invuln, vision, shootRange, meleeRange, attackRange, retreatTime, retreatSpeed, downedAt, rating
    ///   weapons   { donor weapon id: { damage, ap, invulnAp, minRange, maxRange, optimalRange, cooldown, blast } }
    ///   orders    abilities with a button in the command grid (retreat, reinforcement): these and no others
    ///   abilities abilities linked to the unit: these and no others (those of "abilities" with "give" come on top)
    ///   slots     upgrades that sit in a slot from the start (battle cry, charge): these and no others
    ///
    /// The values are the ones that count in a skirmish; an override of the game's for skirmishes is set to the same. The multipliers and
    /// points beside "own" (hp, damage, armor ...) work on these numbers. What an ability does has numbers in "abilities".
    /// </summary>
    internal sealed class Own
    {
        internal static readonly string[] Body = { "hp", "contempt", "speed", "turn" };
        internal static readonly string[] Unit = { "armor", "invuln", "vision", "shootRange", "meleeRange", "attackRange", "retreatTime", "retreatSpeed", "downedAt", "rating" };
        internal static readonly string[] Gun = { "damage", "ap", "invulnAp", "minRange", "maxRange", "optimalRange", "cooldown", "blast" };
        static readonly string[] Whole = { "hp", "contempt", "armor", "rating", "ap" };

        readonly Dictionary<string, float> _n = new Dictionary<string, float>(StringComparer.Ordinal);
        internal readonly Dictionary<string, Dictionary<string, float>> Weapons = new Dictionary<string, Dictionary<string, float>>(StringComparer.Ordinal);
        List<string> _orders, _abilities, _slots;

        internal static Own Read(JsonElement e, Action<string, string> bad)
        {
            if (!e.TryGetProperty("own", out var t)) return null;
            if (t.ValueKind != JsonValueKind.Object)
            {
                bad("own", "must be an object");
                return null;
            }

            var r = new Own();
            void Number(JsonProperty p, string where, Dictionary<string, float> to)
            {
                if (p.Value.ValueKind != JsonValueKind.Number) bad(where, "must be a number");
                else if (Array.IndexOf(Whole, p.Name) >= 0 && p.Value.GetDouble() != Math.Floor(p.Value.GetDouble())) bad(where, "must be a whole number");
                else if (p.Name == "hp" && p.Value.GetDouble() <= 0) bad(where, "must be above 0");
                else to[p.Name] = p.Value.GetSingle();
            }

            foreach (var p in t.EnumerateObject())
            {
                var where = "own " + p.Name;
                if (p.Name.StartsWith("_", StringComparison.Ordinal)) continue;
                if (Array.IndexOf(Body, p.Name) >= 0 || Array.IndexOf(Unit, p.Name) >= 0) Number(p, where, r._n);
                else if (p.Name == "weapons" && p.Value.ValueKind == JsonValueKind.Object)
                {
                    foreach (var w in p.Value.EnumerateObject())
                    {
                        var g = r.Weapons[w.Name] = new Dictionary<string, float>(StringComparer.Ordinal);
                        if (w.Value.ValueKind != JsonValueKind.Object) bad(where + " " + w.Name, "must be an object");
                        else
                            foreach (var k in w.Value.EnumerateObject())
                                if (Array.IndexOf(Gun, k.Name) >= 0) Number(k, $"{where} {w.Name} {k.Name}", g);
                                else bad($"{where} {w.Name} {k.Name}", "is not a number a weapon has here");
                    }
                }
                else if ((p.Name == "orders" || p.Name == "abilities" || p.Name == "slots") && p.Value.ValueKind == JsonValueKind.Array && p.Value.EnumerateArray().All(x => x.ValueKind == JsonValueKind.String))
                {
                    var l = p.Value.EnumerateArray().Select(x => x.GetString()).ToList();
                    if (p.Name == "orders") r._orders = l;
                    else if (p.Name == "abilities") r._abilities = l;
                    else r._slots = l;
                }
                else bad(where, "is not known, or not of the right kind");
            }

            return r;
        }

        // ------------------------------------------------------------------------------------------ numbers

        void F(string key, SkirmishOverrideCollection o, string over, Func<float> get, Action<float> set, List<string> log)
        {
            if (!_n.TryGetValue(key, out var v)) return;
            float x = get();
            var s = Units.SetF(o, over, "own " + key, ref x, v);
            set(x);
            if (s != null) log.Add(s);
        }

        void I(string key, SkirmishOverrideCollection o, string over, Func<int> get, Action<int> set, List<string> log)
        {
            if (!_n.TryGetValue(key, out var v)) return;
            int x = get(), n = (int)v;
            string was = o != null && o.TryGetIntOverride(over, out var ov) && ov != n ? $" (override {ov}->{n})" : null;
            var s = Units.SetI(o, over, "own " + key, ref x, n);
            set(x);
            if (s != null || was != null) log.Add((s ?? "own " + key) + was);
        }

        /// <summary>A copy of the donor's vehicle, before the multipliers.</summary>
        internal void Of(VehicleSimulationData v, List<string> log)
        {
            var o = v._skirmishOverrides;
            I("hp", o, "OVERRIDE_KEY_Health", () => v._maxHealth, x => v._maxHealth = x, log);
            I("contempt", o, "OVERRIDE_KEY_ArmourOfContempt", () => v._armourOfContempt, x => v._armourOfContempt = x, log);
            F("speed", null, null, () => v.MotionSpeed, x => v.MotionSpeed = x, log);
            F("turn", null, null, () => v.RotationSpeed, x => v.RotationSpeed = x, log);
        }

        /// <summary>A copy of one of the donor's infantry models, before the multipliers. "speed" waits for Speed.</summary>
        internal void Of(ModelSimulationData m, List<string> log)
        {
            var o = m._skirmishOverrides;
            I("hp", o, "OVERRIDE_KEY_Health", () => m._maxHealth, x => m._maxHealth = x, log);
            I("contempt", o, "OVERRIDE_KEY_ArmourOfContempt", () => m._armourOfContempt, x => m._armourOfContempt = x, log);
        }

        /// <summary>Registering works a model's speeds out from its clips: afterwards "speed" is its run, the other two follow.</summary>
        internal void Speed(ModelSimulationData m, List<string> log)
        {
            if (!_n.TryGetValue("speed", out var v) || m.RunSpeed <= 0f) return;
            float k = v / m.RunSpeed;
            if (Math.Abs(k - 1f) > 1e-4f) log.Add($"own speed {m.RunSpeed:0.##}->{v:0.##}");
            m.RunSpeed = v;
            m.ChargeSpeed *= k;
            m.CombatSpeed *= k;
        }

        internal void Of(UnitSimulationData s, List<string> log)
        {
            var o = s._skirmishOverrides;
            I("armor", o, "OVERRIDE_KEY_Armor", () => s._armor, x => s._armor = x, log);
            F("invuln", o, "OVERRIDE_KEY_InvulnerabilitySave", () => s._invulnerabilitySave, x => s._invulnerabilitySave = x, log);
            F("vision", null, null, () => s.VisionRange, x => s.VisionRange = x, log);
            F("shootRange", o, "OVERRIDE_KEY_RangedCombatRange", () => s._rangedCombatRange, x => s._rangedCombatRange = x, log);
            F("meleeRange", null, null, () => s.MeleeCombatRange, x => s.MeleeCombatRange = x, log);
            F("attackRange", null, null, () => s.RelativeAttackRange, x => s.RelativeAttackRange = x, log);
            F("retreatTime", o, "OVERRIDE_KEY_RetreatTime", () => s._forcedRetreatTime, x => s._forcedRetreatTime = x, log);
            F("retreatSpeed", null, null, () => s.RetreatSpeed, x => s.RetreatSpeed = x, log);
            F("downedAt", o, "OVERRIDE_KEY_FirstDeathHealthPercent", () => s._firstDeathHealthPercent, x => s._firstDeathHealthPercent = x, log);
            I("rating", o, "OVERRIDE_KEY_Rating", () => s._rating, x => s._rating = x, log);
        }

        /// <summary>A copy of a donor weapon, before the multipliers and before it is registered.</summary>
        internal void Of(string donorWeapon, WeaponSharedData g, List<string> log)
        {
            if (!Weapons.TryGetValue(donorWeapon, out var n)) return;
            var o = g._skirmishOverrides;
            void Set(string key, string over, Func<float> get, Action<float> set)
            {
                if (!n.TryGetValue(key, out var v)) return;
                float x = get();
                var s = Units.SetF(o, over, "own " + key, ref x, v);
                set(x);
                if (s != null) log.Add(s);
            }

            Set("damage", "OVERRIDE_KEY_Damage", () => g.Damage, x => g.Damage = x);
            Set("blast", "OVERRIDE_KEY_BlastDamage", () => g.AreaBlastDamage, x => g.AreaBlastDamage = x);
            Set("invulnAp", "OVERRIDE_KEY_InvulnerabilitySavePenetration", () => g.InvulnerabilitySavePenetration, x => g.InvulnerabilitySavePenetration = x);
            Set("minRange", null, () => g.MinRange, x => g.MinRange = x);
            Set("maxRange", "OVERRIDE_KEY_MaxRange", () => g.MaxRange, x => g.MaxRange = x);
            Set("optimalRange", null, () => g.OptimalRange, x => g.OptimalRange = x);
            Set("cooldown", "OVERRIDE_KEY_Cooldown", () => g.CooldownDuration, x => g.CooldownDuration = x);
            if (!n.TryGetValue("ap", out var ap)) return;
            int a = g.ArmorPenetration;
            var t = Units.SetI(o, "OVERRIDE_KEY_ArmorPenetration", "own ap", ref a, (int)ap);
            g.ArmorPenetration = a;
            if (t != null) log.Add(t);
        }

        // ------------------------------------------------------------------------------------------ what he can do

        /// <summary>
        /// A unit's copy whose ids are the pack's, before the rules of "abilities" add theirs. find: a copy of this pack by the donor's id.
        /// </summary>
        internal void Fit(Pack pack, UnitData u, Func<string, U> find)
        {
            var log = new List<string>();
            var list = u.UnitySystemData?._list;
            if (list == null) return;
            string Mine(string id) => pack.ToTwin.TryGetValue(id, out var t) ? t : id;
            AbstractAbilityData Ability(string id) => find(id) as AbstractAbilityData ?? (AbstractAbilityData.TryGetData(id, out var a) ? a : null);

            if (_abilities != null)
            {
                // taken out and put back in the order listed: the same list whatever the donor had
                var kept = new Dictionary<string, IAbstractSystemData>(StringComparer.Ordinal);
                var want = _abilities.Select(Mine).ToList();
                for (int i = list.Count - 1; i >= 0; i--)
                {
                    var link = list[i]?.TryCast<AbilityLinkData>();
                    if (link == null) continue;
                    var id = link.Ability?._identifier;
                    if (id != null && want.Contains(id)) kept[id] = list[i];
                    else log.Add("without " + (id ?? "an empty link"));
                    list.RemoveAt(i);
                }

                for (int n = 0; n < want.Count; n++)
                {
                    if (!kept.TryGetValue(want[n], out var link))
                    {
                        link = Ability(_abilities[n]) is { } a ? Abilities.NewLink(a) : null;
                        log.Add((link != null ? "gets back " : "CANNOT GET ") + want[n]);
                    }

                    if (link != null) list.Add(link);
                }
            }

            if (_slots != null)
            {
                var slots = Units.Find<UpgradeSlotsData>(u.UnitySystemData).FirstOrDefault()?.UpgradeSlots?._list;
                if (slots == null) log.Add("NO UPGRADE SLOTS");
                else
                {
                    var want = _slots.Select(Mine).ToList();
                    var kept = new Dictionary<string, UpgradeSlotData>(StringComparer.Ordinal);
                    for (int i = slots.Count - 1; i >= 0; i--)
                    {
                        var id = slots[i]?.PreInstalledUpgradeData?._identifier;
                        if (id == null) continue;
                        if (want.Contains(id)) kept[id] = slots[i];
                        else log.Add("without " + id);
                        slots.RemoveAt(i);
                    }

                    // before the empty places, which upgrades fill later
                    for (int n = want.Count - 1; n >= 0; n--)
                    {
                        if (!kept.TryGetValue(want[n], out var slot))
                        {
                            var carrier = find(_slots[n]) as UpgradeData ?? (UpgradeData.TryGetData(_slots[n], out var g) ? g : null);
                            slot = carrier != null ? Slot(carrier) : null;
                            log.Add((slot != null ? "gets back " : "CANNOT GET ") + want[n]);
                        }

                        if (slot != null) slots.Insert(0, slot);
                    }
                }
            }

            if (_orders != null)
                foreach (var ui in Units.Find<UIEntityData>(u.UnitySystemData))
                {
                    var grid = ui.GridElementsNew?._list;
                    if (grid == null) continue;
                    var want = _orders.Select(Mine).ToList();
                    var have = new HashSet<string>(StringComparer.Ordinal);
                    for (int i = 0; i < grid.Count; i++)
                    {
                        var orders = grid[i]?.Orders?._list;
                        for (int k = (orders?.Count ?? 0) - 1; k >= 0; k--)
                        {
                            var id = orders[k]?.TryCast<ExecuteAbilityOrder>()?.Ability?._identifier;
                            if (id == null || (want.Contains(id) && have.Add(id))) continue;
                            orders.RemoveAt(k);
                            log.Add("without the button " + id);
                        }
                    }

                    for (int n = 0; n < _orders.Count; n++)
                    {
                        if (have.Contains(want[n])) continue;
                        var from = Button(_orders[n]);
                        if (from != null)
                        {
                            if (Ability(_orders[n]) is { } a) from.Orders._list[0].Cast<ExecuteAbilityOrder>().Ability = a;
                            // into the place it left empty, else where the list has it
                            int at = 0;
                            while (at < grid.Count && (grid[at]?.Orders?._list?.Count ?? 0) > 0) at++;
                            if (at < grid.Count) grid[at] = from;
                            else grid.Insert(Math.Min(n, grid.Count), from);
                        }

                        log.Add((from != null ? "gets back the button " : "CANNOT GET THE BUTTON ") + want[n]);
                    }
                }

            Plugin.Note($"own {u._identifier}: {(log.Count == 0 ? "abilities, slots and buttons as listed" : string.Join("; ", log))}");
        }

        /// <summary>By name, not by the table's order: that depends on what was loaded before.</summary>
        static IEnumerable<string> StockUnits()
        {
            var r = new List<string>();
            foreach (var kv in UnitData.DataByName)
                if (kv.Value != null && !Packs.ToDonor.ContainsKey(kv.Key)) r.Add(kv.Key);
            return r.OrderBy(x => x, StringComparer.Ordinal);
        }

        /// <summary>A slot that holds an upgrade from the start and offers that one alone, as the Lion's do: a copy of such a slot of a unit of the game's.</summary>
        static UpgradeSlotData Slot(UpgradeData carrier)
        {
            static int Fits(UpgradeSlotsData s)
            {
                for (int i = 0; i < (s.UpgradeSlots?._list?.Count ?? 0); i++)
                    if (s.UpgradeSlots._list[i] is { } x && x.PreInstalledUpgradeData?._identifier is { } id && x.AvailableUpgradeOptions?._list?.Count == 1 &&
                        x.AvailableUpgradeOptions._list[0]?.Upgrade?._identifier == id) return i;
                return -1;
            }

            foreach (var id in StockUnits())
            {
                if (!UnitData.TryGetData(id, out var unit) || unit?.UnitySystemData == null || !Units.Find<UpgradeSlotsData>(unit.UnitySystemData).Any(x => Fits(x) >= 0)) continue;
                foreach (var s in Units.Find<UpgradeSlotsData>(U.Instantiate(unit).UnitySystemData))
                {
                    int n = Fits(s);
                    if (n < 0) continue;
                    var slot = s.UpgradeSlots._list[n];
                    slot.SlotTag = carrier.SimulationData.SlotTag;
                    slot.PreInstalledUpgradeData = carrier;
                    slot.AvailableUpgradeOptions._list[0].Upgrade = carrier;
                    return slot;
                }
            }

            return Abilities.NewSlot(carrier);
        }

        /// <summary>A place of the command grid with this ability and nothing else in it, out of a copy of a unit of the game's that has one.</summary>
        static CommandGridElement Button(string ability)
        {
            foreach (var id in StockUnits())
            {
                if (!UnitData.TryGetData(id, out var unit) || !Has(unit, ability)) continue;
                foreach (var ui in Units.Find<UIEntityData>(U.Instantiate(unit).UnitySystemData))
                    for (int i = 0; i < (ui.GridElementsNew?._list?.Count ?? 0); i++)
                        if (Holds(ui.GridElementsNew._list[i], ability)) return ui.GridElementsNew._list[i];
            }

            return null;

            static bool Has(UnitData unit, string ability)
            {
                foreach (var ui in Units.Find<UIEntityData>(unit?.UnitySystemData))
                    for (int i = 0; i < (ui.GridElementsNew?._list?.Count ?? 0); i++)
                        if (Holds(ui.GridElementsNew._list[i], ability)) return true;
                return false;
            }

            static bool Holds(CommandGridElement e, string ability) => e?.Orders?._list?.Count == 1 && e.Orders._list[0]?.TryCast<ExecuteAbilityOrder>()?.Ability?._identifier == ability;
        }

        // ------------------------------------------------------------------------------------------ [Test] DonorDrift

        /// <summary>[Test] DonorDrift: the Lion is changed the way a balance mod does it, before anything is copied from him.</summary>
        internal static bool Drift;
        static bool _drifted;
        /// <summary>[Test] DonorDriftAlso: more of the game's units, by id.</summary>
        internal static string[] DriftAlso = Array.Empty<string>();

        /// <summary>Everything of the unit that a balance mod could touch gets another value, in the entry and in what the battle uses.</summary>
        static void DriftUnit(string id)
        {
            if (!UnitData.TryGetData(id, out var u) || u == null)
            {
                Plugin.Note("donor drift: the game has no " + id);
                return;
            }

            var log = new List<string>();
            var s = u.SimulationData;
            var unit = new Own();
            foreach (var (k, v) in new[] { ("armor", s._armor + 4f), ("invuln", 0.4f), ("vision", s.VisionRange / 2), ("shootRange", 25f), ("meleeRange", 9f), ("attackRange", -9f), ("retreatTime", 40f), ("retreatSpeed", 3f), ("downedAt", 40f), ("rating", 9f) }) unit._n[k] = v;
            unit.Of(s, log);
            s._requisitionUpkeep = 99f;
            s.IsMeleeSpecialist = !s.IsMeleeSpecialist;
            foreach (var p in Units.Find<PopulationCostOptionData>(u.UnitySystemData)) log.Add("population " + (p.SimulationData._amount = 7));
            foreach (var m in u.Models)
            {
                m.Amount += 3;
                var ms = m.Model.SimulationData;
                unit._n["hp"] = ms._maxHealth * 3;
                unit._n["contempt"] = 77;
                unit.Of(ms, log);
                ms.BodyMass *= 2;
                m.Model.RunSpeed = ms.RunSpeed = 2f;
                m.Model.ChargeSpeed = ms.ChargeSpeed = 2f;
                m.Model.CombatSpeed = ms.CombatSpeed = 2f;
                foreach (var w in Units.Find<WeaponData>(m.Model.UnitySystemData))
                {
                    if (w.WeaponSharedData is not { } g) continue;
                    unit.Weapons[g._identifier] = new Dictionary<string, float> { ["damage"] = g.Damage * 5, ["ap"] = 9, ["maxRange"] = 11f, ["cooldown"] = 8f, ["blast"] = 30f };
                    unit.Of(g._identifier, g, log);
                    g.Register();
                }
            }

            if (u.VeterancyData is { } vet)
            {
                for (int i = 0; i < vet.RequiredExperiencePerLevel.Length; i++) vet.RequiredExperiencePerLevel[i] = new RequiredExperience { ExperiencePoints = 50 };
                vet.Register();
                log.Add("veterancy at 50 points a level");
            }

            foreach (var kv in StructureData.DataByName)
                foreach (var b in Units.Find<UnitBuildOptionData>(kv.Value?.UnitySystemData))
                    if (b.Unit?._identifier == id && b.SimulationData != null) Units.SetPrice(b.SimulationData, new[] { 999f, 99f }, 99f);
            Plugin.Note($"donor drift: {id}: {string.Join("; ", log)}; upkeep 99, price 999 + 99");
        }

        internal static void TestDrift()
        {
            if (!Drift || _drifted || !UnitData.TryGetData("unit_spm_primarch_lion", out var lion) || lion == null) return;
            _drifted = true;
            var log = new List<string>();
            var other = new Own { _orders = new List<string> { "abi_com_retreat" }, _abilities = new List<string>(), _slots = new List<string> { "upg_spm_lion_battlecry" } };
            foreach (var (k, v) in new[] { ("hp", 10000f), ("contempt", 100f), ("speed", 7f), ("turn", 500f), ("armor", 9f), ("invuln", 0.35f), ("vision", 50f), ("retreatTime", 20f), ("rating", 12f), ("meleeRange", 9f) }) other._n[k] = v;
            other.Weapons["wpn_spm_primarch_melee"] = new Dictionary<string, float> { ["damage"] = 1350f, ["ap"] = 6f };
            other.Weapons["wpn_spm_primarch_charge"] = new Dictionary<string, float> { ["damage"] = 100f, ["maxRange"] = 20f };
            other.Of(lion.SimulationData, log);
            var body = lion.Vehicles[0].Vehicle;
            other.Of(body.SimulationData, log);
            foreach (var w in Units.Find<WeaponData>(body.UnitySystemData))
                if (w.WeaponSharedData is { } g)
                {
                    other.Of(g._identifier, g, log);
                    g.Register();
                }

            foreach (var (id, seconds) in new[] { ("abi_spm_lion_battlecry", 240f), ("abi_spm_lion_charge", 90f) })
                if (AbstractAbilityData.TryGetData(id, out var a) && a.GetSimulationData() is { } sim)
                {
                    log.Add($"{id} cooldown {sim._cooldown:0.#}->{seconds:0.#}");
                    sim._cooldown = seconds;
                }

            Plugin.Note("donor drift: " + string.Join("; ", log));
            foreach (var id in DriftAlso) DriftUnit(id);
            other.Fit(new Pack { Id = "drift" }, lion, _ => null);
        }
    }
}
