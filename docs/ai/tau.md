# Tau Empire: the computer player

Tau: keep their distance. Kroot in front, Fire Warriors behind, many turrets.

Mechanicus rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-tau/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 6 to 8 | 1 Pathfinders, 1 Fire Warrior Strike Team; 2 Pathfinders; 2 Fire Warrior Strike Team |
| early | 7 to 9 | 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Pathfinders; 2 Fire Warrior Strike Team |
| early mid game | 8 to 10 | 2 Fire Warrior Strike Team; 1 Krootox Riders, 1 Kroot Carnivores; 2 Broadside Battlesuits; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Pathfinders |
| mid game | 9 to 11 | 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Krootox Riders, 1 Kroot Carnivores; 2 Broadside Battlesuits; 1 Crisis Battlesuits; 1 Piranha; 1 Vespid Stingwings; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Fire Warrior Strike Team |
| from the late mid game | 10 to 12 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **armour**: 1 Hammerhead; 2 Broadside Battlesuits; 1 Krootox Riders, 1 Kroot Carnivores; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Sky Ray
- **suits**: 1 Crisis Battlesuits; 2 Broadside Battlesuits; 1 Krootox Riders, 1 Kroot Carnivores
- **kauyon**: 1 Krootox Riders, 1 Kroot Carnivores; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Vespid Stingwings; 1 Piranha; 2 Broadside Battlesuits; 1 Sky Ray

Turrets it wants, phase by phase: small ones 2, 3, 5, 8, 10, 11, 13.

## Before: with the donor's build order

35 computer players, 276 minutes of play.

Made: Pathfinders 71, Fire Warrior Strike Team 67, Tau Commander 21, Krootox Riders 15, Broadside Battlesuits 13, Crisis Battlesuits 12, Ethereal 12, Hammerhead 9, Piranha 7, Vespid Stingwings 7, Kroot Carnivores 5, Sky Ray 5, Riptide 4, Hammerhead 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 5, Diving Strike 9, Hit and Run 3, Jet Pack Jump 6, Markerlights 17, Missile Salvo 7, Photon Grenades 11, Trample 4. That is all of them.

## In matches with its own build order

9 computer players, 187 minutes of play.

Made: Fire Warrior Strike Team 85, Pathfinders 56, Broadside Battlesuits 35, Kroot Carnivores 34, Krootox Riders 17, Tau Commander 10, Sky Ray 10, Riptide 9, Hammerhead 7, Piranha 4, Crisis Battlesuits 3, Vespid Stingwings 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 81, Diving Strike 15, Hit and Run 16, Jet Pack Jump 6, Markerlights 165, Missile Salvo 29, Photon Grenades 193, Trample 22. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **51 %** ±1 | 67 | 54 | 42 | 47 | 45 | 58 | 58 | 68 | 20 |
| medium | before | **31 %** ±1 | 19 | 24 | 26 | 36 | 49 | 34 | 29 | 49 | 10 |
| hard | its own | **40 %** ±1 | 46 | 38 | 30 | 39 | 47 | 41 | 50 | 62 | 8 |
| hard | before | **35 %** ±1 | 25 | 20 | 31 | 45 | 56 | 38 | 42 | 51 | 10 |
| insane | its own | **41 %** ±1 | 42 | 33 | 41 | 50 | 41 | 42 | 54 | 50 | 19 |
| insane | before | **39 %** ±1 | 30 | 23 | 44 | 46 | 51 | 42 | 50 | 44 | 19 |
