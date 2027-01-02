using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Abilities;
using KingArt.BattleLib.Entities.Control;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Production;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// Units that carry squads (docs/transports-plan.md). units.json, on a unit's own entry, an "extra" or a "stats" rule:
    ///
    ///   "transport": { "squads": 1 }    room for so many squads of the same player; the unit gets the button "Unload"
    ///   "boards": false                 this unit is never carried (cavalry and bikes: the game calls them infantry)
    ///
    /// The game's own Space Marines and Orks have transports too, without tables: StockTransports.cs.
    ///
    /// Orders are commands of the game, so they are in the recorded stream and reach every client the usual way:
    ///   boarding    MoveCommand with the carrier as its target entity. The stock game sends one like it for a building.
    ///   unloading   UseAbilityCommand of an ability without any effect of its own, "abi_&lt;pack&gt;_unload".
    /// Everything else happens on the simulation thread from what the simulation itself holds, the same on every client:
    /// a squad that is on its way to a carrier and has reached it goes into ReserveSystem, which takes it off the field and
    /// keeps it whole. DeployTypeId, a text the game saves with every reservist, says whose passenger it is.
    ///
    /// Slots with a real reserve (Space Marine rules: drop pods, Thunderhawk relay): the reserve bar never hears of a passenger, because the
    /// view's list of reservists is not told (NoReservist). The computer player's DeployPlanner takes only records that use a reserve place, and a
    /// passenger's does not. The squad's card stays in the unit bar, grey (UnitBar).
    ///
    /// Reach(), PutIn() and LetOut() know nothing of vehicles: a building that takes squads can use them too.
    /// What a computer player does with them: TransportsAi.cs.
    /// </summary>
    internal static partial class Transports
    {
        const string Mark = "dow4factions_in_";
        const int Every = 4;                 // ticks between two looks at all units (16 ticks a second)
        const float Gap = 5f;                // metres between the two outlines at which a squad climbs in while it still walks
        const float End = 12f;               // the same for one that has got as near as its path leads
        const float Hurt = 0.4f;             // share of its health a squad loses when its carrier is destroyed under it
        const int Slots = 8;
        /// <summary>A stock ability of the kind that is over at once; its effects are left out.</summary>
        const string Like = "abi_nec_tristalker_weapon_mode_toggle";
        const string Picture = "IngameHUDAtlas$$Icon_Deploy";

        internal static string AbilityId(Pack p) => "abi" + p.Infix + "unload";

        // ------------------------------------------------------------------------------------------ tables

        /// <summary>After units.json is read: one more ability rule, for the pack's units that carry.</summary>
        internal static void AddRule(Pack p)
        {
            var give = new List<string>();
            foreach (var s in p.Native.Extra)
                if (s.Room > 0) give.Add(s.Id);
            foreach (var s in p.Specs)
                if (s.Room > 0) give.Add(s.Id);
            foreach (var (prefix, rule) in p.StatRules)
                if (rule.Room > 0) give.Add(prefix);
            if (give.Count == 0) return;
            var r = new AbilityRule { Id = AbilityId(p), Own = true, Like = Like, Icon = Picture };
            r.Give.AddRange(give);
            foreach (var x in new[] { "SetWeaponsEnabled", "SetAnimatorParameter", "SwitchWeapon", "ToggleAlternativeUpgradeIcon" }) r.Without.Add(x);
            p.Abilities.Add(r);
            p.Carries = true;
            Plugin.Note($"{p.Id}: transports: {string.Join(", ", give)}");
        }

        /// <summary>After names.json is read: the button's words, unless the pack has its own.</summary>
        internal static void AddTexts(Pack p)
        {
            if (!p.Carries) return;
            p.Names.TryAdd("tooltip_" + AbilityId(p) + "_title", "Unload");
            p.Names.TryAdd("tooltip_" + AbilityId(p) + "_content", "Everybody inside gets out. To board, select infantry and right-click the transport.");
        }

        /// <summary>The pack a slot plays, or what stands for it on a slot of the game's own Space Marines or Orks.</summary>
        static Pack Side(int slot) => Packs.ForSlot(slot) ?? StockTransports.ForSlot(slot);

        /// <summary>What the tables say about a unit; null = nothing.</summary>
        static Units.Spec SpecOf(int slot, string unit)
        {
            var p = Packs.ForSlot(slot);
            if (unit == null) return null;
            if (p == null) return StockTransports.ForSlot(slot)?.SpecForDonor(unit);
            return p.Native.Extra.Find(x => x.Id == unit) ?? (Packs.ToDonor.TryGetValue(unit, out var donor) ? p.SpecForDonor(donor) : null);
        }

        // ------------------------------------------------------------------------------------------ hooks

        internal static void Install(Harmony h)
        {
            bool Hook(Type t, string method, string prefix, string postfix)
            {
                try
                {
                    h.Patch(AccessTools.Method(t, method), prefix: prefix == null ? null : new HarmonyMethod(typeof(Transports), prefix), postfix: postfix == null ? null : new HarmonyMethod(typeof(Transports), postfix));
                    Plugin.Note($"hooked {t.Name}.{method} (transports)");
                    return true;
                }
                catch (Exception e)
                {
                    // these words put it on Plugin.NotHooked, which the lobby gate compares
                    Plugin.Note($"could not hook {t.Name}.{method}: {e.Message} (transports: the hooks after it are left out too)");
                    return false;
                }
            }

            // Battle.ComputeTick calls Process once a tick, right before the tick's actions (among them the game's own way into the reserve)
            _ = Hook(typeof(KingArt.BattleLib.Control.ActionLauncher), "Process", null, nameof(EachTick))
                && Hook(typeof(KingArt.BattleLib.Public.Abilities.AutoAbilitySystem), "HandleAbilityStartedMessage", null, nameof(AbilityStarted))
                && Hook(typeof(KingArt.BattleLib.Control.MoveCommandExecutor), "Execute", null, nameof(Sent))
                && Hook(typeof(KingArt.BattleLib.AI.SkirmishAIPlanner), "FindAvailableUnits", null, nameof(NotForThePlan))
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "RightMouseButton", nameof(RightClick), null)
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "UpdateCursorState", null, nameof(Cursor))
                && Hook(typeof(KingArt.Audio.ShoutTriggerListener), "UnitPlacedInReserved", nameof(ReserveVoice), null)
                && Hook(typeof(KingArt.BattleLib.Actors.Production.ReserveSystemActor), "HandleReservistDeployableMessage", nameof(NoReservist), null)
                && Hook(typeof(KingArt.UI.ViewModels.InGameHudViewModel), "RemoveFromUnitBarAndResize", nameof(KeepCard), null)
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.UnitCardModuleViewModel), "Update", null, nameof(UnitBar))
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel), "SelectUnit", nameof(CarrierInstead), nameof(CardAgain))
                && Hook(typeof(KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel), "FocusUnit", nameof(CarrierInstead), nameof(CardAgain))
                && Hook(typeof(KingArt.BattleLib.Combat.UnitSystem), "AddOverlappingClusterUnits", nameof(HoldStill), nameof(HoldTheOthers))
                && LogSlot > 0 && Hook(typeof(KingArt.BattleLib.AI.Skirmish.DeployPlanner), "ChooseDeployAction", null, nameof(AiPlanned));   // Plan itself is inlined
        }

        /// <summary>A new battle (Game.SetupBattle).</summary>
        internal static void Reset()
        {
            Aboard.Clear();
            Seen.Clear();
            Told.Clear();
            Bare.Clear();
            Wants.Clear();
            Held.Clear();
            Asked.Clear();
            Rejoin.Clear();
            Riders.Clear();
            Records.Clear();
            Dead.Clear();
            Grey.Clear();
            Added.Clear();
            Ringless.Clear();
            Stows.Clear();
            Unstows.Clear();
            _planned = _reserve = null;
            _bar = null;
            _hud = null;
            Full.Clear();
            Seats.Reset();
            _now = new State();
            TestHover = -1;
            _movement = null;
            ResetAi();
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        /// <summary>One unit of a slot, as far as it matters here. It changes when an upgrade makes another unit of it (Falcon to Fire Prism).</summary>
        class Kind
        {
            public string Id;
            public int Room;
            public bool Boards;
            /// <summary>A commander or another man alone: a computer player leaves him outside.</summary>
            public bool Leads;
        }

        sealed class Way
        {
            public int To, Since;
            /// <summary>Its path was nearly at its end when last seen walking.</summary>
            public bool Near;
        }

        class Load
        {
            public int Slot;
            public readonly List<int> Squads = new List<int>();
            /// <summary>Commander -> the squad he was with; he takes no room of his own.</summary>
            public readonly SortedDictionary<int, int> With = new SortedDictionary<int, int>();
            public Vector2D At, Facing;
            public float Radius;
            public bool Known;
        }

        /// <summary>Carrier -> who is in it. Read back from the reserve at every look, so a loaded game has it too.</summary>
        static readonly SortedDictionary<int, Load> Aboard = new SortedDictionary<int, Load>();
        static readonly Dictionary<int, Kind> Seen = new Dictionary<int, Kind>();
        /// <summary>Squad -> the carrier it was sent to, until it is inside, has another order, stands still too far off, or is dead.</summary>
        static readonly SortedDictionary<int, Way> Wants = new SortedDictionary<int, Way>();
        static readonly List<int> Asked = new List<int>();
        static readonly SortedDictionary<int, (int squad, int tries)> Rejoin = new SortedDictionary<int, (int, int)>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static int _errors;
        /// <summary>The slots a person plays (Lobby.People). A computer player's squads board only when TransportsAi.cs sends them.</summary>
        internal static HashSet<int> People = new HashSet<int>();

        static void Note(string s) => Notes.Enqueue($"transport, tick {Battle.Instance.CurrentTick}: {s}");

        static void Oops(Exception e)
        {
            if (_errors++ < 20) Notes.Enqueue("transport FAILED: " + e);
        }

        public static void EachTick()
        {
            try
            {
                foreach (int carrier in Asked)
                    if (Aboard.TryGetValue(carrier, out var load) && Lives(carrier)) LetOut(carrier, load, false);
                Asked.Clear();
                foreach (var kv in new List<KeyValuePair<int, Load>>(Aboard))
                {
                    if (Lives(kv.Key)) Where(kv.Key, kv.Value);
                    else LetOut(kv.Key, kv.Value, true);
                    if (kv.Value.Squads.Count + kv.Value.With.Count == 0) Aboard.Remove(kv.Key);
                }

                while (Stows.TryDequeue(out var s)) TestStow(s.slot, s.real);
                while (Unstows.TryDequeue(out int from))
                    foreach (var kv in Aboard)
                        if (kv.Value.Slot == from) Asked.Add(kv.Key);
                if (Rejoin.Count > 0) JoinAgain();
                if (Battle.Instance.CurrentTick % Every == 0) Look();
                // every tick: a short walk can be over between two looks
                if (Wants.Count > 0)
                    foreach (int e in new List<int>(Wants.Keys)) Follow(SimRead.Slot(e), e);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>The unload button's command has reached the simulation.</summary>
        public static void AbilityStarted(KingArt.BattleLib.Messages.Public.AbilityStartedMessage __0)
        {
            try
            {
                var id = __0?.AbilityIdentifier;
                if (id == null || !id.EndsWith("_unload", StringComparison.Ordinal)) return;
                int e = __0.EntityId;
                var p = Side(SimRead.Slot(e));
                if (p != null && id == AbilityId(p)) Asked.Add(e);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static bool Lives(int e) => SimRead.Alive(e) && Battle.CombatSystem.TryGetDamageModelId(e, out var dm) && !Battle.CombatSystem.IsDead(dm, KingArt.BattleLib.Combat.UnitAttachmentTargeting.Both);

        static void Where(int e, Load l)
        {
            if (!Battle.SpatialSystem.TryGetPositionAndRadius(e, out var at, out float r)) return;
            l.At = at;
            l.Radius = r;
            if (Battle.SpatialSystem.TryGetDirection(e, out var d)) l.Facing = d;
            l.Known = true;
        }

        /// <summary>The unit ids the log has already named, with their class and what follows from it.</summary>
        static readonly HashSet<string> Told = new HashSet<string>();
        static readonly HashSet<int> Bare = new HashSet<int>();

        static Kind KindOf(int slot, int e)
        {
            if (Seen.TryGetValue(e, out var k)) return k;
            k = new Kind();
            if (!Battle.UnitSystem.TryGetUnitInfo(e, out _, out string id)) return k;
            k.Id = id;
            var s = SpecOf(slot, id);
            k.Room = s?.Room ?? 0;
            var tagName = "without a tag";
            if (Battle.CombatSystem.TryGetDamageModelId(e, out var dm))
            {
                var tag = Battle.CombatSystem.GetTag(dm);
                tagName = tag.ToString();
                k.Boards = k.Room == 0 && s?.Boards != false && ( tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.LightInfantry || tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Infantry ||
                           tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.HeavyInfantry || tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Hero);
            }

            k.Leads = tagName == nameof(KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Hero) || Packs.ForSlot(slot)?.HeroById.ContainsKey(id) == true
                || (Battle.UnitSystem.TryGetUnitId(e, out var uid) && Battle.UnitSystem.GetMaxMemberCount(uid, KingArt.BattleLib.Combat.UnitAttachmentTargeting.MainOnly) <= 1);

            if (Told.Add(id)) Note($"{id} is {tagName}: {(k.Room > 0 ? $"room for {k.Room}" : k.Boards ? "boards" : s?.Boards == false ? "never carried, by the tables" : "never carried")}");
            return Seen[e] = k;
        }

        /// <summary>All units of the slots whose pack has transports: who sits where, who has reached the carrier he was sent to.</summary>
        static void Look()
        {
            Forget();
            if (Wants.Count == 0) Held.Clear();      // the next time is worth a line in the log again
            var next = new State();
            for (int slot = 1; slot <= Slots; slot++)
            {
                var side = Side(slot);
                if (side?.Carries != true) continue;
                var units = SimRead.Units(slot);
                Births(slot, units);
                foreach (int e in units)
                {
                    if (!Seen.TryGetValue(e, out var had) || !Battle.UnitSystem.TryGetUnitInfo(e, out _, out string id) || had.Id == id) continue;
                    // an upgrade has made another unit of it; the entity stays, and with it whoever is inside
                    Seen.Remove(e);
                    int room = KindOf(slot, e).Room, inside = Aboard.TryGetValue(e, out var full) ? full.Squads.Count : 0;
                    if (had.Room > 0) Note($"{had.Id} #{e} is {id} now, room for {room}, {inside} squads inside");
                    if (inside > room) Asked.Add(e);
                }

                if (!units.Exists(e => KindOf(slot, e).Room > 0 || Aboard.Count > 0)) continue;
                foreach (int e in units)
                    if (Battle.ReserveSystem.IsUnitInReserve(e)) ReadBack(slot, e);
                foreach (int e in units)
                {
                    var k = KindOf(slot, e);
                    // no button (a saved game from before the transports): nobody gets in, he would not get out again
                    if (k.Room > 0 && Lives(e) && HasButton(side, e))
                    {
                        next.Carriers.Add(e);
                        int used = Aboard.TryGetValue(e, out var load) ? load.Squads.Count : 0;
                        if (used < k.Room) next.Open.Add(e);
                        next.Seats[e] = (slot, used, k.Room);
                        // grey for a computer player: the game's own code that uses abilities for it would throw them out anywhere
                        Button(slot, e, used > 0 && !Drives(slot));
                    }
                    else if (k.Room > 0)
                    {
                        if (Lives(e) && Bare.Add(e)) Note($"{SimRead.Name(e)} has no button to unload (a game saved without it): nobody gets in; its slots: {Slotted(e)}");
                    }
                    else if (k.Boards && People.Contains(slot) && !Battle.ReserveSystem.IsUnitInReserve(e) && Lives(e))      // a squad that falls keeps its order for some ticks
                    {
                        next.Boarders.Add(e);
                        if (!Wants.ContainsKey(e)) Follow(slot, e);
                    }
                }

                Carry(slot, side, units);
            }

            Claim();
            foreach (var l in Aboard.Values)
            {
                next.Riders.UnionWith(l.Squads);
                next.Riders.UnionWith(l.With.Keys);
            }

            _now = next;

            // whoever is removed from the battle while he is inside (nothing in the game does that today)
            foreach (var kv in Riders)
            {
                if (SimRead.Alive(kv.Key)) continue;
                Dead.TryAdd(kv.Key, 0);
                Riders.TryRemove(kv.Key, out _);
                foreach (var l in Aboard.Values)
                {
                    l.Squads.Remove(kv.Key);
                    l.With.Remove(kv.Key);
                }

                Note($"#{kv.Key} is gone from the battle while in #{kv.Value.carrier}");
            }

            if (LogSlot > 0) LogReserve();
        }

        static void ReadBack(int slot, int e)
        {
            var rs = Battle.ReserveSystem;
            if (!rs.TryGetDeployableReservistModel(rs.GetDeployableForUnitEntityId(e), out var m) || m == null) return;
            if (!Read(m.DeployTypeId, out int carrier, out int with)) return;
            // let out in this very tick: the reserve strikes the record only at the start of the next one, but it is not ready any more
            if (!m.ReadyToDeploy)
            {
                Note($"{SimRead.Name(e)} is still in the reserve's record of #{carrier}, but on its way out: no passenger");
                return;
            }

            if (!Aboard.TryGetValue(carrier, out var l)) Aboard[carrier] = l = new Load { Slot = slot };
            if (l.Squads.Contains(e) || l.With.ContainsKey(e)) return;
            if (with >= 0) l.With[e] = with;
            else l.Squads.Add(e);
            Records.TryAdd((int)rs.GetDeployableForUnitEntityId(e), 0);
            Riders[e] = (slot, carrier, with >= 0);
            Note($"{SimRead.Name(e)} found in #{carrier} (from the reserve's own record)");
        }

        static bool Read(string mark, out int carrier, out int with)
        {
            carrier = with = -1;
            if (mark == null || !mark.StartsWith(Mark, StringComparison.Ordinal)) return false;
            var a = mark.Substring(Mark.Length).Split('_');
            return int.TryParse(a[0], out carrier) && (a.Length == 1 || int.TryParse(a[1], out with));
        }

        static string Slotted(int e)
        {
            var l = new List<string>();
            var s = Battle.UpgradeSystem.GetUpgradeSlots(e);
            for (int i = 0; s != null && i < s.Length; i++) l.Add($"{s[i].SlotTag} {s[i].SlotState}");
            return $"{l.Count} [{string.Join(", ", l)}]";
        }

        static bool HasButton(Pack side, int e) => Battle.AbilitySystem.HasAbility(AbilityType.MultiStep, e, AbilityId(side), out _, false);

        /// <summary>The button is grey while nobody is inside.</summary>
        static void Button(int slot, int e, bool on)
        {
            var id = AbilityId(Side(slot));
            var s = Battle.AbilitySystem;
            if (!s.HasAbility(AbilityType.MultiStep, e, id, out var aid, false) || s.IsAbilityEnabled(AbilityType.MultiStep, id, e) == on) return;
            // the clock of an ability that is switched off stands still: after an unloading the button would stay red
            if (!on && s.TryGetAbility(AbilityType.MultiStep, aid, out var state) && state != null && state.State != AbilityState.ReadyToExecute) return;
            s.SetAbilityEnabled(e, id, AbilityType.MultiStep, on, AbilityDisableReason.TemporarilyLocked);
        }

        /// <summary>The carrier a unit has the order to board, or -1.</summary>
        static int Aim(int slot, int e, out bool ordered, out bool move)
        {
            ordered = move = false;
            if (!Battle.BehaviourSystem.HasBehaviour(e, out var b) || b == null) return -1;
            int to = b._moveTargetEntityId;
            // an ability walks its user to its target the same way (an Enginseer who repairs the carrier), but under another order or none
            ordered = Battle.OrderSystem.HasActiveOrder(e, out var order);
            move = ordered && Battle.OrderSystem.GetType(order) == KingArt.BattleLib.Entities.Control.GivenOrderType.Move;
            return move && to >= 0 && SimRead.Alive(to) && SimRead.Slot(to) == slot && KindOf(slot, to).Room > 0 && HasButton(Side(slot), to) ? to : -1;
        }

        /// <summary>
        /// Strikes out who cannot get there any more: dead, or taken into the reserve (a commander who went in with his squad too), or the carrier is gone.
        /// Follow() does not see them, it is asked about units on the field only.
        /// </summary>
        static void Forget()
        {
            foreach (var kv in new List<KeyValuePair<int, Way>>(Wants))
            {
                bool dead = !Lives(kv.Key);
                if (!dead && Lives(kv.Value.To) && !Battle.ReserveSystem.IsUnitInReserve(kv.Key)) continue;
                Wants.Remove(kv.Key);
                Note($"{SimRead.Name(kv.Key)} does not go to #{kv.Value.To} any more: {(dead ? "it is dead" : Lives(kv.Value.To) ? "it is off the field" : "that is destroyed")}");
            }
        }

        /// <summary>A squad that may be on its way to a carrier.</summary>
        static void Follow(int slot, int e)
        {
            if (!SimRead.Alive(e) || Battle.ReserveSystem.IsUnitInReserve(e) || !Battle.BehaviourSystem.HasBehaviour(e, out var b) || b == null)
            {
                Wants.Remove(e);
                return;
            }

            int to = b._moveTargetEntityId, tick = Battle.Instance.CurrentTick;
            var now = b.ActiveOrder;
            Wants.TryGetValue(e, out var way);
            bool sent = way != null && Sends(e, way.To);
            // an ability walks its user to its target the same way (an Enginseer who repairs the carrier), but under another order or none
            bool ordered = Battle.OrderSystem.HasActiveOrder(e, out var order);
            bool move = ordered ? Battle.OrderSystem.GetType(order) == KingArt.BattleLib.Entities.Control.GivenOrderType.Move : sent && to == way.To && now == UnitOrderType.Move;
            bool arrived = false;
            if (move && Takes(slot, to))
            {
                if (way == null || way.To != to) way = Start(e, to);
                way.Near |= Battle.UnitSystem.TryGetUnitId(e, out var uid) && Battle.UnitSystem.IsMoveTargetReached(uid, 2.5f);
            }
            else if (way == null) return;
            else if (tick - way.Since < 2 && Lives(way.To)) return;   // the command is carried out in its tick, the order may start in the next
            else
            {
                // The game ends the order where the path ends, which can be some metres short of the carrier, and then gives the squad the order of its
                // stance, which is no order of the player's. Stopped half way by him it had more path before it.
                bool idle = now == UnitOrderType.Stationary || now == UnitOrderType.Defensive || now == UnitOrderType.Aggressive;
                arrived = Lives(way.To) && !ordered && idle && !OldEnd && to == way.To && (way.Near || tick - way.Since <= 3);
                if (!arrived)
                {
                    if (sent && Lives(way.To))
                    {
                        // the computer player's own planning has sent it elsewhere meanwhile
                        if (tick % 8 == 0) Send(e, way);
                        return;
                    }

                    if (OldEnd && idle && !ordered && to == way.To) return;
                    Wants.Remove(e);
                    Note($"{SimRead.Name(e)} does not go to #{way.To} any more: {(ordered ? "ordered to " + Battle.OrderSystem.GetType(order) : "no order")}, {now}, {Reach(e, way.To):0.0} m between them");
                    return;
                }
            }

            to = way.To;
            if (Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _)) return;
            float gap = Reach(e, to);
            if (gap > (arrived ? End : Gap))
            {
                if (!arrived) return;
                Wants.Remove(e);
                Note($"{SimRead.Name(e)} cannot come nearer to #{to} than {gap:0.0} m: it stays outside");
                return;
            }

            Wants.Remove(e);
            if (arrived) Note($"{SimRead.Name(e)} has arrived at #{to}, {now}, {gap:0.0} m between them");
            if (!Aboard.TryGetValue(to, out var l)) l = new Load { Slot = slot };
            if (l.Squads.Count >= KindOf(slot, to).Room)
            {
                Note($"{SimRead.Name(e)} finds no room in {SimRead.Name(to)}");
                Full.Enqueue(slot);
                Battle.BehaviourSystem.OrderHalt(e);
                return;
            }

            Where(to, l);
            PutIn(e, to, l);
            Aboard[to] = l;
        }

        /// <summary>[Test] HullsHold: false = as up to 0.8.0, a hull makes way although a squad is on its way to it.</summary>
        internal static bool Hold = true;
        /// <summary>Hull and the unit it was asked to make way for, as far as the log has named them.</summary>
        static readonly HashSet<(int hull, int walker)> Held = new HashSet<(int, int)>();

        /// <summary>
        /// A unit that has nearly reached the goal of its walk gets that place cleared: the game collects the idle units on it and sends them aside
        /// (UnitSystem.ResolvePathTargetCluster). It spares one unit, the walker's attack target, not the one he walks to, so a hull drove off from
        /// under the squad that was to board it when another squad was sent to the same place. Here the game is told to spare a hull that somebody is
        /// on his way to. Hulls nobody wants make way as ever. Simulation thread; what it goes by is the same on every client.
        /// </summary>
        public static void HoldStill(Vector2D __0, float __1, int __2, ref int __3, Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Navigation.ClusterEntity> __4, out int __state)
        {
            __state = -1;
            if (!Hold) return;
            try
            {
                Wanted.Clear();
                foreach (var w in Wants.Values) Wanted.Add(w.To);
                // his own goal: Look() comes by only every 4th tick, and whoever stands beside the hull has his place cleared at once
                int slot = SimRead.Slot(__2);
                if (People.Contains(slot) && Side(slot)?.Carries == true && KindOf(slot, __2).Boards && Aim(slot, __2, out _, out _) is var own && own >= 0) Wanted.Add(own);
                if (Wanted.Count == 0) return;
                __state = __4.Count;

                // an attack target that stands on the place itself keeps its right; anywhere else the game has no use for the number
                if (__3 >= 0 && Over(__3, __0, __1) <= 0f) return;
                int hull = -1;
                float best = 0f;
                foreach (int h in Wanted)
                {
                    float over = Over(h, __0, __1);
                    if (over > 0f || (hull >= 0 && over >= best)) continue;
                    hull = h;
                    best = over;
                }

                if (hull < 0) return;
                __3 = hull;
                Tell(hull, __2);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>
        /// The game spares only one unit at a time. Further hulls somebody is on his way to, side by side with the first, come off the list of those that
        /// have to go. The game asks again as long as the answer is "found somebody new", so that answer has to be given afresh: without it, it asks for ever.
        /// </summary>
        public static void HoldTheOthers(int __2, Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Navigation.ClusterEntity> __4, ref bool __result, int __state)
        {
            if (__state < 0 || !__result) return;
            try
            {
                var list = __4._items;
                int keep = __state;
                for (int i = __state; i < __4._size; i++)
                {
                    var c = list[i];
                    if (Wanted.Contains(c.EntityId)) Tell(c.EntityId, __2);
                    else list[keep++] = c;
                }

                __4._size = keep;
                __result = keep > __state;
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>Hulls that somebody is on his way to, while the game looks for units to send aside.</summary>
        static readonly SortedSet<int> Wanted = new SortedSet<int>();

        static void Tell(int hull, int walker)
        {
            if (Held.Add((hull, walker))) Note($"{SimRead.Name(hull)} stays where it is: {SimRead.Name(walker)} gets that place cleared, and somebody is on his way to board it");
        }

        /// <summary>Metres from a unit's outline to a circle; 0 or less = the game counts it as standing on that place.</summary>
        static float Over(int e, Vector2D at, float radius)
        {
            if (!Battle.SpatialSystem.TryGetPositionAndRadius(e, out var p, out float r)) return 1e9f;
            return (float)Math.Sqrt((p.X - at.X) * (p.X - at.X) + (p.Y - at.Y) * (p.Y - at.Y)) - r - radius;
        }

        /// <summary>A carrier of this slot that lives and can let its squads out again.</summary>
        static bool Takes(int slot, int to) => to >= 0 && SimRead.Alive(to) && SimRead.Slot(to) == slot && KindOf(slot, to).Room > 0 && HasButton(Side(slot), to);

        static Way Start(int e, int to)
        {
            Note($"{SimRead.Name(e)} is on its way to {SimRead.Name(to)}, {Reach(e, to):0.0} m between them");
            return Wants[e] = new Way { To = to, Since = Battle.Instance.CurrentTick };
        }

        /// <summary>
        /// The player's order itself (MoveCommandExecutor.Execute). A squad that already stands where its path to the carrier ends has done with the order in
        /// the very tick it gets it: nothing of it is to be seen afterwards. The command begins with 20 bytes without a jump (Altars.Sent).
        /// </summary>
        public static void Sent(KingArt.BattleLib.Control.Commands.MoveCommand __0)
        {
            try
            {
                if (OldEnd || __0 == null || __0._isQueuedOrder || __0._targetEntityId < 0) return;
                int to = __0._targetEntityId, slot = SimRead.Slot(to);
                if (!People.Contains(slot) || Side(slot)?.Carries != true || !Battle.UnitSystem.IsUnit(to) || !Takes(slot, to)) return;
                var l = Battle.BattleParticipantSystem.GetOperator(__0._operatorId)?._selection?._selectedEntityIds;
                for (int i = 0; l != null && i < l.Count; i++)
                    if (l[i] != to && SimRead.Slot(l[i]) == slot && Battle.UnitSystem.IsUnit(l[i]) && KindOf(slot, l[i]).Boards && !Battle.ReserveSystem.IsUnitInReserve(l[i])) Start(l[i], to);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>[Test] OldBoarding: a squad whose path ends short of the carrier stays outside, as up to 0.8.0.</summary>
        internal static bool OldEnd;

        /// <summary>Metres between the outlines of two things.</summary>
        internal static float Reach(int a, int b)
        {
            var s = Battle.SpatialSystem;
            if (!s.TryGetPositionAndRadius(a, out var p, out float r) || !s.TryGetPositionAndRadius(b, out var q, out float t)) return 1e9f;
            return (float)Math.Sqrt((p.X - q.X) * (p.X - q.X) + (p.Y - q.Y) * (p.Y - q.Y)) - r - t;
        }

        /// <summary>
        /// Takes a squad off the field and into something. A commander with it gets off first, as in the game's own
        /// AddUnitToReserveAction, and goes in as a passenger beside it.
        /// </summary>
        static void PutIn(int squad, int into, Load l)
        {
            int hero = -1;
            if (Battle.UnitSystem.IsAnotherUnitAttached(squad, out int with, out _) && Battle.UnitSystem.TryGetUnitId(squad, out var uid))
            {
                hero = with;
                Battle.UnitSystem.DetachUnit(uid, false);
            }

            Note($"{SimRead.Name(squad)} boards {SimRead.Name(into)} at {l.At.X:0.0},{l.At.Y:0.0}, health {SpawnTest.Health(squad)}{(hero < 0 ? "" : $", with {SimRead.Name(hero)}, health {SpawnTest.Health(hero)}")}");
            Store(squad, into, false, Mark + into);
            l.Squads.Add(squad);
            if (hero < 0) return;
            Store(hero, into, true, Mark + into + "_" + squad);
            l.With[hero] = squad;
        }

        /// <summary>
        /// "Entrance" of a passenger: no building. Not -1, the game's own "none": a squad that enters the reserve with a time to get ready takes
        /// over the clock of whoever is in there with the same entrance and sets his to its own (ReserveSystem.AddUnit), and a passenger whose clock
        /// runs cannot be let out.
        /// </summary>
        const int NoEntrance = -2;

        static void Store(int e, int into, bool with, string mark)
        {
            Riders[e] = (SimRead.Slot(e), into, with);
            Battle.BehaviourSystem.OrderHalt(e);
            // Thunderhawk: the one kind the game shows and plays nothing for when the squad comes back. No reserve place is used, no
            // building is named as its entrance (the game kills everyone whose entrance is gone).
            Battle.ReserveSystem.AddUnit(e, DeploymentType.Thunderhawk, null, true, false, false, mark, -1f, 0f, Old ? -1 : NoEntrance);
            Records.TryAdd((int)Battle.ReserveSystem.GetDeployableForUnitEntityId(e), 0);
        }

        /// <summary>Everybody out, beside the carrier or on the place where it was destroyed.</summary>
        static void LetOut(int carrier, Load l, bool destroyed)
        {
            var out_ = new List<int>(l.Squads);
            out_.AddRange(l.With.Keys);
            // a squad that boarded in this very tick is not off the field yet: next tick
            if (!out_.TrueForAll(Ready))
            {
                if (!destroyed) Note($"#{carrier}: somebody is still climbing in");
                return;
            }

            if (!l.Known && Battle.SpatialSystem.TryGetPosition(out_[0], out var last)) l.At = last;
            float len = (float)Math.Sqrt(l.Facing.X * l.Facing.X + l.Facing.Y * l.Facing.Y);
            float fx = len < 0.01f ? 0f : l.Facing.X / len, fy = len < 0.01f ? 1f : l.Facing.Y / len;
            Note($"{(destroyed ? "DESTROYED" : "unloads")}: #{carrier} at {l.At.X:0.0},{l.At.Y:0.0} with {out_.Count} units");
            for (int i = 0; i < out_.Count; i++)
            {
                int e = out_[i];
                int place = l.With.TryGetValue(e, out int squad) ? l.Squads.IndexOf(squad) : i;
                // the first behind it, the next ones left and right of it
                double turn = Math.PI + (place == 0 ? 0 : (place % 2 == 1 ? 1 : -1) * Math.PI / 2);
                float c = (float)Math.Cos(turn), s = (float)Math.Sin(turn), dx = fx * c - fy * s, dy = fx * s + fy * c;
                float far = destroyed && place == 0 ? 0f : l.Radius + 6f;
                var at = Battle.NavigationSystem.LegalizePosition(new Vector2D(l.At.X + dx * far, l.At.Y + dy * far), false);
                Battle.ReserveSystem.SpawnReservist(e, at, new Vector2D(dx, dy), null, null);
                var before = SpawnTest.Health(e);
                if (destroyed) Wound(e);
                Riders.TryRemove(e, out _);
                Note($"{SimRead.Name(e)} is out at {at.X:0.0},{at.Y:0.0}, health {before}{(destroyed ? " -> " + SpawnTest.Health(e) : "")}");
            }

            foreach (var kv in l.With) Rejoin[kv.Key] = (kv.Value, -8);
            l.Squads.Clear();
            l.With.Clear();
        }

        static bool Ready(int e)
        {
            var rs = Battle.ReserveSystem;
            return !rs.IsUnitInReserve(e) || (rs.TryGetDeployableReservistModel(rs.GetDeployableForUnitEntityId(e), out var m) && m != null && m.ReadyToDeploy);
        }

        /// <summary>The damage the game's own abilities do with their "DamageTarget" step; armour does not count.</summary>
        static void Wound(int e)
        {
            var cs = Battle.CombatSystem;
            if (!cs.TryGetDamageModelId(e, out var dm)) return;
            var hit = new KingArt.BattleLib.Data.Actions.DamageTargetActionConfigSimulationData { ArmorPenetration = 100f, InvulnerabilityPenetration = 1f };
            hit.DealDamage(-1, e, dm, cs.GetCurrentHealth(dm) * Hurt, null);
        }

        /// <summary>A commander who got off to board goes back to his squad.</summary>
        static void JoinAgain()
        {
            foreach (var kv in new List<KeyValuePair<int, (int squad, int tries)>>(Rejoin))
            {
                int hero = kv.Key, squad = kv.Value.squad;
                if (kv.Value.tries < 0)
                {
                    // half a second on his own: the sound of a returning unit asks for his figure and finds none once he is attached
                    Rejoin[hero] = (squad, kv.Value.tries + 1);
                    continue;
                }

                bool gone = !Lives(hero) || !Lives(squad);
                if (!gone && !Battle.UnitSystem.AttachUnit(hero, squad, false) && kv.Value.tries < 40)
                {
                    Rejoin[hero] = (squad, kv.Value.tries + 1);
                    continue;
                }

                Rejoin.Remove(hero);
                Note(gone ? $"#{hero} or #{squad} did not live to join again" : $"{SimRead.Name(hero)} {(Battle.UnitSystem.IsUnitAttachedToAnotherUnit(hero, out _, out _) ? "is with" : "could NOT join")} {SimRead.Name(squad)} again after {kv.Value.tries} tries");
            }
        }

        // ------------------------------------------------------------------------------------------ main thread

        /// <summary>What the simulation last saw, for the mouse; replaced as a whole.</summary>
        class State
        {
            public readonly HashSet<int> Carriers = new HashSet<int>(), Open = new HashSet<int>(), Boarders = new HashSet<int>(), Riders = new HashSet<int>();
            /// <summary>Carrier -> its slot, the squads in it and its room, for the bar over it (Seats.cs).</summary>
            public readonly Dictionary<int, (int slot, int used, int room)> Seats = new Dictionary<int, (int, int, int)>();
        }

        static volatile State _now = new State();
        /// <summary>Units in a carrier or about to be, for the voice hook: ahead of State.</summary>
        static readonly ConcurrentDictionary<int, (int slot, int carrier, bool with)> Riders = new ConcurrentDictionary<int, (int, int, bool)>();
        /// <summary>Every record of the reserve that was a passenger's in this battle. The game never uses such an id twice.</summary>
        static readonly ConcurrentDictionary<int, byte> Records = new ConcurrentDictionary<int, byte>();
        /// <summary>Passengers that were removed from the battle: their cards go too.</summary>
        static readonly ConcurrentDictionary<int, byte> Dead = new ConcurrentDictionary<int, byte>();
        /// <summary>[Test] order verb "rightclick": the unit the mouse is said to rest on.</summary>
        internal static int TestHover = -1;
        static KingArt.Input.InputModes.UnitMovementInputMode _movement;
        /// <summary>The mouse mode a test click goes through; Altars.cs hands it over when no pack has transports.</summary>
        internal static KingArt.Input.InputModes.UnitMovementInputMode Movement { set => _movement = value; }
        static int _cursors;

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
            bool full = false;
            while (Full.TryDequeue(out int slot)) full |= slot == Lobby.LocalSlot;
            if (full) Show(Say.T(NoRoom));
            Seats.Tick(_now.Seats);
            MouseSteps();
        }

        const string NoRoom = "No room in this transport";
        /// <summary>Slots whose squad has just found its carrier full.</summary>
        static readonly ConcurrentQueue<int> Full = new ConcurrentQueue<int>();
        static KingArt.UI.ViewModels.InGameHudViewModel _hud;

        /// <summary>The line in the middle of the screen in which the game says that the army has reached its limit.</summary>
        static void Show(string text)
        {
            try
            {
                var line = _hud?.InfoTextDisplayViewModel;
                line?.DisplayMessage(text, new UnityEngine.Color(1f, 0.72f, 0.2f, 1f), 3);
                Plugin.Note($"transport: on the screen: \"{text}\"{(line == null ? " (no HUD to show it in)" : "")}");
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static KingArt.Selection.ISelectionManager Selection => KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>();

        enum Answer { NoCarrier, Board, IsFull, NobodyBoards }

        /// <summary>What a right click would mean now; the own carrier under the mouse, or -1. The carrier may be selected itself: Order leaves it out.</summary>
        static Answer Offered(out int over)
        {
            over = -1;
            var now = _now;
            if (now.Carriers.Count == 0) return Answer.NoCarrier;
            var sel = Selection;
            if (sel == null) return Answer.NoCarrier;
            int at = TestHover;
            if (at < 0 && !sel.IsHoveringOverAlly(out at, true)) return Answer.NoCarrier;
            if (!now.Carriers.Contains(at)) return Answer.NoCarrier;
            over = at;
            bool any = false;
            var l = sel.CurrentlySelectedEntities;
            for (int i = 0; i < l.Count && !any; i++) any = (l[i] != over || !OldClick) && now.Boarders.Contains(l[i]);
            if (OldClick)
                for (int i = 0; i < l.Count; i++) any &= l[i] != over;
            return !any ? Answer.NobodyBoards : now.Open.Contains(over) ? Answer.Board : Answer.IsFull;
        }

        /// <summary>
        /// [Test] OldClick: the click as up to 0.8.0. The game asks its mouse mode twice, when the button goes down and when it comes up, and gives its own
        /// order at the second. The order to board was given at the first, so the game's walk to the same spot followed it and took its place: the
        /// squad stopped beside the hull, and only a click from close by, where it gets in at once, did it.
        /// </summary>
        internal static bool OldClick;

        /// <summary>The moment in which the game gives its order: the button comes up, and nothing else has used the click.</summary>
        internal static bool Clicked(bool down, bool used) => !used && down == OldClick;

        /// <summary>Right click with units selected. On a carrier it is the order to board; everything else stays the game's.</summary>
        public static bool RightClick(bool __0, bool __1, ref bool __result)
        {
            if (!Clicked(__0, __1)) return true;
            try
            {
                var what = Offered(out int carrier);
                if (what == Answer.NoCarrier) return true;
                if (what != Answer.Board)
                {
                    Plugin.Note($"transport: right click on own carrier #{carrier} is no order to board: {(what == Answer.IsFull ? "it is full" : "nobody selected can board")}; selected: {Chosen()}");
                    if (what == Answer.IsFull) Show(Say.T(NoRoom));
                    return true;
                }

                bool queue = KingArt.GameCore.ServiceLocator.GetService<KingArt.Battle.IBattleManager>()?.BattleInput?.QueueOrder ?? false;
                Order(carrier, queue);
                Plugin.Note($"transport: right click on #{carrier}: order to board{(queue ? ", queued" : "")}");
                __result = true;
                return false;
            }
            catch (Exception e)
            {
                Oops(e);
                return true;
            }
        }

        /// <summary>The selected units go to a unit or building.</summary>
        internal static void Order(int target, bool queue)
        {
            var game = Lobby.CurrentGame;
            var me = (BattleSlotId)Lobby.LocalSlot;
            bool self = !OldClick && Selection?.CurrentlySelectedEntities?.Contains(target) == true;
            // the order goes to everybody selected: the carrier would drive off to meet itself. Commands like any other, so the same on every client
            if (self) game.Select(KingArt.BattleLib.Control.Commands.SelectMode.RemoveEntity, target, me);
            game.Move(new Vector2D(0f, 0f), new Vector2D(0f, 0f), target, queue);
            if (self)
            {
                game.Select(KingArt.BattleLib.Control.Commands.SelectMode.AddEntities, target, me);
                Plugin.Note($"transport: #{target} is selected too and left out of its own order");
            }
        }

        static string Chosen()
        {
            var r = new List<string>();
            var l = Selection?.CurrentlySelectedEntities;
            for (int i = 0; l != null && i < l.Count; i++) r.Add("#" + l[i]);
            return string.Join(" ", r);
        }

        public static void Cursor(KingArt.Input.InputModes.UnitMovementInputMode __instance, ref KingArt.Cursor.CursorState __result)
        {
            try
            {
                _movement = __instance;
                if (Offered(out _) != Answer.Board) return;
                __result = KingArt.Cursor.CursorState.Enter;
                if (_cursors++ == 0) Plugin.Note("transport: the mouse shows \"Enter\" over a carrier");
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        // ---------------------------------------------------------------- [Test] order verb "mouse": a right click with the mouse itself, as Windows reports one

        static int _mouseOn = -1, _mouseStep;
        static float _mouseNext;
        static Vector2D _mouseAt;
        internal static bool MouseBusy => _mouseOn >= 0;

        internal static void TestMouse(int carrier, float x, float y)
        {
            _mouseOn = carrier;
            _mouseAt = new Vector2D(x, y);
            _mouseStep = 0;
            _mouseNext = UnityEngine.Time.unscaledTime + 0.8f;      // the camera is on its way there
        }

        static void MouseSteps()
        {
            if (_mouseOn < 0 || UnityEngine.Time.unscaledTime < _mouseNext) return;
            _mouseNext = UnityEngine.Time.unscaledTime + 0.35f;
            switch (_mouseStep++)
            {
                case 0:
                case 1:     // twice: the first time the camera may not have come to rest
                {
                    Instance hull = null;
                    float far = 36f;
                    foreach (var i in Overlay.All)
                    {
                        float x = i.Root.position.x - _mouseAt.X, z = -i.Root.position.z - _mouseAt.Y;
                        if (i.Holder == null || i.Vpc != null || x * x + z * z >= far) continue;
                        far = x * x + z * z;
                        hull = i;
                    }

                    if (hull != null)
                        {
                            var at = UnityEngine.Camera.main.WorldToScreenPoint(hull.Root.position + UnityEngine.Vector3.up * 1.2f);
                            StratagemTest.MouseTo(new UnityEngine.Vector2(at.x, at.y));
                            if (_mouseStep == 2) Plugin.Note($"transport: mouse to #{_mouseOn} at {at.x:0},{at.y:0} of {UnityEngine.Screen.width}x{UnityEngine.Screen.height}");
                            return;
                        }

                    Plugin.Note($"transport: mouse: #{_mouseOn} is not drawn");
                    return;
                }
                case 2:
                {
                    int over = -1;
                    bool any = Selection?.IsHoveringOverAlly(out over, true) == true;
                    Plugin.Note($"transport: the game says the mouse is over {(any ? "#" + over : "nothing of his own")}; selected: {Chosen()}; right button down");
                    StratagemTest.Mouse(0x08);
                    _mouseNext = UnityEngine.Time.unscaledTime + 0.1f;
                    return;
                }
                case 3:
                    Plugin.Note("transport: right button up");
                    StratagemTest.Mouse(0x10);
                    return;
                default:
                    Plugin.Note($"transport: after the click selected: {Chosen()}");
                    _mouseOn = -1;
                    return;
            }
        }

        /// <summary>[Test] the click itself, through the game's own input mode and so through the hook above.</summary>
        internal static void TestClick(int carrier)
        {
            TestHover = carrier;
            try
            {
                if (_movement == null) Plugin.Note("transport: the movement mouse mode was not asked for a cursor yet");
                else Plugin.Note($"transport: test click, down: taken {_movement.RightMouseButton(true, false)}, up: taken {_movement.RightMouseButton(false, false)}, cursor {_movement.UpdateCursorState()}");
            }
            finally
            {
                TestHover = -1;
            }
        }

        /// <summary>
        /// The game announces a full reserve when a unit goes into it and no place is left; a slot without a reserve counts as
        /// full, so every boarding squad would bring that line.
        /// </summary>
        public static bool ReserveVoice(KingArt.BattleLib.Messages.Public.RelayMessage<KingArt.BattleLib.Messages.Public.EntityPlacedInReserveMessage> __0)
        {
            try
            {
                var m = __0?.RelayedMessage;
                if (m == null || !Riders.ContainsKey(m.EntityId)) return true;
                Plugin.Note($"transport: the reserve's voice line for passenger #{m.EntityId} left out (reserve full: {m.ReserveIsFull})");
                return false;
            }
            catch (Exception e)
            {
                Oops(e);
                return true;
            }
        }

        // ------------------------------------------------------------------------------------------ reserve bar and unit bar (main thread)

        /// <summary>
        /// The view keeps a list of the slot's reservists: the reserve bar, its number and the drop pods' places are read from it. A passenger never
        /// gets on it. He could not leave it either: the game strikes one off when his drop pod is sent, not when he is put on the field.
        /// </summary>
        public static bool NoReservist(KingArt.BattleLib.Messages.Public.ReservistDeployableMessage __0)
        {
            try
            {
                if (Old || __0 == null || !Records.ContainsKey((int)__0.DeployableReservistModelId)) return true;
                Plugin.Note($"transport: passenger #{__0.EntityId} of slot {(int)__0.BattleSlotId} is kept off the reserve bar");
                return false;
            }
            catch (Exception e)
            {
                Oops(e);
                return true;
            }
        }

        /// <summary>
        /// A squad that goes into the reserve loses its card; a passenger keeps it. The game's method begins with a jump for "no such bar" (no ally),
        /// which does not survive the hook: that case never reaches it.
        /// </summary>
        public static bool KeepCard(KingArt.UI.DataBindingItems.InGameHud.UnitCardModuleViewModel __0, int __1) => __0 != null && (Old || !Riders.ContainsKey(__1));

        static readonly HashSet<int> Grey = new HashSet<int>(), Added = new HashSet<int>();

        /// <summary>After the unit bar's own update, once a frame: the cards of passengers are grey, also after a loaded game, which makes none for them.</summary>
        public static void UnitBar(KingArt.UI.DataBindingItems.InGameHud.UnitCardModuleViewModel __instance)
        {
            if ((int)__instance._owningBattleSlot == 1) _bar = __instance;
            if ((int)__instance._owningBattleSlot == Lobby.LocalSlot) _hud = __instance._inGameHudViewModel;
            if (Old || (Riders.IsEmpty && Grey.Count == 0)) return;
            try
            {
                Unselect();
                int own = (int)__instance._owningBattleSlot;
                var have = new HashSet<int>();
                foreach (var c in Cards(__instance))
                {
                    int e = c._entityId;
                    if (Riders.ContainsKey(e))
                    {
                        have.Add(e);
                        Grey.Add(e);
                        if (!c.IsUnavailable) c.IsUnavailable = true;
                    }
                    else if (Grey.Remove(e))
                    {
                        Added.Remove(e);
                        c.IsUnavailable = false;
                        if (Dead.ContainsKey(e)) __instance._inGameHudViewModel.RemoveFromUnitBarAndResize(__instance, e);
                    }
                }

                foreach (var kv in Riders)
                {
                    // a commander who is with a squad has no card of his own, outside either
                    if (kv.Value.slot != own || kv.Value.with || have.Contains(kv.Key) || !Added.Add(kv.Key)) continue;
                    __instance.AddToUnitUnGroups(kv.Key);
                    __instance._inGameHudViewModel.SetGridCellSize(__instance);
                    Plugin.Note($"transport: card for passenger #{kv.Key} put into the unit bar");
                }
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>Passengers whose rings on the ground are gone.</summary>
        static readonly HashSet<int> Ringless = new HashSet<int>();

        /// <summary>
        /// A squad that gets in is selected as a rule (he has just sent it), and the game leaves it so: its rings stay on the ground where it got in,
        /// and it takes orders. Also when it is chosen in there, by a control group or "select all".
        /// </summary>
        static void Unselect()
        {
            Ringless.RemoveWhere(e => !Riders.ContainsKey(e));
            if (Riders.IsEmpty) return;
            var s = Selection;
            if (s == null) return;
            var now = new HashSet<int>();
            var l = s.CurrentlySelectedEntities;
            for (int i = 0; l != null && i < l.Count; i++) now.Add(l[i]);
            foreach (int e in Riders.Keys)
            {
                bool selected = now.Contains(e);
                if (!Ringless.Add(e) && !selected) continue;
                if (selected) s.Deselect(e);
                // the commander's ring belongs to the squad's: nobody takes it away once he is no longer with it
                s.TryCast<KingArt.Selection.SelectionManager>()?.UpdateVisualization(e, KingArt.Selection.SelectionState.Disabled);
            }
        }

        static List<KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel> Cards(KingArt.UI.DataBindingItems.InGameHud.UnitCardModuleViewModel bar)
        {
            var r = new List<KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel>();
            void Take(KingArt.UI.DataBindingItems.InGameHud.UnitCardQuickSelectionViewModel g)
            {
                var units = g?.Units;
                for (int i = 0; units != null && i < units.Count; i++)
                    if (units[i]?.TryCast<KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel>() is { } c && !r.Exists(x => x.Pointer == c.Pointer)) r.Add(c);
            }

            var groups = bar.UnitGroups;
            for (int i = 0; groups != null && i < groups.Count; i++) Take(groups[i]);
            Take(bar.UnitUnGroups);
            return r;
        }

        /// <summary>
        /// Click and double click on a passenger's card: his carrier is selected, the camera goes to it. Nobody can give orders to a squad inside,
        /// and its own place is where it got in.
        /// </summary>
        public static void CarrierInstead(KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel __instance, out int __state)
        {
            __state = -1;
            if (Old || __instance == null || !Riders.TryGetValue(__instance._entityId, out var r)) return;
            __state = __instance._entityId;
            __instance._entityId = r.carrier;
        }

        public static void CardAgain(KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel __instance, int __state)
        {
            if (__state >= 0) __instance._entityId = __state;
        }

        // ------------------------------------------------------------------------------------------ [Test] what is in the reserve

        /// <summary>[Test] ReserveLog: a slot whose reserve, passengers and computer player's list of reservists are logged when they change.</summary>
        internal static int LogSlot;
        /// <summary>[Test] OldPassengers: passengers in the reserve bar and without a card, as in the first version of 2026-12-30.</summary>
        internal static bool Old;
        static string _planned, _reserve;
        static readonly ConcurrentQueue<(int slot, bool real)> Stows = new ConcurrentQueue<(int, bool)>();

        /// <summary>[Test] order verb "stow slot": puts the slot's nearest squad straight into its first carrier with room, whoever plays the slot.</summary>
        /// <param name="real">Into the slot's real reserve instead, as a squad bought for a drop pod is: it takes a place there.</param>
        internal static void AskStow(int slot, bool real) => Stows.Enqueue((slot, real));

        static readonly ConcurrentQueue<int> Unstows = new ConcurrentQueue<int>();

        /// <summary>[Test] order verb "unstow slot": all its carriers unload, whoever plays the slot.</summary>
        internal static void AskUnstow(int slot) => Unstows.Enqueue(slot);

        static void TestStow(int slot, bool real)
        {
            int into = -1, squad = -1;
            float best = 1e9f;
            foreach (int e in SimRead.Units(slot))
                if (KindOf(slot, e).Room > (Aboard.TryGetValue(e, out var had) ? had.Squads.Count : 0) && Lives(e)) { into = e; break; }
            foreach (int e in SimRead.Units(slot))
            {
                if ((into < 0 && !real) || !KindOf(slot, e).Boards || !Lives(e) || Battle.ReserveSystem.IsUnitInReserve(e) || Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _)) continue;
                float far = real ? 0f : Reach(e, into);
                if (far >= best) continue;
                best = far;
                squad = e;
            }

            if (squad < 0)
            {
                Note($"stow for slot {slot}: {(into < 0 && !real ? "no carrier with room" : "no squad")}");
                return;
            }

            if (real)
            {
                Battle.ReserveSystem.AddUnit(squad, DeploymentType.Droppod);
                Note($"stow for slot {slot}: {SimRead.Name(squad)} into the real reserve, for a drop pod");
                return;
            }

            if (!Aboard.TryGetValue(into, out var l)) Aboard[into] = l = new Load { Slot = slot };
            Where(into, l);
            PutIn(squad, into, l);
        }

        /// <summary>The slot's records in the reserve, passengers and others.</summary>
        internal static string Reserve(int slot)
        {
            var rs = Battle.ReserveSystem;
            var all = new List<string>();
            foreach (int e in SimRead.Units(slot))
            {
                if (!rs.IsUnitInReserve(e) || !rs.TryGetDeployableReservistModel(rs.GetDeployableForUnitEntityId(e), out var m) || m == null) continue;
                bool rider = Read(m.DeployTypeId, out int carrier, out _);
                all.Add($"{SimRead.Name(e)} {(rider ? $"PASSENGER of #{carrier}" : $"in the reserve ({m.DeploymentType}, entrance {m.EntranceStructureEntityId})")}{(m.IsUsingSlot ? ", takes a place" : "")}" +
                        $"{(m.ReadyToDeploy ? "" : ", not ready")}{(m.PreparationProgress < m.PreparationTime ? ", getting ready" : "")}{(m.DeploymentTriggered ? ", BEING SENT" : "")}{(m.WasDeployed ? ", sent" : "")}");
            }

            return $"places {(rs.HasReserve((KingArt.BattleLib.Factions.BattleSlotId)slot, out var id) ? $"{rs.GetUsedReserveSlotsCount((KingArt.BattleLib.Factions.BattleSlotId)slot)} of {rs.GetMaxReserveSlots(id)}" : "none")}: [{string.Join("; ", all)}]";
        }

        static void LogReserve()
        {
            var now = Reserve(LogSlot);
            if (now == _reserve) return;
            _reserve = now;
            Note($"reserve of slot {LogSlot}: {now}");
        }

        /// <summary>The computer player has just filled its list of reservists and thought about sending one.</summary>
        public static void AiPlanned(KingArt.BattleLib.AI.Skirmish.DeployPlanner __instance)
        {
            try
            {
                if ((int)__instance._battleSlotId != LogSlot) return;
                var l = __instance._reservists;
                var ids = new List<string>();
                int riders = 0;
                for (int i = 0; i < l.Count; i++)
                {
                    int e = Battle.ReserveSystem.GetDeployableReservistEntityId(l[i]);
                    ids.Add(SimRead.Name(e));
                    if (Riders.ContainsKey(e)) riders++;
                }

                int aboard = 0;
                foreach (var r in Riders.Values) if (r.slot == LogSlot) aboard++;
                var now = $"the computer player of slot {LogSlot} may send [{string.Join(", ", ids)}]; passengers of the slot: {aboard}, among them on its list: {riders}";
                if (now == _planned) return;
                _planned = now;
                Note(now);
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        static KingArt.UI.DataBindingItems.InGameHud.UnitCardModuleViewModel _bar;

        /// <summary>What the player's screen shows: the reserve bar's list and number, the unit bar's cards.</summary>
        internal static string Bars()
        {
            var service = KingArt.GameCore.ServiceLocator.GetService<Assets.Code.Entities.ReserveService>();
            var known = new List<string>();
            var actor = service?.GetReserveActor((KingArt.BattleLib.Factions.BattleSlotId)1);
            if (actor != null)
            {
                var l = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Actors.Production.DeployableReservistActor>();
                actor.GetDeployableReservists(ref l);
                for (int i = 0; i < l.Count; i++) known.Add($"{l[i].UnitIdentifier} #{l[i].UnitEntityId}");
            }

            var m = _bar?._inGameHudViewModel?.ReserveUnitCardModule;
            int cards = m?.ReserveUnits?.Count ?? -1, groups = m?.ReserveUnitGroups?.Count ?? -1;
            var units = _bar == null ? new List<string>() : Cards(_bar).ConvertAll(c => $"{c.EntityIdentifier} #{c._entityId}{(c.IsUnavailable ? " GREY" : "")}");
            return $"reserve bar: {(actor == null ? "no reserve" : $"knows [{string.Join(", ", known)}]")}, shows {cards} cards and {groups} relay groups, number {m?.CurrentReserve} of {m?.MaxReserve}; unit bar: [{string.Join(", ", units)}]; selected [{string.Join(", ", Selected())}]";
        }

        static List<string> Selected()
        {
            var now = new List<string>();
            var l = Selection.CurrentlySelectedEntities;
            for (int i = 0; i < l.Count; i++) now.Add("#" + l[i]);
            return now;
        }

        /// <summary>[Test] order verb "cardclick unit": a click on its card in the unit bar, and what is selected afterwards; "focus" = the double click.</summary>
        internal static void TestCard(int unit, bool twice)
        {
            foreach (var c in _bar == null ? new List<KingArt.UI.DataBindingItems.InGameHud.UnitCardViewModel>() : Cards(_bar))
            {
                if (c._entityId != unit) continue;
                if (twice) c.FocusUnit();
                else c.SelectUnit();
                Plugin.Note($"transport: {(twice ? "double click" : "click")} on the card of #{unit}{(c.IsUnavailable ? " (grey)" : "")}: selected [{string.Join(", ", Selected())}], card still #{c._entityId}");
                return;
            }

            Plugin.Note($"transport: no card of #{unit} in the unit bar");
        }
    }
}
