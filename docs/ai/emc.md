# Emperor's Children: the computer player

Emperor's Children: duellists in front, noise behind. Flawless Blades, Daemonettes, Noise Marines.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-emperors-children/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Cultists; 1 Flawless Blades; 1 Emperor's Children Legionaries |
| early | 3 to 5 | 1 Flawless Blades; 1 Emperor's Children Legionaries; 1 Tormentors |
| early mid game | 4 to 7 | 1 Flawless Blades; 1 Emperor's Children Legionaries; 2 Daemonettes; 1 Tormentors; 2 Blastmasters |
| mid game | 5 to 7 | 1 Noise Marines, 1 Flawless Blades; 2 Daemonettes; 2 Blastmasters; 1 Fiends of Slaanesh; 1 Seducer; 1 Flawless Blades; 1 Chaos Terminators; 1 Emperor's Children Legionaries; 1 Tormentors |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **noise**: 2 Blastmasters; 1 Sonic Dreadnought; 1 Noise Marines, 1 Flawless Blades
  - squad upgrades first: Amplified Blastmasters, Blade Champion: Power Maul and Plasma Pistol, Blade Champion: Power Sword and Hand Flamer, Blastmasters
  - research first: Warp-Hardened Armour, Daemonforged Weapons I, Blooded Warband, Swift Conquest I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **court**: 2 Daemonettes; 1 Seducer; 1 Fiends of Slaanesh
  - squad upgrades first: Amplified Blastmasters
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, `vehicle_listeningpost_toughness_1`
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **perfection**: 1 Chaos Terminators; 1 Flawless Blades; 1 Chaos Land Raider; 2 Daemonettes
  - squad upgrades first: Reaper Autocannon, Heavy Flamer, Blade Champion: Power Maul and Plasma Pistol, Blade Champion: Power Sword and Hand Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, Daemonforged Weapons I
  - stratagems, the first ones first: Dark Favour, Warp Storm

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

10 computer players, 100 minutes of play.

Made: Cultists 17, Flawless Blades 16, Emperor's Children Legionaries 15, Daemonettes 11, Lord Exultant 8, Sonic Dreadnought 7, Fulgrim 5, Noise Marines 4, Blastmasters 4, Fiends of Slaanesh 4, Herald of Slaanesh 4, Chaos Terminators 3, Lord Kakophonist 3, Sorcerer of Slaanesh 3, Seducer 2, Chaos Predator 2, Chaos Vindicator 2, Raptors 1, Chaos Land Raider 1.

Never: Tormentors.

Abilities of its own it used: Fire Frenzy 1, Perfect Stroke 7, Phoenician's Perfection 3, Quicksilver 6, Rapture 1, Shattering Chord 1, Smoke Launchers 2, Stupefying Musk 26, Wall of Noise 1, Warp Step 1. That is all of them.

## In matches with its own build order

3 computer players, 65 minutes of play, most of them with earlier versions of the table.

Made: Flawless Blades 15, Chaos Land Raider 13, Daemonettes 12, Blastmasters 10, Cultists 8, Chaos Terminators 7, Emperor's Children Legionaries 6, Chaos Predator 6, Tormentors 6, Lord Exultant 5, Sonic Dreadnought 5, Fulgrim 3, Fiends of Slaanesh 3, Noise Marines 2, Seducer 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Fire Frenzy 16, Perfect Stroke 39, Phoenician's Perfection 3, Quicksilver 12, Rapture 40, Shattering Chord 60, Smoke Launchers 15, Stupefying Musk 17, Wall of Noise 11, Warp Step 16. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **55 %** ±1 | 35 | 62 | 64 | 65 | 50 | 60 | 61 | 68 | 32 |
| medium | before | **37 %** ±1 | 10 | 68 | 44 | 35 | 28 | 39 | 38 | 52 | 18 |
| hard | its own | **51 %** ±1 | 31 | 55 | 63 | 62 | 45 | 59 | 62 | 65 | 20 |
| hard | before | **40 %** ±1 | 29 | 60 | 44 | 36 | 34 | 46 | 47 | 60 | 10 |
| insane | its own | **61 %** ±1 | 77 | 84 | 68 | 43 | 35 | 66 | 77 | 63 | 39 |
| insane | before | **46 %** ±1 | 49 | 57 | 45 | 43 | 39 | 47 | 60 | 59 | 21 |
