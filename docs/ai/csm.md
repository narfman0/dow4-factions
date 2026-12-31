# Chaos Space Marines: the computer player

Chaos Space Marines: a bit of everything. Cultists take the points, Marines and Havocs fight.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-chaos/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Cultists; 1 Chaos Space Marines, 1 Cultists |
| early | 3 to 5 | 1 Chaos Space Marines, 1 Cultists; 2 Cultists; 1 Khorne Berzerkers; 1 Plague Marines |
| early mid game | 4 to 7 | 1 Chaos Space Marines, 1 Cultists; 1 Khorne Berzerkers; 1 Plague Marines; 2 Havocs |
| mid game | 6 to 8 | 2 Havocs; 1 Possessed Marines, 1 Khorne Berzerkers; 1 Defiler; 2 Chaos Terminators; 2 Chaos Bikers; 1 Noise Marines, 1 Chaos Space Marines; 1 Chaos Space Marines, 1 Cultists; 1 Plague Marines; 2 Cultists |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **iron**: 1 Chaos Dreadnought; 1 Chaos Predator, 1 Chaos Space Marines; 1 Defiler; 2 Havocs
  - squad upgrades first: Hexfire Guns
  - research first: Warp-Hardened Armour, Daemonic Wards, Swift Conquest I, Blooded Warband
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **elite**: 1 Possessed Marines, 1 Khorne Berzerkers; 1 Chaos Land Raider; 2 Chaos Terminators; 1 Chaos Dreadnought
  - squad upgrades first: Reaper Autocannon, Heavy Flamer, Skull Champion: Power Maul and Plasma Pistol, Skull Champion: Power Sword and Hand Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, Daemonforged Weapons I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **horde**: 1 Defiler; 1 Chaos Dreadnought; 1 Chaos Space Marines, 1 Cultists; 1 Khorne Berzerkers; 1 Plague Marines
  - squad upgrades first: Reaper Autocannon, Heavy Flamer, Skull Champion: Power Maul and Plasma Pistol, Skull Champion: Power Sword and Hand Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, Daemonforged Weapons I
  - stratagems, the first ones first: Dark Favour, Warp Storm

It upgrades its first production building, then the third production building, then the second production building.

Turrets it wants, phase by phase: small ones 2, 3, 3, 4, 4, 4, 4.

## Before: with the donor's build order

23 computer players, 349 minutes of play.

Made: Cultists 34, Havocs 34, Khorne Berzerkers 33, Chaos Space Marines 32, Chaos Dreadnought 21, Possessed Marines 19, Chaos Lord 17, Chaos Bikers 11, Chaos Terminators 9, Defiler 8, Chaos Land Raider 7, Abaddon the Despoiler 6, Icon Bearer 6, Noise Marines 6, Chaos Predator 6, Sorcerer 5, Aspiring Champion 4, Chaos Vindicator 3, Raptors 2.

Never: Plague Marines.

Abilities of its own it used: Blood Rage 7, Braced Fire 3, Claw Rush 5, Dark Bargain 5, Fire Frenzy 3, Run Them Down 3, Smoke Launchers 10, Wall of Noise 9, Warmaster's Will 2, Warp-Knit Flesh 1, Warp Step 5. Not seen: Unfeeling March.

## In matches with its own build order

12 computer players, 196 minutes of play, most of them with earlier versions of the table.

Made: Cultists 81, Havocs 27, Chaos Space Marines 23, Plague Marines 13, Chaos Dreadnought 12, Chaos Lord 9, Khorne Berzerkers 6, Chaos Land Raider 5, Defiler 5, Abaddon the Despoiler 4, Chaos Predator 4, Chaos Terminators 4, Noise Marines 4, Chaos Bikers 2, Possessed Marines 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Blood Rage 10, Braced Fire 62, Claw Rush 8, Dark Bargain 54, Fire Frenzy 14, Run Them Down 2, Smoke Launchers 10, Unfeeling March 19, Wall of Noise 3, Warmaster's Will 4, Warp-Knit Flesh 2, Warp Step 7. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **53 %** ±1 | 41 | 63 | 58 | 56 | 45 | 62 | 52 | 74 | 24 |
| medium | before | **36 %** ±1 | 10 | 46 | 44 | 42 | 36 | 37 | 37 | 52 | 16 |
| hard | its own | **47 %** ±1 | 52 | 45 | 59 | 43 | 36 | 55 | 54 | 69 | 10 |
| hard | before | **41 %** ±1 | 32 | 56 | 44 | 37 | 37 | 44 | 48 | 62 | 11 |
| insane | its own | **54 %** ±1 | 62 | 70 | 61 | 41 | 36 | 58 | 67 | 62 | 28 |
| insane | before | **48 %** ±1 | 50 | 56 | 51 | 44 | 40 | 51 | 58 | 59 | 24 |
