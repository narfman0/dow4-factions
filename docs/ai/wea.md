# World Eaters: the computer player

World Eaters: attack all the time, hardly a turret. Jakhals, Berzerkers, Bloodcrushers.

Space Marine rules. The table it plays by is [`pack/ai.json`](https://github.com/narfman0/dow4-world-eaters/blob/main/pack/ai.json); what the keys mean: [README.md](README.md). This page is made by `tools/ai_pages.py`.

## Its build order

| Phase | Squads it wants | Army lists, the likelier first |
|---|---|---|
| opening | 2 to 3 | 2 Jakhals; 1 Khorne Berzerkers, 1 Jakhals; 1 Khorne Berzerkers |
| early | 3 to 4 | 1 Khorne Berzerkers; 1 Khorne Berzerkers, 1 Jakhals; 1 Burners |
| early mid game | 3 to 6 | 1 Khorne Berzerkers; 1 Khorne Berzerkers, 1 Jakhals; 1 World Eaters Legionaries; 1 Burners; 2 Possessed |
| mid game | 5 to 7 | 2 Bloodcrushers; 2 Possessed; 1 Blood Slaughterer; 2 Red Butchers; 1 World Eaters Legionaries; 1 Chaos Predator; 1 Khorne Berzerkers, 1 Jakhals; 1 Khorne Berzerkers; 1 Havocs; 1 Burners; 1 Autocannon Havocs |
| from the late mid game | 6 to 8 | one of the late armies below, every other list now and then |

Late army, one of these by chance at the start of the match:

- **butchers**: 2 Red Butchers; 2 Possessed; 1 Chaos Land Raider, 1 Khorne Berzerkers; 1 Chaos Predator
- **engines**: 1 Blood Slaughterer; 1 Khorne Dreadnought; 1 Khorne Berzerkers; 1 Chaos Predator
- **riders**: 2 Bloodcrushers; 1 Khorne Berzerkers; 2 Possessed; 1 Khorne Dreadnought; 1 Chaos Predator

It upgrades its third production building, then the first production building, then the second production building.

Turrets it wants, phase by phase: small ones 1, 1, 1, 1, 2, 2, 2.

## Before: with the donor's build order

12 computer players, 155 minutes of play.

Made: Jakhals 27, World Eaters Legionaries 23, Havocs 23, Khorne Berzerkers 16, Possessed 16, Khorne Dreadnought 11, Lord of Khorne 9, Red Butchers 9, Daemon Prince of Khorne 8, Angron 5, Chaos Land Raider 5, Blood Apostle 5, Autocannon Havocs 4, Chaos Predator 3, Chaos Vindicator 3, Bloodcrushers 2, Blood Slaughterer 2, Skull Hunter 2, Raptors 1.

Never: Burners.

Abilities of its own it used: Blind Rage 9, Blood Price 25, Blood Rage 20, Braced Fire 23, Fire Frenzy 11, Howling Rush 52, Red Angel's Rage 3, Run Them Down 2, Smoke Launchers 8, Suppressing Fire 6, Warp-Knit Flesh 2. That is all of them.

## In matches with its own build order

5 computer players, 98 minutes of play.

Made: Jakhals 37, Possessed 31, Khorne Berzerkers 30, Khorne Dreadnought 26, Bloodcrushers 20, Lord of Khorne 10, Red Butchers 10, Burners 7, Angron 6, Chaos Land Raider 6, Chaos Predator 5, Havocs 4, Autocannon Havocs 2, Blood Slaughterer 2, World Eaters Legionaries 2.

Never: none, it made every unit of its lists.

Abilities of its own it used: Blind Rage 18, Blood Price 24, Blood Rage 64, Braced Fire 7, Fire Frenzy 66, Howling Rush 149, Red Angel's Rage 6, Run Them Down 19, Smoke Launchers 8, Suppressing Fire 4, Warp-Knit Flesh 33. That is all of them.

## Strength, in the simulator

Share of fights won against the armies the game's own factions have by their build orders at the same level and minute ([dow4-balance](https://github.com/narfman0/dow4-balance), `tools/plan_fights.py`).

| Level | Build order | all | 3 min | 6 min | 10 min | 15 min | 20 min | Space Marines | Orks | Mechanicus | Necrons |
|---|---|---|---|---|---|---|---|---|---|---|---|
| medium | its own | **52 %** ±1 | 33 | 71 | 60 | 59 | 39 | 54 | 62 | 59 | 35 |
| medium | before | **30 %** ±1 | 4 | 34 | 39 | 38 | 33 | 30 | 34 | 43 | 12 |
| hard | its own | **42 %** ±1 | 20 | 43 | 61 | 51 | 34 | 43 | 56 | 51 | 17 |
| hard | before | **37 %** ±1 | 26 | 42 | 40 | 40 | 36 | 39 | 45 | 53 | 10 |
| insane | its own | **53 %** ±1 | 65 | 72 | 58 | 38 | 33 | 53 | 67 | 57 | 36 |
| insane | before | **44 %** ±1 | 33 | 54 | 51 | 39 | 44 | 44 | 57 | 49 | 26 |
