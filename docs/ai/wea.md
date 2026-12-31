# World Eaters: the computer player

World Eaters: attack all the time, hardly a turret. Jakhals, Berzerkers, Bloodcrushers.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-world-eaters/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 4 | 2 Jakhals; 1 Khorne Berzerkers, 1 Jakhals; 1 Khorne Berzerkers |
| early | 3 to 5 | 1 Khorne Berzerkers; 1 Khorne Berzerkers, 1 Jakhals; 1 Burners |
| early mid game | 4 to 7 | 1 Khorne Berzerkers; 1 Khorne Berzerkers, 1 Jakhals; 1 World Eaters Legionaries; 1 Burners; 2 Possessed |
| mid game | 6 to 8 | 2 Bloodcrushers; 2 Possessed; 1 Blood Slaughterer; 1 World Eaters Legionaries; 1 Khorne Berzerkers; 2 Red Butchers; 1 Khorne Berzerkers, 1 Jakhals; 1 Chaos Predator; 1 Burners; 1 Havocs; 1 Autocannon Havocs |
| from the late mid game | 7 to 9 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **butchers**: 2 Red Butchers; 2 Possessed; 1 Chaos Land Raider, 1 Khorne Berzerkers; 1 Chaos Predator
  - squad upgrades first: Reaper Autocannon, Heavy Flamer, Skull Champion: Power Maul and Plasma Pistol, Skull Champion: Power Sword and Hand Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, Daemonforged Weapons I
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **engines**: 1 Blood Slaughterer; 1 Khorne Berzerkers; 1 Khorne Dreadnought; 1 Chaos Predator
  - squad upgrades first: Skull Champion: Power Maul and Plasma Pistol, Skull Champion: Power Sword and Hand Flamer, Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Blooded Warband, Swift Conquest I, `vehicle_listeningpost_toughness_1`
  - stratagems, the first ones first: Dark Favour, Warp Storm
- **riders**: 2 Bloodcrushers; 1 Khorne Dreadnought; 2 Possessed; 1 Khorne Berzerkers; 1 Chaos Predator
  - squad upgrades first: Skull Champion: Power Maul and Plasma Pistol, Skull Champion: Power Sword and Hand Flamer, Reaper Autocannon, Heavy Flamer
  - research first: Warp-Hardened Armour, Blooded Engines, `vehicle_listeningpost_toughness_1`, Swift Conquest I
  - stratagems, the first ones first: Dark Favour, Warp Storm

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 1, 1, 1, 1, 2, 2, 2.

## Before: with the donor's build order

12 computer players, 155 minutes of play.

Made: Jakhals 27, World Eaters Legionaries 23, Havocs 23, Khorne Berzerkers 16, Possessed 16, Khorne Dreadnought 11, Lord of Khorne 9, Red Butchers 9, Daemon Prince of Khorne 8, Angron 5, Chaos Land Raider 5, Blood Apostle 5, Autocannon Havocs 4, Chaos Predator 3, Chaos Vindicator 3, Bloodcrushers 2, Blood Slaughterer 2, Skull Hunter 2, Raptors 1.

Never: Burners.

Abilities of its own it used: Blind Rage 9, Blood Price 25, Blood Rage 20, Braced Fire 23, Fire Frenzy 11, Howling Rush 52, Red Angel's Rage 3, Run Them Down 2, Smoke Launchers 8, Suppressing Fire 6, Warp-Knit Flesh 2. That is all of them.

## In matches with its own build order

6 computer players, 118 minutes of play, most of them with earlier versions of the table.

Made: Jakhals 42, Khorne Berzerkers 35, Possessed 35, Khorne Dreadnought 30, Bloodcrushers 28, Lord of Khorne 11, Red Butchers 10, Burners 9, Angron 8, Chaos Land Raider 8, Chaos Predator 6, Blood Slaughterer 4, Havocs 4, World Eaters Legionaries 4, Autocannon Havocs 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Blind Rage 18, Blood Price 33, Blood Rage 84, Braced Fire 7, Fire Frenzy 78, Howling Rush 178, Red Angel's Rage 8, Run Them Down 27, Smoke Launchers 11, Suppressing Fire 4, Warp-Knit Flesh 36. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **59 %** ±1 | 33 | 76 | 74 | 65 | 47 | 60 | 67 | 67 | 42 |
| medium | before | **30 %** ±1 | 4 | 34 | 39 | 38 | 33 | 30 | 34 | 42 | 12 |
| hard | its own | **46 %** ±1 | 15 | 60 | 65 | 49 | 39 | 48 | 58 | 54 | 22 |
| hard | before | **37 %** ±1 | 26 | 42 | 40 | 40 | 36 | 39 | 45 | 53 | 10 |
| insane | its own | **57 %** ±1 | 71 | 83 | 60 | 39 | 31 | 58 | 70 | 59 | 41 |
| insane | before | **44 %** ±1 | 34 | 54 | 52 | 38 | 44 | 45 | 57 | 50 | 26 |
