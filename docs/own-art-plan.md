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
- The dark paint does not turn too black in the game's light: seen on the darkest map, see "Step 2".
- A squad made the first way holds up in a match, seen on three maps, "Step 1" below. The technique is proven, the design was turned down.

## Rules

- Own designs from our own descriptions. No pictures of official miniatures, other games or the current models go into the generator.
- Blender first, a match last. Every batch stops with a film and an old-beside-new sheet for the owner's yes.
- A credit is dropped only when nothing of that maker is left in the zip, checked file by file. Voices and remade buildings keep theirs.
- No release waits for this.

## Rollout: a switch per faction, no branch

**[owner]** 2027-01-01: one faction at a time. New models wait beside the old ones, switched off, until the whole faction is done; then all of them change over in one release, and one step back brings the old ones back.
A branch would not do it: art is in no repository, and the pack tables change too often for a long-lived one.

- Exists: `tools/pack_models.py` takes a remade model only when its name stands in the pack's `out/remake/accepted.txt`.
- For new figures: `tools/own_art.py <pack repo> status | take | on | off`. The list and the waiting mapping lines are in the pack's `art/own-art.json`, in git; the finished files wait in `out/own/`. Neither is read by the plugin or packed into a zip.
  "on" exchanges the lines in `pack/mapping.json`, the models, army colours and cards; "off" puts the old ones back. Checked on Chaos Space Marines: off, on, off again leaves every one of the pack's files byte for byte as it was.
- No line for a new figure goes into `pack/mapping.json` on a pack's `main` before the faction changes over.
- Tests and films use a copy of the pack with the switch on (`art/infantry/test_pack.py`).
- Models shared by the Chaos packs change over pack by pack.

## Where the art is kept

**[owner]** 2027-01-01. Unapproved work stays on the work machine only. On his yes that version goes to the private store, a folder per unit and date, nothing overwritten: game model, Blender file, textures, Tripo original,
sheet and film. In git: descriptions, scripts, the on/off list, the mapping lines. Paths are in the overview task.

## Step 1: the Chaos Marine squad

How it is made, what the next figures can take over and what was learned: [art/infantry](../art/infantry/README.md).

- New: model, gun, skeleton (22 bones) and 11 clips (three idle, run, two shooting, two melee, three deaths). Nothing of the old model is in it, so this figure no longer needs its credit. The voices keep theirs.
- **In the game** (three short matches on 2027-01-01, old and new squad together, plugin `2fdd283d`, no plugin fault and no stopped simulation in any): the squad stands, runs, shoots, fights Orks hand to hand
  with the game's paired moves (31 blows logged for the new figures) and falls. Nothing tears or hovers in the pictures looked at; whether feet slide was measured in Blender only.
- Beside the old one it is calmer: upright, rifle held close, small horns, so its outline says "Chaos" less loudly from the player's camera and the gold trim has to carry it. On snow by day the black armour reads well;
  on the night maps only the trim does, and the old squad is as dark there.
- Small things left: men who die in the same moment fall alike in pairs; the old leader beside them shows that he is of another make.
- 15,900 triangles against the old one's 2,600, one 2K texture; the game's own infantry has 15,000 to 17,000. Not measured in a full match.
- The squad's leader is a model of his own (`aspiring_champion`) and is still the old one; he belongs to step 4 to 6.
- As tall as the old figure at the helmet when standing (2.15 to 2.18 m against 2.17 to 2.22 m), but much broader.
- Checked without the game: no skin torn in the game's paired moves, feet and ground speed agree (3.7 m/s measured, 3.8 set). Running at the squad's 5.5 m/s the clip plays 1.45 times as fast as it was made.
- Took: one morning of machine work and about 240 Tripo credits by the public price table (two models 60, parts 40, seven motions 140), plus the charge for textures, which the table does not give. The account's own figure was not readable from here.
- To be done differently for the next 18: judge the outline (horns, pole, shoulders) at 40 pixels before a model is ordered; make a squad's leader together with his men; several figures in one match;
  the snow map from the first take on (two of the three takes were on maps too dark to judge by); a fourth fall.
- The next figure with a two-handed gun needs no new motions: about 100 credits plus textures.

**[owner]** 2027-01-01, evening: no to this design. "Need more distinct chaos stuff and detail, more grimdark." A clean, upright, symmetrical marine in black and gold is not Chaos; a pair of horns more would not cure it.

Second design, started the same evening: pictures first, nothing modelled until he has chosen.

- Three descriptions of our own ([words](../art/infantry/design/chaos_marine)): A the trophy bearer (stakes with impaled helmets, flayed hide), B the gnawed one (flesh bursting out of the armour), C the iron apostle (iron star,
  banner rags, tall horns). One picture each with front, back and the view from above, then one sheet beside both present figures, with the bare outlines at the size of the game's camera (a man is 57 to 85 pixels high at 1920 x 1080).
- Seen on the sheet: what stands above the backpack makes the outline (stakes, star, rags); a swollen arm or shoulder is only a lump from there; horns vanish against the backpack unless they rise above it;
  rust on black sinks into dark ground, so edges and gold have to be lighter than in the picture.
- Proposed: A for the men, C's star on one man in the squad, B's maw on one. A pack gives each of the game's models one model of ours today, so different men in one squad need a small change of the plugin **[open]**, not tried.
- Cost so far: no Tripo credits; nine pictures, 1.26 dollars.

**[owner]** 2027-01-01, late evening: yes to the mix. A for the men with horns as tall as C's, one man with C's star and banner rags, one with B's maw.

Built in the night to 2027-01-02, switched off in the pack. **[owner]** 2027-01-02, morning: approved, and the other Chaos infantry is made this way; the maw darker first, no candy pink. Done the same morning:

- Three men, each on the same new body: 16,600, 18,200 and 18,000 triangles (the game's infantry has 15,000 to 17,000), one 2K texture each. Hunched stand and a run of their own, the other clips from the first figure.
- **Different men in one squad work**, proven in two matches: `"oneEach"` in `mapping.json`, `plugin/Squadmates.cs`. One man of every squad wears each of the models named, the others the squad's. Only drawn.
  Not seen: who takes the look when a squad is filled up again after losses; an online match.
- **In the game** (one match, `ownart2-film`, plugin `d2f4fe96`, 22 to 24 pictures a second, no plugin fault): standing, running, shooting, hand to hand with the game's paired moves, falling, old and new squad side by side.
  Star, rags and stakes are seen from the player's camera. After the film only the thin cloth's surface and the card were mended; models' shape and clips are those of the film.
- The run was made for 5.5 m/s, the squad's real speed, so it no longer plays too fast.
- The maw is now bruised, dirty raw flesh: `"raw"` in the coat (`coat.py`), three colours laid by the painted light and shade, old blood in the folds. Nothing else of the three men changed, compared point by point.
  Seen in a match on the merged code (`ownart3-maw`, plugin `310955f0`; that run was ended by the machine's memory guard after the melee, not by a fault of the game or the plugin). His fall too, in a full run on the pushed plugin
  (`ownart3-fall-b`, plugin `c2034ae8`, no plugin fault): he lies flat and whole; the old leader stands in front of him for the first second of that film.
- Left: the leader with the sword is still the old figure; cost in a full match not measured.
- The figure scripts of the Cult, the Death Korps and this squad are one set again. Checked by building a figure of each side anew: the Death Korps trooper's bake is the same to the last number, the man with the star the same model.
- The switch now also adds models the pack does not have: on changes nine files, off gives all back byte for byte.
- Took about 320 Tripo credits by the public price table (eight models 240, parts 40, two motions 40) plus textures, which it does not price; four pictures, 0.56 dollars. With the first design 560 of 800.
  Another man for this squad: one or two small models, 30 to 60 credits, and no new clips.

## Step 2: the Chaos vehicles in the miniature look

Predator, Vindicator, Rhino, Land Raider, Dreadnought, and the Dreadnought with the plasma cannon it can buy (not on the list, but the upgrade would have brought the old model back).
How it is made: [tools/remake/GUIDE.md](../tools/remake/GUIDE.md), last section. Seen in four short matches on 2027-01-01 (runs `oa2-dark`, `oa2-day2`, `oa2-close`,
`oa2-close-guns`; script `tools/remake/recipes/chaos/match.sh`), in the sizes the owner chose that day. No plugin fault, no error line naming the pack. **[owner]** 2027-01-01, after film and sheet: all six approved as they are.

- 28,000 to 34,000 triangles each, one 2K texture. Shape, skeleton, clips and credit stay the old model's.
- Recipes in `tools/remake/recipes/chaos/`, the paint in `tools/remake/mini/`. Leman Russ and Vanquisher recipes wait in `recipes/guard/`. Models, sheet and Blender files: the private folder on the work machine.
- **Too dark?** No. On the darkest map (HighStratum) today's Predator and three strengths of the lift stood in a row under the same light. Middle tone of the tank in the picture, of 255:
  today 53, as painted 34, gamma .8 42, gamma .65 53, the ground beside it about 15. None turns black. Kept: .8, which shows the panel lines and still looks like black armour; .65 is as light as today's and looks grey.
- **Blue glow, found in the match:** the rear track guards shone violet. Cause: the hidden donor is a grav tank with two to four strong blue lamps under its tail (2100FF, 10 m). Today's tanks get that light too, their dull
  paint hides it. Cure: `"lamps": false` in the model's lines puts the donor's lamps out; seen gone in the next match.
- **Guns:** turned and tilted over the whole arc, old beside new. The old models cut into themselves too. Cured: the Rhino's magazine in the roof star. New limits for guns that would still swing into the hull:
  `"left"`, `"right"` and `"down"` in `aim` (Land Raider's side guns 15 degrees inwards, long barrels 7 to 15 down). They need the plugin after 0.9.0. In the matches all shots of all six models started at most 7 cm from the end of their own barrel (`MuzzleCheck`); the new limits themselves were not provoked there. Left over: the Vindicator's barrel moves up to 12 cm in its
  collar, as the old one's does up to 10; the Land Raider's hull gun touches its pit beyond about 40 degrees, as the old one's does.
- **Army colours:** armour first colour, raised panels second, borders and signs third (`pack/paint.json`). Looked at in Alpha Legion, Emperor's Children, Iron Warriors and World Eaters; in a match Alpha Legion, Iron Warriors and World Eaters.
- **Cards and cut-outs** are made from the new models. `render_portraits.py` used to draw the old model even when the remake was switched on.
- **Sizes:** the remake keeps the old hull's scale, so a height in `pack/mapping.json` means the same for both. The size pass owns those numbers.
- The wrecks fall and lie as the old ones do; Predator and Dreadnought also seen falling in a match.
- Not measured: frame time with many of them, the new models in a whole match played by the computer.
- **The plugin change is on `main` since 2027-01-01, after 0.9.0:** gun limits `"left"`, `"right"`, `"down"`, `"lamps"`, and the card fix in `render_portraits.py`. The published 0.9.0 plugin (`5233813c`), with which the
  Genestealer Cults and Krieg ship too, does not know these keys and ignores them: the Chaos pack with these models needs the version after it. Match on the rebased change: run `oa2-close-guns2`, plugin `98a9c681`, built before a last rebase that brought no change to `plugin/`
  (Vindicator, Rhino, three Land Raiders firing): limits read in, lamps out, every shot of the three at the end of its own barrel, no plugin fault. Not seen there: a target just beyond a side gun's inner stop (15 to 50 degrees),
  or a barrel at its lower stop; that is still Blender only.
- **Stored:** the approved version of all six is on the private store under `cooked/dow4_mods/chaos/<model>/2027-01-01/`, 108 files, checksums compared. In no pack: they stay switched off until step 7.
- To switch on, in step 7: names into `out/remake/accepted.txt`, the lines of `recipes/chaos/mapping.json` into `pack/mapping.json`, those of `recipes/chaos/paint.json` into `pack/paint.json`, then models, colours and cards. `testpack.py` does the same to a copy.

## Step 3: the Defiler

How it is made: [art/vehicles/defiler](../art/vehicles/defiler/README.md). Built, seen in a match, switched off in the pack; **[open]** the owner's yes to film and sheet.

- The owner's yes to the vehicles (2027-01-01) came with a word on the infantry that holds here too: more distinct Chaos, more detail, more grimdark. So three descriptions of our own, a picture and a Tripo draft of each, on one sheet beside today's model **[Blender]**:
  A the iron star (eight-pointed star, daemon head with the cannon in its mouth), B the soul furnace (fire cage with screaming faces, broken chimneys, chains), C the trophy reaper (tusks, stakes, skull cages).
- All three drafts came out with six free legs, two claws, a turret and a flame nozzle. The drafts follow their pictures closely.
- Seen at the size of the game's camera: the fire is the strongest mark on dark ground, the star the clearest outline; C's stakes thin out and its tusks make it an elephant.
- Proposed then: D, B's body with A's turret and star, put together roughly from the two drafts.
- **A to D turned down by the owner (2027-01-01):** lost its grimdark identity, four legs instead of six, a living soul bound to it. Nothing is built from them.
- Third round (2027-01-02), from the picture "the prisoner" of the second: iron skull with its eyes plated over, burning souls that force their way out of the jaw and the torn hull, a flat armoured hull with
  a turret on a ring, four walking legs, two claws. One Tripo draft, looked at from eight sides **[Blender]**: four legs and two claws, all free of the hull; turret, hull and souls follow the picture.
- Seen at the size of the game's camera: the souls are the brightest thing on it and can be told from the front edge and one flank; the iron without worn edges and gold is close to the dark ground.
- To be put right in the build: pale bluish paint, lumpy belly, plain rear, small red eyes of the beast on the gun, light claws. **[owner]** 2027-01-02, morning: yes, build it; with more aged gold and torn plates, a turret less like an old tank's, heavier feet, no red eyes on the gun's beast.
- Cost of the third round: two pictures, 0.28 dollars; one Tripo draft, about 30 credits by the price table plus textures.
- Cost of the first round: three pictures, 0.42 dollars; 90 Tripo credits by the public price table, plus textures, which the table does not give.
- **Built (2027-01-02).** His changes went in as edits of the picture, then a new sculpt; the rear is a sculpt of its own (furnace door, iron star, broken exhausts). 37,800 triangles, 30 bones, nine clips of our own:
  two ways of standing, walk, right claw, left claw, rearing up, one shot, two deaths. The souls have bones of their own and never rest. Nothing of the borrowed model, skeleton or clips is in it.
- **Seen in a match** (`defiler-film3`, plugin `3373652290b5`, code 95cfd68, without a window on `mars`, beside today's model): stands, walks, fires, strikes with both claws, rears up, falls, unit panel with its own picture, the version with the flamer, colours of two
  other legions. No plugin fault. All four aim checks 0 degrees off, shots start at most 0.07 m from the barrel's end. The units of the film had 25 times the health and hit weakly, so that the fight lasts; no number of the pack is changed.
- Turret all round: **[Blender]** only, free of legs and hull with the gun level, and it brushes a front knee at 60 degrees to either side with the gun 12 degrees down (the pack allows 9). In the match it turned up to 38 degrees.
- First match: black metal mirrors the sky and came out grey on snow; now it is painted as paint, not metal. Legion colours lie on hull, turret and thighs only; legs, claws and gun stay black iron.
- Not seen: on dark ground, among many units, with the other own Chaos models. The souls go on glowing on the wreck.
- In the pack: lines in `art/own-art.json`, off. Cost: three pictures, 0.42 dollars; two Tripo models and one cutting into parts.

## Step 4: the Chaos infantry

Three batches. Batch 1 (squad champion, Havoc) is built and seen in a match, switched off; **[open]** the owner's yes to its film and sheet. The other six figures are designs only. Words: [art/infantry/design/chaos_infantry](../art/infantry/design/chaos_infantry).

- Eight figures: squad champion (two designs, A the tusks, B the blades), Havoc, Berzerker and champion, Noise Marine and champion, Plague Marine, Cultist. A picture each from the front, from behind and from above, all at one scale beside the approved squad man and beside today's models.
- The pictures of the armoured figures were drawn with our own approved Chaos Marine picture as input. Drawn from words alone, the Berzerker and the Noise Marine came out as clean toy soldiers, and brass trumpets looked like a marching band; both were thrown away.
- Seen on the sheet: at the size of the game's camera every armoured figure has an outline of its own, made by what stands above the backpack. The Cultist is small and thin, his wheel and rags carry him. All are dark; the colour of their god is hardly seen from there.
- The squad champion leads three squads: Chaos Marines, Havocs and Cultists. Berzerker and champion are also needed with jump packs.
- Planned: champion, Havoc, Berzerkers and Noise figures on the approved body with heads, backs and weapons of their own; Plague Marine and Cultist get bodies of their own. Not tried.
- To be put right in the build: barrels in the jaw of the Havoc's cannon; the Berzerker's crest without the frame that looks like a known emblem; eyes less bright; gold and edges lighter.
- Cost so far: 14 pictures, 1.96 dollars, no Tripo credits. Estimate for all eight: about 1,350 credits by the public price table, textures not in it.
- **[owner]** 2027-01-02, yes to all: champion A (the tusks), the others as drawn; the warband's worn black and gold, only a little of the god's colour; three different Cultists; a jump pack of our own for the Berzerkers; up to 1,600 Tripo credits;
  20 dollars a month for pictures. Film and sheet after each of the three batches.

**Batch 1, built 2027-01-02: squad champion and Havoc.**

- Both stand on the approved squad's body, with twelve new models for heads, backs, shoulders, cloak and weapons (`figures/aspiring_champion.json`, `figures/havoc.json`). 19,500 and 19,200 triangles, one 2K texture each.
  The champion has 11 clips (three blows with the blade in his left hand), the Havoc 10 (he rams and swings the gun). Nothing of the borrowed models is in them.
- **Seen in two matches without a window** (`ownart4-b1`, `ownart4-b1f`, plugin `374df23a`), old and new squads side by side: standing, running, shooting, hand to hand with the game's paired moves, falling; the champion with the Chaos Marines and with the Havocs.
  No plugin fault in either. The squads had five times the health and hit weakly, so that the fight lasts; no number of the pack is changed.
- **Shots start at the end of their own barrels** (`MuzzleCheck`, 0.00 m off for the champion, the Havoc and all three men of the squad; the hidden donor's gun is 0.7 to 2.0 m away). The squad's three models got these lines too, they had none.
- Without the game: the paired moves swing the champion's blade hand with all five donors he stands for (`blade_check.py`), and neither figure's skin tears in them (`sync_check.py`).
- Repaired from the design: barrels in the jaw of the cannon, lighter gold and edges, dull eyes. The helmet's first sculpt had an open top, so it was drawn and made again.
- Sizes: the squad's scale (2.6 m per unit), the champion 5 % larger. Much broader than today's figures, as the squad is.
- Seen on the film: the tusks are told at once from the men's stakes. The Havoc's gun hangs low and dark, so it says less from afar than today's gun on the shoulder; the two stacks make his outline.
- Not seen: the champion leading Cultists, the four legions' colours on these two, dark ground, a full match.
- Cost: 7 pictures, 0.98 dollars; about 360 Tripo credits by the public price table (twelve models), textures not in it. Motions: none new, three came from the Cult's figures.

## Steps

| Step | What | State on 2027-01-01 |
|---|---|---|
| 1 | One unit: the Chaos Marine squad, from description to a match; the switch | technique, match and switch work; first design turned down; the second, a squad of three different men, is approved by the owner; switched off until step 7 |
| 2 | The five remade Chaos vehicles in the miniature look, the Predator through a match first | done: approved by the owner, stored, plugin change on `main`; switched off until step 7 |
| 3 | Defiler | built with its own skeleton and clips, seen in a match, switched off; waits for the owner's yes to film and sheet |
| 4 to 6 | Chaos Space Marines: infantry (7 figures), elites and bikes (5), leaders (6) | infantry: designs approved; champion and Havoc built, seen in a match, switched off, wait for the owner's yes; six figures to build. The others can start: 1 is approved |
| 7 | Chaos Space Marines switched over | after 1 to 6 |
| 8 to 11 | World Eaters (4 more models), Death Guard (9), Thousand Sons (8), Emperor's Children (7), each built and switched over by itself | after 7 |
| 12 | The other factions, one at a time | order **[open]**; the Sisters are sized in [sisters-abbess-plan.md](sisters-abbess-plan.md) |

15 of the Chaos Space Marines' 19 figures are also used by the four legions.

**[open]** for the owner, each before its step: do the credited models of named characters (Abaddon, Angron, Mortarion, Magnus, Fulgrim) stay? Are Custodes, Votann and Tyranids wanted at all?
