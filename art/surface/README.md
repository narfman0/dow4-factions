# Dirt: the last step for models of our own

**Every Tripo model of a faction gets this step last (the owner, 2027-01-02)**, so that one army does not stand there half clean and half dirty. New pictures, and nothing else. Mesh, skeleton, clips, size and barrels stay as they are, byte by byte; both scripts check that and stop otherwise. First used for the trucks, Sentinels,
Aberrant and Hypermorph of the Genestealer Cults ([plan](../../docs/genestealer-cults-plan.md), section 17).

| Faction | Its dirt | Where the settings are |
|---|---|---|
| Genestealer Cults | brown mine mud, rust, soot, worn hazard paint; lilac skin turned sallow. Vehicles, Jackals, Aberrant, Hypermorph. The other figures were approved as they are | `"wear"` in the model's own file |
| Death Korps of Krieg | pale dried trench mud on boots and coat hems, damp and stained cloth, dulled steel, little rust; officers cleaner than the men | `krieg.json`, one line per model over a common `"_all"` |
| Chaos | none here: the wear is part of the colours (`"style": "traitor"`, `"iron"` in `coat.py`, `tools/remake/mini` for the remade tanks) | |

Whole faction from a table: `all.py krieg <own-art>/krieg <out dir> [names] [fast]`. It works on the finished pictures (`build/textures`), so it needs no bake and does not care which version of `coat.py` made them, and it refuses a model whose pictures are not the ones on disk: dirt never goes on twice.

| Step | What | With |
|---|---|---|
| 1 | A `"wear"` block in the model's own file (`../vehicles/<faction>/<name>.json`, `../infantry/figures/<name>.json`): heights in metres, strengths 0 to 1, places of soot, marks and scars | a side view with a metre grid |
| 2 | `wear.py <file> <raw.npz of the bake, or the folder with the finished pictures> <name>.glb <work dir>/<name>`: about a minute, no Blender; `fast` = half the picture size, 10 seconds, which is as sharp as the game shows it | `/usr/bin/python3` (numpy, Pillow) |
| 3 | `to_pack.py <work dir> <pack repo> <name> ...`: `.tyrm` and `.paint` | |
| 4 | `tools/pack_cards.sh <pack repo> <name> ...`: the cards show the surface too | |

`../vehicles/paint.py`, `../vehicles/clips.py` and `../infantry/{recoat,anim}.py` write the clean pictures again: after any of them run `wear.py` once more.

## What the layers do

Mud climbs from the ground with a ragged edge and single splashes above it; on wheels and drums it follows the distance from the axle, because they turn. Dust lies on what faces up. Rust and grime come out of the gaps (baked shade and hollows
of the normal map) and run down the walls. Paint is gone along the sharp outer edges of the mesh and in flakes. Soot sits where the file says: exhausts, barrel ends. Marks of the Cult are stencils and claw marks that wear off with the paint under them.
Bare skin (`"skin"`) gets another complexion by its lightness, with bruises, sallow patches, blemishes and scars, some of them stitched.

## Learned

- **Whatever lies over the paint is taken out of the army's share**, so mud and rust stay mud and rust in all colour schemes, and the scheme still reads.
- **Keep the paint strong and lay the dirt on top.** With the paint itself dulled as well, the trucks turned one brown and no longer matched the buildings. Now the orange is a little stronger than before, and two thirds of the surface are covered.
- The game draws these pictures at half size (1024): one dot is 24 mm on a truck, 7 mm on an Aberrant. Chips below 5 cm on a truck do not exist for the player.
- Lilac skin: pulling it all the way to sallow made an ordinary ogre of him. About 40 % of the old colour has to stay, bruises carry the violet.
- Mud on feet needs a low, ragged edge, else it looks like socks.
- **Cloth is not paint:** `"cloth"` names the army colours that are cloth, else coats are chipped and rust like sheet iron. It gets damp from the hem up, stains and dried mud.
- Round splashes read as polka dots on a plain coat; with `"cloth"` they are smaller and ragged.
- Weapons hang near the ground in the rest pose only: list their bones and the hands in `"held"`, else the barrel is caked in mud when he aims.
- Dark coats need mud that is paler than they are (`"earth"`): in the colour of wet earth it only made the trooper darker.
- One run takes 1 to 3 GB. Two at most, never beside voice generation (2027-01-02: the machine ran out of memory and two other jobs died). `all.py` runs them one by one and waits for free memory.
