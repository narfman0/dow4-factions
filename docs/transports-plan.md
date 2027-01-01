# Transports: plan, steps 1 to 6 done

**For 0.7.0 (the owner, 2026-12-31), all transports together.** 0.6.0 has none. The Chimera's entry was out of the Guard pack for that release
(dow4-guard `8e67fb9`) and is back on its `main` since 2026-12-31, so `tools/transport_test.sh` runs with the pack as it is.

Written 2026-12-29 from the game's code (Game Patch 2), DoW4 ModKit 0.5.0 (decompiled, read only) and the pack tables.
**The Imperial Guard Chimera carries a squad since 2026-12-30: [result of step 1](#result-of-step-1-the-guard-chimera). Slots with a real reserve and saved games
since 2026-12-31: [step 2](#result-of-step-2-the-reserve-filter). Every hull that is built carries since 2026-12-31, the game's own Space Marines and Orks included:
[step 3](#result-of-step-3-every-built-hull).** The Rhinos and the Devilfish are in since 2026-12-31: [step 4](#result-of-step-4-rhino-and-devilfish). Computer players use them since 2027-01-01: [step 5](#result-of-step-5-the-computer-player). Marks: **[code]** read in the dump, **[inferred]** concluded from it, **[page]** another mod's own
description, **[game]** seen in a run.

**The owner's decision (2026-12-29):** go. The stock Space Marines and Orks get transports too, with a switch to turn that off,
because it changes the base factions and not only our packs.

## Verdict

It can be done, and most of it needs no new model. The game has no unit that carries units, but it has every part:

- `ReserveSystem.AddUnit` takes a squad off the field and keeps it whole (same entity); `SpawnReservist` puts the same
  squad back at any position. The system is saved with the game. The Thunderhawk Relay (`bdg_spm_redeployment_s1`)
  works this way. [code]
- `BehaviourSystem.OrderMoveTo(unit, target entity, path group)` walks a squad to an entity. The game's own
  `EnterStructureOrder` uses it, but accepts structures only, so a vehicle needs an order of our own. [code]

## Prior art

| Mod | What it has |
|---|---|
| DoW4 ModKit (Nexus 12) | squads board through `ReserveSystem`; Ctrl+Shift+B / Ctrl+Shift+U, squad must already stand beside the hull; locked to two older game builds |
| More Factions (13) | Chimera, Chimera Kronus, Taurox, through ModKit |
| Bastion Corps (119) | an IFV for 2 squads, bonus after unloading [page] |
| Land Raider Mk II (123) | a Space Marine Land Raider; "cannot carry troops yet", planned [page] |
| Blood Angels (110) | plans to turn the Repulsor into a transport [page] |

So a new Space Marine Land Raider would repeat 123. ModKit's code is not ours to copy; its choice of `ReserveSystem` is
confirmed independently above.

## The one real obstacle: slots with a reserve

ModKit refuses to board while the slot has a faction reserve (`HasReserve`). Space Marines and Necrons use one, and ten of our
packs are on the SpaceMarine donor. Why it matters:

- the reserve bar lists every reservist of the slot, passengers included, and could deploy them by drop pod;
  `ReserveActor.GetDeployableReservists` does not filter [code, the filter's absence inferred from its calls];
- the skirmish AI's `DeployPlanner` collects reservists through `FillDeployableReservists` [code].

Passengers do not use up reserve places when added with `isUsingSlot: false` (`GetDeployableReservistCount` counts only
those with the flag). [code] Plan: mark passengers in `DeployTypeId` (saved by the game) and leave marked ones out of both lists.
Done on 2026-12-31; only the first list needed it: [result](#result-of-step-2-the-reserve-filter).

## Rules, decided by the owner

Approved 2026-12-30, with the numbers in "Who gets what".

- Right click on a transport with infantry selected: they walk to it and board. An unload button on the transport.
- Room is counted in squads, elite squads take one place like any other. Infantry and commanders on foot; no vehicles, walkers, bikes or cavalry.
- One Unload button lets everybody out at once.
- A carried squad's card stays in the unit bar, greyed out. [game]
- Nobody shoots from inside.
- A destroyed transport throws its squads out with 40 % less health, whatever the vehicle. (The game kills the occupants of a destroyed relay.)
- Orders go through the game's command stream, so they stay usable for multiplayer. (Not `EnterStructureCommand`, which takes
  buildings only: `MoveCommand` with the transport as its target, and `UseAbilityCommand` for the button.)
- Computer players, from Medium up (decided 2026-12-30): load a fresh squad at the base, drive to the front, let it out about 40 m before the enemy, then fight on as a tank. Below
  40 % health the squad gets out at once. Never commanders, never squads that are already fighting.

## Who gets what

| Faction | Transport | Squads | Model |
|---|---|---|---|
| Space Marines (stock) | Repulsor Executioner | 1 | the game's own |
| Orks (stock) | Gunwagon | 2 | the game's own |
| Imperial Guard | Chimera | 1 | built |
| Eldar | Wave Serpent / Falcon | 2 / 1 | built |
| Dark Eldar | Raider | 1 | built |
| Inquisition | Land Raider / Razorback | 2 / 1 | built |
| Sisters of Battle | Immolator | 1 | built |
| Adeptus Custodes | Coronus | 2 | built |
| Leagues of Votann | Hekaton / Sagitaur | 2 / 1 | built |
| Chaos and the four legions | Land Raider | 2 | built |
| Tau | Devilfish | 2 | done, new hull: [step 4](#result-of-step-4-rhino-and-devilfish) |
| Chaos and legions, Sisters | Rhino, a cheap second transport | 2 | done, new hull: [step 4](#result-of-step-4-rhino-and-devilfish) |

Left out: Daemons and Tyranids (no such vehicle, no model), Necrons (they already teleport), AdeptusMechanicus (its
transport, the Dunerider, is not in the game; the Skorpius there is the gun tank).

Existing hulls keep their guns and their prices. The simulator cannot measure what carrying is worth, so a price goes up only if it feels too
strong when the owner plays. The Rhino is cheap, fast, lightly armed and available well before the big tanks; the Devilfish does that job for Tau.

## To do, in this order

- [x] **Owner's go-ahead**, and his word on the two stock factions: both in, with a config switch (2026-12-29).
- [x] **Mechanism, on the Imperial Guard Chimera** (2026-12-30, [result](#result-of-step-1-the-guard-chimera))**.** Guard is on the AdeptusMechanicus donor, which has no reserve. Done when a
      run shows: squad walks over and boards, transport drives off, squad unloads, a loaded transport dies and throws it out.
- [x] **Reserve filter, on one SpaceMarine-donor pack** (2026-12-31, Inquisition, [result](#result-of-step-2-the-reserve-filter))**.** Done when a passenger is missing from the reserve bar while another
      squad sits in the real reserve, and the AI's `DeployPlanner` leaves passengers alone.
- [x] **Pack tables** (2026-12-31, [result](#result-of-step-3-every-built-hull))**.** `"transport": {"squads": N}` in `units.json` for every built hull in the table above.
- [x] **Stock Repulsor Executioner and Gunwagon**, with the switch (2026-12-31, same section).
- [x] **Save and load** with passengers aboard (2026-12-31: Guard and Inquisition in step 2, both stock factions in step 3).
- [x] **Balance.** Prices stay (decided 2026-12-30); simulator run 2026-12-31: no pack's strength changed.
- [x] **New art:** Devilfish and Rhinos: model, card, build option. Built, tested, seen by the owner and merged 2026-12-31.
- [x] **Computer player** loads and unloads squads (2027-01-01, for 0.9.0, [result](#result-of-step-5-the-computer-player)).
- [x] **READMEs.** Each pack's unit table and a section "Transports", the same in this repository's README (2026-12-31).
- [x] **A hull holds still while a squad is on its way to it** (2027-01-01, for 0.9.0, [result](#result-of-step-6-a-hull-holds-still)).
- [x] **Show who is inside** (2026-12-31): the squad's card stays in the unit bar, grey.

## Result of step 1: the Guard Chimera

Code: `plugin/Transports.cs`. Tables: `"transport": {"squads": 1}` on the unit, `"boards": false` on units that are never carried (the
Rough Riders: the game tags them as infantry). Test: `tools/transport_test.sh`, slot 1 is a person's slot and gets scripted orders;
`WHAT=tick4` is the short run for letting out on ticks that divide by 4 (below).

![Boarding, driving, unloading](img/transports-steps.jpg)

| Step | Seen [game] |
|---|---|
| Boarding | the squad walks over and is off the field when 5 m are left between the outlines, also when the Chimera drives on meanwhile |
| Right click | the click itself, sent through the game's own mouse mode: the order is given and the mouse shows the game's "Enter" sign |
| Driving off | the Chimera drives away and the squad is not left behind |
| Unload button | lets the squad out behind the Chimera with the health it had; boarding and unloading again works |
| Full | a second squad walks over, finds no room and stops |
| Destroyed | the squad lies where the Chimera stood and gets up: 990 -> 594 health, 7 of 10 men left. It loses 40 % of the health it had, armour does not count |
| Not carried | the Rough Riders, sent to the Chimera, stay outside. An Enginseer sent to repair it repairs it and does not climb in |

![The button: nobody inside, squad inside](img/transports-button.jpg)

**The three open points:**

- **A squad with a commander attached** boards with him; he takes no room of his own. The plugin takes him off the squad first, as the
  game's own way into the reserve does, stores both, and puts him back to his squad half a second after they are out. Also
  when the Chimera is destroyed: squad 1080 -> 648, Castellan 525 -> 315, together again.
- **The unload button** is a copy of a stock ability that is over at once (`abi_nec_tristalker_weapon_mode_toggle`) with its effects left
  out, given to the unit the way the pack abilities are (`give`). The simulation hears of its use and lets the squad out. Picture: the
  game's own sign for bringing a squad out of the reserve. It is grey while nobody is inside.
- **The voice.** The line that would play on boarding is not "ready to deploy" but "reserve full": the game says it when a unit goes into the
  reserve and no place is left, and a faction without a reserve counts as full. The plugin leaves it out for passengers; every
  boarding in the runs carried that flag. "Ready to deploy" has no listener among the voice triggers [code]. Nobody has listened to a run.

**Online.** All orders are commands of the game. A recorded battle played back from its commands alone (`tools/determinism.sh`, step H; boarding, driving,
unloading, boarding again, destroyed by Orks) gives the same checksum of all systems in 2401 of 2401 ticks (`tr1-replay3`). No online match was played.

**Fixed after the first version: a squad let out on a tick that divides by 4 was taken for a passenger again.** The plugin reads its passengers
back from the reserve every 4th tick (that is what a loaded game would need), and the reserve strikes a squad off its list only at the start of the tick after it
came out. So about one unloading or destruction in four went wrong: a destroyed Chimera wounded the squad twice, 990 -> 594 -> 356, 64 % in place
of 40 % (seen in `tr1-replay2`, ticks 1324 and 1325). By the code, the button would have left a Chimera that counts as full with nobody inside. Now a record
that the reserve itself no longer calls ready (`ReadyToDeploy`, saved with the game) is no passenger. Seen in `tr1-06`, all on such ticks:

| Tick | What | Result [game] |
|---|---|---|
| 560 | button, squad | out with 990 of 990, button grey, the same squad boards again (tick 624) |
| 748 | button, the same squad | out; the empty Chimera is destroyed afterwards and the squad keeps its 990 |
| 1304 | button, squad with commander | both out unhurt and together again, button grey, they board again (tick 1368) |
| 1540 | destroyed, squad with commander | wounded once: 1080 -> 648 and 525 -> 315, together again |

**For buildings (Avatars 3).** `Transports.Reach` (distance), `PutIn` and `LetOut` know nothing of vehicles, and a `MoveCommand` with a target
walks to a building just as well. What a building needs of its own: `Follow` accepts only units with `"transport"` as a goal.

**Not proven in this step:** loading a saved game with passengers aboard, more than one squad in a transport, a slot with a real reserve (all three:
step 2 below); a computer player with the pack (its squads never board, by rule in the code).

**Runs** (`out/runs/`, not in the repository). With the first version, plugin `181bab96...` (sha256 of the DLL): `tr1-05` all steps and
pictures (none of its unloadings fell on a tick that divides by 4), `tr1-04` the same without the last one, `tr1-replay2` the first replay, which
has the fault above on both sides and so still compared as the same. With the fix, plugin `e8865047...`: `tr1-06` the table above, `tr1-replay3` the replay again, with the
seed of `tr1-replay2`: the button at tick 524, destroyed by Orks at tick 1324 as before, now wounded once (990 -> 594), 2401 of 2401 ticks the same.

## Result of step 2: the reserve filter

On the Inquisition (Space Marine rules: drop pods, and the Teleportarium as Thunderhawk relay). The pack itself has no transports yet; the test makes its
Land Raider (2 squads) and Razorback (1) carriers in a copy. Test: `WHAT=reserve` and `WHAT=ai tools/transport_test.sh ../dow4-inquisition <out dir>`.

![Reserve bar and unit bar, without the filter and with it](img/transports-reserve.jpg)

| Question | Seen [game] |
|---|---|
| Reserve bar | one squad sent into the Teleportarium, one or two squads in the Land Raider: the bar holds the first only, the number stays 0 of 5. `OldPassengers=true` (the plugin as it was) shows the passengers there too, and they never leave: out and in again, and a squad stands there twice |
| The real reserve goes on | the squad is sent for out of the Teleportarium and goes in again while the two others sit in the Land Raider |
| Who is inside | the card stays in the unit bar, grey, and is normal again after getting out. A commander who is with the squad has no card, as outside |
| Click on a grey card | selects the transport, so that "Unload" is at hand. A squad inside cannot be selected; it stays inside when an order reaches it all the same |
| Computer player | slot 3 with two squads in its Land Raider, put there by the test, and squads in its real reserve: in 17 of 17 changes of its list of squads to send there is no passenger, while it sent the real ones by drop pod, seven times. The passengers were still inside at the end, 11,000 ticks later |
| Two squads, one with a commander | board, get out unhurt, are thrown out with 60 % of their health (1610 -> 966, 2640 -> 1584, commander 2000 -> 1200), commander and squad together again |
| Save and load | Inquisition (two squads, a commander, one squad in the Teleportarium) and Guard (squad with commander, twice in a row): everybody is still inside, the card is grey, "Unload" and destruction work as before |

**How.** The view keeps its own list of the slot's reservists, and the reserve bar and its number are read from it. The plugin does not pass a passenger on to that list
(`ReserveSystemActor.HandleReservistDeployableMessage`); taking him out later would not do, because the game strikes one off only when it sends him.
The computer player's side needed no filter: `FillDeployableReservists` takes only records that use a reserve place, and a passenger's does not [code, and
seen above]. `DeployPlanner.Plan` is built into its caller, a hook on it is never called; the test's log hangs on `ChooseDeployAction`.

**Two faults found on the way, both repaired:**

- A passenger was stored without an entrance (-1). A squad that enters the reserve with a time to get ready shares its clock with whoever is in there with the same
  entrance, so a passenger could have become "not ready", and nobody not ready can be let out [code, not seen]. Passengers have an entrance number of their own now (-2).
- A squad that boarded stayed selected, and its rings stayed on the ground where it got in.

Without the filter the loaded game never came back in the one run that tried (`tr2-old`); why was not looked into.

**Not proven:** a double click on a grey card is meant to move the camera to the transport; in the test it moved for no card, not for one outside either. The new
code was not replayed from its commands (`tools/determinism.sh`): `ai` belonged to the release tests. What changed in the simulation is the entrance number; the rest is
display. No online match. Necron rules: same code, no pack uses them.

At 5x speed the game itself can miss a change of the reserve bar (it is announced for one tick only, and a frame may skip that tick): in `tr2-r3` the squad in
the Teleportarium appeared late. At normal speed every tick has its frame.

**Runs** (`out/runs/`, on `mars` through `tools/box_away.sh`), first digits of the plugin's sha256: `tr2-r4` reserve, all steps and pictures, `49575569` = the
committed code; `tr2-ai3` computer player, `243232d2` (before the repair of the rings); `tr2-save1` Guard save and load, `53e74d90`; `tr2-old` the plugin without the filter.

## Result of step 3: every built hull

Tables of eleven packs (the Guard had its entry), and `plugin/StockTransports.cs` for the game's own two factions.
Test: `WHAT=hulls | stock | stockork | stockoff tools/transport_test.sh`, orders from `tools/transport_orders.py`.

![Repulsor Executioner and Gunwagon: switch off, empty, full](img/transports-stock.jpg)

**Every hull was filled to its last place in a match, the next squad was turned away, and everybody got out unhurt [game]:**

| Faction | Hull (squads) | Filled by | Run |
|---|---|---|---|
| Space Marines (stock) | Repulsor Executioner (1), with either gun | orders, first the click itself | `tr3-spm5` |
| Orks (stock) | Gunwagon (2), with either gun | orders, first the click itself | `tr3-ork5` |
| Eldar | Wave Serpent (2), Falcon (1) | orders | `tr3-hulls1` |
| Adeptus Custodes | Coronus (2) | test | `tr3-hulls1` |
| Dark Eldar | Raider (1) | test | `tr3-hulls1` |
| Votann | Hekaton (2), Sagitaur with either gun (1) | orders | `tr3-hulls2` |
| Chaos | Land Raider (2) | test | `tr3-hulls2` |
| Imperial Guard | Chimera (1) | test (orders in step 1) | `tr3-hulls2` |
| Sisters | Immolator (1) | orders | `tr3-hulls3` |
| World Eaters | Land Raider (2) | test | `tr3-hulls3` |
| Death Guard | Land Raider (2) | orders | `tr3-hulls4` |
| Thousand Sons | Land Raider (2) | test | `tr3-hulls4` |
| Inquisition | Land Raider (2), Razorback (1) | orders | `tr3-hulls5` |
| Emperor's Children | Land Raider (2) | test | `tr3-hulls5` |

"Orders" = slot 1 is a person's slot: the squads walk over by a move order and come out by the button. "Test" = another slot of the same match, the squads put
in and let out by the test (`stow`, `unstow`): the same code from there on, and the hull has to have room and squads that may board.

**An upgrade that makes another unit of the hull.** The entity stays, and with it whoever is inside. When the new unit carries too, they stay in (Repulsor Executioner,
Gunwagon). A Falcon that becomes a Fire Prism, an Immolator an Exorcist, a Razorback a Predator has no room any more: everybody gets out unhurt. [game, all five]

**Who stays outside.** The game tags nearly everything that is not a tank or a walker as infantry, a Daemon Prince, Bloodcrushers and the squig rider too. So besides bikes,
cavalry and beasts `"boards": false` stands on commanders who are no man on foot: Avatar of Khaine, Angron, Mortarion, Magnus, Fulgrim, the World Eaters'
Daemon Prince, the Lord of Change, the Shield-Captain on Dawneagle Jetbike, the Trailmaster. That follows the rule "infantry and commanders on foot"; one word in a
pack's `units.json` changes it for each. Commanders of a man's size may board, the Lion, Abaddon and the Phoenix Lord among them. The Arco-flagellants may too: they walk.

**The stock factions.** `StockTransports` under `[General]`, on by default.

- The button's place is put into the simulation's list of upgrade slots of the game's own unit when a battle begins, and taken out before the next one. A
  map that lists a slot's upgrades (the skirmish maps do) needs it on that list too, or the place stays empty: seen in `tr3-spm2`.
- Skirmish only. Campaign, crusade and Last Stand are left alone, and so is an online match without packs, for which every client has to have the game's own data. [code]
- With a pack in an online match it counts, and has to be the same for everybody: the players' plugins compare it with the test settings.
- The plugin hooks nothing while no pack is installed, so it takes at least one.
- Switched off: no button, a squad sent to the tank stays outside (`tr3-off`).

**Saved games.** Full transports of both stock factions load with everybody inside. A game saved without transports (switch off, a pack without the entry) loads too:
its hulls have no button, and nobody gets into them, also not into one built after loading (`tr3-spm5`, end).

**Balance.** `battle.py pack <id>` of dow4-balance with the new tables: every pack exactly as before, because carrying is nothing the simulator fights with. No price changed.
The simulator knows the two new keys now.

**Replays** (`tools/determinism.sh`, `tr3-det5`, all systems compared) [game]:

- A person's stock Orks, played back from the recorded commands alone (step H, `STOCK1=1`): the Beast Boss alone climbs into the Gunwagon and gets out by the button, two
  squads board, enemies shoot the Gunwagon to pieces and the squads are thrown out with 60 % of their health: the same in 3201 of 3201 ticks. The one replay step 2 still owed.
- The change to the stock units leaves nothing behind (step B with the switch off; the replay puts everything in and takes it out again before the battle,
  `[Test] StockTransportsFirst`): the same in 2401 of 2401 ticks. The entry on the map's upgrade list is not part of that test.

**Not proven:** an online match. A click by hand: the tests send the right click through the game's own mouse mode, the button as its command.

**Runs** (`out/runs/`, not in the repository), first digits of the plugin's sha256: `tr3-spm5`, `tr3-ork5` and the replays `bc6bf552`; `tr3-hulls1` and `tr3-off` `7ae479c1`,
`tr3-hulls2` `4fe00a3a`, `tr3-hulls3` to `5` `eb0be1f3`: later builds differ from these in the stock factions' part and in log lines only.
After joining the day's other changes on `main` (teleporters, new squads on sale), one more match with the pushed code and tables: `tr3-final`, `434f5b1e`, Custodes by orders,
Inquisition in slot 3, same results.
In the `hulls` runs an empty hull dies with the unit beside it: the test kills with the game's `KillEntityWithDebugExplosion`.

## Result of step 4: Rhino and Devilfish

![The seven new hulls in the game, and the Chaos Rhino's panel](img/transports-hulls.jpg)

| Pack | Hull | Sold by | Price, time | Health, armour, speed | Gun |
|---|---|---|---|---|---|
| Chaos, World Eaters, Death Guard, Thousand Sons, Emperor's Children | Chaos Rhino | first vehicle building, without its upgrade | 280 / 20, 20 s | 3400, 7, 9.75 | combi-bolter |
| Sisters | Rhino | the same | 280 / 20, 20 s | 3400, 7, 9.75 | storm bolter |
| Tau | Devilfish | Fire Caste Barracks, no network level needed | 200 / 15, 20 s | 3150, 7, 9.6 | burst cannons |

All carry two squads, take 6 population and cost 8 % of their requisition a minute. The Rhino is a second unit made from the Gladiator, the Devilfish from the Skorpius,
each with the big gun silent. For comparison: the Gladiator has 6800 health, armour 9, speed 7.5, 12 population. The Rhinos have Smoke Launchers, as the packs' other tanks do.
Models: Ultimate Apocalypse, `chaos_rhino_codex` (tracks and death from `chaos_vindicator`: its own clips leave the tracks beside the hull), `rhino_tank`, `devil_fish_codex`.

**Seen in one match per pack** (`tools/hull_test.sh`, slot 1 a person's slot with scripted orders) [game]: the button in the build menu with card, name and price; the money taken;
the hull comes out with its own model, card, panel, weapon entry and voice; two squads board, a third finds no room; it drives off with them; the button lets both out with full health;
when it is destroyed both lose 40 % of their health. Films of the drive and a fight: Chaos, Sisters, Tau.

**New for pack makers:** `equipment` on an `extra` unit: its own name and picture for the weapon in the panel, which else shows the donor's.

**Who stays outside the Devilfish:** Crisis and Broadside Battlesuits, the Commander in his battlesuit, Krootox Riders, by the rule for walkers and cavalry. Kroot and Vespid may board.

**Balance** (`battle.py pack`, strength against all others for the same money): Chaos, Death Guard, Thousand Sons, Emperor's Children and Sisters as before, World Eaters +1 -> +2, Tau +3 -> +2;
chance alone is 1. The simulator does not know what carrying is worth. At 260 / 20 the Devilfish pulled Tau down to -1, so it costs 200 / 15.

**Not proven:** a click by hand (the tests give the button's command in code); a long match; an online match; the recorded-battle replay with these hulls.
(Until 2027-01-01) the computer player does not buy them: they stand in no list of the packs' `pack/ai.json`. For that each needs a list of its own under `lists` with the pack's own id
(`unit_csm_rhino`, `unit_wea_rhino`, `unit_dgu_rhino`, `unit_tso_rhino`, `unit_emc_rhino`, `unit_sob_rhino`, `unit_tau_devilfish`) and a weight in `phases`; there is no use in it before computer
players load squads. On the Chaos Rhino the tracks do not turn: the model has no clip for driving, like the packs' other Chaos tanks.

**After the owner's yes (2026-12-31, "yes to all": models, prices, the Devilfish from the start, who stays outside), on the merged build** [game]: `SAVE=1 tools/hull_test.sh` for the Sisters'
Rhino and the Devilfish. The game was saved with both squads aboard and loaded: the same two squads are inside, their cards grey in the unit bar, a third still finds no room, the hull drives
with them, lets both out with full health, takes them in again and throws them out when it is destroyed; then another hull was bought in the loaded game. The Tau passengers lost 40 %, the
Sisters' 36 %, because a Celestian Squad stood beside them, whose aura takes 10 % off all damage. Their colour files were made afresh with the
repaired `pack_paint.py`; the World Eaters' Rhino seen in Iron Warriors (grey, no teal) and Alpha Legion. The five Chaos packs were not played again on the merged build with their whole script.

**Runs** (`out/runs/`): `rhino3-csm`, `-wea`, `-dgu`, `-tso`, `-emc`, `-sob`, `devilfish3-tau`, all on plugin `0c887f97`; the films of the Rhinos are from `rhino2-csm` and `rhino2-sob` (`60526a80`),
where the panel still lacked the weapon entry. After the runs only the first line of the hulls' description was shortened ("Carries two squads").
Merged build: `hull5-sob`, `hull5-tau`, `hull5-wea-colours`, plugin `a236be6f`, no plugin faults.

## Result of step 5: the computer player

2027-01-01, for 0.9.0. Code: `plugin/TransportsAi.cs`. Works for every slot whose units can carry, with or without an `ai.json`, and for the game's own Space Marines and Orks while
`StockTransports` is on.

**What it does.** A carrier at the base takes the nearest squads that may ride, up to its room, waits at most 12 s for one more that is being made, and drives to the enemy nearest to the
slot's own squads in the field. Everybody gets out as soon as an enemy (unit or building) is within 40 m, the carrier is below 40 % health, it has not got on for 6 s, or the drive has
lasted 150 s. After that carrier and squads are ordinary units again, and that carrier rests for 30 s.

**How** [code]. Units on a trip are taken out of the list the game's plan is made from (`SkirmishAIPlanner.FindAvailableUnits`). Squads board through the same code as a person's. The Unload
button stays grey for a computer player, so that the game's own use of abilities does not throw squads out anywhere.

**My readings of the rules, easy to change:**

- "Fresh" = at least 90 % health, in no fight, within 70 m of a carrier that stands at the base. So a squad that came back and was made up again may ride too, not only a new one.
- A new carrier waits up to 45 s (60 s when a squad is being made). Medium buys about one squad a minute and sends it off at once: without the wait, two Devilfish bought in a 12-minute
  match made no trip at all (`tr5-drive7`), with it three carriers made five (`tr5-drive9`).
- Squads that build, or take a point, are left alone, and so are Gretchin and Datasmiths. No trip when the enemy is nearer than 100 m.

**The new hulls are bought**: a list and a weight for the six Rhinos (from the late mid game on) and the Devilfish (from the early mid game on) in `pack/ai.json`. Share of fights won in the
simulator (`plan_fights.py --n 100 --plans own`, error 1), before -> after. It does not know what carrying is worth:

| | CSM | WEA | DGU | TSO | EMC | SOB | TAU |
|---|---|---|---|---|---|---|---|
| medium | 49 -> 49 | 57 -> 56 | 57 -> 57 | 57 -> 57 | 54 -> 53 | 58 -> 58 | 48 -> 48 |
| hard | 47 -> 47 | 48 -> 48 | 53 -> 53 | 44 -> 44 | 51 -> 50 | 48 -> 47 | 40 -> 41 |
| insane | 54 -> 52 | 58 -> 56 | 58 -> 58 | 56 -> 54 | 58 -> 59 | 56 -> 55 | 43 -> 42 |

**Seen in matches** [game], `tools/transport_orders.py trips <run>`; no plugin faults in any of them. "Staged" = the test put a hull and two squads into each base three times; the
computer player did the rest by itself.

| Run, build | Who | Trips, squads let out, metres to the nearest enemy then |
|---|---|---|
| `tr5-drive9` `bcddb6e7`, not staged, 13 min | Thousand Sons Medium; Tau Hard | 3 trips, 5 squads, 37 to 39 m; 2 trips, 4 squads, 39 m |
| `tr5-drive10` `bcddb6e7`, not staged, 18 min | Eldar Hard; the game's own Orks Hard | 5 trips, 6 squads, 37 to 40 m; 1 trip, 2 squads, 39 m. Death Guard and the Guard bought or used none |
| `tr5-drive6` `5f863601`, staged | Emperor's Children, Guard, stock Space Marines, Dark Eldar, stock Orks, Very Hard | 15 trips, 20 squads, 38 to 40 m: all three donors and both stock factions in one match |
| `tr5-drive5` `c0220d00`, staged, `StockTransports=false` | Sisters, Guard, Dark Eldar, all Medium | 8 trips, 10 squads. The stock Space Marines and Orks: none, as the switch says |
| `tr5-drive3` `eafa077f`, staged | Guard on Easy | three Chimeras with squads beside them, no trip: below Medium they stay tanks |
| `tr5-drive8` `bcddb6e7`, staged, two carriers hurt to 35 % on the way | Chaos Rhino, Devilfish | everybody out in the look at which it was seen, 235 and 167 m before the enemy. Also one carrier that did not get on for 6 s: out at 62 m |
| `tr5-drive4` `c0220d00`, staged, saved and loaded on the way | Chaos, Tau, stock Space Marines | three full carriers in the loaded game drove on and let their squads out |
| `tr5-final` `b9732558`, staged, the merged build | Chaos, Tau, Dark Eldar, stock Space Marines and Orks, Very Hard | 15 trips, 22 squads, 33 to 40 m |

Nobody was left inside: at the end of the ten matches with this code (`tr5-drive2` to `-drive10`, `tr5-final`) no squad sat in a carrier, except in `tr5-drive8`, which ended while one was 101 s into its drive, moving.

**Replay** (`STEPS=H tools/determinism.sh`, `tr5-det6`, build `b9732558`): a battle in which computer players of Tau and Chaos each load two squads, drive and let them out, played again
from its recorded commands: the same in 2801 of 2801 ticks, the trips too.

**A squad whose path ends short of its transport** (from the altars' fault, #3). Tested first with the old code: 16 squads of four sizes, set down on all sides, one order each
(`WHAT=near`): all 16 got in, so the fault was **not reproduced** for transports. The altars' cure is in all the same (a squad that has arrived gets in from up to 12 m, before 5 m),
because computer players board through that path; no run has needed it. 16 of 16 with the new code too, and `WHAT=hold` and `WHAT=holdgone` of step 6 give the same as before (`tr5-near1`, `tr5-hold1`, `tr5-holdgone`; old code `tr5-near0b`).
`[Test] OldBoarding=true` = the old rule.

**Not proven:** whether a computer player wins more, or less, with it (the simulator cannot say, and no series of matches was played); an online match; how it looks on the screen
(read from the logs only).

Test: `WHAT=drive [STAGE=1] [LEVELS="4 4 1 2 4 4"] [LOADAT=tick] OTHERS="<repo> ..." tools/transport_test.sh <pack> <out dir> [AiTransports=false] [General.StockTransports=false]`.

## Result of step 6: a hull holds still

The owner, 2027-01-01: transports often drive away when a unit is ordered to board. Most of that was the click, repaired in [sisters-feedback.md](sisters-feedback.md#6-the-click); this is the rest. For 0.9.0.

**Cause** [code, game]. When a unit has nearly reached the goal of its walk, the game clears the place: it collects the idle units standing there and orders them aside
(`UnitSystem.ResolvePathTargetCluster`, `AddOverlappingClusterUnits`). It spares the walker's attack target, not the unit it walks to. So a squad sent to the spot of a hull sent the hull
away, although another squad was on its way to board it.

**Now** the plugin tells the game to spare a hull that somebody has the order to board (`Transports.HoldStill`). The game can spare one unit at a time. Further wanted hulls beside it come off its
list afterwards, and the answer "found somebody new", on which the game asks again, is given afresh, so that it comes to an end (`HoldTheOthers`). That second part was not in the approved
proposal: with the first alone, the second of two hulls side by side still left, 13.6 m (`hold-new-csm`). A hull that nobody is to board makes way as in the stock game. `[Test] HullsHold=false` = as up to 0.8.0.

![Above as up to 0.8.0, below now](img/transports-hold.jpg)

Test: `WHAT=hold tools/transport_test.sh <pack> <out dir> [HullsHold=false]`. A squad boards from 30 m; half a second later others, 12 to 16 m away, are sent to the hull's own place.
How far the hull had moved when the squad got in, last line: where it came to rest [game]:

| | Chaos Rhino, before | now | Dark Eldar Raider, before | now |
|---|---|---|---|---|
| a squad gets in from right beside it, on each of the four ticks between two looks of the plugin | 0.0 | 0.0 | 0.0 | 0.0 |
| one other squad sent there | 13.1 m | 0.0 | 14.9 m | 0.0 |
| two others, from two sides | 11.4 m | 0.0 | 18.3 m | 0.0 |
| two hulls side by side, a squad for each, a third one sent between them | 14.6 and 14.1 m | 0.0 and 0.0 | 10.9 and 6.6 m | 0.0 and 0.0 |
| two squads sent there, nobody boards: it makes way | 12.3 m | 14.3 m | 19.0 m | 11.3 m |

**Replay**, first version (`STEPS=H tools/determinism.sh`, a person's Dark Eldar; one hull, then two hulls side by side, held while other squads were sent there): the same in 2401 of 2401 ticks. As it is now, with a squad told to
stop and a squad shot dead by three Gorkanauts on its way as well: the same in 2881 of 2881 ticks (`hold4-det`).

**When the squad does not arrive** the hull is let go again. The first version forgot that for a squad that was killed on its way: nobody struck it off the list, and the hull stayed held for
the rest of the battle (found in the review, seen in `hold3-old-ork`). Now a squad comes off the list at the next look, every 4th tick, when it is dead, in the reserve, or stands still more than 5 m away, and when
the hull is destroyed (`Transports.Forget`, `Follow`). Test: `WHAT=holdgone tools/transport_test.sh <any pack> <out dir>`, the game's own Orks with a Gunwagon; a squad of ten Choppa Boyz has the order to board from
30 m, ten Shoota Boyz and the Meganobz are sent to the wagon's place. How far the wagon went [game]:

| | first version | now |
|---|---|---|
| the squad boards | 0.0 | 0.0 |
| it is told to stop half way, then the others are sent | 18.7 m | 18.7 m |
| it is killed half way, then the others are sent | **0.0, still held when the run ended, 11 s later** | 18.4 m |

A stop was noticed by the first version too, on each of the four ticks between two looks.

**What stays as it is:** once the squad is inside, the hull makes way again, with the squad in it. When others are sent to the hull's place first and the order to board comes after that, the
hull is already leaving; the squad follows and gets in where it stops (`hold-new-csm`, orders one tick apart).

**Not proven:** an online match; the same by hand with a mouse (the scripted orders are the commands a click gives); packs on Mechanicus rules, which go through the same code. The Dark Eldar
squads in the table have 8 models, not ten; squads of ten are the Orks' in the second table. Read in the code, not seen in a match: a squad that goes into the reserve on its way, a hull that is destroyed
while a squad walks to it, and a walk that ends too far off because there is no way through.

**Runs** (`out/runs/`), first digits of the plugin's sha256: `hold2-old-csm`, `hold2-new-csm`, `hold2-old-dke`, `hold2-new-dke` `6529b392`; `hold-det` `f1c7fbb6`, which differs from it in
when the log names a held hull again and in another change on `main` (`SyncMoves.cs`). First version, without the second part: `hold-old-*`, `hold-new-*` `9fedd4e2`.
As it is now: `hold4-new-ork`, `hold4-det` `3ed919c3` = commit `d288e75`, on `main` as `cbbb02c` with the same plugin files; `hold3-old-ork` `b2891f4a`, the first version with the test's `stop` order added.
