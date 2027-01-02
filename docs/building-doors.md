# Doors: units walk out of their building; construction and work

Asked for by the owner on 2026-12-31: a squad or vehicle of a pack popped up in the middle of its building. First version: the door opens, the unit walks
out, the door shuts. Since #78 the same building also shows its construction and what it is working on: "Construction and work" below.

## Why they popped up

Filmed with `tools/door_test.sh stock` and `packs` (2026-12-31, Deep Desert, one building a donor, squad, walker and tank):

- **The game starts every new unit in the middle of its building and walks it out** along a route of the building's own (`StructureTransitSystem`;
  route, `ExitPosition` and the gap between the models are data of the structure). Measured on the Space Marine barracks: the first model starts about 1 m
  behind the middle, the others at most 2 m to the side and 3 m back, one every 4 ticks (1/4 s). They pass the front wall (9 m) after 1.5 to 2.5 s.
- **The game's own buildings are open there.** The Space Marine barracks lets a ramp down, the Armoury has a hole in its platform and a lift, the Ork
  workshop's floor opens and lifts the vehicle, the Adeptus Mechanicus barracks and vehicle hall have a gate with a ramp.
- **Ours are closed models on the same spot.** Nobody waits inside: the soldiers walk through the wall or the painted gate. Seen on Votann (barracks: through
  the shut gate; Armoury: the tank through the shut gate), Tau (barracks and vehicle hall) and Daemons (out of the steps of the altar).
- Our models are not turned or misplaced: where they have a gate, it is where the units come out. Units that come up on a
  lift have a clip of their own for it (2.5 to 5 s: Gladiator, Ork vehicles), during which they stand in the middle of our closed model; squads have none
  and walk at once. The game's own Invictor has one too (3.8 s, walking out of the barracks); the pack's walker on its rules does not get it and walks the plain
  route, which looks right.

## How it works

`mapping.json`: `"stages": {"door": "<clip>"}` on a building's model. The clip goes from shut to open; the plugin (`plugin/Doors.cs`) plays it forwards and
backwards. The door is open as long as the game has somebody on the way out of that building (`HasStructureOngoingTransit`, asked every second tick on the
simulation's thread, nothing is changed there). Only the joints the clip moves are laid over the pose, so the idle loop goes on. A building seen again
after being off screen stands as it has to by then. A model without the clip looks as before. `ExitPosition` and the route are the donor's, unchanged.

In Blender: `K.door(name, pivot, move, turn, ...)` in `tools/remake/kit.py` makes a leaf, hatch or ramp, `with K.on(name):` builds it shut, `finish` writes the
clip "door". `tools/remake/doors.py` renders a model shut, half open and open.

What the model needs: a hollow hall from behind the middle to the gate, wide and high enough for the largest unit made there, with a floor at the height of the
donor's own (units walk on that, not on our model), and leaves that are open within 0.9 s.

## First door: the Hearthkyn Muster Hall (Votann)

On `main` since 2026-12-31 for 0.9.0; the owner has approved the gate on film. In its first film the whole hall jerked round now and then: that was the film
camera's, old model and new, and is repaired ([small-faults.md](small-faults.md), 5).

The front gate is wider and higher than before (7.6 by 4.8 m in the game, was 5.2 by 2.9), because the 4.4 m walker has to fit; behind it is a hall with lamps, ribs and an inner
gate. Outline, height and the other three sides are the old ones. 38,450 triangles (37,972 before).

Seen in the game (2026-12-31, runs `doors-show2`, `doors-door4`; before: `doors-showold2`, `doors-before2`; one plugin build):

| Case | Result |
|---|---|
| Squad | gate open before the first model reaches it, all walk through, gate shuts behind them |
| Two squads in a row | opens and shuts for each |
| Walker (Invictor's rules), hall upgraded to stage 2 | fits, walks through |
| Seen again while they come out / afterwards | open / shut |
| Eight halls, each making a squad at once | all open and shut; no plugin fault |
| Frame time with the eight halls, idle / at work / doors moving | 8.8 / 15.6 / 10.1 ms, with the old model 8.8 / 15.0 / 10.9 ms (both at the same time on one machine) |
| Cost of the door code | 0.008 ms a frame with seven halls in view; 0.013 ms every second tick on the simulation's thread |

Since then also tried: a saved game loaded while a squad is on its way out; the gate opens again and shuts behind it (`work-light1`). Not tried: a multiplayer battle, the gunship delivery (it uses no door). No tank comes out of this hall.

## Construction and work (#78)

Decided by the owner on 2026-12-31: construction, work and door are done together, one faction at a time, the Hearthkyn Muster Hall first as a sample. He saw the film on
2027-01-01 and said yes: **this is the pattern for all factions**, skylights dark when idle included.

### What the player sees

| Moment | Muster Hall |
|---|---|
| Building site | slab and corner towers come up, then ribs and shell, then walls, hatches and roof plates are set down one by one with welding sparks, the gate, last the lamps and the lit sign over the gate. It follows the real progress: about 20 s here |
| Making a unit | roof fans four times as fast, skylights glow like a forge, steam from the corner towers, five lamps on a desk at each side of the gate fill up with the progress |
| Upgrade or research | fans at less than half speed, skylights pulse slowly in cyan |
| Somebody comes out | as before, and a puff of steam at both sides of the gate with warm light on the ground before it |

### Pack side

`mapping.json`, on the building's model: `"stages": {"build": clip, "make": clip, "work": clip, "study": clip, "door": clip, "pace": [4, 0.4]}`. Every key is optional; a model
without them looks as before. `build` and `make` are shown by progress, `work` and `study` are loops, `pace` is the speed of the idle clip while making and while studying.

`effects.json`, list `"work"`: `"for"` (building ids, `bdg_vot_production1*`), `"when"`: `build`, `make`, `study` or `door`, then `effect`/`form`/`colour`/`size`/`at` as in the other lists
([effects-plan.md](effects-plan.md)). Of its own: `"at": "set"` (only `build`) = where a piece is being set down at this moment, at most `"count"` of them; `"seconds"` (only `door`) = how
long after the gate began to open; `"lamp": {"colour", "power" (candela), "range" (m)}` in place of `effect` = a real light without shadow that comes and goes in half a second.

### Model side

`K.part(name, pivot)` makes a piece and `K.key(clip, name, (second, {...}), ...)` moves it in a stage clip (`tools/remake/kit.py`; the example is `art/buildings/bld_barracks.py` in dow4-votann).
Keys count from the finished, idle building, so that stays the rest pose. Panes that glow lie under their dark glass and are lifted through it. Lamps are parts of their own, so they can come on last.
`tools/remake/stages.py` renders all stages without the game.

### How it works

- **Reading:** `plugin/Work.cs` looks every fourth tick on the simulation's thread, only at buildings that are drawn and have such clips or effects: the active productions
  (`ProductionSystem`), upgrades (`UpgradeSystem`) and research (`ResearchSystem`) with their progress. Nothing is changed there. Construction progress comes from the staged buildings (`Stages.cs`).
- **Drawing:** each clip lays only the joints it moves over the idle pose. Joints that stand still are not set again, so many pieces cost little.
- **Crowding:** building effects are the last of all in the limit of 40 (`MostEffects`), and give up a place for every unit that fires on the screen.
- **Falling:** a building site that is given up or destroyed falls as it stands; pieces that were still on their way to their place are gone at once.
- `OwnEffects = false` turns all of it off; the building then comes out of the ground as it used to. At the game's lowest effects quality there are no sparks, steam or light, the model still moves.

### State of the sample (2027-01-01)

39,050 triangles (38,450 with the door alone), 95 joints, outline and height as before. New when idle: the skylights are dark; they are lit only while something is made.

| Case | Result |
|---|---|
| Construction, squad, upgrade, walker, destroyed after the upgrade; close and with the game's own camera | seen (`work-film4`, which the owner saw; again `work-film9`; film: `~/.cache/dow4-build/buildings1/muster-hall-new.mp4`) |
| Jumping frames in the film | none of the building. In `work-film4` the light at the gate went out for one picture every second or so, because a clean-up of the donor's lamps took ours too; in `work-film9`, searched picture by picture, no longer |
| Given up and destroyed half built | falls as it stands, no piece hangs in the air (`work-odd9`, `work-odd15`) |
| Looked away and back, saved and loaded, half built | goes on where it was: saved at tick 1397, loaded at 0.60 built, sparks and lamps in order, finished at the same tick as without loading (`work-odd9`) |
| Looked away and back, saved and loaded, while it makes something | goes on where it was. In `work-odd9` the light of a gate that stood open at the moment of saving shone on before the shut gate after loading, until the next squad came out; repaired, and it goes out with the gate (`work-light1`) |
| Cost of the joints, eight halls at work in view | 0.12 ms a frame; 0.02 to 0.07 ms every fourth tick on the simulation's thread |
| Frame time with eight halls at work in view, limit 1 ms on average and 2 ms in the busiest seconds | **within the limit** (`work-many13`, RTX 5070 Ti, 1920x1080 medium): steam +0.01 to +0.14 ms, with the joints below 0.3 ms; graphics card +0.43 to +0.58 ms of 9.5 ms. Eight gates opening in the same moment: no difference in the frame (-0.27 to +0.11 ms), graphics card +0.02 to +0.10 ms. An older card (RX 5700 XT, `work-many14`, other work on the machine): no cost that rises out of the noise of about 1 ms |
| A recorded match replays the same | yes: a hall built, two squads, the upgrade and a walker, recorded with all of it shown, replayed with `OwnEffects = false`: 1,701 of 1,701 ticks equal (`work-replay12`, before that `work-replay9`) |

Last match: `work-odd15`, plugin 24dca8ea, commit 628b2e4 (construction, both falls, loading half built and while it makes something); `main` has the same plus what other tasks pushed meanwhile.

Not tried: an online match, a research (this hall has none; the code is the upgrade's), more than one pack with such buildings in a match.

How the frame time was measured: whole windows with and without the work, some seconds apart, swung by up to 10 ms with whatever else the machine did and told nothing (`work-many1`,
`-many9`, `-many10`, `-many12`). The order `blink name seconds` draws everything of ours and leaves it out by turns of 0.3 s, forty turns in a row, and compares each turn with the two beside
it. It covers what is drawn (steam, sparks, lamps), not the joints, which the plugin times itself (log: `work: ... buildings posed a frame`).

Runs: `tools/work_test.sh film | odd | light | many | replay`; films side by side: `tools/film_beside.py`.

## The other twelve Votann buildings (#77, in 0.9.1)

All thirteen go up piece by piece now. The Forge, the Armoury and the Hearthhold have a gate, and show what they make as the Muster Hall does; the others show an upgrade or
research in cyan.

**Names:** the stock game's "Armoury" with the tank lift (`production2`) is this pack's **Brôkhyr Forge**; the pack's own Einhyr Armoury is `production3`.

### A vehicle that comes up on a lift

Some vehicles have a clip of their own for coming out (`StartAnimationDuration`; the Sagitaur on the Gladiator's rules 5 s) and stand in the middle of the building until it is over. So:

`"stages": {"door": "door", "lift": 1.1}`: the door stays shut until only 1.1 s of that clip are left. A unit without such a clip opens it at once, in the same building. In
`effects.json`, `"when": "lift"` is the time before (the Forge: amber light on the ramp). It reads `TransitPuppetSharedState` on the simulation's thread and changes nothing there. Nothing in it is
Votann's: another pack needs the key and a hall with room for the vehicle.

### What the measurements asked for

`tools/door_test.sh ways <out dir> <repo>` makes each unit in turn; the log's `exits` and `drawn` lines give its place and its height above the ground.

| Building | Largest unit | The game's own floor | What was built |
|---|---|---|---|
| Brôkhyr Forge | Hekaton, 9.6 m wide, 8.4 m high, 13.2 m long | 2.5 m, ramp from 7.5 to 11.2 m out | The old hall was 11.6 m wide, smaller than the tank needs. **The Forge is larger now** (18.9 by 21 m, the place of the stock building); gate 10.2 by 8.5 m, four leaves that slide, open in 0.6 s because the Hekaton drives off at once |
| Einhyr Armoury | Steeljack, 4.2 m wide and high | 0.6 to 0.7 m, down at 15.4 m | the round vault door sinks into the ground; a causeway leads out |
| Hearthhold | squad and High Kâhl (3.1 m) | 0.2 to 0.4 m | units are first seen 4.5 to 7.5 m out and walk, so a gate in the wall (7.3 m) would open too late: a gate tunnel, gate at 14.8 m |

### What was seen in the game

Last match on the merged state: `votb-final`, plugin f2fc220b, commit 94199f9. The table: plugin f7657165 (0.9.0 with this work on top), no plugin fault in any run; before the rebase: `votb-ways4`, `votb-ways6`, `votb-lift`.

| Case | Result |
|---|---|
| Forge: Pioneer, Steeljack, Sagitaur, Hekaton | all four come out through the open gate (`votb-ways3`); the Hekaton again after the gate was made faster: leaves fully aside before its nose is there, no contact with the frame (`votb-usual`) |
| Armoury: four units; Hearthhold: squad and High Kâhl | gate open before the first one is there, shut behind the last (`votb-ways4`, `votb-ways6`) |
| Hearthhold: Trailmaster, its largest and fastest unit (speed 16) | the leaves are aside when his front wheel reaches the sill, 0.75 s after they start; nothing touches (`votb-trail`, plugin f2fc220b). A faster unit would need a faster gate |
| Hearthhold: Grimnyr, Einhyr Champion, Iron-master | not filmed: on foot, slower than the Trailmaster. A match sells only the commander chosen in the lobby; for a test, list him first under `heroes` in a copy of `pack.json` |
| Saved while the tank stands on the lift behind the shut gate, loaded | the gate waits, opens, shuts behind it (`votb-lift`) |
| Forge at work: looked away and back; saved and loaded | lights, steam and progress lamps as before (`votb-making`) |
| Forge half built: given up, destroyed, saved and loaded | falls as it stands, or goes on where it was (`votb-odd2`) |
| Going up | Forge and Hearthhold `votb-built3`, Armoury `votb-built5`, Fane `votb-built4`, Teleport Crest Array, Bulwark Emplacement and Sentry Gun `votb-built6`, Seam Tap and Core Generator `votb-points3`, Prospect Marker `votb-post5` (its third tier went up after the film had ended: in the log only) |
| Upgrade in cyan | Armoury: skylights, clear; Forge: only the melt in the bowl turns pale blue, easy to miss |
| Eight Forges at work in view | effects +0.03 and +0.08 ms a frame on average, joints 0.27 ms; gates moving +0.72, -0.58 and +0.97 ms (few samples, they scatter) (`votb-many`; limits 1 and 2 ms) |
| Eight Forges under construction in view | effects +0.40 ms a frame on average (`votb-sites`) |
| Sentry Gun and Bulwark Emplacement, rebuilt | both turn and fire along their barrels, to either side (`votb-guns2`) |
| A recorded match replays the same | yes: Forge built, upgraded, Sagitaur and Steeljack made, recorded with all of it shown, replayed with `OwnEffects = false`: 3,001 of 3,001 ticks equal (`votb-replay`) |
| Jumping frames in the film | none of a building; what the search finds is welding light, gunfire and the game's own camera shake (ground and buildings move alike) |

Film: `~/.cache/dow4-build/vot-buildings/vot-buildings.mp4` on `ai`. Not tried: a multiplayer battle.

For test scripts: the basic Forge (`_s1`) takes an order for a Sagitaur and never pays for it; raise `_s2`. A building raised within about 20 m of the headquarters takes it along
when it is destroyed, and the match is over. A post is bought on a taken point with the stock id (`upgrade bdg_com_requisition_s1 upg_spm_listeningpost`). On
`DeepDesert_mp_4P` slot 2 is an ally of slot 1.

## Eldar, Dark Eldar and Tau (#104)

All 51 buildings (17 a pack) go up in pieces and show what they work on; headquarters and production buildings let their units out. Made 2027-01-01 to 01-02, on branch
`buildings-4` of the three pack repos: **the looks wait for the owner's yes.** One small change in `plugin/`, on branch `buildings-4` too ("The mark" below); the packs run without it.

| | Eldar | Dark Eldar | Tau |
|---|---|---|---|
| Going up | wraithbone grows out of the ground, red stones and lights last | plates and blades unfold; on the Dais the crew jumps aboard last | panels slide together; the vehicle bay's ship and the Orca fly in |
| Making a unit | spirit stones circle round the building, drops of light fill up with the progress | a hooked wheel turns over violet light, violet smoke, lamps with the progress | drones lift off and circle, lamps with the progress |
| Upgrade or research | three stones, slower | a small wheel, slower | two drones, slower |
| Way out | a veil of webway light fills the arch; it lies on the floor of the shut portal no longer than it takes to close | knives drop into the floor; the Skimmer Shop opens its jaws | panels sink and the barracks' dome rises; the ship lifts off; the Kroot nest opens a lobe of its shell |

**Where the way out has to be:** `tools/donor_exits.py` reads it from the game's data. Front is -Y, metres, X turned round in Blender. All run straight out of the front, except:

| Donor building | Route | Ours on it |
|---|---|---|
| `bdg_ork_production2` | (-3.3, -0.3) to (-9.5, -10.0): 33 degrees to the side | Wych Cult Arena, turned until gate and stair lie on the route (`StageKit.along`) |
| `bdg_adm_production2` | (-1.2, 2.0) to (-3.0, -5.0): 15 degrees to the side | Kroot nest, likewise |
| `bdg_ork_hq` | (-1.5, -5.0) to (0, -17.5) | Kabal Fortress: fits its wide stair |

**Found on the way:**

- `Doors.cs` lays only joints that move or turn in the `door` clip. The Eldar veil only grows, so it was never drawn. Cured in the clip (4 mm of movement), not in the plugin.
- A layer squeezed flat is still there: the first frame of `door` is what the shut building shows all the time. Such parts have to start at size 0.
- **What hovers is higher than its `height`:** the Devilfish is 4.1 m tall, but its hull is drawn from 2.3 to 6.7 m above the floor (Sky Ray and Hammerhead 2.2 to 6.7). It went
  through the barracks' roof. Look at the model file's box, not only at its height. The dome now lifts with the door (`StageKit.take`).
- A recipe with a glowing material of its own has to name it in `LIT`, else a shining ball stands in the open before the building is round it.
- The Ork and Mechanicus exits above were found only on full-size crops of the film: in the small pictures the units seemed to come out of the gate.
- **What is all on its old joints swelled up as a whole** (three Eldar platforms, the Dais): there was nothing for the kit to cut into pieces. `StageKit._on_joints` now cuts each joint's own
  solids up and hangs the pieces on that joint, so the gun still aims as one.
- Smoke and steam stay white with `"colour"` alone: they are drawn in grey and need `greys=1`.
- **The mark:** where the Mechanicus drop a building from orbit (`production4`, here the Mont'ka Shrine), an object `..._marker` lies there for 9 s first. The plugin took it for the
  building: the finished shrine stood there, went away, was bombed and then built. `Overlay.cs` leaves the mark alone now; it concerns every pack on Mechanicus rules.
- Some starts hang while the game loads Deep Desert (`Waiting for ECS SubScene`): three of this task's, one of another session's with another pack. Once two games had started on
  `mars` in the same second and both hung. Whether that is the cause is not known. Repeat the run.

How it is made: `tools/remake/stagekit.py`, described in `tools/remake/GUIDE.md`; the test is `tools/stage_test.sh`.

### Seen in the game

2027-01-01 and 02, 1920x1080 medium. Plugin e6f3524e (`plugin/` as in commit 942982e) and, for the runs marked *, c329ca0b (`plugin/` of `main` at f19179a with the change for the mark). No plugin
fault in any of these runs.

| Run | Seen |
|---|---|
| `b4-film-eldar4` | Aspect, Support and Vaul Portal, Webway Assembly: going up, making, Guardians, War Walker, Jetbikes, Falcon, Scorpions, Wraithlord and Rangers out of the veil; shut, nothing of the veil is left |
| `b4-rest-eldar3` | Listening Shrine in three tiers, Webway Gate, generator, Soul Shrine going up; lance platform, Webway Portal and node finished (`b4-rest-eldar2`) |
| `b4-guns-eldar2`* | Shuriken and Heavy Brightlance Platform go up in pieces. The two Shuriken Platforms of the start, same model, turn to the Orks and fire (log: `aim check bld_platform ... off 0 degrees`, twice); the two new ones found no target in the 6 s the Orks lived |
| `b4-film-dke4`* | Hall of Blood, Wych Cult Arena, Skimmer Shop, Kabal Fortress: going up, making with violet smoke, Scourges, Incubi, Khymerae, Reaver Jetbikes, Wracks, Raider and slaves through the openings |
| `b4-rest-dke3`, `-dke2` | Dark Tower in three tiers, Slave Chamber, Soul Cage, Beast Pens, generator, barricade, Dark Lance going up; Laboratory, gate and node finished |
| `b4-dais`* | the Dais goes up in pieces, its crew jumps aboard; then it is the unit, drives and fires |
| `b4-film-tau4`, `-tau7`* | Fire Caste Barracks: Pathfinders, and the Devilfish under the raised dome without touching it; Kroot Shaping Centre: Krootox Riders and the Broadsides through the opened lobe |
| `b4-film-tau3` | Vehicle Beacon: Sky Ray and Hammerhead under the ship that lifts off; Cadre Headquarters |
| `b4-rest-tau`, `-tau2`, `-tau5`* | Listening Post in three tiers, beacon, both shields, turret, generator, Mont'ka Shrine after the drop; the other turrets and the node finished |
| `b4-orca2`* | the Orca flies in, a Drone Turret is set down under it; it is gone when that stands |
| `b4-study-tau2`* | research in the barracks and the Shaping Centre: two drones circle slowly |

| Question | Result |
|---|---|
| Frame time, eight Skimmer Shops at work in view, RX 5700 XT (`b4-many-dke2`) | -0.62, +0.51, +0.70 ms a frame (limit 1 ms on average); graphics card +1.27, +1.44, +0.95 ms; the pieces themselves 0.07 ms |
| Eight of their gates opening in the same moment | +1.36, +1.97, +0.06 ms (limit 2 ms in the busiest seconds): **inside, but without room on this older card** |
| The same with eight Aspect Portals (`b4-many-eldar`) | +0.38 ms at work in the one quiet window, the other two windows swung by 10 ms and more and say nothing; gates +0.97, -0.28, +0.46 ms |
| A recorded match replays the same | yes: all three packs in one battle, recorded with all of it shown, replayed with `OwnEffects = false`: 3,401 of 3,401 ticks equal (`b4-replay`, plugin e6f3524e; before the last changes to Dais, platforms, Orca and the mark, which only draw) |
| Jumping frames (every picture compared with its neighbours) | none of a building; what the search finds are welding sparks, gunfire and the test's own explosions |

Films for the owner: `~/.cache/dow4-build/buildings4/films/{eldar,dark-eldar,tau}.mp4` on `ai`, about two minutes each, brightened a little (gamma 1.25), a sheet beside each.

Not seen: research or an upgrade in an Eldar or Dark Eldar production building (seen on their listening posts' upgrades, same clip), army colours other than the packs' own on the new models (the shares
were made again for all 51), an online match. Eight Tau buildings at work were not measured.


## For the other buildings

- **Armoury (Space Marine rules, `production2`):** the tank comes up on a lift in the middle first. Solved with `"lift"`, see "A vehicle that comes up on a lift" above; the hall has to hold
  the largest vehicle of the pack.
- **Ork workshop (`production3`; Daemons on Ork rules):** vehicles come up out of the floor too.
- **Headquarters:** commanders and the first squads come out there; the Space Marine exit is 22.6 m from the middle.
- Where a building has no wall at the exit (Daemon altar), an opening in the steps or an effect may suit it better than a door.

- **Made for the Genestealer Cults on Ork rules** (#133, pack repository, on `main` since the owner's yes of 2027-01-01: `art/buildings`, `tests/buildings.sh`): all four halls and the bomb squig hut. What was learnt there: the tank of `production3` starts at
  the middle on the floor and is at the gate after two seconds, so a gate that opens at the start fits. The squig hut counts its waiting squigs as on their way out: its gate stays open. **A stage clip
  must hold only the joints it moves:** Blender's exporter writes every joint into every clip, the plugin lays all that are not at rest, and `make` then held the breathing growth still and squashed what
  `work` had brought out. `only_own` in the pack's `art/install_buildings.py` throws them out.

Check a building with `tools/door_test.sh packs <out dir> <pack repo>`; the log's `exits` lines give every model's way in metres.
