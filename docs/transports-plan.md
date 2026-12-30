# Transports: plan, step 1 done

**Held back for the release after next (the owner, 2026-12-30), all transports together.** The Chimera's entry is out of the Guard pack since dow4-guard `8e67fb9`;
`git revert 8e67fb9` there brings it back. `tools/transport_test.sh` needs a pack copy with it.

Written 2026-12-29 from the game's code (Game Patch 2), DoW4 ModKit 0.5.0 (decompiled, read only) and the pack tables.
**The Imperial Guard Chimera carries a squad since 2026-12-30: [result of step 1](#result-of-step-1-the-guard-chimera).** Everything
else here is still a plan. Marks: **[code]** read in the dump, **[inferred]** concluded from it, **[page]** another mod's own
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

## Rules, decided by the owner

Approved 2026-12-30, with the numbers in "Who gets what".

- Right click on a transport with infantry selected: they walk to it and board. An unload button on the transport.
- Room is counted in squads, elite squads take one place like any other. Infantry and commanders on foot; no vehicles, walkers, bikes or cavalry.
- One Unload button lets everybody out at once.
- A carried squad's card stays in the unit bar, greyed out; if the game does not allow that, a number on the button. [not checked]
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
- [ ] **Reserve filter, on one SpaceMarine-donor pack.** Done when a passenger is missing from the reserve bar while another
      squad sits in the real reserve, and the AI's `DeployPlanner` leaves passengers alone.
- [ ] **Pack tables.** `"transport": {"squads": N}` in `units.json` for every built hull in the table above.
- [ ] **Stock Repulsor Executioner and Gunwagon**, with the switch.
- [ ] **Save and load** with passengers aboard.
- [ ] **Balance.** Prices stay (decided 2026-12-30); simulator run for the new hulls only.
- [ ] **New art:** Devilfish, then Rhinos: model, card, build option (`extra` / `offers`, on branch `guard`).
- [ ] **Computer player** loads and unloads squads: a proposal first, after all hulls carry.
- [ ] **READMEs.** Each pack's unit table (Guard: done).
- [ ] **Show who is inside.** While a squad is carried its card is gone from the unit bar; only the lit button says that somebody is in.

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

**Not proven:** loading a saved game with passengers aboard (the plugin reads them back from the mark in the reserve, never tried); a computer
player with the pack (its squads never board, by rule in the code); more than one squad in a transport; a slot with a real reserve.

**Runs** (`out/runs/`, not in the repository). With the first version, plugin `181bab96...` (sha256 of the DLL): `tr1-05` all steps and
pictures (none of its unloadings fell on a tick that divides by 4), `tr1-04` the same without the last one, `tr1-replay2` the first replay, which
has the fault above on both sides and so still compared as the same. With the fix, plugin `e8865047...`: `tr1-06` the table above, `tr1-replay3` the replay again, with the
seed of `tr1-replay2`: the button at tick 524, destroyed by Orks at tick 1324 as before, now wounded once (990 -> 594), 2401 of 2401 ticks the same.
