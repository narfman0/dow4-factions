# Leader tools: rigs, clips and a build path for original leaders

Three rigs with clips and a placeholder body (a capsule on every bone): `heavy` (armoured biped), `serpent` (long tail, wings),
`floater` (hangs in the air, wings, pole weapon). Copy a folder, rename it, and write its `recipe.py` as a Blender script.

Leaders made here are original: their own name, silhouette, colours, emblem and gear. No existing character, print kit, miniature or
other game's model goes in, not as geometry, texture, tracing or template. Exception by the owner, 2026-12-31: the five avatars are built from print kits of his
library; the maker is named in [pack-credits.md](../../docs/pack-credits.md), and only the finished, baked model goes out, never the kit's files.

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

## An avatar from a print kit

- `plague_giant`: The Last Toll's second body, 44 bones, 45,483 triangles, from jimjimjimmyjim's kit (Thingiverse 4440306). The kit is one closed shell in six poses with the same
  triangles in every file, and that is worth more than one good pose:
  - `poses.py <kit dir> <out.npz>` finds from the poses what bends where: rigid motions and skin weights, no hand painting. Numpy only, 2 to 3 minutes.
  - `body.py` (Blender) makes the body whole: arms away from the flanks, the torn left leg replaced by the right one mirrored, one new closed surface by distance fields. Weights go along.
  - `weapons.py <file.3mf> <out.npz>` takes the weapons out of a `.3mf`.
  - `recipe.py` adds what the smooth sculpt lacks: sores, slime, entrails, teeth, rust, bells, plate, chains.
  - `anim.py` and `clips.py`: pose tables; flail, bells and belly hang on ropes and springs that follow the hand.
- **Army colours:** a node named `ZONE` in a material says how much of the army's three colours a place takes; `bake.py` bakes it to `textures/zone.png`, `tools/avatar_art.py` turns
  that into `avatar.paint`. A material without the node keeps its own colours.
- `WHAT=avatar tools/avatar_film.sh <pack repo> <run folder>` films him alone: stands, walks, fights, ability, falls, then the army colours in `SCHEMES`.
