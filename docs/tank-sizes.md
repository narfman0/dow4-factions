# How big everything is

Two passes, both approved by the owner: the Guard on 2026-12-30 (below), every other pack on 2027-01-01 (at the end, with the table of all models).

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

**Where the shots start.** At the end of the barrel since 2026-12-31, on every vehicle: [muzzles.md](muzzles.md). With the new heights alone they still
started at the donor's gun, 4 to 6 m from the end of the barrel on Vanquisher, Baneblade and Basilisk.

**Not seen:** a match by hand, the narrow places of other maps, the Chimera driving or firing.

Builds: pictures, drive and film with plugin `83fa0f82` (before `ring`), rings and the match with `5ba1a06e`. Runs `size-pair3`, `size-drive`,
`size-drive-old`, `size-film`, `size-rings2`, `size-ai2` in `out/runs/`.

After the rebase on `main` (with the Guard pass) one short match, `size-main`, plugin `8fd542db`: every hull at its new size, every ring visible, no plugin fault. It is the
code that went to `main`; only this paragraph was added afterwards.

## All other packs, 2027-01-01

The owner: "do a broad pass on the size of everything - tanks especially seem small in general". Measured first: infantry is right (most Marines 2.6 to 3.1 m high, the
game's Intercessor 2.6), the tanks were 20 to 40 % shorter than the game's.

**State: approved by the owner on 2027-01-01 ("Yes to all", with one chassis size for the Rhino family, Sisters included) and on `main` of each pack. In no release yet.**

![every changed vehicle, 0.8.0 and new](img/vehicle-sizes.jpg)

Drawn from the model files at one scale (`tank_sizes.py --sheet`). From the game: [Chaos](img/vehicle-sizes-chaos.jpg),
[Inquisition, Custodes, Eldar, Tau, Votann, Dark Eldar](img/vehicle-sizes-others.jpg), 0.8.0 above new, one camera (`tools/size_pair.py`).

Only what is drawn changes: `height` in `pack/mapping.json` and the `mapping` block of `sources.json`, no model is built again. Footprint, speed and rules stay the donor's.
With `height` go: `lift` of a hovering model, `moveSpeed` of what has legs or wheels (same factor, so that the feet keep up with the ground), and `ring` where the
hull would cover its selection ring. Muzzles are in the model's own units and the smoke's height is a share of the model's, so both follow by themselves.
The local stand-ins (`tools/battlesector.json`, `tools/dow3.json`) got the same factor, otherwise they would undo it.

### Changed

| Pack | Model | Height before | New | Then width x length | Before | Times |
|---|---|---|---|---|---|---|
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | land raider | 4.65 | **6.2** | 12.0 x 13.8 | 9.0 x 10.4 | 1.33 |
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | predator | 4.0 | **5.2** | 8.2 x 9.8 | 6.3 x 7.5 | 1.30 |
| Chaos Space Marines | defiler | 5.2 | **6.2** | 8.6 x 8.6 | 7.2 x 7.2 | 1.19 |
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | vindicator | 3.3 | **4.3** | 6.7 x 11.3 | 5.2 x 8.6 | 1.30 |
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | rhino | 4.0 | **5.2** | 7.0 x 11.1 | 5.4 x 8.5 | 1.30 |
| World Eaters, Chaos Daemons | slaughterer | 5.0 | **7.1** | 8.7 x 9.4 | 6.1 x 6.6 | 1.42 |
| Death Guard | plague hulk | 5.0 | **5.6** | 8.6 x 8.6 | 7.7 x 7.7 | 1.12 |
| Death Guard | plague hulk flamer | 5.0 | **5.6** | 8.6 x 8.6 | 7.7 x 7.7 | 1.12 |
| Thousand Sons | deceiver | 5.2 | **8.1** | 8.6 x 8.6 | 5.5 x 5.5 | 1.56 |
| Thousand Sons | deceiver autocannon | 5.2 | **8.1** | 8.6 x 8.6 | 5.5 x 5.5 | 1.56 |
| Emperor's Children | seducer | 5.4 | **8.1** | 8.7 x 8.6 | 5.8 x 5.7 | 1.50 |
| Inquisition | land raider | 5.05 | **6.3** | 12.2 x 14.0 | 9.8 x 11.2 | 1.25 |
| Inquisition | predator | 4.95 | **5.4** | 8.5 x 10.0 | 7.8 x 9.2 | 1.09 |
| Inquisition | razorback | 5.1 | **5.4** | 6.6 x 9.7 | 6.2 x 9.2 | 1.06 |
| Sisters of Battle | incarcerator | 5.8 | **9.9** | 6.6 x 10.6 | 3.9 x 6.2 | 1.71 |
| Sisters of Battle | immolator | 5.0 | **8.45** | 6.1 x 11.0 | 3.6 x 6.5 | 1.69 |
| Sisters of Battle | rhino | 5.0 | **8.45** | 6.1 x 11.0 | 3.6 x 6.5 | 1.69 |
| Sisters of Battle | exorcist | 5.0 | **8.6** | 6.2 x 9.5 | 3.6 x 5.5 | 1.72 |
| Adeptus Custodes | coronus | 4.04 | **5.1** | 8.2 x 13.9 | 6.5 x 11.0 | 1.26 |
| Adeptus Custodes | caladius | 3.42 | **3.9** | 5.4 x 10.2 | 4.7 x 8.9 | 1.14 |
| Adeptus Custodes | pallas | 2.63 | **3** | 5.5 x 8.0 | 4.8 x 7.0 | 1.14 |
| Leagues of Votann | hekaton | 6.2 | **8.4** | 9.5 x 13.2 | 7.0 x 9.7 | 1.35 |
| Leagues of Votann | hekaton rail | 6.2 | **8.4** | 9.5 x 13.2 | 7.0 x 9.7 | 1.35 |
| Leagues of Votann | sagitaur | 4.39 | **5.9** | 5.3 x 8.6 | 3.9 x 6.4 | 1.34 |
| Leagues of Votann | sagitaur beamer | 4.39 | **5.9** | 5.3 x 8.6 | 3.9 x 6.4 | 1.34 |
| Eldar | wave serpent | 3.0 | **4** | 7.4 x 10.6 | 5.6 x 8.0 | 1.33 |
| Eldar | wave serpent lance | 3.0 | **4** | 7.4 x 10.6 | 5.6 x 8.0 | 1.33 |
| Eldar | falcon | 3.0 | **4** | 7.0 x 9.9 | 5.2 x 7.4 | 1.33 |
| Eldar | fire prism | 3.0 | **4** | 7.0 x 9.9 | 5.2 x 7.4 | 1.33 |
| Eldar | jetbike | 1.7 | **2.1** | 2.3 x 3.9 | 1.9 x 3.2 | 1.24 |
| Dark Eldar | raider | 3.8 | **4.6** | 4.7 x 10.9 | 3.9 x 9.0 | 1.21 |
| Chaos Daemons | soul grinder | 6.8 | **8.5** | 8.5 x 7.9 | 6.8 x 6.3 | 1.25 |
| Tau Empire | devilfish | 3.0 | **4.1** | 7.5 x 11.3 | 5.5 x 8.3 | 1.37 |
| Tau Empire | hammerhead ion | 3.3 | **4.5** | 7.5 x 9.5 | 5.5 x 7.0 | 1.36 |
| Tau Empire | hammerhead | 3.3 | **4.5** | 7.5 x 9.5 | 5.5 x 7.0 | 1.36 |
| Tau Empire | sky ray | 3.3 | **4.5** | 7.5 x 9.4 | 5.5 x 6.9 | 1.36 |
| Tau Empire | commander | 2.9 | **3.7** | 3.3 x 2.8 | 2.6 x 2.2 | 1.28 |

- **The Rhino, Predator and Vindicator of Chaos have one chassis, so they grow by the same factor**: 7.2 m of track on each up to 0.8.0, 9.4 m now. The Rhino's box is longer
  only because of the spikes in front. The Sisters' tanks are matched to it. Whoever replaces one of these models keeps the track length, not the `height` number.
- The daemon engines share one body too; their `height` numbers differ because of horns and banners. They are now all about 8.6 m wide.

### What the runs showed, 2027-01-01

Sandbox runs without a window, `tools/size_drive.sh`, at the sizes above. Every run: **0** plugin faults. First round with plugin `3ecea0f4` (Chaos, Tau, Daemons: one for each
donor's rules), second round after the owner's yes with `0f103f22` (the same three and the Sisters: `szf-csm`, `szf-tau`, `szf-dae`, `szf-sob` in `out/runs/`).
After the rebase Chaos once more, `szf-final`, plugin `717a5fdb`: no plugin fault. Later merges before the push changed only the default of `TransportSeats`.

| Looked at | Seen |
|---|---|
| Out of the factory | Chaos Predator and Land Raider (the hall has to be upgraded before it makes them), Sisters' Immolator and Incarcerator, Tau Hammerhead, Daemon Soul Grinder and Slaughterer: all leave it, none cuts through the building |
| A passage 20 m wide | the largest hull, a second one and a squad go through together, in all four packs. Hulls touch there for a moment (Land Raider and Predator, Incarcerator and Exorcist) |
| Two of the largest sent to one spot | **their hulls run into each other**, as they did before, now more: the footprint is the donor's |
| Selection ring | visible under Land Raider, Vindicator, Rhino, Defiler, Hammerhead, Sky Ray, Devilfish, Slaughterer, Soul Grinder, the Sisters' Rhino, Exorcist and Incarcerator, and under the Tau Commander |
| Boarding | squads into the bigger Rhinos (Chaos, Sisters) and the Devilfish, and out again |
| Shots | flashes sit at the guns: Land Raider, Hammerhead, Sky Ray, Incarcerator, Exorcist, Soul Grinder |

**Not seen:** Inquisition, Custodes, Votann and Eldar (same donor's rules as Chaos), the Dark Eldar Raider and the four legions driving; damage smoke at the new sizes; a match by hand.
The four legions have no picture of their own: their tanks are the Chaos ones, their daemon engines stand on the sheet. The local stand-ins at their new scale are unseen as well.

### Looked at and left alone

| What | Why |
|---|---|
| Infantry, Terminators | as tall as the game's, model by model in the table |
| Kasrkin, height 1.95 | the number is the model file's; drawn they are 1.9 to 2.0 m tall, the game's Guardsman 1.8 and its Skitarii 2.1 |
| Dreadnoughts, 5.8 to 5.9 (World Eaters 6.4) | smaller than the game's Redemptor, which is the larger type |
| Votann Steeljacks, 4.2 | a walker for one Kin, lower than a Dreadnought on purpose |
| Guard | approved on 2026-12-30 |
| Tyranids | heights only: beside the Ork vehicles nothing stands out |
| Buildings | not without the owner's word |

### The game's own, for comparison

Standing idle, weapons and masts included, metres.

| | Width | Height | Length |
|---|---|---|---|
| adm_skivanguard_radium | 1.1 | 2.1 | 1.6 |
| adm_skorpius_belleroscannon | 6.7 | 4.9 | 10.9 |
| imp_guardsman_flamer | 1.0 | 1.8 | 1.7 |
| imp_rogaldorntank_oppressor | 8.3 | 6.6 | 11.2 |
| imp_sentinel_missile | 3.9 | 6.1 | 3.7 |
| ork_choppaboy_choppa | 2.7 | 2.0 | 1.9 |
| ork_deffdread_bigshoota | 7.3 | 6.2 | 4.8 |
| ork_gorkanaut_megashoota | 11.9 | 11.4 | 11.2 |
| ork_gunwagon_kannon | 10.0 | 11.6 | 15.1 |
| spm_dreadnoughtrdm_onsgatling | 7.4 | 6.2 | 4.6 |
| spm_gladiator_reaper | 7.2 | 7.9 | 11.5 |
| spm_intercessor_boltrifle | 1.5 | 2.6 | 2.1 |
| spm_invictor_incendium | 7.5 | 7.5 | 4.8 |
| spm_outrider_standard | 2.5 | 2.3 | 4.5 |
| spm_repulsorexec_lasdestroyer | 8.4 | 8.6 | 14.6 |
| spm_terminator_stormbolter | 2.4 | 2.8 | 1.4 |

### Every model of every pack

"height" is the number in `mapping.json` (the model file as built), the three sizes are the drawn figure standing idle. Head = top of the head, where the model has such a joint.
Made by `tools/tank_sizes.py <pack repo>...`; `--buildings` lists the buildings, `--sheet` draws a line-up at one scale.

<details><summary>Table (click)</summary>

| Pack | Model | "height" | Width | Height | Length | Head | Stands on (donor) | Room, width x length |
|---|---|---|---|---|---|---|---|---|
| Chaos Space Marines | land_raider | 6.2 | 12.0 | 6.2 | 13.8 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Chaos Space Marines | avatar | 12 | 12.1 | 11.9 | 8.8 | 10.0 | - | - |
| Chaos Space Marines | predator | 5.2 | 8.2 | 5.2 | 9.8 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Chaos Space Marines | rhino | 5.2 | 7.0 | 5.2 | 11.1 | 5.2 | - | - |
| Chaos Space Marines | vindicator | 4.3 | 6.7 | 4.3 | 11.3 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Chaos Space Marines | defiler | 6.2 | 8.6 | 6.3 | 8.6 | 6.3 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Chaos Space Marines | abaddon | 5.6 | 8.6 | 5.6 | 4.4 | 4.7 | - | - |
| Chaos Space Marines | dreadnought | 5.8 | 4.9 | 5.9 | 5.3 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Chaos Space Marines | daemon_prince | 6.0 | 4.6 | 5.3 | 4.5 | 5.3 | - | - |
| Chaos Space Marines | dreadnought_plasma | 5.8 | 4.6 | 5.9 | 4.2 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Chaos Space Marines | lord_autocannon | 5.3 | 4.5 | 5.3 | 3.2 | 4.8 | - | - |
| Chaos Space Marines | lord | 3.6 | 4.1 | 3.5 | 3.2 | 3.0 | - | - |
| Chaos Space Marines | lord_maul | 3.6 | 3.9 | 3.8 | 3.0 | 3.3 | - | - |
| Chaos Space Marines | apostle | 6.65 | 3.6 | 6.3 | 3.2 | 3.0 | spm_chaplainuniq_base | 2 x 3.5 |
| Chaos Space Marines | biker | 2.55 | 2.1 | 2.6 | 4.6 | 2.5 | spm_outridersgt_standard | 1.6 x 3 |
| Chaos Space Marines | champion | 4.1 | 2.3 | 4.2 | 3.7 | 3.0 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Chaos Space Marines | terminator_autocannon | 3.0 | 2.6 | 3.0 | 2.9 | 2.8 | spm_terminator_assaultcannon | 1.6 round |
| Chaos Space Marines | sorcerer | 3.5 | 2.1 | 3.3 | 3.6 | 3.3 | - | - |
| Chaos Space Marines | berzerker_champion_jump | 3.0 | 3.6 | 2.9 | 1.8 | 2.6 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Chaos Space Marines | havoc | 3.0 | 2.0 | 3.0 | 3.1 | 3.0 | spm_eradic_heavymeltarifle | 1.8 round |
| Chaos Space Marines | berzerker_jump | 3.05 | 3.6 | 2.9 | 1.7 | 2.9 | spm_asintjumppack_chainswd | 1.4 round |
| Chaos Space Marines | berzerker_champion | 2.85 | 3.6 | 2.6 | 1.6 | 2.6 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Chaos Space Marines | berzerker | 3.05 | 3.6 | 2.9 | 1.6 | 2.9 | spm_asintercessor_chainswd | 1.4 round |
| Chaos Space Marines | noise_champion | 3.2 | 2.2 | 2.7 | 2.4 | 2.6 | spm_eliminatorsgt_lasfusil | 1 round |
| Chaos Space Marines | raptor | 3.0 | 2.1 | 2.8 | 2.5 | 2.3 | - | - |
| Chaos Space Marines | possessed | 2.6 | 2.5 | 2.6 | 2.1 | 2.6 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Chaos Space Marines | noise_marine | 3.0 | 2.8 | 2.9 | 1.8 | 2.8 | spm_eliminator_lasfusil | 1 round |
| Chaos Space Marines | aspiring_champion | 2.6 | 2.0 | 2.8 | 2.4 | 2.5 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Chaos Space Marines | raptor_champion | 3.0 | 1.8 | 3.0 | 2.3 | 2.5 | - | - |
| Chaos Space Marines | plague_marine | 2.7 | 2.1 | 3.0 | 1.9 | 2.6 | spm_intercessor_pyreblaster | 1.4 round |
| Chaos Space Marines | terminator_flamer | 3.0 | 2.7 | 3.1 | 1.5 | 2.9 | spm_terminator_hvyflamer | 1.6 round |
| Chaos Space Marines | chaos_marine | 3.15 | 1.9 | 3.1 | 1.9 | 3.1 | spm_intercessor_stalkerbolt | 1.4 round |
| Chaos Space Marines | terminator | 3.0 | 2.7 | 3.0 | 1.3 | 2.8 | spm_terminatorsgt_stormbolter | 1.6 round |
| Chaos Space Marines | cultist | 2.3 | 1.2 | 2.2 | 1.3 | 1.8 | spm_infiltrat_boltcarbine | 1.4 round |
| World Eaters | land_raider | 6.2 | 12.0 | 6.2 | 13.8 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| World Eaters | angron | 10.5 | 9.0 | 10.4 | 11.1 | - | - | - |
| World Eaters | avatar | 12 | 11.5 | 11.9 | 8.3 | 10.8 | - | - |
| World Eaters | slaughterer | 7.1 | 8.7 | 7.2 | 9.4 | 7.2 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| World Eaters | predator | 5.2 | 8.2 | 5.2 | 9.8 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| World Eaters | rhino | 5.2 | 7.0 | 5.2 | 11.1 | 5.2 | - | - |
| World Eaters | vindicator | 4.3 | 6.7 | 4.3 | 11.3 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| World Eaters | prince | 6.3 | 7.3 | 6.0 | 7.0 | 3.0 | - | - |
| World Eaters | dreadnought | 6.4 | 4.9 | 6.5 | 5.3 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| World Eaters | dreadnought_plasma | 6.4 | 4.6 | 6.5 | 4.2 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| World Eaters | juggernaut | 3.4 | 2.9 | 5.1 | 5.9 | 5.1 | spm_outridersgt_standard | 1.6 x 3 |
| World Eaters | apostle | 6.65 | 3.6 | 6.3 | 3.2 | 3.0 | spm_chaplainuniq_base | 2 x 3.5 |
| World Eaters | terminator_autocannon | 4.71 | 3.7 | 4.7 | 2.9 | 4.3 | spm_terminator_assaultcannon | 1.6 round |
| World Eaters | terminator_flamer | 3.2 | 3.5 | 3.1 | 2.6 | 2.7 | spm_terminator_hvyflamer | 1.6 round |
| World Eaters | terminator | 3.2 | 3.4 | 3.1 | 2.6 | 2.7 | spm_terminatorsgt_stormbolter | 1.6 round |
| World Eaters | autocannon | 2.9 | 2.2 | 2.9 | 3.8 | 2.9 | spm_eliminatorsgt_lasfusil | 1 round |
| World Eaters | lord | 4.1 | 2.3 | 4.2 | 3.7 | 3.0 | - | - |
| World Eaters | executioner | 3.0 | 2.4 | 3.2 | 2.8 | 2.9 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| World Eaters | berzerker_champion_jump | 3.0 | 3.6 | 2.9 | 1.8 | 2.6 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| World Eaters | havoc | 3.0 | 2.0 | 3.0 | 3.1 | 3.0 | spm_eradic_heavymeltarifle | 1.8 round |
| World Eaters | berzerker_jump | 3.05 | 3.6 | 2.9 | 1.7 | 2.9 | spm_asintjumppack_chainswd | 1.4 round |
| World Eaters | berzerker_champion | 2.85 | 3.6 | 2.6 | 1.6 | 2.6 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| World Eaters | berzerker | 3.05 | 3.6 | 2.9 | 1.6 | 2.9 | spm_asintercessor_chainswd | 1.4 round |
| World Eaters | possessed | 2.6 | 2.5 | 2.6 | 2.1 | 2.6 | spm_bladeguardsgt_boltpistol | 1.8 round |
| World Eaters | burner | 2.7 | 1.8 | 2.7 | 1.9 | 2.7 | spm_intercessor_pyreblaster | 1.4 round |
| World Eaters | legionary | 2.7 | 1.8 | 2.7 | 1.8 | 2.7 | spm_intercessor_stalkerbolt | 1.4 round |
| World Eaters | jakhal | 2.3 | 1.2 | 2.2 | 1.3 | 1.8 | spm_infiltrat_boltcarbine | 1.4 round |
| Death Guard | land_raider | 6.2 | 12.0 | 6.2 | 13.8 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Death Guard | predator | 5.2 | 8.2 | 5.2 | 9.8 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Death Guard | rhino | 5.2 | 7.0 | 5.2 | 11.1 | 5.2 | - | - |
| Death Guard | vindicator | 4.3 | 6.7 | 4.3 | 11.3 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Death Guard | plague_hulk | 5.6 | 8.6 | 5.6 | 8.6 | 5.6 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Death Guard | plague_hulk_flamer | 5.6 | 8.6 | 5.6 | 8.6 | 5.6 | spm_invictor_incendium | 4.5 x 4.5 |
| Death Guard | avatar | 12 | 11.4 | 11.9 | 5.1 | 11.9 | - | - |
| Death Guard | mortarion | 7.6 | 7.0 | 7.6 | 6.5 | 5.5 | - | - |
| Death Guard | dreadnought | 5.8 | 4.9 | 5.9 | 5.3 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Death Guard | dreadnought_plasma | 5.8 | 4.6 | 5.9 | 4.2 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Death Guard | drone | 2.4 | 4.3 | 2.4 | 3.6 | - | spm_outridersgt_standard | 1.6 x 3 |
| Death Guard | lord | 3.6 | 4.9 | 4.2 | 2.8 | 3.6 | - | - |
| Death Guard | lord_plasma | 3.6 | 4.9 | 4.2 | 2.8 | 3.6 | - | - |
| Death Guard | terminator_autocannon | 4.3 | 3.3 | 4.3 | 3.7 | 3.9 | spm_terminator_assaultcannon | 1.6 round |
| Death Guard | herald | 3.3 | 2.7 | 3.3 | 4.4 | 3.3 | spm_chaplainuniq_base | 2 x 3.5 |
| Death Guard | terminator_flamer | 3.2 | 3.1 | 3.5 | 3.7 | 3.0 | spm_terminator_hvyflamer | 1.6 round |
| Death Guard | terminator | 3.2 | 3.0 | 3.5 | 3.7 | 3.0 | spm_terminatorsgt_stormbolter | 1.6 round |
| Death Guard | sorcerer | 3.5 | 2.1 | 3.3 | 3.6 | 3.3 | - | - |
| Death Guard | blight_launcher | 2.8 | 2.6 | 3.1 | 2.6 | 2.7 | spm_eliminator_lasfusil | 1 round |
| Death Guard | plaguebearer | 2.6 | 2.5 | 2.6 | 2.4 | 2.6 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Death Guard | marine_launcher | 2.56 | 2.4 | 2.8 | 2.3 | 2.4 | spm_intercessor_auxgrenade_stalkerbolt | 1.4 round |
| Death Guard | plague_cleaver | 2.7 | 2.0 | 2.5 | 2.6 | 2.5 | spm_asintercessor_chainswd | 1.4 round |
| Death Guard | champion | 3.1 | 2.3 | 3.1 | 2.1 | 3.0 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Death Guard | plague_champion | 2.8 | 1.9 | 2.5 | 2.5 | 2.3 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Death Guard | plague_cleaver_jump | 2.91 | 1.8 | 2.9 | 2.5 | 2.5 | spm_asintjumppack_chainswd | 1.4 round |
| Death Guard | plague_champion_jump | 2.8 | 1.7 | 2.7 | 2.5 | 2.3 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Death Guard | plague_flamer | 2.7 | 2.1 | 3.0 | 1.9 | 2.6 | spm_intercessor_pyreblaster | 1.4 round |
| Death Guard | plague_marine | 2.7 | 2.1 | 2.8 | 1.8 | 2.6 | spm_intercessor_stalkerbolt | 1.4 round |
| Death Guard | plague_melta | 2.8 | 1.8 | 2.8 | 1.8 | 2.8 | spm_eradic_heavymeltarifle | 1.8 round |
| Death Guard | poxwalker | 2.2 | 1.2 | 2.0 | 1.3 | - | spm_infiltrat_boltcarbine | 1.4 round |
| Thousand Sons | land_raider | 6.2 | 12.0 | 6.2 | 13.8 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Thousand Sons | predator | 5.2 | 8.2 | 5.2 | 9.8 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Thousand Sons | rhino | 5.2 | 7.0 | 5.2 | 11.1 | 5.2 | - | - |
| Thousand Sons | vindicator | 4.3 | 6.7 | 4.3 | 11.3 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Thousand Sons | deceiver | 8.1 | 8.6 | 8.1 | 8.6 | 8.1 | spm_invictor_incendium | 4.5 x 4.5 |
| Thousand Sons | deceiver_autocannon | 8.1 | 8.6 | 8.1 | 8.6 | 8.1 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Thousand Sons | avatar | 12 | 11.4 | 12.0 | 5.3 | 11.1 | - | - |
| Thousand Sons | changer | 5.6 | 10.0 | 6.4 | 4.3 | 4.3 | spm_chaplainuniq_base | 2 x 3.5 |
| Thousand Sons | magnus | 8.0 | 9.2 | 8.0 | 4.1 | 5.8 | - | - |
| Thousand Sons | dreadnought | 5.8 | 4.9 | 5.9 | 5.3 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Thousand Sons | dreadnought_plasma | 5.8 | 4.6 | 5.9 | 4.2 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Thousand Sons | screamer | 0.9 | 3.0 | 0.9 | 5.5 | - | spm_asintjumppack_chainswd | 1.4 round |
| Thousand Sons | lord_autocannon | 5.3 | 4.5 | 5.3 | 3.2 | 4.8 | - | - |
| Thousand Sons | lord | 3.6 | 4.1 | 3.5 | 3.2 | 3.0 | - | - |
| Thousand Sons | disc_herald | 2.73 | 3.2 | 2.9 | 3.7 | 1.7 | spm_outridersgt_standard | 1.6 x 3 |
| Thousand Sons | lord_maul | 3.6 | 3.9 | 3.8 | 3.0 | 3.3 | - | - |
| Thousand Sons | terminator_autocannon | 4.71 | 4.0 | 4.7 | 2.7 | 4.3 | spm_terminator_assaultcannon | 1.6 round |
| Thousand Sons | terminator_flamer | 3.2 | 3.8 | 3.1 | 2.4 | 2.7 | spm_terminator_hvyflamer | 1.6 round |
| Thousand Sons | terminator | 3.2 | 3.7 | 3.1 | 2.4 | 2.7 | spm_terminatorsgt_stormbolter | 1.6 round |
| Thousand Sons | sorcerer | 3.5 | 2.1 | 3.3 | 3.6 | 3.3 | - | - |
| Thousand Sons | havoc | 3.0 | 2.0 | 3.0 | 3.1 | 3.0 | spm_eradic_heavymeltarifle | 1.8 round |
| Thousand Sons | possessed | 2.6 | 2.5 | 2.6 | 2.1 | 2.6 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Thousand Sons | exalted | 3.2 | 2.0 | 3.3 | 2.4 | 3.3 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Thousand Sons | cabalist | 2.8 | 2.3 | 2.5 | 1.9 | 2.5 | spm_eliminatorsgt_lasfusil | 1 round |
| Thousand Sons | aspiring_sorcerer | 2.8 | 2.3 | 2.5 | 1.9 | 2.5 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Thousand Sons | aspiring_sorcerer_plasma | 2.8 | 2.3 | 2.5 | 1.9 | 2.5 | spm_intercessorsgt_hmrplasma | 1.4 round |
| Thousand Sons | rubric_blade | 2.8 | 2.6 | 2.6 | 1.7 | 2.6 | spm_asintercessor_chainswd | 1.4 round |
| Thousand Sons | horror | 1.96 | 1.8 | 1.7 | 1.8 | 1.3 | spm_intercessor_pyreblaster | 1.4 round |
| Thousand Sons | rubric | 2.8 | 1.9 | 2.7 | 1.3 | 2.7 | spm_intercessor_stalkerbolt | 1.4 round |
| Thousand Sons | cultist | 2.3 | 1.2 | 2.2 | 1.3 | 1.8 | spm_infiltrat_boltcarbine | 1.4 round |
| Emperor's Children | land_raider | 6.2 | 12.0 | 6.2 | 13.8 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Emperor's Children | predator | 5.2 | 8.2 | 5.2 | 9.8 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Emperor's Children | rhino | 5.2 | 7.0 | 5.2 | 11.1 | 5.2 | - | - |
| Emperor's Children | vindicator | 4.3 | 6.7 | 4.3 | 11.3 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Emperor's Children | seducer | 8.1 | 8.7 | 8.2 | 8.6 | 8.2 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Emperor's Children | fulgrim | 10.8 | 10.0 | 10.9 | 6.6 | 6.0 | - | - |
| Emperor's Children | avatar | 12 | 10.1 | 12.2 | 6.2 | 11.7 | - | - |
| Emperor's Children | dreadnought_blastmaster | 5.8 | 4.6 | 5.9 | 4.8 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Emperor's Children | dreadnought | 5.8 | 4.6 | 5.9 | 3.9 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Emperor's Children | terminator_autocannon | 4.71 | 3.6 | 4.7 | 2.3 | 4.3 | spm_terminator_assaultcannon | 1.6 round |
| Emperor's Children | flawless_blade_jump | 3.13 | 2.5 | 3.1 | 3.3 | 2.6 | spm_asintjumppack_chainswd | 1.4 round |
| Emperor's Children | flawless_blade | 2.8 | 2.5 | 2.8 | 3.2 | 2.6 | spm_asintercessor_chainswd | 1.4 round |
| Emperor's Children | sorcerer | 3.5 | 2.1 | 3.3 | 3.6 | 3.3 | - | - |
| Emperor's Children | lord | 3.3 | 3.0 | 3.3 | 2.5 | 3.3 | - | - |
| Emperor's Children | lord_plasma | 3.3 | 3.0 | 3.3 | 2.5 | 3.3 | - | - |
| Emperor's Children | terminator_flamer | 3.2 | 3.4 | 3.1 | 2.0 | 2.7 | spm_terminator_hvyflamer | 1.6 round |
| Emperor's Children | terminator | 3.2 | 3.3 | 3.1 | 2.0 | 2.7 | spm_terminatorsgt_stormbolter | 1.6 round |
| Emperor's Children | kakophonist | 3.2 | 2.6 | 3.2 | 2.2 | 2.9 | spm_phoboscptuniq_instigatorboltrifle | 1.2 x 1.2 |
| Emperor's Children | noise_marine_blastmaster | 3.31 | 3.1 | 3.1 | 1.9 | 2.8 | spm_eliminator_lasfusil | 1 round |
| Emperor's Children | noise_champion | 3.2 | 2.2 | 2.7 | 2.4 | 2.6 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Emperor's Children | kakophonist_plasma | 3.2 | 2.6 | 3.2 | 2.0 | 2.9 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Emperor's Children | noise_marine | 3.0 | 2.8 | 2.9 | 1.8 | 2.8 | spm_eliminator_boltsniper | 1 round |
| Emperor's Children | herald | 3.4 | 2.0 | 3.4 | 2.5 | - | spm_chaplainuniq_base | 2 x 3.5 |
| Emperor's Children | fiend | 2.8 | 1.3 | 2.8 | 3.7 | - | spm_outridersgt_standard | 1.6 x 3 |
| Emperor's Children | legionary | 2.7 | 2.1 | 2.7 | 2.1 | 2.7 | spm_intercessor_stalkerbolt | 1.4 round |
| Emperor's Children | noise_champion_jump | 3.2 | 1.7 | 3.0 | 2.6 | 2.6 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Emperor's Children | blastmaster | 2.9 | 2.7 | 2.7 | 1.6 | 2.4 | spm_eradic_heavymeltarifle | 1.8 round |
| Emperor's Children | flamer | 2.8 | 1.8 | 2.8 | 2.0 | 2.7 | spm_intercessor_pyreblaster | 1.4 round |
| Emperor's Children | cultist | 2.3 | 1.2 | 2.2 | 1.3 | 1.8 | spm_infiltrat_boltcarbine | 1.4 round |
| Emperor's Children | daemonette | 2.26 | 1.3 | 2.2 | 1.0 | 2.2 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Inquisition | land_raider | 6.3 | 12.2 | 6.3 | 14.0 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Inquisition | predator | 5.4 | 8.5 | 5.4 | 10.0 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Inquisition | razorback | 5.4 | 6.6 | 5.4 | 9.7 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Inquisition | dreadnought_plasma | 5.9 | 6.0 | 6.0 | 4.9 | - | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Inquisition | dreadnought | 5.9 | 6.0 | 6.0 | 4.3 | - | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Inquisition | land_speeder | 2.25 | 5.1 | 2.3 | 4.7 | - | spm_outridersgt_standard | 1.6 x 3 |
| Inquisition | dreadknight_incinerator | 8.6 | 5.0 | 8.6 | 3.9 | - | spm_invictor_incendium | 4.5 x 4.5 |
| Inquisition | dreadknight | 8.6 | 5.0 | 8.6 | 3.8 | - | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Inquisition | terminator_incinerator | 2.8 | 2.9 | 2.7 | 4.3 | 2.6 | spm_terminator_hvyflamer | 1.6 round |
| Inquisition | terminator_psycannon | 2.8 | 2.5 | 2.7 | 4.3 | 2.6 | spm_terminator_assaultcannon | 1.6 round |
| Inquisition | terminator | 2.8 | 2.4 | 2.7 | 4.3 | 2.6 | spm_terminator_stormbolter | 1.6 round |
| Inquisition | grandmaster_greatsword | 4.54 | 2.7 | 4.4 | 3.8 | 2.9 | - | - |
| Inquisition | grandmaster | 4.54 | 2.8 | 4.4 | 3.7 | 2.9 | - | - |
| Inquisition | librarian | 3.65 | 2.3 | 3.7 | 4.1 | 2.7 | - | - |
| Inquisition | terminator_justicar | 2.8 | 2.5 | 2.7 | 3.1 | 2.6 | spm_terminatorsgt_stormbolter | 1.6 round |
| Inquisition | supreme_grand_master | 3.55 | 3.0 | 3.6 | 2.5 | 3.3 | - | - |
| Inquisition | chaplain | 3.55 | 2.4 | 3.5 | 2.8 | 2.6 | spm_chaplainuniq_base | 2 x 3.5 |
| Inquisition | inquisitor | 2.8 | 2.5 | 2.6 | 2.5 | 2.6 | spm_phoboscptuniq_instigatorboltrifle | 1.2 x 1.2 |
| Inquisition | inquisitor_plasma | 2.8 | 2.5 | 2.6 | 2.5 | 2.6 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Inquisition | justicar | 2.7 | 2.9 | 2.6 | 2.1 | 2.6 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Inquisition | justicar_hammer | 2.86 | 2.3 | 2.5 | 2.6 | 2.5 | spm_intercessorsgt_hmrplasma | 1.4 round |
| Inquisition | interceptor_hammer | 2.9 | 2.3 | 2.9 | 2.6 | 2.5 | spm_asintjumppacksgt_hmrplasma | 1.4 round |
| Inquisition | purifier | 3.15 | 2.5 | 3.1 | 2.3 | 2.5 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Inquisition | interceptor | 2.9 | 2.1 | 2.9 | 2.2 | 2.5 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Inquisition | grey_knight | 2.85 | 2.2 | 3.7 | 1.6 | 2.6 | spm_intercessor_stalkerbolt | 1.4 round |
| Inquisition | incinerator | 2.55 | 2.0 | 2.6 | 1.5 | 2.6 | spm_intercessor_pyreblaster | 1.4 round |
| Inquisition | purgation | 2.5 | 1.4 | 2.6 | 1.9 | 2.4 | spm_eradicsgt_heavymeltarifle | 1.8 round |
| Inquisition | grey_knight_psycannon | 2.55 | 1.8 | 2.6 | 1.5 | 2.6 | spm_intercessor_auxgrenade_stalkerbolt | 1.4 round |
| Inquisition | storm_sergeant | 3.0 | 1.4 | 2.3 | 1.7 | 2.3 | spm_infiltratsgt_boltcarbine | 1.4 round |
| Inquisition | storm_trooper | 2.25 | 1.7 | 2.3 | 1.2 | 2.3 | spm_infiltrat_boltcarbine | 1.4 round |
| Inquisition | death_cultist | 2.45 | 1.7 | 2.5 | 1.1 | 2.5 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Inquisition | marksman | 2.2 | 1.2 | 2.2 | 1.0 | 2.2 | spm_eliminatorsgt_lasfusil | 1 round |
| Sisters of Battle | incarcerator | 9.9 | 6.6 | 9.9 | 10.6 | 7.8 | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Sisters of Battle | immolator | 8.45 | 6.1 | 8.4 | 11.0 | 6.0 | spm_gladiator_reaper | 6.38 x 10.7 |
| Sisters of Battle | rhino | 8.45 | 6.1 | 8.5 | 11.0 | - | - | - |
| Sisters of Battle | exorcist | 8.6 | 6.2 | 8.6 | 9.5 | 5.6 | spm_gladiator_valiant | 6.38 x 10.7 |
| Sisters of Battle | living_saint | 6.3 | 8.7 | 6.2 | 5.2 | 5.3 | - | - |
| Sisters of Battle | arch_angel | 6.0 | 7.7 | 5.5 | 2.8 | 4.2 | - | - |
| Sisters of Battle | penitent_engine | 4.7 | 4.4 | 4.7 | 3.2 | 3.9 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Sisters of Battle | palatine | 2.8 | 2.9 | 2.4 | 1.7 | 2.3 | - | - |
| Sisters of Battle | canoness_plasma | 2.8 | 2.9 | 2.4 | 1.5 | 2.1 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Sisters of Battle | palatine_chainsword | 2.45 | 2.5 | 2.4 | 1.7 | 2.3 | - | - |
| Sisters of Battle | canoness | 2.8 | 2.9 | 2.4 | 1.4 | 2.1 | spm_phoboscptuniq_instigatorboltrifle | 1.2 x 1.2 |
| Sisters of Battle | celestian | 2.7 | 2.9 | 2.2 | 1.4 | 2.2 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Sisters of Battle | seraphim_superior_chainsword | 2.24 | 2.4 | 2.2 | 1.5 | 2.2 | spm_asintjumppacksgt_hmrplasma | 1.4 round |
| Sisters of Battle | mistress | 2.85 | 2.5 | 2.3 | 1.5 | 2.3 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Sisters of Battle | arcoflagellant | 2.3 | 2.1 | 1.8 | 1.7 | 1.8 | spm_outridersgt_standard | 1.6 x 3 |
| Sisters of Battle | superior_chainsword | 2.22 | 2.4 | 2.2 | 1.5 | 2.2 | spm_intercessorsgt_hmrplasma | 1.4 round |
| Sisters of Battle | seraphim_superior | 2.45 | 2.7 | 2.2 | 1.3 | 2.2 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Sisters of Battle | superior | 2.65 | 2.7 | 2.2 | 1.2 | 2.2 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Sisters of Battle | confessor | 2.6 | 1.9 | 2.6 | 1.6 | 2.1 | spm_chaplainuniq_base | 2 x 3.5 |
| Sisters of Battle | retributor | 2.0 | 1.4 | 1.9 | 1.7 | 1.9 | spm_eliminator_lasfusil | 1 round |
| Sisters of Battle | multimelta_retributor | 2.0 | 1.4 | 2.0 | 1.7 | 1.9 | spm_eradic_heavymeltarifle | 1.8 round |
| Sisters of Battle | legatine | 2.8 | 1.4 | 3.3 | 1.2 | 2.1 | spm_terminator_assaultcannon | 1.6 round |
| Sisters of Battle | melta_retributor | 2.0 | 1.5 | 2.0 | 1.0 | 2.0 | spm_eradic_meltarifle | 1.8 round |
| Sisters of Battle | flamer_sister | 2.0 | 1.4 | 2.0 | 0.9 | 2.0 | spm_intercessor_pyreblaster | 1.4 round |
| Sisters of Battle | seraphim | 2.1 | 1.4 | 2.1 | 0.9 | 2.1 | spm_asintjumppack_chainswd | 1.4 round |
| Sisters of Battle | battle_sister | 2.0 | 1.3 | 2.0 | 0.9 | 2.0 | spm_intercessor_stalkerbolt | 1.4 round |
| Sisters of Battle | dominion | 2.0 | 1.3 | 2.0 | 0.9 | 2.0 | spm_infiltrat_boltcarbine | 1.4 round |
| Sisters of Battle | repentia | 2.75 | 1.1 | 2.8 | 0.9 | 1.9 | spm_asintercessor_chainswd | 1.4 round |
| Adeptus Custodes | coronus | 5.1 | 8.2 | 5.1 | 13.9 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Adeptus Custodes | caladius | 3.9 | 5.4 | 4.0 | 10.2 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Adeptus Custodes | telemon | 7.81 | 7.1 | 7.7 | 7.1 | 6.4 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Adeptus Custodes | telemon_fist | 7.81 | 7.1 | 7.7 | 7.1 | 6.4 | spm_invictor_incendium | 4.5 x 4.5 |
| Adeptus Custodes | pallas | 3 | 5.5 | 3.0 | 8.0 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Adeptus Custodes | achillus | 5.51 | 7.8 | 5.9 | 3.9 | 5.1 | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Adeptus Custodes | dawneagle_captain | 4.48 | 3.7 | 4.6 | 7.2 | 4.6 | spm_chaplainuniq_base | 2 x 3.5 |
| Adeptus Custodes | praetor | 3.79 | 3.1 | 3.9 | 6.1 | 3.9 | spm_outridersgt_standard | 1.6 x 3 |
| Adeptus Custodes | venatari | 3.77 | 5.0 | 5.1 | 2.5 | 2.9 | spm_asintjumppack_chainswd | 1.4 round |
| Adeptus Custodes | venatari_leader | 3.77 | 5.0 | 5.1 | 2.5 | 2.9 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Adeptus Custodes | allarus_captain_spear | 4.2 | 2.9 | 4.1 | 4.2 | 3.4 | - | - |
| Adeptus Custodes | allarus_pyrithite | 4.19 | 2.8 | 4.1 | 3.9 | 3.2 | spm_terminator_hvyflamer | 1.6 round |
| Adeptus Custodes | allarus | 4.19 | 2.7 | 4.1 | 3.9 | 3.2 | spm_terminator_assaultcannon | 1.6 round |
| Adeptus Custodes | allarus_captain | 4.2 | 2.9 | 4.1 | 3.6 | 3.4 | - | - |
| Adeptus Custodes | custodian_sentinel | 3.53 | 3.2 | 3.5 | 3.1 | 3.5 | spm_bladeguard_boltpistol | 1.8 round |
| Adeptus Custodes | allarus_leader | 4.19 | 2.7 | 4.1 | 3.4 | 3.2 | spm_terminatorsgt_stormbolter | 1.6 round |
| Adeptus Custodes | sentinel_leader | 3.36 | 3.2 | 2.9 | 2.7 | 2.9 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Adeptus Custodes | shield_captain | 3.85 | 2.8 | 3.9 | 2.9 | 3.9 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Adeptus Custodes | warden_leader | 3.6 | 2.7 | 3.6 | 2.8 | 3.6 | spm_intercessorsgt_hmrplasma | 1.4 round |
| Adeptus Custodes | trajann | 4.25 | 2.9 | 4.5 | 2.4 | 3.5 | - | - |
| Adeptus Custodes | guard_vexilla | 3.7 | 3.2 | 4.8 | 2.2 | 3.6 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Adeptus Custodes | guard_leader_pyrithite | 3.6 | 2.6 | 4.0 | 2.5 | 3.6 | spm_intercessorsgt_pwrflame | 1.4 round |
| Adeptus Custodes | guard_pyrithite | 3.59 | 2.4 | 4.1 | 2.4 | 3.6 | spm_intercessor_pyreblaster | 1.4 round |
| Adeptus Custodes | custodian_warden | 3.62 | 2.6 | 3.9 | 2.1 | 3.6 | spm_eradic_heavymeltarifle | 1.8 round |
| Adeptus Custodes | sagittarum | 3.06 | 1.7 | 3.0 | 2.8 | 3.0 | spm_eliminator_lasfusil | 1 round |
| Adeptus Custodes | sagittarum_leader | 2.85 | 1.7 | 2.8 | 2.8 | 2.8 | spm_eliminatorsgt_lasfusil | 1 round |
| Adeptus Custodes | custodian_guard | 3.59 | 2.2 | 4.2 | 2.0 | 3.6 | spm_intercessor_stalkerbolt | 1.4 round |
| Adeptus Custodes | knight_centura | 2.56 | 2.5 | 2.5 | 1.0 | 2.5 | - | - |
| Adeptus Custodes | vigilator_leader | 2.28 | 2.2 | 2.2 | 1.0 | 2.2 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Adeptus Custodes | prosecutor | 2.29 | 1.7 | 2.4 | 1.2 | 2.4 | spm_infiltrat_boltcarbine | 1.4 round |
| Adeptus Custodes | prosecutor_leader | 2.45 | 1.7 | 2.5 | 1.2 | 2.5 | spm_infiltratsgt_boltcarbine | 1.4 round |
| Adeptus Custodes | vigilator | 2.28 | 2.2 | 2.2 | 0.9 | 2.2 | spm_asintercessor_chainswd | 1.4 round |
| Leagues of Votann | hekaton | 8.4 | 9.5 | 8.4 | 13.2 | - | spm_repulsorexec_plasmainci | 11 x 16 |
| Leagues of Votann | hekaton_rail | 8.4 | 9.5 | 8.4 | 13.2 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Leagues of Votann | sagitaur | 5.9 | 5.3 | 5.9 | 8.6 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Leagues of Votann | sagitaur_beamer | 5.9 | 5.3 | 5.9 | 8.6 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Leagues of Votann | trailmaster | 3.38 | 3.4 | 3.4 | 5.5 | 2.7 | spm_chaplainuniq_base | 2 x 3.5 |
| Leagues of Votann | steeljack | 4.2 | 4.4 | 4.1 | 3.1 | 3.9 | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Leagues of Votann | pioneer | 2.81 | 2.8 | 2.8 | 4.6 | 2.2 | spm_outridersgt_standard | 1.6 x 3 |
| Leagues of Votann | steeljack_disintegrator | 4.2 | 4.1 | 4.1 | 3.0 | 3.9 | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Leagues of Votann | einhyr_champion_hammer | 3.61 | 3.4 | 3.6 | 3.0 | 2.6 | - | - |
| Leagues of Votann | einhyr_champion | 3.62 | 3.1 | 3.5 | 3.1 | 2.6 | - | - |
| Leagues of Votann | steeljack_gauntlet | 4.4 | 4.2 | 4.3 | 2.3 | 3.9 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Leagues of Votann | einhyr_champion_axe | 3.62 | 2.9 | 3.5 | 3.1 | 2.6 | - | - |
| Leagues of Votann | hearthguard_hesyr | 3.29 | 2.7 | 3.2 | 2.8 | 2.4 | spm_terminatorsgt_stormbolter | 1.6 round |
| Leagues of Votann | high_kahl | 3.08 | 2.8 | 3.1 | 2.6 | 2.7 | - | - |
| Leagues of Votann | hearthguard_heavy | 2.91 | 2.5 | 2.8 | 2.9 | 2.4 | spm_terminator_assaultcannon | 1.6 round |
| Leagues of Votann | iron_master | 2.49 | 2.9 | 3.8 | 2.1 | 2.6 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Leagues of Votann | hearthguard | 2.53 | 2.5 | 2.4 | 2.3 | 2.4 | spm_terminator_hvyflamer | 1.6 round |
| Leagues of Votann | grimnyr | 3.04 | 2.0 | 3.1 | 2.6 | 2.4 | - | - |
| Leagues of Votann | thunderkyn | 2.55 | 2.0 | 2.6 | 2.6 | 2.5 | spm_eradicsgt_meltarifle | 1.8 round |
| Leagues of Votann | thunderkyn_heavy | 2.55 | 2.0 | 2.6 | 2.6 | 2.5 | spm_eradicsgt_heavymeltarifle | 1.8 round |
| Leagues of Votann | hearthkyn_rail | 2.39 | 2.7 | 2.5 | 1.7 | 2.2 | spm_eliminatorsgt_lasfusil | 1 round |
| Leagues of Votann | theyn | 2.77 | 1.8 | 2.7 | 2.6 | 2.3 | spm_intercessorsgt_stalkerboltrifle | 1.4 round |
| Leagues of Votann | salvager_jump | 2.77 | 1.8 | 2.2 | 2.5 | 2.2 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Leagues of Votann | hearthkyn_missile | 2.14 | 2.1 | 2.4 | 1.9 | 2.2 | spm_intercessor_auxgrenade_stalkerbolt | 1.4 round |
| Leagues of Votann | salvager_jump_gauntlet | 2.27 | 1.8 | 2.2 | 2.0 | 2.2 | spm_asintjumppacksgt_hmrplasma | 1.4 round |
| Leagues of Votann | theyn_gauntlet | 2.69 | 1.7 | 2.7 | 2.1 | 2.3 | spm_intercessorsgt_hmrplasma | 1.4 round |
| Leagues of Votann | salvager | 2.48 | 2.0 | 2.3 | 1.7 | 2.2 | spm_infiltrat_boltcarbine | 1.4 round |
| Leagues of Votann | hearthkyn_rapid | 2.14 | 2.0 | 2.3 | 1.6 | 2.2 | spm_intercessor_autobolt | 1.4 round |
| Leagues of Votann | beserk | 2.53 | 2.1 | 2.5 | 1.6 | 2.5 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Leagues of Votann | beserk_maul | 2.53 | 2.1 | 2.5 | 1.5 | 2.5 | spm_asintercessorsgt_hmrplasma | 1.4 round |
| Leagues of Votann | hearthkyn_blaster | 2.14 | 1.8 | 2.3 | 1.6 | 2.2 | spm_intercessor_pyreblaster | 1.4 round |
| Leagues of Votann | hearthkyn_ion | 2.14 | 1.8 | 2.3 | 1.6 | 2.2 | spm_intercessor_stalkerbolt | 1.4 round |
| Leagues of Votann | hearthkyn | 2.14 | 1.6 | 2.3 | 1.6 | 2.2 | spm_intercessor_boltrifle | 1.4 round |
| Leagues of Votann | beserk_gauntlet | 2.14 | 1.6 | 2.5 | 1.5 | 2.2 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Eldar | wave_serpent | 4 | 7.4 | 4.0 | 10.6 | - | spm_repulsorexec_plasmainci | 11 x 16 |
| Eldar | wave_serpent_lance | 4 | 7.4 | 4.0 | 10.6 | - | spm_repulsorexec_lasdestroyer | 11 x 16 |
| Eldar | falcon | 4 | 7.0 | 4.0 | 9.9 | - | spm_gladiator_reaper | 6.38 x 10.7 |
| Eldar | fire_prism | 4 | 7.0 | 4.0 | 9.9 | - | spm_gladiator_valiant | 6.38 x 10.7 |
| Eldar | avatar | 7.5 | 3.6 | 7.6 | 3.2 | 7.0 | - | - |
| Eldar | wraithlord_dcannon | 6.5 | 3.3 | 6.2 | 3.4 | 6.2 | spm_dreadnoughtrdm_plasmainci | 4.5 x 4.5 |
| Eldar | wraithlord | 6.5 | 3.3 | 6.2 | 3.3 | 6.2 | spm_dreadnoughtrdm_onsgatling | 4.5 x 4.5 |
| Eldar | war_walker_lance | 5.0 | 2.4 | 5.0 | 4.1 | 4.0 | spm_invictor_twinautocannon | 4.5 x 4.5 |
| Eldar | jetbike | 2.1 | 2.3 | 2.1 | 3.9 | 1.9 | spm_outridersgt_standard | 1.6 x 3 |
| Eldar | war_walker | 5.0 | 2.4 | 5.0 | 3.3 | 4.0 | spm_invictor_incendium | 4.5 x 4.5 |
| Eldar | phoenix_lord | by the donor | 2.3 | 2.6 | 2.8 | 2.4 | - | - |
| Eldar | warlock | 3.24 | 3.0 | 2.2 | 1.6 | 2.0 | spm_chaplainuniq_base | 2 x 3.5 |
| Eldar | farseer | 2.45 | 2.3 | 2.5 | 1.8 | 2.1 | - | - |
| Eldar | banshee_exarch | 3.06 | 2.2 | 2.3 | 1.8 | 2.1 | spm_asintercessorsgt_pwrflame | 1.4 round |
| Eldar | hawk_exarch | 2.65 | 1.6 | 2.7 | 2.4 | 2.1 | spm_asintjumppacksgt_pwrflame | 1.4 round |
| Eldar | wraithguard | 3.0 | 1.4 | 2.9 | 2.5 | 2.7 | spm_terminator_assaultcannon | 1.6 round |
| Eldar | scorpion | 2.3 | 1.3 | 1.5 | 2.3 | 1.5 | spm_bladeguardsgt_boltpistol | 1.8 round |
| Eldar | autarch_catapult | 2.7 | 2.3 | 2.7 | 1.3 | 2.5 | spm_phoboscptuniq_instigatorboltrifle | 1.2 x 1.2 |
| Eldar | autarch_fusion | 2.7 | 2.3 | 2.7 | 1.3 | 2.5 | spm_phoboscptuniq_combiplasma | 1.2 x 1.2 |
| Eldar | banshee | 2.65 | 2.0 | 2.3 | 1.3 | 2.1 | spm_asintercessor_chainswd | 1.4 round |
| Eldar | autarch | 2.7 | 2.5 | 2.6 | 1.1 | 2.1 | - | - |
| Eldar | reaper_exarch_cannon | 2.15 | 0.9 | 2.6 | 2.5 | 1.9 | - | - |
| Eldar | reaper_exarch | 2.1 | 0.9 | 2.5 | 2.4 | 1.9 | spm_eliminatorsgt_lasfusil | 1 round |
| Eldar | dark_reaper | 2.0 | 0.9 | 2.5 | 2.4 | 1.9 | spm_eliminator_lasfusil | 1 round |
| Eldar | swooping_hawk | 2.45 | 1.0 | 2.5 | 1.9 | 2.0 | spm_asintjumppack_chainswd | 1.4 round |
| Eldar | guardian | 1.95 | 1.2 | 1.8 | 1.5 | 1.8 | spm_intercessor_stalkerbolt | 1.4 round |
| Eldar | ranger | 1.8 | 0.9 | 1.7 | 1.8 | 1.7 | spm_infiltratsgt_boltcarbine | 1.4 round |
| Eldar | fire_dragon | 2.15 | 0.8 | 2.2 | 1.9 | 2.0 | spm_eradicsgt_heavymeltarifle | 1.8 round |
| Eldar | storm_guardian | 1.95 | 0.8 | 1.8 | 1.5 | 1.8 | spm_intercessor_pyreblaster | 1.4 round |
| Dark Eldar | dais | 7.0 | 6.5 | 7.0 | 16.5 | 6.2 | ork_gorkanaut_megashoota | 8 x 8 |
| Dark Eldar | raider | 4.6 | 4.7 | 4.6 | 10.9 | 3.7 | ork_gunwagon_killkannon | 10 x 16 |
| Dark Eldar | great_beast | 3.2 | 3.2 | 3.8 | 10.3 | 3.8 | ork_alphasquiguniq_base | 2.5 x 3.5 |
| Dark Eldar | talos | 4.2 | 3.8 | 4.2 | 5.6 | - | ork_deffdread_megablasta | 4 x 4 |
| Dark Eldar | reaver | 1.9 | 2.5 | 1.9 | 5.1 | 1.3 | - | - |
| Dark Eldar | hellion | 2.6 | 4.3 | 2.6 | 2.4 | 2.5 | ork_deffkopta_rokkit | 1 x 1 |
| Dark Eldar | drone | 0.6 | 2.5 | 0.6 | 2.5 | - | ork_bombsquig | 1 round |
| Dark Eldar | sybarite | 2.1 | 1.7 | 1.8 | 2.2 | 1.8 | ork_nob_standard | 2 round |
| Dark Eldar | warp_beast | 1.4 | 1.1 | 1.2 | 2.7 | 0.9 | ork_beastboy_thumpgun | 1.4 round |
| Dark Eldar | scourge | 2.3 | 1.3 | 2.2 | 2.1 | 1.9 | ork_stormboy_choppa | 1.4 round |
| Dark Eldar | haemonculus | 2.2 | 1.5 | 2.1 | 1.4 | 2.1 | ork_wurrboyuniq_base | 1.5 x 1.5 |
| Dark Eldar | archon | 2.4 | 1.8 | 2.3 | 1.0 | 2.3 | ork_warbossuniq_shokkrifle | 3 x 3 |
| Dark Eldar | beastmaster | 2.3 | 1.2 | 2.3 | 1.4 | 2.0 | ork_bbosssquiguniq_base | 1.5 x 4.3 |
| Dark Eldar | succubus | 2.2 | 1.2 | 2.0 | 1.3 | 1.9 | - | - |
| Dark Eldar | incubus | 2.2 | 1.2 | 2.3 | 1.2 | - | ork_meganob_kombiskorcha | 2.4 round |
| Dark Eldar | trueborn | 2.05 | 0.9 | 2.1 | 1.4 | 1.9 | ork_flashgitz_snazzgun | 1.6 round |
| Dark Eldar | warrior_cannon | 2.0 | 0.8 | 1.8 | 1.6 | 1.8 | ork_shootaboy_bigshoota | 1.4 round |
| Dark Eldar | wrack | 1.8 | 1.2 | 1.7 | 1.1 | 1.7 | ork_mekboy_standard | 2 round |
| Dark Eldar | mandrake | 1.9 | 1.0 | 1.9 | 1.1 | 1.9 | ork_wurrboybase_base | 1.5 x 1.5 |
| Dark Eldar | wych | 1.95 | 0.9 | 1.9 | 1.1 | 1.7 | ork_choppaboy_choppa | 1.4 round |
| Dark Eldar | warrior | 2.0 | 0.8 | 1.8 | 1.3 | 1.8 | ork_shootaboy_shoota_targetDummy | 1 round |
| Dark Eldar | slave | 1.7 | 0.6 | 1.4 | 0.8 | 1.0 | ork_gretchin_knife | 0.6 round |
| Chaos Daemons | brass_scorpion | 8.0 | 8.9 | 8.0 | 11.1 | - | ork_gorkanaut_megashoota | 8 x 8 |
| Chaos Daemons | slaughterer | 7.1 | 8.7 | 7.2 | 9.4 | 7.2 | ork_gunwagon_killkannon | 10 x 16 |
| Chaos Daemons | soul_grinder | 8.5 | 8.5 | 6.0 | 7.9 | 5.3 | ork_deffdread_megablasta | 4 x 4 |
| Chaos Daemons | changer | 6.2 | 11.1 | 7.0 | 4.8 | 4.7 | ork_wurrboyuniq_base | 1.5 x 1.5 |
| Chaos Daemons | juggernaut | 3.69 | 3.1 | 5.6 | 6.5 | 5.6 | ork_bbosssquiguniq_base | 1.5 x 4.3 |
| Chaos Daemons | bloodthirster | 7.0 | 3.8 | 7.4 | 4.9 | 4.4 | ork_warbossuniq_shokkrifle | 3 x 3 |
| Chaos Daemons | alpha_hound | 3.4 | 2.6 | 3.0 | 6.6 | 1.8 | ork_alphasquiguniq_base | 2.5 x 3.5 |
| Chaos Daemons | blight_drone | 2.45 | 4.4 | 2.4 | 3.7 | - | ork_deffkopta_rokkit | 1 x 1 |
| Chaos Daemons | tzeentch_herald | 2.73 | 3.2 | 2.9 | 3.7 | 1.7 | ork_wurrboybase_base | 1.5 x 1.5 |
| Chaos Daemons | screamer | 0.75 | 2.5 | 0.8 | 4.6 | - | ork_wurrboyjaw_uniq | 0.6 round |
| Chaos Daemons | fury | 3.2 | 3.2 | 3.3 | 2.7 | 2.1 | ork_stormboy_choppa | 1.4 round |
| Chaos Daemons | bloodreaper | 3.3 | 2.4 | 3.1 | 3.3 | 3.1 | - | - |
| Chaos Daemons | herald | 4.0 | 2.3 | 4.0 | 2.9 | - | - | - |
| Chaos Daemons | plaguebearer | 2.6 | 2.5 | 2.6 | 2.4 | 2.6 | ork_meganob_kombiskorcha | 2.4 round |
| Chaos Daemons | iridescent | 2.6 | 2.4 | 2.3 | 2.4 | 1.7 | - | - |
| Chaos Daemons | fiend | 3.0 | 1.4 | 3.0 | 4.0 | - | - | - |
| Chaos Daemons | bloodletter | 2.7 | 2.0 | 2.5 | 2.7 | 2.5 | ork_choppaboy_choppa | 1.4 round |
| Chaos Daemons | flesh_hound | 1.8 | 1.4 | 1.6 | 3.5 | 0.9 | ork_beastboy_thumpgun | 1.4 round |
| Chaos Daemons | blue_horror | 1.96 | 2.1 | 1.7 | 1.8 | 1.3 | ork_flashgitz_snazzgun | 1.6 round |
| Chaos Daemons | horror | 1.96 | 1.8 | 1.7 | 1.8 | 1.3 | ork_shootaboy_shoota_targetDummy | 1 round |
| Chaos Daemons | lost_soul | 0.8 | 0.8 | 0.8 | 1.7 | 0.8 | ork_mekboy_standard | 2 round |
| Chaos Daemons | daemonette | 2.26 | 1.3 | 2.2 | 1.0 | 2.2 | ork_nob_standard | 2 round |
| Chaos Daemons | brimstone | 1.0 | 1.0 | 0.9 | 0.9 | 0.7 | ork_bombsquig | 1 round |
| Chaos Daemons | nurgling | 1.0 | 0.8 | 0.7 | 0.6 | 0.7 | ork_gretchin_knife | 0.6 round |
| Tau Empire | devilfish | 4.1 | 7.5 | 4.1 | 11.3 | - | - | - |
| Tau Empire | hammerhead_ion | 4.5 | 7.5 | 4.5 | 9.5 | - | adm_skorpius_belleroscannon | 6 x 8 |
| Tau Empire | hammerhead | 4.5 | 7.5 | 4.5 | 9.5 | - | adm_skorpius_ferrumitecannon | 6 x 8 |
| Tau Empire | sky_ray | 4.5 | 7.5 | 4.5 | 9.4 | - | adm_dunecrawler_daedalus | 6.5 x 6.5 |
| Tau Empire | riptide | 10.0 | 4.9 | 10.0 | 9.0 | - | adm_knightcastellan_standard | 6.5 x 6.5 |
| Tau Empire | piranha_fusion | 1.9 | 5.6 | 1.9 | 5.7 | 1.9 | adm_ironstrider_cognislas | 2 x 3 |
| Tau Empire | piranha | 1.9 | 5.6 | 1.9 | 5.6 | 1.9 | adm_ironstrider_cognisauto | 2 x 3 |
| Tau Empire | crisis_suit | 3.7 | 3.3 | 3.7 | 3.0 | 3.4 | adm_kastelan_hvyphosphor | 2 x 2 |
| Tau Empire | broadside | 4.9 | 2.8 | 4.7 | 3.4 | 3.2 | adm_katadestroy_flamekataplasculv | 2.2 round |
| Tau Empire | crisis_suit_flamer | 3.7 | 3.3 | 3.7 | 2.9 | 3.4 | adm_kastelan_incencomb | 2 x 2 |
| Tau Empire | commander | 3.7 | 3.3 | 3.7 | 2.8 | 3.7 | adm_skimarshaluniq_base | 1 x 1 |
| Tau Empire | overseer | 3.0 | 3.1 | 3.2 | 2.8 | 2.3 | adm_tchpriestuniq_base | 1 round |
| Tau Empire | krootox | 3.0 | 2.2 | 3.2 | 3.1 | 3.0 | adm_katabreach_torsioncannon | 2.2 round |
| Tau Empire | vespid | 2.5 | 3.1 | 2.5 | 2.2 | 1.9 | adm_electropriest_gauntlets | 0.8 round |
| Tau Empire | ethereal | 2.2 | 1.7 | 3.0 | 1.8 | 2.1 | adm_tchnoarchuniq_base | 1 x 1 |
| Tau Empire | kroot | 2.4 | 1.2 | 2.1 | 2.2 | 2.0 | adm_sicarian_blades | 1.6 round |
| Tau Empire | kroot_shaper | 2.4 | 1.2 | 2.4 | 2.1 | 2.4 | adm_sicarianalpha_claw | 1.6 round |
| Tau Empire | builder | 1.35 | 1.3 | 1.2 | 1.6 | - | adm_datasmith_standard | 1 round |
| Tau Empire | pathfinder_rail | 2.0 | 1.0 | 2.6 | 1.7 | 1.5 | adm_skiranger_arquebus | 0.7 round |
| Tau Empire | pathfinder | 2.0 | 1.1 | 1.5 | 1.5 | 1.5 | adm_skirangeralpha_galvrifle | 0.7 round |
| Tau Empire | shasui | 2.05 | 1.0 | 2.1 | 1.0 | 2.0 | adm_skivanguardalpha_radium | 0.7 round |
| Tau Empire | fire_warrior_carbine | 2.0 | 1.0 | 2.1 | 0.9 | 1.9 | adm_skivanguard_plasmacaliv | 0.7 round |
| Tau Empire | fire_warrior | 2.0 | 1.0 | 2.5 | 0.9 | 1.9 | adm_skivanguard_radium | 0.7 round |
| Tau Empire | marker_drone | 0.7 | 0.7 | 0.7 | 0.8 | - | - | - |
| Imperial Guard | baneblade | 7.3 | 14.4 | 7.3 | 16.7 | - | adm_knightcastellan_standard | 6.5 x 6.5 |
| Imperial Guard | basilisk | 5.5 | 6.6 | 5.5 | 12.8 | 3.8 | adm_skorpius_belleroscannon | 6 x 8 |
| Imperial Guard | leman_russ_vanquisher | 4.8 | 6.1 | 4.8 | 12.5 | - | adm_dunecrawler_neutronlaser | 6.5 x 6.5 |
| Imperial Guard | leman_russ | 4.8 | 6.1 | 4.8 | 9.1 | - | adm_dunecrawler_eradicbeamer | 6.5 x 6.5 |
| Imperial Guard | hydra | 5.9 | 6.2 | 5.9 | 8.6 | 5.9 | adm_dunecrawler_daedalus | 6.5 x 6.5 |
| Imperial Guard | chimera | 4.2 | 6.2 | 4.2 | 7.9 | - | - | - |
| Imperial Guard | heavy_bolter_team | 2.0 | 3.0 | 1.5 | 3.0 | 1.4 | adm_katabreach_hvyarcrifle | 2.2 round |
| Imperial Guard | lascannon_team | 1.9 | 2.3 | 1.4 | 3.3 | 1.3 | adm_katabreach_torsioncannon | 2.2 round |
| Imperial Guard | ogryn | 2.75 | 1.7 | 2.4 | 2.7 | 2.4 | adm_electropriest_gauntlets | 0.8 round |
| Imperial Guard | rough_rider_sergeant | 3.45 | 1.1 | 3.7 | 3.0 | 2.8 | adm_sicarianalpha_claw | 1.6 round |
| Imperial Guard | rough_rider | 3.4 | 1.1 | 3.6 | 3.0 | 2.7 | adm_sicarian_blades | 1.6 round |
| Imperial Guard | enginseer | 2.15 | 1.5 | 2.4 | 1.5 | 1.9 | adm_tchpriestuniq_base | 1 round |
| Imperial Guard | general | 2.2 | 1.5 | 2.2 | 1.2 | 2.2 | adm_skimarshaluniq_base | 1 x 1 |
| Imperial Guard | psyker | 2.1 | 1.4 | 2.8 | 1.2 | 1.8 | adm_tchnoarchuniq_base | 1 x 1 |
| Imperial Guard | commissar | 2.05 | 1.0 | 2.1 | 1.6 | 2.1 | - | - |
| Imperial Guard | kasrkin_flamer | 1.95 | 1.1 | 2.0 | 1.2 | 1.9 | adm_katadestroy_flamekataplasculv | 2.2 round |
| Imperial Guard | kasrkin | 1.95 | 1.0 | 2.0 | 0.9 | 1.9 | adm_katadestroy_gravcannon | 2.2 round |
| Imperial Guard | kasrkin_plasma | 1.95 | 1.0 | 2.0 | 0.9 | 1.9 | adm_katadestroy_kataplasculv | 2.2 round |
| Tyranids | norn_emissary | 7.992 | 7.8 | 7.6 | 10.5 | 7.1 | - | - |
| Tyranids | trygon | 7.549 | 6.6 | 6.7 | 11.0 | 6.7 | ork_gorkanaut_megashoota | 8 x 8 |
| Tyranids | swarmlord | 5.315 | 5.7 | 5.5 | 7.9 | 5.1 | ork_bbosssquiguniq_base | 1.5 x 4.3 |
| Tyranids | carnifex | 5.115 | 4.6 | 5.1 | 8.6 | 3.8 | ork_deffdread_megablasta | 4 x 4 |
| Tyranids | old_one_eye | 5.705 | 4.9 | 6.0 | 7.6 | 4.2 | ork_alphasquiguniq_base | 2.5 x 3.5 |
| Tyranids | biovore | 4.814 | 4.4 | 4.8 | 6.7 | 3.6 | ork_gunwagon_killkannon | 10 x 16 |
| Tyranids | hive_tyrant | 5.035 | 3.0 | 4.7 | 8.3 | 4.7 | ork_warbossuniq_shokkrifle | 3 x 3 |
| Tyranids | norn | 4.562 | 4.1 | 4.5 | 5.5 | 3.7 | - | - |
| Tyranids | lictor | 3.821 | 2.7 | 3.4 | 5.2 | 2.3 | ork_mekboy_standard | 2 round |
| Tyranids | tyranid_warrior | 2.952 | 2.5 | 3.0 | 5.5 | 3.0 | ork_nob_standard | 2 round |
| Tyranids | ravener | 2.852 | 2.5 | 2.5 | 4.1 | 2.5 | ork_deffkopta_rokkit | 1 x 1 |
| Tyranids | broodlord | 2.694 | 3.3 | 2.8 | 3.1 | 2.7 | - | - |
| Tyranids | genestealer | 1.924 | 2.3 | 2.0 | 2.2 | 1.9 | ork_beastboy_thumpgun | 1.4 round |
| Tyranids | hormagaunt | 1.45 | 1.3 | 1.2 | 2.3 | 1.2 | ork_stormboy_choppa | 1.4 round |
| Tyranids | termagant | 1.409 | 0.9 | 1.2 | 2.9 | 1.2 | ork_shootaboy_shoota_targetDummy | 1 round |
| Tyranids | zoanthrope | 3.234 | 1.0 | 3.2 | 1.7 | 3.2 | ork_wurrboyjaw_uniq | 1.5 x 1.5 |
| Tyranids | ripper_swarm | 1.2 | 0.7 | 1.7 | 1.1 | - | ork_gretchin_knife | 0.6 round |
| Tyranids | spore_mines | 1.851 | 0.6 | 1.8 | 0.7 | - | ork_bombsquig | 1 round |

</details>
