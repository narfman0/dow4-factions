# Death Guard: the computer player

Death Guard: slow, and give nothing back. Poxwalkers in front, Plague Marines behind, turrets at the points.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-death-guard/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Poxwalkers; 1 Plague Marines, 1 Poxwalkers |
| early | 3 to 5 | 1 Plague Marines, 1 Poxwalkers; 2 Poxwalkers; 1 Plague Spewers |
| early mid game | 4 to 7 | 1 Plague Marines, 1 Poxwalkers; 1 Plague Spewers; 1 Melta Plague Marines, 1 Plague Marines; 1 Plague Cleavers |
| mid game | 6 to 8 | 2 Blightlord Terminators; 2 Plaguebearers; 1 Blight Drones; 1 Plague Hulk; 1 Melta Plague Marines, 1 Plague Marines; 1 Plague Cleavers; 1 Plague Marines, 1 Poxwalkers; 1 Plague Spewers; 2 Poxwalkers; 1 Blight Launchers |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **blightlords**: 2 Plaguebearers; 1 Plague Dreadnought; 2 Blightlord Terminators; 1 Chaos Land Raider
  - squad upgrades first: Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Daemonforged Weapons I, Blooded Warband, Swift Conquest I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **hulks**: 1 Plague Dreadnought; 1 Plague Spewers; 1 Plague Hulk
  - squad upgrades first: Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Daemonforged Weapons I, Daemonic Wards, Dreadnought Hide
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **rot**: 1 Plague Spewers; 1 Chaos Predator; 2 Plaguebearers; 1 Plague Dreadnought; 1 Blight Drones; 1 Plague Marines, 1 Poxwalkers
  - squad upgrades first: Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Daemonic Wards, Blooded Engines, Swift Conquest I
  - stratagems, the first ones first: Dark Favour, Warp Storm

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 6, 6, 6, 6.

## Before: with the donor's build order

37 computer players, 535 minutes of play.

Made: Plague Marines 71, Poxwalkers 69, Plague Cleavers 42, Lord of Contagion 38, Melta Plague Marines 38, Plaguebearers 30, Plague Dreadnought 27, Blightlord Terminators 20, Blight Drones 14, Mortarion 12, Plague Hulk 7, Herald of Nurgle 6, Chaos Predator 6, avatar 5, Chaos Land Raider 5, Blight Launchers 5, Plague Champion 4, Malignant Plaguecaster 4, Chaos Vindicator 2, Rot Raptors 1.

Never: Plague Spewers.

Abilities of its own it used: Blight Shell 1, Corroding Fog 4, Creeping Rot 77, Death Lord's Endurance 3, Filth-Caked Blades 9, Fire Frenzy 14, Smoke Launchers 2, Unfeeling March 39, Warp Step 1. That is all of them.

## In matches with its own build order

7 computer players, 147 minutes of play, most of them with earlier versions of the table.

Made: Poxwalkers 40, Plaguebearers 33, Plague Dreadnought 29, Plague Spewers 25, Plague Marines 24, Chaos Predator 18, Blight Drones 12, Lord of Contagion 11, Melta Plague Marines 8, Plague Cleavers 8, Mortarion 6, Plague Hulk 6, Blight Launchers 5, Chaos Land Raider 4, Blightlord Terminators 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Blight Shell 6, Corroding Fog 11, Creeping Rot 1018, Death Lord's Endurance 6, Filth-Caked Blades 23, Fire Frenzy 93, Smoke Launchers 63, Unfeeling March 198. Not seen: Warp Step.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **57 %** ±1 | 56 | 58 | 59 | 56 | 54 | 69 | 68 | 65 | 25 |
| medium | before | **42 %** ±1 | 38 | 41 | 46 | 46 | 40 | 55 | 50 | 46 | 18 |
| hard | its own | **58 %** ±1 | 73 | 56 | 53 | 56 | 49 | 68 | 76 | 71 | 16 |
| hard | before | **47 %** ±1 | 58 | 53 | 47 | 37 | 38 | 57 | 60 | 59 | 11 |
| insane | its own | **57 %** ±1 | 66 | 68 | 58 | 50 | 42 | 60 | 74 | 59 | 34 |
| insane | before | **53 %** ±1 | 47 | 54 | 59 | 56 | 47 | 56 | 70 | 55 | 29 |
