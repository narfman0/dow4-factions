# State and what is open

Written at the end of 2026-12-25. One page for picking the work up again: what is done, what was seen in the game,
what is open and in which order. The same in pictures: <https://narfman0.github.io/scratchpad/pastes/2026-12-25-dow4-custom-factions-status.html>.
Each faction's own state, with its screenshots, is in its repository's README.

## Done and seen in the game

| Thing | Where | Seen |
|---|---|---|
| Eight factions in the lobby | pack repositories, `plugin/Pack.cs`, `Lobby.cs` | showcases and AI matches, all won, no plugin fault |
| Skirmish AI builds a normal base and army | `Ai.cs`, `Whitelists.cs`, `Units.cs` (`Book*`), `Hive.cs` (`SlotLookups`, `AiBuildConfirm`), [ai-ids.md](ai-ids.md) | every pack, one or more matches |
| Own resource per faction | `Resource.cs`, each pack's `pack/pack.json` `resource`, [resources.md](resources.md) | one check match per pack with the values in use |
| Lobby faction numbers handed out at run time | `Pack.cs` (`Packs.Assign`), `FactionList.cs`, README "Lobby faction values" | two runs: alone, and with numbers 30, 29, 27 taken by a simulated other mod |
| HUD tint shift only on the game's own pictures | `Hud.cs` (`GameArt`) | two runs with three planted images of a made-up other mod, Ork donor only |
| Surface maps (normal, metal, occlusion, smoothness, glow, cut-out holes) for all 262 models of the seven packs | `tools/pack_surface.py`, README "Surface maps", `plugin/TyrModel.cs` | showcases of all seven packs on the second machine, buildings included; README pictures are from them |
| Commanders, vehicles and buildings play attack clips; guns turn to their target | `plugin/Combat.cs`, mapping `"aim"`, `tools/aim_check.py` | one staged fight per faction (2026-12-26), no plugin fault; every gun that reported had 0 degrees error or its target outside its arc (the Hammerhead turret, 28 degrees off at first, followed its small guns; now the main gun leads); the Eldar run and the Daemons and Tyranids have no angle on record |
| Old pictures upscaled before the surface maps, all eight factions | `tools/upscale.py`, `tools/pack_surface.py` | compared with 0.2.0 in the game: no visible gain, about 60 % more texture data. Off since then (`UPSCALE=1` turns it on) |
| Fast AI match on a second machine | `tools/boxmatch.sh`, dow4-notes `guide/references/test-speed.md` | about 6 minutes a match |
| Sync kills (paired melee moves) on every pack model, commanders and walkers included; deaths, and what the donor leaves behind | `plugin/SyncMoves.cs`, `plugin/CodiMoves.cs`, `tools/sync_check.py`, [sync-kills.md](sync-kills.md) | 2026-12-27/28, staged fights of all eight packs on film, no plugin fault; Tau, Eldar and Purifiers seen with few or no deaths; at most 0.55 ms a frame in a melee of 24 squads. 2026-12-31: figures with the blade in the left hand get the moves of right-handed donors mirrored (18 models); a blade in the right hand on left-handed donors is still open |
| Four Chaos legions as factions of their own (World Eaters, Death Guard, Thousand Sons, Emperor's Children) and Abaddon in `dow4-chaos` | their pack repositories, [chaos-legions-plan.md](chaos-legions-plan.md) | 2026-12-28: every legion model photographed, one AI match won by each; paired kills and deaths filmed for all four, normal maps on every model, all 147 models and buildings seen in the Army Painter. Released as 0.4.0 on 2026-12-29, not played by hand |
| Build menu lists each building once; the unit bar's frame takes the pack's colour | `Whitelists.BuildMenu`, `HudBar.cs` | 2026-12-28: all five Chaos packs on the player's slot in the sandbox, one AI match each with World Eaters and Daemons. The AI matches had never shown either fault: look at a pack as its player once |
| Tall unit cards made from the cut-out pictures, on a ground in the pack's HUD colour | `TallCard.cs`, `Cards.cs` | 2026-12-29: World Eaters and Black Legion seen in the unit bar in the sandbox (slot 122 x 224). Every pack gets them without new art; before, all twelve showed the square card on the card tool's default purple |
| Every particle effect that starts near a filmed unit, named in the log | `EffectWatch.cs`, `[Test] EffectWatch=<metres>` | 2026-12-29: the green flash in the leaders' films is the Orks' Kustom Mega-Kannon in the base beside the usual film spot (`Impact_Plasma_Medium_KustomMegaKannon`), not a left-over of the donor |
| 0.4.2: a commander's battle card is the one `pack.json` names; Magnus from SebTheis's sculpt in the Thousand Sons download | `Hive.cs`, dow4-thousand-sons | 2026-12-29: only Abaddon of 51 commanders was wrong, now right in the sandbox; Magnus walked, fought and showed his card; release files ran a six-player lobby match, 0 faults. The release is commit `7b20973`, without the arena merged later |
| Fulgrim and Mortarion from print kits, own rigs and clips (local only, never in a download) | [chaos-legions-plan.md](chaos-legions-plan.md) | 2026-12-28: both walked, fought and fell in the sandbox |
| Leagues of Votann (`vot`, pack repository [dow4-votann](https://github.com/narfman0/dow4-votann), published as 0.4.4): 15 units and 5 commanders from print sculpts seated on borrowed skeletons by leg length, Steeljacks and 13 buildings of our own design, 572 generated voice lines, 8 schemes | [votann-plan.md](votann-plan.md), `dow4-votann/art/README.md` | 2026-12-29: all models photographed, every unit filmed in battle, two AI matches won, two even ones undecided when the test tool stopped them after 15 minutes, 576 arena fights in three rounds, zip tested on a stock map, Army Painter. Not played by hand |
| 0.4.5: the lobby's faction list shows up to 10.5 rows (it showed the four stock factions and hid the packs below them); buildings and vehicles keep their pack model out of view | `FactionList.Shown`, `[Test] FactionLists`, `Overlay.cs` | 2026-12-29: list opened for slots 1-6 at 3440x1440 in the sandbox and by hand on the player's machine; the release zip ran a six-pack lobby match on a stock map. Slots 7 and 8 keep the old height when their row has not been scrolled up |
| The lobby's faction list opens above its row when that shows more rows, so slots 7 and 8 of an 8-player map get a whole list too. In 0.6.0 | `FactionList.Shown`, `ListTest.cs`, `tools/lobby_lists.sh` | 2026-12-30, sandbox, all 15 packs, Labyrinth 8P at 3440x1440 and 1920x1080: 16 lists each, lobby scrolled up and down, every one wholly on screen and World Eaters, the last entry, in reach of a click. Slots 1 to 3 as in 0.4.5 (10.5, 10.5, 9.5 rows), 4 to 8 show 10.5 rows above the row (0.5.0, same test: 7.5, 6.5, 5.5, 4, 4, slot 8's off the screen; scrolled down 7 and 8 had 8.5 and 7.5). Packs picked by a click from lists above slots 4, 6, 7 and 8. The match then started with World Eaters on slot 8, Eldar on 7 and Tau on 1 and ran for a minute. 6-player Labyrinth: the same for its six rows. The clicks are the test's own, sent to what the game says lies under the mouse; no hand on a mouse yet, and no online lobby |
| An extra unit can show a stock unit's cards (`cardFrom`): the Cadian Castellan was a white box, the game has no picture of him | `Native.SetCards`, `[Test] SelectShots` | In 0.4.6. 2026-12-29: seen by the player in his own match, and by `SelectShots` in the release test (unit bar and build menu) |
| 0.5.0 published on GitHub (all 15 packs with the plugin inside, and the plugin alone) and on Nexus Mods (faction zips without it) | `tools/package_pack.py --split`, `plugin/NeedsPlugin.cs`, `tools/nexus_pages.py` | 2026-12-30: all zips unpacked together, six-pack lobby match without a plugin crash, the "update the plugin" popup seen in the lobby. The tag is `264975b`: the weapon upgrade repair came after it |
| 0.4.7: pack models are posed every frame, on curves between the keys, and blend out of a moving clip. Before, the distance steps of the pose update hit nearly everything in view (the game camera stands 105-155 m away): 82-100 % of the models were posed every 3rd frame | `Overlay.Smooth`, `Leave`, `[Test] Smooth`; log line `poses smooth` | 2026-12-29: played by the owner (Tyranids against Eldar, ~59 fps, no model skipped, posing ~0.4 ms a frame). The other packs use the same code |
| Bodies of ordinary soldiers lie where they fell | `Overlay.Release`, `BodyPos` | 2026-12-29: the game shrinks a dying unit's object to nothing at the map's origin before the overlay lets go of it, so the body was drawn at size zero. Seen with Votann squads; every pack uses the same code |
| Every faction's computer player has a build order of its own (what it builds, which squads, three late armies). On `main` for 0.7.0 | `plugin/AiPlan.cs`, each pack's `pack/ai.json`, `tools/ai_log.py`, `tools/ai_pages.py`, [ai/README.md](ai/README.md) | 2026-12-31: 18 matches, every squad of its lists bought by every faction except the Scout Sentinel; replay equal; 40 to 59 % in the simulator |
| Test runs on two machines (several packs in one match too, with `NOART=1`) | `tools/box_away.sh`, `box_away_run.sh`, `box_wait.sh` | One line for both sandboxes, first come first served; the run goes to whichever is free first. Seen 2026-12-29: a match on each through the new line. The other machine's user comes first: opening Steam or a game there stops the run, which starts again here (tried with stand-ins; not yet with a real Steam opened by hand). `--status` shows who runs and waits |
| Fast matches | `tools/boxmatch.sh`, AutoPlay's `ticksPerFrame` and `slow` (dow4-mods) | Several simulation ticks per frame instead of one. Seen 2026-12-29/30: whole matches at speed 5, launch to closed game: 5 min 28 s on `ai` (7 min 27 s before, Tyranids), 4 min 4 s (Tyranids) and 3 min 34 s (Votann) on 9900x. `SLOW="110-125"` plays only those seconds at normal speed. Not tried with campaign missions; `determinism.sh` still records with one tick per frame |
| Packs can field units of the game that belong to no skirmish faction: Imperial Guard (`gua`, pack repository `dow4-guard`, public) uses the game's own Cadians, Sentinels and Rogal Dorn on the Mechanicus rules | `plugin/Native.cs`, README "Units of a faction that is not the donor" | 2026-12-29: one AI match beside two very hard allies against three very easy enemies, won, no plugin fault; Cadians seen with their own look. 36 Ultimate Apocalypse models built, 35 photographed in the game (not the Valkyrie); two even matches of hard AIs lost after 7 and 9 minutes, as were two controls with stock Mechanicus in that seat (5 and 6 minutes); strength by the dow4-balance simulator -2 % for the same money |
| Adeptus Custodes (`cus`, pack repository [dow4-custodes](https://github.com/narfman0/dow4-custodes)): 15 units, 5 commanders and 8 squad leaders from print sculpts on borrowed or own skeletons, headquarters with golden statues, 7 schemes | [custodes-plan.md](custodes-plan.md), `dow4-custodes/art/README.md`, `tools/gild.py` | 2026-12-29: 0.4.2 published; all 39 models seen in the game, one AI match won, one even match lost; release files tested on a stock map, an earlier zip in the Army Painter. Not played by hand. Open: leaders of the jetbikes and the flame spears look like their squads, fewer voices, building models and schemes than most packs |
| Primarchs (Mortarion, Angron, Fulgrim, Magnus, and Abaddon) are off the lobby's commander list; a person buys one at the headquarters beside the commander, computer players do not get him. Released in 0.5.0 | `pack.json` `"primarch"`, `Lobby.cs` (`Primarchs`), `tools/primarch_test.sh`, [avatars-plan.md](avatars-plan.md#result-of-step-1b-the-primarch-in-every-match) | 2026-12-29: Death Guard on the player's slot in the sandbox, both bought, Mortarion fallen and bought again; battle start of all five packs; one AI match won. Not played by hand |
| Primarchs (and the Phoenix Lord, the Archangel, the Supreme Grand Master) cost 1200 requisition and 150 power, only with the upgraded third production building: until then a grey button with the reason; 20 population, 90 requisition a minute; computer players from Medium up save for him and buy him, Easy and Very Easy do not get him. In 0.6.0 | `units.json` `offers` `"needs"`, `Hive.Need`, `plugin/Primarch.cs`, `tools/primarch_test.sh`, `tools/primarch_fights.py`, [avatars-plan.md](avatars-plan.md#result-the-primarchs-price-condition-and-computer-players) | 2026-12-30: grey button, purchase after the upgrade and again after a fall (Death Guard, Eldar); Medium, Hard and Very Hard computer players bought and used him, Easy and Very Easy had none; 160 test fights: alone even with a mixed army of 0.97 x his price; a recorded battle with two purchases played again the same for 9,400 ticks; saved and loaded with him on the field. Not played by hand |
| A pack's commander is fielded by the AI also when no building of the donor makes him | `Hive.OfferHeroes`, `Graph.LoadData` | 2026-12-28: all five Chaos packs, Sisters, Tau, Dark Eldar, one match each |
| A fallen commander lies where he fell until he is revived (the game's `DownedHero`, an entity and object of its own; it stood there in idle before) | `Overlay.GoDown`, `TyrModel.RestOnFloor`, `tools/die_check.py` | 2026-12-28: all five Chaos leaders in the sandbox; reviving not seen. The body is gone for a moment before the fall. Bloodthirster, Juggernaut lord and the Heralds of Slaanesh sink upright in their source clips, so they stand on the floor when down |
| Vehicles of a pack die when they die: death clip at once, one body, the donor's wreck not drawn. Up to 0.5.0 every walker and tank stood idle for 2-16 s and then blew up. In 0.6.0 | `Overlay.cs` (`DestructionStarted`, `HideRemains`), `DeathTest.cs`, `tools/death_test.sh`, [vehicle-deaths.md](vehicle-deaths.md) | 2026-12-30: 49 deaths over every vehicle type of all three donors, ten models filmed under fire; one AI match without a fault, in which no pack vehicle died |
| Commander boxes in the lobby show the commander's head (they showed the middle of the whole body): 63 pictures `cards/lobby/<model>.png`; the cards in a match are as before. In 0.6.0; an older plugin ignores the pictures | `tools/render_portraits.py --heads`, `tools/lobby_heads.json`, `HEADS=1 tools/pack_cards.sh`, `Cards.LobbyKey`, `[Test] LobbyClicks` (`row:small`) | 2026-12-30: all 58 commanders the lobby offers seen in the sandbox in the closed box, the opened list and the collapsed row (run `heads-all`), the 5 primarchs only on the sheet; a Chaos Lord bought in a match keeps his old card (run `heads-csm`). Not played by hand. The Broodlord's was made again when his model got its head |
| The Broodlord has his head, its horn and the claws of his upper arms; the conversion had left all three out (the source shows body, head and claws by three separate `vis` animations and only the first was taken). No other Tyranid model lost a body part. Cards and lobby picture made again. In 0.6.0: the 0.5.0 download still has the old model | dow4-tyranids `pack/sources.json` (`vis`, `trim`), `notes/ua-tyranids.md`; `tools/surface_glb.py --trim` | 2026-12-30: standing with the whole pack (run `brood-showcase`, 31 of 35 models photographed: the Tyranid Warriors' picture is black, for them only the part list shows that nothing is missing; the other 3 stand on no unit or building), running and fighting (`brood-film`), shot dead and lying (`brood-death`). The paired kills and the other colour schemes were not looked at in the game |
| All 441 unit models of the 15 packs checked for missing heads after a player's feedback: the leaders of the Vigilators and Prosecutors and the Sagittarum Guard (Custodes) have a neck, their helmets floated above the collar. In 0.6.0. The Tyranid Warrior had his head, but the hood hid it from the game camera: head made lighter in every scheme, the better local models from Battlesector and Dawn of War II too; from behind the hood still hides it | [heads-check.md](heads-check.md), `tools/head_check.py`, `tools/turn_shots.sh`, `"lighten"` in `tools/surface_glb.py` and `tools/lighten_glb.py`, dow4-custodes `art/neck.py` | 2026-12-30: all three standing, running, fighting and dying (runs `heads-cus-film2`, `heads-cus-death`, `heads-sag`, `heads-sag-death3`), the Warrior in two schemes, before and after (`whead-*`); the other models only outside the game |
| Weapon upgrades that put another model into a squad can be bought by pack squads (they were greyed out) | `Wargear.cs`, `tools/wargear_test.sh`, `tools/pack_check.py` section 8, [weapon-upgrades.md](weapon-upgrades.md) | 2026-12-30: bought by order with Dark Eldar, Tyranids, Sisters and Inquisition; two AI matches |
| An upgrade that replaces a vehicle or a whole unit (commanders' weapons, dreadnoughts, walkers, tanks, some squads) leaves no dead copy beside the new one; it did since 0.1.0. In 0.6.0 | `Wargear.OnRemove`, `tools/swap_test.sh`, `tools/swap_upgrades.py`, [weapon-upgrades.md](weapon-upgrades.md) | 2026-12-30: 24 upgrades by order with Tau, Chaos, Eldar and Tyranids, all three donors, each unit killed afterwards; not in an ordinary match |
| Muzzle flash, shell and beam of a vehicle start at the end of its own barrel, not at the hidden donor's guns (up to 12 m away). All packs. In 0.6.0 | `plugin/Muzzle.cs`, mapping `"muzzle"`, `tools/muzzles.py`, `tools/muzzle_test.sh`, [muzzles.md](muzzles.md) | 2026-12-31: Vanquisher, Baneblade and Basilisk filmed before and after; every shot of 19 vehicle models of all three donors measured at 0.00 m; a match recorded without it replays the same with it, 5201 ticks. The other vehicles from the model files only |
| Larger pack squads have enough places behind low walls and in garrisons; before, two of nine models stayed outside and the wall was lost for the rest of the match (thousands of `does not exist anymore` lines in `Player.log`). In 0.6.0 | `Cover.cs`, `[Test] CoverWatch`, `tools/cover_test.sh`, [garrisons.md](garrisons.md) | 2026-12-30: whole matches with Death Guard, the same with the old behaviour, and with stock factions only |
| Legs move at the speed the unit goes: 162 models had no measured walk speed and ran up to 4 times too fast (Chaos, Inquisition, Sisters, Dark Eldar most). In 0.6.0 | `moveSpeed` in the packs, `Overlay.cs` (lower limit), `tools/leg_speed.py`, `tools/pack_check.py` 2f, [leg-speed.md](leg-speed.md) | 2026-12-30: six squads filmed before and after, six more units after, a Custodes match; the rest reckoned from the clips |
| Abilities and icons of Chaos Daemons, Tau and Imperial Guard: built and tested in matches. For all packs: 12 shared signs, abilities that fire a weapon work on a unit with scaled damage, `icons` takes a picture of the game by its key. In 0.6.0 | [passes/](passes/README.md), `Units.cs` (`AbilityGuns`), `Native.cs`, `tools/icons/draw_icons.py` | 2026-12-30: one AI match with the Guard on the merged plugin (run `merge1-gua`), won, no plugin fault; two wargear menus with their new pictures. Then each pack's own matches, see its page |
| Abilities and icons of World Eaters, Death Guard, Thousand Sons and Emperor's Children: built, their own test open. For all packs: `"without"` reaches the steps of an ability. In 0.6.0 | [passes/](passes/README.md), `Abilities.cs`, `tools/icons/subjects_<pack>.py` | 2026-12-30: one AI match with the Emperor's Children on the merged plugin (run `merge2-emc`), won, no plugin fault, all their new abilities used but Warp Step. World Eaters, Death Guard and Thousand Sons were not run |
| Abilities and icons of Eldar, Sisters of Battle, Inquisition, Adeptus Custodes and Leagues of Votann: built and tested ([eld](passes/eld.md), [sob](passes/sob.md), [inq](passes/inq.md), [cus](passes/cus.md), [vot](passes/vot.md)). For all packs: a commander keeps his own health, speed and damage with every weapon (`Wargear.cs`, `Vehicles`); a greatest hero with an `offers` entry has a price of his own, `silent` works in `use`. In 0.6.0 | [passes/](passes/README.md), `Hive.cs` (`OfferHeroes`), `Units.cs` (`CopyModel`), `tools/icons/subjects_<pack>.py` | 2026-12-30: one match with the Sisters (scripted orders) and the Eldar (computer player) on the merged plugin (run `merge3-sob`), won, no plugin fault; Archangel bought for 1200 and 150, both Legatine swords bought. Inquisition: four matches (`inqpass-*`), Supreme Grand Master bought. The others: see their pages |
| Units with more than five places in the unit panel's WARGEAR row show every button, none over a stance button | `PanelRow.cs`, `tools/panel_test.sh`, `tools/pack_check.py` section 9, [unit-panel.md](unit-panel.md) | 2026-12-30: Tyranid Warriors and Termagants at two resolutions, the Space Marine panel with a trial pack, also with the wargear menu open and a six-place commander alone or in a squad (runs `panel6-04` to `panel6-12`); hotkeys of the sixth place not pressed |
| **0.6.0 published on GitHub on 2026-12-31** (all 15 packs with the plugin inside, Tyranids included, and the plugin alone; DLL `2cafe539`, factions `beb594e`; every file downloaded again and compared). Not on Nexus Mods yet. In it: everything marked "In 0.6.0" in this table | `tools/package_pack.py`, `tools/nexus_pages.py` | 2026-12-31, sandbox, the zips unpacked over 0.5.0, 16582 files equal to the zips. Three lobby matches of six, 5 to 7 minutes of clock time, every pack once as a computer player on Hard, each built a base and squads (runs `rel060-m1` to `-m3`); no plugin fault, no simulation fault. One save from 0.5.0 (cus, tau, csm, dke, vot, tyr) and one from 0.6.0 (sob, csm, tso, emc, eld, gua) loaded after a fresh start and played on for 2800 ticks, all twelve slots with their pack (`rel060-load`). The game logs a `KeyNotFoundException` in its building health bar 1 to 6 times a match; 0.5.0 does the same (`rel060-ctl050`), nothing seen on screen, cause not looked for. The short matches never reached late units, bought weapons or the greatest heroes. Not tested: Windows, an online match |
| A pack can have a building of its own that takes squads and brings one unit for them: the avatars' sacrificial building (step 4), for 0.7.0. No pack uses it yet, only a test copy of the Death Guard with placeholder looks | `Altars.cs`, `units.json` `"altars"`, `tools/altar_test.sh`, [avatars-plan.md](avatars-plan.md#result-of-step-4-the-building) | 2026-12-31: squads in, meter, bell, avatar out, loss when it falls, save and load, the enemy's view, replay, a refused order costs nothing (runs `alt3-*`, `alt4-load4`, `alt8-near`, `alt9-all`, `alt-det6`). Not tested: a real mouse, the sound by ear, an online match; computer players do not get it |
| `tools/pack_paint.py` gives a model the same colour shares with and without a generated `pack/art.tsv`, and refuses a model whose shares do not give its own picture back (limit 8 %; right ones reach 5.8 %, the two known wrong ones have 10 and 38 %) | `recipe`, `matches`, `--compare`, `tools/selftest.py` (`paint:`), README "Colour schemes" | 2026-12-31, without the game: the fault made again with the old tool (Tyranid Warrior, Carnifex), then the shipped files of all packs compared with a fresh run. No shipped file was made with the fault. 512 models the same, among them all 31 Tyranid ones that come from a converter. 16 differed for another reason, the god-coloured daemons of the Chaos legions: next row. Not measurable with this tool, because made by tools of their own: Votann, 32 Custodes models and 4 Custodes buildings, 4 Tyranid models, Daemons `bld_cover`; Abaddon and three primarchs have no shares |
| **The Chaos legions' daemons wear the army's colours in every scheme** (17 models: Emperor's Children `daemonette`, `fiend`, `seducer`, `herald`; Death Guard `plaguebearer`, `drone`, `plague_hulk`, `plague_hulk_flamer`, `herald`; Thousand Sons `screamer`, `disc_herald`, `deceiver`, `deceiver_autocannon`, `changer`; World Eaters `juggernaut`, `slaughterer`, `prince`). They are made in their god's colours, but the plugin counted from the pack's first scheme and was 15 to 45 (mean over the painted part and the nine other schemes) of 255 off. A model's `mapping.json` entry now names the colours it was made in (`"paintedIn"`), and their `.paint` files are measured afresh; both are needed, with the entry alone 1 to 10 (the Juggernaut 19) stay. The first scheme looks as before: the daemons in their god's colours | `plugin/Paint.cs`, `Mapping.cs`, `tools/pack_paint.py` (checks the entry), README "Colour schemes" | 2026-12-31, eight short matches (four packs, before and now, `out/runs/dcol-today-*` and `dcol-new-*`): every one of the 17 in the first scheme, in Iron Warriors and in Alpha Legion, [before beside now](img/legion-daemons.jpg) (pictures brightened alike; the Screamers from the game's own camera). The first scheme is unchanged. The Army Painter counts the same way (World Eaters in Iron Warriors, `dcol-painter-wea`, every unit and building pictured). A recorded battle replays the same: recorded with Emperor's Children daemons in Iron Warriors, replayed with them in Alpha Legion, 3001 ticks equal (`dcol-det3`). Not looked at in a match: the other seven schemes, which go through the same code (checked without the game for Juggernaut, Slaughterer and Fiend with `tools/paint_check.py`). Local better models (Changer, disc herald, Juggernaut, Prince) have no scheme colours, as before. The fresh `.paint` files are not in git: they lie in the four packs' `out/models` and have to be in the 0.7.0 zips. The Custodes headquarters cannot be measured by `pack_paint.py` (its own tool put statues beside the picture); the tool now says so and goes on |

Multiplayer (experimental, on for private lobbies): a battle with packs gives the same checksums again on one PC, also with other packs
installed that nobody plays, and with a human player's scripted orders on a Dark Eldar slot. Not so when another pack was loaded earlier in the session: restart first. **No online match has been
played**, and whether the server takes our faction numbers is unknown. Rules, results and what is missing: [multiplayer.md](multiplayer.md).

Known fault: numbers a pack gives a commander on the Terminator Captain (`unit_spm_termcptuniq_default`) do not reach the battle. The copy is
scaled (`hp 3000->90` in the log), but the unit that spawns has the donor's `vehicle_spm_termcptuniq_base` with 3000. Likely cause, not
checked: his loadout upgrade sets the vehicle again (`UpgradeEffects[0].VehicleIdentifier`). No pack gives him numbers today.

Known fault, only with locally built models: the Daemon warp gate (`bld_warpgate`, on `production3`) stood on a flat
yellow sheet in one run (`bs4-dae`) and not in another (`sf4-dae`). The sheet is not in its model; cause not found.

Resource check, one fast match each with the values in the pack repositories (aim: about 40 of 70 on the Ork meter,
about 7.5 command points):

| Pack | Meter at the end |
|---|---|
| dae | 40 of 70 |
| dke | 52 of 70 (128 kills; 47 in an earlier match with 72) |
| inq | 6.3 |
| eld | 5.6 (match under 8 minutes) |
| sob | 5.3 |
| csm | 5.3 |
| tau, tyr | not rerun: unchanged values, 7.9 and 44 of 70 before |

The four command point packs are a little under the aim by a similar margin. One match each is a range check;
change nothing before there are three or more matches per pack.

## Open, in the order to do it

**1. The game PC.** Down since about 17:50 on 2026-12-25, in the middle of a test run, and it needs a repair by
hand; treat it as gone until the owner says otherwise. Two consequences:

- The test copy of the plugin and its config are still on it, and possibly a pending AutoPlay request (not known:
  the machine went away mid-run). **The first thing to do when it runs again, before the game is started there:
  `tools/host_restore.sh`.** A pending request would drive the game by itself at the next start.
- Everything that needs eyes waits. Until then all testing is `tools/boxmatch.sh` on the second machine: AI,
  resources, logs. It cannot show how anything looks, and only Ork-rules packs sit on the player's slot there.

Waiting for that machine:

- one showcase per pack with the current plugin, for pictures after the AI, resource and HUD changes;
- one match with a pack on the player's slot for each donor, to look at the HUD: the tint rule was only run with
  an Ork donor, on the second machine, where nothing can be judged by eye;
- fast mode (`FAST=1 SPEED=5 tools/matchrun.sh`): three attempts, none finished;
- pictures the saved runs could not give for the pack READMEs. Each README's pictures are picked in its
  `docs/shots.json` and built by `tools/readme_shots.py <pack repo>`; after a new run, change the run name there:
  - a real fight: Tau (its picture shows one squad and a listening post, from before its AI fix), Chaos (few units
    in view, from before the last AI fixes);
  - models with no usable photo: Eldar Wraithguard; Dark Eldar Shredder Drone and Sybarite; Tau Kroot Shaper, Kroot
    Shaping Centre and Orca Transport; Sisters Confessor and Plasma Generator; Inquisition Razorback and Land Raider;
    Daemons Soul Grinder, Plaguebearers and Daemonettes; Chaos Icon Bearer and Vindicator. Mostly the photo camera
    ended up inside or behind a wall, in every run: move their spawn spots before repeating the showcase;
  - a base built in a match: the pictures at the top of the READMEs are showcase runs that place everything at once.

**2. Nobody has played a faction by hand.** Everything is from AI matches and showcases. First thing to do with a
person at the keyboard: build order, the resource meter filling, stratagem and ability names, voices.

**3. Faults**

- Pack AIs upgrade their production buildings only in some matches (0 to 3 of 3).
- The copy of the AI's phase data under pack ids fails its own read-back check (`a CompositionItem put into a list
  reads back x0`), so pack AIs run on the fallback (books under both ids). It works; it is not what was meant.
- Tau: 6 to 9 building sites per match are not confirmed by the build scheduler.
- Fast matches stall now and then (2 of 12; reruns clean). Symptom in dow4-notes `test-speed.md`.
- The Ork meter shows about twice what a Waaagh rule grants. Cause not found (banners suspected).
- Black parts: Eldar `autarch`, Daemons `bld_icon`, Chaos `bld_warpgate`.
- Never appear: Dark Eldar `bld_dais`, Daemons `bld_gateway`, Tau `bld_delivery`.
- No `cards/faction.png` in any pack.
- HUD tint: an element of another mod that uses one of the game's own sprites, or a plain panel a mod puts inside
  the donor's HUD object, cannot be told from the game's and is still shifted.
- The standalone Tyranid plugin was dropped on 2026-12-27 (last release 0.2.0, code in dow4-tyranids at tag `v0.2.0`). It
  defines the same ids as the Tyranid pack: where an old copy is installed (`plugins/DoW4Tyranids`, the game host has one),
  delete it. `tools/testrun.sh` refuses to run beside it.

**4. Never tried**

- Beside another faction mod (none runs on this game build).
- Loading a save whose pack is not installed, or whose commander the pack no longer has ([saved-games.md](saved-games.md)).
- The 13 Eldar stand-ins from Dawn of War III (`tools/dow3.json`) were each seen standing in the game; moving, attacking
  and dying were only seen in Blender. The Windows build of that game was never read, only the Linux one.
- `SlotLookups=all`.

**5. What goes into which release (the owner, 2026-12-30 and 2026-12-31)**

- **0.6.0: published on GitHub on 2026-12-31**, all packs, Tyranids included. On Nexus still to come, without the Tyranids. **Next release: 0.7.0.**
- **0.7.0: transports and avatars.** With them the flamer squads on sale in ten packs and computer players that play each faction as a whole,
  because computer players need both before they can use transports; also the rest of the Custodes feedback.
- **0.8.0: Tyranids and new factions.** Tyranid models and voices from Ultimate Apocalypse in place of the Tyranid Mod's (no other pack changes its
  art for it), Genestealer Cults, Death Korps of Krieg as a faction of its own.
- In 0.6.0: the faction passes with their abilities, icons and new models, the repairs of 2026-12-30, and the primarchs' new price, condition and
  purchase by computer players; also saved games that keep their factions (done, `saved-games.md`), the larger Guard tanks, visible smoke,
  the lobby's faction list on slots 7 and 8, and Votann's bought weapons.
- **The flamer squad on sale in ten packs:** 0.7.0. On `main` since 2026-12-31, tested in a match per pack ([flamer-squads.md](passes/flamer-squads.md)).
  Computer players do not buy it yet.
- **Custodes after player feedback on 0.5.0** (task #65: sizes, walk, Sentinel hands, Contemptor swings, Sagittarum, infantry gunfire, Teleportarium): 0.7.0. All on
  `main` since 2026-12-31, tested ([custodes-feedback.md](custodes-feedback.md)).
- **Three small faults** (task #64: destroyed and lost buildings showing the base faction's, hints that asked for its buildings, paired moves without an animation): 0.7.0.
  On `main` since 2026-12-31, tested ([small-faults.md](small-faults.md)).
- So the Guard's Chimera carries nobody in 0.6.0. On `main` it carries a squad again since 2026-12-31 (Transports 2), for 0.7.0.

**6. Begun: transports**

Vehicles that carry squads, for the stock Space Marines and Orks and 13 packs, 12 of which have a hull already. The Imperial Guard
Chimera does it, seen in the game, on `main` for 0.7.0 (point 5); passengers stay off the reserve bar of factions that have one; the other hulls are open. Result, plan and to-do list: [transports-plan.md](transports-plan.md).

## Rules that hold

- One place per number: a pack's resource values and its lobby number wish are in its own `pack/pack.json`.
- No parked branches: merge or drop. The worktree `dow4-factions-build` is the owner's, for art builds.
- Art, textures and voices stay out of every repository; screenshots of the running game may go in `docs/`.
- Releases when the owner asks, with `tools/package_pack.py`: one zip per faction, plugin, art and voices included, in the
  faction's repository, and the plugin alone here (owner's decisions, 2026-12-27; sources in `CREDITS.md`). No zip with all
  factions: eight are 2.1 GB and GitHub takes less than 2 GiB a file. Stand-ins made from other games stay out.
- 0.3.1 is the first with art (plugin DLL sha256 `966eca2e80c16300`); 0.3.0 and older hold code and tables only.
