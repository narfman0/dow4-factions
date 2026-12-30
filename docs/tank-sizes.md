# How big the tanks are

Player feedback, 2026-12-30: "The Leman Russ is kind of small and the Baneblade is WAY too small." Both claims hold, measured below. The owner approved
the new heights and the picture the same day; they are on `main` of both repos, in no release yet.

![today and new](img/tank-sizes.jpg)

One match, one camera, brightened. Made by `tools/size_test.sh pair`.

## Imperial Guard

Metres, from the model files, guns included. Room = the footprint the simulation gives the vehicle; it is the donor's and does not change.

| Hull | Height before | New | Then width x length | Room, width x length |
|---|---|---|---|---|
| Leman Russ | 3.4 | **4.8** | 6.1 x 9.1 | 6.5 x 6.5 |
| Leman Russ Vanquisher | 3.4 | **4.8** | 6.1 x 12.5 | 6.5 x 6.5 |
| Baneblade | 5.6 | **7.3** | 14.4 x 16.7 | 6.5 x 6.5 |
| Chimera | 3.0 | **4.2** | 6.2 x 7.8 | 2 x 3 |
| Hydra | 4.2 | **5.9** | 6.2 x 8.6 | 6.5 x 6.5 |
| Basilisk | 3.9 | **5.5** | 6.6 x 12.8 | 6 x 8 |
| *Rogal Dorn, the game's own* | 6.6 | - | 8.2 x 11.3 | 6 x 8 |

`height` in `pack/mapping.json` and the `mapping` block of `sources.json`. No model was built again.

## What the matches showed

Sandbox runs of 2026-12-30, `tools/size_test.sh`, the same orders with the old heights beside the new ones. No size had to be taken back.

| Looked at | Seen |
|---|---|
| Driving | all hulls but the Chimera filmed, no fault. The Chimera was only seen standing |
| Out of the Motor Pool | the Leman Russ appears in front of the building and drives off, no wall touched |
| Out of the Mars Pattern | the Baneblade stands beside the building when it has landed, its rear against the wall |
| A passage about 20 m wide | the Baneblade goes through with a Leman Russ and a squad, once, without touching a wall |
| Squads beside it | they stand close to the hull, a man at its edge now and then |
| Two Baneblades sent to one spot | **their hulls run into each other.** They do so today, now more: the simulation gives each 6.5 x 6.5 m. The same with a turret or a tank right beside it |
| Selection ring | fits Leman Russ, Vanquisher, Hydra and Basilisk. **Under the Baneblade it was gone**, under the Chimera nearly. Cure: `ring` in `mapping.json` (new in the plugin, only what is drawn): Baneblade 11 -> 14.3 m, Chimera 6.2 -> 8.7 m. Both are visible again |
| Computer players | one match with the Guard, won after 3 minutes, no plugin fault. It built none of these tanks |

**Where the shots start.** At the donor's gun, as before; nothing moves that point. Metres in front of the middle / above the ground, worked out from the
models at rest:

| Hull | Shot starts | Barrel ends, before | Barrel ends, new |
|---|---|---|---|
| Leman Russ | 4.5 / 4.2 | 3.2 / 2.8 | 4.5 / 4.0 |
| Vanquisher | 5.1 / 4.3 | 5.7 / 2.8 | 8.0 / 4.0 |
| Hydra | 3.8 / 3.9 and 4.3 | 3.3 / 2.6 | 4.7 / 3.7 |
| Basilisk | 2.9 / 4.3 | 5.3 / 2.3 | 7.4 / 3.3 |
| Baneblade | 5.5 / 6.5 and 3.8 / 6.7 | 6.4 / 4.1 | 8.4 / 5.4 |

The height fits better on every hull, and the Leman Russ now fires from the end of its barrel. On Vanquisher, Baneblade and Basilisk the flash starts 3 to
4.5 m behind the end of the barrel, further back than before. In the film the Baneblade's beam runs along its barrel.

**Not seen:** a match by hand, the narrow places of other maps, the Chimera driving or firing.

Builds: pictures, drive and film with plugin `83fa0f82` (before `ring`), rings and the match with `5ba1a06e`. Runs `size-pair3`, `size-drive`,
`size-drive-old`, `size-film`, `size-rings2`, `size-ai2` in `out/runs/`.

After the rebase on `main` (with the Guard pass) one short match, `size-main`, plugin `8fd542db`: every hull at its new size, every ring visible, no plugin fault. It is the
code that went to `main`; only this paragraph was added afterwards.

## Tanks of the other packs, listed only

Nothing was changed here. Beside them stand the game's Gladiator (7.2 wide, 7.9 high, 11.5 long) and Repulsor Executioner (8.4, 8.6, 14.6).
All packs' vehicles, walkers and riders too: `tools/tank_sizes.py <pack repo>...`.

| Pack | Hull | Width | Height | Length | Room, width x length |
|---|---|---|---|---|---|
| Inquisition | land raider | 9.8 | 5.0 | 11.2 | 11 x 16 |
| Adeptus Custodes | coronus | 6.5 | 4.0 | 11.0 | 11 x 16 |
| Chaos Space Marines, Death Guard, Emperor's Children, Thousand Sons, World Eaters | land raider | 9.0 | 4.7 | 10.4 | 11 x 16 |
| Leagues of Votann | hekaton | 7.0 | 6.2 | 9.7 | 11 x 16 |
| Inquisition | predator | 7.8 | 5.0 | 9.2 | 6.4 x 10.7 |
| Inquisition | razorback | 6.3 | 5.1 | 9.2 | 6.4 x 10.7 |
| Adeptus Custodes | caladius | 4.7 | 3.4 | 9.0 | 6.4 x 10.7 |
| Dark Eldar | raider | 3.9 | 3.8 | 9.0 | 10 x 16 |
| Chaos Space Marines, Death Guard, Emperor's Children, Thousand Sons, World Eaters | vindicator | 5.2 | 3.3 | 8.7 | 6.4 x 10.7 |
| Eldar | wave serpent | 5.6 | 3.0 | 8.0 | 11 x 16 |
| Chaos Space Marines, Death Guard, Emperor's Children, Thousand Sons, World Eaters | predator | 6.3 | 4.0 | 7.5 | 6.4 x 10.7 |
| Eldar | falcon | 5.3 | 3.0 | 7.4 | 6.4 x 10.7 |
| Eldar | fire prism | 5.3 | 3.0 | 7.4 | 6.4 x 10.7 |
| Tau Empire | hammerhead | 5.5 | 3.3 | 7.0 | 6 x 8 |
| Adeptus Custodes | pallas | 4.8 | 2.6 | 7.0 | 6.4 x 10.7 |
| Tau Empire | sky ray | 5.5 | 3.3 | 6.9 | 6.5 x 6.5 |
| Sisters of Battle | immolator | 3.6 | 5.0 | 6.5 | 6.4 x 10.7 |
| Leagues of Votann | sagitaur | 4.0 | 4.4 | 6.4 | 6.4 x 10.7 |
| Sisters of Battle | exorcist | 3.6 | 5.0 | 5.5 | 6.4 x 10.7 |
