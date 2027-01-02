# Infantry of our own: from a description to a squad in a match

Model, skeleton, clips and weapon are ours, so a figure made this way needs nothing of the model it replaces. First one: the Chaos Marine ([plan](../../docs/own-art-plan.md), step 1).
No art is in this folder. It lies in a work folder per figure, `<work>/<faction>/<model>/`, with `concept/`, `tripo/`, `build/`, `cards/` and the finished `<model>.glb`.

| Step | What | With |
|---|---|---|
| 0 | Two or three clearly different descriptions, a picture each, one sheet with the bare outlines at the size of the game's camera; the owner chooses | `design/` (`draw.py`, `today.py`, `sheet.py`; `lineup.py`: many figures at once, without Blender). Sister figures of an approved one: `draw.py --edit <its picture>`, from words alone they came out clean and toy-like |
| 1 | Written brief, one picture from it. Then the figure **without its weapon**, fists half open, nothing that hangs loose; the weapon as a picture of its own, from the side | any picture generator; no pictures of miniatures, other games or the present models |
| 2 | Two models (HD v3.5, PBR, delight), the figure also cut into parts (`segment_model`, detailed) | Tripo: `tripo/body.glb`, `gun.glb`, `seg.glb` |
| 3 | `figures/<model>.json`: which part hangs on which bone, where he bends, where the weapon is held, colours | look at the numbered parts |
| 4 | `build.py`: closed pieces per bone, thinned, one mesh on our skeleton, maps baked from the uncut model, army colours found (`coat.py`). `recoat.py`: only the colours again, seconds | Blender, 2 minutes |
| 5 | `anim.py`: clips. Trunk and legs from generated motions, feet held on the ground, the weapon led by `clips_rifle.py` and both hands following it | Blender, 1 minute |
| | The same in seconds without Blender: `glview.py` (a model from all sides, numbered parts, poses), `anim.py` and `--coat` under its python, `reel.py` (old beside new: film, clips, outlines at game size) | graphics card |
| 6 | `look.py` (poses), `stage.py` (old beside new, frame by frame), `cards.sh` (card and cut-out) | look before any match |
| 7 | `tools/own_art.py <pack> take <work>`: into the pack's waiting room. `test_pack.py`: a copy of the pack with the switch on | |
| 8 | `film.sh`: one match, old and new squad do the same things | the game |
| 9 | Dirt, the last step for every Tripo model of a faction: `../surface/all.py` ([../surface](../surface/README.md)), then pack and cards again. Any later `build`, `recoat` or `anim` run writes the clean pictures back, so run it once more after them | seconds to a minute a figure |

## What the next figure can take over

- **Skeleton** `MARINE` (`skeleton.py`): for every figure in this armour; measured joints can be overridden in the figure file. Bone names are those of our print-kit figures, so the game's paired moves work (checked with `tools/sync_check.py`).
- **Motions**: seven generated ones, no body in them. They fit any figure, also human-sized ones; `motion.py <file> <strip.png>` shows one.
- **Clips** (`clips_rifle.py`): for every figure with a two-handed gun. Pistol and blade, heavy weapons and two blades each need a table of their own, and mostly motions of their own for the blows.
- **Cloth and bare skin** (`"skin": "one"`, `skin.py`; first: Neophyte, Acolyte): the body stays one closed mesh, the parts only say which bone a place follows, borders are blended along the surface.
- **Free arms, a third arm** (`clips_claw.py`, `"clips"` in the figure file) and things in other hands (`"props"`). `legs` draws out the short legs generated figures have, `detail` takes triangles from the head, `hold` and `stride` fit the shared motions to another build.
- **Parts to bones** (`parts.py`, `"soft"`): proposes for every cut part the bone or bones it follows and paints a check picture; `"fixed"` in the figure file is your word and wins. Look at every picture: packs, belts and coat tails go wrong.
- **Clip tables**: `clips_hands.py` (something different in each hand), `clips_hammer.py` (long weapon held round its shaft, `"around": "shaft"`), `clips_preach.py` (microphone, one arm speaks), `clips_leap.py` (take-off, flight, landing for `jump`).
- **Colours by part** (`"style": "trench"`, `coat.py`; first: the Death Korps trooper): `cloth` and `steel` list cut parts, leather and brass on them are found by colour. `clips_trench.py`: aimed shots from the shoulder with a long rifle.
- **A long coat** needs a slit up the back before anything else, else it stretches between the legs in every run. Cut a thin wedge from hem to belt out of the sculpt and close its edges; then `cloth` lets each half follow its thigh.
- Riders: [../cavalry](../cavalry/README.md).
- **Hanging things** (`"chains"`: whip, cape), **hoses** between two bones (`"hose"`, pack to gun) and mirrored bodies (`"mirror"`), all in the figure file.
- `parade.py` + `parade_sheet.py`: several figures side by side in Blender through all their clips. `film_squads.sh`: any number of squads one after the other in one match, kinds gun, melee, leap, cast, bomb and duel (close combat only, for the paired moves).
- **Check the layout before a bake** (`place.py`, same arguments as `build.py`): body, attached parts, weapon and joints in a few seconds, without Blender.
- **More for the figure file:** `"hose"` may be a list, and with both ends on one bone it is a carrying handle; `"own": true` in a prop gives it a joint of its own (`heldl`, `heldr`), so a falling man lets go of it (`"release2"`, `"throw2"` in the clip);
  `"calf"` in the weights of a cloak that reaches the heels; `"twist"` turns a piece of a part that looks the wrong way; `"most"` in a tone rule is the highest saturation it takes.
- **Hunched with blade and pistol** (`clips_tusk.py`), **with a heavy gun low at the hip** (`clips_heavy.py`).
- **Height in the pack** counts everything in the rest pose: a gun that hangs below the feet makes the box taller than the man. Give `"muzzle": {"eff_*": ["gun", x, y, z]}` too, else the shots start at the hidden donor's gun.
- **Several men to a squad**: a figure file with `"like": "chaos_marine"` is that figure with other parts; `"drop"` takes parts of the body away, `"attach"` puts models of their own on a bone (helmet, rack of
  stakes, shoulder, loin cloth), `"swing"` lets rags hang and lag behind. In the pack: `"oneEach"` ([pack-authoring](../../docs/pack-authoring.md)). Each further man costs one or two small models and a bake, no clips.
- **Hunched brute** (`clips_brute.py`): prowling stand and a run for 5.5 m/s, the rest from `clips_rifle.py`. Worn black armour: `"style": "traitor"` in `"coat"`;
  `"raw": [dark, middle, light]` paints living flesh that came out pink as bruised and dirty. In a `"like"` file `"coat"` only adds to that of the first figure.
- `film_two.sh`: two squads of a new faction in one match, where there is no old model to stand beside.
- **Commanders and beasts** (first: the five of the Genestealer Cults). `clips_run.py`: a run written by hand, for units faster than a generated jog (4 m/s); both feet leave the ground, `way` sets the speed.
  `clips_beast.py`: whole clips written by hand for bodies no generated motion fits (on all fours, four arms and a tail); a fallen body tips over until its weight lies lowest (`"lie"` in `anim.py`).
  `clips_primus.py` pistol and blade, `clips_magus.py` staff and open hand, `clips_abominant.py` two-handed hammer.
  `clips_stealer.py`: the Patriarch's body, smaller and quicker (Purestrain); a sculpt whose joints are known needs no cutting by Tripo, one part per bone is made from the joint lines.
- **Coat or robe** (`"cloth"` in the figure file): no bones of its own, the cloth below the belt follows the thighs.
- `film_heroes.sh`: figures that fight alone, one after the other. `turns.py`: joints that flip within a frame; run it before every film.
- `build.py`, `rig.py`, `anim.py`, `coat.py`, the cards, the switch and the film script as they are.

Per figure stays: brief and pictures, two models, the list of parts, a look at every clip.
- **Krieg on foot** (`figures/krieg_foot.py` writes all figure files but the trooper's): one table for joints, weapons and who wears what; a weapon is measured once (`GUNS`: grip, fore-end, muzzle in its own length) and given to any figure.
- `clips_officer.py`: pistol in the right fist, sword in the left, with an order to attack (`cast`). `clips_flamer.py`: one long burst from the hip that sweeps. `flat_blade` in `anim.py` lays a blade that a dead hand still holds on the ground.
- **Two men and a gun on wheels are one model:** `team.py` puts the same man twice and the carriage on one skeleton with one picture; the two men's movements are in `clips_crew.py`, each in his own frame, hands on the grips (`"reach"`).
  Where the men stand, what turns, how far the gun rolls: `figures/krieg_gun_*.json`.
- `"leather"` in a `"trench"` coat: black leather that takes none of the army's colours. `"steel_rough"`, `"steel_metal"`: how dull plates are; bright snow makes smooth steel white.
- `../cavalry/leader.py`: crest and pennon onto the finished rider, coloured from quiet places of his own picture.

## Learned

- The weapon has to be a model of its own. Fused to the hands it cannot be led, and the hands cannot let go of it in a fall.
- Cutting into parts is worth its price: armour plates stay stiff. The numbers of the parts differ from model to model, so the list is made by eye (72 parts, 21 bones and the weapon).
- Generated soldiers stoop and stand with their legs wide apart. Taken over as they are, the new figure stood 0.2 m lower than the old one (`upright`, `stance`, `tall` in the clip table).
- A nearly straight leg has no clear knee direction: knees flipped within one frame until the direction was averaged. In kneeling falls the hip sank onto the ankle; a greave folds only so far, the foot then slides back.
- Generated falls know nothing of a backpack and broad armour: the fallen figure hovered. `settle` lays chest, hips, legs and arms on the ground, `ease` keeps limbs from flipping. Look at the shadow of every last frame.
- "Near-black" from the generator is navy, and as metal it mirrors the sky. Plates are made paint, their colour taken out; gold is made brighter, as the trim is what one sees from the player's camera.
- Some generated motions have a jump of their own (the head, 44 degrees in a frame). Measure the largest turn per frame before looking.
- `Image.pack()` in Blender keeps the old picture after the pixels were changed; give it the saved file's bytes.
- Film on snow by day (`film.sh`, map `Iceland_FrozenTombs_mp_4p_01`). Most of the game's maps are set at dusk or night, and black armour cannot be judged there. With `LONG=` the squads live long enough
  to be filmed. The machine has to be quiet: beside other heavy jobs the pictures drop from 20 to 8 a second.
- Both squads in one picture, doing the same at the same moment, say more than two films one after the other.
- One picture with three views (front, back, from above) keeps a design the same in all of them and costs a third. Ask for the 3D render and the stance first and the figure after them: an edit of a finished picture
  changes surface and small parts, but never the stance. Name what must not be there (emblems on the gun, second heads): a winged badge came back in every edit.
- An arm that goes up over the head has no one shortest turn from hanging: it rolled by half a circle in one frame. `"over": True` in the clip takes the way by straight ahead. The same fault in a weapon table:
  directions between two keys go straight, so they must not point opposite ways in neighbouring keys.
- The unit's real speed decides the run clip, so look it up first (`speed` in `units.json` times the donor's `MotionSpeed`). Generated runs are made for 3 to 4 m/s, commanders go 6 to 8.
- Poses are changed in place: never put the same one twice into a clip (the run of every figure jumped once per stride).
- An elbow or a knee jumps to the other side when the limb swings past the direction it is meant to point to. Arms: `"elbow"` in the clip gives another direction. Legs: `"slow": 8` lets the knee follow by so many degrees a frame.
- `anim.py` prints the fastest turns of every clip; over 45 degrees look at it.
- What stands up from the back has to lean backwards by as much as the man stoops. Upright in the rest pose, the stakes of a man bent by 35 degrees pointed straight at the player's camera, and the outline was a
  lump. Check the outline in the standing clip from the camera's height (`reel.py`), not in the rest pose.
- The layout of the picture (UV): `layout.py` tries Blender's own and xatlas in every build (here, `../cavalry`, `../vehicles`) and keeps the one that gives the model more dots; the line `PART   layout` in the log says which. Measured 2027-01-02, dots per length: Patriarch x1.55, Commissar x1.39,
  Death Rider x1.36, Jackal x1.30, Trooper x1.19, Goliath Truck about even. Ragged grey patches where the bake hit beside the edge of a scrap mostly go too. Mesh, skeleton and clips stay the same to the last digit. Finished models get it when they are baked again for another reason.
- Tripo's "smart low poly" with "smart UV" instead of our own thinning, tried on the Krieg trooper (55 credits by the price list, 16,214 triangles, baked): clean shape, 106 pieces that fill 78 % of the sheet, x1.21 against xatlas on the same mesh. On our skeleton it bends no better:
  elbows a little smoother, knees and shoulders stretch more, and the coat tears open at the hip in the bayonet thrust. So not the default; worth another look for stiff things (weapons, guns on wheels, props) that nothing bends.
- A wide robe stands up like a tent when its wearer falls forward. Let him fall on his back.
- A coat needs its slit down to the real hem: a cut that starts above it leaves a step. Long coats and cloaks also leave out the forward fall (`die_2`).
- A flag on a lance must hang along the shaft. Blowing to the back it stands up like a fin as soon as the lance is lowered.
- Squads with a bought weapon spawn in a film only under their full id (`..._torsioncannon-max`); the plain id draws nothing and every order then waits 800 ticks.
