# Death Guard: the computer player

Death Guard: slow, and give nothing back. Poxwalkers in front, Plague Marines behind, turrets at the points.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-death-guard/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Poxwalkers; 1 Plague Marines, 1 Poxwalkers |
| early | 3 to 5 | 1 Plague Marines, 1 Poxwalkers; 2 Poxwalkers; 1 Plague Spewers |
| early mid game | 4 to 7 | 1 Plague Marines, 1 Poxwalkers; 1 Plague Spewers; 1 Melta Plague Marines, 1 Plague Marines; 1 Plague Cleavers |
| mid game | 6 to 8 | 2 Blightlord Terminators; 1 Plague Hulk; 2 Plaguebearers; 1 Blight Drones; 1 Melta Plague Marines, 1 Plague Marines; 1 Plague Marines, 1 Poxwalkers; 1 Blight Launchers; 1 Plague Spewers; 2 Poxwalkers; 1 Plague Cleavers |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **blightlords**: 2 Plaguebearers; 2 Blightlord Terminators; 1 Plague Dreadnought; 1 Chaos Land Raider
- **hulks**: 1 Plague Dreadnought; 1 Plague Hulk; 1 Plague Spewers
- **rot**: 1 Chaos Predator; 2 Plaguebearers; 1 Plague Marines, 1 Poxwalkers; 1 Plague Spewers; 1 Plague Dreadnought; 1 Blight Drones

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 6, 6, 6, 6.

## Before: with the donor's build order

37 computer players, 535 minutes of play.

Made: Plague Marines 71, Poxwalkers 69, Plague Cleavers 42, Lord of Contagion 38, Melta Plague Marines 38, Plaguebearers 30, Plague Dreadnought 27, Blightlord Terminators 20, Blight Drones 14, Mortarion 12, Plague Hulk 7, Herald of Nurgle 6, Chaos Predator 6, avatar 5, Chaos Land Raider 5, Blight Launchers 5, Plague Champion 4, Malignant Plaguecaster 4, Chaos Vindicator 2, Rot Raptors 1.

Never: Plague Spewers.

Abilities of its own it used: Blight Shell 1, Corroding Fog 4, Creeping Rot 77, Death Lord's Endurance 3, Filth-Caked Blades 9, Fire Frenzy 14, Smoke Launchers 2, Unfeeling March 39, Warp Step 1. That is all of them.

## In matches with its own build order

5 computer players, 117 minutes of play.

Made: Poxwalkers 36, Plague Marines 22, Plague Dreadnought 22, Plaguebearers 21, Plague Spewers 11, Chaos Predator 10, Lord of Contagion 8, Plague Cleavers 7, Melta Plague Marines 6, Plague Hulk 6, Blight Launchers 5, Blight Drones 5, Mortarion 4, Chaos Land Raider 3, Blightlord Terminators 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Blight Shell 6, Corroding Fog 11, Creeping Rot 840, Death Lord's Endurance 4, Filth-Caked Blades 19, Fire Frenzy 76, Smoke Launchers 40, Unfeeling March 167. Not seen: Warp Step.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **51 %** ±1 | 57 | 61 | 48 | 47 | 45 | 63 | 63 | 58 | 22 |
| medium | before | **42 %** ±1 | 38 | 41 | 46 | 46 | 39 | 55 | 50 | 45 | 18 |
| hard | its own | **55 %** ±1 | 72 | 65 | 51 | 47 | 40 | 68 | 69 | 67 | 16 |
| hard | before | **47 %** ±1 | 58 | 53 | 47 | 37 | 38 | 57 | 60 | 59 | 11 |
| insane | its own | **54 %** ±1 | 63 | 66 | 55 | 43 | 44 | 61 | 72 | 55 | 30 |
| insane | before | **53 %** ±1 | 48 | 54 | 58 | 55 | 48 | 56 | 70 | 55 | 29 |
