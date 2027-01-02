using System;
using System.Collections.Generic;
using Assets.Code.UI.com.kingart.dow.ui.Party;
using KingArt.BattleLib.Config;
using KingArt.GameLib;
using KingArt.Ui.Public.MVVM;

namespace DoW4Factions
{
    /// <summary>
    /// Choosing a pack: its entry in the lobby faction list has the pack's own commanders. When the battle is set up
    /// the slot becomes its donor faction, the commander its donor twin (then the pack's own unit), and the slot is
    /// remembered so its units, buildings, texts and pictures are the pack's.
    /// </summary>
    internal static class Lobby
    {
        internal static Game CurrentGame;
        /// <summary>Battle slot of a pack -> the id of the commander chosen for it.</summary>
        internal static readonly Dictionary<int, string> Commander = new Dictionary<int, string>();
        /// <summary>Test: slot -> pack id picked automatically in the lobby.</summary>
        internal static readonly Dictionary<int, string> ForceInLobby = new Dictionary<int, string>();
        static readonly HashSet<int> SwitchedFaction = new HashSet<int>();
        /// <summary>[Test] CommanderRefresh: false = the blank commander column of 0.4.5 and before.</summary>
        internal static bool RefreshTwice = true;

        internal static int LocalSlot
        {
            get
            {
                try
                {
                    return CurrentGame == null ? -1 : (int)CurrentGame.LocalPlayerBattleSlotId;
                }
                catch
                {
                    return -1;
                }
            }
        }

        /// <summary>
        /// Take the AI off a battle slot. Two places hold it, and the second is the one the battle reads:
        /// 1. BattleSetup.Slot.AIType, which the lobby sets. ServiceGame.SetupClient turns it into an operator list
        ///    (ServiceGame.CreateOperatorsConfig: an AIOperatorConfig per slot with that AIType; slot 1 with AIType
        ///    None or LastStand becomes a HumanOperatorConfig) and stores the list in BattleSetup.OperatorsConfig,
        ///    all of it BEFORE it calls Game.SetupBattle. Changed in this prefix alone it comes too late.
        /// 2. BattleSetup.OperatorsConfig.Operators[i] (the AIOperatorConfig whose BattleSlotId is the slot).
        ///    Game.SetupBattle builds the battle from it: Battle..ctor -> BattleParticipantSystem..ctor makes an
        ///    AIOperator per AIOperatorConfig, and AISystem..ctor makes an AI player only for the operators that
        ///    BattleParticipantSystem.GetAIs(Campaign) and GetAIs(Skirmish) return, i.e. whose config says Campaign or
        ///    Skirmish. With AIType None the slot keeps its operator (the game makes the same thing itself for a
        ///    slot other than 1 that has no AI) and gets no AI player.
        /// (Read from the game's code with Cpp2IL; the method names are the game's.)
        /// </summary>
        static void NoAIFor(BattleSetup setup, BattleSetup.Slot s, int id)
        {
            try
            {
                var none = KingArt.BattleLib.Config.OperatorConfigs.AIType.None;
                var was = s.AIType;
                int changed = 0;
                var ops = setup.OperatorsConfig?.Operators;
                if (ops != null)
                    for (int i = 0; i < ops.Count; i++)
                    {
                        var ai = ops[i]?.TryCast<KingArt.BattleLib.Config.OperatorConfigs.AIOperatorConfig>();
                        if (ai == null || (int)ai.BattleSlotId != id || ai.AIType == none) continue;
                        ai.AIType = none;
                        changed++;
                    }

                s.AIType = none;
                if (changed > 0) Plugin.Note($"showcase: slot {id} was to be played by the {was} AI; its operator is set to AI type None for this battle (ShowcaseNoAI; ShowcaseNoAI=false keeps the AI)");
                else if (was != none) Plugin.Note($"showcase: slot {id} has AI type {was} in the lobby's slot but no AI operator in the battle's operator list ({(ops == null ? "no list" : ops.Count + " operators")}): nothing to switch off there (ShowcaseNoAI)");
            }
            catch (Exception e)
            {
                Plugin.Note($"showcase: slot {id}: the AI could not be switched off ({e.Message}); the battle goes on with it");
            }
        }

        /// <summary>
        /// The slots a person plays. From the battle's operator list, not from Slot.AIType: that says Skirmish for the player's own
        /// slot too. The game has the list ready before Game.SetupBattle (offline from the lobby; online ServiceGame.SetupClientAsync
        /// makes it from the relay server's list of players) and builds the battle's operators from it, so it is the same on every client.
        /// </summary>
        static HashSet<int> People(BattleSetup setup)
        {
            var r = new HashSet<int>();
            var ops = setup?.OperatorsConfig?.Operators;
            for (int i = 0; ops != null && i < ops.Count; i++)
                if (ops[i]?.TryCast<KingArt.BattleLib.Config.OperatorConfigs.HumanOperatorConfig>() != null) r.Add((int)ops[i].BattleSlotId);
            return r;
        }

        /// <summary>The level of the computer player of a slot, from the same list; -1 = no computer player there.</summary>
        static int Level(BattleSetup setup, int slot)
        {
            var ops = setup?.OperatorsConfig?.Operators;
            for (int i = 0; ops != null && i < ops.Count; i++)
                if (ops[i]?.TryCast<KingArt.BattleLib.Config.OperatorConfigs.AIOperatorConfig>() is { } ai && (int)ai.BattleSlotId == slot
                    && ai.AIType != KingArt.BattleLib.Config.OperatorConfigs.AIType.None) return (int)ai.AIDifficulty;
            return -1;
        }

        /// <summary>
        /// The hero list of a pack slot (donor ids): the primarch is never the commander, whatever an earlier lobby or a recording
        /// left there. A person's slot gets him as a second hero, which is what makes his build option work (docs/avatars-plan.md),
        /// and so does a computer player's from Medium up (Primarch.cs). <paramref name="level"/>: the computer player's, -1 = none known.
        /// </summary>
        static void Primarchs(Pack pack, Il2CppSystem.Collections.Generic.List<string> heroes, int slot, bool person, int level)
        {
            for (int i = heroes.Count - 1; i >= 0; i--)
                if (pack.Heroes.Exists(h => h.Primarch && h.Donor == heroes[i])) heroes.RemoveAt(i);
            if (heroes.Count == 0 && pack.Commanders.Count > 0) heroes.Add(pack.Commanders[0].Donor);
            foreach (var h in pack.Heroes)
            {
                if (!h.Primarch) continue;
                bool ai = !person && Primarch.AI && level >= Primarch.FromLevel;
                if (person || ai) heroes.Add(h.Donor);
                if (ai) Primarch.Give(slot, h.Id);
                Plugin.Note($"slot {slot}: primarch {h.Id} {(person || ai ? "can be bought beside the commander" : "is not for this slot")}" +
                            (person ? "" : $" (computer player, {(level < 0 ? "level unknown" : ((KingArt.BattleLib.Config.OperatorConfigs.AIDifficulty)level).ToString())})"));
            }
        }

        /// <summary>Game.SetupBattle prefix: find pack slots, hand them to their donor faction, swap commanders.</summary>
        public static void SetupBattle(Game __instance, KingArt.BattleLib.Config.ScenarioConfig __1, KingArt.BattleLib.Config.BattlePlanConfig __3, BattleSetup __4, bool __5, bool __6)
        {
            CurrentGame = __instance;
            Online.BattleBegins();
            Packs.ClearSlots();
            Ai.Reset();
            Hive.ResetLookups();
            SpawnTest.Reset();
            TwoHeroes.Reset();
            Primarch.Reset();
            DeathTest.Reset();
            Voices.Reset();
            Resource.Reset();
            PlayerOrders.NewBattle();
            Hints.Reset();
            Whitelists.Restore();
            Overlay.ReleaseAll();
            bool online = __5 || Online.Pretending;
            OrderLog.Reset(online);
            Abilities.Reset();
            Stages.Reset();
            Doors.Reset();
            Work.Reset();
            StageFilm.Reset();
            Transports.Reset();
            StockTransports.Undo();
            Altars.Reset();
            AltarAi.Reset();
            Giants.Reset();
            Marks.Reset();
            // online: the packs in the lobby's slots and nothing else (no test slot, mission or arena), or nothing of ours at all
            FaultWatch.Disarm();
            Gate.PretendScenario = __1?.Identifier;
            if (online && !Online.Begin(__4))
            {
                FactionList.Disarm();
                return;
            }

            try
            {
                var slots = __4?.Slots;
                if (slots == null) return;

                if ((Arena.On || DeathTest.On || LangTest.EveryPack) && !online)
                    foreach (var p in Packs.All) Hive.Prepare(p);
                if (!online)
                {
                    Own.TestDrift();
                    if (Determinism.On || Fingerprint.Detail.Length > 0) Fingerprint.BattleBegins(null);
                    Determinism.Prepare();
                }

                var people = People(__4);
                bool settled = !online && Saves.Settled(__4, __6);   // a loaded or restarted battle
                Transports.People = people;
                foreach (var s in slots)
                {
                    if (s == null) continue;
                    int id = (int)s.BattleSlotId;
                    if ((Arena.On || DeathTest.On) && !online) NoAIFor(__4, s, id);
                    var pack = online ? Online.ForFaction(s.ChosenFaction) : Packs.ForFaction(s.ChosenFaction);
                    bool mission = false;
                    if (settled) pack ??= Saves.PackOf(s, __6);
                    if (pack == null && !online)
                    {
                        // test: a donor-faction slot named in the config plays the pack
                        foreach (var p in Packs.All)
                            if (p.TestSlots.Contains(id) && s.ChosenFaction == p.Donor) pack = p;
                        if (pack == null) mission = (pack = MissionPack(__1?.Identifier, id, s.ChosenFaction)) != null;
                    }

                    var heroes = s.ChosenHeroIdentifiers;
                    if (heroes != null)
                    {
                        for (int i = heroes.Count - 1; i >= 0; i--)
                        {
                            var hero = Packs.HeroOf(heroes[i], out var owner);
                            if (hero == null) continue;
                            // a pack commander left over after switching the slot to another faction: its donor twin
                            // if that faction can field it, else gone
                            if (owner == pack || s.ChosenFaction == owner.Donor) heroes[i] = hero.Donor;
                            else heroes.RemoveAt(i);
                        }
                    }

                    if (pack != null)
                    {
                        Hive.Prepare(pack);
                        // a scripted mission names its heroes itself
                        if (heroes != null && (!mission || heroes.Count == 0)) Primarchs(pack, heroes, id, people.Contains(id) && !mission, mission ? -1 : Level(__4, id));
                        if (heroes != null)
                        {
                            // pack commanders are units of their own
                            for (int i = 0; i < heroes.Count; i++)
                                if (heroes[i] != null && pack.ToTwin.TryGetValue(heroes[i], out var th) && KingArt.Data.UnitData.TryGetData(th, out _))
                                    heroes[i] = th;
                        }

                        if (TwoHeroes.On && id == SpawnTest.Slot) TwoHeroes.Choose(heroes);
                        if (s.ChosenFaction != pack.Donor)
                        {
                            Plugin.Note($"slot {id} plays {pack.Name} ({s.ChosenFaction} in the lobby): {pack.Donor} rules underneath");
                            s.ChosenFaction = pack.Donor;
                        }

                        // a faction the lobby does not know gets no chapter / dynasty / clan: Space Marine units then
                        // crash the game when the first one spawns. Give the slot the donor's default.
                        try
                        {
                            // from the pack, not from the game's helper: calling FactionExtensions here killed the game
                            var sub = pack.Subfaction;
                            if (RealModel.Schemes.TryGetValue(id, out var real)) { s.ModelVariantScheme = s.SubFactionOverride = real; Plugin.Note($"real model: slot {id} is painted as {real}, set scheme was '{s.SetSchemeIdentifier}'"); }
                            if (!string.IsNullOrEmpty(sub))
                            {
                                if (string.IsNullOrEmpty(s.ModelVariantScheme)) s.ModelVariantScheme = sub;
                                if (string.IsNullOrEmpty(s.SubFactionOverride)) s.SubFactionOverride = sub;
                            }
                        }
                        catch (Exception e)
                        {
                            Plugin.Note($"slot {id}: default subfaction not set: {e.Message}");
                        }

                        Packs.Assign(id, pack);
                        if (!people.Contains(id) && !mission) AltarAi.Give(pack, id, Level(__4, id));
                        if (people.Contains(id)) Hints.Prepare(pack);
                        Commander[id] = heroes != null && heroes.Count > 0 ? heroes[0] : null;
                        Ai.Prepare(pack);
                        // showcase: no skirmish AI for the slot that is shown, so what is spawned for it stays where
                        // it is put (the AI takes every unit of its slot and walks it off, and builds)
                        if (((UnitFilm.On || GroupShot.On) && id == SpawnTest.Slot) || (SpawnTest.ShowcaseOn && SpawnTest.NoAI && string.Equals(pack.Id, SpawnTest.Showcase, StringComparison.OrdinalIgnoreCase)))
                            NoAIFor(__4, s, id);
                    }
                    else if (id > 0 && (people.Contains(id) || s.AIType != KingArt.BattleLib.Config.OperatorConfigs.AIType.None)) Packs.Stock.Add(s.ChosenFaction);

                    Plugin.Note($"battle slot {id}: {s.ChosenFaction}, heroes [{(heroes == null ? "" : string.Join(",", ToList(heroes)))}], AI {s.AIType}{(pack != null ? ", PACK " + pack.Id : "")}; {Schemes(s)}");
                }
            }
            catch (Exception e)
            {
                Plugin.Note("SetupBattle hook failed: " + e);
            }

            // the scenario's per-slot whitelists know stock ids only: the pack slots' twins are added (Whitelists.cs)
            Whitelists.Apply(__1);
            StockTransports.Begin(__1, __3, __4, __6);
            Saves.Made(online ? null : __4);
            // pack slots with a pack.json "resource" block: their income rule starts with the battle (Resource.cs)
            if (Packs.AnySlots) Resource.Begin(__6 && Saves.On);

            FactionList.Disarm();
            DataDump.Run();
        }

        /// <summary>Game.SetupBattle postfix.</summary>
        public static void SetupDone()
        {
            FaultWatch.SetupDone();
            Fingerprint.BattleMade(Online.InBattle);
        }

        /// <summary>
        /// A scripted mission says which of its slots play a pack: AppDomain data "dow4.mission.packs", a
        /// Dictionary&lt;string, string&gt; of scenario id -> "slot:pack,slot:pack", set by whatever plugin brings the mission.
        /// The slot's faction in the scenario must be the pack's donor (the units and rules underneath are the donor's).
        /// </summary>
        static Pack MissionPack(string scenario, int slot, Faction faction)
        {
            if (scenario == null || !(AppDomain.CurrentDomain.GetData("dow4.mission.packs") is Dictionary<string, string> all)
                || !all.TryGetValue(scenario, out var pairs)) return null;
            foreach (var pair in pairs.Split(','))
            {
                var a = pair.Split(':');
                if (a.Length != 2 || !int.TryParse(a[0], out var n) || n != slot) continue;
                var p = Packs.ById(a[1]);
                if (p == null) Plugin.Note($"mission {scenario}: slot {slot} wants pack {a[1]}, which is not installed; it stays {faction}");
                else if (p.Donor != faction) Plugin.Note($"mission {scenario}: slot {slot} is {faction}, pack {p.Id} needs {p.Donor}; it stays {faction}");
                else return p;
            }

            return null;
        }

        /// <summary>The slot's paint scheme and subfaction choices (a lobby faction the game does not know may leave them unset).</summary>
        static string Schemes(BattleSetup.Slot s)
        {
            try
            {
                var defs = s.SubFactionDefinitions;
                var d = "";
                if (defs != null)
                    for (int i = 0; i < defs.Count; i++)
                        d += (i > 0 ? "," : "") + defs[i]?.Faction + "=" + defs[i]?.SubFactionId;
                return $"scheme '{s.SetSchemeIdentifier}' variant '{s.ModelVariantScheme}' subfaction '{s.SubFactionOverride}' defs {(defs == null ? "null" : "[" + d + "]")} fallback '{s.NoHeroFallback}'";
            }
            catch (Exception e)
            {
                return "schemes unreadable: " + e.Message;
            }
        }

        static List<string> ToList(Il2CppSystem.Collections.Generic.List<string> l)
        {
            var r = new List<string>();
            for (int i = 0; i < l.Count; i++) r.Add(l[i]);
            return r;
        }

        static float _nextLook;
        static bool _menuSeen;

        /// <summary>
        /// Every frame of a battle: is it over? Asked of the application's state, not hooked: the game overrides Game.UnloadBattle without calling it
        /// (a hook there never ran in any match before 2026-12-30, so the menus still counted as the battle), and Game.DisposeBattle is also
        /// called by Game.SetupBattle, when the new battle's slots are already set.
        /// </summary>
        internal static void WatchEnd()
        {
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (CurrentGame == null || now < _nextLook) return;
            _nextLook = now + 0.5f;
            try
            {
                var state = KingArt.GameCore.ServiceLocator.GetService<KingArt.GameCore.ApplicationState.IApplicationStateHandler>().CurrentState;
                bool menu = state == KingArt.GameCore.ApplicationState.ApplicationState.MainMenu && !KingArt.GameCore.ServiceLocator.GetService<KingArt.Application.ILoadingManager>().IsLoading;
                if (menu && _menuSeen) UnloadBattle();   // twice in a row: not in the moment a battle begins to load
                _menuSeen = menu;
            }
            catch
            {
                // services on their way out
            }
        }

        /// <summary>Forget the battle (menus show donor texts again).</summary>
        static void UnloadBattle()
        {
            try
            {
                Overlay.ReleaseAll();
            }
            catch
            {
            }

            FaultWatch.Disarm();
            Cards.ResultOver();
            Packs.ClearSlots();
            CurrentGame = null;
            Plugin.Note("battle unloaded");
            Fingerprint.Again(null, "battle unloaded");
            Online.BattleOver();
        }

        /// <summary>PlayerSlotViewModel.RefreshFactionHeroes postfix: a pack's faction entry lists the pack's commanders.</summary>
        public static void RefreshFactionHeroes(PlayerSlotViewModel __instance)
        {
            try
            {
                var entries = __instance?.FactionHeroSetting?.AvailableEntries;
                if (entries == null || Packs.All.Count == 0) return;
                // not online unless packs are allowed there: the other clients would get a commander id they do not know
                if (Online.Blocked) return;
                if (Clicks.Count > 0 || ListTest.Spec.Length > 0) Remember(__instance);
                var bsetup = __instance.AssignedSetupSlot?.BattleSetup;
                if (bsetup == null) return;
                var pack = Packs.ForFaction(bsetup.ChosenFaction);
                int sid = (int)bsetup.BattleSlotId;
                if (pack == null && ForceInLobby.TryGetValue(sid, out var want) && SwitchedFaction.Add(sid))
                {
                    var wp = Packs.ById(want);
                    if (wp != null)
                    {
                        // test: pick the pack in the faction list the way a player would
                        __instance.AssignedSetupSlot.SwitchFaction(wp.Enum);
                        Plugin.Note($"lobby: slot {sid} switched to faction {wp.Name}");
                        return;
                    }
                }

                if (pack == null)
                {
                    // another faction's list: none of ours belong here
                    for (int i = entries.Count - 1; i >= 0; i--)
                        if (entries[i]?.Text != null && Packs.HeroOf(entries[i].Text, out _) != null) entries.RemoveAt(i);
                    return;
                }

                // the game filled the list for the donor faction: remember the donor icons, then make it the pack's list
                var donorIcon = new Dictionary<string, string>(StringComparer.Ordinal);
                string anyIcon = null;
                bool have = false;
                for (int i = 0; i < entries.Count; i++)
                {
                    var t = entries[i]?.Text;
                    if (t == null) continue;
                    if (pack.HeroById.ContainsKey(t)) have = true;
                    else
                    {
                        donorIcon[t] = entries[i].Icon;
                        anyIcon ??= entries[i].Icon;
                    }
                }

                if (!have)
                {
                    foreach (var hero in pack.Commanders)
                    {
                        string ic = Cards.LobbyKey(pack, hero.Card) is string own ? own
                            : donorIcon.TryGetValue(hero.Donor, out var di) ? di : anyIcon;
                        var e = new DropDownImageEntry(hero.Id, ic);
                        try
                        {
                            e.TooltipTitle = Lang.Own(pack, hero.Name) ?? hero.Id;
                            e.TooltipContent = Lang.Own(pack, hero.Blurb) ?? "";
                        }
                        catch
                        {
                        }

                        entries.Add(e);
                    }
                }

                for (int i = entries.Count - 1; i >= 0; i--)
                {
                    var t = entries[i]?.Text;
                    if (!pack.IsCommander(t)) entries.RemoveAt(i);
                }

                var chosen = bsetup.ChosenHeroIdentifiers;
                // another player's row: only show what he chose. Choosing here would be sent as our own commander.
                bool mine = Online.Now == Online.Place.Offline || __instance.AssignedSetupSlot.MayChangeProperties;
                if (mine && pack.Commanders.Count > 0 && (chosen == null || chosen.Count == 0 || !pack.IsCommander(chosen[0])))
                    Select(__instance, pack.Commanders[0].Id);
                else ShowChosen(__instance);
                // The game knows no commanders for a pack's faction value: it has just emptied this list, chosen nothing and
                // locked it, so the commander column stayed blank until something else refreshed the row. Asked again, now
                // that the list has entries, it takes the chosen one, shows its picture and unlocks the list.
                if (!have && RefreshTwice) __instance.RefreshFactionHeroes(false);
                if (!have) Plugin.Note($"lobby: {pack.Name} commanders in slot {sid}");
            }
            catch (Exception e)
            {
                Plugin.Note("RefreshFactionHeroes hook failed: " + e);
            }
        }

        /// <summary>[Test] LobbyClicks: "row:pack" picks, made one after the other through the lobby's own faction lists. Also row:number =
        /// that commander, row:list = open the commander list for the picture, row:left=hero id = a choice left from an earlier lobby,
        /// row:refresh = the game fills the row again, row:small = all rows collapsed, as they are without the mouse on them.</summary>
        internal static readonly List<(int row, string pack)> Clicks = new List<(int row, string pack)>();
        static float _clickAt = -1f;
        static int _click;
        static bool _clickLook;
        static KingArt.Ui.Public.Components.SingleSelectDropdown _clickOpen, _clickClose;

        /// <summary>The commander lists drawn in a slot's row: as many entries as the row's list, and the same ones.</summary>
        static List<KingArt.Ui.Public.Components.SingleSelectDropdown> CommanderLists(int row, List<KingArt.Ui.Public.Components.SingleSelectDropdown> factions)
        {
            var r = new List<KingArt.Ui.Public.Components.SingleSelectDropdown>();
            float y = factions[row - 1].transform.position.y, line = Math.Abs(factions[0].transform.position.y - factions[1].transform.position.y);
            foreach (var vm in Rows)
            {
                if (vm.AssignedSetupSlot?.BattleSetup == null || (int)vm.AssignedSetupSlot.BattleSetup.BattleSlotId != row) continue;
                var entries = vm.FactionHeroSetting.AvailableEntries;
                foreach (var d in UnityEngine.Object.FindObjectsOfType<KingArt.Ui.Public.Components.SingleSelectDropdown>(true))
                {
                    if (entries.Count == 0 || d.options.Count != entries.Count || Math.Abs(d.transform.position.y - y) >= 0.3f * line) continue;
                    bool same = true;
                    for (int i = 0; i < entries.Count; i++) same &= d.options[i]?.text == entries[i]?.Text;
                    if (same) r.Add(d);
                }
            }

            return r;
        }

        public static void Tick()
        {
            if (_click >= Clicks.Count) return;
            float now = UnityEngine.Time.realtimeSinceStartup;
            if (now < _clickAt) return;
            try
            {
                var (row, id) = Clicks[_click];
                if (_clickLook && id == "small")
                {
                    // the collapsed rows have no lists to go by: every commander picture there is
                    NoteHeroImages(null, 0f);
                    UnityEngine.ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"click_{_click + 1}.png"));
                    _clickLook = false;
                    _click++;
                    _clickAt = now + 1f;
                    return;
                }

                if (!_clickLook)
                    foreach (var vm in Rows) vm.Minimized = false;   // a collapsed row has no lists
                var lists = new List<KingArt.Ui.Public.Components.SingleSelectDropdown>();
                foreach (var d in UnityEngine.Object.FindObjectsOfType<KingArt.Ui.Public.Components.SingleSelectDropdown>())
                    if (d.isActiveAndEnabled && d.options.Count > 0 && FactionList.IsFactionList(d)) lists.Add(d);
                _clickAt = now + 1f;
                if (lists.Count < row) return;   // the lobby is not open yet
                // the sandbox always has the game's telemetry question open, in front of what the pictures are to show
                var ui = KingArt.GameCore.ServiceLocator.GetService<KingArt.Ui.Public.Services.IPopUpManager>();
                if (ui != null && ui.HasOpenPopUp())
                {
                    ui.Hide(true);
                    return;
                }

                if (_clickClose != null) _clickClose.Hide();
                _clickClose = null;
                lists.Sort((a, b) => b.transform.position.y.CompareTo(a.transform.position.y));
                if (!_clickLook)
                {
                    if (id == "small")
                    {
                        foreach (var vm in Rows) vm.Minimized = true;
                        Plugin.Note("lobby clicks: rows collapsed");
                        _clickLook = true;
                        return;
                    }

                    if (int.TryParse(id, out var pick))
                    {
                        // a number: that entry of the row's commander list
                        foreach (var d in CommanderLists(row, lists))
                            if (pick < d.options.Count)
                            {
                                Plugin.Note($"lobby clicks: row {row} picks commander {d.options[pick].text}");
                                d.value = pick;
                            }

                        _clickLook = true;
                        return;
                    }

                    if (id == "list" || id == "refresh" || id.StartsWith("left=", StringComparison.Ordinal))
                    {
                        if (id == "list")
                            foreach (var d in CommanderLists(row, lists))
                            {
                                if (!d.gameObject.activeInHierarchy) continue;
                                var names = new List<string>();
                                foreach (var x in d.options) names.Add(x?.text);
                                Plugin.Note($"lobby clicks: row {row} opens its commander list: [{string.Join(", ", names)}]");
                                d.Show();
                                _clickOpen = d;
                            }

                        foreach (var vm in Rows)
                        {
                            var bs = vm.AssignedSetupSlot?.BattleSetup;
                            if (bs == null || (int)bs.BattleSlotId != row) continue;
                            if (id == "refresh") vm.RefreshFactionHeroes(false);
                            if (!id.StartsWith("left=", StringComparison.Ordinal) || bs.ChosenHeroIdentifiers == null) continue;
                            bs.ChosenHeroIdentifiers.Clear();
                            bs.ChosenHeroIdentifiers.Add(id.Substring(5));
                            Plugin.Note($"lobby clicks: slot {row} has {id.Substring(5)} chosen, as if left from an earlier lobby");
                            break;
                        }

                        _clickLook = true;
                        return;
                    }

                    var name = Packs.ById(id)?.Name ?? id;   // a stock faction by the start of its name
                    var o = lists[row - 1].options;
                    int at = -1;
                    for (int i = 0; i < o.Count; i++)
                        if (o[i]?.text == name || (at < 0 && Packs.ById(id) == null && o[i]?.text != null && o[i].text.StartsWith(id, StringComparison.OrdinalIgnoreCase))) at = i;
                    Plugin.Note($"lobby clicks: row {row} picks {name} (entry {at})");
                    if (at >= 0) lists[row - 1].value = at;
                    _clickLook = true;
                    return;
                }

                // what the row's commander list holds one second later, and a picture
                foreach (var vm in Rows)
                {
                    var s = vm?.AssignedSetupSlot?.BattleSetup;
                    if (s == null || Packs.ForFaction(s.ChosenFaction) == null) continue;
                    var h = vm.FactionHeroSetting;
                    Plugin.Note($"lobby clicks: slot {(int)s.BattleSlotId} {Packs.ForFaction(s.ChosenFaction).Id}: {h.AvailableEntries.Count} commanders, shown '{h.SelectedEntry?.Text}', icon '{vm.Icon}', locked {h.Locked}");
                }

                NoteHeroImages(lists[row - 1].transform, 0.4f * Math.Abs(lists[0].transform.position.y - lists[1].transform.position.y));
                UnityEngine.ScreenCapture.CaptureScreenshot(System.IO.Path.Combine(Plugin.DebugDir, $"click_{_click + 1}.png"));
                if (_clickOpen != null && _click + 1 < Clicks.Count) _clickClose = _clickOpen;
                _clickOpen = null;
                _clickLook = false;
                _click++;
            }
            catch (Exception e)
            {
                Plugin.Note("lobby clicks: " + e);
                _click = Clicks.Count;
            }
        }

        /// <summary>The commander and faction pictures in a row (null = in all rows, only what is drawn), with the size they are drawn at.</summary>
        static void NoteHeroImages(UnityEngine.Transform row, float near)
        {
            foreach (var im in UnityEngine.Object.FindObjectsOfType<UnityEngine.UI.Image>(true))
            {
                if (row == null ? !im.gameObject.activeInHierarchy : Math.Abs(im.transform.position.y - row.position.y) > near) continue;
                var path = "";
                int up = 0;
                for (var t = im.transform; t != null && up < 6; t = t.parent, up++) path = t.name + "/" + path;
                if (path.IndexOf("Hero", StringComparison.OrdinalIgnoreCase) < 0 || path.Contains("Viewport") || !(path.EndsWith("StateIcon/") || path.EndsWith("Item Icon/"))) continue;
                var r = im.rectTransform.rect;
                Plugin.Note($"  image {path} active {im.gameObject.activeSelf}/{im.gameObject.activeInHierarchy} enabled {im.enabled} sprite {im.sprite?.name ?? "-"} alpha {im.color.a:0.00} rect {r.width:0}x{r.height:0} keeps aspect {im.preserveAspect}");
            }
        }

        static readonly List<PlayerSlotViewModel> Rows = new List<PlayerSlotViewModel>();

        /// <summary>For tests: opens the collapsed rows, as the mouse on the panel does.</summary>
        internal static void Expand()
        {
            foreach (var vm in Rows) vm.Minimized = false;
        }

        /// <summary>For tests: the name of the pack that a slot has, or the stock faction's.</summary>
        internal static string FactionOf(int slot)
        {
            foreach (var vm in Rows)
            {
                var s = vm.AssignedSetupSlot?.BattleSetup;
                if (s != null && (int)s.BattleSlotId == slot) return Packs.ForFaction(s.ChosenFaction)?.Name ?? s.ChosenFaction.ToString();
            }

            return null;
        }

        static void Remember(PlayerSlotViewModel vm)
        {
            foreach (var r in Rows)
                if (r.Pointer == vm.Pointer) return;
            Rows.Add(vm);
        }

        /// <summary>PlayerSlotViewModel.OnFactionHeroChanged prefix: take over when a pack commander is picked.</summary>
        public static bool OnFactionHeroChanged(PlayerSlotViewModel __instance, DropDownImageEntry __0)
        {
            if (__0 == null || __0.Text == null || Packs.HeroOf(__0.Text, out _) == null) return true;
            Select(__instance, __0.Text);
            return false;
        }

        /// <summary>The game picks the shown commander icon before our entries exist: set it for a pack's choice.</summary>
        static void ShowChosen(PlayerSlotViewModel vm)
        {
            try
            {
                var heroes = vm.AssignedSetupSlot?.BattleSetup?.ChosenHeroIdentifiers;
                var setting = vm.FactionHeroSetting;
                if (heroes == null || setting == null || heroes.Count == 0) return;
                var id = heroes[0];
                if (id == null || Packs.HeroOf(id, out _) == null) return;
                var entries = setting.AvailableEntries;
                for (int i = 0; i < entries.Count; i++)
                {
                    if (entries[i]?.Text == id)
                    {
                        setting.Icon = entries[i].Icon;
                        if (Cards.ShowPicked) vm.Icon = entries[i].Icon;   // the collapsed row's portrait
                        break;
                    }
                }
            }
            catch (Exception e)
            {
                Plugin.Note("ShowChosen: " + e.Message);
            }
        }

        static void Select(PlayerSlotViewModel vm, string id)
        {
            try
            {
                var setupSlot = vm.AssignedSetupSlot;
                if (setupSlot == null) return;
                setupSlot.ChangeFactionHero(id);
                var bs = setupSlot.BattleSetup;
                if (bs != null)
                {
                    if (bs.ChosenHeroIdentifiers == null) bs.ChosenHeroIdentifiers = new Il2CppSystem.Collections.Generic.List<string>();
                    // the game reads the first one
                    if (bs.ChosenHeroIdentifiers.Count == 0 || bs.ChosenHeroIdentifiers[0] != id)
                    {
                        bs.ChosenHeroIdentifiers.Clear();
                        bs.ChosenHeroIdentifiers.Add(id);
                    }
                }

                ShowChosen(vm);
                Plugin.Note($"lobby: slot {(bs == null ? -1 : (int)bs.BattleSlotId)} chose {id}");
            }
            catch (Exception e)
            {
                Plugin.Note("selecting " + id + " failed: " + e);
            }
        }
    }
}
