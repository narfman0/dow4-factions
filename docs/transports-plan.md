# Transports: plan (not started)

Written 2026-12-29 from the game's code (Game Patch 2), DoW4 ModKit 0.5.0 (decompiled, read only) and the pack tables.
**Nothing here has run in the game yet.** Marks: **[code]** read in the dump, **[inferred]** concluded from it,
**[page]** another mod's own description.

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

## Rules proposed

- Right click on a transport with infantry selected: they walk to it and board. An unload button on the transport.
- Room is counted in squads. Infantry and commanders on foot; no vehicles, walkers, bikes or cavalry.
- Nobody shoots from inside.
- A destroyed transport throws its squads out hurt. (The game kills the occupants of a destroyed relay.)
- Orders go through the game's command stream (`EnterStructureCommand`), so they stay usable for multiplayer.
- The computer player keeps using these units as tanks; it will not load them.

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

Existing hulls keep their guns, so carrying is a gift: price or toughness has to be looked at with the simulator.

## To do, in this order

- [ ] **Owner's go-ahead**, and his word on the two stock factions. Proposed: include them, with a config switch to turn it
      off, because that changes the base factions and not only our packs.
- [ ] **Mechanism, on the Imperial Guard Chimera.** Guard is on the AdeptusMechanicus donor, which has no reserve. Done when a
      run shows: squad walks over and boards, transport drives off, squad unloads, a loaded transport dies and throws it out.
- [ ] **Reserve filter, on one SpaceMarine-donor pack.** Done when a passenger is missing from the reserve bar while another
      squad sits in the real reserve, and the AI's `DeployPlanner` leaves passengers alone.
- [ ] **Pack tables.** `"transport": {"squads": N}` in `units.json` for every built hull in the table above.
- [ ] **Stock Repulsor Executioner and Gunwagon**, with the switch.
- [ ] **Save and load** with passengers aboard.
- [ ] **Balance.** Simulator run for every hull that can now carry; adjust price or toughness.
- [ ] **New art:** Devilfish, then Rhinos: model, card, build option (`extra` / `offers`, on branch `guard`).
- [ ] **READMEs.** Each pack's unit table; the Guard README says today that the Chimera carries nobody.

## Unknown until it runs

A squad with a commander attached (ModKit refuses it); how the unload button is made (a cloned ability is the first try);
whether the "unit ready to deploy" voice line plays on boarding; loading a saved game with passengers aboard.
