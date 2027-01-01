# Multiplayer: what it needs, how it is tested, how it would be gated

Written 2026-12-29 from the game's code (Game Patch 2). Packs are on in private multiplayer lobbies since then, at the owner's word and
as an experiment (`plugin/Online.cs`): **players report since then (2027-01-01) that online matches work**; we have played and measured none ourselves. Marks: **[code]** read in the dump or in this repository, **[inferred]**
concluded from it, **[unknown]** nobody has looked or it cannot be seen from here.

## Player setup

> [!WARNING]
> **Experimental.** Players report that private matches with faction packs work. Our own tests were all offline, so a match can still go out of
> sync and end. Play only with
> people who agreed to it, at your own risk.

From 0.4.6 on (older versions play no packs online), packs can be picked in **private** multiplayer lobbies. They are never offered in public lobbies, matchmaking, co-op or Last Stand.

1. **Every player restarts the game first.** A pack stays loaded once it has been played, against the computer too, and that alone puts an
   online match out of sync, even one between stock factions. The plugin warns you when it sees this.
2. **Every player needs this plugin and the same version of each pack that is played.** Extra packs that nobody plays do no harm.
3. **The host sets the lobby to Private.** New lobbies are public; the packs appear in the faction list after the switch.
4. **Watch for the warning.** The players' plugins compare their versions through the lobby, and a message says who has something else, for
   example "Alex has another version of Death Guard". Do not start then. Whether the game's server passes this on is not tested yet, so also
   compare the code behind each faction's name, like `Eldar [4F2A]`: it must be the same on every player's screen.
5. **Do not start when a player's faction shows no proper name.** One of you does not have that pack.

For the comparison the plugin sends one line to the lobby, only in private lobbies and only once somebody has picked a pack: the plugin's version, the
packs picked or played earlier, and check codes. No names, no folders, nothing about the PC. `Check = block` under `[Multiplayer]` makes a match with
differences impossible to start instead of only warning. If a part of the plugin fails during an online match, the match ends with a message that names it.
(The comparison and the check codes since 0.6.0.)

To keep packs out of online lobbies altogether: `Packs = false` under `[Multiplayer]` in `BepInEx/config/narfman0.dow4.factions.cfg`.

## Where it stands (2026-12-30)

| Question | State |
|---|---|
| Does a battle with packs compute the same twice? | Yes in a fresh start of the game, on one PC, computer players only (steps A and B below) |
| Does the order in which packs are loaded matter? | No, for the three packs tested (step O) |
| Does an earlier battle in the same session matter? | No, when it had the same packs (step R) |
| Does an extra pack matter that is installed, but that nobody plays? | No: the plugin does not load it, and the checksums are the same (step I) |
| Does an extra pack matter once its data is loaded? | Yes: the checksums differ from the first tick, resources included (step C), nearly all of it through its construction options (step K). In normal play that takes an earlier battle with that pack in the same session |
| Is it enough that everyone always loads the same packs? | Yes, on one PC, for the four packs tested, always loaded in one fixed order (step F, run twice) |
| Do a human player's orders on a pack slot give the same battle again? | Yes, on one PC, for scripted orders: build, produce, research, move, attack-move, capture, an ability (step H) |
| Does the server take our faction numbers and our lobby property? | Not tried. The lobby probe is built, not run |
| Lobby gate | Built and tested offline with made-up players (2026-12-30), see "The gate as built". Whether the server passes its line on is not known |
| The plugin's way for online battles | The same as single player, offline (step L) |
| Do two different PCs compute the same? | Yes for two Linux PCs, computer players only, offline, 12 minutes, all systems (2026-12-30). Windows not tried |
| A real online match, a person with a mouse | Players report that it works (2027-01-01). No checksums or logs of such a match seen here |

The test code named here (`plugin/Determinism.cs`, `plugin/PlayerOrders.cs`, `plugin/LobbyProbe.cs`, `tools/determinism.sh`,
`tools/checksum_compare.py`, `tools/replay_commands.py`, `tools/lobby_probe.sh`) is on `main`, all of it off by default.

**Closed on 2027-01-01** on the players' reports (task #13). If somebody reports a desync: [online-evening.md](online-evening.md) is the way to record a match on two PCs. After a change to the hooks or to the
pack data, `STEPS="B F H" tools/determinism.sh <new out dir, absolute>` checks the rule again (six launches, about 30 minutes and
the sandbox to itself).

## How the game plays together

- Lockstep through a dedicated relay server, not peer to peer. `GameStartParameters` gives every client `ServerId`,
  `ServerPort`, `TransferToken` and `GameSeed`; `GameSessionHost` is the server's side. [code]
- Clients send commands, the server orders them into ticks (`TickCommand`), every client computes the battle itself.
  `Battle.ExecuteTick` computes the tick, then `Battle.ComputeChecksum`. [code]
- `SessionStateVerification` on the server records each client's checksum per tick (`Record`), looks for a consensus
  and handles a mismatch (`HandleMissmatch`). Clients hear of it through `Game.OnAsyncErrorReceived`. [code] Which
  client is taken for the wrong one when two disagree: [unknown].
- A checksum is 16 bits on the wire (`ClientStateVerification`, `TickState`). The game can sum about 50
  systems (`Battle.ChecksumSystems`), each behind a switch in `AsyncHuntingConfiguration`. As shipped only four are on:
  spatial, entity, outcome and resource, plus the tick number and the random generator. [seen in a recorded battle] So
  something else can differ online without an error until it changes one of these. The test sums all systems.
- The skirmish AI is part of the simulation: `AISystem` makes a planner for every AI slot, and the AI classes hand
  their decisions to `ActionLauncher.Add` inside the tick. Nothing in the AI classes sends a command. So every client
  computes every AI, and our AI hooks must give the same result everywhere. [code]

## The test on one machine

`tools/determinism.sh` records an all-AI battle with its checksums, plays the recorded command stream in a fresh launch
and compares every tick (`tools/checksum_compare.py`). The recorder is `plugin/Determinism.cs`, behind `[Test]
Checksums`, off by default.

| Step | What runs | "Same" means | "Diverged" means |
|---|---|---|---|
| A | stock factions, no pack installed, record and replay | the method works on this machine | the game or the method is not repeatable here: B and C prove nothing |
| B | three packs (Ork, AdeptusMechanicus, SpaceMarine donors), record and replay | with the same files and settings, our hooks and data give the same battle in a second process | something of ours depends on the process; the first differing system says where to look |
| C | B's recording, pack data made in another order, a fourth pack installed and prepared first | packs played earlier in a session do not matter | twins need a fixed order, or a restart before a multiplayer battle |
| O | B's recording, the same packs prepared in another order | the order alone does not matter | the order must be fixed |
| R | B's recording twice in one launch | the first battle leaves nothing behind for the second | a restart before a multiplayer battle |
| F | all installed packs always prepared, in one fixed order; recorded, then replayed as the second battle of a launch | the answer to C: same packs for everyone, always loaded | it is not enough, look further |
| I | B's recording, a fourth pack installed but not loaded | only the packs in the battle have to match | everyone needs the same packs installed |
| K | as B, but no pack gets construction options (`HiveSkip=construction`); the fourth pack is loaded in the replay only | those options are all that made C differ | the systems that still differ have another cause |
| L | one seed, packs picked in the lobby, recorded twice: offline and with `PretendOnline=private` | the online way starts the same battle | it does something else than single player |
| H | as B, but slot 1 has a human player whose orders the plugin gives; the replay has no script, the orders come from the recorded command stream | a player's orders on a pack slot are carried out the same way again | an order of the first differing tick, or what it set off, depends on the process |

Read C, O, R, F and I only when B is the same.

### Results (2026-12-29, six computer players, all systems summed)

| Step | Result |
|---|---|
| A (no packs) | same, 3584 ticks (224 s of play) |
| B (Dark Eldar, Tau, Eldar) | same, 3841 ticks (240 s of play) |
| C (B's replay, Tyranids loaded as well, other order) | **different from tick 0**, 2216 ticks compared |
| O (B's replay, other order only) | same, 3841 ticks, although the game's tables are in another order |
| R (B's replay twice in one launch) | same both times, 3841 ticks each |
| F (all four packs always loaded, one order; replayed as the second battle of its launch) | same in both runs, 3841 ticks each |
| I (B's replay, Tyranids installed, not loaded) | same, 3842 ticks |
| K (no construction options; Tyranids loaded in the replay only) | **`ResearchSystem` differs** from tick 0, all other systems the same, 3841 ticks compared |
| H (human player with scripted orders on slot 1, Dark Eldar; five computer players) | same, 3841 ticks; same commands, same outcome of every order at the same tick |

C changed two things, the extra pack and the order. O changed only the order and stayed the same, so it is most likely the extra
pack that matters. Step K confirms it.

**Why a loaded pack changes the sums.** The faction number is not it: Dark Eldar, Eldar and Tau had 29, 30 and 28 in C as in B, and
the number is gone before the battle, because `Lobby.SetupBattle` replaces it with the donor faction. [seen in the logs, code] What
happens instead: at the start `ConstructionSystem` sets up every construction option of a slot's faction for that slot. The twins
carry their donor's faction, so a loaded pack adds its options (11 for Tyranids) to every slot of that donor, played or not. Each
option takes entries in the table behind `StatsSystem`; a `StatsHandle` is the number of such an entry, and systems write their
handles into the checksum. So later entries get other numbers. [code] It fits what was measured: without those options 13 of
the 14 systems that differed at tick 0 in C are the same, the four that the game compares online among them (step K).
`ResearchSystem` is left. It keeps a list of options per slot too, so twins of research are the likely reason. [inferred, not tested]

In C 33 of the 52 sums stayed equal on every tick, among them the random generator, positions, navigation, orders,
entities, behaviour and the AI. 19 systems differ, 14 of them from tick 0 on (resources, production, research, structures,
abilities, stats and others). So the battle seems to have gone the same way, and the difference may be only in how the game
numbers its data. [inferred] It would end an online match all the same: `ResourceSystem` is one of the four systems the game
compares as shipped.

F ran twice, each time with a B of its own that was the same as well: `out/runs/mp-06` (plugin `bbfb1fc0e0a90d45`, an
uncommitted state of the fix below) and `out/runs/mp-07` (plugin `53534125bc65ee84`, built from commit `9aa6735`). Both sides of
F had Dark Eldar, Eldar, Tau and Tyranids loaded, in that order, with Tyranids not playing. The replay came after a battle
recorded without the Tyranids, so an earlier battle did not matter either.

What F does not show: other packs than these four (the other packs were not installed), two different PCs, human orders (step H), the
multiplayer path. F is stricter than needed: step I shows that a pack nobody plays may differ as long as it is not loaded.

**H, a human player's orders** (`out/runs/mp-10`, plugin `cbddaa0b874f35d2`, commit `958265f`, which was rebased
afterwards: on `main` it stands on top of the two-heroes test mode, and that build has not been in the game). Two runs before it with builds
from before the commit were the same over 3841 ticks as well: `mp2-02` with nearly the same orders, `mp2-01` with only a building, a unit
and a research carried out. Three switches under `[Test]`, all off by default:

- `HumanPlayer`: the start button of the skirmish screen (`ScenarioSetupViewModel`) puts a list of operators into the battle setup, with a
  human for the local player. AutoPlay's start (`GameSetupService.RequestGameStart`) leaves it out, and the game then goes by the slots' AI
  types, so a computer plays slot 1 as well. [code] The switch adds the list the button would add, made by the game's own function.
  [seen: `# operators 1 human, 2 Skirmish VeryHard, ...` in both runs; slot 1 did nothing but what it was ordered to]
- `PlayerOrders`: the orders with their battle ticks. They go through the methods of `Game` that the buttons and mouse modes call, wait for
  money or a unit if they have to, and pick entities by the pack's ids.
- `OrderLog`: `debug/orders.tsv`, every command as `Battle.ProcessCommand` gets it and what the simulation shows afterwards. It hangs on
  the commands, not on the script, so the replay writes it too.

What was ordered and what became of it, in the recording and at the same ticks in the replay:

| Order (tick) | Carried out (tick) |
|---|---|
| `CaptureConquerable`: requisition point in front of the base, gretchin twin (21) | the point belongs to slot 1 (612) |
| `StartConstruction`: `con_dke_production1_s1` (41) | `bdg_dke_production1_s1` stands finished (344) |
| `StartProduction`: `unit_dke_choppaboy_choppa_default` in the headquarters (81), `unit_dke_stormboy_choppa_default` in the new building (900) | both units stand on the map (324, 1144) |
| `StartResearch`: `res_dke_choppa_toughness_1` (361) | researched (1804) |
| `Move`, two squads (380, 1250) | both arrived (580, 1340) |
| `AttackMove`, first squad to the west (950) | fought on the way (1536), arrived (1988) |
| `UseAbility`: `abi_dke_stormboy_rocketjump` (1451) | jumped 28 m, in cooldown (1520) |
| `AttackMove`, second squad to the middle (1600) | fought on the way (2324), did not arrive in the 1600 ticks it was watched |
| `StartUpgrade`: `upg_dke_boy_nob` (1701) | **refused** by the game in both runs ("Conditions failed", `Player.log`), and rightly: the squad had no veterancy level yet (below) |

The recorded stream itself holds these commands, read from `mp_replay.json` and not from a log (`tools/replay_commands.py`, `H.commands.txt`):
24 commands beside the ticks. Six of them the game's interface sends by itself, a notification when something is finished or taken
(`TriggerNotificationReceived`). In the replay `PlayerOrders` and `HumanPlayer` were not set; the human player came from the recording.

**Why the Sybarite was refused: a stock rule, no fault of the pack** (2026-12-29). The squad leader upgrade of the Ork infantry has one condition,
`HasVeterancyLevel` with `Level` 1, on all 12 Ork units that offer it (raw game data); the two "more models" upgrades want levels 3 and 6.
The condition holds no id, so there is nothing in it the pack could have failed to translate. A human player's slot, `upgrade` ordered at
tick 1700 as in H, once with the pack and once as stock Orks, plugin `006b4c609db1d2b9`:

| | Dark Eldar (`out/runs/syb-a2-dke`) | stock Orks (`out/runs/syb-b2-ork`) |
|---|---|---|
| Condition as the battle holds it | `Level=1 CheckExactLevel=False` | the same, with the same `UniqueId` |
| Order at tick 1700, squad at level 0 | refused, "Conditions failed for upg_dke_boy_nob" | refused, "Conditions failed for upg_ork_boy_nob" |
| Order at tick 3420, squad raised to level 1 by the test | installed, 8 -> 9 members, grenade in the panel | installed, 10 -> 11 members, grenade in the panel |

In a normal match the level comes from fighting: the computer player of the pack bought `upg_dke_boy_nob` for five squads within three minutes,
and seven "more models" upgrades (`out/runs/syb-c-ai`, `upgrade log` lines, no refusal in `Player.log`). [seen]
The Dark Eldar run was repeated with the code as merged (commit `99c5c55`, plugin `74e212271048eec8`, `out/runs/syb-a3-dke`): the same.
The option's status is `Visible` whether or not the condition holds, so that status says nothing about it. `PlayerOrders` now writes the conditions
into the line of every `upgrade` order and has the verb `conditions <unit>`. Not looked at: the leader and weapon upgrades of packs on other
donors, whose conditions can name a research.

What H does not show: real mouse input (the game's own input code and its checks for a legal building place come before these methods and
were passed over), two different PCs, the multiplayer path (`isMultiplayer` was false), orders for the other packs (only Dark Eldar had
the human player), commanders, stratagems, cancelling, queued orders, rally points and upgrades of a unit.

**The crash that stopped F the first time** came from our replay driver, not from the packs. The core dump of that run shows
the game's `UnloadScenesTask` unloading `AP_Highland_master`, the Army Painter's scene, which the menu loads by itself and which is
there 7 to 10 seconds after the menu. `SceneManager.UnloadSceneAsync` gives null for a scene that is still loading, and the game
reads from it. The driver started the replay after three seconds of menu, so the two met now and then: 2 of 8 replay launches died,
the second one a replay of B, without the extra pack (`out/runs/mp-05`; same last log line, no core dump). It now waits until that
scene is loaded (`Determinism.ScenesLoaded`). A player who starts a battle that fast could hit the same fault
of the game without any mod. [inferred]

What a replay holds (`LoadingManager.SaveLocalReplayAsServerReplay`, `ServerReplay`): scenario, seed, the command
stream, camera, and the `BattleSetup` as it is **after** our `SetupBattle` prefix. [code] So:

- a pack slot is stored with its donor faction and the pack's own hero id; which pack played is not stored, and the
  replay needs `[Test] Slots` again; [code]
- the replay goes through `ServiceGame.StartReplay` -> `SetupClient` -> `Game.SetupBattle` with `isMultiplayer` false
  for a single-player recording, so our prefix runs; [code]
- the AI type and difficulty of each slot are stored, so the AI **thinks again** in the replay. The test covers our AI
  hooks; it is not a playback of recorded AI decisions. [code]

What the test cannot show, whatever it says:

- **Two different machines.** Same processor, same graphics, same Wine. Floating point in the game's own code is the
  game's problem; ours is the managed plugin code, which is compiled on each machine. [inferred]
- **A person with a mouse.** In all steps but H every slot is AI and the command stream is nearly empty. H has a player's commands, but they
  are scripted and start behind the mouse and the buttons.
- **The multiplayer path.** The replay runs with `isMultiplayer` false.
- **Another local player.** Code that asks which slot is "mine" sees much the same answer in both runs.
- **Things the checksum leaves out** (see above), and anything that happens after the recorded minutes.

## What could make two clients differ

| Suspect | Evidence | Answer |
|---|---|---|
| Twins stay registered for the life of the process, so earlier battles and their order leave a trace | `Hive.Prepare` runs once per launch and pack, at the first battle with it [code] | an extra pack does matter (step C), an earlier battle with the same packs does not (step R): load the same packs everywhere; that was enough in steps F and I |
| Order in the game's tables (`DataByName`, `SortedData`) | twins are collected by walking dictionaries [code]; another order of the same entries changed no checksum (step O) | the recorder writes count and two hashes per table, one with and one without the order |
| Lobby faction numbers handed out at run time | `Packs.Assign` starts from the wish in `pack.json` and moves a pack that collides [code] | fixed numbers in multiplayer, see below |
| `[Test]` settings that change the battle | `AiPhases`, `AiBooks`, `SlotLookups`, `AiBuildConfirm`, `AiProducers`, `AiDesiredCounts`, `AiUpgrades`, `Whitelists`, `Resources`, `HiveSkip`, `HiveNoAbilities`, `StatsNoProjectiles`, `Arena`, everything that spawns or buys [code] | part of the gate hash, or forced to their defaults |
| A hook that throws is caught and the battle goes on | `Resource.Fault` and many `catch` blocks in `Ai`, `Units`, `Hive`, `Whitelists` [code] | abort, see below; the recorder lists every managed exception with its tick |
| `SpawnTest` and other test drivers act from the main thread | [code] | off in multiplayer |
| `Combat.Tick` follows the units that are drawn on this client | reads weapon states; no write to them seen [inferred] | step B with models on; different views are not covered |
| Local slot | `Packs.Local` is used by names, cards, HUD and voices only [code] | keep it out of `Ai`, `Resource`, `Units`, `Hive`, `Whitelists` |
| Clock | `Ai.Census` uses a stopwatch, for log lines only [code] | keep it so |

## What is switched on

`plugin/Online.cs`, setting `[Multiplayer] Packs` (on by default). The faction number and the commander's id travel in the two
properties the game sends anyway. Since 2026-12-30 the gate adds one line of its own, in private lobbies where somebody picked a pack.

- **Where.** Setup type and lobby type `Multiplayer`, and `LobbyClient.Settings.Visibility` (the server's value) `Private`. Looked at four
  times a second. When that changes, the lobby's rows are filled again; when the lobby stops being private, our own slot (and as host the
  computer players) goes back to the base faction. `GameSetupService.CurrentVisibility` is no use: without a connection it says `Private`. [code]
- **Numbers.** A pack is offered online only under the number its `pack.json` asks for, so a number means the same pack on every client. A pack
  that had to give its number to another mod is not offered. A number that is no pack here brings up a warning.
- **Codes.** Behind each pack's name: 4 characters of a hash over the plugin's DLL, the `[Test]` settings in use, and the pack's id, number and
  tables. Players can compare them by eye; the gate compares by machine.
- **Warnings.** A popup at the first multiplayer lobby of a session, and one whenever a pack was played earlier in the session.
- **Battle start.** Decided by the slots alone, not by the lobby's visibility or the setting (the primarch of a Chaos pack also by the
  battle's list of operators, which the game makes from the server's list of players): all clients see the same slots, and packs on for
  one client only is a certain desync. The packs are prepared in id order. Test slots, missions and the arena are left out.
- **Not done:** unloading a pack.

Tests without going online: `[Test] PretendOnline` makes a skirmish lobby count as an online one. `tools/online_lobby.sh` for the lobby,
step L of `tools/determinism.sh` for the battle. Results (2026-12-29):

- Lobby (`out/runs/online-2`): public, the list held the four stock factions only; private, also the three installed packs with their codes; public
  again, the three slots went back to Ork, Adeptus Mechanicus and Space Marines. The first popup was seen and is readable. The restart
  popup has not been seen on screen.
- Battle, step L (`out/runs/mp-09`): the same seed and the same packs picked in the lobby, once the usual way and once the online way: same,
  3841 ticks. So the online way loads the packs just as single player does.
- What this leaves out is everything the server does. **[unknown]** still: does it pass on a pack's number and commander, does the game start
  such a lobby, do two PCs agree.

## The gate as built

`plugin/Gate.cs` (sending, reading, blocking), `plugin/GateRules.cs` (the comparison, no game types), `plugin/FaultWatch.cs` (6 below).

- **The line**, user property `dow4factions`:
  `2;<plugin version>;<DLL code>;<code of the [Test] settings, of [General] StockTransports and of hooks that could not be set>;<data code>;<number>=<pack id>.<code>,...;<packs left from earlier battles>`.
  No name, folder or anything about the PC. It is sent only in a private lobby where somebody picked a pack, and taken back when the lobby
  becomes public. The pack code leaves out `voices.json`, `icons.json`, `schemes.json` and `effects.json`, and all art.
- **The data code** (`plugin/Fingerprint.cs`, after 0.7.0) is taken from the game's own unit data as it lies in memory: units, vehicles, models, weapons, projectiles,
  explosions, areas, buildings, build options, upgrades, research, stratagems, veterancy, abilities and buffs: the registered data the simulation runs on, and the
  objects of the game's files our copies are made from (a mod can change one and not the other; of these only what Unity saves counts, the rest is made while the game runs). Our
  units are copies of these, so a balance mod that only one player has, or has in another version, makes different units there. Our own copies are left out, so
  an earlier match does not change the code. It is read anew for every lobby. It says THAT the data differ, not where: `debug/data_lobby.tsv` holds a code per entry
  (compare the two players' files). `debug/data_battle.tsv` and `data_copies.tsv` are the same for the moment the battle begins and for the copies made then; a recording holds both.
- **`[Multiplayer] Check`** = `warn` (default: a popup says who and what, the match can be started) or `block`. `block` is for the test evening and
  comes from `online-test.txt` beside the DLL; it becomes the default when an evening has shown that the server passes the line on.
- **Blocked** means: the host's start button is off, `RequestGameStart` does nothing, a popup says why (the
  reason is also handed to the lobby screen; the skirmish screen of the tests does not show it, the multiplayer screen was not seen), and a player whose host starts
  all the same (he has no plugin) leaves the lobby before anything is loaded.
- A player has 10 s to answer. After that he counts as one without the plugin. When the server refuses the line three times, nothing is blocked and a
  popup asks to compare by eye. When it takes the line and tells nobody, that looks like a player without the plugin: set `Check = warn`.
- Packs left from earlier battles only count when the players do not all have the same ones left.
- **After a battle** everything that was said and seen in the lobby is forgotten (`Online.BattleOver`), because "return to lobby" opens a new one that is
  private from its first moment.
- When the check itself fails on a PC (an exception, the lobby cannot be read), that counts as a difference: with `block` no start, and a guest leaves.
- With `warn` nobody is made to leave a lobby whose host has no plugin; the popup says it. [owner's decision]
- **Not seen by the gate:** other plugins that change what happens in a battle and not the unit data (what they change in the data is in the data code), custom maps (another version of a map or of the
  map plugin; the game's own checksum covers only its own files), and, in a lobby where nobody picked a pack, packs left from an earlier battle: then no
  line is sent, there is only the popup "Restart the game first". For the evening all other plugins are set aside.
- **A part of ours that fails** in the simulation of an online battle ends the match with a message that names it. Every managed exception
  thrown inside a tick or a command, or while the battle is set up (all of `Game.SetupBattle`), with our code on the stack counts. Not counted: `Graph.Index` and
  `Ai.Canary`, which try something out on purpose, and what only reads the simulation (the recorders, `Combat` for the animations).
- **`[Multiplayer] Record`** (off; on in the test version) writes each online battle to `online/<date time>`: checksums, orders, the game's replay,
  our log. `tools/online_compare.py` compares two PCs.
- The numbers are those of `pack.json`, not handed out per lobby as 4 below proposed: a pack without its number is not offered online at all.

Tests: `tools/gate_check.sh` (the rules), `tools/online_compare.py --selftest`, `tools/online_evening_check.sh` (every command of the script for the owner's PC,
also cut off in front of each line and inside its slow steps), and in the game `MODE=block|warn|guest|start|rematch tools/online_lobby.sh`, where made-up players are put among the lobby client's users and their lines go in through the
game's own `OnUserPropertyChanged`.

Results (2026-12-30, offline, runs under `out/runs/`; plugin checksum in brackets):

| Run | What was seen |
|---|---|
| `gate-noplugin` [99cd5a45] | a made-up player who never answers: after 10 s a popup says he does not have the plugin; his host starts all the same: lobby left |
| `gate-block2` [99cd5a45] | a made-up player with another plugin, other test settings, a missing pack, another version of a pack, a pack left over: each named in a popup; the start was asked for and blocked; start button grey in the picture |
| `gate-guest2` [9a4d7c38] | the host starts all the same: lobby left before anything was loaded, main menu, popup "You left the lobby" |
| `gate-start2` [9a4d7c38] | difference put right, start works; a part made to fail at tick 1200 ended the match, popup names it; recording complete with replay |
| `gate-warn` [c5c5a85d] | `warn`: the popup comes, the match starts |
| **`gate-two-here`, `gate-two-away`** [d6f0257c] | the test evening's zip on **two different PCs** (Ryzen 5900X and 9900X, both Linux with Proton), one seed, Dark Eldar, Tau, Death Guard and three stock slots, all computer players: **same**, 11582 ticks (12 min), the four shipped systems |
| `gate-two2-here`, `gate-two2-away` [99cd5a45] | the same with Eldar for Death Guard, all 51 systems summed: same, 11579 ticks. **Not two PCs**, as this page said at first: `box_away.sh` had sent both runs to the 9900X, into two sandboxes |
| **`gatefix-two-here`, `gatefix-two-away`** [83002744] | the new zip on the **two PCs** (CPU line of both `Player.log` checked), all four packs of the evening and two stock slots, computer players, **all 51 systems**: **same**, 11561 ticks (12 min); the fault watch, now over the whole setup, stayed quiet |
| **`gatefix-rematch-old`** [ceef86fb] | the fault as it was: back to the lobby during a battle, same packs, same players: our line is not sent again, the other's is missing, **start wrongly blocked** |
| **`gatefix-f-rematch`** [83002744] | the same way with the repair: line sent again, versions compared anew, the second match starts and is recorded |
| `gatefix-main` [79734bbc] | the rematch once more on the merged code of `main` (`4f8db43`): the same |
| `gatefix-f-block` [83002744] | all differences of `gate-block2` once more, and at last our own check made to fail: popup, start button off, start blocked |
| `gatefix-guest-fail` [ceef86fb] | the check made to fail on a guest's PC while his host starts: lobby left, nothing loaded |
| `gatefix-setup` [ceef86fb] | a part made to fail at the very end of `Game.SetupBattle`, after our own hook there is through: the match ends with the message |
| **`own-new`, `own-drift`** (2026-12-31) | the data code without and with a Lion changed the way a balance mod does it (`DonorDrift`): 7 of 5973 entries differ, all of them his; the 5123 copies of three packs, with Magnus, Abaddon and Trajann among them, are the same |
| **`own-rematch2`** (2026-12-31) | lobby, battle, lobby, battle in one session, three packs: the data code is the same all four times. Two earlier builds failed this: handles to loaded art and names filled in when a unit is fielded counted as data |
| `gate-L` [99cd5a45] | `STEPS=L tools/determinism.sh`, the online way against the usual way: same, 3841 ticks |

`ceef86fb` and `83002744` are the same source, built before and after its commit (now `651f62a`; the commit's number is part of the DLL), without the two later changes on `main` in `Units.cs` and `Native.cs`. How the rematch test differs
from a real one: offline the game does not make the next lobby by itself, so the test opens it.

**Not shown by any of this:** that the server passes on our line, a pack's number or its commander; a person's orders between two PCs; a PC with
Windows; leaving a real online lobby or match (the menu way is the game's own, the server's side was not seen).

Found on the way: `Game.UnloadBattle` was hooked to forget a battle, and that hook had never run in any match, because the game overrides the method.
So after a battle the menus still counted as the battle. Now the application's state is asked (`Lobby.WatchEnd`).

## The lobby gate: how it was planned

**A lobby is not private by default.** `LobbyVisibility` is `Public` = 0, `Private` = 1. `LobbyClient.CreateLobby` fills in
the name, type, scenario, rank name and savegame flag of its `CreateLobbyRequest` and never the visibility, and the
constructor does not set it either. So every lobby made the normal way starts public. The game changes it only when the
player uses the switch in the lobby (`SessionStateModuleViewModel` -> `GameSetupService.ChangeLobbyVisibility`). [code] So
the gate cannot take "private" for granted. It has to:

- read `LobbyClient.Settings.Visibility` (the server's value), not a wish of ours, and read it again right before the
  start, because the host can switch back at any time;
- offer packs only once that reads `Private`; for a lobby we make ourselves, set it at creation. Switching afterwards
  works too, but the lobby is public for a moment, and strangers may already be in it.

`LobbyConnection.CreateLobby` gets the request and looks like the place to set it, but **do not hook it with Harmony**: its
second argument is a `CancellationToken`, an 8 byte struct that the game passes by value, and Il2CppInterop's trampoline
takes it for the address of the struct. An empty token is 0, so the hook would read from address 0 and the game would
crash. A detour of our own is no better: the function has an instruction that depends on its address at byte 11, inside
the 14 bytes that get moved. [code for both, not tried] What is left is a request of our own, as the probe makes it.

Allowed only in a lobby of type `Multiplayer` with visibility `Private`. `LobbyType` also has `Campaign`, `LastStand`
and `Matchmaking`, `LobbyVisibility` has `Public`: packs stay off there, and the faction list does not offer them.
[code for the types; the rule is ours] The local setup type is `GameSetupType.Multiplayer`; `GameSetupService.ToLobbyType`
turns `Skirmish` into the lobby type `Multiplayer` too, so ask for the setup type, not only the lobby type. [code]

**1. What is compared.** One line of text per client:

`<protocol>;<plugin version>;<hash of the plugin DLL>;<hash of gameplay settings>;<pack id>=<number>:<hash>,...`

The pack hash covers the tables that reach the simulation, not models, pictures or voices. What has to be the same on every client
is the set of packs that are **loaded**: those of the battle, plus any left from an earlier battle of the session. So the line lists
the packs the lobby's slots play and those already loaded, in id order. A client with leftovers has to restart the game, unless the
plugin learns to take a pack's data out again (`AbstractSimulationData.Unregister` exists [code], not tried).
The game compares its own files itself: `AuthClient` holds an `IChecksumService`, and the lobby answers
`Failure_VersionMissmatch` or `Failure_ChecksumMissmatch`. Those cover the game's scenario, battle plan and config files,
not our packs. [code for the classes; which files the checksum covers was reported to us, not traced here]

**2. How it travels.** As a user property of the lobby, key `dow4factions`:

- send: `LobbyClient.SetUserProperty(key, value)`, after joining and again after a reconnect. The natural moment is
  where the game sends its own (`GameSetupService.RefreshUserPropertiesOnServer`); [code]
- receive: `LobbyConnection.ClientPropertyChanged` -> `LobbyClient.OnUserPropertyChanged` stores any key in the user's
  `Properties` dictionary, without a filter; read it from `LobbyClient.Users`; [code]
- the game's own readers skip a key they do not know: `GameSetupService.OnLobbyUserPropertyChangedMessage` and
  `GameSetupSlot.SetPropertyFromLobby` first try to read it as a `GameSetupSlotProperty`. [code] A key that is a plain
  number would be read as one, so the key must be a word. [inferred]
- whether the server passes on an unknown key, or limits the length: [unknown], the lobby probe below asks it. `LobbyReturnCode` has
  `Failure_UniquePropertyInvalid`, so it does check some. If it refuses: a session property from the host
  (`SetSessionProperty`) has the same open question.
- A computer player has no plugin and sends nothing; users with `IsAi` are left out of the comparison.

**3. Where the start is blocked.** A client without the plugin sends nothing, and that must read as "not the same".

- Host: `GameSetupService.IsReadyToStartGame(out string reason)` is what the lobby screens ask
  (`MultiplayerLobbyViewModel`, `MenuFooterViewModel`, `SessionStateModuleViewModel`). A postfix that turns "ready" into
  "not ready" with a reason also gives the message. [code] It has an `out string`; whether that hook is safe must be
  tried. [unknown]
- Host, last look: `GameSetupService.RequestGameStart`. Its first jump is at byte 15, right behind the bytes a hook
  overwrites: hook `LobbyClient.RequestGameStart` instead if that one crashes. [code]
- Every client: `MultiplayerGameStartListener.OnGameStartRequested`, before anything is loaded: if a slot holds a pack
  number and the lines are not all the same, do not start, leave the lobby and say why. [code for the method; that
  leaving here is clean is unknown]
- Never fall back to "packs off" on one client at battle start: that is a certain divergence.
- A lobby where nobody picked a pack must work as today, also with players who do not have the plugin. The pack data
  must then not be registered at all, or a session that played packs before must be restarted: step C showed that data
  left over from other packs changes the checksums.

**4. Faction numbers.** In the lobby a faction travels as a number in the property `Faction`, and
`GameSetupSlot.SetPropertyFromLobby` takes any number. [code] Two clients that gave a pack different numbers would play
different packs. So the numbers are not handed out per client: sort the ids of the packs all clients have, give 30
downwards in that order, and put the result into the compared line. If another mod uses one of the numbers on any
client, the lines differ and the start is blocked. Single player keeps `Packs.Assign` as it is. Whether the server
accepts a faction number it does not know: [unknown], the lobby probe below asks it, and it decides whether this way
works at all. If it does not, the
slot carries the donor faction and the pack id goes into a user property.

**5. Same data on every client.** At the start prepare every pack of the battle in id order on every client, before the
slots are looked at, and compare the recorder's start state (count and hash of twins and tables). Step C showed that the
same loaded set is needed, steps F and I that it is enough on one PC. The order did not matter in step O, but one fixed order costs nothing.

**6. Abort instead of carry on.** In multiplayer a hook that fails in the simulation must end the match for this client
with a message that names the hook, not be caught and forgotten: the state is already wrong, and the game would report
an "Async Error" that names nothing. One place for it: a `Fault(where, exception)` that all simulation hooks call; it
logs, and in multiplayer it sets a flag that the main thread turns into leaving the battle. Hooks that only draw keep
catching. A hook that could not be installed counts as well: the list of installed hooks belongs in the compared line.

## The lobby probe (built, not run)

One launch that asks the server the two open questions above: does it take a faction number it does not know, and does it
pass on a property of our own. `plugin/LobbyProbe.cs`, `[Test] LobbyProbe`, off by default; `tools/lobby_probe.sh` runs it in
the sandbox. **It is online, on the owner's account**, so it only starts with `ONLINE_OK=1`:

`ONLINE_OK=1 OWN_REQUEST_OK=1 tools/lobby_probe.sh <out dir, absolute>` (`DRY=1` prints the plan)

What it does, and nothing else: wait for the menu and the game's login; make one lobby (type `Multiplayer`, name `test`, map
`HiveCity_HighStratum_mp_2p_01`); set `Faction` to 2 (Ork), 28, 10 and back; set `dow4factions` to 64 and then 300
characters; leave; close the game. No matchmaking, ready state, start, chat or invite, no other lobby or user. No pack is
installed and the plugin hooks nothing but the frame update.

- **Private from the start.** For the reason above nothing is hooked: the probe fills in the request itself, with
  `Private`, and makes the calls of `LobbyClient.CreateLobby` in their order (`OpenSimple`, `CreateLobby`, `SetupLobby`).
  That needs `OWN_REQUEST_OK=1` (`[Test] LobbyProbeOwnRequest`); without it no lobby is made. The server's answer holds the
  lobby's settings: if they are missing or do not say `Private`, the probe leaves in the same frame and sets nothing. It
  looks again four times a second, and a second user in the lobby also ends it.
- **What the server answers.** `LobbyClient.SetUserProperty` returns the server's `LobbyReturnCode` by name in
  `ErrorDetails`; only `Failure_UniquePropertyAlreadyUsed` becomes `PropertyAlreadyAssigned`. An exception reads
  `ServerError` with its text. [code]
- **What comes back.** `SetUserProperty` writes nothing on this side. A user's `Properties` are filled only by the
  server: `ClientPropertyChanged` -> `LobbyClient.OnUserPropertyChanged`, and the full lobby states. So a value that reads
  back was sent back by the server. [code] "Success" with nothing coming back can also mean that the server tells only
  the others; one client cannot see the difference.
- **Leaving** is closing the connection: the server has no call for it. `LobbyClient.LeaveLobby` stops the pings and closes,
  and `KaosManager.OnApplicationQuit` does it again. [code] That the server then drops the empty lobby is [inferred].
- **Key and value.** `GameSetupSlot` sends the name of the `GameSetupSlotProperty` (`Faction`) and the number as text.
  [code; the probe lists the keys the server gave its user, which shows it in the game]

The runner closes the Steam without a network on this machine, starts a normal one, and in its EXIT trap closes that,
puts the sandbox's plugins and settings back and starts the first one again. Only `kill -9` of the runner gets past that;
then run `dow4-mods/tools/steam-isolated.sh stop` and `start` by hand, the plugins come back at the next probe. It refuses
when a game runs on the owner's machine, when that has a newer build (Steam would update the files here), and when cloud
files of the game were changed here.

What it leaves or shows to others even when all goes well: Steam friends see the account online and in the game for some
minutes, and the game reports its launch as it always does.

## Order of work

1. Done: steps F, I and K. It is enough that everyone loads the same packs, those being played, as far as one PC can show it.
2. Done: step H. Scripted orders of a human player on a pack slot (Dark Eldar) replay the same.
3. Built 2026-12-30: the gate. The lobby probe is dropped (owner's decision); the first minutes of the evening answer the same.
4. Next: the evening with two PCs, [online-evening.md](online-evening.md): private lobby, two people, then two people against two pack computer players.
5. Computer players on stock slots, then on pack slots: they are computed on every client and use most of our hooks.

Only two PCs with two accounts can settle: whether another player gets the property and the faction numbers, whether a PC with
Windows computes the same, what differs by local slot and view, how the game leaves a blocked start, what "return to lobby" brings back, and what
happens when one player drops out. The recorder has a mode for that: `Checksums = watch` writes the same file on both
PCs without changing a game setting, and `tools/checksum_compare.py` compares the two.
