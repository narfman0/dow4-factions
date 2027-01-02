# Vehicles of our own: from a description to a match

Trucks, cars, bikes and walkers put together from several generated sculpts, on skeletons of our own, with every movement written in code. First ones: the six of the
Genestealer Cults ([plan](../../docs/genestealer-cults-plan.md), stage 4). No art is in this folder; it lies in a work folder, `<work>/{concept,tripo,build,textures}` and the finished `<work>/<name>.glb`.

| Step | What | With |
|---|---|---|
| 1 | A written brief and one picture for every **part that is used more than once or has to move as a whole**: hull without wheels and gun, one wheel, one gun, one drum. A bike or a walker in one picture | any picture generator; no pictures of miniatures or other games |
| 2 | One model each (HD v3.5, PBR, delight). Guns, walkers, bikes and tools also cut into parts (`segment_model`) | Tripo: `tripo/<sculpt>.glb`, `tripo/<sculpt>_seg.glb` |
| 3 | `prep.py`: welded, thinned to 220,000 triangles, turned to the front, largest side = 1; six views with a grid, to read places off. `parts.py`, `parts_label.py`: the cut model in the same place with numbered parts | Blender, half a minute each |
| 4 | `<faction>/<name>.json`: size of each sculpt in metres, where it stands, which part hangs on which bone, where the joints are, colours, movement | the pictures of step 3 |
| 5 | `assemble.py`: closed pieces per bone, thinned, one sheet of pictures baked from the sculpts, every sculpt placed as often as it is needed. `fast` = small pictures, to try places | Blender, 1 to 2 minutes |
| 6 | `paint.py`: colours and army colours (`../infantry/coat.py`; `"style": "siege"` = a gun, painted by named pieces), seconds. Dirt comes last, on the finished GLB: [../surface](../surface/README.md) | |
| 7 | `clips.py`: idle, move, fire, melee, die. Four kinds: `wheels`, `bike`, `walker`, `cannon` (a gun that stays where it is) | Blender, half a minute |
| 8 | `look.py`: pictures, resting or `<clip>:<frame>` | look before any match |
| 9 | `to_pack.py <work> <pack>`: `.tyrm`, `.paint`, the line in `pack/mapping.json`. Then `tools/muzzles.py --write` (a line per model in `tools/muzzles.json` first) and `tools/pack_cards.sh` | |

## Learned

- **One wheel is enough.** It is baked once and placed four or six times, so a truck's picture sheet has room for the hull. The same for a gun on two vehicles.
- **The file is in metres**, so `height` in the mapping is simply the box of the model, and `speed` in the vehicle's file is at once the `moveSpeed`: the wheels turn exactly as far as the ground passes.
- **Bones point along +y with no roll**: their axes are the world's, a pose reads as "turn about left, ahead, up". The glTF exporter and the game keep it.
- **Walker:** hip, knee, hock and ankle are solved each frame so that the foot on the ground goes back at exactly the unit's speed; `tools/leg_speed.py` measured 5.50 m/s for 5.5 wanted.
- **Deaths:** a model that tips over is put on the floor frame by frame (lowest corner of any piece), otherwise half of it sinks in.
- A generated gun is too long in the barrel for the game's camera and the card: `remap` shortens one axis between two places and leaves the rest alone.
- A generated drum has teeth like gravel: `teeth` pulls out whatever stands out of the cylinder.
- Generated vehicles come with wheels that are not round and not free. Ask for the hull **without** wheels ("empty wheel arches, bare axle stubs").
- **A gun needs no firing clip** (`krieg/krieg_carriage.json`): turret, gun and barrel are joints, `aim` in the mapping turns and lifts them, and the plugin lets the first joint of `pitch` (the barrel)
  jump back at every shot. Howitzer, cross of girders and shells were three sculpts; only the howitzer was cut into parts.
