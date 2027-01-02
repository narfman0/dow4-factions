using System;
using System.Collections.Generic;
using System.IO;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using HarmonyLib;

namespace DoW4Factions
{
    /// <summary>
    /// Faction packs for Dawn of War IV single-player skirmish.
    ///
    /// Each folder BepInEx/plugins/*/packs/&lt;id&gt;/ is a faction (PackFolders.cs; pack.json: id, name, lobby value, donor
    /// faction, commanders). A pack's player runs on the donor faction's rules through twins of the donor's data with
    /// the pack's own identifiers, numbers and names; the pack's models (models/*.tyrm, own skeleton and clips) are
    /// drawn over the hidden donor puppets by mapping.json.
    /// </summary>
    [BepInPlugin(Id, "DoW4 Factions", Version)]
    public sealed class Plugin : BasePlugin
    {
        public const string Id = "narfman0.dow4.factions";
        public const string Version = "0.9.1";
        internal static ManualLogSource Log;
        /// <summary>Dir: BepInEx/plugins/DoW4Factions, for what the plugin writes and test files, whichever faction's copy of the plugin runs.</summary>
        internal static string Dir, DebugDir;
        internal static bool CensusOn, PhotoMainCam, PhotoNoBlur = true;
        internal static float PhotoEvery, PhotoFirst;
        internal static int PhotoMax;
        static StreamWriter _log;

        static readonly System.Globalization.CultureInfo Inv = System.Globalization.CultureInfo.InvariantCulture;

        static bool Num(string s, out float v) => float.TryParse(s, System.Globalization.NumberStyles.Float, Inv, out v);

        public override void Load()
        {
            Log = base.Log;
            _self = this;
            var running = Path.GetDirectoryName(typeof(Plugin).Assembly.Location);
            Dir = Path.Combine(Paths.PluginPath, PackFolders.Home);
            DebugDir = Path.Combine(Dir, "debug");
            Directory.CreateDirectory(DebugDir);
            _log = new StreamWriter(Path.Combine(DebugDir, "factions.log"), false) { AutoFlush = true };
            var enabled = Config.Bind("General", "Enabled", true, "Load faction packs.").Value;
            DonorEffects.On = Config.Bind("General", "HideDonorEffects", true, "Take the donor's status-effect visuals that are drawn from its hidden mesh (Waaagh! fire and the like) off units that have a pack model.").Value;
            Combat.On = Config.Bind("General", "AttackAnimations", true, "Commanders, vehicles and buildings with a pack model play their attack clips and turn their guns to the target (read from the simulation; they have no animation state of their own). false = they stand in their idle clip while they fight, as before 0.3.0.").Value;
            SyncMoves.On = Config.Bind("General", "SyncMoves", true, "Paired melee moves and sync kills are shown on pack models: the donor's move is turned onto the model's own skeleton. false = they run or stand while the game plays the move.").Value;
            foreach (var k in Split(Config.Bind("Test", "SyncMovesPacks", "all", "Test: packs that show paired melee moves, all or a list of pack ids (docs/sync-kills.md).").Value)) SyncMoves.PackIds.Add(k);
            SyncFilm.Max = Config.Bind("Test", "SyncFilm", 0, "Test: films of killing and dying moves of pack units (debug/film_*.jpg), this many.").Value;
            foreach (var k in Split(Config.Bind("Test", "SyncFilmOf", "", "Test: model names (comma-separated). SyncFilm films every blow these models strike in a paired move, and nothing else.").Value)) SyncFilm.Of.Add(k);
            SyncMoves.LeftHanded = Config.Bind("Test", "LeftHanded", true, "Test: false = models marked \"leftHanded\" move like the donor in paired moves, as up to 0.6.0: they cut with the pistol or shield in their right hand.").Value;
            SyncMoves.MirrorRightHanded = Config.Bind("Test", "RightHanded", true, "Test: false = models marked \"rightHanded\" move like the donor in paired moves: on one that strikes with the left hand they swing the empty arm.").Value;
            SyncMoves.PoseLog = Config.Bind("Test", "PoseLog", false, "Test: a checksum of every pose the paired moves give a pack model (debug/poses.tsv), to compare two versions.").Value;
            SyncFilm.DeathsOnly = Config.Bind("Test", "SyncFilmDeaths", false, "Test: SyncFilm films only units that die in such a move.").Value;
            var slots = Config.Bind("Test", "Slots", "", "Test: slot:pack pairs (1:eld,4:dke); a slot playing the pack's donor faction plays the pack (runs that skip the lobby).").Value;
            var lobbySlots = Config.Bind("Test", "LobbySlots", "", "Test: slot:pack pairs picked automatically in the lobby's faction list.").Value;
            Overlay.KeepParked = Config.Bind("Test", "KeepParked", true, "Test: a building or vehicle that leaves the view keeps its pack model. false = as before 0.4.5: taken away, and the donor shows for up to 3 s when it comes back (for comparison runs).").Value;
            Overlay.KeepLooking = Config.Bind("General", "KeepLooking", false, "For faults only: if a unit, building or wreck of a pack shows the look of the faction it is built on, set this to true and tell us. The plugin then looks through the whole scene for such every 3 seconds, as up to 0.9.0, which costs a short stutter each time. false = only in the first seconds of a battle.").Value;
            Overlay.Announce = Config.Bind("Test", "Announce", true, "Test: false = as up to 0.9.0, a vehicle that dies out of view and a hidden donor that is switched on again are left to the look through the scene (KeepLooking).").Value;
            Overlay.FixedBoxes.Clear();
            foreach (var k in Split(Config.Bind("Test", "FixedBox", "", "Test: packs whose units are neither measured nor skinned while nobody sees them (list of pack ids: tyr). It saved nothing when measured (docs/swarm-performance.md).").Value)) Overlay.FixedBoxes.Add(k);
            Overlay.KeepFalling = Config.Bind("Test", "KeepFalling", true, "Test: a building that is destroyed in plain view stays drawn from standing to falling. false = as up to 0.7.0: on Ork rules it was gone for the first 0.2 s.").Value;
            Overlay.KeepLost = Config.Bind("Test", "KeepLost", true, "Test: a building that is lost or destroyed out of view keeps its pack model until its object is gone. and a building's crew (Gretchins) is hidden at once. false = as up to 0.6.0: the donor's showed for up to a second when it came back into view.").Value;
            Overlay.StillRoot = Config.Bind("Test", "StillRoot", true, "Test: false = as up to 0.7.0, pack models are drawn relative to their first joint: in films a building with a fan as its first joint jerks round.").Value;
            Levels.On = Config.Bind("General", "CloseUpModels", true, "Zoomed in, models that have a denser mesh show it. No faction has such a model yet. false = they keep the one of the normal view.").Value;
            var look = Config.Bind("Test", "BuildingLook", "", "Test: buildings drawn in another way, to measure what each costs (words in BuildPerf.cs).").Value;
            if (look.Trim().Length > 0) BuildPerf.Set(look);
            look = Config.Bind("Test", "UnitLook", "", "Test: units drawn in another way, to measure what each costs (words in SwarmPerf.cs, + between them).").Value;
            if (look.Trim().Length > 0) SwarmPerf.Set(look);
            Overlay.Smooth = Config.Bind("Test", "Smooth", true, "Test: pack models are posed every frame, on curves between the keys, with moving blends. false = as in 0.4.6 (for comparing).").Value;
            Own.Drift = Config.Bind("Test", "DonorDrift", false, "Test: the Lion, whom the packs' greatest heroes are copied from, is changed first, the way a balance mod does it.").Value;
            Fingerprint.Detail = Split(Config.Bind("Test", "DataDetail", "", "Test: every value of the entries whose id begins like this goes into debug/data_detail_N.txt.").Value);
            float rate = Config.Bind("Test", "FilmRate", 24f, "Test: pictures a second of the films (UnitFilm, orders film and screen); 0 = every frame of the game.").Value;
            UnitFilm.Step = rate > 0f ? 1f / rate : 0f;
            JumpWatch.On = Config.Bind("Test", "JumpWatch", false, "Test: log every jump of jump troops, the game's own ones too, with the clips in their animator.").Value;
            Felled.On = Config.Bind("Test", "FallAtOnce", true, "Test: false = as up to 0.8.0, a killed soldier's model stands on the game's corpse object until that is gone, and sometimes leaves no body.").Value;
            Felled.Stays = Config.Bind("Test", "EntityStays", false, "Test: the entity of a killed soldier is taken to stay for 5 s, as the game does now and then: with FallAtOnce=false he then leaves no body.").Value;
            Felled.Pieces = Config.Bind("Test", "HidePieces", true, "Test: false = as up to 0.8.0, the donor's armour and weapons that fly off a killed soldier are still drawn.").Value;
            Felled.KeepColour = Config.Bind("Test", "BodiesKeepColour", true, "Test: false = as up to 0.9.0, bullet holes and scorch marks on the ground are painted over the fallen too: they turn grey.").Value;
            DonorWatch.On = Config.Bind("Test", "DonorWatch", false, "Test: log every time the donor's own look is drawn where a pack model belongs, with its length.").Value;
            LangTest.Tour = Split(Config.Bind("Test", "LangTour", "", "Test: language codes (de-DE,ru-RU). The lobby is shown in each of them, one after the other, with a picture (debug/lobby_<code>.png).").Value);
            FactionList.TestLists = Config.Bind("Test", "FactionLists", false, "Test: open every lobby row's faction list in turn and take a picture of each (debug/list_N.png).").Value;
            FactionList.Above = Config.Bind("Test", "FactionListAbove", true, "Test: false = a faction list never opens above its row, as in 0.4.5 to 0.5.0.").Value;
            ListTest.Spec = Config.Bind("Test", "FactionListWalk", "", "Test: row:pack,row:pack... Opens every lobby row's faction list with the lobby scrolled up and down, checks that it is on screen and its last entry can be clicked, then picks these packs with clicks (debug/walk_*.png).").Value.Trim();
            Cards.ShowPicked = Config.Bind("Test", "ShowPicked", true, "Test: false = the closed commander list keeps an empty picture, as in 0.4.5 and before.").Value;
            Lobby.RefreshTwice = Config.Bind("Test", "CommanderRefresh", true, "Test: false = after a pack is picked in the lobby its commander column stays blank, as in 0.4.5 and before.").Value;
            foreach (var (row, pack) in Pairs(Config.Bind("Test", "LobbyClicks", "", "Test: row:pack,row:pack... Picks these in the lobby's faction lists, one after the other, the way a click does (row:number = that entry of the row's commander list, row:list opens that list, row:left=hero id, row:refresh and row:small: see plugin/Lobby.cs); the log says what the commander lists hold and debug/click_N.png shows it.").Value)) Lobby.Clicks.Add((row, pack));
            Hive.Trace = Config.Bind("Test", "HiveTrace", false, "Test: log every twin copy (native crash hunting).").Value;
            Hive.NoAbilities = Config.Bind("Test", "HiveNoAbilities", false, "Test: no ability twins.").Value;
            foreach (var k in Split(Config.Bind("Test", "HiveSkip", "", "Test: kinds of data that get no twins (unit, structure, construction, upgrade, research, stratagem, ability).").Value)) Hive.Skip.Add(k);
            DataDump.Faction = Config.Bind("Test", "DumpFaction", "", "Test: write a stock faction's data with the ids inside to debug/dump_<faction>.txt (SpaceMarine, Ork, Necron, AdeptusMechanicus).").Value;
            Units.NoProjectiles = Config.Bind("Test", "StatsNoProjectiles", false, "Test: a pack's damage/ap keys change only the weapons themselves, not their projectiles, explosions and combi weapons (no copies of those).").Value;
            Follow.PackId = Config.Bind("Test", "Follow", "", "Test: pack id. The game's camera follows that pack's army through the match (every fifth look goes to its base), so screenshots show it and its models get drawn.").Value.Trim();
            Follow.Every = Config.Bind("Test", "FollowEvery", 10f, "Test: seconds between two looks of the Follow camera.").Value;
            Ai.Phases = Config.Bind("Test", "AiPhases", true, "A pack slot's skirmish AI gets its own copy of the donor's build order (phase data, army compositions, build spots) with the pack's ids, so it compares like with like (docs/ai-ids.md). false = the AI plans in the donor's ids and the plugin translates at the hooks (the design before; for comparison runs).").Value;
            AiPlan.On = Config.Bind("Test", "AiPlans", true, "A pack's own build order (ai.json) for its computer player. false = the donor's build order in the pack's ids.").Value;
            AiPlan.TestLate = Config.Bind("Test", "AiLate", -1, "Test: every computer player of a pack plays this one of its late armies (0, 1, 2). -1 = drawn from the battle's seed.").Value;
            foreach (var x in Config.Bind("Test", "AiDonorSlots", "", "Test: on these slots (2,4) a pack's computer player keeps the donor's build order, for old and new side by side.").Value.Split(',', StringSplitOptions.RemoveEmptyEntries))
                if (int.TryParse(x, out var old)) AiPlan.DonorSlots.Add(old);
            AiPatience.Limit = Config.Bind("Test", "AiPatience", 240, "Ticks (16 a second) a building that could be paid may keep a pack's computer player from buying anything else. 0 = for ever, as the game does it.").Value;
            AiLate.On = Config.Bind("Test", "AiLateChoices", true, "A pack's computer player orders its research and uses stratagems after the late army it has drawn (ai.json). false = as the game does it.").Value;
            Ai.EveryStock = Config.Bind("Test", "AiWatchStock", false, "Census: the build order lines of every stock computer player too, not only one per donor faction.").Value;
            Ai.BooksAlways = Config.Bind("Test", "AiBooks", false, "Test: a pack slot's AI books (owned units and structures by id) are filed under the donor ids too, whatever AiPhases says. With AiPhases=false they always are.").Value;
            Hive.Lookups = Config.Bind("Test", "SlotLookups", "construction", "Which of the game's lookups by identifier for a slot turn a donor id into the pack slot's own id: construction = the construction option lookups (what the skirmish AI's building agents ask), all = every hooked lookup (construction, production, upgrade, research, stratagem systems), off = none (the plugin before batch 7: the hooks were there but never changed an argument).").Value.Trim().ToLowerInvariant();
            Ai.Confirm = Config.Bind("Test", "AiBuildConfirm", true, "A pack slot's build scheduler is told about a spawned building under the donor's id as well as the pack's (it confirms a build request by comparing the building's id with its construction option's). false = as before batch 7.").Value;
            Ai.Producers = Config.Bind("Test", "AiProducers", true, "Blackboard.CanStructureProduceUnit on a pack slot: both ids are asked in the slot's own ids. false = only the unit id (before batch 7: a donor building was asked for a pack unit, always no).").Value;
            Ai.DesiredCounts = Config.Bind("Test", "AiDesiredCounts", true, "The desired structure / fortification counts of a pack slot's phase are asked in the id space of the phase table (donor ids while the AI plans in donor ids). false = always the pack's id (before batch 7: never found in a donor table).").Value;
            Ai.Upgrades = Config.Bind("Test", "AiUpgrades", true, "While a pack's AI plans in donor ids: the pack's upgrade ids are appended to the building-upgrade and required-unit-upgrade lists of the donor's phases, so the upgrade agents find the pack slot's options. false = as before batch 7 (no production building tier was ever bought).").Value;
            Whitelists.On = Config.Bind("Test", "Whitelists", true, "A pack slot's construction, production, research and upgrade whitelists (the scenario's, stock ids only) get entries for the pack's twins. false = left alone: where a scenario lists upgrades, pack slots then have none (for comparison runs).").Value;
            Abilities.RichSlot = Config.Bind("Test", "RichSlot", 0, "Test, with AbilityLog: this slot gets 3000 Requisition, 1000 Power and command points every 30 s of play, so that its computer player reaches the equipment it buys last. 0 = nobody.").Value;
            Ai.Optional = Config.Bind("Test", "AiOptionalUpgrades", true, "The computer player of a pack with abilities of its own (units.json \"abilities\") buys optional unit upgrades, the commander's equipment among them, as the donor's does. false = as before: never.").Value;
            foreach (var k in Split(Config.Bind("Test", "ForeignFactionValues", "", "Test: lobby faction values treated as another mod's (comma-separated), to see packs move off them.").Value))
                if (int.TryParse(k, out var fv)) FactionList.TestForeign.Add(fv);
            Hud.TestForeign = Config.Bind("Test", "HudForeign", false, "Test: plant three images of a made-up other mod under the in-game HUD and log whether the recolour left them alone.").Value;
            Resource.On = Config.Bind("Test", "Resources", true, "A pack's pack.json \"resource\" block is used: its own income rule for the donor's faction resource (Waaagh / command points), the donor's own income switched off for its slots when the block says so, its name on the meter's texts (docs/resources.md). false = every pack earns and reads as its donor does (for comparison runs; with Census the meters are still logged).").Value;
            StockTransports.On = Config.Bind("General", "StockTransports", true, "In skirmish the game's own Space Marines and Orks have transports too: the Repulsor Executioner carries one squad, the Gunwagon two. false = both factions as the game has them. Online it counts only in a match with a faction pack, and has to be the same for every player.").Value;
            Seats.On = Config.Bind("General", "TransportSeats", true, "Under the bar over your own transports: one small figure for each squad it has room for, filled when somebody is inside. false = no figures.").Value;
            Transports.OldClick = Config.Bind("Test", "OldClick", false, "Test: a right click on a transport or altar as up to 0.8.0, answered when the button goes down; the game's own order followed when it came up.").Value;
            Transports.Hold = Config.Bind("Test", "HullsHold", true, "Test: false = as up to 0.8.0, a transport makes way for a walking squad although another one is on its way to board it.").Value;
            Transports.OldEnd = Config.Bind("Test", "OldBoarding", false, "Test: a squad whose path ends some metres short of its transport stays outside, as up to 0.8.0.").Value;
            Transports.AiOn = Config.Bind("Test", "AiTransports", true, "Computer players from Medium up carry fresh squads to the front in their transports. false = they use them as tanks only, as up to 0.8.0.").Value;
            Jump.On = Config.Bind("Test", "JumpHeight", true, "Test: false = as up to 0.8.0, jump troops of the packs slide along the ground while they jump.").Value;
            StockTransports.TestFirst = Config.Bind("Test", "StockTransportsFirst", false, "Test: the transports of the game's own factions are put in and taken out again before the battle; with StockTransports=false the battle then has to be the same as without the plugin's doing.").Value;
            Paint.On = Config.Bind("General", "FactionColours", true, "Pack armies are drawn in the colour scheme chosen under [Colours]. false = always the first scheme.").Value;
            PainterTest.PackId = Config.Bind("Test", "Painter", "", "Test: pack id. Opens the Army Painter, picks that pack, walks through its schemes and sets one active, with pictures (debug/painter_*.png).").Value.Trim();
            PainterTest.Forced = Config.Bind("Test", "StageStandIn", false, "Test: the stand-in stage of the Army Painter even when the game has its own.").Value;
            Painter.On = Config.Bind("General", "ArmyPainter", true, "The packs are entries of the game's Army Painter, with their own schemes. false = choose colours under [Colours] only.").Value;
            foreach (var kv in Split(Config.Bind("Test", "SlotSchemes", "", "Test: slot:scheme pairs (2:viorla): the colour scheme those battle slots get.").Value))
            {
                var sc = kv.Split(':');
                if (sc.Length == 2 && int.TryParse(sc[0], out var ss)) Paint.Force[ss] = sc[1];
            }

            Arena.On = Config.Bind("Test", "Arena", false, "Test: squads of any two factions fight on open ground, by the list in arena.tsv; no AI plays (tools/arena.sh).").Value;
            CensusOn = Config.Bind("Test", "Census", false, "Log every puppet type seen, text and image keys, twin tables (debug/).").Value;
            PhotoEvery = Config.Bind("Test", "PhotoEvery", 0f, "Seconds between close-up pictures of pack units (debug/photo_*.png); 0 = off.").Value;
            PhotoFirst = Config.Bind("Test", "PhotoFirst", 40f, "Seconds into a battle before the first picture.").Value;
            PhotoMax = Config.Bind("Test", "PhotoMax", 12, "Pictures per launch.").Value;
            PhotoMainCam = Config.Bind("Test", "PhotoMainCam", false, "Test: gallery photos through the game's camera.").Value;
            PhotoNoBlur = Config.Bind("Test", "PhotoNoBlur", true, "Test: the photo camera renders without depth of field and motion blur (its own HDRP frame settings). false = the camera as it was before.").Value;
            SpawnTest.TourOn = Config.Bind("Test", "ShowcaseTour", true, "Test: showcase moves the game's camera to each spawned unit and building that has no picture yet (the game only makes puppets for what its camera sees). false = the camera stays at slot 1's start.").Value;
            Overlay.Gallery = Config.Bind("Test", "PhotoGallery", false, "Test: photos for a gallery: one per model, 1920x1080, squads framed whole, idle preferred.").Value;

            SpawnTest.Units = Split(Config.Bind("Test", "SpawnUnits", "", "Test: unit ids to spawn (comma-separated).").Value);
            SelectShots.Wanted.AddRange(Split(Config.Bind("Test", "SelectShots", "", "Test: id prefixes (comma-separated). The local player's first unit or building of each is selected and the screen saved: debug/select_<id>.png. A unit's wargear menu is opened, not with :closed behind its id.").Value));
            SelectShots.Money = Config.Bind("Test", "SelectMoney", false, "Test: SelectShots: the local player's slot gets resources before each picture and its computer player buys nothing.").Value;
            SelectShots.Stratagems = Split(Config.Bind("Test", "Stratagems", "", "Test: donor stratagem ids (comma-separated, up to three) that slot SpawnSlot gets in place of the ones its commander brings.").Value);
            SpawnTest.Structures = Split(Config.Bind("Test", "SpawnStructures", "", "Test: structure ids to spawn finished (comma-separated), 5 per row.").Value);
            var spp = Config.Bind("Test", "StructPos", "0;0", "Test: x;y of the first test structure.").Value.Split(';');
            if (spp.Length == 2)
            {
                Num(spp[0], out SpawnTest.StructX);
                Num(spp[1], out SpawnTest.StructY);
            }

            foreach (var xy in Config.Bind("Test", "StructPositions", "", "Test: x;y|x;y... positions for the test structures (overrides StructPos grid).").Value
                         .Split('|', StringSplitOptions.RemoveEmptyEntries))
            {
                var a = xy.Split(';');
                if (a.Length == 2 && Num(a[0], out var px) && Num(a[1], out var py)) SpawnTest.StructPositions.Add((px, py));
            }

            foreach (var pp in Config.Bind("Test", "UnitPositions", "", "Test: x;y|x;y... per spawned unit (else a grid at SpawnPos).").Value
                         .Split('|', StringSplitOptions.RemoveEmptyEntries))
            {
                var xy = pp.Split(';');
                if (xy.Length == 2 && Num(xy[0], out var ux) && Num(xy[1], out var uy)) SpawnTest.UnitPositions.Add((ux, uy));
            }

            SpawnTest.Slot = Config.Bind("Test", "SpawnSlot", 1, "Test: slot that gets them.").Value;
            SpawnTest.Enemies = Split(Config.Bind("Test", "EnemyUnits", "", "Test: enemy unit ids to spawn next to the test units (comma-separated).").Value);
            SpawnTest.EnemySlot = Config.Bind("Test", "EnemySlot", 4, "Test: slot of the enemy test units.").Value;
            SpawnTest.EnemyAt = Config.Bind("Test", "EnemyAt", 20f, "Test: seconds into the battle for the enemy units.").Value;
            var ep = Config.Bind("Test", "EnemyPos", "0;0", "Test: x;y of the enemy test units.").Value.Split(';');
            if (ep.Length == 2 && Num(ep[0], out var ex) && Num(ep[1], out var ey))
            {
                SpawnTest.EnemyX = ex;
                SpawnTest.EnemyY = ey;
            }

            var buy = Config.Bind("Test", "BuyUpgrade", "", "Test: unit id:upgrade id:unit id it becomes. The spawn slot's first unit of that id buys the upgrade the way a player does; the log says the price and what became of the unit.").Value.Split(':');
            if (buy.Length == 3)
            {
                SpawnTest.BuyUnit = buy[0].Trim();
                SpawnTest.BuyUpgrade = buy[1].Trim();
                SpawnTest.BuyTarget = buy[2].Trim();
            }

            UnitFilm.Spec = Config.Bind("Test", "UnitFilm", "", "Test: unit id=model|... Films these units of the spawn slot (they come from SpawnUnits, or from BuyUpgrade) walking and fighting, in real time: debug/uf_*.jpg.").Value.Trim();
            AltarAi.On = Config.Bind("Test", "AvatarAI", true, "Computer players from Hard up may build their pack's altar and give squads for its avatar. false = none of them.").Value;
            Primarch.AI = Config.Bind("Test", "PrimarchAI", true, "Computer players from Medium up may buy their pack's primarch. false = none of them has one, as before.").Value;
            TwoHeroes.Spec = Config.Bind("Test", "TwoHeroes", "", "Test: unit id=model|unit id=model. Two commanders of the spawn slot in one match: both are bought from the headquarters, fight side by side (debug/two_*.png), the second falls and is bought again.").Value.Trim();
            TwoHeroes.Listed = Config.Bind("Test", "TwoHeroesListed", true, "Test: the second one is put on the slot's list of chosen heroes too; false = only the first, as the lobby does it.").Value;
            TwoHeroes.Foes = Split(Config.Bind("Test", "TwoHeroesFoes", "", "Test: enemy unit ids they fight (comma-separated).").Value);
            var tha = Config.Bind("Test", "TwoHeroesAt", "332;-338", "Test: x;y where they fight.").Value.Split(';');
            if (tha.Length == 2 && Num(tha[0], out var thx) && Num(tha[1], out var thy))
            {
                TwoHeroes.X = thx;
                TwoHeroes.Y = thy;
            }

            GroupShot.Models = Split(Config.Bind("Test", "GroupShot", "", "Test: model names (comma-separated). One picture of these models of the spawn slot together, from several headings: debug/group_*.png.").Value);
            GroupShot.ReadSizes(Config.Bind("Test", "GroupShotHeights", "", "Test: name:model=metres,model=metres|name:...: GroupShot takes its pictures once with each of these heights, from one camera.").Value);
            RealModel.Wanted = Config.Bind("Test", "RealModel", "", "Trial: units whose model id holds this text get a model, skeleton and clips of ours that the game loads, draws and animates itself (Addressables/RealModel, docs/native-faction.md).").Value.Trim();
            foreach (var kv in Split(Config.Bind("Test", "RealScheme", "", "Trial: slot:scheme pairs (1:goffs): a colour scheme of the donor faction that the game's own painter gives the slot.").Value)) { var q = kv.Split(':'); if (q.Length == 2 && int.TryParse(q[0], out var n)) RealModel.Schemes[n] = q[1].Trim(); }
            Mapping.StockLook = Config.Bind("Test", "StockLook", "", "Test: units whose model id holds this text keep the game's own look (an extra unit of a pack copy, as a yardstick in a picture).").Value;
            GroupShot.Distance = Config.Bind("Test", "GroupShotDistance", 1f, "Test: how far the GroupShot camera stands, 1 = the group fills the picture.").Value;
            GroupShot.Pitch = Config.Bind("Test", "GroupShotPitch", 16f, "Test: degrees the GroupShot camera looks down.").Value;
            GroupShot.Heading = Config.Bind("Test", "GroupShotHeading", 0f, "Test: where the GroupShot camera stands, 0 = south of the group, 90 = west of it; the pictures are taken around it.").Value;
            SpawnTest.UnitAngle = Config.Bind("Test", "UnitAngle", 0f, "Test: degrees the test units face (0 = north, 90 = +x, 180 = south; the game itself wants radians).").Value;
            SpawnTest.StructAngle = Config.Bind("Test", "StructAngle", 0f, "Test: degrees the test structures face, as UnitAngle.").Value;
            EffectWatch.Radius = Config.Bind("Test", "EffectWatch", 0f, "Test: metres. During a UnitFilm every particle effect that starts this near to the unit is named in the log.").Value;
            OutlineOff.Keep = Config.Bind("Test", "FilmOutline", false, "Test: the photo and film cameras also draw the game's outline of units behind scenery (flat blue and red shapes).").Value;
            Overlay.VehicleDeaths = Config.Bind("Test", "VehicleDeaths", true, "Test: a pack's vehicle falls the moment it dies. false = as before: it stood idle until the donor's wreck had blown up and its entity was gone.").Value;
            DeathTest.Spec = Config.Bind("Test", "Deaths", "", "Test: slot>unit>foe+foe|slot>unit|... Units die one after the other, filmed when they have foes (see plugin/DeathTest.cs); no computer plays.").Value.Trim();
            Num(Config.Bind("Test", "DeathsHealth", "0.04", "Test: share of its health a unit of Deaths has left when its foes come.").Value, out DeathTest.Health);
            UnitFilm.Foes = Split(Config.Bind("Test", "UnitFilmFoes", "", "Test: enemy unit ids spawned for every fight of UnitFilm (comma-separated).").Value);
            UnitFilm.FoesAt = Config.Bind("Test", "UnitFilmFoesAt", 0f, "Test: metres from the unit at which the enemies of a UnitFilm fight start; 0 = 13, or 24 with the retreat scene.").Value;
            UnitFilm.Kinds = Split(Config.Bind("Test", "UnitFilmScenes", "walk,fight", "Test: which scenes of UnitFilm: walk, retreat (back over the way it walked; enemies then start 24 m away), fight.").Value);
            SpawnTest.BuyAt = Config.Bind("Test", "BuyAt", 10f, "Test: seconds between the spawn and the purchase of BuyUpgrade.").Value;
            SpawnTest.At = Config.Bind("Test", "SpawnAt", 30f, "Test: seconds into the battle.").Value;
            var sp = Config.Bind("Test", "SpawnPos", "0;0", "Test: x;y map position.").Value.Split(';');
            if (sp.Length == 2)
            {
                Num(sp[0], out SpawnTest.X);
                Num(sp[1], out SpawnTest.Y);
            }

            CodiMoves.On = Config.Bind("Models", "MeleeStrikes", true, "Units in close combat play their own strike animation whenever the game has them strike. false: as before 0.4 (big units mostly stood there).").Value;
            CodiMoves.MoveEffects = Config.Bind("Test", "StrikeEffects", true, "Test: the effects of a blow start at the end of the model's own weapon. false = at the donor's hidden arm, as up to 0.6.0.").Value;
            Shots.On = Config.Bind("General", "OwnEffects", true, "The factions' own look of shots, abilities, damage and engines (effects.json of a pack). false = everything looks like the faction it is built on, as up to 0.6.0.").Value;
            Extras.On = Shots.On && !Config.Bind("Test", "NoExtras", false, "Only the shots of effects.json, none of the glows, damage and engines.").Value;
            Extras.Most = Config.Bind("General", "MostEffects", 40, "At most so many glows, fires and engine lights of the factions at once, near ones first. Fewer = faster.").Value;
            CodiMoves.ManyBlows = Config.Bind("Test", "Blows", true, "Test: a long close combat action is shown as several blows at their own speed, timed to the donor's. false = one stretched clip, as up to 0.6.0.").Value;
            SpawnTest.Showcase = Config.Bind("Test", "Showcase", "", "Test: pack id. For the slot playing that pack: its commanders, one unit per pack model and every building twin are spawned near slot 1's start SpawnAt seconds after the battle's first unit models appear and photographed one by one (debug/photo_NN_<pack>_<model>_<state>.png). Positions: StructPositions / UnitPositions, else rings around slot 1's headquarters.").Value.Trim();
            SpawnTest.ShowcaseOnly = Config.Bind("Test", "ShowcaseOnly", "", "Test: 'units' or 'buildings' to showcase only those.").Value.Trim().ToLowerInvariant();
            SpawnTest.ShowcaseAll = Config.Bind("Test", "ShowcaseAll", false, "Test: showcase every unit twin that has a pack model, not one per model.").Value;
            SpawnTest.NoAI = Config.Bind("Test", "ShowcaseNoAI", true, "Test: the slot that plays the showcased pack gets no skirmish AI, so the spawned units stay where they are put (the AI walks them off) and nothing is built over the spawned buildings. Only with Showcase set. false = the slot keeps its AI.").Value;
            SpawnTest.ShowcaseSkip = Split(Config.Bind("Test", "ShowcaseSkip", "tls,dummy,_base$,_c0,_enemy", "Test: twins whose id contains one of these (or ends with it, when written with a trailing $) are not showcased.").Value);
            if (SpawnTest.ShowcaseOn)
            {
                // a showcase is a gallery run: one picture per model, taken while it stands still
                Overlay.Gallery = true;
                if (PhotoEvery <= 0f) PhotoEvery = 2f;
                if (PhotoMax < 120) PhotoMax = 120;
            }

            Determinism.Configure(Config.Bind("Test", "Checksums", "", "Test: is the simulation the same twice? record = write the game's per-tick checksums (debug/checksums.tsv) and save the battle as a replay (debug/mp_replay.json); replay = play mp/replay.json from the menu and write its checksums; watch = checksums only, no game setting touched (docs/multiplayer.md). Empty = off.").Value);
            Determinism.StopAt = Config.Bind("Test", "ChecksumTicks", 3840, "Test: Checksums=record saves the replay and closes the game at this tick (16 a second); 0 = play on.").Value;
            Determinism.Seed = Config.Bind("Test", "ChecksumSeed", 0, "Test: Checksums=record: the battle's random seed; 0 = the game's own.").Value;
            Determinism.AllSystems = Config.Bind("Test", "ChecksumAll", false, "Test: with Checksums=record or replay: sum all systems of the battle, not only the four the game ships with. Both runs need the same value.").Value;
            Determinism.Speed = Config.Bind("Test", "ReplaySpeed", 5f, "Test: Checksums=replay: game speed.").Value;
            Determinism.PrepareFirst = Split(Config.Bind("Test", "ChecksumPrepareFirst", "", "Test: with Checksums: packs whose data is made before that of the battle's own packs, in this order (comma-separated ids).").Value);

            Online.On = Config.Bind("Multiplayer", "Packs", true, "EXPERIMENTAL, never tested in an online match: packs in private multiplayer lobbies. Every player needs this plugin and the same version of each pack played, and should restart the game first. Never in public lobbies, matchmaking, co-op or Last Stand. false = no packs online.").Value;
            Gate.Block = Config.Bind("Multiplayer", "Check", "warn", "The players' plugins compare their versions through the lobby: a line with the plugin's version, the factions picked and their codes, sent in private lobbies only and only once somebody has picked a faction of a pack. warn = a popup says what differs, the match can be started; block = it cannot be started.").Value.Trim().ToLowerInvariant() == "block";
            Online.Record = Config.Bind("Multiplayer", "Record", false, "Records every online battle in the folder online beside the plugin (checksums, orders, replay, log), to find out why a match went out of sync (docs/multiplayer.md). Nothing is sent anywhere.").Value;
            Online.ReadTestFile();
            Gate.PretendPlayers = Config.Bind("Test", "PretendPlayers", "", "Test, with PretendOnline: made-up players in the lobby, name=step>step|name=..., 6 s a step: same, none, plugin, settings, missing:pack, pack:pack, left:pack, fail = our own check fails (plugin/Gate.cs).").Value.Trim();
            Gate.PretendStart = Config.Bind("Test", "PretendStart", "", "Test, with PretendPlayers: guest = the made-up host starts the match when the steps are through; rematch = after 40 s of battle back to the lobby, and 15 s later the start is asked for again; rematch-old = the same without forgetting the first lobby, as before 2026-12-30.").Value.Trim();
            FaultWatch.FailAt = Config.Bind("Test", "FailAt", 0, "Test, with PretendOnline: a part of the plugin fails on purpose at this tick of an online battle; -1 = while it is set up.").Value;
            Online.Pretend = Config.Bind("Test", "PretendOnline", "", "Test: a skirmish lobby counts as a multiplayer lobby, without going online: private = a private one, switch = public, after 6 s private, after 30 s public again.").Value.Trim();
            PlayerOrders.Human = Config.Bind("Test", "HumanPlayer", false, "Test: in a battle AutoPlay starts from the lobby, the local player's slot gets a human operator, as with the start button; without it a computer plays that slot too (docs/multiplayer.md).").Value;
            PlayerOrders.Script = Config.Bind("Test", "PlayerOrders", "", "Test: 'tick verb arguments|...': orders given for slot 1 through the methods the game's own buttons call (build, produce, research, upgrade, move, attackmove, capture, ability, list, heroes; see plugin/PlayerOrders.cs, also for the verbs that stage a test). Wants HumanPlayer.").Value.Trim();
            Muzzle.On = !Config.Bind("Test", "StockMuzzles", false, "Test: shots of a pack's models start at the donor's guns, as before 2026-12-31.").Value;
            Muzzle.Check = Config.Bind("Test", "MuzzleCheck", false, "Test: log how far from the end of the model's own barrel every flash, shell and beam starts (mapping.json \"muzzle\").").Value;
            Teleporter.Off = Config.Bind("Test", "StockRelay", false, "Test: squads come out of a pack's Teleportarium by Thunderhawk, as up to 0.6.0.").Value;
            Cover.Off = Config.Bind("Test", "StockCover", false, "Test: a pack's larger squads keep the donor's places behind walls and in garrisons, too few for them, as before 2026-12-30 (docs/garrisons.md).").Value;
            Cover.Watch = Config.Bind("Test", "CoverWatch", false, "Test: log every squad behind a wall or in a garrison: its models, the places, how many got one, and walls still held by a squad that is gone.").Value;
            Escort.Off = Config.Bind("Test", "StockEscort", false, "Test: a squad closes up without a look at its big commander, so a model can stand inside him, as in the first version of 2026-12-30.").Value;
            Wargear.Off = Config.Bind("Test", "StockWargear", false, "Test: weapon upgrades of a pack's squads keep looking for the game's own models, as before 2026-12-29 (they are greyed out then).").Value;
            Wargear.Bodies = Config.Bind("Test", "SwapBodies", false, "Test: a vehicle or unit that an upgrade replaces falls over dead beside the new one, as before 2026-12-30.").Value;
            Abilities.Log = Config.Bind("Test", "AbilityLog", false, "Test: which unit of which slot used which ability: the first use as it happens, a table every minute.").Value;
            Stratagems.OwnIds = Config.Bind("Test", "StratagemIds", true, "Test: a pack slot's stratagems are found under the pack's ids. false = as before 2026-12-30: they can be chosen and placed and nothing happens.").Value;
            Stratagems.AddForces = Config.Bind("Test", "StratagemForces", true, "Test: the push of the Mechanicus' electricity stratagem, which the game does not load, is registered. false = using that stratagem breaks every tick from then on; the memory may run full.").Value;
            StratagemTest.Log = Config.Bind("Test", "StratagemLog", false, "Test: every stratagem a slot orders and uses, what it paid, and the health of everybody near the target before and 35 s after.").Value;
            OrderLog.On = Config.Bind("Test", "OrderLog", false, "Test: every command the battle executes and what became of it, in debug/orders.tsv.").Value;
            Transports.LogSlot = Config.Bind("Test", "ReserveLog", 0, "Test: a slot whose reserve, passengers in transports and computer player's list of squads to send are logged whenever they change.").Value;
            Transports.Old = Config.Bind("Test", "OldPassengers", false, "Test: a squad in a transport stands in the reserve bar of a faction that has one and has no card in the unit bar, as in the first version of 2026-12-30.").Value;
            Pace.On = Config.Bind("Test", "Pace", false, "Test: a scripted run (PlayerOrders, UnitFilm) goes at normal speed only while it films or reads tooltips, and closes the game when the script is through. tools/boxmatch.sh sets it.").Value && (PlayerOrders.On || UnitFilm.On);
            Pace.Grace = Config.Bind("Test", "PaceGrace", 20f, "Test, with Pace: seconds of game time after the last order.").Value;

            Hints.On = Config.Bind("Test", "OwnHints", true, "Test: the game's hints (\"Build a ...\") ask for the pack's own buildings and research. false = for the donor's, as up to 0.6.0: they came although the building stood.").Value;
            Saves.On = Config.Bind("Test", "SavedPacks", true, "Test: false = as before 2026-12-30: every slot of a loaded or restarted battle counts as a stock one.").Value;
            SaveTest.Load = Config.Bind("Test", "LoadSave", false, "Test: loads the save.bytes that lies in a pack's folder from the main menu (AutoPlay without a scenario), with a picture of the list of saved games.").Value;
            LobbyProbe.On = Config.Bind("Test", "LobbyProbe", false, "Test, ONLINE: opens one private lobby on the account Steam is logged in with, tries two user properties, leaves and closes the game (debug/lobby_probe.tsv, docs/multiplayer.md). Nothing else of the plugin runs. Only for tools/lobby_probe.sh.").Value;
            LobbyProbe.OwnRequest = Config.Bind("Test", "LobbyProbeOwnRequest", false, "Test: with LobbyProbe: the probe may make the lobby with a request of its own that is private from the start (the game's own request is public and cannot be hooked). false = it stops before it makes a lobby.").Value;

            Note($"DoW4 Factions {Version}, enabled {enabled}");
            Note($"running from {Path.GetRelativePath(Paths.PluginPath, running)}");
            if (!enabled) return;
            if (LobbyProbe.On)
            {
                LobbyProbe.Install(new Harmony(Id));
                return;   // no packs, no other hook: nothing of ours but the probe is near the server
            }

            Names.Init();
            Cards.Init();
            Packs.Load(running);
            foreach (var p in Packs.All)
            {
                if (p.Schemes.Count == 0) continue;
                var names = string.Join(", ", p.Schemes.ConvertAll(x => x.Name));
                var entry = Config.Bind("Colours", p.Id, p.Schemes[0].Name, $"{p.Name}: the army's colours. One of: {names}. A second name after a comma is for other players of this faction (else {p.Schemes[0].Name}).");
                Paint.Configure(p, entry.Value);
                Painter.Keep[p.Id] = name =>
                {
                    int comma = entry.Value.IndexOf(',');
                    entry.Value = name + (comma < 0 ? "" : entry.Value.Substring(comma));
                };
            }
            Note($"packs: {Packs.All.Count}");
            foreach (var (slot, pack) in Pairs(slots))
            {
                var p = Packs.ById(pack);
                if (p != null) p.TestSlots.Add(slot);
                else Note($"test slot {slot}: no pack {pack}");
            }

            foreach (var (slot, pack) in Pairs(lobbySlots)) Lobby.ForceInLobby[slot] = pack;
            var h = new Harmony(Id);
            // before the way out below: without a pack installed this records a battle the plugin does not touch at all
            Determinism.Install(h);
            PlayerOrders.Install(h);
            Cover.Install(h);
            Escort.Install(h);
            OrderLog.Install(h);
            Abilities.Install(h);
            if (Packs.All.Count == 0 && string.IsNullOrEmpty(DataDump.Faction))
            {
                Note("no packs: nothing hooked");
                return;
            }

            // Per-frame tick: the application update.
            var upd = Type.GetType("KingArt.GameCore.Internal.ApplicationUpdater.ApplicationUpdateBehaviour, KingArt.GameCore.Internal", false);
            if (upd != null) Hook(h, upd, "Update", typeof(Hooks), postfix: nameof(Hooks.Update));
            else Note("no ApplicationUpdateBehaviour: no tick");
            if (upd != null && PlayerOrders.Script.Contains(" turns ")) Hook(h, upd, "LateUpdate", typeof(TurnWatch), postfix: nameof(TurnWatch.Late));
            Hook(h, typeof(KingArt.Dow.Pool.ModelInstance), "OnRetrieveInstance", typeof(Overlay), postfix: nameof(Overlay.ModelReady));
            HookRefreshId(h);
            Hook(h, typeof(KingArt.Localization.Internal.Text.LocalizationTextManager), "LocalizeString", typeof(Names), prefix: nameof(Names.LocalizePre), postfix: nameof(Names.Localize));
            Combat.Install(h);
            Muzzle.Install(h);
            Shots.Install(h);
            Blasts.Install(h);
            Extras.Install(h);
            Marks.Install(h);
            Wargear.Install(h);
            Transports.Install(h);
            Teleporter.Install(h);
            Altars.Install(h);
            AltarAi.Install(h);
            Giants.Install(h);
            Saves.Install(h);
            Stages.Install(h);
            Doors.Install(h);
            Work.Install(h);
            UnitFilm.Install(h);
            DeathTest.Install(h);
            TwoHeroes.Install(h);
            SelectShots.Install(h);
            LangTest.Install(h);
            PanelRow.Install(h);
            Arena.Install(h);
            Units.Install(h);
            Hive.Install(h);
            Ai.Install(h);
            Primarch.Install(h);
            Resource.Install(h);
            Hints.Install(h);
            Voices.Install(h);
            DonorEffects.Install(h);
            DonorWatch.Install(h);
            Smoke.Install(h);
            FactionList.Install(h);
            Gate.Install(h);
            Hook(h, typeof(KingArt.Ui.Public.MVVM.ImageBinding), "OnPropertyChanged", typeof(Cards), prefix: nameof(Cards.OnPropertyChanged));
            Hook(h, typeof(KingArt.Ui.Public.MVVM.ImageBinding), "TryLoadSynchronously", typeof(Cards), prefix: nameof(Cards.TryLoad));
            Hook(h, typeof(KingArt.Ui.Public.MVVM.ImageBinding), "AsyncLoadImage", typeof(Cards), prefix: nameof(Cards.AsyncLoad));
            Hook(h, typeof(KingArt.Ui.Public.MVVM.DropdownImageBinding), "AsyncLoadCaptionImage", typeof(Cards), prefix: nameof(Cards.DropCaption));
            Hook(h, typeof(KingArt.Ui.Public.MVVM.DropdownImageBinding), "AsyncLoadImage", typeof(Cards), prefix: nameof(Cards.DropItem));
            if (PainterTest.PackId.Length > 0 && PainterTest.StandIn)
            {
                var sm = typeof(Assets.Code.ArmyPainter.ArmyPainterSceneManager);
                Hook(h, sm, "LoadSceneRoots", typeof(PainterTest), prefix: nameof(PainterTest.Roots));
                Hook(h, sm, "PreloadArmyPainterScene", typeof(PainterTest), prefix: nameof(PainterTest.Scene));
                Hook(h, sm, "LoadArmyPainterScene", typeof(PainterTest), prefix: nameof(PainterTest.Scene));
            }

            if (Painter.On)
            {
                // the profile guards first: without them the painter must not offer a pack
                var prof = typeof(Assets.Code.UserProfile.UserProfileManager);
                bool safe = Hook(h, prof, "SetArmyPainterScheme", typeof(Painter), prefix: nameof(Painter.Profile))
                            & Hook(h, prof, "RemoveArmyPainterScheme", typeof(Painter), prefix: nameof(Painter.Profile))
                            & Hook(h, prof, "UploadArmyPainterScheme", typeof(Painter), prefix: nameof(Painter.Upload));
                var svc = typeof(Assets.Code.ArmyPainter.ArmyPainterSchemeService);
                var vm = typeof(Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainterViewModel);
                safe = safe && Hook(h, svc, "SetActiveScheme", typeof(Painter), prefix: nameof(Painter.SetActive))
                            && Hook(h, svc, "IsActiveScheme", typeof(Painter), prefix: nameof(Painter.IsActive))
                            && Hook(h, svc, "ClearActiveScheme", typeof(Painter), prefix: nameof(Painter.ClearActive))
                            && Hook(h, svc, "RefreshActiveScheme", typeof(Painter), prefix: nameof(Painter.RefreshActive))
                            && Hook(h, svc, "RefreshSavedSchemes", typeof(Painter), postfix: nameof(Painter.Saved))
                            && Hook(h, typeof(Assets.Code.UI.com.kingart.dow.ui.ViewModels.ArmyPainter.ArmyPainterSchemeSharingModuleViewModel), "GenerateCodeAsync", typeof(Painter), prefix: nameof(Painter.Share))
                            && Hook(h, vm, "RefreshButtonVisibility", typeof(Painter), prefix: nameof(Painter.Buttons), postfix: nameof(Painter.ButtonsDone))
                            && Hook(h, vm, "OnSimpleColorChanged", typeof(Painter), postfix: nameof(Painter.Edited))
                            && Hook(h, vm, "RefreshModelsForFaction", typeof(Painter), prefix: nameof(Painter.RefreshModels))
                            && Hook(h, vm, "TryAddArchetype", typeof(Painter), prefix: nameof(Painter.TryAddArchetype));
                if (safe) Hook(h, vm, "Prepare", typeof(Painter), prefix: nameof(Painter.Prepare));
                else Note("painter: not every hook is in place, so the packs are not offered there");
            }

            Hook(h, typeof(Assets.Code.Gameplay.Vehicles.VehicleVisualPuppet), "StartDestruction", typeof(Overlay), postfix: nameof(Overlay.DestructionStarted));
            Hook(h, typeof(KingArt.Destruction.SimpleDestructible), "SpawnRuntimeCompleteModel", typeof(Overlay), prefix: nameof(Overlay.RemainsDrawn));
            Hook(h, typeof(KingArt.Dow.Pool.ArmyPainterDestructible), "SetVisibility", typeof(Overlay), prefix: nameof(Overlay.RemainsShown));
            Hook(h, typeof(KingArt.Destruction.Public.GameObjectActions.ChangeDestructibleCompleteModel), "Execute", typeof(Overlay), prefix: nameof(Overlay.RemainsChanged));
            Hook(h, typeof(Assets.Code.Destruction.DestructiblesSystemNonSimHandler), "EnqueueDestruction", typeof(Overlay), prefix: nameof(Overlay.PartsThrown));
            Hook(h, typeof(Assets.Code.Destruction.SpawnSimpleDestructibleTimelineReceiver), "SpawnDestructible", typeof(Overlay), prefix: nameof(Overlay.PartFlies));
            if (SyncMoves.On)
            {
                Hook(h, typeof(Assets.Code.Gameplay.CombatDirector.SyncPuppet), "UpdateFrame", typeof(SyncMoves), prefix: nameof(SyncMoves.SyncBegin), postfix: nameof(SyncMoves.Frame));
                Hook(h, typeof(Assets.Code.Gameplay.CombatDirector.SyncPuppet), "TrySpawnCorpse", typeof(SyncMoves), prefix: nameof(SyncMoves.CorpseBegin), postfix: nameof(SyncMoves.CorpseEnd));
                Hook(h, typeof(Assets.Code.Gameplay.Puppet.ReactionVisualPuppet), "SpawnCorpse", typeof(SyncMoves), prefix: nameof(SyncMoves.ReactionBegin), postfix: nameof(SyncMoves.ReactionEnd));
                Hook(h, typeof(Assets.Code.Gameplay.Puppet.ReactionVisualPuppet), "SetupAnimatedCorpseSpectacle", typeof(SyncMoves), prefix: nameof(SyncMoves.SpectacleBegin), postfix: nameof(SyncMoves.ReactionEnd));
                Hook(h, typeof(Assets.Code.Destruction.CorpsesManager), "TrySpawn", typeof(SyncMoves), prefix: nameof(SyncMoves.CorpseSpawn));
                Hook(h, typeof(KingArt.Destruction.VisualPuppetCorpseHelper), "SpawnFragments", typeof(SyncMoves), prefix: nameof(SyncMoves.Fragments));
                Hook(h, typeof(KingArt.Destruction.Public.DestructiblePartsVisibilityHandler), "SpawnCorpseFragment", typeof(SyncMoves), prefix: nameof(SyncMoves.CorpseLimb));
                Hook(h, typeof(KingArt.Destruction.VisualPuppetCorpseHelper), "SpawnDebris", typeof(SyncMoves), prefix: nameof(SyncMoves.DebrisBegin), postfix: nameof(SyncMoves.Debris));
            }
            if (CodiMoves.On) Hook(h, typeof(Assets.Code.Gameplay.CombatDirector.SyncPuppet), "UpdateFrame", typeof(CodiMoves), postfix: nameof(CodiMoves.Frame));
            Hook(h, typeof(KingArt.UI.DataBindingItems.InGameHud.InfoCard.InfoCardViewModel), "RefreshPortraitData", typeof(Cards), postfix: nameof(Cards.Portrait));
            Hook(h, typeof(KingArt.UI.ViewModels.MatchResultViewModel), "SetPortrait", typeof(Cards), postfix: nameof(Cards.ResultPortrait));
            Hook(h, typeof(KingArt.UI.ViewModels.MatchResultViewModel), "Prepare", typeof(Cards), postfix: nameof(Cards.ResultBadge));
            Hook(h, typeof(KingArt.GameLib.Game), "SetupBattle", typeof(Lobby), prefix: nameof(Lobby.SetupBattle), postfix: nameof(Lobby.SetupDone));
            Hook(h, typeof(Assets.Code.UI.com.kingart.dow.ui.Party.PlayerSlotViewModel), "RefreshFactionHeroes", typeof(Lobby), postfix: nameof(Lobby.RefreshFactionHeroes));
            Hook(h, typeof(Assets.Code.UI.com.kingart.dow.ui.Party.PlayerSlotViewModel), "OnFactionHeroChanged", typeof(Lobby), prefix: nameof(Lobby.OnFactionHeroChanged));
        }

        static Plugin _self;

        /// <summary>What could not be hooked, from the log lines that say so: on one PC only it is a reason for a match to go out of sync.</summary>
        internal static readonly List<string> NotHooked = new List<string>();

        /// <summary>The [Test] settings, and [General] StockTransports, that are not at their default: some of them change the battle.</summary>
        internal static string TestSettings()
        {
            var set = new List<string>();
            foreach (var kv in _self.Config)
                if ((kv.Key.Section == "Test" || kv.Key.Key == "StockTransports") && !Equals(kv.Value.BoxedValue, kv.Value.DefaultValue)) set.Add(kv.Key.Key + "=" + kv.Value.GetSerializedValue());
            set.Sort(StringComparer.Ordinal);
            return string.Join(";", set);
        }

        static string[] Split(string s) => s.Split(',', StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries);

        static IEnumerable<(int slot, string pack)> Pairs(string s)
        {
            foreach (var part in Split(s))
            {
                var a = part.Split(':');
                if (a.Length == 2 && int.TryParse(a[0], out var n)) yield return (n, a[1].Trim());
            }
        }

        internal static bool Hook(Harmony h, Type t, string method, Type cls, string prefix = null, string postfix = null)
        {
            try
            {
                var m = AccessTools.Method(t, method);
                h.Patch(m, prefix: prefix == null ? null : new HarmonyMethod(cls, prefix),
                    postfix: postfix == null ? null : new HarmonyMethod(cls, postfix));
                Note("hooked " + t.Name + "." + method);
                return true;
            }
            catch (Exception e)
            {
                Note("could not hook " + t.Name + "." + method + ": " + e.Message);
                return false;
            }
        }

        static void HookRefreshId(Harmony h)
        {
            try
            {
                var m = AccessTools.Method(typeof(KingArt.Dow.Pool.ModelInstance), "RefreshID",
                    new[] { typeof(int), typeof(KingArt.BattleLib.Factions.FactionSchemeID), typeof(string) });
                h.Patch(m, postfix: new HarmonyMethod(typeof(Overlay), nameof(Overlay.ModelReady)));
                Note("hooked ModelInstance.RefreshID");
            }
            catch (Exception e)
            {
                Note("could not hook ModelInstance.RefreshID: " + e.Message);
            }
        }

        internal static void Note(string line)
        {
            int at = line.IndexOf("could not hook ", StringComparison.Ordinal);
            if (at >= 0) NotHooked.Add(line.Substring(at + 15).Split(':')[0]);
            try
            {
                _log?.WriteLine(DateTime.Now.ToString("HH:mm:ss.fff ") + line);
            }
            catch
            {
            }
        }
    }

    internal static class Hooks
    {
        static int _errors, _ticks, _lastTicks;
        static double _ms;
        static float _nextStatus;
        static int _statusN;

        /// <summary>Per-frame tick (application update).</summary>
        public static void Update()
        {
            PainterTest.Tick();
            Lobby.WatchEnd();
            Escort.Tell();
            Online.Tick();
            NeedsPlugin.Tick();
            LangTest.Tick();
            FactionList.Tick();
            ListTest.Tick();
            Lobby.Tick();
            SaveTest.Tick();
            Preview.Tick(UnityEngine.Time.deltaTime);
            if (Lobby.CurrentGame == null) return;
            Arena.Tick();
            PlayerOrders.Tick();
            Pace.Tick();
            Cover.Tick();
            Transports.Tick();
            Smoke.Tick();
            BuildPerf.Tick();
            Muzzle.Tick();
            Shots.Tick();
            Giants.Tick();
            EffectTest.Tick();
            Extras.Tick();
            Extras.Sweep();
            JumpWatch.Tick();
            RealModel.Tick();
            Marks.Tick();
            if (!Packs.AnySlots)
            {
                // no pack in this battle: only the test spawner and the film of the screen may still want to run
                UnitFilm.ScreenTick();
                if (SpawnTest.Units.Length + SpawnTest.Structures.Length > 0 || SpawnTest.ShowcaseOn) SpawnTest.Tick(UnityEngine.Time.deltaTime);
                Doors.Tick();                                        // and a script of orders may film the game's own units
                StageFilm.Tick(UnityEngine.Time.deltaTime);
                if (LangTest.EveryPack) Cards.PanelTick();
                return;
            }

            try
            {
                var t0 = System.Diagnostics.Stopwatch.GetTimestamp();
                Stages.Tick(Overlay.Now);
                Doors.Tick();
                Work.Tick();
                Overlay.Tick(UnityEngine.Time.deltaTime);
                // The films' cameras draw at once, so they come after the overlay, as the player's picture does: before it, an object that the game has
                // handed out in this frame (a collapsing building) still has the donor's look.
                StageFilm.Tick(UnityEngine.Time.deltaTime);
                UnitFilm.ScreenTick();
                DonorWatch.Tick();
                SpawnTest.Tick(UnityEngine.Time.deltaTime);
                TwoHeroes.Tick(UnityEngine.Time.deltaTime);
                DeathTest.Drain();
                DeathTest.Tick(UnityEngine.Time.deltaTime);
                Follow.Tick(UnityEngine.Time.deltaTime);
                SelectShots.Tick(UnityEngine.Time.deltaTime);
                Abilities.Tick(UnityEngine.Time.deltaTime);
                Altars.Tick();
                Voices.Tick();
                Hud.Tick(UnityEngine.Time.deltaTime);
                PanelRow.Tick();
                Units.DrainFired();
                Ai.Drain();
                Primarch.Drain();
                AltarAi.Drain();
                _ms += (System.Diagnostics.Stopwatch.GetTimestamp() - t0) * 1000.0 / System.Diagnostics.Stopwatch.Frequency;
                _ticks++;
                if (UnityEngine.Time.realtimeSinceStartup > _nextStatus)
                {
                    _nextStatus = UnityEngine.Time.realtimeSinceStartup + 20f;
                    Plugin.Note($"status: ticks {_ticks}, overlays {Overlay.Count} ({Overlay.ParkedCount} out of view), dying {Overlay.GhostCount}, vehicles laid {Overlay.WrecksLaid} (remains not drawn {Overlay.RemainsHidden}, parts {Overlay.PartsHidden}), {(_ticks > _lastTicks ? _ms / (_ticks - _lastTicks) : 0):0.00} ms/frame ({Overlay.ProfReport(_ticks - _lastTicks)}), " +
                                $"factions listed {FactionList.Listed} asked {FactionList.Asked}, hive {Hive.Units_}u/{Hive.Structures}s spawns {Hive.SpawnsTranslated} args {Hive.ArgsTranslated}, " +
                                $"ai {Units.AiMapped}/{Units.BbMapped} books {Units.Booked} phases {Ai.PhasesSwapped} plots {Ai.PlotsMapped} whitelist {Whitelists.Added} tags {Units.TagMapped}, model hooks {Overlay.Hooked}, scan finds {Overlay.ScanFound} (donors hidden {Overlay.ScanBlank}, looks {Overlay.Looks}, of the dead {Overlay.GoneHidden}), " +
                                $"local slot {Lobby.LocalSlot} pack {(Packs.Local?.Id ?? "-")}, names {Names.Replaced}, cards {Cards.Replaced}/{Cards.SyncLoads}/{Cards.AsyncLoads}/{Cards.DropLoads}, {Voices.Status()}, {Hud.Status()}, {DonorEffects.Status()}, {Resource.Status()}, {SyncMoves.Status()}, {Shots.Status()}, {Blasts.Status()}, {Extras.Status()}");
                    Plugin.Note(Overlay.SmoothReport(_ticks - _lastTicks));
                    if (Levels.On) Plugin.Note(Levels.Report());
                    _ms = 0;
                    _lastTicks = _ticks;
                    // census: which pack models have been drawn so far, and the voice counters (every minute)
                    if (Plugin.CensusOn) Plugin.Note(SyncMoves.Pace());
                    if (Plugin.CensusOn && ++_statusN % 3 == 0)
                    {
                        foreach (var p in Packs.All)
                            if (p.Slots.Count > 0) Plugin.Note(Overlay.DrawnReport(p));
                        Voices.Report();
                        if (Hive.Ready) Plugin.Note(Hive.LookupReport());
                        Resource.Report();
                    }
                }
            }
            catch (Exception e)
            {
                if (_errors++ < 20) Plugin.Note("tick failed: " + e);
            }
        }
    }
}
