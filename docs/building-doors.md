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

## Chaos, the four legions and the Daemons (#103, for the version after 0.9.1)

Fifteen Chaos buildings (Chaos Space Marines, World Eaters, Death Guard, Thousand Sons and Emperor's Children use the same ones, each in its own army colours **and with fire of its own colour**) and eleven of
the Daemons. All go up piece by piece and glow while something is studied; those that make units also show it and open. No plugin code was changed for them, except the test order `build`.

| Building | How it opens | Largest unit it was built for |
|---|---|---|
| Chaos headquarters | the front splits down the middle like jaws: roof halves tip out over the bastions, gable halves swing aside | a Daemon Primarch, 10.9 m high, 10 m wide with wings: nothing may stay over his head |
| Chaos temple (`production1`) | turned round, so that the summoning pad lies in front; its star door and floor part in two jaws, a ramp leads out | a walker, 9.4 m wide, 8.2 m high |
| Chaos machine pit (`production2`) | the eight arrows of the star fold down into the forge, an iron grating carries the vehicle that comes up; the deck is as high as the game's own floor (2.5 m), with a ramp; spire and clamps stand at the back left now | Land Raider, 12 by 13.8 m |
| Chaos daemon pit (`production3`) | a cleft in the front of the mound, two floor leaves tip up, the wheel hangs over it on two posts | Dreadnought, 5.3 m wide, 6.5 m high |
| Daemon headquarters | the floating gate sinks to the ground, the slabs of meat become a walkway; units step out of the swirl | Bloodthirster, 8 m |
| Daemon lesser portal (`production1`) | the tiers sink, the pool floods over them, a stair leads out | 3.3 m high |
| Daemon pit of horns (`production2`) | the horns bend aside, the maw opens | 3.5 m wide |
| Daemon warp gate (`production3`) | an upright tear between the halves of the arch | Slaughterer, 9 m |
| Daemon gateway (`gorkanaut`) | is gone the moment it is finished (it becomes the Brass Scorpion): its construction is the show | |
| Daemon obelisks (`squighut`) | a small rift in the ground between the rows | 1 m |

### Seen in the game (2027-01-02, Deep Desert, no plugin fault in any run; plugin e07e7c1b built from 001b6ce where nothing else is said; `b3-dae-halls1` an earlier build, e8254483; `b3-csm-rest2` a later one, bb31e382)

| Pack | Runs | Seen |
|---|---|---|
| Chaos Space Marines | `b3-csm-halls2`, `b3-csm-rest2`, `b3-csm-points` | the four buildings that make units, close: going up, a squad, the largest unit (walker, Land Raider, Dreadnought, Abaddon), upgrade; research (glows), gate, generator, tower, turret going up; power node and the post's three tiers. (`b3-csm-rest1` showed neither node nor post: another player held the points) |
| Thousand Sons, World Eaters, Emperor's Children | `b3-tso-pack1`, `b3-wea-pack1`, `b3-emc-pack1` | the whole pack in one film: power node, post, all halls, largest units, primarch, research building, guns; fire in the legion's own colour. The post's further tiers and the research at work: next row |
| Death Guard | `b3-dgu-pack3` (plugin 0268240a) | the same, in sick green |
| All six, what the runs above missed | `b3-{csm,wea,dgu,tso,emc,dae}-points` (`buildings_test.sh points`; plugin bb31e382, built from 9b953f7) | the post's second and third tier **going up**, which takes 3 to 4 s some 40 to 50 s after the order (the films before showed only the glow on the old tier); the research building glowing in each legion's colour; for the five Chaos packs the small turret's upgrade to missiles, glowing and finished. No order given up |
| Chaos, what no builder sets up | `b3-csm-drop2` (plugin 40353f42) | the Dreadclaw after the landing |
| Daemons | `b3-dae-halls1`, `b3-dae-pack5`, `b3-dae-hq1` (the last two plugin 40353f42) | every building going up: post and its tiers, portal, pit of horns, warp gate with the floor over the shaft, headquarters, generator, workshop (glows during research), banner, gun tower, gateway, obelisks; the largest units come out free, the Bloodthirster through the burning gate of the headquarters |

Eight Chaos machine pits at work in view (`b3-csm-many1`, RTX card of `ai`): effects +0.04, +0.22 and +0.06 ms a frame, joints up to 0.21 ms; eight opening at once +1.30, +0.25 and -0.24 ms (few samples). Limits: 1 ms on average, 2 ms in
the busiest seconds.

**No building jumps:** `tools/film_jumps.py` (the test of `mot4.py`, for whole films) finds no frame in any of the films in which the picture jumps away and back. Tile by tile it names the game's own welding
flashes and a few slow frames of a busy machine; the strongest ones were looked at one by one.

**Replay:** a battle with all of it drawn, replayed with `OwnEffects=false`, is the same over 3001 ticks (`b3-csm-replay1`).

**Drop pods** fell as the game's own red one until #158: next section. **Open:** the Thunderhawk that brings vehicles (`deploy_spm_thunderhawk_delivery`) has no model of ours. Not seen: a multiplayer battle.

### Made with

- `tools/remake/staged.py` (class `SKit`, for recipes of any race): `pieces`, `rise`, `grow`, `put`, `lamps` for going up; `pane`, `rift`, `bar`, `fires` for work. It also works for guns that aim. Worked example at the
  end of `art/buildings/bld_circle.py` in dow4-chaos. `tools/remake/stage.sh` builds a recipe and draws all stages, `stages.py` measures the finished building now and no longer the sunken first frame.
- `art/buildings/points.json` in dow4-chaos and dow4-daemons says where smoke, fume and light go, in the model's own units; `tools/remake/stage_tables.py` writes `"stages"` and the `"work"` effects of all six packs from it.
- `pack/paint.json`: `"fire": [[forge], [heart]]` = the colours that `tools/remake_colours.py` gives the fire in a legion's copy; `"work": {"fire": "#rrggbb", "set": "vapour"}` = light and fume, and vapour in place of welding sparks.
- `tools/buildings_test.sh halls | rest | pack | drop | many | replay <out> <pack repo>`: the films and measurements for any pack on Space Marine or Ork rules.

**What was learnt:**

- **The Ork workshop cuts a hole into the ground** (`ork_production3_environmentmask`, `FloorCutout`: 7.57 by 13 m, 6 m deep), for its lift. On the Daemons' gate it always showed as a lit pit, later as a dark one. A model on
  these rules needs a floor of its own over it: the gate has one of stone and brass now. Of the ten Ork buildings only this one has such a hole.
- The unit's own floor is fixed (see the heights in `door_test.sh ways`): a deck or ramp has to be built to it, not the other way round.
- A building card is rendered from the finished building (`render_portraits.py`); without that a model without an idle clip was photographed in the first frame of its construction.
- On Ork rules with two headquarters the units came out of the new one, once it stands (about 670 ticks after the order).
- On Ork rules one builder leaves his site when he is sent to the next, and of two builders sent in the same frame only the second goes: the film of the whole Daemon pack first lacked half the buildings. `build` now sends the
  nearest free builder, `buildings_test.sh` brings three and waits 6 ticks between two orders.

## Sisters of Battle, Inquisition, Custodes (#105, for the version after 0.9.1)

The owner said yes to the looks on 2027-01-02. The buildings were finished already; `tools/remake/addstages.py` adds the movement to them without touching their
recipes (`tools/remake/GUIDE.md`, last section). The Custodes wear the Inquisition's buildings in gold: `art/buildings/make.sh` in their repository makes them again from the Inquisition's.

| | Sisters | Inquisition and Custodes |
|---|---|---|
| Going up | scaffold, the walls in pieces | the walls in pieces, floodlight masts |
| At work | light behind the windows, candles and censers, incense | light behind the windows, control desks and red warning lamps at the gate |
| Gates | convent, mechanised bay, reliquary, headquarters | barracks (with a piece of roof), tank hall, hall, headquarters |

- `"stages": {"early": 0.5}`: the gate begins to open so many seconds **before** the unit is finished, for a gate close to where units are first seen. It needs a clip for `make` or `work`; it reads the
  progress only, like `Work.cs`.
- The tank hall is larger than it was, for the Land Raider (12.2 m wide, 6.3 m high, standing on the game's floor at 2.5 m).
- **Heights count from z = 0 of the model**, which the game puts on the ground. Several foundations reach metres below it. Counted from the lowest point, lamps were half buried and a gate too low.
- **The bake turns a building's core black**, because it stands right behind the finished walls, and during construction one looked at a black slab. `tools/remake/addstages_light.py` gives the
  texels nobody can see of the finished building (looked at from 43 sides) rough masonry. What one can see stays: 3 of 374,000 pixels of the headquarters differ. `addstages_install.py` calls it.
- In a test, `raze` twice in one tick hits the same building twice. The next one then goes up inside the one still standing; `work_test.sh builds` waits in between now.

### State on 2027-01-02

Construction of the halls, headquarters and small buildings, frame time (Inquisition) and the game's camera: plugin 4ed87ee7, commit 07ddfb2. The other runs: plugin c5e8297e, before the rebase;
`Doors.cs`, `Stages.cs` and `Work.cs` are the same in both. Runs named `b5g-`: plugin 99f8cc2e, commit ed2f2a3, rebased on `main` after the Chaos buildings. Runs named `b5h-`: plugin 07677853, commit 7f39b0f, `main` with the drop pods (#158).
No plugin fault in any run.

| | Sisters | Inquisition | Custodes |
|---|---|---|---|
| Halls, headquarters, research building, redeployment, turrets going up | `b5f-sob-builds` | `b5f-inq-builds` | `b5f-cus-builds` |
| Node and generator going up, with the masonry | `b5g-sob-points` | `b5g-inq-points` | `b5h-cus-points` |
| Listening post going up, its upgrades ordered | `b5g-sob-post` | `b5-inq-post` | `b5h-cus-points` |
| Second and third tier of the post going up (within 4 s, some 40 s after the order), research at work, the small turret and its missiles | `b5g-sob-tiers`; the turret's candles during the upgrade `b5h-sob-turret` | `b5g-inq-tiers` | `b5h-cus-points`; one post model for all tiers, the Inquisition's in gold |
| At work, and every unit of the four gates coming out | `b5-sob-ways2` | `b5-inq-ways2`; jetbikes, Dreadnought and tanks again in `b5g-inq-ways` | `b5-cus-ways` |
| Largest unit of the tank hall | Incarcerator, clear | Land Raider, clear | Coronus Grav-Carrier, clear |

| Measured | Result |
|---|---|
| Eight barracks at work in view, a frame on average | Sisters +0.13 and +0.32 ms, Inquisition -0.07 to +0.10 ms, Custodes -0.24 to +0.06 ms (`b5g-cus-many`); graphics card -0.16 to +0.63 ms (limit 1 ms) |
| Their gates opening, a frame on average | Sisters -0.17 to +0.27 ms, Inquisition +0.04 to +0.28 ms; graphics card up to +0.39 ms, one sample of the Inquisition +1.62 ms; Custodes at most +0.90 ms, graphics card +0.74 ms (limit 2 ms) |
| A recorded match replays the same | yes: Inquisition, barracks built, upgraded and at work, recorded with all of it shown, replayed with `OwnEffects = false`: 1,701 of 1,701 ticks equal (`b5-inq-replay`) |
| Frames that jump away and back | none of a building. Two in `b5f-inq-usual`, where the whole picture shakes under a dropship |
| The game's own camera | `b5f-inq-usual`: lit windows, red lamps, smoke, the gate and the Land Raider are easy to read |

**The Sisters' small turret** showed nothing during its upgrade until the review of 2027-01-02 found it. It has a candle bank now, as the large one: lit from the order to the finished missiles (14.5 s), then out
(`b5h-sob-turret`). Close up it is plain to see; with the game's own camera the flames are a few bright pixels.

The Custodes' buildings burn nothing: light while they work, no smoke, so the log counts 0 effects there.

Not seen: a replay of the Custodes (the same models and clips as the Inquisition's, with statues); a multiplayer battle.

Films, one a pack: `~/.cache/dow4-build/bld5/{sisters,inquisition,custodes}-buildings.mp4` on `ai`, brightened (gamma 1.35), construction at four times the speed. The parts with work and gates are
older than the masonry, the Custodes' post too: `b5h-cus-points.mp4` beside them shows it as it is now, `b5h-sob-turret.mp4` the Sisters' turret. Three runs on `mars` hung while loading the map (`the match did not start within 5 minutes`), as runs of other tasks with other builds did; they were repeated.

## Drop pods (#158, for the version after 0.9.1)

**Why the pod was the game's own for two seconds:** it is two objects, one after the other. `deploy_spm_droppod` falls (58 m in 0.17 s), opens (0.55 to 0.9 s) and lets the squad out (0.85 s); after 2.35 s
it is taken away and the building `bdg_..._droppod_..._s1` stands there, finished. Every pack named a model for the building only. The plugin had seen the falling one from its first picture and found no model for it.
The falling one has the same id in every pack.

**Pack side**, `mapping.json`: the model also gets the key `"deploy_spm_droppod*"`, and on the model stands how it comes down:

- `"drop": {"clip": "build", "at": [[0.17, 0.158], [0.25, 0.2], [0.6, 0.44], [0.95, 0.65], [2.6, 0.67], [3.9, 1]]}`: by seconds since it came into sight, how much of the clip is shown. Before the first point: that pose,
  in the air. It goes on over the change of objects.
- `"drop": {"ground": true, "at": [[0.1, 0], [0.75, 1]]}`: nothing falls and no smoke of the game's is drawn, it opens where a pod would land. Without a clip it grows to its size between the first point and the last.

**Plugin**, `plugin/Pods.cs`: the model hangs on the joint that carries the game's pod (`root_JNT`), so it comes down the same way, into the game's own dust and flying stones, which stay. Its clock is the game's own for that object.
Pods are loaded as a battle starts: a model is otherwise loaded when it is first seen, and that took longer than the fall. Looks only. `[Test] PodFalls=false` = as before.

| Packs | What is seen now |
|---|---|
| Chaos Space Marines, World Eaters, Death Guard, Thousand Sons, Emperor's Children | the Dreadclaw falls with its claws spread, lands on its belly, the claws lift it, the armour folds down over the fire inside while the squad gets out, and shuts again. Its clip `build` had been made for this (#103) and was never shown: the game sets the pod down finished |
| Eldar (branch `droppod` of dow4-eldar, waits for the owner's yes) | the webway portal opens on the ground in 0.65 s; nothing falls. Once it has a clip of its own for going up (#104), name that in `"drop"` |
| Sisters, Inquisition, Custodes, Votann | no pod of their own: the game's, from the sky to the end. `tools/pack_check.py` (2e) names a pack that has only half a pod |

Test: `tools/buildings_test.sh pod <out> <pack repo>` (three pods, two of them with every 1/60 s as a picture; the log counts the frames in which the game's own was drawn: `donor watch: pod`), `POD=1 tools/buildings_test.sh replay`.

Seen in the game (2027-01-02, Deep Desert, plugin 9c8b2746 built from a7a3d5a, no plugin fault in any run):

| Run | Result |
|---|---|
| `pod-csm3` Chaos Space Marines, `pod-wea2` World Eaters, `pod-eld2` Eldar | three pods each: the game's own drawn in 0 of their frames, ours in all but the first one of each, before the pod has its place in the sky; the first pod of the match is seen from 52 to 56 m up at the game's own pace; no jump where the building takes over |
| `pod-csm-old`, `PodFalls=false` (plugin 92cc968d) | as before: the game's own drawn in all 135, 135 and 245 frames |
| `pod-replay2` | two pods recorded, replayed with `PodFalls=false`: SAME, 1401 ticks |

Films: `~/.cache/dow4-build/droppods/{csm,wea,eld}.mp4` on `ryza`, brightened (gamma 1.5). Not seen in a match: Death Guard, Thousand Sons and Emperor's Children (same table lines; their models hold the same clips), the pod with
missiles (same model, covered by the key's `*`), a multiplayer battle.

## For the other buildings

- **Armoury (Space Marine rules, `production2`):** the tank comes up on a lift in the middle first. Solved with `"lift"`, see "A vehicle that comes up on a lift" above; the hall has to hold
  the largest vehicle of the pack.
- **Ork workshop (`production3`; Daemons on Ork rules):** vehicles come up out of the floor too, through a hole in the ground that the model has to cover (Daemons, above).
- **Headquarters:** commanders and the first squads come out there; the Space Marine exit is 22.6 m from the middle.
- Where a building has no wall at the exit (Daemon altar), an opening in the steps or an effect may suit it better than a door.

- **Made for the Genestealer Cults on Ork rules** (#133, pack repository, on `main` since the owner's yes of 2027-01-01: `art/buildings`, `tests/buildings.sh`): all four halls and the bomb squig hut. What was learnt there: the tank of `production3` starts at
  the middle on the floor and is at the gate after two seconds, so a gate that opens at the start fits. The squig hut counts its waiting squigs as on their way out: its gate stays open. **A stage clip
  must hold only the joints it moves:** Blender's exporter writes every joint into every clip, the plugin lays all that are not at rest, and `make` then held the breathing growth still and squashed what
  `work` had brought out. `only_own` in the pack's `art/install_buildings.py` throws them out.

Check a building with `tools/door_test.sh packs <out dir> <pack repo>`; the log's `exits` lines give every model's way in metres.
