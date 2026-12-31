# Where the shots of the vehicles start

A pack's vehicle is one of the game's vehicles, not drawn, with our model over it. The game starts muzzle flash, shell, beam and rocket at bones of its own
vehicle, so they came out where ITS guns are: 3 to 4.5 m behind the end of the barrel on Vanquisher, Baneblade and Basilisk, up to 9 m beside it elsewhere.
Since 2026-12-31 they start at the end of our model's own barrel and go with it when the gun turns.

![Vanquisher, Baneblade and Basilisk firing](img/muzzles.jpg)

## How

`"muzzle"` in a model's entry of `pack/mapping.json`: the game's bone, the joint of our model that carries the barrel, and the barrel's end in the units of
the model file (as built, before any pose).

```json
"muzzle": { "eff_volcano_lance": ["bb_battlecannon", 0.4086, 3.356, 5.195] }
```

Nobody has to write these numbers. `tools/muzzles.json` says which gun of the game's vehicle stands for which joint, `tools/muzzles.py --write` finds the ends
in the model files and fills `mapping.json`; `--pictures <dir>` draws them, `--joints <pack>/<model>` helps to choose. After a model was built again, or when a
pack gets a new vehicle model: `--missing` names those without an entry, `--write` fills in the numbers again. Another height changes nothing, the numbers are in
the model's own units.

In the plugin (`plugin/Muzzle.cs`): a weapon looks up its bones once (`RangedVisualPuppetWeapon.InitEffectBones`) and keeps them in a list, `EffectBones`. For
every gun in the table the entry is swapped for a point of ours, which is put at the barrel's end each frame and looks where the game's bone looks. When the
model is taken off, the game's own bone goes back into the list.

Only drawing changes. Range, hits and damage come from the simulation, which has numbers of its own and never reads those bones.

## What was checked in matches

Plugin `650c9bdb59803f4a` (commit b765d65 before the rebase; what is on `main` differs from it only in `UnitFilm.cs`, a test tool), key `MuzzleCheck=true`: the log then says for every gun how far from the barrel's end its
flashes, shells and beams started. `StockMuzzles=true` switches the change off.

| Tank | Weapon | Off | On |
|---|---|---|---|
| Vanquisher | main gun | 3.64 m | 0.00 m |
| Baneblade | volcano lance / plasma decimator | 4.49 / 5.88 m | 0.00 m |
| Baneblade | side guns (four barrels) | 7.86 to 8.62 m | 0.00 m |
| Basilisk | main gun | 4.48 m | 0.00 m |

- Films of the three tanks, before and after: runs `muzzle-old-vanq`, `-bane`, `-basi` and `muzzle-vanq`, `-bane`, `-basi`; joined in `out/runs/muzzle-result/muzzles.mp4`.
- **A recorded match replays the same.** Recorded with the change off, replayed with it on: 5201 of 5201 ticks equal (325 s of play). Six kinds of Guard vehicles
  were spawned into it and sent into the fight; four of them (Baneblade, Basilisk, Leman Russ, Vanquisher) fired hundreds of shots, all 0.00 m off in the replay.
  Run `muzzle-det`, made with the `REC` and `REP` settings of `tools/determinism.sh`. Its line "NOT CARRIED OUT: attack-move" means that the tanks
  stopped to fight and did not reach the far end of the map.
- The other donors: Eldar on the Space Marine vehicles (Falcon, Fire Prism, Wave Serpent, Wraithlord, War Walker; run `muzzle-eld`) and
  Tyranids on the Ork ones (Biovore, winged Gargoyle; run `muzzle-tyr`), local stand-ins among them: 0.00 m on every gun that fired.
- With the finished tables of all packs and plugin `65201008375763fa`: Emperor's Children, six vehicles (both new Dreadnoughts, Predator, Vindicator, Land Raider,
  Seducer; run `muzzle-main`), 0.00 m on every gun that fired, no plugin fault.
- To repeat it for another vehicle: `tools/muzzle_test.sh`.

**Not seen in a match:** all other vehicles in the list. Their barrel ends were found in the model files and looked at in drawings, one by one; the code is the same.
Carnifex and Trygon were in the Tyranid run and were not found by the film.

## All vehicles

Metres between the place where a shot started and the end of the barrel it now starts from, from the model files, all guns aiming ahead. *Main gun* = the first
weapon of the game's vehicle; the others are its secondary guns, grenades and rockets. A vehicle of ours often has fewer guns than the game's: then several
share a barrel, and rockets of a tank without a launcher leave through its main gun. "Local stand-in" = models a player converts from games he owns
(`models/override/`); the numbers are in their own `.json` files, which no repo holds.

| Pack | Model | Main gun, before | Its other guns, before | All, after | |
|---|---|---|---|---|---|
| Imperial Guard | leman russ | 0.8 | 1.2 to 3.0 | 0 | `"use"` in units.json puts the Ferrumite Cannon tank under it |
| Imperial Guard | leman russ vanquisher | 3.8 | 1.2 to 4.4 | 0 | `"use"` in units.json puts the Ferrumite Cannon tank under it |
| Imperial Guard | baneblade | 6.5 | 4.3 to 12.2 | 0 |  |
| Imperial Guard | basilisk | 4.7 | 2.6 to 4.3 | 0 |  |
| Imperial Guard | hydra | 1.2 | 2.4 to 4.4 | 0 |  |
| Imperial Guard | chimera | 1.0 | - | 0 | `"use"` in units.json puts a Sentinel under it |
| Eldar | wave serpent | 6.8 | 3.4 to 7.3 | 0 |  |
| Eldar | wave serpent lance | 6.8 | 3.0 to 8.2 | 0 |  |
| Eldar | wraithlord | 4.9 | 2.9 to 4.8 | 0 |  |
| Eldar | wraithlord dcannon | 5.3 | 2.9 to 4.7 | 0 |  |
| Eldar | falcon | 2.3 | 2.0 to 4.1 | 0 |  |
| Eldar | fire prism | 2.9 | 2.6 to 4.2 | 0 |  |
| Eldar | war walker | 2.6 | 0.9 to 3.3 | 0 |  |
| Eldar | war walker lance | 3.8 | 0.3 to 3.9 | 0 |  |
| Eldar | jetbike | 0.8 | 1.0 to 1.7 | 0 |  |
| Eldar | warlock | 0.2 | 0.4 to 2.1 | 0 |  |
| Eldar | falcon, local stand-in | 3.2 | 3.0 to 4.6 | 0 |  |
| Eldar | fire prism, local stand-in | 3.6 | 3.4 to 4.7 | 0 |  |
| Eldar | wraithlord, local stand-in | 3.6 | 1.2 to 3.9 | 0 |  |
| Eldar | wraithlord dcannon, local stand-in | 4.8 | 1.6 to 4.4 | 0 |  |
| Dark Eldar | beastmaster | - | - | 0 |  |
| Dark Eldar | talos | 1.3 to 1.8 | - | 0 |  |
| Dark Eldar | raider | 4.0 to 9.3 | - | 0 |  |
| Dark Eldar | dais | 1.2 | 2.9 to 10.9 | 0 |  |
| Dark Eldar | hellion | 5.2 to 5.8 | 5.2 to 6.5 | 0 |  |
| Tau Empire | hammerhead | 0.9 | 1.4 to 3.1 | 0 |  |
| Tau Empire | hammerhead ion | 1.9 | 1.3 to 3.1 | 0 |  |
| Tau Empire | riptide | 3.2 | 1.6 to 9.5 | 0 |  |
| Tau Empire | crisis suit | 2.4 | 0.7 to 1.2 | 0 |  |
| Tau Empire | crisis suit flamer | 2.4 | 0.7 to 1.2 | 0 |  |
| Tau Empire | piranha | 2.5 | - | 0 |  |
| Tau Empire | piranha fusion | 2.5 | - | 0 |  |
| Tau Empire | sky ray | 4.0 | 2.1 to 4.8 | 0 |  |
| Tau Empire | hammerhead, local stand-in | 0.9 | 1.6 to 4.1 | 0 |  |
| Tau Empire | hammerhead ion, local stand-in | 0.9 | 1.2 to 4.1 | 0 |  |
| Tau Empire | riptide, local stand-in | 6.5 | 3.8 to 5.6 | 0 |  |
| Tau Empire | piranha, local stand-in | 2.9 | - | 0 |  |
| Tau Empire | piranha fusion, local stand-in | 2.7 | - | 0 |  |
| Sisters of Battle | incarcerator | 3.2 to 10.4 | - | 0 | no gun on it: over its bow |
| Sisters of Battle | penitent engine | 2.1 to 2.5 | 1.9 to 5.5 | 0 |  |
| Sisters of Battle | immolator | 3.4 | 3.2 to 3.5 | 0 |  |
| Sisters of Battle | arcoflagellant | 1.7 | 1.1 to 1.6 | 0 |  |
| Sisters of Battle | confessor | 0.9 | 0.7 to 1.5 | 0 |  |
| Sisters of Battle | exorcist | 4.6 to 6.9 | 4.6 to 6.9 | 0 | rockets: out of the organ pipes |
| Sisters of Battle | immolator, local stand-in | 3.9 | 3.7 to 4.8 | 0 |  |
| Sisters of Battle | exorcist, local stand-in | 4.4 to 6.8 | 4.4 to 6.8 | 0 | rockets: out of the organ pipes |
| Sisters of Battle | penitent engine, local stand-in | 1.6 to 1.8 | 1.5 to 4.9 | 0 |  |
| Inquisition | land raider | 8.1 | 1.6 to 10.9 | 0 |  |
| Inquisition | dreadnought | 1.3 | 1.0 to 3.1 | 0 |  |
| Inquisition | razorback | 2.8 | 2.8 to 4.7 | 0 |  |
| Inquisition | dreadknight | 1.6 | 1.3 to 4.7 | 0 |  |
| Inquisition | land speeder | 0.4 | 0.3 to 1.9 | 0 |  |
| Inquisition | chaplain | 1.1 | 1.5 to 2.6 | 0 |  |
| Inquisition | predator | 2.6 | 1.8 to 2.6 | 0 |  |
| Inquisition | dreadnought plasma | 1.5 | 1.5 to 3.1 | 0 |  |
| Inquisition | dreadknight incinerator | 1.7 | 1.3 to 4.6 | 0 |  |
| Chaos Space Marines | land raider | 8.1 | 2.0 to 10.7 | 0 |  |
| Chaos Space Marines | predator | 3.9 | 3.6 to 3.8 | 0 |  |
| Chaos Space Marines | vindicator | 4.4 | 2.9 to 4.5 | 0 |  |
| Chaos Space Marines | defiler | 3.2 | 1.3 to 4.1 | 0 |  |
| Chaos Space Marines | biker | 0.5 | 0.4 to 0.8 | 0 |  |
| Chaos Space Marines | apostle | 1.0 | 1.3 to 2.8 | 0 |  |
| Chaos Space Marines | dreadnought | 1.3 | 2.1 to 3.4 | 0 |  |
| Chaos Space Marines | dreadnought plasma | 1.8 | 1.1 to 2.8 | 0 |  |
| Chaos Space Marines | dreadnought, local stand-in | 1.4 | 2.8 to 7.0 | 0 |  |
| Death Guard | land raider | 8.1 | 2.0 to 10.7 | 0 |  |
| Death Guard | predator | 3.9 | 3.6 to 3.8 | 0 |  |
| Death Guard | vindicator | 4.4 | 2.9 to 4.5 | 0 |  |
| Death Guard | plague hulk | 3.5 | 1.7 to 3.8 | 0 |  |
| Death Guard | drone | 0.6 | 0.8 to 1.8 | 0 |  |
| Death Guard | herald | 0.8 | 1.2 to 2.8 | 0 |  |
| Death Guard | dreadnought | 1.3 | 2.1 to 3.4 | 0 |  |
| Death Guard | dreadnought plasma | 1.8 | 1.1 to 2.8 | 0 |  |
| Death Guard | plague hulk flamer | 4.9 | 1.7 to 3.8 | 0 |  |
| Death Guard | dreadnought, local stand-in | 1.4 | 2.8 to 7.0 | 0 |  |
| Thousand Sons | land raider | 8.1 | 2.0 to 10.7 | 0 |  |
| Thousand Sons | predator | 3.9 | 3.6 to 3.8 | 0 |  |
| Thousand Sons | vindicator | 4.4 | 2.9 to 4.5 | 0 |  |
| Thousand Sons | deceiver | 3.9 | 2.6 to 5.0 | 0 |  |
| Thousand Sons | disc herald | 1.4 | 1.4 to 1.5 | 0 |  |
| Thousand Sons | changer | 2.0 | 1.4 to 2.0 | 0 |  |
| Thousand Sons | dreadnought | 1.3 | 2.1 to 3.4 | 0 |  |
| Thousand Sons | dreadnought plasma | 1.8 | 1.1 to 2.8 | 0 |  |
| Thousand Sons | deceiver autocannon | 3.1 | 2.6 to 5.0 | 0 |  |
| Thousand Sons | dreadnought, local stand-in | 1.4 | 2.8 to 7.0 | 0 |  |
| World Eaters | land raider | 8.1 | 2.0 to 10.7 | 0 |  |
| World Eaters | predator | 3.9 | 3.6 to 3.8 | 0 |  |
| World Eaters | vindicator | 4.4 | 2.9 to 4.5 | 0 |  |
| World Eaters | slaughterer | 3.1 | 1.1 to 4.0 | 0 |  |
| World Eaters | apostle | 1.0 | 1.3 to 2.8 | 0 |  |
| World Eaters | juggernaut | 1.5 | 1.6 to 2.2 | 0 |  |
| World Eaters | dreadnought | 1.3 | 2.1 to 3.4 | 0 |  |
| World Eaters | dreadnought plasma | 1.8 | 1.1 to 2.8 | 0 |  |
| World Eaters | dreadnought, local stand-in | 1.4 | 2.8 to 7.0 | 0 |  |
| Emperor's Children | land raider | 8.1 | 2.0 to 10.7 | 0 |  |
| Emperor's Children | predator | 3.9 | 3.6 to 3.8 | 0 |  |
| Emperor's Children | vindicator | 4.4 | 2.9 to 4.5 | 0 |  |
| Emperor's Children | seducer | 3.6 | 2.0 to 4.6 | 0 |  |
| Emperor's Children | herald | 1.5 | 1.8 to 3.3 | 0 |  |
| Emperor's Children | fiend | 1.3 | 0.8 to 1.4 | 0 |  |
| Emperor's Children | dreadnought | 1.5 | 0.8 to 2.8 | 0 |  |
| Emperor's Children | dreadnought blastmaster | 1.7 | 1.5 to 2.9 | 0 |  |
| Emperor's Children | dreadnought, local stand-in | 1.4 | 2.8 to 7.0 | 0 |  |
| Daemons | juggernaut | - | - | 0 |  |
| Daemons | soul grinder | 3.8 to 4.0 | 2.0 to 3.8 | 0 |  |
| Daemons | slaughterer | 8.4 | 3.7 to 8.3 | 0 |  |
| Daemons | brass scorpion | 3.2 to 7.4 | - | 0 |  |
| Daemons | blight drone | 4.2 to 4.8 | 5.6 | 0 |  |
| Daemons | soul grinder, local stand-in | 3.8 to 4.6 | - | 0 |  |
| Adeptus Custodes | coronus | 5.6 | 2.4 to 9.5 | 0 |  |
| Adeptus Custodes | achillus | 2.7 | 2.8 to 4.2 | 0 |  |
| Adeptus Custodes | pallas | 4.9 | 3.7 to 4.9 | 0 |  |
| Adeptus Custodes | caladius | 2.8 | 2.8 to 3.1 | 0 |  |
| Adeptus Custodes | telemon | 5.3 | 1.1 to 6.0 | 0 |  |
| Adeptus Custodes | praetor | 0.2 | 0.4 to 2.3 | 0 |  |
| Adeptus Custodes | dawneagle captain | 1.1 | 1.2 to 3.6 | 0 |  |
| Adeptus Custodes | telemon fist | 1.5 | 1.2 to 6.0 | 0 |  |
| Leagues of Votann | hekaton | 4.2 | 1.8 to 9.4 | 0 |  |
| Leagues of Votann | steeljack | 1.9 | 1.6 to 2.8 | 0 |  |
| Leagues of Votann | steeljack gauntlet | 2.5 | 1.7 to 4.4 | 0 |  |
| Leagues of Votann | sagitaur | 3.1 | 3.0 to 5.2 | 0 |  |
| Leagues of Votann | sagitaur beamer | 2.9 | 2.8 to 4.9 | 0 |  |
| Leagues of Votann | pioneer | 0.3 | 0.5 to 1.9 | 0 |  |
| Leagues of Votann | trailmaster | 0.8 | 1.1 to 2.9 | 0 |  |
| Leagues of Votann | hekaton rail | 4.1 | 1.5 to 10.6 | 0 |  |
| Leagues of Votann | steeljack disintegrator | 2.1 | 1.5 to 2.6 | 0 |  |
| Tyranids | swarmlord | - | - | 0 | no gun on it: its mouth |
| Tyranids | carnifex | 3.1 to 4.1 | - | 0 |  |
| Tyranids | biovore | 4.3 to 8.0 | - | 0 |  |
| Tyranids | trygon | 2.2 to 9.5 | - | 0 |  |
| Tyranids | gargoyle tm05 | 3.7 to 4.3 | 5.1 | 0 |  |
| Tyranids | biovore, local stand-in | 5.6 to 8.8 | - | 0 |  |
| Tyranids | carnifex, local stand-in | 2.5 to 2.8 | 2.4 to 2.7 | 0 |  |
| Tyranids | gargoyle tm05, local stand-in | 3.7 to 5.1 | - | 0 |  |
| Tyranids | trygon, local stand-in | 3.5 to 8.3 | - | 0 |  |

A "-": the game's vehicle has only these guns, or no exported model to measure (the riders of the Ork boar). They are in the table all the same.

Not in the list:

- Vehicles without a gun: Reaver, Great Beast, Alpha Hound, the Daemons' Fiend, Ravener, Old One Eye, Norn (melee only).
- The two Crisis Suits as local stand-ins: their arms hang in the first frame of the clip, so the end of the barrel cannot be read that way. They keep the
  game's bones, as before.
- Commanders on foot, infantry (but for the Custodes', done with task #65: [custodes-feedback.md](custodes-feedback.md)), buildings and turrets.
