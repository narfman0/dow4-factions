# Remaking a faction's buildings

You are remodelling old low-poly game buildings from scratch in scripted Blender: same building, same place in the game,
far better shape. The old models hold 600-5,000 triangles; what looks dated is faceted outlines, flat walls with painted
detail, paper-thin parts. The old picture is your brief: everything PAINTED on it (panels, windows, vents, trims, pipes,
skulls, runes) becomes real geometry.

## Loop

1. Look: `tools/remake/shots.sh <race> <model> game,close,front,left,back,top`, then vision_analyze on
   `~/workspace/dow4-<race>/out/remake/<model>/compare.jpg` (old left; the right side is empty before the first build).
   `python3 tools/remake/palette.py <race> <model>` (use /usr/bin/python3) lists its colours.
2. Write `~/workspace/dow4-<race>/out/remake/<model>.py` (one recipe per model, Python, `from kit import *`). Shared parts of
   your faction go in `~/workspace/dow4-<race>/out/remake/common_<race with _>.py`, importable from every recipe: materials, trim
   profiles, window, buttress, vent, emblem. A tier 2/3 or a weapon variant is the tier 1 function plus its additions.
3. `tools/remake/build.sh <recipe>`: about 15 s, prints gates and errors, writes compare.jpg (old left, new right, same camera).
   LOOK at compare.jpg every time. Compare part by part with the old one and fix. Expect 3-6 rounds per building.
4. `tools/remake/build.sh <recipe> final`: 2048 px maps (4-5 min). Look once more. A model counts as done when the final build says
   `gates ok` and you have looked at its compare.jpg.
Run from `~/workspace/dow4-factions-remake`. Five builds run at once for all factions together; a wait of a minute is normal,
so do not start your own Blender. Give build commands a timeout of 600 s.
Builds go to a second machine when it is free (`tools/blender_away.py --away-status`); the log's `away:` lines say where one ran.

## What good means

- At the `game` view (how a player sees it: from above, small) it must read at once as the SAME building: same outline, same main
  parts at the same places, same colours, same facing. Then it must look clearly better there, not only in the close-up.
- Silhouette first (big shapes, curves round, walls thick), then secondary shapes (ribs, buttresses, rims, recesses, pipes, windows),
  then small detail. Detail in clusters with calm areas between, not an even sprinkle.
- Real depth: recess panels and windows 5-15 cm or more, step the plinths, let parts overlap and sit IN each other. No floating parts,
  no single-sided sheets, no two faces in one plane (flicker): offset by 1 cm or more.
- Do not simplify: if the old one has six spikes, a statue or cables, so has yours. If you cannot tell what a part is, take the
  `close` view or a crop (vision_analyze `region`), or the universe's own logic.
- Colours: match the old palette (materials `base` in sRGB 0-255). In the game brightness above ~180 burns out and below ~40
  is a black hole; the printed `COLOUR` 5/50/95 % should be near 40/80-120/165. Two to six materials, plus a glow where the old one glows.
- Triangles follow the game's OWN buildings (measured; those have no LODs either, and ours have none, so every triangle is drawn
  at every distance). Stay under, and pass the limit to the gate, `K.finish(tris=(2000, LIMIT))`:
  headquarters and production buildings 45,000; listening posts 30,000 (tier 2 35,000, tier 3 40,000); turrets 25,000;
  generators and power nodes 15,000; cover, banners and other small pieces 12,000. A plain building may take far less. Spend them on what is
  seen from above; use low `n` for small round parts (8-12).
- Box gate: each side of the box within 6 % of the old one. The game scales a model by its HEIGHT, so the highest point
  (often a thin spike) must stay as high. If the old box is set by a stray part, keep a part there.

## Moving parts

- `mapping.json` names bones that turn towards the enemy (`aim`) and clips. The first log line shows `aim`, their pivots and the clips.
  Everything that turns goes in `with K.on("<yaw bone>"):`, the barrels in `with K.on("<pitch bone>"):`. Keep the gun at the
  same place, pointing the same way. `K.old_bones` lists the rest; barrels that spin or recoil in a fire clip have bones of their own.
- Buildings without `aim` may move in their idle clip (a floating crystal, a fan, tentacles). Either tie the part to the old bone, or
  make own motion: `K.mover("ring", pivot, axis=(0,0,1), turns=1, seconds=12)` / `bob=.15` / `sway=6`, then `with K.on("ring"):`.
  Everything else is static by itself. Slow and small is right. If the old idle was barely visible, static is fine: say so.

## The kit (read tools/remake/kit.py once: every shape is there with a docstring)

`box prism plate revolve cyl tube spike sweep ring ball loft arch panels greebles rivets cable chain banner skull organic`,
placement `with K.at(T(x,y,z), rz(30)):`, `radial(n)`, `MIRROR_X`, `aim(a,b)`, outlines `ngon rect rounded inset`. `K.lo K.hi K.size K.mid` = the
old box. `plate` = floors with rims and grooves in one piece (convex outline); `organic` = parts melted into one skin (flesh, bone, rock,
statues), `bumps` for relief; `mat(..., extra=fn)` adds shader patterns (veins, scales, stripes).
Reference for the level of finish: recipe `~/workspace/dow4-eldar/out/remake/portal.py` (older style, own helpers), picture
`~/workspace/dow4-factions/out/support-portal-before-after.jpg`.
kit.py is shared by eight workers: do NOT edit it. Missing helpers go in your common file; report real bugs in your summary.

## Known traps

- `inset`/`plate` past the shortest edge of an outline makes it cross itself: smudged wedges.
- `prism` and `banner` stand in other planes than you expect: check with one quick build before repeating them forty times.
- Upright thin discs and ribbons need thickness. Bevel wider than half a part is clamped.
- Voxel size in `organic` must be under half the thinnest part, or it vanishes; a big body with a small voxel takes minutes and
  memory (limit 7 GB): split it.
- Black or noisy blotches in the picture are overlapping or inside-out faces: separate the parts.

- Two materials meeting on one flat surface bake a saw-tooth line: put a step of about 1 cm between them.
- Costly parts: `K.skull` 950 triangles, `K.chain` 100 per link, any bevelled `K.box` 44 (12 with `bevel=0`). Bevel only parts
  over 0.3 m; count triangles per function early. The common files of the first wave have lean versions.
- Dark specks in a fast build are sampling noise and go away in the final one. Final builds take 4-5 minutes: run them as a
  background terminal command, one per command.
- vision_analyze refuses a path after three looks: copy compare.jpg to a new name each round.

- After the final build run `/usr/bin/python3 tools/remake/audit.py <race>/<model>` (from `dow4-factions-remake`): overlap under 0.1 %, inside-out 0, small loop gap, and
  for guns the share of vertices that turn. A clip the mapping names may be missing only if the old one moves nothing (say so).

- Guns that hang under a bone between the yaw and the pitch bone (see the bone tree) need their mount or tower on that bone too, or they
  swing off it in the idle clip; no gate notices.
- A ring profile in `K.revolve` needs its first point again at the end as well as `caps=False`.

## Rules

- Write only under `~/workspace/dow4-<race>/out/remake/`. Nothing there is ever committed: no git commands. Do not touch
  `pack/`, `out/surface`, `out/models`, other factions, the game, or the server. Nothing is accepted until the owner has seen it.
- Own geometry only: never import, copy or trace meshes or textures of the old model or any other game into the new one.
- Never start your own heavy processes outside build.sh/shots.sh (one CPU core of this machine is faulty and resets it).

## The look at the end (every model, before anybody is shown it)

`tools/remake/qa.sh <race>/<model>` writes `out/remake/<model>/qa.jpg`: old above, new below, same pose and camera, close: both hands from four sides,
head, chest, feet; on vehicles six sides and every gun. Go through it picture by picture: is each part there, on the same side, the same way round, as
deep and as bright? `gates ok` and `audit.py` do not see a hand that is on backwards, a filled-in recess or a sign that shines too much; all three
happened in builds that had passed. The QA lines (distance between the two skins by bone) find missing and misplaced parts, not small ones.

- Hands: take the closing direction from the old finger joints (finger1 = knuckles, finger0 = thumb), never by eye or by a sign set by hand.
- Infantry also needs its movement sheet again after any change to hands or weapons.
- All of this is done in Blender. A match is the last step, not a way to look at shapes.
- `grime.py` after the materials and before `K.finish`: see its header. It makes a final build about three times as long; judge it on a `fast` build.

## Vehicles in the display-miniature look (`mini/`)

The owner's choice of 2027-01-01 for the Chaos vehicles: near-black coat, thin cold edge highlights, dark panel lines, aged gold borders, a little sculpted
ornament, light grime. Plan and state: `docs/own-art-plan.md`. The recipes are in git (`recipes/<race>/<model>.py`), the built models never are.

    tools/remake/mini/build.sh chaos/predator final           # ~/workspace/dow4-own-art/chaos/predator/: build/ as painted, above it the finished model, dark tones lifted
    tools/remake/testpack.py <pack repo> ~/workspace/dow4-own-art/chaos <copy> predator=5.2 --old --cards      # a copy of the pack with the finished models on
    DOW4_WS=<folder of the copy> tools/remake/qa.sh chaos/predator                                             # old against new, close

- `minipaint.py` paints by material NAME: a new recipe uses the names of `recipes/chaos/common_chaos_vehicles.py` (armour, panel, trim, dark, metal ...). The same names carry the
  army colours (`pack/paint.json` `only.<model>`): armour 0, panel 1, trim, emblem and star 2. Look at other schemes with `schemes.py` before a match.
- **Guns:** `clear.py` turns every gun of `mapping.json` `aim` over its whole arc and tilt and says how deep it cuts into its own hull, old beside new; `turned.py` takes pictures of
  the angles it names. First change the recipe (a magazine 7 cm shorter cured the Rhino), then the limits: `"left"`, `"right"`, `"down"` beside `"arc"`.
  Depths up to about 5 cm are mounts sunk in on purpose. Its depth is a rough figure: judge the named angle in a picture.
- The remake has the old hull's scale: `pack_models.py` writes the old height into the runtime file, so a pack's `height` number keeps its meaning and masts or trophies do not shrink the hull.
- The lines a model needs in `pack/mapping.json` wait in `recipes/<race>/mapping.json` until the faction is switched over.

## Construction, work and a gate for a building that is finished (`addstages.py`)

`build.sh` makes a building from its recipe; `addstages.sh` runs the same recipe and adds the movement before the unwrap, so that the recipe itself is not touched and the finished, idle
building looks as it did. What is added stands in the pack, `art/buildings/stages.py`: `MODELS = {model: (its height in the mapping, function of a Stager S)}`. Examples: dow4-sisters,
dow4-inquisition.

    tools/remake/addstages_batch.sh draft|final <log> <pack repo>:<model>[:heading[:build|work|all|no]] ...     draft = plain colours, a minute a building; final 4 to 7 minutes
    tools/remake/addstages_install.py <pack repo> [model ...]                                                    model, army colours, "stages", "work" (from art/buildings/fx.py)

- **One Blender for the whole list.** With ten workers on the machine every start waited up to twenty minutes for its slot; the same list in one start took a minute a building.
- `S.gate` cuts the opening and takes what stands in it, frame and steps included, as the leaves: shut, nothing shows. `S.hatches` does it with a piece of roof, for a unit taller than
  the building. `S.panes` puts light behind the glass that is there. `S.done` splits all the rest into pieces by height and side.
- What is not there in the idle building (scaffold, masts, dark panes) has the size 0.001 in the idle clip. A joint without a key in a clip stands at its full size there:
  `addstages_install.py` takes such joints out of the stage clips, or the scaffold comes back while something is made.
- An outline with two corners on one spot cuts nothing: the gate stayed shut while the roof opened, and the sheet hid it. The build now stops when next to nothing was taken.
- Corners may only be merged within one joint. Otherwise a leaf and the wall behind it share a corner and the wall is torn along when the gate opens.
- The size in the game is the mapping's height over the height of the **old** model. Lamps added on a roof do not change it, and a building made larger (Inquisition, tank hall) needs no new number.
- The core of a building bakes black, because it stands right behind the finished walls. `addstages_install.py` gives it masonry first (`addstages_light.py`, one to two minutes a building; for a whole
  pack run that with four at once before it). Only texels that nobody can see of the finished building change.
