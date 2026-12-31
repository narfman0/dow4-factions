# Inquisition: the computer player

Inquisition: Storm Troopers hold the points, Grey Knights teleport into the fight.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-inquisition/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Inquisitorial Storm Troopers; 1 Grey Knight Squad; 1 Incinerator Squad |
| early | 3 to 5 | 1 Grey Knight Squad; 1 Incinerator Squad; 2 Inquisitorial Storm Troopers; 1 Death Cult Assassins |
| early mid game | 4 to 7 | 1 Grey Knight Squad; 1 Incinerator Squad; 1 Death Cult Assassins; 1 Purgation Squad |
| mid game | 6 to 8 | 1 Purifier Squad, 1 Grey Knight Squad; 1 Dreadknight; 2 Grey Knight Terminators; 1 Grey Knight Squad; 1 Purgation Squad; 1 Land Speeder Tempests; 1 Acolyte Marksmen, 1 Inquisitorial Storm Troopers; 1 Incinerator Squad; 2 Inquisitorial Storm Troopers; 1 Death Cult Assassins |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **terminators**: 2 Grey Knight Terminators; 1 Land Raider; 1 Purifier Squad, 1 Grey Knight Squad
  - squad upgrades first: Psycannon, Incinerator
  - research first: Warded Plate, Rites of Veterancy, Consecrated Armaments, Swift Capture
  - stratagems, the first ones first: Rites of Purity, Orbital Bombardment
- **dreadknights**: 1 Grey Knight Dreadnought; 1 Dreadknight; 2 Inquisitorial Storm Troopers
  - squad upgrades first: Psycannon, Incinerator
  - research first: Warded Plate, Walker Fortitude, Consecrated Armaments, Rites of Veterancy
  - stratagems, the first ones first: Rites of Purity, Orbital Bombardment
- **ordo**: 1 Razorback; 1 Purifier Squad, 1 Grey Knight Squad; 2 Inquisitorial Storm Troopers; 1 Purgation Squad; 1 Acolyte Marksmen, 1 Inquisitorial Storm Troopers
  - squad upgrades first: Heavy Psycannon, Psycannon, Incinerator
  - research first: Warded Plate, Warding Fields, Rites of Veterancy, Swift Capture
  - stratagems, the first ones first: Orbital Bombardment, Rites of Purity

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

16 computer players, 162 minutes of play.

Made: Grey Knight Squad 26, Purifier Squad 25, Death Cult Assassins 23, Inquisitorial Storm Troopers 22, Purgation Squad 16, Grand Master 9, Grey Knight Dreadnought 6, Land Raider 5, Brother-Captain 4, Grey Knight Librarian 4, Interceptor Squad 3, Dreadknight 3, Inquisitor Lord 3, Acolyte Marksmen 2, Grey Knight Terminators 2, Land Speeder Tempests 2, Razorback 2, Predator 2, Supreme Grand Master 2.

Never: Incinerator Squad.

Abilities of its own it used: Aegis of Titan 2, Braced Fire 2, Hot-shot Volley 2, Perfect Stroke 2, Psybolt Volley 2, Psychic Shockwave 2, Purifying Fire 8, Smoke Launchers 3, Steady Aim 2, Teleport Strike 2. Not seen: Purging Heat.

## In matches with its own build order

5 computer players, 107 minutes of play, most of them with earlier versions of the table.

Made: Inquisitorial Storm Troopers 41, Grey Knight Squad 28, Grey Knight Dreadnought 17, Land Raider 17, Grey Knight Terminators 14, Dreadknight 13, Death Cult Assassins 11, Purifier Squad 11, Grand Master 9, Incinerator Squad 7, Purgation Squad 7, Supreme Grand Master 6, Razorback 4, Acolyte Marksmen 3, Land Speeder Tempests 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Aegis of Titan 5, Braced Fire 27, Hot-shot Volley 197, Perfect Stroke 22, Psybolt Volley 102, Psychic Shockwave 45, Purging Heat 22, Purifying Fire 168, Smoke Launchers 6, Steady Aim 4, Teleport Strike 29. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **53 %** ±1 | 75 | 68 | 51 | 40 | 30 | 59 | 59 | 68 | 26 |
| medium | before | **49 %** ±1 | 58 | 80 | 36 | 34 | 37 | 57 | 48 | 67 | 24 |
| hard | its own | **43 %** ±1 | 59 | 44 | 51 | 36 | 24 | 48 | 54 | 63 | 5 |
| hard | before | **36 %** ±1 | 31 | 65 | 33 | 27 | 27 | 41 | 41 | 55 | 8 |
| insane | its own | **50 %** ±1 | 76 | 62 | 50 | 33 | 27 | 52 | 64 | 57 | 25 |
| insane | before | **45 %** ±1 | 53 | 50 | 43 | 36 | 42 | 46 | 57 | 53 | 23 |
