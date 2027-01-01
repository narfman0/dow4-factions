# Own art: replacing the borrowed unit models, one faction at a time

Written 2027-01-01. Nothing here is in a pack yet. Marks: **[owner]** the owner's decision, **[Blender]** seen in Blender only, **[open]** not known yet.
Tasks: label `own art` on the board; overview task 109, step 1 is task 96, step 2 is task 102.

## Goal

Most units are converted from Ultimate Apocalypse, the mods it carries and Dawn of War: Soulstorm, some from 3D-print sculpts ([pack credits](pack-credits.md)).
They are to be replaced by models of our own. Counted on 2027-01-01 from the packs' tables: 435 entries without a model of ours, about 270 distinct models behind them.

## Two ways, and what each is for

| | New from our own description (Tripo) | Remake in Blender (`tools/remake`) with the miniature look |
|---|---|---|
| For | figures, creatures, giants, buildings of our own design | tanks and walkers that have to stay recognisable |
| Result so far | the avatars of the five Chaos packs and their buildings, seen in matches | Predator, Vindicator, Rhino, Land Raider, Dreadnought, Leman Russ, Vanquisher **[Blender]** |
| Failed at | five tries at a Predator, none usable | the Grey Knight: small gain, so no infantry this way |
| Old credit | can go, once skeleton and animations are ours too | stays: shape, skeleton and animations follow the old model |

- Written descriptions gave detailed models, rough drafts as input gave rough models back.
- The miniature look: near-black coat, thin cold edge highlights, dark panel lines, aged gold borders, a little sculpted ornament, light grime. **[owner]** 2027-01-01, for the Chaos vehicles.
- At the size of a tank in a match, a remake with grime alone is hard to tell from the old Chaos tank; the miniature look is a clear gain on Predator and Vindicator, smaller on the Rhino, little on the Leman Russ **[Blender]**.
- **[open]** whether the dark paint turns too black in the game's light; whether a squad made the first way looks and moves well.

## Rules

- Own designs from our own descriptions. No pictures of official miniatures, other games or the current models go into the generator.
- Blender first, a match last. Every batch stops with a film and an old-beside-new sheet for the owner's yes.
- A credit is dropped only when nothing of that maker is left in the zip, checked file by file. Voices and remade buildings keep theirs.
- No release waits for this.

## Rollout: a switch per faction, no branch

**[owner]** 2027-01-01: one faction at a time. New models wait beside the old ones, switched off, until the whole faction is done; then all of them change over in one release, and one step back brings the old ones back.
A branch would not do it: art is in no repository, and the pack tables change too often for a long-lived one.

- Exists: `tools/pack_models.py` takes a remade model only when its name stands in the pack's `out/remake/accepted.txt`.
- **Missing, part of step 1:** the lines a new figure needs in `pack/mapping.json` (clips, height) have to wait and change over with it, and the list has to be in git. Until then no such line goes onto a pack's `main`.
- Tests and films use a copy of the pack with the switch on.
- Models shared by the Chaos packs change over pack by pack.

## Where the art is kept

**[owner]** 2027-01-01. Unapproved work stays on the work machine only. On his yes that version goes to the private store, a folder per unit and date, nothing overwritten: game model, Blender file, textures, Tripo original,
sheet and film. In git: descriptions, scripts, the on/off list, the mapping lines. Paths are in the overview task.

## Steps

| Step | What | State on 2027-01-01 |
|---|---|---|
| 1 | One unit: the Chaos Marine squad, from description to a match; the switch | begun |
| 2 | The five remade Chaos vehicles in the miniature look, the Predator through a match first | begun |
| 3 | Defiler | after the yes to 2 |
| 4 to 6 | Chaos Space Marines: infantry (7 figures), elites and bikes (5), leaders (6) | after the yes to 1 |
| 7 | Chaos Space Marines switched over | after 1 to 6 |
| 8 to 11 | World Eaters (4 more models), Death Guard (9), Thousand Sons (8), Emperor's Children (7), each built and switched over by itself | after 7 |
| 12 | The other factions, one at a time | order **[open]** |

15 of the Chaos Space Marines' 19 figures are also used by the four legions.

**[open]** for the owner, each before its step: do the credited models of named characters (Abaddon, Angron, Mortarion, Magnus, Fulgrim) stay? Are Custodes, Votann and Tyranids wanted at all?
