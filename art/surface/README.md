# Dirt on finished models of our own

For a model that is finished but too clean: new pictures, and nothing else. Mesh, skeleton, clips, size and barrels stay as they are, byte by byte; both scripts check that and stop otherwise. First used for the trucks, Sentinels,
Aberrant and Hypermorph of the Genestealer Cults ([plan](../../docs/genestealer-cults-plan.md), section 17).

| Step | What | With |
|---|---|---|
| 1 | A `"wear"` block in the model's own file (`../vehicles/<faction>/<name>.json`, `../infantry/figures/<name>.json`): heights in metres, strengths 0 to 1, places of soot, marks and scars | a side view with a metre grid |
| 2 | `wear.py <file> <raw.npz of the bake> <name>.glb <work dir>/<name>`: about a minute, no Blender; `fast` = half the picture size, 10 seconds, which is as sharp as the game shows it | `/usr/bin/python3` (numpy, Pillow) |
| 3 | `to_pack.py <work dir> <pack repo> <name> ...`: `.tyrm` and `.paint` | |
| 4 | `tools/pack_cards.sh <pack repo> <name> ...`: the cards show the surface too | |

`../vehicles/paint.py`, `../vehicles/clips.py` and `../infantry/{recoat,anim}.py` write the clean pictures again: after any of them run `wear.py` once more.

## What the layers do

Mud climbs from the ground with a ragged edge and single splashes above it; on wheels and drums it follows the distance from the axle, because they turn. Dust lies on what faces up. Rust and grime come out of the gaps (baked shade and hollows
of the normal map) and run down the walls. Paint is gone along the sharp outer edges of the mesh and in flakes. Soot sits where the file says: exhausts, barrel ends. Marks of the Cult are stencils and claw marks that wear off with the paint under them.
Bare skin (`"skin"`) gets another complexion by its lightness, with bruises, sallow patches, blemishes and scars, some of them stitched.

## Learned

- **Whatever lies over the paint is taken out of the army's share**, so mud and rust stay mud and rust in all colour schemes, and the scheme still reads.
- **Keep the paint strong and lay the dirt on top.** With the paint itself dulled as well, the trucks turned one brown and no longer matched the buildings. Now the orange is a little stronger than before, and two thirds of the surface are covered.
- The game draws these pictures at half size (1024): one dot is 24 mm on a truck, 7 mm on an Aberrant. Chips below 5 cm on a truck do not exist for the player.
- Lilac skin: pulling it all the way to sallow made an ordinary ogre of him. About 40 % of the old colour has to stay, bruises carry the violet.
- Mud on feet needs a low, ragged edge, else it looks like socks.
