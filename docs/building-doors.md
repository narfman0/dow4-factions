# Doors: units walk out of their building

Asked for by the owner on 2026-12-31: a squad or vehicle of a pack popped up in the middle of its building. First version: the door opens, the unit walks
out, the door shuts. Movement and light while a building works are a later version of their own.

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

Not tried: a saved game loaded while a unit is on its way out, a multiplayer battle, the gunship delivery (it uses no door). No tank comes out of this hall.

## For the other buildings

- **Armoury (Space Marine rules, `production2`):** the game brings the tank up on a lift in the middle first; it reached the front wall only after 6.8 s (108 ticks). A
  gate that opens at the start would show it rising out of our floor. Either a hatch and lift in our model, or a gate that opens later (the clip can wait).
- **Ork workshop (`production3`; Daemons on Ork rules):** vehicles come up out of the floor too.
- **Headquarters:** commanders and the first squads come out there; the Space Marine exit is 22.6 m from the middle.
- Where a building has no wall at the exit (Daemon altar), an opening in the steps or an effect may suit it better than a door.

Check a building with `tools/door_test.sh packs <out dir> <pack repo>`; the log's `exits` lines give every model's way in metres.
