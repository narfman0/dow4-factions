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
- **swarm**: 3 Genestealers; 2 Hormagaunts, 1 Termagants; 3 Hormagaunts; 1 Carnifex, 1 Hormagaunts
- **synapse**: 2 Tyranid Warrior Brood, 1 Termagants; 1 Tyranid Warriors, 1 Hormagaunts; 1 Barbed Strangler Carnifex, 1 Termagants; 1 Zoanthropes, 1 Termagants

## Historical results

The measurements below used the pre-Retribution roster, including flying broods. They are not balance results for the current build.

## Before: with the donor's build order

22 computer players, 200 minutes of play.

Made: Hormagaunts 112, Termagants 40, Raveners 31, Rippers 21, Tyranid Warrior Brood 16, Carnifex 15, Spore Mines 15, Hive Tyrant 14, Genestealers 13, Harpy 8, Broodlord 8, Tyranid Warriors 6, Lictor 6, Zoanthropes 3, Biovore 3, Neurothrope 3, Swarmlord 3, Hormagaunts 2, Gargoyles 2, Trygon 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 25, Birth Spore Mines 9, Leaping Assault 47, Restless Brood 185, Shrill Cry 18, Synaptic Web 18, Tearing Frenzy 42. That is all of them.

## In matches with its own build order

8 computer players, 160 minutes of play.

Made: Hormagaunts 112, Termagants 89, Genestealers 50, Spore Mines 35, Rippers 30, Tyranid Warrior Brood 20, Hive Tyrant 14, Carnifex 13, Biovore 10, Tyranid Warriors 9, Lictor 5, Raveners 5, Gargoyles 5, Zoanthropes 2, Harpy 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Battering Charge 45, Birth Spore Mines 27, Leaping Assault 64, Restless Brood 1572, Shrill Cry 30, Synaptic Web 29, Tearing Frenzy 232. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **52 %** ±1 | 44 | 52 | 55 | 48 | 62 | 63 | 57 | 67 | 22 |
| medium | before | **48 %** ±1 | 45 | 44 | 48 | 47 | 59 | 60 | 53 | 64 | 18 |
| hard | its own | **46 %** ±1 | 40 | 46 | 42 | 44 | 60 | 53 | 60 | 62 | 12 |
| hard | before | **44 %** ±1 | 42 | 36 | 35 | 47 | 57 | 50 | 52 | 61 | 11 |
| insane | its own | **52 %** ±1 | 54 | 42 | 49 | 59 | 60 | 54 | 68 | 62 | 25 |
| insane | before | **48 %** ±1 | 54 | 39 | 43 | 41 | 65 | 50 | 64 | 58 | 22 |
