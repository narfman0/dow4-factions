# Leader tools: rigs, clips and a build path for original leaders

Three rigs with clips and a placeholder body (a capsule on every bone): `heavy` (armoured biped), `serpent` (long tail, wings),
`floater` (hangs in the air, wings, pole weapon). Copy a folder, rename it, and write its `recipe.py` as a Blender script.

Leaders made here are original: their own name, silhouette, colours, emblem and gear. No existing character, print kit, miniature or
other game's model goes in, not as geometry, texture, tracing or template. The five Chaos avatars (the owner,
2026-12-31) start from Tripo models made from our own written descriptions; the credits say so.

`art/leaders/build.sh <leader> sculpt|fast|anim|final|look`; needs Blender 5.3 and a checkout of
[monster-forge](https://github.com/narfman0/monster-forge) beside this repository (or `MONSTER_FORGE=`).
Output goes to `~/.cache/dow4-build/leaders/<leader>/`, never into the repository.

- `plates.py`: armour shells with rolled rims, tapering limbs, weights along a chain. `make.py`: drops hidden faces if `CULL = True`.
- `bake.py`: bakes every part apart, so that colours do not bleed. Triangles are shared out by part name (`WEIGHT`).
- `unwrap.py`: lays the skin out flat for the bake (xatlas, a python of its own: the command is in the file). Blender's Smart UV cut a Tripo skin into thousands of scraps, and the gaps
  between them left 4 to 30 % of the picture for the figure: blotchy from close by, whatever the picture's size. Judge a bake by its points per metre, not by its pixels: the line
  `uv: patches ... of the picture used` in `bake.log` should say .4 or more. A 12 m figure then has 140 points a metre at 4096; Tripo's own 2048 picture has 73 to 88, so no more than that is ever there.
- `build.sh <leader> rebake`: bake, clips and GLB again from the sculpt that is there (`TRIS=` as in its `game.json`).
- Clips were keyed for the first weapons: check them again for each new weapon.
- Known faults: `heavy` right hand dips under the floor in `die_1`; `floater` pole weapon cuts the right shoulder.

## Finished: an avatar and his building

- `last_toll`: The Last Toll, 34 bones, 41,724 triangles. His chain has a bone a link; `anim.py` works chain and clapper out as a rope that the hand leads, and
  the tables in `clips.py` say where the clapper has to be when a blow lands. `sounds.py` computes his voice (groan, cracked bell, chain, water), nothing is recorded.
- `rotting_belfry`: the Rotting Belfry, 28 bones, 24,526 triangles. A building made here and not in `tools/remake/`, because every storey, bell and prop has a bone: it is
  put up piece by piece (`build_1`), its water rises (`fill_1`), its bells ring (`idle_toll`), and it breaks over the pit (`die_1`, Blender's rigid bodies).
- Shapes come from `art/avatars/parts.py`. `tools/avatar_art.py <pack repo> last_toll rotting_belfry` packs both with cards and sounds; `plugin/Stages.cs`
  shows the building's states and the avatar's ability clip (`"stages"` and `"cast"` in the pack's `mapping.json`); `tools/avatar_film.sh` films them in a match.

## An avatar from a Tripo model

- `bell_giant`: The Last Toll's body, 39 bones, 46,906 triangles, 8 clips. A Tripo model is one closed skin of a million triangles in one pose, with good pictures on it. So nothing is modelled
  or painted again; it is taken apart, rigged and baked down. About 15 minutes of machine time from GLB to pack, no Tripo credits. In order (`SRC` = `~/.cache/dow4-build/leaders/bell_giant/src`):
  1. `blender -b -P onepiece.py -- <model.glb> $SRC -90`: turned to face -Y, 2.0 units high, welded, pictures taken out. Same for every model.
  2. `python bell_giant/cut.py $SRC` (scipy): what has to move by itself comes off along the least seam (`onepiece.cut`: folds and changes of colour are cheap to saw). It parted the bell from the belly
     wall it was grown to. Thin links of a chain do not part cleanly: throw them away and hang own ones, as here.
  3. `skeleton.py`: joints read off grid pictures and cross-sections. Put them in the pose the model has.
  4. `blender -b -P weights.py -- --grid $SRC`, then `python weights.py $SRC`: skin weights by the way through the flesh. Blender's bone heat fails on such a skin. A fat trunk needs its bones spread
     to the flanks (`WIDE`), else the arms pull the belly up.
  5. `recipe.py`: the parts as objects with their own pictures, holes closed, army colours by place and colour (`z0`, `z1`), a coat of paint on pads and straps so that they take the army's colour.
  6. `anim.py`, `clips.py`: as for the others; flail, both bells, clappers and belly are worked out. `anim.py` prints the width of every clip in metres, with and without the flail.
- `unblinking`: the same way for a bird with wings and a staff, 45 bones, 46,438 triangles, 8 clips. New in it: a leg of three pieces (thigh, shin, scaled shank; `solve()`), cloth that hangs and is pushed by the
  legs, a staff that points where the table says and is set down with every second step, wings that lift without getting wider. `shots.py` takes close pictures of any moment (`anim.py --keep` saves the clips).
- **A building from a Tripo model: `obelisk_ring`**, 46 bones, 30,873 triangles, 5 clips. `cut.py` saws by planes (platform in eight wedges, obelisks off their sockets and through the middle) and moves the places on a cut
  onto the plane, so an edge is straight. `recipe.py` puts lids where a cut is seen and plain rock behind the platform's shells, and copies an obelisk to make nine of seven. What lights up is a second, bright
  surface on a bone of its own that waits inside the stone at 0.8 of its size; `"fill"` may move joints and make them larger (`plugin/Stages.cs`).
- `fourfold`: a giant with two different wings, a sword grown into the fist and cloth that touched the legs, 35 bones, 47,469 triangles. New in it: the cloth is a skin of its own, weighted by height only (joined to
  the legs it tore); the wings shut in a blow, because a 14 m passage is narrower than his reach. Army colours: count bronze in the shade as plate, only bright edges as trim, and look at the masks on the body before
  baking (the first bake gave his plates 5 % of the picture, and three schemes looked alike in the match).
- `altar_of_four`: a building cut into 24 pieces that all hang on the root. `close()` shuts every cut with broken stone, sunk under the skin so that it never shows through the steps. The streams are faces of the
  model, lifted out as skins of their own in four lengths; the meter raises them one after the other.
- **`plague_cauldron`: the Rotting Belfry**, 42 bones, 37,041 triangles, 5 clips (the older `rotting_belfry` is the draft it replaced). `cut.py` saws the vat into eight wedges, the ribs at their collars, and frees bells,
  clapper, chains, slime and the five streams; a crumb goes to the piece it hangs on. The model is filled to the brim, so `recipe.py` gives the vat an inner wall, drawn along the edge the slime left. Traps:
  - An edge with more than two faces makes the baking step lay a lid over a wedge's whole open side (black or green plates between the roots): `split()` parts such edges first.
  - At rest nothing may stick out that a clip hides: the game can draw one frame of the rest pose when the building site turns into the building. Spill and splash lie small under the vat's floor, the slime is low.
  - Rough, open pieces shrink away in the smoothing before the unwrapping, and every face got an island of its own: `RUBBLE` in `bake.py`.
  - A meter has to be read from 105 m at 45 degrees: a rising level alone hardly shows, so the empty vat has a puddle on a dark floor and the pipes begin to run one after another.
- `final_encore`: the same way for a dancer with four arms, 43 bones, 49,320 triangles, 8 clips. New in it: two pairs of arms, claws whose finger opens, a fan of mirrors that spreads and tips forward (the model's
  leans back and was a thin line from the game's camera), train and apron as chains. A model of a million triangles takes more memory than `srv` has: `thin.py` (250,000) before recipe and bake.
- **A building in pieces: `mirrored_theatre`**, 37 bones, 41,995 triangles, 5 clips. `cut.py` saws a round wall into sectors by angle and height; `piece(..., inner=)` in `skin.py` closes the edge of a thin wall with a
  strip into its middle, where the usual fan round the middle of a hole would cross the room. The light is a bright copy of each pane that stands inside the wall and is pushed out through the dull one by
  `fill_1`. The fall: masks, pipes and upper walls by rigid bodies, each of which meets only floor and stage (they overlap from the start, and together they blew apart); the lower walls tip by rule.
- `FILM=10` draws only every tenth frame of the clips, for a quick sheet.
- Traps: welding leaves folded and double faces, and one of them stalls Blender's thinning for ever (`piece()` drops them). Moss threads from arm to flank tear when an arm goes up: `weights.py` finds
  them by thickness, `recipe.py` cuts them. A hand under the floor must not lift the whole body off it (`solve()`).
- **Army colours:** a node named `ZONE` in a material says how much of the army's three colours a place takes; `bake.py` bakes it to `textures/zone.png`, `tools/avatar_art.py` turns
  that into `avatar.paint`. A material without the node keeps its own colours.
- `tools/avatar_film.sh <pack repo> <run folder>`: `WHAT=whole` films him from the belfry to his fall and in the colours of `SCHEMES`, `WHAT=passage` in the narrowest passages, `WHAT=fog` what is always around him, standing, walking, fighting and falling.
- **What is always around him** (fog, embers, warp light): a line under `aura` in the pack's `effects.json`, no code. Smoke takes a colour only with `greys=1`. Look at it from the front, close: it must not hide
  what the model is about, here the bell in the belly.
