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

## Finished: an avatar and his building

- `last_toll`: The Last Toll, 34 bones, 41,724 triangles. His chain has a bone a link; `anim.py` works chain and clapper out as a rope that the hand leads, and
  the tables in `clips.py` say where the clapper has to be when a blow lands. `sounds.py` computes his voice (groan, cracked bell, chain, water), nothing is recorded.
- `rotting_belfry`: the Rotting Belfry, 28 bones, 24,526 triangles. A building made here and not in `tools/remake/`, because every storey, bell and prop has a bone: it is
  put up piece by piece (`build_1`), its water rises (`fill_1`), its bells ring (`idle_toll`), and it breaks over the pit (`die_1`, Blender's rigid bodies).
- Shapes come from `art/avatars/parts.py`. `tools/avatar_art.py <pack repo> last_toll rotting_belfry` packs both with cards and sounds; `plugin/Stages.cs`
  shows the building's states and the avatar's ability clip (`"stages"` and `"cast"` in the pack's `mapping.json`); `tools/avatar_film.sh` films them in a match.
