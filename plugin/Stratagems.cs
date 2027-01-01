using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Factions;
using KingArt.BattleLib.Resources;
using KingArt.BattleLib.Stratagem;
using UnityEngine;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// A pack slot's stratagems under the pack's own ids.
    ///
    /// StratagemSystem.RegisterStratagemToBattleSlot(id, slot) checks the slot's whitelist (stock ids), makes the stratagem with
    /// RegisterStratagem (Hive's prefix there gives it the pack's id) and then writes (slot, id) -> stratagem into its table with
    /// ITS OWN id, the donor's. The button, the placing and the computer player all send the stratagem's own id, the pack's;
    /// TriggerStratagemAction.Execute does not find it in the table and returns without a word: no cost, no cooldown, no effect.
    /// So the pack's id is entered for the same stratagem as well. The donor's entry stays: mission scripts and the computer
    /// player's lists ask with it.
    /// </summary>
    internal static class Stratagems
    {
        /// <summary>[Test] StratagemIds: false = a new match knows the donor's id only, as before 2026-12-30; a game saved from it stands for an old one.</summary>
        internal static bool OwnIds = true;
        /// <summary>[Test] StratagemForces: false = the game's missing push stays missing (Forces below).</summary>
        internal static bool AddForces = true;
        static int _entered, _errors;

        /// <summary>
        /// strat_adm_buff_electricity pushes enemies away with force_adm_strat_electricity, and the game ships that object without an address of its
        /// own: it is never loaded as data, and the first step ends in a KeyNotFoundException inside the simulation's tick. The step does not count as
        /// done, so it comes again every tick, with everything it did before the push. The stratagem holds the object itself: register it from there.
        /// (Patch 2: the only stratagem with such a hole.)
        /// </summary>
        internal static void Forces(KingArt.Data.StratagemData st)
        {
            if (!AddForces) return;
            Graph.Walk(st, new Graph.Visitor
            {
                Object = o =>
                {
                    if (!(o is KingArt.Data.CreateForceActionConfigData c) || c.ForceData == null) return;
                    var id = c.ForceData.Identifier;
                    if (string.IsNullOrEmpty(id) || KingArt.Data.ForceData.TryGetData(id, out _)) return;
                    ((KingArt.Data.ForceData)Graph.Runtime(c.ForceData)).Register();
                    Plugin.Note($"{st.Identifier}: the game does not know its push {id}, registered now: {KingArt.Data.ForceData.TryGetData(id, out _)}");
                }
            });
        }

        internal static void Install(Harmony h)
        {
            var t = typeof(StratagemSystem);
            Hook(h, t, "RegisterStratagemToBattleSlot", nameof(Registered));
            Hook(h, t, "Deserialize", nameof(Loaded));
            StratagemTest.Install(h);
        }

        static void Hook(Harmony h, Type t, string method, string postfix)
        {
            try
            {
                h.Patch(AccessTools.Method(t, method), postfix: new HarmonyMethod(typeof(Stratagems), postfix));
                Plugin.Note($"hooked {t.Name}.{method}");
            }
            catch (Exception e)
            {
                Plugin.Note($"could not hook {t.Name}.{method}: {e.Message}");
            }
        }

        /// <summary>Enters the stratagem's own id; the ids are the donor's when the slot plays no pack, then there is nothing to do.</summary>
        static void Enter(StratagemSystem sys, int slot, StratagemId sid, string asked, bool loaded = false)
        {
            var id = sys.GetStratagemIdentifier(sid);
            var table = sys._identifierToStratagemId;
            if (string.IsNullOrEmpty(id) || table.ContainsKey((BattleSlotId)slot, id)) return;
            bool add = OwnIds || loaded;
            if (add) table.Add((BattleSlotId)slot, id, sid);
            if (_entered++ < 24) Plugin.Note($"stratagem {id} of slot {slot} {(add ? "can be used under its own id" : "is known by the donor's id only ([Test] StratagemIds=false)")}{(loaded ? ", put into the loaded game" : ", beside " + asked)}");
        }

        /// <summary>StratagemSystem.RegisterStratagemToBattleSlot postfix.</summary>
        public static void Registered(StratagemSystem __instance, string __0, BattleSlot __1)
        {
            try
            {
                if (!Hive.Ready || __0 == null || __1 == null) return;
                // a stock slot has its ids already, unless [Test] Stratagems gave it others
                if (Packs.ForSlot((int)__1.Id) == null && SelectShots.Stratagems.Length == 0) return;
                // not on the slot's whitelist: the game made none
                if (__instance._identifierToStratagemId.TryGetValue(__1.Id, __0, out var sid)) Enter(__instance, (int)__1.Id, sid, __0);
            }
            catch (Exception e)
            {
                if (_errors++ < 5) Plugin.Note($"stratagem {__0}: own id not entered: {e}");
            }
        }

        /// <summary>
        /// StratagemSystem.Deserialize postfix: the table comes out of the saved game, without the pack's ids when that was made before this fix.
        /// Every slot is looked at: after a load the plugin no longer knows which slot plays a pack. A stock slot's ids are all there already.
        /// </summary>
        public static void Loaded(StratagemSystem __instance)
        {
            var all = new Il2CppSystem.Collections.Generic.List<StratagemId>();
            for (int slot = 1; slot <= 8; slot++)
            {
                try
                {
                    all.Clear();
                    __instance.FillBattleSlotStratagemsInto((BattleSlotId)slot, all);
                    for (int i = 0; i < all.Count; i++) Enter(__instance, slot, all[i], null, true);
                }
                catch (Exception e)
                {
                    // the map may have fewer slots
                    if (slot <= 2 && _errors++ < 5) Plugin.Note($"stratagems of slot {slot} in a saved game: own ids not entered: {e}");
                }
            }
        }
    }

    /// <summary>
    /// Test only: the PlayerOrders verbs "stratagem", "stratagems" and "pick", and [Test] StratagemLog: every stratagem any slot uses, what it
    /// took from the slot's resource, and the health of everybody near the target before and 35 s after.
    /// </summary>
    internal static class StratagemTest
    {
        internal static bool Log;
        internal static bool On => Log || PlayerOrders.Script.Contains(" stratagem") || PlayerOrders.Script.Contains(" pick ");
        const float Near = 30f;
        const int WatchTicks = 35 * 16;
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static int _tick, _errors;

        static string F(float v) => v.ToString("0.0", Inv);

        static void Say(string s) => Notes.Enqueue(s);

        internal static void Install(Harmony h)
        {
            if (!On) return;
            h.Patch(AccessTools.Method(typeof(Battle), "ComputeTick"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(AfterTick)));
            foreach (var m in AccessTools.GetDeclaredMethods(typeof(Stratagem)))
                if (m.Name == "Execute" && m.GetParameters()[0].ParameterType != typeof(StratagemTargetInfo))
                    h.Patch(m, prefix: new HarmonyMethod(typeof(StratagemTest), nameof(Used)));
            h.Patch(AccessTools.Method(typeof(KingArt.BattleLib.AI.Skirmish.Stratagems.StratagemAgentContext), "ExecuteAreaAttackStratagem"),
                prefix: new HarmonyMethod(typeof(StratagemTest), nameof(Wanted)));
            if (PlayerOrders.Script.Contains(" pick "))
            {
                h.Patch(AccessTools.Method(typeof(KingArt.UI.DataBindingItems.InGameHud.Strategem.StratagemModuleViewModel), "Update"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(Module)));
                h.Patch(AccessTools.Method(typeof(Assets.Code.Input.InputModes.StratagemInputMode), "Activate"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(Aiming)));
                h.Patch(AccessTools.Method(typeof(Assets.Code.Input.InputModes.StratagemInputMode), "Deactivate"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(NoAiming)));
                h.Patch(AccessTools.Method(typeof(KingArt.Input.InputModes.ConstructionPlacementInputMode), "Activate"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(Placing)));
                h.Patch(AccessTools.Method(typeof(KingArt.Input.InputModes.ConstructionPlacementInputMode), "Deactivate"), postfix: new HarmonyMethod(typeof(StratagemTest), nameof(NoPlacing)));
            }

            Plugin.Note("hooked the stratagems (test log)");
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        /// <summary>The slot's stratagem with this id of its own, whatever the table says. Simulation thread.</summary>
        internal static Stratagem Find(int slot, string id)
        {
            var sys = Battle.StratagemSystem;
            var all = new Il2CppSystem.Collections.Generic.List<StratagemId>();
            sys.FillBattleSlotStratagemsInto((BattleSlotId)slot, all);
            for (int i = 0; i < all.Count; i++)
            {
                var s = sys.GetStratagem(all[i]);
                if (s != null && s.Identifier == id) return s;
            }

            return null;
        }

        static string Donor(int slot, string id)
        {
            foreach (var kv in Packs.ForSlot(slot)?.ToTwin ?? new Dictionary<string, string>())
                if (kv.Value == id) return kv.Key;
            return id;
        }

        static string Price(Stratagem s)
        {
            var r = new List<string>();
            var l = s.ResourceCosts;
            for (int i = 0; l != null && i < l.Count; i++) r.Add($"{F(l[i].Amount)} {l[i].TypeOfResource} of {F(Battle.ResourceSystem.GetResource(s.BattleSlotId, l[i].TypeOfResource))}");
            return r.Count == 0 ? "nothing" : string.Join(" + ", r);
        }

        static string State(Stratagem s)
        {
            var sys = Battle.StratagemSystem;
            var table = sys._identifierToStratagemId;
            int slot = (int)s.BattleSlotId;
            var donor = Donor(slot, s.Identifier);
            var wants = "";
            // the model of the conditions is a "global" one, GetConditionsModel does not know it: what they are stands in the data
            var cid = s.ConditionsModelId;
            if ((int)cid >= 0)
            {
                wants = Battle.ConditionSystem.IsGlobalConditionValid(cid) ? "; conditions met" : "; conditions NOT MET";
                var cs = s.Data?.Conditions;
                for (int c = 0; cs != null && c < cs.Length; c++) wants += $", {Ai.Describe(cs[c])}";
            }

            return $"{s.Identifier}: the table knows its own id {table.ContainsKey(s.BattleSlotId, s.Identifier)}, the donor's {donor} {table.ContainsKey(s.BattleSlotId, donor)}; {s.Type}, target {s.TargetType}, {s.InputType}; " +
                   $"costs {Price(s)}; {s.State}, cooldown {F(s.CurrentCooldown)} of {F(s.Cooldown)} s, delay {F(s.CurrentDelay)} of {F(s.Delay)} s; can be used {sys.CanExecuteStratagem(s.StratagemId)}{wants}";
        }

        /// <summary>"stratagems": what the slot has.</summary>
        internal static void List(int slot)
        {
            var sys = Battle.StratagemSystem;
            var all = new Il2CppSystem.Collections.Generic.List<StratagemId>();
            sys.FillBattleSlotStratagemsInto((BattleSlotId)slot, all);
            Say($"stratagems at tick {_tick}: slot {slot} has {all.Count}; highest network strength reached {Battle.NoosphereNetworkSystem.GetHighestNoosphereNetworkLevelAchieved((BattleSlotId)slot)}");
            for (int i = 0; i < all.Count; i++)
            {
                var s = sys.GetStratagem(all[i]);
                Say("  " + State(s));
                var what = new List<string>();
                Graph.Walk(s.Data, new Graph.Visitor { Seen = (p, x) => { if (x.Length > 0) what.Add($"{p.TrimStart('.')}={x}"); }, Value = (p, x) => what.Add($"{p.TrimStart('.')}={x}"), MaxDepth = 12 });
                // again only when it changed: the first use takes the squads a slot may not have out of a random drop
                var does = string.Join(" ", what);
                if (Told.TryGetValue(s.Identifier, out var told) && told == does) continue;
                Told[s.Identifier] = does;
                Say($"  {s.Identifier} does: {does}");
            }
        }

        static readonly Dictionary<string, string> Told = new Dictionary<string, string>();

        class Watch
        {
            public int Slot, Since;
            public string Id, By, Last = "";
            public float X, Y, Have;
            public ResourceType Pays;
            public bool Paid;
            public readonly Dictionary<int, (string name, int slot, float health)> Was = new Dictionary<int, (string, int, float)>();
            public readonly HashSet<int> Had = new HashSet<int>();
        }

        static readonly List<Watch> Watches = new List<Watch>();

        static float Health(int e)
        {
            var cs = Battle.CombatSystem;
            return SimRead.Alive(e) && cs.TryGetDamageModelId(e, out var dm) ? cs.GetCurrentHealth(dm) : 0f;
        }

        static IEnumerable<(int slot, int e)> Everybody()
        {
            for (int slot = 1; slot <= 8; slot++)
            {
                foreach (int e in SimRead.Units(slot)) yield return (slot, e);
                foreach (int e in SimRead.Structures(slot)) yield return (slot, e);
            }
        }

        static void Begin(Stratagem s, string by, float x, float y)
        {
            var w = new Watch { Slot = (int)s.BattleSlotId, Since = _tick, Id = s.Identifier, By = by, X = x, Y = y, Pays = ResourceType.CommandPoints };
            var l = s.ResourceCosts;
            for (int i = 0; l != null && i < l.Count; i++)
                if (l[i].Amount > 0f) w.Pays = l[i].TypeOfResource;   // Ork rules: 0 command points and some Waaagh
            w.Have = Battle.ResourceSystem.GetResource(s.BattleSlotId, w.Pays);
            foreach (var (slot, e) in Everybody())
            {
                if (slot == w.Slot) w.Had.Add(e);
                if (SimRead.Far(e, x, y) <= Near) w.Was[e] = (SimRead.Name(e), slot, Health(e));
            }

            Watches.Add(w);
        }

        /// <summary>"stratagem": what the main thread has to call, or null and the reason why not yet.</summary>
        internal static Action Order(string id, float x, float y, float degrees, ref string why)
        {
            var s = Find(1, id);
            if (s == null) { why = "slot 1 has no such stratagem"; return null; }
            if (!Battle.StratagemSystem.CanExecuteStratagem(s.StratagemId)) { why = $"not ready: {s.State}, costs {Price(s)}"; return null; }
            why = State(s);
            int target = -1;
            if (s.TargetType == StratagemTargetType.Enemy) target = PlayerOrders.Nearest(x, y);
            else if (s.TargetType == StratagemTargetType.Ally || s.TargetType == StratagemTargetType.OwnBattleSlot)
                foreach (int e in SimRead.Units(1))
                    if (target < 0 || SimRead.Far(e, x, y) < SimRead.Far(target, x, y)) target = e;
            if (target >= 0) why += ", on " + SimRead.Name(target);
            Begin(s, "order", x, y);
            // the pack's building, as the placing sends it
            var building = "";
            if (s.InputType == StratagemInputType.Construction) building = s.StructureDataIdentifier ?? "";
            float a = degrees * (float)Math.PI / 180f;
            var game = Lobby.CurrentGame;
            return () => game.TriggerStratagem((BattleSlotId)1, id, new StratagemTargetInputInfo(target, new Vector2D(x, y), new Vector2D((float)Math.Sin(a), (float)Math.Cos(a)), building), false, false);
        }

        /// <summary>StratagemAgentContext.ExecuteAreaAttackStratagem prefix: a computer player gives the order.</summary>
        public static void Wanted(KingArt.BattleLib.AI.Skirmish.Stratagems.StratagemAgentContext __instance, StratagemId __0, Vector2D __1)
        {
            try
            {
                int slot = (int)__instance._battleSlotId;
                Say($"stratagem log: tick {_tick} slot {slot} {Packs.ForSlot(slot)?.Id ?? "stock"}: the computer player orders {Battle.StratagemSystem.GetStratagemIdentifier(__0)} at {F(__1.X)},{F(__1.Y)}");
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Say("stratagem log: " + e.Message);
            }
        }

        /// <summary>Stratagem.Execute prefix: the game carries it out (the price is paid just before).</summary>
        public static void Used(Stratagem __instance, Il2CppSystem.Collections.Generic.List<StratagemTargetInfo> __0)
        {
            try
            {
                int slot = (int)__instance.BattleSlotId;
                float x = 0f, y = 0f;
                if (__0 != null && __0.Count > 0)
                {
                    x = __0[0].TargetPosition.X;
                    y = __0[0].TargetPosition.Y;
                }

                Say($"stratagem log: tick {_tick} slot {slot} {Packs.ForSlot(slot)?.Id ?? "stock"}: CARRIED OUT {__instance.Identifier} at {F(x)},{F(y)}, target {(__0 != null && __0.Count > 0 ? __0[0].TargetEntityId : -1)}, building {(__0 != null && __0.Count > 0 ? __0[0].StructureEntityId : -1)}");
                if (!Watches.Exists(w => w.Slot == slot && w.Id == __instance.Identifier)) Begin(__instance, "use", x, y);
            }
            catch (Exception e)
            {
                if (_errors++ < 10) Say("stratagem log: " + e.Message);
            }
        }

        public static void AfterTick(int __0)
        {
            _tick = __0;
            var c = _clicking;
            if (c != null)
            {
                _clicking = null;
                var chosen = Find(1, c.Id);
                if (chosen != null) Begin(chosen, "pick", c.X, c.Y);
            }

            for (int i = Watches.Count - 1; i >= 0; i--)
            {
                var w = Watches[i];
                try
                {
                    var s = Find(w.Slot, w.Id);
                    float have = Battle.ResourceSystem.GetResource((BattleSlotId)w.Slot, w.Pays);
                    if (have < w.Have - 0.4f)
                    {
                        w.Paid = true;
                        Say($"stratagem watch tick {__0}: slot {w.Slot} {w.Pays} {F(w.Have)} -> {F(have)}");
                    }

                    w.Have = have;
                    var state = $"{s.State}{(s.CurrentCooldown > 0f ? ", cooldown runs" : "")}";
                    if (state != w.Last) Say($"stratagem watch tick {__0}: {w.Id}: {state} ({F(s.CurrentCooldown)} of {F(s.Cooldown)} s, delay {F(s.CurrentDelay)})");
                    w.Last = state;
                    if (__0 - w.Since < WatchTicks) continue;
                    Watches.RemoveAt(i);
                    End(w, s);
                }
                catch (Exception e)
                {
                    Watches.RemoveAt(i);
                    if (_errors++ < 10) Say("stratagem watch: " + e);
                }
            }
        }

        static void End(Watch w, Stratagem s)
        {
            Say($"stratagem RESULT: {w.Id} of slot {w.Slot} ({w.By}, tick {w.Since}, at {F(w.X)},{F(w.Y)}), 35 s later: {(w.Paid ? "paid" : w.Pays == ResourceType.Waaagh ? "nothing paid (the Waaagh meter is only asked for, never spent)" : "NOTHING PAID")}, {s.State}, cooldown {F(s.CurrentCooldown)} of {F(s.Cooldown)} s");
            float foes0 = 0f, foes1 = 0f, own0 = 0f, own1 = 0f;
            var lines = new List<string>();
            foreach (var kv in w.Was)
            {
                float now = Health(kv.Key);
                if (kv.Value.slot == w.Slot || Battle.BattleParticipantSystem.IsAlly((BattleSlotId)w.Slot, (BattleSlotId)kv.Value.slot)) { own0 += kv.Value.health; own1 += now; }
                else { foes0 += kv.Value.health; foes1 += now; }
                lines.Add($"slot {kv.Value.slot} {kv.Value.name} {kv.Value.health:0} -> {now:0}");
            }

            Say($"  health within {Near:0} m: enemies {foes0:0} -> {foes1:0}, own side {own0:0} -> {own1:0} [{string.Join("; ", lines)}]");
            var come = new List<string>();
            foreach (var (slot, e) in Everybody())
                if (slot == w.Slot && !w.Had.Contains(e) && SimRead.Far(e, w.X, w.Y) <= Near) come.Add($"{SimRead.Name(e)} health {Health(e):0}");
            Say($"  new there: [{string.Join("; ", come)}]");
        }

        /// <summary>"buffs": the changes the game keeps for a unit now.</summary>
        internal static void Buffs(int unit)
        {
            var ids = new List<int> { unit };
            ids.AddRange(SimRead.Members(unit).ConvertAll(m => m.id));
            var l = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Buffs.BuffAffectedInfo>();
            var r = new SortedDictionary<string, int>(StringComparer.Ordinal);
            foreach (int e in ids)
            {
                l.Clear();
                Battle.BuffSystem.PopulateAffectingBuffs(e, l);
                for (int i = 0; i < l.Count; i++)
                {
                    var m = l[i].Modifier;
                    var key = $"{l[i].StatNameValue.ToString()} +{m.AbsoluteModifier:0.###} +{m.RelativeModifier * 100f:0.#}% x{m.MultiplicativeModifier:0.###}";
                    r[key] = r.TryGetValue(key, out int n) ? n + 1 : 1;
                }
            }

            // changes that sit on single models are not in that list: ask the damage model what is left of a hit
            foreach (int e in ids)
                if (Battle.CombatSystem.TryGetDamageModelId(e, out var id))
                {
                    float left = 1f;
                    Battle.CombatSystem.GetDamageModel(id).ApplyIncomingDamageMultiplier(ref left);
                    var key = $"takes {left:0.##} of the damage";
                    r[key] = r.TryGetValue(key, out int n) ? n + 1 : 1;
                }

            // nor are changes of speed: vehicles have it in the way-finding, each man on foot has his own (the squad's place moves on without them)
            var men = Battle.PuppetSystem?.TryCast<Assets.Code.Gameplay.RunAndGunSystem>();
            foreach (int e in ids)
                if (Battle.NavigationSystem.HasSteeringId(e, out KingArt.BattleLib.Navigation.SteeringId steering) || (men != null && men.TryGetPuppetId(e, out _)))
                {
                    var key = $"speed {(men != null && men.TryGetPuppetId(e, out var man) ? men.GetPuppetRunSpeed(man) : Battle.NavigationSystem.GetMotionSpeed(steering)):0.##}";
                    r[key] = r.TryGetValue(key, out int n) ? n + 1 : 1;
                }

            var lines = new List<string>();
            foreach (var kv in r) lines.Add($"{kv.Value} x {kv.Key}");
            Say($"buffs at tick {_tick}: {SimRead.Name(unit)} and its {ids.Count - 1} models: [{string.Join("; ", lines)}]");
        }

        // ------------------------------------------------------------------------------------------ main thread: the player's way

        static KingArt.UI.DataBindingItems.InGameHud.Strategem.StratagemModuleViewModel _module;
        static Assets.Code.Input.InputModes.StratagemInputMode _aiming;
        static KingArt.Input.InputModes.ConstructionPlacementInputMode _placing;

        public static void Module(KingArt.UI.DataBindingItems.InGameHud.Strategem.StratagemModuleViewModel __instance) => _module = __instance;
        public static void Aiming(Assets.Code.Input.InputModes.StratagemInputMode __instance) => _aiming = __instance;
        public static void NoAiming() => _aiming = null;
        public static void Placing(KingArt.Input.InputModes.ConstructionPlacementInputMode __instance) => _placing = __instance;
        public static void NoPlacing() => _placing = null;

        class Pick
        {
            public string Id, Name;
            public float X, Y, Next, Height;
            public int Step, Button, Aims;
            public bool NoTarget; // it works at once, for the whole army
            public bool Hand;     // the mouse did not reach the game: the same through the button's and the input mode's own methods
            public readonly List<RectTransform> Buttons = new List<RectTransform>();
        }

        static Pick _pick;
        static volatile bool _asked;
        /// <summary>The click on the ground comes now: look at the place first.</summary>
        static volatile Pick _clicking;
        internal static bool Busy => _asked || _pick != null;

        /// <summary>
        /// "pick": what a player does. The mouse of this Windows session (Wine's: the game's own screen, nobody else's) goes to the button, clicks,
        /// goes to the place on the ground and clicks there. Simulation thread; the rest is done by Tick.
        /// </summary>
        internal static Action AskPick(string id, float x, float y, string name, ref string why)
        {
            var s = Find(1, id);
            if (s == null) { why = "slot 1 has no such stratagem"; return null; }
            if (!Battle.StratagemSystem.CanExecuteStratagem(s.StratagemId)) { why = $"not ready: {s.State}, costs {Price(s)}"; return null; }
            why = State(s);
            _asked = true;
            bool none = s.TargetType == StratagemTargetType.None && s.InputType == StratagemInputType.Regular;
            return () =>
            {
                SpawnTest.Look(x, y);
                _pick = new Pick { Id = id, X = x, Y = y, Name = name, NoTarget = none, Next = Time.unscaledTime + 2f };
                _asked = false;
            };
        }

        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
            if (_pick == null || Time.unscaledTime < _pick.Next) return;
            try
            {
                Step(_pick);
            }
            catch (Exception e)
            {
                Plugin.Note($"pick {_pick.Id} FAILED at step {_pick.Step}: {e}");
                _pick = null;
            }
        }

        /// <summary>The stratagem whose target the mouse is choosing now.</summary>
        static string Chosen => _aiming != null ? _aiming._stratagemData?._identifier : _placing?._stratagemData?._identifier;

        static void Step(Pick p)
        {
            p.Next = Time.unscaledTime + 0.4f;
            switch (p.Step)
            {
                case 0:
                    foreach (var b in UnityEngine.Object.FindObjectsOfType<KingArt.Ui.Public.MVVM.HoverBinding>())
                        if (b != null && b.isActiveAndEnabled)
                            for (var t = b.transform; t != null; t = t.parent)
                                if (t.name.EndsWith("(Clone)", StringComparison.Ordinal) && t.name.StartsWith("Strat", StringComparison.Ordinal))
                                {
                                    var r = t.TryCast<RectTransform>();
                                    if (r != null && !p.Buttons.Exists(q => q.Pointer == r.Pointer)) p.Buttons.Add(r);
                                    break;
                                }

                    p.Buttons.Sort((m, n) => m.position.x.CompareTo(n.position.x));   // left to right as in the bar
                    var ids = new List<string>();
                    for (int i = 0; _module?.Skills != null && i < _module.Skills.Count; i++) ids.Add(_module.Skills[i].Identifier);
                    Plugin.Note($"pick {p.Id}: {p.Buttons.Count} stratagem buttons on the screen; the bar holds [{string.Join(", ", ids)}]; window active {Application.isFocused}");
                    p.Button = Math.Max(0, ids.IndexOf(p.Id));
                    p.Step = p.Buttons.Count > 0 ? 1 : 10;
                    if (p.Buttons.Count == 0)
                    {
                        var seen = new SortedSet<string>(StringComparer.Ordinal);
                        foreach (var b in UnityEngine.Object.FindObjectsOfType<KingArt.Ui.Public.MVVM.HoverBinding>())
                            if (b != null) seen.Add($"{b.transform.parent?.parent?.name}/{b.transform.parent?.name}/{b.name}");
                        Plugin.Note($"pick {p.Id}: things on the screen that answer the mouse: {string.Join(" ", seen)}");
                    }

                    return;

                case 1:   // to the button
                {
                    if (p.Button >= p.Buttons.Count) { p.Step = 10; return; }
                    var r = p.Buttons[p.Button];
                    var canvas = r.GetComponentInParent<Canvas>().rootCanvas;
                    var at = RectTransformUtility.WorldToScreenPoint(canvas.renderMode == RenderMode.ScreenSpaceOverlay ? null : canvas.worldCamera, r.TransformPoint(new Vector3(r.rect.center.x, r.rect.center.y, 0f)));
                    MouseTo(at);
                    Plugin.Note($"pick {p.Id}: mouse to button {p.Button} at {F(at.x)},{F(at.y)}");
                    p.Step = 2;
                    return;
                }

                case 2:
                    if (p.NoTarget) _clicking = p;
                    p.Next = Time.unscaledTime + 0.4f;
                    p.Step = 13;
                    return;
                case 13: Mouse(0x02); p.Next = Time.unscaledTime + 0.15f; p.Step = 3; return;
                case 3: Mouse(0x04); p.Step = 4; return;

                case 4:
                    Plugin.Note($"pick {p.Id}: after the click on button {p.Button} the game says the mouse is at {Where()}; choosing a target for: {Chosen ?? "nothing"}");
                    if (Chosen == p.Id) { p.Step = 5; return; }
                    if (p.NoTarget) { _pick = null; return; }
                    if (Chosen != null) { Mouse(0x08); Mouse(0x10); }   // the wrong one: right click
                    p.Button++;
                    p.Step = 1;
                    return;

                case 5:   // to the ground: the game says where the mouse points, the second and third aim use the height it found there
                {
                    var ground = new Vector3(p.X, p.Height, -p.Y);
                    var at = Camera.main.WorldToScreenPoint(ground);
                    MouseTo(new Vector2(at.x, at.y));
                    Plugin.Note($"pick {p.Id}: mouse to the ground at {F(p.X)},{F(p.Y)} (height {F(p.Height)}), on the screen {F(at.x)},{F(at.y)} of {Screen.width}x{Screen.height}");
                    p.Next = Time.unscaledTime + 0.6f;
                    p.Step = ++p.Aims < 3 ? 12 : 6;
                    return;
                }

                case 12:
                    p.Height = (_aiming != null ? _aiming._position : _placing != null ? _placing._pickedWorldPosition : Vector3.zero).y;
                    p.Next = Time.unscaledTime;
                    p.Step = 5;
                    return;

                case 6:
                    ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"pick_{p.Name}.png"));
                    if (_aiming != null) Plugin.Note($"pick {p.Id}: the game points at {F(_aiming._position.x)},{F(-_aiming._position.z)}, a place it allows: {_aiming.IsPositionValid()}");
                    if (_placing != null) Plugin.Note($"pick {p.Id}: the game points at {F(_placing._pickedWorldPosition.x)},{F(-_placing._pickedWorldPosition.z)}");
                    _clicking = p;
                    p.Next = Time.unscaledTime + 0.6f;
                    p.Step = 7;
                    return;

                case 7:
                    Mouse(0x02);
                    p.Next = Time.unscaledTime + 0.15f;
                    p.Step = 8;
                    return;

                case 8:
                    Mouse(0x04);
                    p.Step = 9;
                    return;

                case 9:
                    Plugin.Note($"pick {p.Id}: clicked on the ground with the mouse{(p.Hand ? " (the button through its own method)" : "")}; still choosing a target for: {Chosen ?? "nothing"}");
                    _pick = null;
                    return;

                case 10:  // the button's own method instead of the mouse
                    p.Hand = true;
                    for (int i = 0; _module?.Skills != null && i < _module.Skills.Count; i++)
                        if (_module.Skills[i].Identifier == p.Id) _module.Skills[i].Execute();
                    p.Step = 11;
                    return;

                default:
                    Plugin.Note($"pick {p.Id}: the mouse did not do it; through the button's own method: choosing a target for {Chosen ?? "nothing"}");
                    if (Chosen == p.Id) p.Step = 5;
                    else _pick = null;
                    return;
            }
        }

        static string Where()
        {
            var at = KingArt.GameCore.ServiceLocator.GetService<KingArt.Input.IInputManager>().MousePosition;
            return $"{F(at.x)},{F(at.y)}";
        }

        [StructLayout(LayoutKind.Sequential)]
        struct Point
        {
            public int X, Y;
        }

        [DllImport("user32.dll")]
        static extern IntPtr GetForegroundWindow();

        [DllImport("user32.dll")]
        static extern bool ClientToScreen(IntPtr window, ref Point p);

        [DllImport("user32.dll")]
        static extern bool SetCursorPos(int x, int y);

        [DllImport("user32.dll")]
        static extern void mouse_event(uint flags, int dx, int dy, uint data, UIntPtr extra);

        /// <summary>Unity counts from the lower left corner, Windows from the upper left one.</summary>
        internal static void MouseTo(Vector2 at)
        {
            var p = new Point { X = (int)at.x, Y = Screen.height - (int)at.y };
            ClientToScreen(GetForegroundWindow(), ref p);
            SetCursorPos(p.X - 1, p.Y);
            mouse_event(0x01, 1, 0, 0, UIntPtr.Zero);
        }

        internal static void Mouse(uint flags) => mouse_event(flags, 0, 0, 0, UIntPtr.Zero);
    }
}
