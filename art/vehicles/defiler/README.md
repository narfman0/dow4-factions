# The Defiler, our own design

Task: own art, step 3 ([plan](../../../docs/own-art-plan.md)). Pictures and models are not in git: work folder `~/workspace/dow4-own-art/chaos/defiler/` (`design/`, `tripo/`, `src/`).

1. `design/*.txt`: three descriptions of our own. `art/infantry/design/draw.py <x.txt> ...` makes one picture each (main view large, back and view from above small).
2. `design/cut.py` (a Python with scipy, run in the work folder's `design/`): frees the three views, and puts the main view on white for the generator.
3. Tripo image to model, HD v3.5, detailed textures, PBR, delight: one draft per design, under two minutes each. Keys `ownart3-defiler-{a-star,b-furnace,c-impaler}-1`.
4. `design/prep.py` (Blender): front to -Y, floor, size, views on a metre grid. `design/mix.py`: the hull of B with turret and star of A, cut by place, draft only.
5. `design/views.py` (Blender): front, back, 45 degrees from above. `design/sheet.py`: the sheet for the owner.

Designs A to D were turned down (2027-01-01): four walking legs instead of six, and a living soul bound into the machine as the first thing one sees. The second round
(`design2/` of the work folder) was drawn in the chat; the third goes on from its picture `f2_prisoner` (words: `design/f_pressing_out.txt`, then the edit `design/f2_prisoner.txt`):

6. `design/i_prisoner_turret.txt`, then `design/j_souls_break_out.txt`: two edits, each of the picture before (`draw.py --edit <picture.png> <x.txt>`), in the work folder's `design3/`.
7. `design/cut.py j_souls_break_out`, then one Tripo draft with the settings of step 3, key `ownart3-defiler-j-souls-1` -> `tripo/j.glb` (faces +X).
8. `design/views.py` (`j.glb x t/dj 90 w8.6`), `design/repaint.py` (same arguments, `t/dk`: iron dark, souls glowing, by rule), `design/sheet2.py`: the sheet.

Skeleton and clips come after his choice. The December trial of a six-legged walker (`~/.cache/dow4-build/concepts/tripo/rig/`: cut into parts, two-bone legs on planted feet, eight clips, seen walking and firing in a match) has the scripts to start from.
