# Avatars and their buildings: drafts

Rough shapes for the owner to choose from ([avatars-plan.md](../../docs/avatars-plan.md), step 7). Original designs, made in code from
[monster-forge](https://github.com/narfman0/monster-forge)'s `tools/build/kit.py`; no other model goes in. The line-up pictures load Mortarion, a Plague
Marine and the Daemon Pit from the Death Guard repository, only for size.

- `parts.py`: cracked bell, clapper, chain, timber, twisted roots, moss, water, pit, and their materials.
- `drafts.py`: avatars `a` `b` `c`, towers `t1` `t2` `t3`. `sheet.py`: all pictures on one sheet.

```
mkdir -p ~/.cache/dow4-build/avatars/kit && cp ../monster-forge/tools/build/kit.py ~/.cache/dow4-build/avatars/kit/
export PX=800 SPP=128; B="tools/blender_away.py -b --factory-startup --python-exit-code 1 -P $PWD/art/avatars/drafts.py --"
$B close a b c t1 t2 t3; $B line avatars; $B line towers; /usr/bin/python3 art/avatars/sheet.py ~/.cache/dow4-build/avatars sheet.jpg
```

Not game models: 200,000 to 240,000 triangles each, no skeleton, no texture files, no clips. The owner chose `c` and `t1`; the finished models made from them are
`last_toll` and `rotting_belfry` in [art/leaders](../leaders/README.md).

## The other four Chaos packs

Drafts of 2026-12-31 for World Eaters (`we`), Thousand Sons (`ts`), Emperor's Children (`ec`) and Black Legion (`bl`): avatars `a` `b` `c`, buildings `t1` `t2` `t3` each.

- `chaos_parts.py`: materials and shared shapes (fire, blades, gates, skull, robe, obelisk, mirror pieces, masks, serpent body, curtain, stairs).
- `world_eaters.py`, `thousand_sons.py`, `emperors_children.py`, `black_legion.py`: the shapes. `chaos_drafts.py` draws them, `chaos_sheet.py` makes one sheet per pack.

```
B="tools/blender_away.py -b --factory-startup --python-exit-code 1 -P $PWD/art/avatars/chaos_drafts.py --"
for p in we ts ec bl; do
  PX=800 SPP=96 $B $p close a b c t1 t2 t3; VIEW=behind PX=480 SPP=64 $B $p close a b c
  PX=800 SPP=64 $B $p line avatars; PX=800 SPP=64 $B $p line towers
done
/usr/bin/python3 art/avatars/chaos_sheet.py ~/.cache/dow4-build/avatars docs/img
```

The line pictures use the game's own camera (distance, lens and angle measured from a match, see the top of `chaos_drafts.py`). Look at every shape with `VIEW=game,behind` before showing
it: a ring or fan that leans towards the camera is a thin line from behind, where the player often sees his own units. Not game models: 12,000 to 150,000 triangles, no skeleton, no clips.
