# Transports: plan, steps 1 and 2 done

**For 0.7.0 (the owner, 2026-12-31), all transports together.** 0.6.0 has none. The Chimera's entry was out of the Guard pack for that release
(dow4-guard `8e67fb9`) and is back on its `main` since 2026-12-31, so `tools/transport_test.sh` runs with the pack as it is.

Written 2026-12-29 from the game's code (Game Patch 2), DoW4 ModKit 0.5.0 (decompiled, read only) and the pack tables.
**The Imperial Guard Chimera carries a squad since 2026-12-30: [result of step 1](#result-of-step-1-the-guard-chimera). Slots with a real reserve and saved games
since 2026-12-31: [step 2](#result-of-step-2-the-reserve-filter).** Everything else here is still a plan. Marks: **[code]** read in the dump, **[inferred]** concluded from it, **[page]** another mod's own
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
- The computer player keeps using these units as tanks; it does not load them for now. The later task on the computer player as a whole (build orders, all units, abilities) covers it.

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
| Tau | Devilfish | 2 | to convert: `devil_fish_codex.whm` |
| Chaos and legions, Sisters | Rhino, a cheap second transport | 2 | to convert: `chaos_rhino_codex.whm`, `rhino_tank.whm` |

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
- [ ] **Pack tables.** `"transport": {"squads": N}` in `units.json` for every built hull in the table above.
- [ ] **Stock Repulsor Executioner and Gunwagon**, with the switch.
- [x] **Save and load** with passengers aboard (2026-12-31, Guard and Inquisition, same section).
- [ ] **Balance.** Prices stay (decided 2026-12-30); simulator run for the new hulls only.
- [ ] **New art:** Devilfish, then Rhinos: model, card, build option (`extra` / `offers`, on branch `guard`).
- [ ] **Computer player** loads and unloads squads: a proposal first, after all hulls carry.
- [ ] **READMEs.** Each pack's unit table (Guard: done).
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

**Runs** (`out/runs/`, on `9900x` through `tools/box_away.sh`), first digits of the plugin's sha256: `tr2-r4` reserve, all steps and pictures, `49575569` = the
committed code; `tr2-ai3` computer player, `243232d2` (before the repair of the rings); `tr2-save1` Guard save and load, `53e74d90`; `tr2-old` the plugin without the filter.
