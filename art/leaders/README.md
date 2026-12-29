# Leader tools: rigs, clips and a build path for original leaders

Three rigs with clips and a placeholder body (a capsule on every bone): `heavy` (armoured biped), `serpent` (long tail, wings),
`floater` (hangs in the air, wings, pole weapon). Copy a folder, rename it, and write its `recipe.py` as a Blender script.

Leaders made here are original: their own name, silhouette, colours, emblem and gear. No existing character, print kit, miniature or
other game's model goes in, not as geometry, texture, tracing or template.

`art/leaders/build.sh <leader> sculpt|fast|anim|final|look`; needs Blender 5.3 and a checkout of
[monster-forge](https://github.com/narfman0/monster-forge) beside this repository (or `MONSTER_FORGE=`).
Output goes to `~/.cache/dow4-build/leaders/<leader>/`, never into the repository.

- `plates.py`: armour shells with rolled rims, tapering limbs, weights along a chain. `make.py`: drops hidden faces if `CULL = True`.
- `bake.py`: bakes every part apart, so that colours do not bleed. Triangles are shared out by part name (`WEIGHT`).
- Clips were keyed for the first weapons: check them again for each new weapon.
- Known faults: `heavy` right hand dips under the floor in `die_1`; `floater` pole weapon cuts the right shoulder.
