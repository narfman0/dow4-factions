# Inquisition: the computer player

Inquisition: Storm Troopers hold the points, Grey Knights teleport into the fight.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-inquisition/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Inquisitorial Storm Troopers; 1 Grey Knight Squad; 1 Incinerator Squad |
| early | 3 to 5 | 1 Grey Knight Squad; 1 Incinerator Squad; 2 Inquisitorial Storm Troopers; 1 Death Cult Assassins |
| early mid game | 4 to 7 | 1 Grey Knight Squad; 1 Incinerator Squad; 1 Death Cult Assassins; 1 Purgation Squad |
| mid game | 6 to 8 | 1 Purifier Squad, 1 Grey Knight Squad; 2 Grey Knight Terminators; 1 Dreadknight; 1 Purgation Squad; 1 Grey Knight Squad; 1 Acolyte Marksmen, 1 Inquisitorial Storm Troopers; 1 Land Speeder Tempests; 1 Incinerator Squad; 1 Death Cult Assassins; 2 Inquisitorial Storm Troopers |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **terminators**: 2 Grey Knight Terminators; 1 Land Raider; 1 Purifier Squad, 1 Grey Knight Squad
- **dreadknights**: 1 Grey Knight Dreadnought; 1 Dreadknight; 2 Inquisitorial Storm Troopers
- **ordo**: 1 Razorback; 1 Purifier Squad, 1 Grey Knight Squad; 2 Inquisitorial Storm Troopers; 1 Purgation Squad; 1 Acolyte Marksmen, 1 Inquisitorial Storm Troopers

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

16 computer players, 162 minutes of play.

Made: Grey Knight Squad 26, Purifier Squad 25, Death Cult Assassins 23, Inquisitorial Storm Troopers 22, Purgation Squad 16, Grand Master 9, Grey Knight Dreadnought 6, Land Raider 5, Brother-Captain 4, Grey Knight Librarian 4, Interceptor Squad 3, Dreadknight 3, Inquisitor Lord 3, Acolyte Marksmen 2, Grey Knight Terminators 2, Land Speeder Tempests 2, Razorback 2, Predator 2, Supreme Grand Master 2.

Never: Incinerator Squad.

Abilities of its own it used: Aegis of Titan 2, Braced Fire 2, Hot-shot Volley 2, Perfect Stroke 2, Psybolt Volley 2, Psychic Shockwave 2, Purifying Fire 8, Smoke Launchers 3, Steady Aim 2, Teleport Strike 2. Not seen: Purging Heat.

## In matches with its own build order

4 computer players, 90 minutes of play.

Made: Inquisitorial Storm Troopers 35, Grey Knight Squad 18, Grey Knight Dreadnought 16, Dreadknight 13, Land Raider 12, Death Cult Assassins 10, Grey Knight Terminators 8, Incinerator Squad 7, Grand Master 7, Purifier Squad 7, Purgation Squad 6, Supreme Grand Master 5, Acolyte Marksmen 3, Razorback 3, Land Speeder Tempests 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Aegis of Titan 4, Braced Fire 25, Hot-shot Volley 169, Perfect Stroke 20, Psybolt Volley 58, Psychic Shockwave 44, Purging Heat 22, Purifying Fire 111, Smoke Launchers 5, Steady Aim 4, Teleport Strike 21. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **55 %** ±1 | 78 | 70 | 50 | 44 | 35 | 62 | 61 | 70 | 28 |
| medium | before | **49 %** ±1 | 59 | 80 | 35 | 34 | 37 | 56 | 48 | 67 | 25 |
| hard | its own | **43 %** ±1 | 60 | 43 | 50 | 37 | 26 | 50 | 54 | 63 | 6 |
| hard | before | **36 %** ±1 | 31 | 65 | 33 | 27 | 27 | 41 | 41 | 55 | 8 |
| insane | its own | **47 %** ±1 | 77 | 63 | 46 | 28 | 23 | 50 | 62 | 55 | 23 |
| insane | before | **44 %** ±1 | 53 | 50 | 43 | 35 | 41 | 45 | 57 | 53 | 22 |
