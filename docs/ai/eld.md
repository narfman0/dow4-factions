# Eldar: the computer player

Eldar: the right specialist for each enemy. Banshees against infantry, Fire Dragons against tanks, Dark Reapers behind.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-eldar/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Guardian Defenders; 1 Rangers; 1 Howling Banshees |
| early | 3 to 5 | 1 Howling Banshees; 1 Guardian Defenders; 1 Storm Guardians |
| early mid game | 4 to 7 | 1 Howling Banshees; 1 Guardian Defenders; 2 Fire Dragons; 1 Storm Guardians; 2 Striking Scorpions |
| mid game | 5 to 7 | 1 Dark Reapers, 1 Guardian Defenders; 2 Fire Dragons; 2 Striking Scorpions; 2 Jetbike Squadron; 1 Wraithguard; 1 War Walker; 1 Storm Guardians; 1 Howling Banshees; 1 Guardian Defenders |
| from the late mid game | 9 to 11 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **shrines**: 2 Striking Scorpions; 1 Dark Reapers, 1 Guardian Defenders; 1 Howling Banshees; 2 Fire Dragons
  - squad upgrades first: Firepikes, Starshot Missiles, Exarch: Shuriken Cannon, Exarch: Executioner and Fusion Pistol
  - research first: Aspect Armour, Paths of War, Swift Claim, Aspect Mastery
  - stratagems, the first ones first: Path of the Warrior, Eldritch Storm
- **spirits**: 1 Wraithlord; 1 Wraithguard
  - squad upgrades first: Heavy Wraithcannon, D-Scythes
  - research first: Aspect Armour, Aspect Mastery, Spirit Stones, Swift Claim
  - stratagems, the first ones first: Path of the Warrior, Eldritch Storm
- **windriders**: 1 Falcon; 2 Jetbike Squadron; 2 Fire Dragons; 1 Wave Serpent, 1 Guardian Defenders
  - squad upgrades first: Firepikes
  - research first: Aspect Armour, Veteran Pilots, Swift Claim, `vehicle_listeningpost_toughness_1`
  - stratagems, the first ones first: Eldritch Storm, Path of the Warrior

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 5, 5, 5, 5.

## Before: with the donor's build order

22 computer players, 200 minutes of play.

Made: Howling Banshees 33, Guardian Defenders 24, Rangers 22, Fire Dragons 22, Farseer 17, Striking Scorpions 15, Wraithlord 14, Autarch 8, Warlock 7, Dark Reapers 7, Avatar of Khaine 6, Phoenix Lord 5, War Walker 4, Falcon 4, Wraithguard 3, Wave Serpent 3, Swooping Hawks 3, Jetbike Squadron 2, Fire Prism 2.

Never: Storm Guardians.

Abilities of its own it used: Banshee Howl 8, Crushing Stride 3, Fleet of Foot 4, Hit and Run 3, Hollow Armour 2, Holo-fields 4, Living Legend 3, Missile Salvo 2, Run Them Down 2. That is all of them.

## In matches with its own build order

6 computer players, 100 minutes of play, most of them with earlier versions of the table.

Made: Fire Dragons 36, Guardian Defenders 34, Wraithlord 25, Howling Banshees 24, Striking Scorpions 22, Rangers 18, Storm Guardians 15, Wave Serpent 12, Falcon 12, Farseer 11, Dark Reapers 9, Wraithguard 9, Jetbike Squadron 9, Phoenix Lord 6, War Walker 4.

Never: none, it made every unit of its lists.

Abilities of its own it used: Banshee Howl 78, Crushing Stride 59, Fleet of Foot 160, Hit and Run 6, Hollow Armour 12, Holo-fields 15, Living Legend 6, Missile Salvo 20, Run Them Down 9. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **60 %** ±1 | 52 | 65 | 65 | 66 | 54 | 65 | 66 | 74 | 36 |
| medium | before | **37 %** ±1 | 15 | 55 | 43 | 39 | 34 | 38 | 35 | 58 | 17 |
| hard | its own | **59 %** ±1 | 67 | 56 | 64 | 56 | 49 | 69 | 69 | 73 | 24 |
| hard | before | **38 %** ±1 | 33 | 58 | 45 | 28 | 26 | 42 | 44 | 60 | 7 |
| insane | its own | **59 %** ±1 | 74 | 76 | 64 | 46 | 34 | 61 | 75 | 61 | 38 |
| insane | before | **47 %** ±1 | 50 | 52 | 44 | 45 | 42 | 47 | 57 | 56 | 26 |
