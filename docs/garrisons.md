# Squads behind low walls and in garrisons

Written 2026-12-30. Marks: **[game]** seen in a match, **[data]** read in the game's data, **[code]** read in the game's code.

## The fault

It was ours. A pack squad with more models than the wall has places left the extra ones outside, and the wall was then lost for the rest of
the match.

`Player.log` filled with `[ManableStructureSystem] We have a unit that does not exist anymore!`: 7,897 lines in the match `av1b-dgu-ai`, over
2,200 in three release matches, beside "ManableStructure was already full ... 8 of 7 spots taken". All of them were low walls: the Labyrinth
of Steel has 14 of those and no garrison building **[data]**.

- A unit's data (`CoverConfigurations`) names a list of places per kind of wall. The lists fit the game's own squads: 7 places behind a low
  wall for a squad of 5, 12 or more for a squad of 10, 25 in every garrison. No stock unit can outgrow its lists, "more models" upgrades included
  **[data]**.
- Our copies changed the squad's size and kept the donor's lists: 9 models on Infiltrator rules had 7 places **[code]**.
- `ManableStructureState.OccupyStructure` counts the model first and looks for a place after that. Without a place the model is not let in, but
  stays counted. When the squad leaves or dies, only those inside are taken off, the count stops at 2, and the wall keeps its owner **[code]**.
- Once that squad is dead the game writes the line above for this wall in every tick, 16 a second. So the number of lines only says how
  early the squad died. A match can have the fault and no such line (`gar-04-match-old`).

| Pack | Squad | Models | Places before | Places now |
|---|---|---|---|---|
| Chaos, Death Guard, Emperor's Children, Thousand Sons, World Eaters | the one on Infiltrator rules | 9 | 7 | 12 |
| Eldar | the one on Infernus rules | 8 | 7 | 12 |
| Imperial Guard | the one on Ranger rules, with both "more models" upgrades | 30 | 32; garrison 25 | 32; garrison 31 |

Worked out from the unit data and each pack's `units.json` for all packs **[data]**; the other packs' squads fit.

What a player saw **[game]**: seven of nine models at the wall, the other two up to 100 m away from their squad and more (180 m in
`av1b-dgu-ai`), and later a wall that looks empty and takes nobody.

![Before: seven models at the wall, and the second squad stands in the open although the wall is empty. Now: nine models each time](img/garrisons-wall.jpg)

## What the plugin does now (`plugin/Cover.cs`)

When a pack changes a squad's size, every list too short for it is replaced. Needed are the models, those its upgrades can add, and one for a
leader who joins (so a squad of 7 gets a longer list too). The replacement is the game's own next longer list for that kind of wall ("10 infantry", "25 infantry"). Garrisons have
none beyond 25: there the copy gets extra places behind the first ones. The `stats` line in `factions.log` says so: `places for 10: 5
infantry 7->10 infantry 12`. Stock units and squads of the donor's size keep their lists.

`[Test] StockCover=true` is the old behaviour. `[Test] CoverWatch=true` logs every squad that takes cover: models, places, how many got one,
when the wall is free again, and walls held by a squad that is gone.

## Test

`tools/cover_test.sh match|stock|staged <pack repo> <out dir>`. Folders in `out/runs/`, Death Guard **[game]**:

| Run | What | Squads in cover | Walls not freed | Error lines |
|---|---|---|---|---|
| `gar-03-match-new` | whole match, Labyrinth of Steel, slots 1 and 3 | 11, all with a place; six times Infiltrators, five of these 9 strong | 0 | 0 |
| `gar-04-match-old` | the same with `StockCover` | 6, three with 9 models on 7 places | 3 | 0 (their squads lived to the end); "already full" 6 |
| `gar-05-match-stock` | the same, stock factions only | 7, Infiltrators 5 on 7 places | 0 | 0 |
| `gar-08-staged-new` | by order, High Stratum: two squads one after the other at one wall, one squad in a garrison | 3, all with a place | 0 | 0 |
| `gar-11-staged-old` | the same with `StockCover` | 1, 7 of 9 with a place; the second squad was refused | 1 | 1,068 |

Then one match with three packs at once, `gar-14-final`: Eldar, Imperial Guard and World Eaters won, no plugin fault, 0 error lines, 0 "already
full". World Eaters' Infiltrators took cover three times with 9 of 9 models placed, Guard Rangers twice with 20 of 20; every wall was free
again. Eldar took no cover; the longer lists of their squads are in the log. Chaos, Emperor's Children and Thousand Sons were not run: same
code, same rule as Death Guard.

Builds: `gar-01` to `gar-13` plugin sha256 `54c205a5` (this change on `2e1e59a`), `gar-14-final` `1f13147b`, built from commit `c33eb90`. What
was pushed after that is documents only.

Not proven, or open:

- More than 25 models in a garrison. The longer lists are loaded and a squad of 21 used one, but the game spawns no more than 21 models of
  a squad at once and the test squad did not grow from there. Only Guard Rangers with both upgrades could need the extra places.
- A leader who joins such a squad behind a wall: one place is kept free for him, nobody tried it.
- Saved games and recordings made before this change: the lists are part of the battle's rules, so a recording of a battle in which such a
  squad took cover will run differently now.
