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
