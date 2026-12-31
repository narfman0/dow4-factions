# Leagues of Votann: the computer player

Votann: take ground and dig in with turrets. Hearthkyn, Rail Rifles, Thunderkyn.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-votann/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 1 Hearthkyn Warriors; 1 Hearthkyn Salvagers; 1 Hearthkyn Warriors (Blasters) |
| early | 3 to 5 | 1 Hearthkyn Warriors; 1 Hearthkyn Warriors (Blasters); 1 Cthonian Beserks (Axes) |
| early mid game | 4 to 7 | 1 Hearthkyn Warriors; 1 Hearthkyn Warriors (Blasters); 2 Brôkhyr Thunderkyn; 1 Cthonian Beserks (Axes) |
| mid game | 6 to 8 | 1 Hearthkyn Rail Rifles, 1 Hearthkyn Warriors; 2 Brôkhyr Thunderkyn; 2 Einhyr Hearthguard; 1 Ironkin Steeljack (Gauntlets); 1 Hearthkyn Warriors; 1 Cthonian Beserks (Gauntlets); 1 Hearthkyn Warriors (Blasters); 1 Hernkyn Pioneers; 1 Cthonian Beserks (Axes) |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **hearthguard**: 2 Einhyr Hearthguard; 1 Cthonian Beserks (Gauntlets); 1 Ironkin Steeljack (Gauntlets)
- **hekaton**: 1 Hekaton Land Fortress; 1 Sagitaur (Autocannon); 1 Hearthkyn Warriors
- **firebase**: 1 Ironkin Steeljack (Guns); 2 Brôkhyr Thunderkyn; 1 Hearthkyn Rail Rifles, 1 Hearthkyn Warriors

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 3, 4, 5, 6, 7, 7, 7; large ones 0, 0, 0, 1, 1, 2, 2.

## Before: with the donor's build order

15 computer players, 157 minutes of play.

Made: Hearthkyn Warriors 31, Cthonian Beserks (Axes) 25, Ironkin Steeljack (Guns) 16, Brôkhyr Thunderkyn 13, Hearthkyn Salvagers 12, Einhyr Champion 10, High Kâhl 8, Cthonian Beserks (Gauntlets) 7, Einhyr Hearthguard 7, Hekaton Land Fortress 7, Hernkyn Trailmaster 7, Hernkyn Pioneers 7, Hearthkyn Rail Rifles 7, Sagitaur (Autocannon) 6, Brôkhyr Iron-master 5, Hearthkyn Salvagers (Jump Packs) 5, Sagitaur (Beamer) 4, Grimnyr 4, Ironkin Steeljack (Gauntlets) 3.

Never: Hearthkyn Warriors (Blasters).

Abilities of its own it used: Braced Fire 3, Breaching Charge 5, Field Repair 1, High Kâhl's Example 4, Hit and Run 10, Judged Wanting 5, Pan-spectral Scanner 7, Redline 9, Rolling Bastion 9, Shattering Blows 14, Steady Aim 6, Stimm Surge 4, Teleport Strike 5. That is all of them.

## In matches with its own build order

4 computer players, 89 minutes of play.

Made: Einhyr Hearthguard 26, Brôkhyr Thunderkyn 18, Hearthkyn Warriors 18, Hearthkyn Warriors (Blasters) 14, Hekaton Land Fortress 14, Ironkin Steeljack (Guns) 13, Hearthkyn Salvagers 12, Sagitaur (Autocannon) 9, Cthonian Beserks (Axes) 8, Ironkin Steeljack (Gauntlets) 6, Cthonian Beserks (Gauntlets) 5, High Kâhl 4, Hearthkyn Rail Rifles 3, Hernkyn Pioneers 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Braced Fire 84, Breaching Charge 15, High Kâhl's Example 4, Hit and Run 29, Judged Wanting 68, Pan-spectral Scanner 2, Redline 26, Rolling Bastion 14, Shattering Blows 126, Steady Aim 14, Stimm Surge 27, Teleport Strike 73. Not seen: Field Repair.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **57 %** ±1 | 60 | 58 | 65 | 56 | 46 | 68 | 58 | 77 | 24 |
| medium | before | **41 %** ±1 | 47 | 33 | 45 | 43 | 36 | 53 | 29 | 68 | 13 |
| hard | its own | **56 %** ±1 | 66 | 51 | 65 | 54 | 41 | 67 | 69 | 76 | 11 |
| hard | before | **39 %** ±1 | 21 | 52 | 48 | 39 | 35 | 45 | 42 | 58 | 11 |
| insane | its own | **54 %** ±1 | 64 | 68 | 58 | 44 | 35 | 56 | 68 | 61 | 30 |
| insane | before | **49 %** ±1 | 45 | 51 | 55 | 45 | 48 | 52 | 59 | 57 | 27 |
