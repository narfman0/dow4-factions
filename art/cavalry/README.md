# Riders: a generated man on a horse as a unit

First: the Death Rider of the Death Korps (`krieg_rider.json`). Sculpts, skeleton source and work files are private (`dow4-own-art/krieg/rider`), here are only the steps and our numbers.

1. One model from words, man, horse and lance together (Tripo, HD), and the same cut into parts (`segment_model`, detailed).
2. `<work>/src/joints.py`: the joints, read off the sculpt. Bone names are those of the old Rough Riders, whose idle and gallop we turn onto them (`<work>/build/clips.npz`).
3. `build.py <figure.json> <work>` in Blender: horse, rider and lance become three closed bodies in one mesh, with one set of pictures. `inner` puts in what was never modelled: the horse's back under the saddle, his seat and thighs under the coat.
4. `falls.py`: strikes and falls by hand. `look.py <work> <out.jpg> DIE_1:20 ...` shows them without Blender and prints, for every clip, the lowest place and the largest turn within a frame.
5. `clips.py <figure.json> <work> --glb` puts them onto the skeleton. From there as in `art/infantry`: `tools/glb2tyrm.py`, `avatar_art.paint`, `mapping.json`.
6. Dirt, the last step: `../surface/all.py krieg ...` ([../surface](../surface/README.md)); again after every new bake or clip export.

## Learned

- **Man and horse in one skin cannot fall.** The draft's two falls tore the coat as soon as he left the saddle. As bodies of their own each falls by itself.
- **The generated rider grips his lance in the middle.** For a thrust most of it has to be in front of the fist: `lance_up` draws the shaft out.
- The elbow and the roll of the forearm are carried on from the frame before (`last` in `arm`); worked out anew each frame the arm turned over within one frame as the fist passed the shoulder (120 degrees, now 46).
- The lance hangs on the right hand. Whatever turns that arm down to the ground afterwards must leave the lance out, else it stands up at an angle beside the dead man.
- What hangs in the air at the end of a fall (neck, tail, legs) sinks about its own root joint until it touches; the shadow shows it.
- A hide that looks grey-brown in the viewer is cream in the game's light. `hide` lists the parts that are bare skin, `hide_look` says how dark; forgotten parts show as pale patches, so look from both sides.
