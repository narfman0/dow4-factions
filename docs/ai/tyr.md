# Tyranids: the computer player

Tyranids: a swarm from the first minute. Termagants, Hormagaunts, Genestealers.

Ork rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-tyranids/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | as the Ork computer player | 2 Hormagaunts, 1 Termagants; 3 Hormagaunts |
| early | as the Ork computer player | 2 Hormagaunts, 1 Termagants; 3 Hormagaunts; 2 Termagants |
| early mid game | as the Ork computer player | 3 Genestealers; 2 Hormagaunts, 1 Termagants; 2 Termagants; 2 Tyranid Warrior Brood, 1 Termagants |
| mid game | as the Ork computer player | 3 Genestealers; 2 Tyranid Warrior Brood, 1 Termagants; 1 Tyranid Warriors (Talons), 1 Hormagaunts; 1 Tyranid Warriors, 1 Hormagaunts; 2 Raveners; 2 Hormagaunts, 1 Termagants; 1 Zoanthropes, 1 Termagants; 2 Termagants; 2 Spore Mines |
| from the late mid game | as the Ork computer player | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **beasts**: 1 Carnifex, 1 Hormagaunts; 1 Norn Emissary, 1 Hormagaunts; 1 Old One Eye, 1 Hormagaunts; 1 Tyrant Guard, 1 Termagants; 1 Tyranid Warriors (Talons), 1 Hormagaunts; 1 Barbed Strangler Carnifex, 1 Termagants; 1 Tyranid Warriors, 1 Hormagaunts
  - squad upgrades first: Larger Brood, Teeming Brood, Bio-plasma, Crushing Claws
  - research first: Sharpened Talons, Frugal Warriors, Hardened Chitin, Layered Carapace
  - stratagems, the first ones first: Unleash the Hive Mind, Mycetic Spore Drop, Spore Mine Drift
- **swarm**: 3 Genestealers; 2 Hormagaunts, 1 Termagants; 3 Hormagaunts; 1 Tyranid Warriors (Talons), 1 Hormagaunts; 1 Carnifex, 1 Hormagaunts
  - squad upgrades first: Larger Brood, Teeming Brood, Acid Maw, Brood Leader
  - research first: Sharpened Talons, Frugal Broods, Hardened Chitin, Piercing Claws
  - stratagems, the first ones first: Unleash the Hive Mind, Mycetic Spore Drop, Spore Mine Drift
- **synapse**: 2 Tyranid Warrior Brood, 1 Termagants; 1 Tyranid Warriors, 1 Hormagaunts; 1 Barbed Strangler Carnifex, 1 Termagants; 1 Tyrant Guard, 1 Termagants; 1 Zoanthropes, 1 Termagants
  - squad upgrades first: Larger Brood, Teeming Brood, Spore Launcher, Impaler Cannon
  - research first: Frugal Warriors, Sharpened Talons, Potent Bio-acid, Hardened Chitin
  - stratagems, the first ones first: Spore Mine Drift, Mycetic Spore Drop, Unleash the Hive Mind

## Before: with the donor's build order

22 computer players, 200 minutes of play (with the roster before 0.7.0).

Made: Hormagaunts 112, Termagants 40, Raveners 31, Rippers 21, Tyranid Warrior Brood 16, Carnifex 15, Spore Mines 15, Hive Tyrant 14, Genestealers 13, Gargoyles 8, Broodlord 8, Tyranid Warriors 6, Lictor 6, Zoanthropes 3, Barbed Strangler Carnifex 3, Neurothrope 3, Swarmlord 3, Hormagaunts 2, gargoyle 2, Ravener Alpha 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 25, Birth Spore Mines 9, Leaping Assault 47, Restless Brood 185, Synaptic Web 18, Tearing Frenzy 42. That is all of them.

## In matches with its own build order

Played before the Tyrant Guard and the Warriors with talons were added; for these see [passes/tyr.md](../passes/tyr.md#tyrant-guard-and-warriors-with-talons-carnifex-with-claws-for-090-task-85).

3 computer players, 45 minutes of play.

Made: Spore Mines 72, Hormagaunts 62, Termagants 34, Genestealers 22, Rippers 16, Spore Mines 16, Tyranid Warriors 7, Raveners 7, Carnifex 6, Lictor 6, Tyranid Warrior Brood 6, Hive Tyrant 4, Barbed Strangler Carnifex 4, Zoanthropes 2, Norn Emissary 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 8, Birth Spore Mines 13, Leaping Assault 16, Restless Brood 392, Singular Purpose 3, Synaptic Web 13, Tearing Frenzy 79. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **52 %** ±1 | 47 | 47 | 53 | 53 | 59 | 60 | 59 | 67 | 21 |
| medium | before | **46 %** ±1 | 46 | 42 | 46 | 43 | 51 | 59 | 46 | 62 | 15 |
| hard | its own | **45 %** ±1 | 44 | 46 | 33 | 45 | 56 | 47 | 64 | 58 | 11 |
| hard | before | **36 %** ±1 | 43 | 29 | 31 | 38 | 38 | 39 | 45 | 54 | 6 |
| insane | its own | **52 %** ±1 | 49 | 37 | 52 | 61 | 59 | 53 | 65 | 64 | 25 |
| insane | before | **48 %** ±1 | 49 | 36 | 48 | 43 | 66 | 49 | 61 | 63 | 20 |
