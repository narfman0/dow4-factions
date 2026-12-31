# Thousand Sons: the computer player

Thousand Sons: few, expensive squads and many spells. Rubric Marines, Cabal Sorcerers.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-thousand-sons/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Cultists; 1 Rubric Marines; 1 Pink Horrors |
| early | 3 to 5 | 1 Rubric Marines; 1 Khopesh Rubricae; 1 Pink Horrors |
| early mid game | 4 to 7 | 1 Khopesh Rubricae; 1 Rubric Marines; 1 Possessed; 1 Pink Horrors; 1 Havocs |
| mid game | 6 to 8 | 1 Possessed; 2 Scarab Occult Terminators; 1 Deceiver; 1 Cabal Sorcerers, 1 Rubric Marines; 1 Khopesh Rubricae; 1 Rubric Marines; 1 Heralds of Tzeentch; 1 Pink Horrors; 1 Havocs |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **occult**: 1 Chaos Predator; 2 Scarab Occult Terminators; 1 Possessed; 1 Chaos Land Raider; 1 Cabal Sorcerers, 1 Rubric Marines
- **cabal**: 1 Sorcerous Dreadnought; 1 Chaos Predator; 1 Cabal Sorcerers, 1 Rubric Marines; 1 Rubric Marines
- **daemons**: 1 Possessed; 1 Chaos Predator; 1 Deceiver; 1 Heralds of Tzeentch; 1 Pink Horrors

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

11 computer players, 194 minutes of play.

Made: Khopesh Rubricae 22, Rubric Marines 20, Cultists 19, Possessed 16, Scarab Occult Lord 12, Havocs 12, Sorcerous Dreadnought 10, Magnus the Red 7, Scarab Occult Terminators 5, Lord of Change 4, Cabal Sorcerers 3, Heralds of Tzeentch 3, Chaos Predator 3, Tzeentch Sorcerer 3, Exalted Sorcerer 3, Deceiver 2, Chaos Vindicator 2, Screamers of Tzeentch 1, Chaos Land Raider 1.

Never: Pink Horrors.

Abilities of its own it used: Braced Fire 5, Cabal Doombolt 1, Crimson King's Design 5, Hollow Armour 2, Smoke Launchers 3, Veil of Fate 3, Warp Discharge 6, Warp-Knit Flesh 3, Warp Step 1, Warpfire Bolts 10. Not seen: Brimstone Bomb, Splitting Flesh.

## In matches with its own build order

3 computer players, 75 minutes of play.

Made: Pink Horrors 13, Possessed 10, Cultists 9, Rubric Marines 8, Chaos Predator 8, Chaos Land Raider 6, Scarab Occult Terminators 6, Sorcerous Dreadnought 5, Khopesh Rubricae 5, Scarab Occult Lord 3, Magnus the Red 3, Heralds of Tzeentch 3, Havocs 2, Cabal Sorcerers 2, Deceiver 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 3, Brimstone Bomb 68, Cabal Doombolt 6, Crimson King's Design 3, Hollow Armour 11, Smoke Launchers 26, Splitting Flesh 86, Veil of Fate 3, Warp Discharge 16, Warp-Knit Flesh 19, Warp Step 24, Warpfire Bolts 55. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **53 %** ±1 | 58 | 57 | 60 | 52 | 36 | 57 | 59 | 67 | 28 |
| medium | before | **40 %** ±1 | 8 | 66 | 48 | 43 | 36 | 44 | 42 | 55 | 20 |
| hard | its own | **44 %** ±1 | 40 | 52 | 58 | 39 | 32 | 48 | 56 | 59 | 13 |
| hard | before | **39 %** ±1 | 30 | 58 | 40 | 31 | 34 | 43 | 44 | 59 | 10 |
| insane | its own | **56 %** ±1 | 67 | 80 | 57 | 43 | 35 | 60 | 70 | 61 | 34 |
| insane | before | **49 %** ±1 | 42 | 55 | 47 | 52 | 50 | 51 | 60 | 59 | 27 |
