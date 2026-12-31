# Tyranids: the computer player

Tyranids: a swarm from the first minute. Termagants, Hormagaunts, Genestealers.

Ork rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-tyranids/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | as the Ork computer player | 2 Hormagaunts, 1 Termagants; 3 Hormagaunts |
| early | as the Ork computer player | 2 Hormagaunts, 1 Termagants; 3 Hormagaunts; 2 Termagants |
| early mid game | as the Ork computer player | 3 Genestealers; 2 Hormagaunts, 1 Termagants; 2 Termagants; 2 Tyranid Warrior Brood, 1 Termagants |
| mid game | as the Ork computer player | 3 Genestealers; 2 Tyranid Warrior Brood, 1 Termagants; 1 Tyranid Warriors, 1 Hormagaunts; 2 Raveners; 2 Hormagaunts, 1 Termagants; 1 Zoanthropes, 1 Termagants; 2 Termagants; 2 Spore Mines |
| from the late mid game | as the Ork computer player | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **beasts**: 1 Carnifex, 1 Hormagaunts; 1 Tyranid Warriors, 1 Hormagaunts; 1 Barbed Strangler Carnifex, 1 Termagants
  - squad upgrades first: Bio-plasma, Call a Tyrant Guard, Strangler Cannon, Flamespurt
  - research first: Sharpened Talons, Layered Carapace, Hardened Chitin, Frugal Warriors
  - stratagems, the first ones first: Unleash the Hive Mind, Mycetic Spore Drop, Spore Mine Drift
- **swarm**: 3 Genestealers; 2 Hormagaunts, 1 Termagants; 3 Hormagaunts; 1 Carnifex, 1 Hormagaunts
  - squad upgrades first: Larger Brood, Teeming Brood, Acid Maw, Brood Leader
  - research first: Sharpened Talons, Frugal Broods, Hardened Chitin, Piercing Claws
  - stratagems, the first ones first: Unleash the Hive Mind, Mycetic Spore Drop, Spore Mine Drift
- **synapse**: 2 Tyranid Warrior Brood, 1 Termagants; 1 Tyranid Warriors, 1 Hormagaunts; 1 Barbed Strangler Carnifex, 1 Termagants; 1 Zoanthropes, 1 Termagants
  - squad upgrades first: Larger Brood, Teeming Brood, Spore Launcher, Impaler Cannon
  - research first: Potent Bio-acid, Frugal Warriors, Sharpened Talons, Hardened Chitin
  - stratagems, the first ones first: Spore Mine Drift, Mycetic Spore Drop, Unleash the Hive Mind

## Before: with the donor's build order

22 computer players, 200 minutes of play (with the roster before 0.7.0).

Made: Hormagaunts 112, Termagants 40, Raveners 31, Rippers 21, Tyranid Warrior Brood 16, Carnifex 15, Spore Mines 15, Hive Tyrant 14, Genestealers 13, Retired brood 8, Broodlord 8, Tyranid Warriors 6, Lictor 6, Zoanthropes 3, Barbed Strangler Carnifex 3, Neurothrope 3, Swarmlord 3, Hormagaunts 2, gargoyle 2, Ravener Alpha 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 25, Birth Spore Mines 9, Leaping Assault 47, Restless Brood 185, Synaptic Web 18, Tearing Frenzy 42. That is all of them.

## In matches with its own build order

2 computer players, 30 minutes of play.

Made: Spore Mines 48, Hormagaunts 45, Termagants 25, Rippers 14, Spore Mines 11, Genestealers 9, Raveners 7, Tyranid Warriors 6, Tyranid Warrior Brood 6, Carnifex 5, Lictor 4, Hive Tyrant 3, Barbed Strangler Carnifex 3, Zoanthropes 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 6, Birth Spore Mines 9, Leaping Assault 1, Restless Brood 248, Synaptic Web 12, Tearing Frenzy 21. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **54 %** ±1 | 44 | 51 | 54 | 53 | 70 | 66 | 59 | 70 | 23 |
| medium | before | **46 %** ±1 | 45 | 43 | 47 | 44 | 53 | 58 | 50 | 62 | 16 |
| hard | its own | **48 %** ±1 | 40 | 46 | 42 | 51 | 62 | 56 | 61 | 64 | 12 |
| hard | before | **40 %** ±1 | 42 | 36 | 35 | 42 | 46 | 49 | 47 | 59 | 6 |
| insane | its own | **54 %** ±1 | 54 | 44 | 53 | 60 | 58 | 55 | 70 | 64 | 26 |
| insane | before | **48 %** ±1 | 53 | 39 | 41 | 41 | 65 | 49 | 62 | 59 | 23 |
