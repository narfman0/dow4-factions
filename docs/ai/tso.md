# Thousand Sons: the computer player

Thousand Sons: few, expensive squads and many spells. Rubric Marines, Cabal Sorcerers.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-thousand-sons/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Cultists; 1 Rubric Marines; 1 Pink Horrors |
| early | 3 to 5 | 1 Rubric Marines; 1 Khopesh Rubricae; 1 Pink Horrors |
| early mid game | 4 to 7 | 1 Khopesh Rubricae; 1 Rubric Marines; 1 Possessed; 1 Pink Horrors; 1 Havocs |
| mid game | 6 to 8 | 1 Possessed; 2 Scarab Occult Terminators; 1 Khopesh Rubricae; 1 Deceiver; 1 Cabal Sorcerers, 1 Rubric Marines; 1 Heralds of Tzeentch; 1 Havocs; 1 Rubric Marines; 1 Pink Horrors |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **occult**: 2 Scarab Occult Terminators; 1 Chaos Predator; 1 Chaos Land Raider; 1 Possessed; 1 Cabal Sorcerers, 1 Rubric Marines
  - squad upgrades first: Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, Daemonforged Weapons I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **cabal**: 1 Sorcerous Dreadnought; 1 Cabal Sorcerers, 1 Rubric Marines; 1 Chaos Predator; 1 Rubric Marines
  - squad upgrades first: Warp Lances, Cabal Leader: Witchfire, Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Daemonic Wards, Daemonforged Weapons I, Swift Conquest I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **daemons**: 1 Possessed; 1 Deceiver; 1 Heralds of Tzeentch; 1 Pink Horrors; 1 Chaos Predator
  - squad upgrades first: Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, `vehicle_listeningpost_toughness_1`
  - stratagems, the first ones first: Warp Storm, Dark Favour

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

11 computer players, 194 minutes of play.

Made: Khopesh Rubricae 22, Rubric Marines 20, Cultists 19, Possessed 16, Scarab Occult Lord 12, Havocs 12, Sorcerous Dreadnought 10, Magnus the Red 7, Scarab Occult Terminators 5, Lord of Change 4, Cabal Sorcerers 3, Heralds of Tzeentch 3, Chaos Predator 3, Tzeentch Sorcerer 3, Exalted Sorcerer 3, Deceiver 2, Chaos Vindicator 2, Screamers of Tzeentch 1, Chaos Land Raider 1.

Never: Pink Horrors.

Abilities of its own it used: Braced Fire 5, Cabal Doombolt 1, Crimson King's Design 5, Hollow Armour 2, Smoke Launchers 3, Veil of Fate 3, Warp Discharge 6, Warp-Knit Flesh 3, Warp Step 1, Warpfire Bolts 10. Not seen: Brimstone Bomb, Splitting Flesh.

## In matches with its own build order

3 computer players, 75 minutes of play, most of them with earlier versions of the table.

Made: Pink Horrors 13, Possessed 10, Cultists 9, Rubric Marines 8, Chaos Predator 8, Chaos Land Raider 6, Scarab Occult Terminators 6, Sorcerous Dreadnought 5, Khopesh Rubricae 5, Scarab Occult Lord 3, Magnus the Red 3, Heralds of Tzeentch 3, Havocs 2, Cabal Sorcerers 2, Deceiver 1.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 3, Brimstone Bomb 68, Cabal Doombolt 6, Crimson King's Design 3, Hollow Armour 11, Smoke Launchers 26, Splitting Flesh 86, Veil of Fate 3, Warp Discharge 16, Warp-Knit Flesh 19, Warp Step 24, Warpfire Bolts 55. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **56 %** ±1 | 48 | 62 | 65 | 62 | 44 | 63 | 64 | 69 | 30 |
| medium | before | **40 %** ±1 | 8 | 66 | 49 | 43 | 36 | 45 | 42 | 55 | 20 |
| hard | its own | **42 %** ±1 | 34 | 47 | 59 | 43 | 30 | 46 | 56 | 57 | 11 |
| hard | before | **39 %** ±1 | 30 | 58 | 40 | 31 | 34 | 43 | 44 | 59 | 10 |
| insane | its own | **58 %** ±1 | 67 | 82 | 59 | 42 | 39 | 63 | 71 | 59 | 37 |
| insane | before | **49 %** ±1 | 41 | 55 | 48 | 52 | 50 | 51 | 59 | 60 | 27 |
