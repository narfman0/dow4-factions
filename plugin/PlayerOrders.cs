using System;
using System.Collections.Concurrent;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using HarmonyLib;
using KingArt.BattleLib;
using KingArt.BattleLib.Config;
using KingArt.BattleLib.Config.OperatorConfigs;
using KingArt.BattleLib.Control.Commands;
using KingArt.BattleLib.Factions;
using Vectrics;

namespace DoW4Factions
{
    /// <summary>
    /// Test only (all off by default): a human player's slot in an unattended battle, and orders for it.
    ///
    ///   [Test] HumanPlayer   the lobby's local player gets a human operator instead of a computer player
    ///   [Test] PlayerOrders  "tick verb arguments|..." : orders given for slot 1 from that battle tick on, one after the other
    ///   [Test] OrderLog      debug/orders.tsv: every command the battle executes and what became of it
    ///
    /// The orders go through the public methods of KingArt.GameLib.Game, the ones the game's own buttons and mouse modes
    /// call: they become commands, wait in the command buffer for the next tick and land in the recorded command stream.
    /// OrderLog hangs on the commands, not on the script, so a replay without the script writes the same file.
    ///
    /// Verbs (x y = map position; units by id, "id#2" the second one by entity number, "id*" all of them):
    ///   build construction-id x y degrees    produce unit-id [n]      research research-id     (n = orders in the same tick)
    ///                                        "3:unit-id" = in slot 3's newest building that offers it, with "*" for n in every one of them (stages a test: give that
    ///                                        slot money first)
    ///   move units x y                       attackmove units x y     capture units x y (the point nearest to it)
    ///   stop units                           (the button that lets them stand still)
    ///   board units carrier                  (the order of a right click on a transport)
    ///   ability units ability-id x y | self | enemy (the nearest unit of slots 4-6) | unit-id (an own unit)
    ///   cover units x y [garrison]           (behind the nearest low wall, or into the nearest garrison)
    ///   style units melee | ranged           (the button that switches a squad)
    ///   upgrade unit-id upgrade-id            (in the place of what is there, when the place is taken)
    ///   stratagem stratagem-id x y [degrees] (the call the game makes when its target has been clicked; the log says what the slot's table knows, what is
    ///                                         paid, the cooldown, and everybody's health near the place before and 35 s after)
    ///   pick stratagem-id x y name           (the same by the mouse: the button in the bar, then the ground; debug/pick_&lt;name&gt;.png)
    ///   stratagems [slot]                    (log only: the slot's stratagems, their ids in its table, price, cooldown, conditions)
    ///   buffs units                          (log only: what changes the unit's values now)
    ///   cancel unit-id [all]                 (the click on its card in a building's queue; all = in every building, none is fine too)
    ///   list                                 (log only: what the slot has and may buy)
    ///   scrap building-id                    (the button that gives up a building site; the newest of that id)
    ///   site construction-id                 (log only: its price and conditions, and who can build it)
    ///   unit unit-id                         (log only: how many live and are in production, its build option and conditions, the slot's population and upkeep)
    ///   conditions unit-id                   (log only: each upgrade the unit offers, its conditions and which of them fail)
    ///   members unit-id [name [word]]        (log only: ranged or melee, hidden or not, the squad's weapons on or off, each of its models and what is drawn for it; with a name also a picture: debug/&lt;name&gt;.png, of the models with that word in their id.
    ///                                         "3:unit-id" = a unit of slot 3)
    ///   track units seconds                  (log only, once a second from now on; buildings too: its health, where it is, how wide its circle, how far each member stands from its vehicle, and the nearest of the squad joined with it)
    ///   heroes                               (log only: each of the pack's heroes: on the slot's list, on the field, health, build option)
    ///   wait ticks                           (from the order before it)
    ///   due unit-id seconds                  (until this unit, of any slot, is that near to leaving its building)
    ///   exits seconds                        (log only, every 4th tick from now on: each model on its way out of a building, metres in front of the building's middle and beside its axis; Doors.cs)
    ///   swapped unit-id                      (until the last upgrade has put a new model or vehicle into it, or made it out of another unit)
    ///   arrive unit x y metres               (until the unit is that near)
    ///   phase r m                            (until the battle tick divided by m leaves r: some faults show only on such ticks)
    /// Verbs that stage a test and are no orders of a player (nothing of them is in a recording, so not for determinism.sh):
    ///   grant requisition power [own [command points]]
    ///   save | load [name]                   (the game's own quick save, and the last one loaded, or &lt;name&gt;.bytes out of a pack's folder; the orders go on after it)
    ///   keep name                            (the newest quick save copied to debug/&lt;name&gt;.bytes; wait 80 ticks after "save")
    ///   restart                              (what "restart" in the game's menu does)
    ///   hints x                              (log only: the game's hints for this player, which are on the screen; each new one is logged and photographed by itself: debug/hint_&lt;id&gt;.png)
    ///   hintclick rec_...                    a click on that hint (selects a building, lights up a button)
    ///   slots                                (log only: money, units and buildings of every slot)
    ///   gift slot requisition power [own]    (the same for any slot, for tests of its computer player; works without HumanPlayer)
    ///   enter units building-id              (a player's order: into an own building that takes squads)
    ///   deploy unit x y                      (a player's order: sent for from the reserve; waits until it is ready)
    ///   stow slot [real]                     (that slot's nearest squad straight into its first transport with room, whoever plays the slot; Transports.cs; real = into its reserve)
    ///   unstow slot                          (all transports of that slot unload, whoever plays it)
    ///   reserve slot                         (log only: who is in that slot's reserve and in its transports, and what the player's reserve bar and unit bar show)
    ///   cardclick unit | cardfocus unit      (a click, a double click on its card in the unit bar)
    ///   health units share      (written, so a replay does not have it)
    ///   fell unit-id [r]         his health is pushed down until he falls (on ticks that leave r when divided by 16; writes the health, so a replay does not have it)
    ///   select id | none                     look x y | lookat unit   shot name (the screen: debug/order_&lt;name&gt;.png)
    ///   panel name                           (the unit panel: a picture and where its lines end, LangTest.cs)
    ///   effect asset-id units seconds [height [n [pitch [ring [metres out]]]]]   (one of the game's effects on every n-th model of these units: Smoke.cs)
    ///   film name seconds x,y|unit [distance height heading aim]     (a camera of its own, normal speed: debug/uf_NN_name_ms.rgbz; StageFilm.cs)
    ///   frames name seconds                  (log only: how long a frame takes from 3 s on, at normal speed; real seconds)
    ///   zoom 0-1 | home [seconds]            (0 = nearest; the game's camera, as the mouse wheel moves it, at once or over so many seconds; the log says what the value means in metres)
    ///   levels size | own | name             (models with "levels": by their size on the screen, always their own mesh, always the level of that name; Levels.cs)
    ///                                        "film duo-name ..." takes its pictures with the model's own mesh and with its "near" level (or the one named by "levels duo:name") by turns:
    ///                                        films name-own and name-near
    ///   buildings words                      (the packs' buildings drawn in another way from now on: BuildPerf.cs)
    ///   blink name seconds                   (log only: what the effects of effects.json cost a frame, drawn and not drawn by turns of 0.3 s: Extras.cs)
    ///   units words                          (the packs' units drawn in another way from now on: SwarmPerf.cs)
    ///   perf name seconds                    (as "frames", with the processor's and graphics card's share and what was drawn: BuildPerf.cs)
    ///   screen n name seconds                (what the game's camera sees, without the HUD, at normal speed: debug/uf_n_name_ms.rgbz; tools/effect_film.py)
    ///   turns name seconds [pictures]        (log only: how each pack building shown stands in every frame, debug/turns_&lt;name&gt;.tsv, and the player's screen in so many frames; TurnWatch.cs)
    ///   stillroot on | off                   (pack models made from now on: drawn relative to a joint that never moves, or as up to 0.7.0 to their first one; Overlay.Skin)
    ///   bodies keep | old                    (pack soldiers and bodies made from now on: out of reach of bullet holes and scorch marks, or as up to 0.9.0 painted over by them; Felled.Layers)
    ///   measured                             (until "frames", "turns" or "screen" is through)
    ///   own off | shots | on                 (the pack's own effects, effects.json, for models made from now on: before "load")
    ///   own table x                          (effects_x.json of the pack in place of its effects.json)
    ///   guns a,b x y seconds | fx id,id x y seconds [size]   (the catalogue: EffectTest.cs)
    ///   menu unit-id [name]                  its wargear menu open, within 3 s: debug/select_&lt;name, else id&gt;.png (SelectShots)
    ///   veteran unit                         one veterancy level up; leader upgrades need level 1
    ///   selectfoe unit-id                    (the first one of slots 4-6)
    ///   spawn unit-id x y                    (one for slot 1)        attach commander-id unit      (he joins that squad; nothing when one of them is joined already)
    ///   store units                          (into the reserve, a place each, ready at once)
    ///   raise structure-id x y [slot [turn]] (a finished building for slot 1, or for that slot; turn in degrees)
    ///   raze structure-id                    (it is destroyed; "4:id" = one of slot 4)
    ///   colours scheme-id                    (what slot 1 gets from now on is drawn in this scheme of its pack; what stands there keeps its colours)
    ///   hurt unit share                      (sets its health to this share, 0-1)
    ///   hit units damage [ap]                (one blow through the game's own damage rules, armour and bonuses included, only the save left out: the log has the health before and after)
    ///   rightclick units carrier             the click itself: these units selected, the mouse said to rest on the carrier
    ///   mouse units carrier [both]           the same with the mouse itself: pointer, button down, button up (1.5 s); both = the carrier is selected too
    ///   tips name [path part]                every tooltip the screen offers now, one after the other (TipTour.cs); the next order waits for its end
    ///   foes unit-id x y [slot]              (a squad for slot 2, or for that slot)     photo name model (that pack model close up, alive or dying: debug/&lt;name&gt;.png)
    /// An order that is not possible yet (no money, no such unit) is tried again every tick for PatienceTicks
    /// after its own tick or the order before it, whichever is later.
    /// </summary>
    internal static class PlayerOrders
    {
        internal static bool Human;
        internal static string Script = "";

        internal static bool On => Script.Length > 0;
        const BattleSlotId Me = (BattleSlotId)1;
        const int PatienceTicks = 800;

        class Order
        {
            public int At;
            public string Text;
            public string[] Words;
        }

        static readonly List<Order> Orders = new List<Order>();
        static readonly ConcurrentQueue<(string text, Action act)> Main = new ConcurrentQueue<(string, Action)>();
        static readonly ConcurrentQueue<string> Notes = new ConcurrentQueue<string>();
        static int _next, _errors, _tick, _last;
        static volatile string _waits, _felling;

        /// <summary>At game speed 5 several ticks fall into one frame, and with them "select a|shot a|select b|shot b": one picture, of b. So the orders
        /// after a look or a selection wait until the screen has followed, and those after a picture until it is taken.</summary>
        static volatile bool _screen;
        static float _screenUntil = -1f;
        static int _screenFrame;
        /// <summary>"load" and "restart": the orders behind them are for the new battle.</summary>
        static volatile bool _loading;
        internal static void NewBattle() => _loading = false;
        static bool ForScreen(string verb) => verb == "select" || verb == "selectfoe" || verb == "look" || verb == "lookat" || verb == "shot" || verb == "panel";

        static void Followed(string verb)
        {
            _screenUntil = UnityEngine.Time.unscaledTime + (verb == "shot" || verb == "panel" ? 0f : 0.3f);
            _screenFrame = UnityEngine.Time.frameCount + (verb == "shot" || verb == "panel" ? 2 : 4);
        }
        /// <summary>The slot's models and vehicles when the last upgrade was ordered.</summary>
        static readonly HashSet<int> _before = new HashSet<int>();
        /// <summary>The purchase just ordered: what it takes is read off the slot's money when it is gone.</summary>
        static (string id, float req, float power, int until) _paid;

        // ------------------------------------------------------------------------------------------ install

        internal static void Install(Harmony h)
        {
            if (Human)
            {
                h.Patch(AccessTools.Method(typeof(Assets.Code.GameSetup.GameSetupConfig), "GetBattleSetup"), postfix: new HarmonyMethod(typeof(PlayerOrders), nameof(BattleSetupMade)));
                Plugin.Note("hooked GameSetupConfig.GetBattleSetup (human player)");
            }

            if (On)
            {
                foreach (var part in Script.Split('|', StringSplitOptions.RemoveEmptyEntries))
                {
                    var w = part.Split(' ', StringSplitOptions.RemoveEmptyEntries);
                    if (w.Length < 2 || !int.TryParse(w[0], out int at)) Plugin.Note($"player orders: not an order: '{part}'");
                    else Orders.Add(new Order { At = at, Text = string.Join(" ", w, 1, w.Length - 1), Words = w });
                }

                h.Patch(AccessTools.Method(typeof(Battle), "ComputeTick"), prefix: new HarmonyMethod(typeof(PlayerOrders), nameof(BeforeTick)));
                Plugin.Note($"hooked Battle.ComputeTick (player orders): {Orders.Count} orders");
            }
        }

        /// <summary>
        /// The start button of the skirmish screen (ScenarioSetupViewModel) puts CreateOperatorsConfig's list into the battle
        /// setup: a human operator for the local player, computer players for the others. AutoPlay starts through
        /// GameSetupService.RequestGameStart, which leaves the list out; the game then makes one from the slots' AI types and
        /// a computer plays slot 1 too. This does what the button does.
        /// </summary>
        public static void BattleSetupMade(Assets.Code.GameSetup.GameSetupConfig __instance, BattleSetup __result)
        {
            try
            {
                if (__result == null || __result.OperatorsConfig != null) return;
                __result.OperatorsConfig = __instance.CreateOperatorsConfig();
                Plugin.Note("human player: operators [" + Operators(__result) + "]");
            }
            catch (Exception e)
            {
                Plugin.Note("human player: " + e);
            }
        }

        /// <summary>Who plays each slot: "1 human, 2 Skirmish VeryHard, ...".</summary>
        internal static string Operators(BattleSetup setup)
        {
            var ops = setup?.OperatorsConfig?.Operators;
            if (ops == null) return "none";
            var r = new List<string>();
            for (int i = 0; i < ops.Count; i++)
            {
                var ai = ops[i].TryCast<AIOperatorConfig>();
                r.Add((int)ops[i].BattleSlotId + " " + (ai != null ? ai.AIType + " " + ai.AIDifficulty : ops[i].TryCast<HumanOperatorConfig>() != null ? "human" : "?"));
            }

            return string.Join(", ", r);
        }

        /// <summary>Everything ordered and nothing of it still at work (Pace.cs).</summary>
        internal static bool Done => _next >= Orders.Count && !_loading && Main.IsEmpty && !TipTour.Busy && !StratagemTest.Busy && !_screen && _track.id == null && _paid.id == null;
        internal static int TickNow => _tick;
        internal static void Say(string line) => Notes.Enqueue(line);

        /// <summary>Main thread, every frame of a battle.</summary>
        internal static void Tick()
        {
            while (Notes.TryDequeue(out var n)) Plugin.Note(n);
            Hints.Tick();
            TipTour.Tick();
            StratagemTest.Tick();
            if (_screenUntil >= 0f && UnityEngine.Time.unscaledTime >= _screenUntil && UnityEngine.Time.frameCount >= _screenFrame)
            {
                _screenUntil = -1f;
                _screen = false;
            }

            while (Main.TryDequeue(out var o))
            {
                try
                {
                    o.act();
                    if (o.text != null) Plugin.Note("player order sent: " + o.text);
                }
                catch (Exception e)
                {
                    Plugin.Note($"player order FAILED: {o.text}: {e}");
                }
            }
        }

        // ------------------------------------------------------------------------------------------ simulation thread

        public static void BeforeTick(int __0)
        {
            _tick = __0;
            if (_loading) return;           // the battle that is being left still runs for a few seconds
            if (__0 < _last) _last = __0;   // a loaded battle can be earlier than the one before it
            if (_paid.id != null) Paid();
            if (_track.id != null && __0 % 16 == 0) Track();
            Doors.WatchTick(__0);
            if (__0 % 16 == 0 && Hints.New() is { } hint)
            {
                Notes.Enqueue($"hint shown at tick {__0}: {hint}");
                Main.Enqueue((null, () => Hints.Picture(hint)));
            }

            if (_next >= Orders.Count || Battle.IsMultiplayerGame) return;
            if (TipTour.Busy || StratagemTest.Busy || _screen)
            {
                _last = __0;
                return;
            }

            var o = Orders[_next];
            if (__0 < o.At) return;
            try
            {
                var act = Prepare(o, out var why);
                if (act == null)
                {
                    if (why != _waits) Notes.Enqueue($"player order at tick {__0} waits: {o.Text}: {why}");
                    _waits = why;
                    if (__0 < Math.Max(o.At, _last) + (o.Words[1] == "fell" ? 2 * PatienceTicks : PatienceTicks)) return;
                    Notes.Enqueue($"player order GIVEN UP at tick {__0}: {o.Text}: {why}");
                }
                else
                {
                    if (ForScreen(o.Words[1]))
                    {
                        _screen = true;
                        var order = act;
                        act = () =>
                        {
                            try { order(); }
                            finally { Followed(o.Words[1]); }
                        };
                    }

                    Main.Enqueue(($"tick {__0} (planned {o.At}): {o.Text}{(why == null ? "" : " [" + why + "]")}", act));
                }
            }
            catch (Exception e)
            {
                if (_errors++ < 20) Notes.Enqueue($"player order FAILED at tick {__0}: {o.Text}: {e}");
            }

            _waits = null;
            _last = __0;
            _next++;
        }

        static (string id, int until) _track;

        /// <summary>"track": one line a second about the squad on the ground.</summary>
        static void Track()
        {
            if (_tick > _track.until) { _track = default; return; }
            try
            {
                var who = Owned(_track.id);
                if (who.Count == 0) Notes.Enqueue($"track tick {_tick}: no {_track.id}");
                foreach (int unit in who)
                {
                    Battle.SpatialSystem.TryGetPositionAndRadius(unit, out var at, out float circle);
                    var squad = SimRead.Members(unit);
                    int him = squad.Find(m => Battle.UnitSystem.TryGetMemberInfo(m.id, out _, out var t) && t == KingArt.BattleLib.Entities.EntityType.Vehicle).id;
                    bool on = SimRead.At(him, out float x, out float y);
                    var apart = squad.FindAll(m => m.id != him).ConvertAll(m => $"{Battle.ConfigDataProviderSystem.GetDataIdentifier(m.id)} {(on ? SimRead.Far(m.id, x, y).ToString("0.00", CultureInfo.InvariantCulture) : "?")}");
                    var with = "";
                    if (Battle.UnitSystem.IsUnitAttachedToAnotherUnit(unit, out int host, out _) || Battle.UnitSystem.IsAnotherUnitAttached(unit, out host, out _))
                    {
                        var men = SimRead.Members(host).ConvertAll(m => SimRead.Far(m.id, x, y));
                        men.Sort();
                        with = string.Create(CultureInfo.InvariantCulture, $"; with #{host}, its {men.Count} from {(men.Count > 0 ? men[0] : -1f):0.00}");
                    }

                    Notes.Enqueue(string.Create(CultureInfo.InvariantCulture, $"track tick {_tick}: {SimRead.Name(unit)} at {at.X:0.0},{at.Y:0.0} circle {circle:0.00}; {(on ? Battle.ConfigDataProviderSystem.GetDataIdentifier(him) : "no vehicle")} at {x:0.0},{y:0.0}; metres from it: {string.Join(", ", apart)}{with}; health {SpawnTest.Health(unit)}"));
                }
            }
            catch (Exception e)
            {
                if (_errors++ < 20) Notes.Enqueue("track: " + e.Message);
            }
        }

        /// <summary>What the running battle says about a unit of the slot and about what the slot's units take together.</summary>
        static string UnitLine(string id)
        {
            var rs = Battle.ResourceSystem;
            var lim = Battle.LimitedUnitSystem;
            var limit = "no limit entry";
            if (lim.TryGetLimitedUnitId(Me, id, out var lid) && lim.TryGetLimitedUnit(lid, out var lu) && lu != null)
                limit = $"limit {lu.Limit}, on the field {lu.SpawnedEntityIds.Count}, in production {lu.InProductionCount}";
            var on = new List<string>();
            foreach (int e in SimRead.Units(1)) on.Add($"{SimRead.Name(e)} health {SpawnTest.Health(e)}");
            string Flow(KingArt.BattleLib.Resources.ResourceType t)
            {
                var up = rs.GetLastUpkeepPerSecond(Me, t);
                var inc = rs.GetLastIncomePerSecond(Me, t);
                return $"{t} per minute: gross {inc.Gross * 60f:0.0}, upkeep {up.ActualUpkeep * 60f:0.0} (taken {up.AppliedUpkeep * 60f:0.0}), net {inc.Net * 60f:0.0}";
            }

            float cap = rs.GetResourceLimit(Me, KingArt.BattleLib.Resources.ResourceType.Population), free = Have(KingArt.BattleLib.Resources.ResourceType.Population);
            return $"{id}: {limit}; {TwoHeroes.Option(Me, id, out _, out _)}; population used {cap - free:0} of {cap:0}; " +
                   $"{Flow(KingArt.BattleLib.Resources.ResourceType.Requisition)}; {Flow(KingArt.BattleLib.Resources.ResourceType.Power)}; units [{string.Join(", ", on)}]";
        }

        static float Have(KingArt.BattleLib.Resources.ResourceType t) => Battle.ResourceSystem.GetResource(Me, t);

        static void Paid()
        {
            float req = Have(KingArt.BattleLib.Resources.ResourceType.Requisition), power = Have(KingArt.BattleLib.Resources.ResourceType.Power);
            if (req >= _paid.req && _tick < _paid.until)
            {
                _paid = (_paid.id, req, power, _paid.until);   // income until the price is taken
                return;
            }

            Notes.Enqueue(req >= _paid.req ? $"player order: {_paid.id} was not paid for" : $"player order: PAID for {_paid.id} at tick {_tick}: {_paid.req - req:0} requisition, {_paid.power - power:0} power ({_paid.req:0} -> {req:0}, {_paid.power:0} -> {power:0})");
            _paid = default;
        }

        static float Num(string s) => float.Parse(s, CultureInfo.InvariantCulture);

        /// <summary>What the main thread has to call, or null and the reason why not yet.</summary>
        static Action Prepare(Order o, out string why)
        {
            var w = o.Words;
            why = null;
            var game = Lobby.CurrentGame;
            switch (w[1])
            {
                case "list":
                    List();
                    return () => { };

                case "heroes":
                    foreach (var h in Packs.ForSlot(1)?.Heroes ?? new List<Hero>())
                    {
                        var book = TwoHeroes.Book(Me, h.Id, out int unit);
                        Notes.Enqueue($"heroes at tick {_tick}: {h.Id}{(h.Primarch ? " (primarch)" : "")}: {book}; {(unit < 0 ? "" : $"unit #{unit}, health {SpawnTest.Health(unit)}; ")}{TwoHeroes.Option(Me, h.Id, out _, out _)}");
                    }

                    return () => { };

                case "unit":
                    Notes.Enqueue($"unit at tick {_tick}: {UnitLine(w[2])}");
                    return () => { };

                case "conditions":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    int e = who[0];
                    foreach (var slot in Battle.UpgradeSystem.GetUpgradeSlots(e))
                        for (int k = 0; k < slot.UpgradeOptions.Count; k++)
                        {
                            var id = slot.UpgradeOptions[k];
                            Notes.Enqueue($"conditions at tick {_tick}: {Battle.UpgradeSystem.GetUpgradeOption(Me, id)?.Identifier} on {SimRead.Name(e)}, place {slot.Id} ({slot.SlotState}): {Conditions(e, id)}");
                        }

                    return () => { };
                }

                case "members":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    int e = who[0], tick = _tick;
                    var squad = SimRead.Members(e);
                    var head = $"members at tick {tick}: {SimRead.Name(e)}, {squad.Count} models, {Fighting.Live(e)}";
                    return () =>
                    {
                        Plugin.Note(head);
                        foreach (var (id, text) in squad) Plugin.Note($"  member #{id} {text}; {Overlay.DrawnFor(id)}");
                        if (w.Length > 4) squad.RemoveAll(x => !x.text.Contains(w[4]));
                        if (w.Length > 3) Plugin.Note("picture " + Overlay.PhotoOf(squad.ConvertAll(x => x.id), w[3]));
                    };
                }

                case "wait":
                    why = "waiting";
                    if (_tick < _last + (int)Num(w[2])) return null;
                    why = null;
                    return () => { };

                case "due":
                {
                    why = "not in production";
                    var ids = Battle.ProductionSystem._productionProgress._activeList;
                    for (int i = 0; i < ids.Count; i++)
                    {
                        if (!Battle.ProductionSystem.TryGetActiveProductionProgressModel(ids[i], out var m) || m == null || m.UnitIdentifier != w[2]) continue;
                        float left = (m.ProductionTime - m._ProductionProgress_k__BackingField) / 16f;
                        why = "in production";
                        if (left > Num(w[3])) return null;
                        why = string.Create(CultureInfo.InvariantCulture, $"{left:0.0} s left of {m.ProductionTime / 16f:0.0}, in {SimRead.Name(m.ProducerEntityId)}");
                        return () => { };
                    }

                    return null;
                }

                case "exits":
                    Doors.Watch(_tick + 16 * (int)Num(w[2]));
                    return () => { };

                case "swapped":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    why = "still the old one";
                    if (SimRead.Members(who[0]).TrueForAll(x => _before.Contains(x.id))) return null;
                    why = null;
                    return () => { };
                }

                case "track":
                    _track = (w[2], _tick + 16 * (int)Num(w[3]));
                    return () => { };

                case "arrive":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    why = "on the way";
                    if (SimRead.Far(who[0], Num(w[3]), Num(w[4])) > Num(w[5])) return null;
                    why = "there";
                    return () => { };
                }

                case "phase":
                    why = "waiting for the tick";
                    if (_tick % (int)Num(w[3]) != (int)Num(w[2])) return null;
                    why = null;
                    return () => { };

                case "grant":
                    Battle.ResourceSystem.GrantResource(Me, KingArt.BattleLib.Resources.ResourceType.Requisition, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, Num(w[2]), false, -1, default);
                    Battle.ResourceSystem.GrantResource(Me, KingArt.BattleLib.Resources.ResourceType.Power, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, Num(w[3]), false, -1, default);
                    if (w.Length > 4)   // what a pack on Ork rules has as its own (Biomass)
                        Battle.ResourceSystem.GrantResource(Me, KingArt.BattleLib.Resources.ResourceType.Waaagh, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, Num(w[4]), false, -1, default);
                    if (w.Length > 5)
                        Battle.ResourceSystem.GrantResource(Me, KingArt.BattleLib.Resources.ResourceType.CommandPoints, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, Num(w[5]), false, -1, default);
                    return () => { };

                case "gift":
                    foreach (var (kind, much) in new[] { (KingArt.BattleLib.Resources.ResourceType.Requisition, Num(w[3])), (KingArt.BattleLib.Resources.ResourceType.Power, Num(w[4])) })
                        Battle.ResourceSystem.GrantResource((BattleSlotId)(int)Num(w[2]), kind, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, much, false, -1, default);
                    if (w.Length > 5)
                        Battle.ResourceSystem.GrantResource((BattleSlotId)(int)Num(w[2]), KingArt.BattleLib.Resources.ResourceType.Waaagh, KingArt.BattleLib.Messages.Public.ResourceChangeReason.Cheat, Num(w[5]), false, -1, default);
                    return () => { };

                case "stratagem":
                    return StratagemTest.Order(w[2], Num(w[3]), Num(w[4]), w.Length > 5 ? Num(w[5]) : 0f, ref why);

                case "pick":
                    return StratagemTest.AskPick(w[2], Num(w[3]), Num(w[4]), w[5], ref why);

                case "stratagems":
                    StratagemTest.List(w.Length > 2 ? (int)Num(w[2]) : 1);
                    return () => { };

                case "buffs":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    foreach (int e in who) StratagemTest.Buffs(e);
                    return () => { };
                }

                case "save":
                    return () => KingArt.GameCore.ServiceLocator.GetService<Assets.Code.Serialization.ISaveGameManager>().QuickSave();

                case "load":
                    _loading = true;
                    if (w.Length > 2 && w[2] != "x") return () => SaveTest.LoadKept(w[2]);
                    return () => KingArt.GameCore.ServiceLocator.GetService<Assets.Code.Serialization.ISaveGameManager>().LoadLatestQuickSave();

                case "keep":
                    return () => SaveTest.Keep(w[2]);

                case "restart":
                    _loading = true;
                    return () => KingArt.GameCore.ServiceLocator.GetService<KingArt.Application.ILoadingManager>().RestartScenario(0);

                case "hints":
                    Notes.Enqueue(Hints.All(_tick));
                    return () => { };

                case "hintclick":
                {
                    var hint = w[2];
                    return () => Hints.Press(hint);
                }

                case "slots":
                    foreach (var line in SaveTest.Slots(_tick)) Notes.Enqueue(line);
                    return () => { };

                case "health":
                    foreach (int e in Owned(w[2]))
                        if (Battle.CombatSystem.TryGetDamageModelId(e, out var hurt)) Battle.CombatSystem.SetHealthRatio(hurt, Num(w[3]));
                    return () => { };

                case "fell":
                {
                    if (Battle.HeroSystem.IsHeroDowned(Me, w[2])) return () => { };
                    var who = Owned(w[2]);
                    why = "not down yet";
                    if (who.Count == 0)
                    {
                        // no hero: nothing lies there, the unit is gone
                        why = _felling == w[2] ? "gone" : "no such unit";
                        if (_felling != w[2]) return null;
                        _felling = null;
                        return () => { };
                    }

                    _felling = w[2];
                    if (_tick % 16 != (w.Length > 3 ? (int)Num(w[3]) : 0)) return null;
                    int e = who[0];
                    // who has no health left is not given any again: the game holds a death in a paired blow back for 5 s, and each new touch of health began them anew
                    if (Battle.CombatSystem.TryGetDamageModelId(e, out var dm))
                    {
                        if (Battle.CombatSystem.IsDead(dm, KingArt.BattleLib.Combat.UnitAttachmentTargeting.Both)) return null;
                        Battle.CombatSystem.SetHealthRatio(dm, 0.002f);
                    }

                    Main.Enqueue((null, () => game.RequestKillEntity(KingArt.BattleLib.Entities.EntityType.Unit, e)));
                    return null;
                }

                case "select":
                {
                    if (w[2] == "none") return () => Select(game);
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit or building"; return null; }
                    return () => KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(who[0], true);
                }

                case "selectfoe":
                {
                    int foe = -1;
                    for (int slot = 4; slot <= 6 && foe < 0; slot++)
                        foreach (int e in SimRead.Units(slot))
                            if (SimRead.Id(e) == w[2] && SimRead.Alive(e)) { foe = e; break; }
                    if (foe < 0) { why = "no such enemy"; return null; }
                    return () => KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(foe, true);
                }

                case "tips":
                    TipTour.Ask();
                    return () => TipTour.Start(w[2], w.Length > 3 ? w[3] : "");

                case "menu":
                    return () =>
                    {
                        SelectShots.Names[w[2]] = w.Length > 3 ? w[3] : w[2];
                        SelectShots.Wanted.Add(w[2]);
                    };

                case "look":
                    return () => SpawnTest.Look(Num(w[2]), Num(w[3]));

                case "lookat":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0 || !SimRead.At(who[0], out float x, out float y)) { why = "no such unit"; return null; }
                    return () => SpawnTest.Look(x, y);
                }

                case "film":
                {
                    int whom = -1, member = -1;
                    float fx = 0f, fy = 0f;
                    if (w[4].IndexOf(',') > 0)
                    {
                        var xy = w[4].Split(',');
                        fx = Num(xy[0]);
                        fy = Num(xy[1]);
                    }
                    else
                    {
                        var who = Owned(w[4]);
                        if (who.Count == 0) { why = "no such unit"; return null; }
                        whom = who[0];
                        if (!SimRead.Id(whom).StartsWith("bdg_", StringComparison.Ordinal) && SimRead.Members(whom) is { Count: > 0 } men) member = men[0].id;
                        SimRead.At(who[0], out fx, out fy);
                    }

                    float O(int i, float or) => w.Length > i ? Num(w[i]) : or;
                    return () => StageFilm.Start(w[2], Num(w[3]), whom, member, fx, fy, O(5, 36f), O(6, 16f), O(7, 0f), O(8, 6f));
                }

                case "stillroot":
                    return () => Overlay.StillRoot = w[2] == "on";

                case "bodies":
                    return () => Felled.KeepColour = w[2] == "keep";

                case "turns":
                    return () => TurnWatch.Start(w[2], Num(w[3]), w.Length > 4 ? (int)Num(w[4]) : 0);

                case "zoom":     // the game's own camera, as the mouse wheel moves it
                    return () => SpawnTest.Zoom(w[2] == "home" ? -1f : Num(w[2]), w.Length > 3 ? Num(w[3]) : 0f);

                case "levels":
                    return () => Levels.Force(w[2]);

                case "frames":
                    return () => Smoke.Frames(w[2], Num(w[3]));

                case "blink":
                    return () => Extras.Blink(w[2], Num(w[3]));

                case "perf":
                    return () => BuildPerf.Measure(w[2], Num(w[3]));

                case "buildings":
                    return () => BuildPerf.Set(string.Join(" ", w, 2, w.Length - 2));

                case "units":
                    return () => SwarmPerf.Set(string.Join(" ", w, 2, w.Length - 2));

                case "screen":
                    return () => UnitFilm.FromScreen((int)Num(w[2]), w[3], Num(w[4]));

                case "measured":
                    why = "still measuring or filming";
                    if (Smoke.Measuring || UnitFilm.ScreenFilming || TurnWatch.Busy) return null;
                    why = null;
                    return () => { };

                case "own":   // off | shots | on: for models made from now on, so before "load"
                    return () =>
                    {
                        if (w[2] == "table") { Extras.Table(w[3]); return; }
                        Shots.On = w[2] != "off";
                        Extras.On = w[2] == "on";
                    };

                case "guns":
                    return () => EffectTest.Guns(w[2], Num(w[3]), Num(w[4]), Num(w[5]));

                case "fx":
                    return () => EffectTest.Fx(w[2], Num(w[3]), Num(w[4]), Num(w[5]), w.Length > 6 ? Num(w[6]) : 1f);

                case "effect":
                {
                    var on = new List<int>();
                    foreach (int e in Owned(w[3])) on.AddRange(SimRead.Members(e).ConvertAll(x => x.id));
                    if (on.Count == 0) { why = "no such unit"; return null; }
                    return () => Smoke.Try(w[2], on, Num(w[4]), w.Length > 5 ? Num(w[5]) : 0.5f, w.Length > 6 ? (int)Num(w[6]) : 1, w.Length > 7 ? Num(w[7]) : 0f, w.Length > 8 ? (int)Num(w[8]) : 0, w.Length > 9 ? Num(w[9]) : 0f);
                }

                case "lang":
                    return () => LangTest.Set(w[2]);

                case "langsetting":
                    return () => LangTest.Setting(w[2]);

                case "texts":
                    return () => LangTest.Texts(w[2]);

                case "panel":
                    return () => LangTest.Panel(w[2]);

                case "shot":
                    return () =>
                    {
                        PanelRow.Tell(w[2]);
                        UnityEngine.ScreenCapture.CaptureScreenshot(Path.Combine(Plugin.DebugDir, $"order_{w[2]}.png"));
                    };

                case "veteran":
                {
                    var up = Owned(w[2]);
                    if (up.Count == 0) { why = "no such unit"; return null; }
                    int e = up[0];
                    why = SimRead.Name(e);
                    return () => game.VeterancyLevelUp(e);
                }

                case "foes":
                    return () => game.SpawnUnit(w[2], (BattleSlotId)(w.Length > 5 ? (int)Num(w[5]) : 2), 0, new Vector2D(Num(w[3]), Num(w[4])), 0f, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);

                case "spawn":
                    return () => game.SpawnUnit(w[2], Me, 0, new Vector2D(Num(w[3]), Num(w[4])), 0f, 1f, KingArt.BattleLib.Messages.Public.EntitySpawnedSource.Production, 1f);

                case "raise":
                    return () => game.SpawnStructure(w[2], (BattleSlotId)(w.Length > 5 ? (int)Num(w[5]) : 1), KingArt.BattleLib.Systems.StructurePhaseSpawnOption.FinishedStructure, new Vector2D(Num(w[3]), Num(w[4])), w.Length > 6 ? Num(w[6]) * (float)Math.PI / 180f : 0f);

                case "raze":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such building"; return null; }
                    why = SimRead.Name(who[0]);
                    return () => game.RequestKillEntity(KingArt.BattleLib.Entities.EntityType.Structure, who[0]);
                }

                case "scrap":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such building"; return null; }
                    int e = who[who.Count - 1];
                    why = SimRead.Name(e);
                    return () => game.CancelConstruction(e);
                }

                case "site":
                {
                    if (!Battle.ConstructionSystem.TryGetConstructionOptionByIdentifier(Me, w[2], out var opt) || opt == null) Notes.Enqueue($"site at tick {_tick}: slot 1 has no option {w[2]}");
                    else
                    {
                        var parts = new List<string>();
                        var cm = (int)opt.ConditionsModelId >= 0 ? Battle.ConditionSystem.GetGlobalConditionsModel(opt.ConditionsModelId) : null;
                        for (int c = 0; cm?.Conditions != null && c < cm.Conditions.Length; c++)
                        {
                            var con = cm.Conditions[c].Condition;
                            var what = new List<string>();
                            Graph.Walk((Il2CppInterop.Runtime.InteropTypes.Il2CppObjectBase)(object)con, new Graph.Visitor { Seen = (path, x) => { if (x.Length > 0) what.Add(path + "=" + x); }, MaxDepth = 8 });
                            parts.Add($"{con.GetIl2CppType().Name} [{string.Join(" ", what)}] {(cm.Conditions[c].IsValid ? "ok" : "FAILS")}");
                        }

                        var builders = SimRead.Units(1).FindAll(e => CanBuild(e, opt.ModelId)).ConvertAll(SimRead.Name);
                        Notes.Enqueue($"site at tick {_tick}: {w[2]}: {opt.Status}, cost {Price(opt.BuildCost)}, can be built {cm == null || cm.IsValid} ({string.Join(", ", parts)}), builders [{string.Join(", ", builders)}]");
                    }

                    return () => { };
                }

                case "cancel":
                {
                    var ps = Battle.ProductionSystem;
                    var ids = ps._productionProgress._activeList;
                    if (w.Length > 3)       // all of them
                    {
                        int n = 0;
                        Action all = null;
                        for (int i = 0; i < ids.Count; i++)
                        {
                            if (!ps.TryGetActiveProductionProgressModel(ids[i], out var one) || one == null || one.BattleSlotId != Me || one.UnitIdentifier != w[2]) continue;
                            var id = ids[i];
                            all += () => game.CancelProduction(id);
                            n++;
                        }

                        why = n + " of them";
                        return all ?? (() => { });
                    }

                    for (int i = 0; i < ids.Count; i++)
                    {
                        if (!ps.TryGetActiveProductionProgressModel(ids[i], out var m) || m == null || m.BattleSlotId != Me || m.UnitIdentifier != w[2]) continue;
                        var it = ids[i];
                        why = $"progress {m.ProductionProgress} of {m.ProductionTime} in #{m.ProducerEntityId}";
                        return () => game.CancelProduction(it);
                    }

                    why = "not in production";
                    return null;
                }

                case "colours":
                    return () => Paint.Force[(int)Me] = w[2];

                case "hurt":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    if (Battle.CombatSystem.TryGetDamageModelId(who[0], out var model)) Battle.CombatSystem.SetHealthRatio(model, Num(w[3]));
                    return () => { };
                }

                case "hit":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    var cs = Battle.CombatSystem;
                    float least = Configs.Configurations.GameConfiguration.MainGameConfig.MinimumIncomingDamageRatio;
                    foreach (int e in who)
                    {
                        if (!cs.TryGetDamageModelId(e, out var id) || !cs.TryGetDamageModel(id, out var dm) || dm == null) continue;
                        float share = 1f, damage = Num(w[3]), before = cs.GetCurrentHealth(id);
                        dm.ApplyIncomingDamageMultiplier(ref share);
                        var blow = new KingArt.BattleLib.Data.Actions.DamageTargetActionConfigSimulationData { ArmorPenetration = w.Length > 4 ? Num(w[4]) : 0f, InvulnerabilityPenetration = 1f };
                        blow.DealDamage(-1, e, id, damage, null);
                        float after = cs.GetCurrentHealth(id);
                        Notes.Enqueue(FormattableString.Invariant($"hit at tick {_tick}: {SimRead.Name(e)}, {damage:0} damage with AP {blow.ArmorPenetration:0}, armour {dm.Armor:0.##}, bonuses x{share:0.00}{(dm.HasArmourOfContempt ? FormattableString.Invariant($", pool {dm.CurrentArmourOfContempt:0}") : "")}: health {before:0.0} -> {after:0.0}, {(before - after) / damage:0.000} of it; the game's least share is {least:0.###}"));
                    }

                    return () => { };
                }

                case "attach":
                {
                    List<int> he = Owned(w[2]), them = Owned(w[3]);
                    if (he.Count == 0 || them.Count == 0) { why = "no such unit"; return null; }
                    // By the game's button the squad joins the commander; joining him to it on top of that makes a ring, and the simulation's thread
                    // dies without a word (runs guapass-panels1, guapass-last).
                    foreach (int e in new[] { he[0], them[0] })
                        if (Battle.UnitSystem.IsUnitAttachedToAnotherUnit(e, out _, out _) || Battle.UnitSystem.IsAnotherUnitAttached(e, out _, out _))
                        {
                            why = SimRead.Name(e) + " is joined already";
                            return () => { };
                        }

                    bool done = Battle.UnitSystem.AttachUnit(he[0], them[0], false);
                    Notes.Enqueue($"attach at tick {_tick}: {SimRead.Name(he[0])} to {SimRead.Name(them[0])}: {done}");
                    return () => { };
                }

                case "board":
                case "rightclick":
                {
                    List<int> go = Owned(w[2]), into = Owned(w[3]);
                    if (go.Count == 0 || into.Count == 0) { why = "no such unit"; return null; }
                    why = string.Join(", ", go.ConvertAll(SimRead.Name)) + " -> " + SimRead.Name(into[0]);
                    int to = into[0];
                    if (w[1] == "board")
                        return () =>
                        {
                            Select(game, go.ToArray());
                            Transports.Order(to, false);
                        };
                    return () =>
                    {
                        KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>().SelectEntity(go[0], true);
                        Select(game, go.ToArray());
                        Transports.TestClick(to);
                    };
                }

                case "mouse":
                {
                    List<int> go = Owned(w[2]), into = Owned(w[3]);
                    if (go.Count == 0 || into.Count == 0) { why = "no such unit"; return null; }
                    if (!SimRead.At(into[0], out float mx, out float my)) { why = "the carrier has no place"; return null; }
                    int to = into[0];
                    if (w.Length > 4 && w[4] == "both") go.Add(to);
                    why = string.Join(", ", go.ConvertAll(SimRead.Name)) + " -> " + SimRead.Name(to);
                    return () =>
                    {
                        var sel = KingArt.GameCore.ServiceLocator.GetService<KingArt.Selection.ISelectionManager>();
                        for (int i = 0; i < go.Count; i++) sel.SelectEntity(go[i], i == 0);
                        Select(game, go.ToArray());
                        SpawnTest.Look(mx, my);
                        Transports.TestMouse(to, mx, my);
                    };
                }

                case "enter":
                {
                    List<int> go = Owned(w[2]);
                    int into = SimRead.Structures(1).Find(s => SimRead.Id(s) == w[3]);
                    if (go.Count == 0 || into == 0) { why = "no such unit or building"; return null; }
                    why = string.Join(", ", go.ConvertAll(SimRead.Name)) + " -> " + SimRead.Name(into) + "; " + Waiting();
                    return () =>
                    {
                        Select(game, go.ToArray());
                        game.EnterStructure(into);
                    };
                }

                case "deploy":
                {
                    var who = Owned(w[2]).FindAll(e => Battle.ReserveSystem.IsUnitInReserve(e));
                    if (who.Count == 0) { why = "nobody of that name in the reserve"; return null; }
                    var id = Battle.ReserveSystem.GetDeployableForUnitEntityId(who[0]);
                    if (!Battle.ReserveSystem.TryGetDeployableReservistModel(id, out var m) || !m.ReadyToDeploy) { why = "not ready"; return null; }
                    why = $"{SimRead.Name(who[0])}, takes a reserve place: {m.IsUsingSlot}; {Waiting()}";
                    return () => game.DeployReservist(id, new Vector2D(Num(w[3]), Num(w[4])), 0f);
                }

                case "stow":
                    Transports.AskStow((int)Num(w[2]), w.Length > 3);
                    return () => { };

                case "unstow":
                    Transports.AskUnstow((int)Num(w[2]));
                    return () => { };

                case "reserve":
                {
                    Notes.Enqueue($"reserve at tick {_tick}, slot {w[2]}: {Transports.Reserve((int)Num(w[2]))}");
                    int at = _tick;
                    return () => Notes.Enqueue($"bars at tick {at}: {Transports.Bars()}");
                }

                case "cardclick":
                case "cardfocus":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    return () => Transports.TestCard(who[0], w[1] == "cardfocus");
                }

                case "photo":
                    return () => Notes.Enqueue("photo " + Overlay.PhotoOf(1, w[3], w[2]));

                case "build":
                {
                    var cs = Battle.ConstructionSystem;
                    if (!cs.TryGetConstructionOptionByIdentifier(Me, w[2], out var opt) || opt == null) { why = "no such construction option"; return null; }
                    if (Short(opt.BuildCost, out why)) return null;
                    var id = opt.ModelId;
                    int builder = -1;                      // the nearest who got no other site in the last 40 s: a new order makes a builder leave the one he was sent to
                    float best = float.MaxValue;
                    foreach (int e in SimRead.Units(1))
                    {
                        if (!CanBuild(e, id)) continue;
                        float far = SimRead.Far(e, Num(w[3]), Num(w[4])) + (Sent.TryGetValue(e, out int t) && _tick - t < 640 ? 2e9f : 0f);
                        if (builder < 0 || far < best) (builder, best) = (e, far);
                    }
                    // Space Marine buildings come by themselves, without a builder
                    bool alone = builder < 0 && KingArt.Data.StructureData.TryGetData(opt.StructureIdentifier, out var plan) && plan?.SimulationData?.CanConstructByItself == true;
                    if (builder < 0 && !alone) { why = "nobody can build it"; return null; }
                    var at = new Vector2D(Num(w[3]), Num(w[4]));
                    float dir = Num(w[5]) * (float)Math.PI / 180f;
                    why = $"{(alone ? "by itself" : SimRead.Name(builder))}, status {opt.Status}, cost {Price(opt.BuildCost)}";
                    if (!alone) Sent[builder] = _tick;
                    return () =>
                    {
                        if (!alone) Select(game, builder);
                        game.StartConstruction(Me, id, at, dir, false);
                    };
                }

                case "produce":
                {
                    var ps = Battle.ProductionSystem;
                    var opts = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Production.ProductionOptionId>();
                    bool other = w[2].Length > 2 && w[2][1] == ':';
                    int slot = other ? w[2][0] - '0' : 1;
                    var unit = other ? w[2].Substring(2) : w[2];
                    var halls = SimRead.Structures(slot);
                    if (other) halls.Reverse();
                    bool every = other && w.Length > 3 && w[3] == "*";
                    var all = new List<(int hall, KingArt.BattleLib.Production.ProductionOptionId option)>();
                    foreach (int s in halls)
                    {
                        if (!ps.IsProductionProvider(s, out var provider)) continue;
                        opts.Clear();
                        ps.GetAvailableProductionOptionsFill(provider, opts);
                        for (int i = 0; i < opts.Count; i++)
                        {
                            var id = opts[i];
                            var m = ps.GetProductionOption(id);
                            if (m == null || m.Identifier != unit) continue;
                            if (every)
                            {
                                all.Add((s, id));
                                continue;
                            }

                            if (!other && Short(m.BuildCosts, out why)) return null;
                            why = $"{SimRead.Name(s)}, status {m.Status}, cost {Price(m.BuildCosts)}";
                            if (!other) _paid = (unit, Have(KingArt.BattleLib.Resources.ResourceType.Requisition), Have(KingArt.BattleLib.Resources.ResourceType.Power), _tick + 80);
                            int times = w.Length > 3 ? (int)Num(w[3]) : 1;
                            return () =>
                            {
                                for (int k = 0; k < times; k++) game.StartProduction(s, (BattleSlotId)slot, id);
                            };
                        }
                    }

                    if (all.Count > 0)
                    {
                        why = $"{all.Count} buildings";
                        return () =>
                        {
                            foreach (var (hall, option) in all) game.StartProduction(hall, (BattleSlotId)slot, option);
                        };
                    }

                    why = "no structure offers it";
                    return null;
                }

                case "research":
                {
                    var rs = Battle.ResearchSystem;
                    var opts = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Research.ResearchOptionModel>();
                    foreach (int s in SimRead.Structures(1))
                    {
                        if (!rs._entityIdToResearchId.ContainsKey(s)) continue;
                        opts.Clear();
                        rs.GetAvailableResearchOptions(s, opts);
                        for (int i = 0; i < opts.Count; i++)
                        {
                            var m = opts[i];
                            if (m == null || m.Identifier != w[2]) continue;
                            if (Short(m.BuildCost, out why)) return null;
                            var id = m.ModelId;
                            if (!rs.CanBeResearched(s, Me, id)) { why = $"not allowed yet ({m.Status}, {m.LockedReason})"; return null; }
                            why = $"{SimRead.Name(s)}, status {m.Status}, cost {Price(m.BuildCost)}";
                            return () => game.StartResearch(s, Me, id);
                        }
                    }

                    why = "no structure offers it";
                    return null;
                }

                case "upgrade":
                {
                    var us = Battle.UpgradeSystem;
                    if (!us.TryGetUpgradeOption(Me, w[3], out var opt) || opt == null) { why = "no such upgrade option"; return null; }
                    _before.Clear();
                    foreach (int u in SimRead.Units(1))
                        foreach (var (id0, _) in SimRead.Members(u)) _before.Add(id0);
                    var id = opt.ModelId;
                    foreach (int e in Owned(w[2]))
                    {
                        var slots = us.GetUpgradeSlots(e);
                        for (int i = 0; slots != null && i < slots.Length; i++)
                            for (int k = 0; k < slots[i].UpgradeOptions.Count; k++)
                            {
                                if (!slots[i].UpgradeOptions[k].Equals(id)) continue;
                                if (Short(opt.UpgradeCost, out why)) return null;
                                if (us.TryGetEntityUpgrades(e, out var all) && !all.IsAvailableUpgradeOption(slots[i], opt, out var no)) { why = $"{SimRead.Name(e)} may not have it: {no}"; return null; }
                                int sid = slots[i].Id;
                                // the game's status says "Visible" and the order goes out all the same: only the conditions tell
                                why = $"{SimRead.Name(e)}, status {opt.Status}, cost {Price(opt.UpgradeCost)}, {Conditions(e, id)}";
                                // a place that is taken, such as a commander's weapon: the game's button replaces what is there
                                if (slots[i].SlotState == KingArt.BattleLib.Public.Upgrades.UpgradeSlotState.Installed) return () => game.ReplaceUpgrade(e, Me, id, sid);
                                return () => game.StartUpgrade(e, Me, id, sid);
                            }
                    }

                    why = "nobody has a place for it";
                    return null;
                }

                case "store":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    foreach (int e in who) Battle.ReserveSystem.AddUnit(e, KingArt.BattleLib.Production.DeploymentType.Droppod, null, true, true, true, null, -1f, 0f, -1);
                    why = $"{who.Count} units; {Waiting()}";
                    return () => { };
                }

                case "cover":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    int e = who[0], wall = Cover.Nearest(e, Num(w[3]), Num(w[4]), w.Length > 5);
                    if (wall < 0) { why = "no such wall for it"; return null; }
                    why = $"{SimRead.Name(e)} to #{wall}";
                    return () => { Select(game, e); game.EnterManableStructure(wall, false); };
                }

                case "style":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    why = string.Join(", ", who.ConvertAll(SimRead.Name));
                    var style = w[3] == "melee" ? KingArt.BattleLib.Combat.CombatStyle.Melee : KingArt.BattleLib.Combat.CombatStyle.Ranged;
                    return () =>
                    {
                        Select(game, who.ToArray());
                        game.ChangeCombatStyle(style);
                    };
                }

                case "stop":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    why = string.Join(", ", who.ConvertAll(SimRead.Name));
                    return () =>
                    {
                        Select(game, who.ToArray());
                        game.Halt();
                    };
                }

                case "move":
                case "attackmove":
                case "capture":
                case "ability":
                {
                    var who = Owned(w[2]);
                    if (who.Count == 0) { why = "no such unit"; return null; }
                    var names = who.ConvertAll(SimRead.Name);
                    why = string.Join(", ", names);
                    if (w[1] == "ability")
                    {
                        int target = -1;
                        if (w[4] == "self") target = who[0];
                        else if (w[4] == "enemy")
                        {
                            SimRead.At(who[0], out float ux, out float uy);
                            target = Nearest(ux, uy);
                            if (target < 0) { why = "no enemy unit"; return null; }
                        }
                        else if (w[4].StartsWith("unit_", StringComparison.Ordinal))
                        {
                            var on = Owned(w[4]);
                            if (on.Count == 0) { why = "no such target"; return null; }
                            target = on[0];
                        }

                        return UseAbility(who, w[3], target, target < 0 ? Num(w[4]) : 0f, target < 0 ? Num(w[5]) : 0f, ref why);
                    }

                    var goal = new Vector2D(Num(w[3]), Num(w[4]));
                    if (w[1] == "capture")
                    {
                        int point = SimRead.Conquerable(goal.X, goal.Y);
                        if (point < 0) { why = "no point there"; return null; }
                        why += " -> " + SimRead.Name(point);
                        return () =>
                        {
                            Select(game, who.ToArray());
                            game.CaptureConquerable(point, false);
                        };
                    }

                    if (w[1] == "attackmove")
                        return () =>
                        {
                            Select(game, who.ToArray());
                            game.AttackMove(goal, false);
                        };
                    return () =>
                    {
                        Select(game, who.ToArray());
                        game.Move(goal, new Vector2D(0f, 1f), -1, false);
                    };
                }
            }

            why = "unknown verb";
            return null;
        }

        /// <summary>The unit of slots 4-6 (the other team on the test map; slot 2 on a map for two) nearest to a place, or -1. Simulation thread.</summary>
        internal static int Nearest(float x, float y)
        {
            int best = -1;
            float bd = 1e9f;
            bool two = SimRead.Structures(4).Count + SimRead.Units(4).Count == 0;
            for (int slot = two ? 2 : 4; slot <= (two ? 2 : 6); slot++)
                foreach (int e in SimRead.Units(slot))
                {
                    float d = SimRead.Far(e, x, y);
                    if (d < bd) { bd = d; best = e; }
                }

            return best;
        }

        /// <summary>
        /// What the main thread has to call for an ability to be used by a player, or null and the reason why not. target: a unit
        /// (the user itself for abilities that need no target), or -1 and a place. Simulation thread.
        /// </summary>
        internal static Action UseAbility(List<int> who, string ability, int target, float x, float y, ref string why)
        {
            var game = Lobby.CurrentGame;
            if (!SimRead.Ability(who[0], ability, out var type, out var aid, out var state)) { why = SimRead.Name(who[0]) + " does not have it"; return null; }
            if (state.State != KingArt.BattleLib.Abilities.AbilityState.ReadyToExecute || !state.Enabled) { why = $"not ready: {state.State}, enabled {state.Enabled}"; return null; }
            SimRead.At(who[0], out float ux, out float uy);
            if (target >= 0) SimRead.At(target, out x, out y);
            var to = new Vector2D(x, y);
            float dx = to.X - ux, dy = to.Y - uy, len = (float)Math.Sqrt(dx * dx + dy * dy);
            var face = len < 0.1f ? new Vector2D(1f, 0f) : new Vector2D(dx / len, dy / len);
            why += $"; {type}, target type {state.TargetType}{(target >= 0 && target != who[0] ? ", on " + SimRead.Name(target) : "")}, {len:0.0} m";
            return () =>
            {
                Select(game, who.ToArray());
                game.UseAbility(type, ability, target, to, face, false, false);
            };
        }

        /// <summary>The slot's reserve in one line.</summary>
        static string Waiting() => $"reserve full: {Battle.ReserveSystem.IsReserveFull(Me)}, places taken {Battle.ReserveSystem.GetUsedReserveSlotsCount(Me)}";

        static void Select(KingArt.GameLib.Game game, params int[] ids)
        {
            var l = new Il2CppSystem.Collections.Generic.List<int>();
            foreach (int i in ids) l.Add(i);
            game.Select(SelectMode.Replace, l, Me);
        }

        static List<int> Owned(string spec)
        {
            int slot = 1;
            if (spec.Length > 2 && spec[1] == ':' && char.IsDigit(spec[0]))
            {
                slot = spec[0] - '0';
                spec = spec.Substring(2);
            }

            bool all = spec.EndsWith("*", StringComparison.Ordinal);
            int hash = spec.IndexOf('#');
            int nth = hash < 0 ? 1 : int.Parse(spec.Substring(hash + 1), CultureInfo.InvariantCulture);
            var id = all ? spec.Substring(0, spec.Length - 1) : hash < 0 ? spec : spec.Substring(0, hash);
            var r = new List<int>();
            foreach (int e in SimRead.Units(slot))
                if (SimRead.Id(e) == id) r.Add(e);
            foreach (int e in SimRead.Structures(slot))
                if (SimRead.Id(e) == id) r.Add(e);
            if (all) return r;
            return r.Count < nth ? new List<int>() : new List<int> { r[nth - 1] };
        }

        /// <summary>What the game asks before it lets this unit have the upgrade, as the running battle holds it.</summary>
        static string Conditions(int e, KingArt.BattleLib.Upgrades.UpgradeOptionId id)
        {
            var level = Battle.VeterancySystem.HasVeterancy(e, out var vid) && Battle.VeterancySystem.TryGetLevel(vid, out int now, out int max) ? $"unit level {now} of {max}" : "unit without levels";
            if (!Battle.UpgradeSystem.TryGetEntityUpgrades(e, out var all) || !all.UpgradeOptionIdToConditionId.TryGetValue(id, out var cid) || (int)cid < 0) return level + ", no conditions";
            var parts = new List<string>();
            var cm = Battle.ConditionSystem.GetConditionsModel(cid);
            for (int c = 0; cm?.Conditions != null && c < cm.Conditions.Length; c++)
                parts.Add($"{(cm.Conditions[c].IsValid ? "ok" : "FAILS")} {Ai.Describe(cm.Conditions[c].Condition)}");
            return $"{level}, conditions {(Battle.ConditionSystem.IsConditionValid(cid) ? "met" : "NOT MET")} [{string.Join("; ", parts)}]";
        }

        static readonly Dictionary<int, int> Sent = new();      // builder -> tick of his last "build"

        static bool CanBuild(int unit, KingArt.BattleLib.Construction.ConstructionOptionId id)
        {
            if (!Battle.ConstructionSystem._entityIdToConstructionOptions.TryGetValue(unit, out var l) || l == null) return false;
            for (int i = 0; i < l.Count; i++)
                if (l[i].Equals(id)) return true;
            return false;
        }

        // the three kinds of price lists the game has
        static List<(string type, float amount, float have)> Costs(object prices)
        {
            var r = new List<(string, float, float)>();
            void Add(KingArt.BattleLib.Resources.ResourceCost c) => r.Add((c.TypeOfResource.ToString(), c.Amount, Battle.ResourceSystem.GetResource(Me, c.TypeOfResource)));
            if (prices is Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Resources.ResourceCost> l)
                for (int i = 0; i < l.Count; i++) Add(l[i]);
            else if (prices is IEnumerable<KingArt.BattleLib.Resources.ResourceCost> a)
                foreach (var c in a) Add(c);
            return r;
        }

        static bool Short(object prices, out string why)
        {
            why = null;
            foreach (var (type, amount, have) in Costs(prices))
                if (have < amount) why = $"not enough {type} ({amount:0} wanted)";
            return why != null;
        }

        static string Price(object prices)
        {
            var r = new List<string>();
            foreach (var (type, amount, have) in Costs(prices)) r.Add($"{amount:0} {type} of {have:0}");
            return r.Count == 0 ? "nothing" : string.Join(" + ", r);
        }

        /// <summary>For writing a script: what the slot has and what it may order.</summary>
        static void List()
        {
            void Safe(string what, Action a)
            {
                try
                {
                    a();
                }
                catch (Exception e)
                {
                    Notes.Enqueue($"have: {what} not readable: {e.Message}");
                }
            }

            foreach (int e in SimRead.Units(1))
                Safe("unit", () =>
                {
                    SimRead.At(e, out float x, out float y);
                    var abilities = new List<string>();
                    foreach (var a in SimRead.AbilityIds())
                        if (SimRead.Ability(e, a, out var t, out _, out var st)) abilities.Add($"{a} ({t}, {st.TargetType}, {st.State}{(st.Enabled ? "" : ", off")})");
                    Notes.Enqueue($"have: unit {SimRead.Name(e)} at {x:0.0},{y:0.0}; abilities: {string.Join("; ", abilities)}");
                });
            var ps = Battle.ProductionSystem;
            foreach (int s in SimRead.Structures(1))
            {
                Notes.Enqueue("have: structure " + SimRead.Name(s));
                Safe("production", () =>
                {
                    if (!ps.IsProductionProvider(s, out var provider)) return;
                    var opts = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Production.ProductionOptionId>();
                    ps.GetAvailableProductionOptionsFill(provider, opts);
                    for (int i = 0; i < opts.Count; i++)
                    {
                        var m = ps.GetProductionOption(opts[i]);
                        Notes.Enqueue($"have:   produce {m.Identifier} {m.Status}, {Price(m.BuildCosts)}, {m.BuildTime:0} s");
                    }
                });
                Safe("research", () =>
                {
                    if (!Battle.ResearchSystem._entityIdToResearchId.ContainsKey(s)) return;
                    var opts = new Il2CppSystem.Collections.Generic.List<KingArt.BattleLib.Research.ResearchOptionModel>();
                    Battle.ResearchSystem.GetAvailableResearchOptions(s, opts);
                    for (int i = 0; i < opts.Count; i++) Notes.Enqueue($"have:   research {opts[i].Identifier} {opts[i].Status}, {Price(opts[i].BuildCost)}, {opts[i].Duration} s");
                });
            }

            foreach (int p in SimRead.Conquerables())
                Safe("point", () =>
                {
                    SimRead.At(p, out float x, out float y);
                    Notes.Enqueue($"have: point {SimRead.Name(p)} of slot {SimRead.Slot(p)} at {x:0.0},{y:0.0}");
                });
            foreach (var kv in Packs.ForSlot(1)?.ToTwin ?? new Dictionary<string, string>())
                if (kv.Value.StartsWith("con_", StringComparison.Ordinal))
                    Safe("construction", () =>
                    {
                        if (!Battle.ConstructionSystem.TryGetConstructionOptionByIdentifier(Me, kv.Value, out var m) || m == null) return;
                        var by = new List<string>();
                        foreach (int e in SimRead.Units(1))
                            if (CanBuild(e, m.ModelId)) by.Add(SimRead.Name(e));
                        Notes.Enqueue($"have: build {kv.Value} {m.Status}, {Price(m.BuildCost)}, by [{string.Join(", ", by)}]");
                    });
        }
    }

    /// <summary>Questions to the simulation, for its own thread only. Nothing here changes it.</summary>
    internal static class SimRead
    {
        static readonly Il2CppSystem.Collections.Generic.List<int> Ids = new Il2CppSystem.Collections.Generic.List<int>();

        static List<int> Taken()
        {
            var r = new List<int>(Ids.Count);
            for (int i = 0; i < Ids.Count; i++) r.Add(Ids[i]);
            r.Sort();
            return r;
        }

        internal static List<int> Units(int slot)
        {
            Ids.Clear();
            Battle.UnitSystem.GetBattleSlotUnitsEntityIds((BattleSlotId)slot, Ids);
            return Taken();
        }

        internal static List<int> Structures(int slot)
        {
            Ids.Clear();
            Battle.StructureSystem.GetBattleSlotStructuresEntityIds((BattleSlotId)slot, Ids);
            return Taken();
        }

        internal static bool Alive(int e) => Battle.EntitySystem.ContainsEntity(e);

        internal static string Id(int e)
        {
            if (!Alive(e)) return "gone";
            if (Battle.UnitSystem.TryGetUnitInfo(e, out _, out string name)) return name;
            return Battle.StructureSystem.IsStructure(e, out var s) ? Battle.StructureSystem.GetIdentifier(s) : "?";
        }

        /// <summary>The living members of a squad, vehicles too: entity, "model id, health".</summary>
        internal static List<(int id, string text)> Members(int unit)
        {
            Ids.Clear();
            Battle.UnitSystem.GetAliveMemberEntityIds(unit, Ids);
            var r = new List<(int, string)>();
            foreach (int m in Taken())
            {
                var health = Battle.CombatSystem.TryGetDamageModelMemberId(m, out var dm) ? Battle.CombatSystem.GetFullMemberHealth(dm).ToString("0", CultureInfo.InvariantCulture) : "?";
                r.Add((m, $"{Battle.ConfigDataProviderSystem.GetDataIdentifier(m)}, full health {health}"));
            }

            return r;
        }

        internal static string Name(int e) => Id(e) + " #" + e.ToString(CultureInfo.InvariantCulture);

        internal static int Slot(int e) => Battle.BattleParticipantSystem.TryGetBattleSlotId(e, out var s) ? (int)s : -100;

        internal static bool At(int e, out float x, out float y)
        {
            x = y = 0f;
            if (!Alive(e) || !Battle.SpatialSystem.TryGetPosition(e, out var p)) return false;
            x = p.X;
            y = p.Y;
            return true;
        }

        internal static float Far(int e, float x, float y) => At(e, out float ex, out float ey) ? (float)Math.Sqrt((ex - x) * (ex - x) + (ey - y) * (ey - y)) : 1e9f;

        internal static List<int> Conquerables()
        {
            Ids.Clear();
            Battle.ConquerSystem.FillAllConquerableEntityIds(Ids);
            return Taken();
        }

        internal static int Conquerable(float x, float y)
        {
            int best = -1;
            float bd = 15f;
            foreach (int e in Conquerables())
            {
                float d = Far(e, x, y);
                if (d < bd) { bd = d; best = e; }
            }

            return best;
        }

        static readonly KingArt.BattleLib.Abilities.AbilityType[] Types = (KingArt.BattleLib.Abilities.AbilityType[])Enum.GetValues(typeof(KingArt.BattleLib.Abilities.AbilityType));

        internal static bool Ability(int unit, string id, out KingArt.BattleLib.Abilities.AbilityType type, out KingArt.BattleLib.Systems.AbilityId aid, out KingArt.BattleLib.Abilities.AbstractAbilityState state)
        {
            var s = Battle.AbilitySystem;
            foreach (var t in Types)
            {
                type = t;
                if (t == KingArt.BattleLib.Abilities.AbilityType.None || !s.HasAbility(t, unit, id, out aid, false)) continue;
                if (s.TryGetAbility(t, aid, out state) && state != null) return true;
            }

            type = default;
            aid = default;
            state = null;
            return false;
        }

        /// <summary>The ability ids of slot 1's pack, and the donor's without a twin.</summary>
        internal static List<string> AbilityIds()
        {
            var r = new List<string>();
            var p = Packs.ForSlot(1);
            if (p != null)
                foreach (var v in p.ToTwin.Values)
                    if (v.StartsWith("abi_", StringComparison.Ordinal)) r.Add(v);
            if (p != null)
                foreach (var a in p.Abilities)
                    if (a.Own) r.Add(a.Id);
            return r;
        }
    }

    /// <summary>
    /// [Test] OrderLog: debug/orders.tsv, "tick, kind, text". Kind "command": Battle.ProcessCommand got it (ticks and camera
    /// positions left out). Kind "carried out", "seen", "not carried out": what the simulation shows afterwards. Everything
    /// hangs on the command itself, so a recording and its replay can be compared line by line.
    /// </summary>
    internal static class OrderLog
    {
        internal static bool On;
        /// <summary>For the recording of online battles: the commands, without what became of them.</summary>
        internal static bool CommandsOnly;
        const int Look = 4;              // ticks between two looks at the simulation
        const int GiveUp = 1600;         // ticks an order may take

        class Watch
        {
            public string What;
            public int Since;
            /// <summary>null = not yet; "+text" = carried out, the end; anything else = seen on the way (each text once).</summary>
            public Func<string> See;
            public readonly HashSet<string> Seen = new HashSet<string>();
        }

        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;
        static readonly List<Watch> Watches = new List<Watch>();
        static StreamWriter _out;
        static int _tick = -1, _errors, _battles;
        static readonly List<int> Selected = new List<int>();

        internal static void Install(Harmony h)
        {
            if (!On) return;
            h.Patch(AccessTools.Method(typeof(Battle), "ProcessCommand"), prefix: new HarmonyMethod(typeof(OrderLog), nameof(Command)));
            Plugin.Note("hooked Battle.ProcessCommand (order log)");
            h.Patch(AccessTools.Method(typeof(Battle), "ComputeTick"), postfix: new HarmonyMethod(typeof(OrderLog), nameof(AfterTick)));
            Plugin.Note("hooked Battle.ComputeTick (order log)");
        }

        /// <summary>A new battle (Game.SetupBattle).</summary>
        internal static void Reset(bool online)
        {
            if (!On) return;
            _out?.Dispose();
            _out = null;
            if (CommandsOnly && !online) return;
            _out = new StreamWriter(Path.Combine(Determinism.Folder, CommandsOnly || _battles++ == 0 ? "orders.tsv" : $"orders_{_battles}.tsv"), false, new UTF8Encoding(false)) { NewLine = "\n", AutoFlush = true };
            _tick = -1;
            Watches.Clear();
            Selected.Clear();
        }

        static void Write(string kind, string text) => _out?.WriteLine(_tick.ToString(Inv) + "\t" + kind + "\t" + text);

        static string F(float v) => v.ToString("0.0", Inv);

        static string Names(IEnumerable<int> ids)
        {
            var r = new List<string>();
            foreach (int i in ids) r.Add(SimRead.Name(i));
            return string.Join(", ", r);
        }

        public static void AfterTick(int __0)
        {
            _tick = __0;
            if (__0 % Look != 0) return;
            for (int i = Watches.Count - 1; i >= 0; i--)
            {
                var w = Watches[i];
                try
                {
                    var s = w.See();
                    if (s != null && s.StartsWith("+", StringComparison.Ordinal))
                    {
                        Write("carried out", $"{w.What}: {s.Substring(1)} ({__0 - w.Since} ticks after the command)");
                        Watches.RemoveAt(i);
                        continue;
                    }

                    if (s != null && w.Seen.Add(s)) Write("seen", w.What + ": " + s);
                    if (__0 - w.Since <= GiveUp) continue;
                    Write("not carried out", $"{w.What}: nothing after {__0 - w.Since} ticks");
                    Watches.RemoveAt(i);
                }
                catch (Exception e)
                {
                    Watches.RemoveAt(i);
                    if (_errors++ < 20) Write("not carried out", w.What + ": " + e.Message);
                }
            }
        }

        static void Expect(string what, Func<string> see)
        {
            if (!CommandsOnly) Watches.Add(new Watch { What = what, Since = _tick, See = see });
        }

        public static void Command(KingArt.CommandStream.Control.ICommand __0)
        {
            if (_out == null) return;
            try
            {
                var c = __0?.TryCast<KingArt.CommandStream.Control.AbstractCommand>();
                if (c == null) return;
                var type = c.CommandId;
                if (type == KingArt.CommandStream.Control.CommandType.TickCommand || type == KingArt.CommandStream.Control.CommandType.CameraStateBroadcastCommand) return;
                Write("command", $"operator {c.OperatorId} request {c.RequestId} {type} {Describe(c)}");
            }
            catch (Exception e)
            {
                if (_errors++ < 20) Write("command", "not readable: " + e.Message);
            }
        }

        static string Describe(KingArt.CommandStream.Control.AbstractCommand c)
        {
            if (c.TryCast<SelectCommand>() is { } sel)
            {
                Selected.Clear();
                for (int i = 0; sel.EntityIds != null && i < sel.EntityIds.Count; i++) Selected.Add(sel.EntityIds[i]);
                return $"{sel.Mode} [{Names(Selected)}]";
            }

            if (c.TryCast<StartProductionCommand>() is { } prod)
            {
                var id = Battle.ProductionSystem.GetProductionOption(prod.ProductionOptionId)?.Identifier ?? "?";
                int slot = (int)prod.BattleSlotId, by = prod.EntityId;
                var had = new HashSet<int>(SimRead.Units(slot));
                Expect("produce " + id, () =>
                {
                    foreach (int e in SimRead.Units(slot))
                        if (!had.Contains(e) && SimRead.Id(e) == id && SimRead.At(e, out float x, out float y)) return $"+{SimRead.Name(e)} stands at {F(x)},{F(y)}";
                    return null;
                });
                return $"{id} in {SimRead.Name(by)}";
            }

            if (c.TryCast<KingArt.BattleLib.Construction.Commands.StartConstructionCommand>() is { } con)
            {
                var opt = Battle.ConstructionSystem.GetConstructionOption(con.BattleSlotId, con.ConstructionOptionId);
                var id = opt?.StructureIdentifier ?? "?";
                int slot = (int)con.BattleSlotId;
                float px = con._positionX, py = con._positionY;
                var had = new HashSet<int>(SimRead.Structures(slot));
                Expect("build " + id, () =>
                {
                    foreach (int e in SimRead.Structures(slot))
                    {
                        if (had.Contains(e) || SimRead.Id(e) != id || !Battle.StructureSystem.IsStructure(e, out var s)) continue;
                        SimRead.At(e, out float x, out float y);
                        if (Battle.StructureSystem.IsConstructionFinished(s)) return $"+{SimRead.Name(e)} stands finished at {F(x)},{F(y)}, phase {Battle.StructureSystem.GetCurrentPhase(s)}";
                        return $"{SimRead.Name(e)} at {F(x)},{F(y)}, phase {Battle.StructureSystem.GetCurrentPhase(s)}";
                    }

                    return null;
                });
                return $"{opt?.Identifier} ({id}) at {F(px)},{F(py)} direction {F(con.Direction)} by [{Names(Selected)}]";
            }

            if (c.TryCast<KingArt.BattleLib.Research.Commands.StartResearchCommand>() is { } res)
            {
                var slot = res.BattleSlotId;
                var id = Battle.ResearchSystem.GetResearchOption(slot, res.ResearchOptionId)?.Identifier ?? "?";
                Expect("research " + id, () => Battle.ResearchSystem.IsResearched(slot, id) ? "+researched" : Battle.ResearchSystem.IsResearching(slot, id) ? "in progress" : null);
                return $"{id} in {SimRead.Name(res.ResearcherEntityId)}";
            }

            if (c.TryCast<KingArt.BattleLib.Upgrades.Commands.StartUpgradeCommand>() is { } upg) return Upgrade(upg.EntityId, upg.UpgradeSlotId, upg.BattleSlotId, upg.UpgradeOptionId);
            if (c.TryCast<KingArt.BattleLib.Upgrades.Commands.ReplaceUpgradeCommand>() is { } rpl) return Upgrade(rpl.EntityId, rpl.UpgradeSlotId, rpl.BattleSlotId, rpl.UpgradeOptionId);

            string Upgrade(int e, int place, BattleSlotId slot, KingArt.BattleLib.Upgrades.UpgradeOptionId want)
            {
                var id = Battle.UpgradeSystem.GetUpgradeOption(slot, want)?.Identifier ?? "?";
                Expect("upgrade " + id, () => Battle.UpgradeSystem.HasUpgradeSlotted(e, place, out var got) && got.Equals(want) ? "+installed in " + SimRead.Name(e) : Battle.UpgradeSystem.HasUpgradeInProgress(e) ? "in progress" : null);
                return $"{id} in {SimRead.Name(e)}, place {place}";
            }

            if (c.TryCast<ChangeCombatStyleCommand>() is { } sty)
            {
                var want = sty.CombatStyle;
                var squads = Selected.ToArray();
                Expect($"style {want} of {Names(squads)}", () => Array.TrueForAll(squads, e => Battle.BehaviourSystem.GetBehaviour(e)?.CurrentCombatStyle == want) ? "+switched" : null);
                return $"{want} by [{Names(squads)}]";
            }

            if (c.TryCast<MoveCommand>() is { } mv)
            {
                if (mv._targetEntityId >= 0) return Board(mv._targetEntityId);
                Go("move", mv._positionX, mv._positionY, false);
                return $"to {F(mv._positionX)},{F(mv._positionY)} by [{Names(Selected)}]";
            }

            if (c.TryCast<AttackMoveCommand>() is { } am)
            {
                Go("attack-move", am._positionX, am._positionY, true);
                return $"to {F(am._positionX)},{F(am._positionY)} by [{Names(Selected)}]";
            }

            if (c.TryCast<CaptureConquerableCommand>() is { } cap)
            {
                int point = cap.ConquerableEntityId, slot = Selected.Count > 0 ? SimRead.Slot(Selected[0]) : 1;
                SimRead.At(point, out float x, out float y);
                var name = SimRead.Name(point);
                Expect("capture " + name, () =>
                {
                    if (SimRead.Alive(point) && SimRead.Slot(point) == slot) return $"+{SimRead.Name(point)} belongs to slot {slot}";
                    // a captured point can become another structure on the same place
                    foreach (int e in SimRead.Structures(slot))
                        if (SimRead.Far(e, x, y) < 3f) return $"+{SimRead.Name(e)} of slot {slot} stands there";
                    return SimRead.Alive(point) && Battle.ConquerSystem.IsBeingConquered(point) ? "being captured" : null;
                });
                return $"{name} of slot {SimRead.Slot(point)} at {F(x)},{F(y)} by [{Names(Selected)}]";
            }

            if (c.TryCast<TriggerStratagemCommand>() is { } str)
            {
                var id = str.Identifier;
                int slot = (int)str.BattleSlotId;
                Expect("stratagem " + id, () =>
                {
                    var s = StratagemTest.Find(slot, id);
                    return s != null && s.CurrentCooldown > 0f ? $"+done, in cooldown for {F(s.CurrentCooldown)} s" : null;
                });
                var to = str.StratagemTargets;
                return $"{id} of slot {slot} at {(to != null && to.Count > 0 ? F(to[0].TargetPosition.X) + "," + F(to[0].TargetPosition.Y) + " building '" + to[0].StructureIdentifier + "'" : "no place")}";
            }

            if (c.TryCast<UseAbilityCommand>() is { } ab)
            {
                var id = ab._identifier;
                foreach (int u in new List<int>(Selected))
                {
                    if (!SimRead.Ability(u, id, out _, out _, out _)) continue;
                    SimRead.At(u, out float x0, out float y0);
                    Expect($"ability {id} of {SimRead.Name(u)}", () =>
                    {
                        if (!SimRead.Ability(u, id, out _, out _, out var st)) return null;
                        SimRead.At(u, out float x, out float y);
                        if (st.State == KingArt.BattleLib.Abilities.AbilityState.Cooldown) return $"+done, in cooldown for {F(st.CurrentCooldown)} s; the unit was at {F(x0)},{F(y0)}, is at {F(x)},{F(y)}";
                        return st.State == KingArt.BattleLib.Abilities.AbilityState.ReadyToExecute ? null : "state " + st.State;
                    });
                }

                return $"{id} at {F(ab._targetPositionX)},{F(ab._targetPositionY)} target {ab.TargetEntityId} by [{Names(Selected)}]";
            }

            return "";
        }

        /// <summary>The way to a transport: off the field, or not.</summary>
        static string Board(int to)
        {
            foreach (int u in new List<int>(Selected))
            {
                var name = SimRead.Name(u);
                Expect($"board of {name}", () => Battle.ReserveSystem.IsUnitInReserve(u) ? "+off the field" : SimRead.Alive(u) ? null : "+gone for good");
            }

            return $"to {SimRead.Name(to)} by [{Names(Selected)}]";
        }

        /// <summary>Both kinds of marching: where each selected unit was, whether it fought, when it got there.</summary>
        static void Go(string what, float tx, float ty, bool fights)
        {
            foreach (int u in new List<int>(Selected))
            {
                if (!SimRead.At(u, out float x0, out float y0)) continue;
                var name = SimRead.Name(u);
                Expect($"{what} of {name}", () =>
                {
                    if (!SimRead.At(u, out float x, out float y)) return "the unit is gone";
                    if (SimRead.Far(u, tx, ty) < 6f) return $"+from {F(x0)},{F(y0)} to {F(x)},{F(y)}";
                    return fights && Battle.CombatSystem.IsInCombat(u, KingArt.BattleLib.Combat.WeaponIterationMode.IncludeMembers) ? "fights on the way" : null;
                });
            }
        }
    }
}
