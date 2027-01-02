# The Defiler, our own design

Task: own art, step 3 ([plan](../../../docs/own-art-plan.md)). Pictures and models are not in git: work folder `~/workspace/dow4-own-art/chaos/defiler/` (`design/`, `tripo/`, `src/`).

1. `design/*.txt`: three descriptions of our own. `art/infantry/design/draw.py <x.txt> ...` makes one picture each (main view large, back and view from above small).
2. `design/cut.py` (a Python with scipy, run in the work folder's `design/`): frees the three views, and puts the main view on white for the generator.
3. Tripo image to model, HD v3.5, detailed textures, PBR, delight: one draft per design, under two minutes each. Keys `ownart3-defiler-{a-star,b-furnace,c-impaler}-1`.
4. `design/prep.py` (Blender): front to -Y, floor, size, views on a metre grid. `design/mix.py`: the hull of B with turret and star of A, cut by place, draft only.
5. `design/views.py` (Blender): front, back, 45 degrees from above. `design/sheet.py`: the sheet for the owner.

Skeleton and clips come after his choice. The December trial of a six-legged walker (`~/.cache/dow4-build/concepts/tripo/rig/`: cut into parts, two-bone legs on planted feet, eight clips, seen walking and firing in a match) has the scripts to start from.
