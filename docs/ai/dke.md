# Dark Eldar: the computer player

Dark Eldar: raids. Wyches, Reaver Jetbikes and Hellions hit weak spots and leave early.

Ork rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-dark-eldar/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 6 to 7 | 2 Wyches, 1 Kabalite Warriors; 2 Wyches |
| early | 7 to 8 | 2 Wyches, 1 Kabalite Warriors; 2 Kabalite Warriors; 2 Wyches |
| early mid game | 8 to 10 | 2 Hellions; 2 Scourges; 2 Incubi; 2 Wyches, 1 Kabalite Warriors; 2 Kabalite Warriors; 2 Reaver Jetbikes; 2 Kabalite Trueborn, 1 Wyches |
| mid game | 9 to 11 | 2 Hellions; 2 Incubi; 2 Scourges; 2 Reaver Jetbikes; 2 Kabalite Trueborn, 1 Wyches; 2 Khymerae Pack; 2 Wyches, 1 Kabalite Warriors; 1 Mandrake, 1 Wyches; 2 Kabalite Warriors; 2 Shredder Drones |
| from the late mid game | 11 to 13 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **raiders**: 2 Incubi; 1 Raider, 1 Kabalite Warriors; 1 Talos, 1 Wyches; 2 Kabalite Trueborn, 1 Wyches
  - squad upgrades first: More Incubi, Disintegrator Cannon, Dark Lance, Haywire Blaster
  - research first: Trueborn Levy, Honed Blades, Night Shields I, Raider Plating
  - stratagems, the first ones first: Dark Lance Barrage, Soul Harvest, Drone Swarm
- **wings**: 2 Hellions; 2 Scourges; 2 Reaver Jetbikes
  - squad upgrades first: More Hellions, More Scourges, Sybarite
  - research first: Night Shields I, Honed Blades, Trueborn Levy, Self-Mending Hulls
  - stratagems, the first ones first: Soul Harvest, Dark Lance Barrage, Drone Swarm
- **coven**: 1 Talos, 1 Wyches; 2 Incubi; 1 Alpha Khymera, 1 Khymerae Pack; 2 Khymerae Pack; 1 Wrack, 2 Wyches
  - squad upgrades first: More Incubi, Haywire Blaster, Macro-Scalpels, Heat Lance
  - research first: Honed Blades, Trueborn Levy, Night Shields I, Kabal Muster
  - stratagems, the first ones first: Soul Harvest, Dark Lance Barrage, Drone Swarm

Turrets it wants, phase by phase: large ones 3, 4, 4, 5, 6, 6, 6.

## Before: with the donor's build order

28 computer players, 248 minutes of play.

Made: Wyches 105, Kabalite Warriors 50, Reaver Jetbikes 27, Khymerae Pack 21, Archon 16, Beastmaster 15, Succubus 12, Talos 8, Kabalite Trueborn 8, Hellions 7, Haemonculus 7, Wrack 6, Incubi 5, Raider 5, Mandrake 4, Dais of Destruction 4, Talos 4, Scourges 4, Alpha Khymera 2.

Never: Shredder Drones.

Abilities of its own it used: Combat Drugs 22, Dulled Nerves 5, Hit and Run 10, Lance Volley 5, Night Veil 6, Perfect Stroke 6, Pounce 31, Reap 18. That is all of them.

## In matches with its own build order

5 computer players, 103 minutes of play, most of them with earlier versions of the table.

Made: Wyches 123, Kabalite Warriors 71, Incubi 31, Talos 22, Reaver Jetbikes 17, Shredder Drones 14, Scourges 11, Archon 10, Raider 10, Wrack 8, Khymerae Pack 6, Kabalite Trueborn 4, Hellions 4, Mandrake 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Combat Drugs 84, Hit and Run 9, Lance Volley 15, Night Veil 24, Perfect Stroke 100, Pounce 11, Reap 38. Not seen: Dulled Nerves.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **49 %** ±1 | 65 | 53 | 43 | 36 | 46 | 57 | 57 | 63 | 18 |
| medium | before | **49 %** ±1 | 65 | 52 | 40 | 42 | 46 | 60 | 56 | 68 | 13 |
| hard | its own | **47 %** ±1 | 56 | 42 | 40 | 37 | 59 | 55 | 59 | 61 | 12 |
| hard | before | **40 %** ±1 | 56 | 35 | 30 | 32 | 45 | 52 | 43 | 58 | 4 |
| insane | its own | **52 %** ±1 | 55 | 40 | 43 | 59 | 60 | 53 | 66 | 60 | 27 |
| insane | before | **38 %** ±1 | 49 | 28 | 33 | 36 | 42 | 39 | 52 | 45 | 14 |
