# How a pack's vehicles die

Until 0.5.0 a walker or tank of a pack stood in its idle clip after its death, for 2 to 16 seconds, until the wreck of the donor vehicle under
it blew up. Then it was gone, and the donor's wreck lay there. Found on the avatar placeholder ([avatars-plan.md](avatars-plan.md)); it was
the same for **every** vehicle of all three donors. Now a pack's vehicle plays its `die` clip the moment it dies, and its body is the only one.

## Which donor vehicles keep their entity after death: all of them

The game removes a dead soldier at once. A dead vehicle leaves its unit at once too, but its own entity and object stay for the wreck
animation, and only when that is over they go. Measured in run `vd-7` (seconds from the death to the end of the entity):

| Donor | Vehicle | Seconds |
|---|---|---|
| Space Marines | Redemptor Dreadnought (`dreadnoughtrdm_*`) | 11 |
| | Invictor (`invictor_*`) | 10 |
| | Gladiator (`gladiator_*`) | 10 |
| | Repulsor Executioner (`repulsorexec_*`) | 7 |
| | Outriders (`outrider_standard`) | 2 |
| Orks | Deff Dread (`deffdread_*`) | 6 |
| | Gorkanaut (`gorkanaut_megashoota`) | 11 |
| | Gunwagon (`gunwagon_*`) | 7 |
| | Deffkopta (`deffkopta_rokkit`) | 7 |
| | Squighog (`squighogboy_standard`) | 5 |
| Mechanicus | Dunecrawler, two guns / beamer (`dunecrawler_*`) | 7.5 / 6 |
| | Ironstrider (`ironstrider_*`) | 6 |
| | Kastelan (`kastelan_*`) | 4 |
| | Knight Castellan (`knightcastellan_standard`) | 16 |
| | Skorpius (`skorpius_*`) | 6 |
| all three | commanders who are vehicles in the data (Terminator captain, warboss, Skitarii marshal) | 5 |

So the Tyranids' Ravener, noted as "fine" before, had the same fault: his donor's entity stays 5 s as well.

## Pack units on these vehicles

From `tools/vehicle_deaths.py --md <pack repos>`, 2026-12-30, for the packs as built on this machine. "Stays upright" = the clip ends with the
model about as high as it stood: right for a tank, a slump for the Chaos dreadnought. "Lifted to the floor" = the clip ends under the ground
(flyers); the plugin lifts it. "Tips over" = the model has no `die` clip; the plugin lets it drop and lean over.

| Donor | Vehicle | Models |
|---|---|---|
| SpaceMarine | `dreadnoughtrdm_onsgatling` | csm dreadnought (stays upright), wea dreadnought (stays upright), dgu dreadnought (stays upright), emc dreadnought (stays upright), tso dreadnought (stays upright), cus achillus, vot steeljack, eld wraithlord, inq dreadnought, sob penitent_engine |
| SpaceMarine | `dreadnoughtrdm_plasmainci` | csm dreadnought (stays upright), wea dreadnought (stays upright), dgu dreadnought (stays upright), emc dreadnought (stays upright), tso dreadnought (stays upright), cus achillus, vot steeljack, eld wraithlord_dcannon, inq dreadnought, sob penitent_engine |
| SpaceMarine | `invictor_incendium` | csm defiler, wea slaughterer, dgu plague_hulk, emc seducer, tso deceiver (stays upright), cus telemon, vot steeljack_gauntlet, eld war_walker, inq dreadknight, sob penitent_engine |
| SpaceMarine | `invictor_twinautocannon` | csm defiler, wea slaughterer, dgu plague_hulk, emc seducer, tso deceiver (stays upright), cus telemon, vot steeljack_gauntlet, eld war_walker_lance, inq dreadknight, sob penitent_engine |
| SpaceMarine | `gladiator_reaper` | csm predator (stays upright), wea predator (stays upright), dgu predator (stays upright), emc predator (stays upright), tso predator (stays upright), cus pallas, vot sagitaur (stays upright), eld falcon, inq razorback (stays upright), sob immolator (stays upright) |
| SpaceMarine | `gladiator_valiant` | csm vindicator, wea vindicator, dgu vindicator, emc vindicator, tso vindicator, cus caladius, vot sagitaur_beamer (stays upright), eld fire_prism, inq predator (stays upright), sob exorcist (stays upright) |
| SpaceMarine | `repulsorexec_plasmainci` | csm land_raider, wea land_raider, dgu land_raider, emc land_raider, tso land_raider, cus coronus (stays upright), vot hekaton (stays upright), eld wave_serpent, inq land_raider, sob incarcerator (stays upright) |
| SpaceMarine | `repulsorexec_lasdestroyer` | csm land_raider, wea land_raider, dgu land_raider, emc land_raider, tso land_raider, cus coronus (stays upright), vot hekaton (stays upright), eld wave_serpent_lance, inq land_raider, sob incarcerator (stays upright) |
| SpaceMarine | `outrider_standard` | csm biker (stays upright), wea juggernaut (lifted to the floor), dgu drone (lifted to the floor), emc fiend, tso disc_herald (lifted to the floor), cus praetor, vot pioneer, eld jetbike, inq land_speeder (no clip, tips over), sob arcoflagellant |
| Ork | `deffdread_bigshoota`, `deffdread_megablasta`, `deffdread_skorcha`, `deffdread_rokkit` | dae soul_grinder (stays upright), dke talos, tyr carnifex |
| Ork | `deffdread_melee` | dae soul_grinder (stays upright), dke talos, tyr carnifex_claws |
| Ork | `gorkanaut_megashoota` | dae brass_scorpion, dke dais, tyr trygon |
| Ork | `gunwagon_kannon`, `gunwagon_killkannon`, `gunwagon_zzapgun` | dae slaughterer, dke raider, tyr biovore |
| Ork | `deffkopta_rokkit` | dae blight_drone (lifted to the floor), dke hellion, tyr gargoyle_tm05 (lifted to the floor) |
| Ork | `squighogboy_standard` | dae fiend, dke reaver, tyr ravener |
| AdeptusMechanicus | `dunecrawler_eradicbeamer` | tau sky_ray, gua leman_russ (stays upright) |
| AdeptusMechanicus | `dunecrawler_daedalus` | tau sky_ray, gua hydra (stays upright) |
| AdeptusMechanicus | `dunecrawler_neutronlaser` | tau sky_ray, gua leman_russ_vanquisher (stays upright) |
| AdeptusMechanicus | `ironstrider_cognisauto` | tau piranha |
| AdeptusMechanicus | `ironstrider_cognislas` | tau piranha_fusion |
| AdeptusMechanicus | `kastelan_incencomb` | tau crisis_suit_flamer |
| AdeptusMechanicus | `kastelan_hvyphosphor` | tau crisis_suit |
| AdeptusMechanicus | `knightcastellan_standard` | tau riptide, gua baneblade (stays upright) |
| AdeptusMechanicus | `skorpius_belleroscannon` | tau hammerhead, gua basilisk (stays upright) |
| AdeptusMechanicus | `skorpius_ferrumitecannon` | tau hammerhead_ion |

## What the plugin does

`plugin/Overlay.cs`, "vehicles: the entity outlives the death". Only what is drawn changes, nothing in the simulation.

- **The moment of death:** the game calls `VehicleVisualPuppet.StartDestruction`. The plugin takes its model off the donor there and lets it
  play its `die` clip where it stood. The donor stays hidden while its own wreck animation runs; fire and explosions stay.
- **The donor's remains:** with the explosion the game puts a wreck of the donor on the field (`<donor>_destruction_set`). It is a real
  destructible: an obstacle until something destroys it. It is not drawn; our body lies there for as long as it exists and sinks into the
  ground about 2 s after it is destroyed.
- **Which wreck is whose:** within 8 m of the fallen model, while its donor's entity still exists, one destruction set per vehicle, of the pack's
  donor. Wrecks of stock vehicles beside it stay.
- The game draws such wrecks through its own entity renderer, so `Renderer.forceRenderingOff` does nothing to them. The switch is
  `ArmyPainterDestructible.SetVisibility`.
- `[Test] VehicleDeaths = false` brings the old behaviour back, to compare.

## Evidence

![Five deaths: the Chaos dreadnought before the change, then dreadnought, wraithlord, soul grinder and Riptide after it](img/vehicle-deaths.jpg)

Run `vd-7` (`out/runs/` on `ai`, DLL sha256 `f6393a43`, the code of the commit that added this page; films in its `deaths/` folder):

- 55 vehicles and commanders died; the 49 of a pack fell at once. The other six are the "before" scene and five stock Ork vehicles.
- Seen in the films, under enemy fire: Chaos dreadnought and predator, Eldar wraithlord and Inquisition land speeders (Space Marine rules);
  Daemons soul grinder and blight drones, Tyranid carnifex (Ork rules); Tau crisis suits and Riptide, Guard Leman Russ (Mechanicus rules).
  One body each, before and after the explosion. When the test destroyed the remains, the body went too.
- Soldiers (Chaos Marines, Bloodletters) die as before. So does a commander: the Chaos lord falls and stays down.
- A Chaos dreadnought died among stock Ork vehicles 16 m away: the wrecks of the Gunwagon and the Deffkoptas were drawn.

Run `vd-8-match`, same DLL: an ordinary AI match with Chaos, won, no plugin fault. Nine stock Squighogs died in it, but no vehicle of the
pack, so it shows only that nothing breaks. `vd-1` to `vd-6` are the steps on the way; up to `vd-5diag` the donor's wreck was still drawn
beside ours.

To repeat: `tools/death_test.sh <out dir>` (one launch, about 10 minutes at normal speed), then `tools/death_sheet.py <out dir>` for one page and one
film per scene. In the first 15 scenes four squads of Ork Shootas (once a warboss and a Deff Dread) shoot the unit dead; its health is
lowered to 4 % before, so that it does not take minutes. In the other scenes up to four units are killed by order, for the times.

## Not proven, or open

- Every vehicle type of the three donors was killed, but with the models of the Chaos, Eldar, Inquisition, Daemons, Tyranids, Tau and Guard packs
  only, and not yet in an ordinary match. The other packs go through the same code with their own clips.
- (Closed 2027-01-02) A vehicle that died where the camera did not look had no body of ours and left the donor's wreck. Now ours is laid down as soon as the place is seen: [swarm-performance.md](swarm-performance.md#the-look-is-gone).
- A saved and loaded battle: wrecks from before the save come back as the donor's (seen 2027-01-01 with three Blight Drones, `ns5-none` and, with the older behaviour, `ns6-noneold`).
- A stock vehicle of the same donor that dies within 8 m of ours in the same seconds may lose its wreck.
- The body of a big model does not cover the obstacle exactly: the donor's wreck may lie up to 6 m from where the vehicle stood.
- The Bloodthirster, a commander, stays upright when he is down: his 9 s clip sinks into the ground and is lifted. Not changed here.
