# Imperial Guard: the computer player

Imperial Guard: mass and artillery. Infantry Platoons with Castellan and Commissar, Heavy Weapons Teams.

Mechanicus rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-guard/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 6 to 8 | 2 Cadian Infantry Platoon; 2 Cadian Shock Troops |
| early | 7 to 9 | 2 Cadian Infantry Platoon; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Shock Troops; 1 Rough Riders |
| early mid game | 8 to 10 | 2 Heavy Weapons Team; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Infantry Platoon; 2 Kasrkin |
| mid game | 9 to 11 | 2 Heavy Weapons Team; 1 Armoured Sentinels; 2 Kasrkin; 1 Scout Sentinel; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 2 Ogryns; 2 Cadian Infantry Platoon, 1 Commissar; 2 Cadian Infantry Platoon; 1 Rough Riders |
| from the late mid game | 10 to 12 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **tanks**: 1 Leman Russ; 1 Rogal Dorn Battle Tank; 1 Chimera, 1 Cadian Shock Troops
  - squad upgrades first: Expanded Sentinel Squadron, Full Sentinel Squadron, Reinforced Squad, Full Squad
  - research first: Enginseer Detachment I, Efficient Logistics, Vehicle Weapon Calibration, Cadian Marksmanship
  - stratagems, the first ones first: Earthshaker Barrage, Smoke Barrage
- **artillery**: 1 Basilisk; 2 Heavy Weapons Team; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 1 Leman Russ
  - squad upgrades first: Second Gun Crew, Full Gun Battery, Lascannon, Grenade Launcher
  - research first: Enginseer Detachment I, Efficient Logistics, Reinforced Heavy Teams, Full Heavy Teams
  - stratagems, the first ones first: Earthshaker Barrage, Smoke Barrage
- **regiment**: 2 Kasrkin; 2 Ogryns; 1 Chimera, 1 Cadian Shock Troops; 1 Leman Russ; 2 Cadian Infantry Platoon, 1 Commissar; 1 Cadian Infantry Platoon, 1 Cadian Shock Troops, 1 Cadian Castellan; 1 Scout Sentinel
  - squad upgrades first: Kasrkin Flamers, Reinforced Kasrkin Squad, Full Kasrkin Squad, Kasrkin Plasma Guns
  - research first: Enginseer Detachment I, Efficient Logistics, Reinforced Heavy Teams, Full Heavy Teams
  - stratagems, the first ones first: Smoke Barrage, Earthshaker Barrage

Turrets it wants, phase by phase: small ones 2, 3, 5, 6, 7, 8, 9.

## Before: with the donor's build order

20 computer players, 192 minutes of play.

Made: Cadian Shock Troops 57, Cadian Infantry Platoon 32, Kasrkin 10, Baneblade 10, Primaris Psyker 8, Lord General 8, Commissar 7, Heavy Weapons Team 7, Leman Russ 6, Chimera 5, Cadian Castellan 4, Scout Sentinel 4, Armoured Sentinels 4, Ogryns 4, Rough Riders 4, Basilisk 4, Leman Russ Vanquisher 4, Rogal Dorn Battle Tank 3.

Never: none, it made every unit of its lists.

Abilities of its own it used: Earthshaker Salvo 15, For Cadia! 9, Frag Grenades 13, Fresh Recruits 94, Iron Discipline 7, Lance Charge 11, Lead by Example 4, Overcharged Shot 14, Overwatch 10, Smoke Launchers 15, Stand Fast! 14, Storm Assault 7, Suppressing Fire 10, Target Spotted 13, Thick Skulls 8. That is all of them.

## In matches with its own build order

29 computer players, 516 minutes of play, most of them with earlier versions of the table.

Made: Cadian Infantry Platoon 275, Cadian Shock Troops 163, Heavy Weapons Team 114, Kasrkin 104, Ogryns 57, Cadian Castellan 52, Leman Russ 48, Commissar 47, Lord General 45, Rough Riders 26, Chimera 24, Baneblade 22, Basilisk 21, Armoured Sentinels 16, Scout Sentinel 10, Rogal Dorn Battle Tank 8.

Never: none, it made every unit of its lists.

Abilities of its own it used: Earthshaker Salvo 84, For Cadia! 109, Frag Grenades 444, Fresh Recruits 3119, Iron Discipline 47, Lance Charge 43, Lead by Example 50, Overcharged Shot 105, Overwatch 39, Smoke Launchers 128, Stand Fast! 78, Storm Assault 229, Suppressing Fire 218, Target Spotted 17, Thick Skulls 105. That is all of them.

## In matches it falls more often

In matches in which everybody is given money, on hard, this faction still loses its headquarters more often than the others: six of thirteen slots between minute 10 and 20 after the repair of 31 December, eight of eight before it. Without gifts one of six slots lost it, at minute 18. Two reasons that are not repaired: a computer player buys one thing a round however rich it is, and this faction's squads are cheap and take several purchases each; and its buildings need a builder on the spot. The simulator knows neither: at minute 10 it gives this faction about a third more army than a match does (110 against 81). Its share of wins below is therefore too high; by how much is not measured.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **52 %** ±1 | 70 | 43 | 37 | 55 | 53 | 59 | 54 | 71 | 22 |
| medium | before | **30 %** ±1 | 16 | 11 | 17 | 49 | 55 | 39 | 24 | 43 | 12 |
| hard | its own | **48 %** ±1 | 40 | 45 | 47 | 54 | 57 | 52 | 59 | 72 | 11 |
| hard | before | **39 %** ±1 | 26 | 23 | 43 | 48 | 56 | 48 | 42 | 56 | 11 |
| insane | its own | **48 %** ±1 | 36 | 33 | 54 | 55 | 59 | 50 | 58 | 57 | 24 |
| insane | before | **44 %** ±1 | 22 | 20 | 48 | 62 | 65 | 49 | 49 | 50 | 26 |
