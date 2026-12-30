using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Abilities;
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
    /// Orders are commands of the game, so they are in the recorded stream and reach every client the usual way:
    ///   boarding    MoveCommand with the carrier as its target entity. The stock game sends one like it for a building.
    ///   unloading   UseAbilityCommand of an ability without any effect of its own, "abi_&lt;pack&gt;_unload".
    /// Everything else happens on the simulation thread from what the simulation itself holds, the same on every client:
    /// a squad that is on its way to a carrier and has reached it goes into ReserveSystem, which takes it off the field and
    /// keeps it whole. DeployTypeId, a text the game saves with every reservist, says whose passenger it is.
    ///
    /// Reach(), PutIn() and LetOut() know nothing of vehicles: a building that takes squads can use them too.
    /// </summary>
    internal static class Transports
    {
        const string Mark = "dow4factions_in_";
        const int Every = 4;                 // ticks between two looks at all units (16 ticks a second)
        const float Gap = 5f;                // metres between the two outlines at which a squad climbs in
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
            p.Names.TryAdd("tooltip_" + AbilityId(p) + "_content", "The squad inside gets out. To board, select infantry and right-click the transport.");
        }

        /// <summary>What the pack's tables say about a unit; null = nothing.</summary>
        static Units.Spec SpecOf(int slot, string unit)
        {
            var p = Packs.ForSlot(slot);
            if (p == null || unit == null) return null;
            return p.Native.Extra.Find(x => x.Id == unit) ?? (Packs.ToDonor.TryGetValue(unit, out var donor) ? p.SpecForDonor(donor) : null);
        }

        // ------------------------------------------------------------------------------------------ hooks

        internal static void Install(Harmony h)
        {
            if (!Packs.All.Exists(p => p.Carries)) return;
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
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "RightMouseButton", nameof(RightClick), null)
                && Hook(typeof(KingArt.Input.InputModes.UnitMovementInputMode), "UpdateCursorState", null, nameof(Cursor))
                && Hook(typeof(KingArt.Audio.ShoutTriggerListener), "UnitPlacedInReserved", nameof(ReserveVoice), null);
        }

        /// <summary>A new battle (Game.SetupBattle).</summary>
        internal static void Reset()
        {
            Aboard.Clear();
            Seen.Clear();
            Wants.Clear();
            Asked.Clear();
            Rejoin.Clear();
            Riders.Clear();
            _now = new State();
            TestHover = -1;
            _movement = null;
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        /// <summary>One unit of a slot, as far as it matters here. It does not change during its life.</summary>
        class Kind
        {
            public int Room;
            public bool Boards;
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
        /// <summary>Squad -> the carrier it was sent to, while it has no other order.</summary>
        static readonly SortedDictionary<int, int> Wants = new SortedDictionary<int, int>();
        static readonly List<int> Asked = new List<int>();
        static readonly SortedDictionary<int, (int squad, int tries)> Rejoin = new SortedDictionary<int, (int, int)>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static int _errors;
        /// <summary>The slots a person plays (Lobby.People). A computer player never boards: he would not get his squads out again.</summary>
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

                if (Rejoin.Count > 0) JoinAgain();
                if (Battle.Instance.CurrentTick % Every == 0) Look();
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
                var p = Packs.ForSlot(SimRead.Slot(e));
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

        static Kind KindOf(int slot, int e)
        {
            if (Seen.TryGetValue(e, out var k)) return k;
            k = new Kind();
            if (!Battle.UnitSystem.TryGetUnitInfo(e, out _, out string id)) return k;
            var s = SpecOf(slot, id);
            k.Room = s?.Room ?? 0;
            if (k.Room == 0 && s?.Boards != false && Battle.CombatSystem.TryGetDamageModelId(e, out var dm))
            {
                var tag = Battle.CombatSystem.GetTag(dm);
                k.Boards = tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.LightInfantry || tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Infantry ||
                           tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.HeavyInfantry || tag == KingArt.BattleLib.Combat.DamageModel.DamageModelTag.Hero;
            }

            return Seen[e] = k;
        }

        /// <summary>All units of the slots whose pack has transports: who sits where, who has reached the carrier he was sent to.</summary>
        static void Look()
        {
            var next = new State();
            for (int slot = 1; slot <= Slots; slot++)
            {
                if (Packs.ForSlot(slot)?.Carries != true) continue;
                var units = SimRead.Units(slot);
                if (!units.Exists(e => KindOf(slot, e).Room > 0 || Aboard.Count > 0)) continue;
                foreach (int e in units)
                    if (Battle.ReserveSystem.IsUnitInReserve(e)) ReadBack(slot, e);
                foreach (int e in units)
                {
                    var k = KindOf(slot, e);
                    if (k.Room > 0 && Lives(e))
                    {
                        next.Carriers.Add(e);
                        int used = Aboard.TryGetValue(e, out var load) ? load.Squads.Count : 0;
                        if (used < k.Room) next.Open.Add(e);
                        Button(slot, e, used > 0);
                    }
                    else if (k.Boards && People.Contains(slot) && !Battle.ReserveSystem.IsUnitInReserve(e))
                    {
                        next.Boarders.Add(e);
                        Follow(slot, e);
                    }
                }
            }

            foreach (var l in Aboard.Values)
            {
                next.Riders.UnionWith(l.Squads);
                next.Riders.UnionWith(l.With.Keys);
            }

            _now = next;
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
            Riders.TryAdd(e, 0);
            Note($"{SimRead.Name(e)} found in #{carrier} (from the reserve's own record)");
        }

        static bool Read(string mark, out int carrier, out int with)
        {
            carrier = with = -1;
            if (mark == null || !mark.StartsWith(Mark, StringComparison.Ordinal)) return false;
            var a = mark.Substring(Mark.Length).Split('_');
            return int.TryParse(a[0], out carrier) && (a.Length == 1 || int.TryParse(a[1], out with));
        }

        /// <summary>The button is grey while nobody is inside.</summary>
        static void Button(int slot, int e, bool on)
        {
            var id = AbilityId(Packs.ForSlot(slot));
            var s = Battle.AbilitySystem;
            if (!s.HasAbility(AbilityType.MultiStep, e, id, out var aid, false) || s.IsAbilityEnabled(AbilityType.MultiStep, id, e) == on) return;
            // the clock of an ability that is switched off stands still: after an unloading the button would stay red
            if (!on && s.TryGetAbility(AbilityType.MultiStep, aid, out var state) && state != null && state.State != AbilityState.ReadyToExecute) return;
            s.SetAbilityEnabled(e, id, AbilityType.MultiStep, on, AbilityDisableReason.TemporarilyLocked);
        }

        /// <summary>A squad that may be on its way to a carrier.</summary>
        static void Follow(int slot, int e)
        {
            if (!Battle.BehaviourSystem.HasBehaviour(e, out var b) || b == null) return;
            int to = b._moveTargetEntityId;
            // an ability walks its user to its target the same way (an Enginseer who repairs the carrier), but under another order or none
            bool ordered = Battle.OrderSystem.HasActiveOrder(e, out var order), move = ordered && Battle.OrderSystem.GetType(order) == KingArt.BattleLib.Entities.Control.GivenOrderType.Move;
            if (move && to >= 0 && SimRead.Alive(to) && SimRead.Slot(to) == slot && KindOf(slot, to).Room > 0)
            {
                if (!Wants.TryGetValue(e, out int had) || had != to) Note($"{SimRead.Name(e)} is on its way to {SimRead.Name(to)}, {Reach(e, to):0.0} m between them");
                Wants[e] = to;
            }
            else if (Wants.TryGetValue(e, out to) && (!Lives(to) || (ordered && !move) || !Idle(e)))
            {
                Wants.Remove(e);
                Note($"{SimRead.Name(e)} does not go to #{to} any more");
                return;
            }
            else if (!Wants.ContainsKey(e)) return;

            if (Reach(e, to) > Gap || Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _)) return;
            Wants.Remove(e);
            if (!Aboard.TryGetValue(to, out var l)) l = new Load { Slot = slot };
            if (l.Squads.Count >= KindOf(slot, to).Room)
            {
                Note($"{SimRead.Name(e)} finds no room in {SimRead.Name(to)}");
                Battle.BehaviourSystem.OrderHalt(e);
                return;
            }

            Where(to, l);
            PutIn(e, to, l);
            Aboard[to] = l;
        }

        static bool Idle(int e) => !Battle.BehaviourSystem.TryGetActiveOrder(e, out var o) || o == KingArt.BattleLib.Entities.Control.UnitOrderType.Stationary;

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
            Store(squad, Mark + into);
            l.Squads.Add(squad);
            if (hero < 0) return;
            Store(hero, Mark + into + "_" + squad);
            l.With[hero] = squad;
        }

        static void Store(int e, string mark)
        {
            Riders.TryAdd(e, 0);
            Battle.BehaviourSystem.OrderHalt(e);
            // Thunderhawk: the one kind the game shows and plays nothing for when the squad comes back. No reserve place is used, no
            // building is named as its entrance (the game kills everyone whose entrance is gone).
            Battle.ReserveSystem.AddUnit(e, DeploymentType.Thunderhawk, null, true, false, false, mark, -1f, 0f, -1);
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
        }

        static volatile State _now = new State();
        /// <summary>Units in a carrier or about to be, for the voice hook: ahead of State.</summary>
        static readonly ConcurrentDictionary<int, byte> Riders = new ConcurrentDictionary<int, byte>();
        /// <summary>[Test] order verb "rightclick": the unit the mouse is said to rest on.</summary>
        internal static int TestHover = -1;
        static KingArt.Input.InputModes.UnitMovementInputMode _movement;
        static int _cursors;

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
        }

        static KingArt.Selection.ISelectionManager Selection => KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>();

        /// <summary>The own carrier with room under the mouse while infantry is selected, or -1.</summary>
        static int Offered()
        {
            var now = _now;
            if (now.Open.Count == 0) return -1;
            var sel = Selection;
            if (sel == null) return -1;
            int over = TestHover;
            if (over < 0 && !sel.IsHoveringOverAlly(out over, true)) return -1;
            if (!now.Open.Contains(over)) return -1;
            bool any = false;
            var l = sel.CurrentlySelectedEntities;
            for (int i = 0; i < l.Count; i++)
            {
                if (l[i] == over) return -1;
                any |= now.Boarders.Contains(l[i]);
            }

            return any ? over : -1;
        }

        /// <summary>Right click with units selected. On a carrier it is the order to board; everything else stays the game's.</summary>
        public static bool RightClick(bool __0, bool __1, ref bool __result)
        {
            if (!__0 || __1) return true;
            try
            {
                int carrier = Offered();
                if (carrier < 0) return true;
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
        internal static void Order(int target, bool queue) => Lobby.CurrentGame.Move(new Vector2D(0f, 0f), new Vector2D(0f, 0f), target, queue);

        public static void Cursor(KingArt.Input.InputModes.UnitMovementInputMode __instance, ref KingArt.Cursor.CursorState __result)
        {
            try
            {
                _movement = __instance;
                if (Offered() < 0) return;
                __result = KingArt.Cursor.CursorState.Enter;
                if (_cursors++ == 0) Plugin.Note("transport: the mouse shows \"Enter\" over a carrier");
            }
            catch (Exception e)
            {
                Oops(e);
            }
        }

        /// <summary>[Test] the click itself, through the game's own input mode and so through the hook above.</summary>
        internal static void TestClick(int carrier)
        {
            TestHover = carrier;
            try
            {
                if (_movement == null) Plugin.Note("transport: the movement mouse mode was not asked for a cursor yet");
                else Plugin.Note($"transport: test click, taken {_movement.RightMouseButton(true, false)}, cursor {_movement.UpdateCursorState()}");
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
    }
}
