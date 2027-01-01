# Tau Empire: the computer player

Tau: keep their distance. Kroot in front, Fire Warriors behind, many turrets.

Mechanicus rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-tau/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 6 to 8 | 1 Pathfinders, 1 Fire Warrior Strike Team; 2 Pathfinders; 2 Fire Warrior Strike Team |
| early | 7 to 9 | 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Pathfinders; 2 Fire Warrior Strike Team |
| early mid game | 8 to 10 | 2 Fire Warrior Strike Team; 1 Krootox Riders, 1 Kroot Carnivores; 2 Broadside Battlesuits; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Pathfinders; 1 Devilfish, 2 Fire Warrior Strike Team |
| mid game | 9 to 11 | 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Piranha; 1 Vespid Stingwings; 1 Krootox Riders, 1 Kroot Carnivores; 2 Broadside Battlesuits; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 2 Fire Warrior Strike Team; 1 Crisis Battlesuits; 1 Devilfish, 2 Fire Warrior Strike Team |
| from the late mid game | 10 to 12 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **armour**: 1 Hammerhead; 2 Broadside Battlesuits; 1 Krootox Riders, 1 Kroot Carnivores; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Sky Ray
  - squad upgrades first: Smart Missiles, Expanded Broadside Team, Full Broadside Team, High-Yield Missile Pods
  - research first: Builder Drone Detachment I, Efficient Logistics, Expanded Heavy Teams, Full Heavy Teams
  - stratagems, the first ones first: Orbital Ion Strike, Stealth Field
- **suits**: 1 Crisis Battlesuits; 2 Broadside Battlesuits; 1 Krootox Riders, 1 Kroot Carnivores
  - squad upgrades first: Expanded Crisis Team, Full Crisis Team, Smart Missiles, Expanded Broadside Team
  - research first: Builder Drone Detachment I, Efficient Logistics, Expanded Heavy Teams, Full Heavy Teams
  - stratagems, the first ones first: Stealth Field, Orbital Ion Strike
- **kauyon**: 1 Krootox Riders, 1 Kroot Carnivores; 1 Kroot Carnivores, 2 Fire Warrior Strike Team; 1 Pathfinders, 1 Fire Warrior Strike Team; 1 Piranha; 1 Vespid Stingwings; 2 Broadside Battlesuits; 1 Sky Ray
  - squad upgrades first: Larger Kroot Kindred, Great Kroot Kindred, Expanded Strike Team, Full Strike Team
  - research first: Builder Drone Detachment I, Efficient Logistics, Expanded Strike Teams, Full Strike Teams
  - stratagems, the first ones first: Stealth Field, Orbital Ion Strike

Turrets it wants, phase by phase: small ones 2, 3, 5, 8, 10, 11, 13.

## Before: with the donor's build order

35 computer players, 276 minutes of play.

Made: Pathfinders 71, Fire Warrior Strike Team 67, Tau Commander 21, Krootox Riders 15, Broadside Battlesuits 13, Crisis Battlesuits 12, Ethereal 12, Hammerhead 9, Piranha 7, Vespid Stingwings 7, Kroot Carnivores 5, Sky Ray 5, Riptide 4, Hammerhead 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 5, Diving Strike 9, Hit and Run 3, Jet Pack Jump 6, Markerlights 17, Missile Salvo 7, Photon Grenades 11, Trample 4. That is all of them.

## In matches with its own build order

25 computer players, 455 minutes of play, most of them with earlier versions of the table.

Made: Fire Warrior Strike Team 292, Pathfinders 186, Kroot Carnivores 125, Broadside Battlesuits 116, Krootox Riders 74, Sky Ray 34, Tau Commander 30, Hammerhead 23, Riptide 22, Vespid Stingwings 21, Piranha 19, Crisis Battlesuits 10.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 277, Diving Strike 114, Hit and Run 62, Jet Pack Jump 15, Markerlights 530, Missile Salvo 79, Photon Grenades 691, Trample 142. That is all of them.

## In matches it falls more often

In matches in which everybody is given money, on hard, this faction still loses its headquarters more often than the others: six of thirteen slots between minute 10 and 20 after the repair of 31 December, seven of nine before it. Without gifts none of two slots did within 20 minutes. Two reasons that are not repaired: a computer player buys one thing a round however rich it is, and this faction's squads are cheap and take several purchases each; and its buildings need a builder on the spot. The simulator knows neither: at minute 10 it gives this faction about a third more army than a match does (101 against 80). Its share of wins below is therefore too high; by how much is not measured.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **50 %** ±1 | 65 | 39 | 42 | 56 | 46 | 56 | 54 | 69 | 19 |
| medium | before | **31 %** ±1 | 19 | 25 | 25 | 35 | 50 | 34 | 30 | 48 | 11 |
| hard | its own | **44 %** ±1 | 36 | 44 | 44 | 45 | 50 | 46 | 56 | 63 | 10 |
| hard | before | **35 %** ±1 | 25 | 20 | 31 | 45 | 56 | 38 | 42 | 51 | 10 |
| insane | its own | **41 %** ±1 | 38 | 29 | 49 | 43 | 46 | 43 | 54 | 50 | 18 |
| insane | before | **39 %** ±1 | 29 | 23 | 44 | 46 | 52 | 42 | 50 | 45 | 19 |
