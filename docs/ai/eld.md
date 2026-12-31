# Eldar: the computer player

Eldar: the right specialist for each enemy. Banshees against infantry, Fire Dragons against tanks, Dark Reapers behind.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-eldar/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 3 | 1 Guardian Defenders; 1 Rangers; 1 Howling Banshees |
| early | 2 to 3 | 1 Howling Banshees; 1 Guardian Defenders; 1 Storm Guardians |
| early mid game | 3 to 5 | 1 Howling Banshees; 1 Guardian Defenders; 2 Fire Dragons; 1 Storm Guardians; 2 Striking Scorpions |
| mid game | 5 to 8 | 1 Dark Reapers, 1 Guardian Defenders; 2 Fire Dragons; 2 Striking Scorpions; 1 War Walker; 2 Jetbike Squadron; 1 Howling Banshees; 1 Wraithguard; 1 Guardian Defenders; 1 Storm Guardians |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **shrines**: 2 Striking Scorpions; 2 Fire Dragons; 1 Dark Reapers, 1 Guardian Defenders; 1 Howling Banshees
- **spirits**: 1 Wraithlord; 1 Wraithguard
- **windriders**: 1 Falcon; 2 Jetbike Squadron; 1 Wave Serpent, 1 Guardian Defenders; 2 Fire Dragons

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 5, 5, 5, 5.

## Before: with the donor's build order

22 computer players, 200 minutes of play.

Made: Howling Banshees 33, Guardian Defenders 24, Rangers 22, Fire Dragons 22, Farseer 17, Striking Scorpions 15, Wraithlord 14, Autarch 8, Warlock 7, Dark Reapers 7, Avatar of Khaine 6, Phoenix Lord 5, War Walker 4, Falcon 4, Wraithguard 3, Wave Serpent 3, Swooping Hawks 3, Jetbike Squadron 2, Fire Prism 2.

Never: Storm Guardians.

Abilities of its own it used: Banshee Howl 8, Crushing Stride 3, Fleet of Foot 4, Hit and Run 3, Hollow Armour 2, Holo-fields 4, Living Legend 3, Missile Salvo 2, Run Them Down 2. That is all of them.

## In matches with its own build order

4 computer players, 73 minutes of play.

Made: Fire Dragons 28, Guardian Defenders 25, Wraithlord 21, Rangers 15, Howling Banshees 15, Storm Guardians 14, Striking Scorpions 14, Falcon 9, Jetbike Squadron 9, Farseer 8, Wave Serpent 8, Wraithguard 8, Dark Reapers 7, Phoenix Lord 4, War Walker 4.

Never: none, it made every unit of its lists.

Abilities of its own it used: Banshee Howl 49, Crushing Stride 48, Fleet of Foot 130, Hit and Run 6, Hollow Armour 10, Holo-fields 14, Living Legend 4, Missile Salvo 20, Run Them Down 9. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **57 %** ±1 | 52 | 64 | 58 | 65 | 46 | 62 | 62 | 72 | 31 |
| medium | before | **37 %** ±1 | 15 | 55 | 43 | 39 | 35 | 38 | 36 | 59 | 17 |
| hard | its own | **54 %** ±1 | 67 | 48 | 62 | 52 | 40 | 65 | 63 | 69 | 18 |
| hard | before | **38 %** ±1 | 33 | 58 | 45 | 28 | 26 | 42 | 44 | 60 | 7 |
| insane | its own | **55 %** ±1 | 66 | 77 | 60 | 40 | 33 | 58 | 71 | 58 | 35 |
| insane | before | **47 %** ±1 | 49 | 52 | 44 | 45 | 42 | 48 | 57 | 56 | 25 |
