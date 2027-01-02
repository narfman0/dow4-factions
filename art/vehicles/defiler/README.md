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

The owner's yes to picture 6 came on 2027-01-02, with changes: more old gold and torn plates, a turret less like a tank's, heavier feet, no eyes on the gun's beast.

## The model

Work folder as above: `tripo/`, `build/`, `textures/defiler/`, `defiler.glb`, `cards/`. Everything here runs in Blender through `tools/blender_away.py`.

1. Two edits more, `design/k_final.txt` and `design/l_iron_feet.txt` (his changes; folder `design4/`), then the rear wall alone, `design/m_rear_wall.txt`: the generator never sees the back of the one picture and made it a smooth beetle's belly.
2. Tripo, settings as in step 3: `tripo/l.glb` (key `ownart3-defiler-l-ironfeet-1`), cut into 179 parts `tripo/l_seg.glb` (`ownart3-defiler-l-seg-1`, "detailed"), `tripo/m_rear.glb` (`ownart3-defiler-m-rear-1`).
3. `../prep.py` for `l` and `m_rear`, `../parts.py` for the cut one, `../parts_label.py`; `../parts_zoom.py` for closer pictures of legs and claws with the numbers on.
4. `../assemble.py defiler.json <work> [fast]`: which part hangs on which bone, hull pressed flat below, behind and at the sides, turret raised on a collar so that it turns clear of hull and knees, rear wall set on. 37,800 triangles, one 2K picture.
5. `../paint.py defiler.json <work>`: style "iron" of `../../infantry/coat.py`: everything neither fire nor gold becomes black iron with worn edges and rust, pale bronze becomes old gold, red to yellow becomes embers that glow.
6. `clips.py defiler.json <work>`: 30 bones, nine clips: two ways of standing, walk, both claws, rearing up, one shot, two deaths. The souls in jaw and hull have bones of their own and never rest. `clear.py`: does the turret turn free?
7. `film.py` and `film_cut.sh`: a film in Blender; `beside.py` and `beside_sheet.py`: the sheet beside today's model.
8. `../../infantry/cards.sh`, `tools/own_art.py take`, `../../infantry/test_pack.py` with `ONLY=defiler`: into a copy of the pack (`test_pack.sh` does both); `film.sh`: one match, old and new side by side; `match_cut.sh`: the scenes worth showing, with titles.

## Learned

- **Ask for the back as a part of its own.** One picture of the whole gives a good front and an empty back.
- **Change the picture, not the sculpt.** Heavier feet and another turret cost 0.28 dollars and 30 credits as an edit of the picture, and everything else stayed as approved.
- The generator cuts a figure that climbs out of a mouth into a part of its own, so it can move.
- A turret longer than it is wide meets the knees and whatever stands on the deck when it turns: raise it and draw a collar under it.
- On the processor of `srv` a picture of 1280 x 720 takes half a minute, baking and small pictures seconds: bake and look there, film on the graphics card here.
- Black iron must not be metal in the picture for the game: metal mirrors the bright sky and turns grey on snow.
- `"army"` in the paint settings says which pieces take the army's colour. All of them in red made a toy; hull, turret and thighs are enough.
