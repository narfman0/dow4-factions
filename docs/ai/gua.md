# Imperial Guard: the computer player

Imperial Guard: mass and artillery. Infantry Platoons with Castellan and Commissar, Heavy Weapons Teams.

Mechanicus rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-guard/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 6 to 8 | 2 Cadian Infantry Platoon; 2 Cadian Shock Troops |
| early | 7 to 9 | 2 Cadian Infantry Platoon; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Shock Troops; 1 Rough Riders |
| early mid game | 8 to 10 | 2 Heavy Weapons Team; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Infantry Platoon; 2 Kasrkin |
| mid game | 9 to 11 | 2 Heavy Weapons Team; 2 Kasrkin; 1 Armoured Sentinels; 1 Scout Sentinel; 2 Ogryns; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Infantry Platoon; 1 Rough Riders |
| from the late mid game | 10 to 12 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **tanks**: 1 Leman Russ; 1 Rogal Dorn Battle Tank; 1 Chimera, 1 Cadian Shock Troops
- **artillery**: 1 Basilisk; 2 Heavy Weapons Team; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 1 Leman Russ
- **regiment**: 2 Kasrkin; 2 Ogryns; 1 Chimera, 1 Cadian Shock Troops; 1 Leman Russ; 2 Cadian Infantry Platoon, 1 Commissar; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 1 Scout Sentinel

Turrets it wants, phase by phase: small ones 2, 3, 5, 6, 7, 8, 9.

## Before: with the donor's build order

20 computer players, 192 minutes of play.

Made: Cadian Shock Troops 57, Cadian Infantry Platoon 32, Kasrkin 10, Baneblade 10, Primaris Psyker 8, Lord General 8, Commissar 7, Heavy Weapons Team 7, Leman Russ 6, Chimera 5, Cadian Castellan 4, Scout Sentinel 4, Armoured Sentinels 4, Ogryns 4, Rough Riders 4, Basilisk 4, Leman Russ Vanquisher 4, Rogal Dorn Battle Tank 3.

Never: none, it made every unit of its lists.

Abilities of its own it used: Earthshaker Salvo 15, For Cadia! 9, Frag Grenades 13, Fresh Recruits 94, Iron Discipline 7, Lance Charge 11, Lead by Example 4, Overcharged Shot 14, Overwatch 10, Smoke Launchers 15, Stand Fast! 14, Storm Assault 7, Suppressing Fire 10, Target Spotted 13, Thick Skulls 8. That is all of them.

## In matches with its own build order

13 computer players, 248 minutes of play.

Made: Cadian Infantry Platoon 84, Cadian Shock Troops 59, Kasrkin 28, Heavy Weapons Team 22, Ogryns 21, Cadian Castellan 18, Lord General 17, Leman Russ 16, Commissar 14, Armoured Sentinels 7, Rough Riders 6, Baneblade 6, Chimera 6, Basilisk 1, Rogal Dorn Battle Tank 1.

Never: Scout Sentinel.

Abilities of its own it used: Earthshaker Salvo 3, For Cadia! 41, Frag Grenades 211, Fresh Recruits 1088, Iron Discipline 14, Lance Charge 9, Lead by Example 18, Overcharged Shot 27, Overwatch 17, Smoke Launchers 44, Stand Fast! 19, Storm Assault 78, Suppressing Fire 53, Thick Skulls 46. Not seen: Target Spotted.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **50 %** ±1 | 66 | 40 | 39 | 52 | 56 | 59 | 50 | 72 | 21 |
| medium | before | **30 %** ±1 | 16 | 10 | 17 | 49 | 56 | 38 | 24 | 43 | 12 |
| hard | its own | **46 %** ±1 | 39 | 41 | 44 | 47 | 56 | 50 | 54 | 68 | 10 |
| hard | before | **39 %** ±1 | 26 | 23 | 43 | 48 | 56 | 48 | 42 | 56 | 11 |
| insane | its own | **48 %** ±1 | 41 | 35 | 52 | 56 | 57 | 49 | 57 | 60 | 26 |
| insane | before | **44 %** ±1 | 22 | 20 | 48 | 62 | 66 | 49 | 49 | 50 | 26 |
