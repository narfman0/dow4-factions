# Sync kills: how the game does them, and how a pack can join in

Read from game Patch 2 (build 27447005) on 2026-12-27: the class dump, the method disassembly and the shipped data.
A probe plugin (`spikes/synckill`) then checked the points marked "seen in the game"; the rest is read from code and data.

## State (2026-12-27)

On for all eight packs, commanders and walkers included (`[General] SyncMoves`, on; `[Test] SyncMovesPacks` limits it to some
packs for comparison). Two files share the work:

| What the model is | What it shows | Where |
|---|---|---|
| a humanoid that stands on its feet | the donor's own paired moves, turned onto its skeleton; the death goes on in the game's corpse clip | `plugin/SyncMoves.cs` |
| anything else (beasts, walkers, riders, floaters) | a `melee` clip of its own for each strike | `plugin/CodiMoves.cs` |
| the same, knocked down | its own `die` clip: falls with the donor, lies while it lies, gets up with it | `plugin/SyncMoves.cs` (`Own`) |

A commander on a donor that rides (the Chaplain) counts as "anything else": seated moves would be wrong on a walking model.

- **Skeletons.** `Skeleton.Families` names them, `ShJnt` reads the Battlesector and Space Marine 2 stand-ins by pattern, `Stands`
  refuses riders and spider legs. After a new model or family run `tools/sync_check.py`: it turns a fall and a kill onto every
  humanoid model offline and measures how far the skin is stretched. 150 models, 4 slightly over the limit (hoses, cloth).
- **Bind pose.** Some stand-ins are skinned part by part in different places; their first idle frame serves as reference instead.
- **Loose parts** on the skeleton's root (skirts, capes) go with the hips; a weapon there (staff, punisher) with the hand that is
  nearer to it on average. Which is which is measured in the model's own clips (`Holder`), not read off the name.
- **On the ground** a hunched back is laid down in one piece, spare arms lie as in the model's `die` clip, tails trail along the body.
- **What the game leaves of the donor** (corpse, limbs, armour, weapons) is stopped by the entity whose puppet drops it, not by
  distance. Stock units keep their gore.
- **Cost**, 24 squads in one melee (runs `pace-on`, `pace-off`): at most 0.55 ms a frame of 27 ms, no loss that stands out from
  the difference between two runs. The status line `pace:` (Census) has the figures of every run.
- Staged fight of a pack: `tools/sync_fight.sh`; close-ups of its films: `tools/sync_film.py`.
- Films: `Test/SyncFilm=<n>`, `Test/SyncFilmDeaths`; they land in the run's `factions/film_*.jpg`. Flat red and cyan patches in them
  are the game's outline of hidden units; only the film camera shows them.
- Open: finishers of a faction's own (3 below).

## The short version

- A sync kill is not a special move. Close combat runs on one system, the **Combat Director** ("CoDi"), which plans a few
  seconds ahead and strings together paired clips: clash, clash, knockdown, kill.
- Pairs are matched by **tags**, never by unit or faction. All factions share one library of choreographies: the kill
  behind `SE_1vs1_CF_KDb_oppA_var03` can be started by 66 unit sets and suffered by 43.
- A pack unit rides a donor unit, so **the simulation already plays sync kills with pack units in them**. What is missing
  is the picture: our overlay does not know about the Combat Director.
- Every donor clip can be moved onto our skeletons by calculation. Tried offline: a Howling Banshee as the attacker and a
  Wych as the victim stay in step with their stock partner.

## How it works

### Data: one `PlanningModelData` per model

`ModelData.CombatDirectorConfig` (the `md_*` asset) points at a ScriptableObject named `<model>_sync_combat`; 80 exist (78 units,
`Base_Structure`, `Base_Tank`), named by 100 of the 108 infantry `md_*` that were read; walkers, bikes and heroes have theirs too. `AlternativeCombatDirectorConfig` is a second set an
ability can switch to (`ChangeCodiConfigUsageMessage`). Each holds six buckets of actions, stored as parallel arrays
(`ActionDataBucket`), 6,851 actions in all:

| Bucket | What |
|---|---|
| `Idles` | hostile idle and its variants |
| `GenericAttacks` | unpaired swings, charges |
| `SyncParents` | the attacker's half of an exchange that starts a sequence (`oppA`) |
| `SyncChildren` | the partner's half (`oppB`) |
| `Couples` | follow-ups once two models are locked together, both halves |
| `SyncOptional` | a third or fourth model joining (`oppC`, `oppD`, `1vs2`, `1vs3`) |

Per action, the fields that matter: `AnimationRef` (clip), `Duration`, `EndPose`, `Tags`, `Sequentials`, `Temporals`, `Couples`,
`ExclusionTags`, `Spatials` (where the partner stands), `CanDie` (`None`, `DeathCanFollow`, `Dying`, `Killing`), `Flags`,
`PowerLevelInfluence`, `AnimatedCorpse`, `VfxInfo`, `Forces` (shoves to bystanders), `AnimationPositions` (10 samples of the path).

### Names

`SE_1vs1_HI_KDb_oppA_var01` = kind, head count, state before, state after, role, variant.

- States: `HI` hostile idle, `CF` charge, `MF` moving, `CSnn` clash stances, `KDb` / `KDc` knocked down, `SG` signature.
  `_TOxx` is the state the clip hands over to.
- Kinds: `SE` and `SU` are probably equal and unequal sizes (the corpse clips sit in folders `codi-syncequal` and
  `codi-syncunequal`); `SG`, `SK`, `SH`, `ST`, `SO` also occur, meaning not established.

### Tags

A tag is a CRC32 (table 0xEDB88320, start value `~5821`, characters taken last to first) of a short text such as `HI`, `KDb`, `1vs1`,
`oppB`. `FixedTagArray` holds up to 7, **sorted ascending**, and `HasTags` is a merge walk that wants all of them: an unsorted list
fails without a word. A pair is legal when

1. each half's `Sequentials` are in the `Tags` of that model's previous action, and
2. the attacker's `Temporals[i]` are all in the partner's `Tags`, and
3. `PowerLevelInfluence` allows the partner's `PowerLevel` (Weak, Medium, Strong, Static).

No rule names a unit. 29 kill openers cover the shipped sets; 7 of them belong to a single unit (the showpieces). Of all
attacker/victim set pairs, 56 % (3,382 of 6,006) have a kill opener; the others die in follow-ups, generic attacks or ragdolls.

### Choosing

`DirectorHeuristics.CollectSyncActions` gathers every legal pair for models in contact and scores it (`HeuristicImpacts`,
default weights): MustKill 10, ActionCount 12, Damage 1, DeathPenalty 64, ActionFrequency 64 (do not repeat), OptionalPenalty 100,
TimeToLive 8, Waiting 4, RunDistance 2, Frontline 8, SpatialOverlap 8.

Damage decides who dies, not the clip. The director reads the unit's expected time to live, plans the death early
(`DirectedDeath.HandleDeathPrediction`) and picks a pair in which that model dies. Two flags turn it round, and the clip then deals the
killing blow itself (`SyncPuppetState.InstaKillEnemy`):

- `SignatureMelee` (8): once the victim is below the unit's threshold (`IsSignatureMeleeThresholdReached`). On 74 of the 78 sets.
- `MustKill` (16): the same blow without that test. On 6 sets (Void Dragon 11, Chaplain, Terminator Captain, Bladeguard, Skorpekh).

All of this runs in the lockstep simulation. Changed data changes the match: single player only, like the packs.

### Showing it

The view side is `SyncPuppet`, one per model in an encounter, updated on the main thread (`UpdateFrame(float)`; its first
instructions are safe to hook). The normal `VisualPuppetController` is not used meanwhile. It plays the clip through
`ModelInstance.Animator` (`WrappedAnimator`, a playable graph) with root motion on: the GameObject is set to the action's start
pose and then travels by itself, up to 12 m (seen in the game: planned and real travel differ by 5 cm, median of 64 actions). In
the exported GLBs that travel sits in the `ROOT` bone instead.

Death: 1,066 of 1,479 dying clips swap the live model for an animated corpse (own prefab, own clip, limbs that come
off) part way through, at half the clip on average (`SyncPuppet.SwitchToAnimatedCorpse`, `AnimatedDeathInfo.SwitchTime`).

## What the packs did before `SyncMoves.cs`

`Overlay.Decide` reads `VisualPuppetController` weights and the object's speed. The first is not driven during an encounter, and
the second says "moving" because root motion moves the object.

Seen in the game (2026-12-27, runs `sync1-dke` and `sync1-eld`, about three minutes of battle each):

- Pack units started 37 killing clips (Dark Eldar 23, Eldar 14), against stock Orks, Necrons and Space Marines.
- Of 187 paired actions of pack units that were followed to their end, the overlay showed only its run clip in 122 and an
  attack at some point in 15. Of the 29 killing ones, 8 showed an attack, all of them Dark Eldar.
- So the stock victim is thrown about by a model that runs on the spot or slides past.

## Deaths outside a paired move (2027-01-01)

Shots, blasts and ordinary blows end in `ReactionVisualPuppet`, type Killed, not in a `SyncPuppet`. The game puts the soldier's object
away at once and shows a corpse object (`cha_*_corpse*`) for about a second, thrown by the blow; then the object goes. Up to 0.8.0, in every
pack, that gave three faults:

- **The model stood for that second** on the corpse object and only then began to fall. Now it falls on the object at once, from its last
  pose, and the body goes on with the same clip (`Overlay.Fall`; which objects those are: `plugin/Felled.cs`).
- **Some left no body.** The simulation can keep a dead soldier's entity longer than the game draws him. Such an overlay counted as "out of
  view" and was dropped. Now a model on a corpse object always leaves its body.
- **The donor's armour and weapons flew off.** `SpawnDebris` hands the pieces to the entity renderer
  (`ArmyPainterDestructible.SetVisibility`), so switching their renderers off did nothing. Now they are kept from it while they are made.
  Worst on the Meganob, who is hung with seven pieces; Choppa and Shoota Boys drop a shoulder pad and their gun. Stock units keep theirs.

| Run (plugin) | What | Result |
|---|---|---|
| `fall-old`, `fall-old2` | the old way | 95 deaths, 95 bodies, all pieces of the donor drawn |
| `fall-1` (an earlier build) | six Tyranid squads | 95 deaths, 95 bodies, 195 pieces kept out, 0 drawn |
| `fall-3` (`ee2af605...`) | Tyrant Guard, Warriors with talons, Warriors with guns | 30 deaths, 30 bodies, 181 pieces kept out, 0 drawn; every frame of the three whole squads falling looked at: no Ork part, nobody missing |
| `fall-ai2` (`a93bdecb...`, built from the commit that is on main) | a whole match, computer players, Tyranids against Space Marines, Mechanicus, Orks and Necrons | 110 fell, every one left a body (one still falling as the last count was taken); 186 pieces kept out, 0 drawn; 0 plugin faults. Counted, not filmed |
| `fall-stay-old`, `fall-stay-new` (the same plugin) | the dead kept in the simulation for 5 s (`EntityStays`) | old way: 1 body for 9 dead; now: 9 for 9 |
| `fall-sob2` (`ee2af605...`) | Sisters, on Space Marine rules, with a Canoness who goes down | 36 deaths, 36 bodies; the Canoness, three times down, goes on from her fall |

A dead soldier's entity staying that long happened by itself once (`tyrnew-3`, five of six Tyrant Guards) and not again in 95 deaths of the old
way; that it was the cause there is concluded from the same picture, not read in that log.
The view only: nothing of this reaches the simulation. Not seen: a pack on Mechanicus rules.

Test: `tools/fall_test.sh`, read with `tools/fall_read.py`; `[Test] FallAtOnce=false HidePieces=false` is the old way.

### The fallen turned grey where bullets hit the ground (2027-01-02)

![up to 0.9.0, now, and the game's own Skitarii](img/dead-colours.jpg)

Seen on Tau in the tests of the 0.9.0 zips. It is not the colours that were lost: **the marks of shots on the ground were painted over the body.** Bullet holes, craters and scorch marks are
decals. Each has a rendering layer and covers everything in that layer, ground or not. The ones shots leave are in layer 1 (109 of 138 in the game's decal set **[data]**), and so are the ground and
all corpse objects (`cha_*_corpse*`) the game drops for Space Marines, Orks, Mechanicus and guardsmen. The bodies of its living soldiers and vehicles are in layer 512, out of their reach.

- A pack model took the layer of the first part of whatever object it was made on. On a corpse object that is 1, and mostly on a living soldier too, because the first part there is the effect of
  his arrival (`Spawn_SPM_Base 1, main 66048`; the upper 16 bits are the outline's) **[log]**. Felled by order nobody shoots, so there are no marks: that is why those kept their colour.
- Now a pack soldier, vehicle or fallen body is in layer 512 (`Felled.Layers`, `Felled.Body`). Buildings stay as they were.
- All packs share this code, so the fault was not only the Tau's (log: Guard and Sisters too). It shows most on light armour.
- **The game's own Skitarii do not turn grey:** shot dead on the same ground they lie there in their red (film). Their corpse object is in layer 1 as well, but only for about a second; the body
  the game leaves after that is in layer 2 **[data]**. Guard Cadians are the game's own figures and also stay as they are; the Guard's pack models (Kasrkin) had the fault.

| Run (plugin) | What | Result |
|---|---|---|
| `greydead-tau` (`9984eba2...`) | Fire Warriors shot dead by three squads of Shoota Boys, first the old way, then the new on the same spot | old: one wholly grey, others partly, layer 65537 (1); new: all in ochre and black amid more bullet holes than before, layer 66048 (512) |
| `greydead-sob` (`9984eba2...`) | Sisters, on Space Marine rules | the same layers, old and new; white armour, hard to tell apart on film |
| `greydead-gua3` (`3ca139bd...`) | Kasrkin | old: a body with grey legs; new: green. They fall on an empty object (`Debug_VFX_Empty`), not a corpse; the build before missed that |
| `greydead-tau2` (`3ca139bd...`, the final code) | Fire Warriors again | 40 fell, 40 bodies, those of the new way all in layer 512; 0 plugin faults |

Not filmed: a pack on Ork rules (their corpse objects are in layer 1 too, and the same code runs). The view only, nothing of it reaches the simulation.
Test: `tools/dead_colours.sh <pack id> <repo> <out> <unit>`; `[Test] BodiesKeepColour=false`, or the order `bodies old`, is the old way.

**"3 of several hundred dead left no body"** (the same tests): no fault found. They are e1666 in `rel090-m2`, e2017 and e3631 in `rel090-m3`. The plugin's count has none that was on show and left no body; the
10 of 2,135 without one in those matches died while their model was not drawn, in the fog or out of the camera's view, and there none is left on purpose. Concluded from the counters, not filmed.

## Left-handed models: the move in a mirror (2026-12-31)

A model whose sword is in the other hand than the donor's strikes with its pistol or shield in paired moves (its own clips are right). For models with
the blade in the left hand the plugin now shows such a donor's whole pose mirrored left to right: arms, trunk, hips, legs, being hit, falling and the
corpse's clip too.

- **Not every donor strikes with the right hand**, as we had believed until this step **[data]**. The hand that travels faster in a donor's strikes, and
  what goes with it: right for the Bladeguard (sword; the shield is on the left), the Terminator captain with sword or hammer, the Librarian and the
  Primarch. **Left** for assault intercessors, their sergeants and jump packs (chainsword left, pistol right), terminators (fist left, storm bolter right)
  and the captain with the assault cannon. Riflemen (Intercessors, Eliminators, Eradicators, Infiltrators, Guardsmen) strike with the rifle in both hands,
  and the Phobos captain moves both about as fast; a sword in the left hand travels farther there as it is than mirrored (the Commissar's 7.5 m against 5.0).
- So the mirror needs both: `"leftHanded": true` at the model in `mapping.json`, a plain fact about the model, and a donor in `SyncMoves.RightHanded`. 79 models of
  ten packs have the mark, 18 of them ride such a donor and are mirrored: the Lords of the five Chaos packs (two with a maul), four Sorcerers, Magnus, High
  Kahl, Celestians, both Palatines, Striking Scorpions, Purifiers. The other 61 (Berzerkers, Banshees, Superiors, Canoness, Terminators, the Commissar ...)
  already cut with the right weapon and move as before.
- `tools/blade_check.py` measures it for every pair of donor and model: how far the tip of the model's own blade travels as it is and mirrored. For no left-handed
  model would the other way be better. World Eaters' Lord: 4.3 m as it was, 10.6 m mirrored; Celestian 8.7 and 14.0; Berzerker 17.5 as it is, 11.0
  mirrored.
- **The same fault the other way round** (a blade in the *right* hand on a donor that strikes with the left) has a mark of its own: "Right-handed models" below.
- **How** (`Turn.Now`): a bone takes what the donor's bone of the *other* side has turned since the rest pose, reflected, on top of its own side's rest. The
  rest poses are the same left and right, the bones' axes need not be.
- **The unit's way and turn stay the game's.** `tools/mirror_check.py` measures what that does in the game's own clips, where both halves of a move stand in one
  scene: of 12 moves of these donors whose blade reaches the opponent, it still does in 11. In one (`SyncMoves.NotMirrored`) he stands 53 degrees to the
  side, the mirrored blade would land 1.8 m beside him; that move stays as it is, and the model blends into and out of it. Since 2027-01-01 a second one stays,
  the Bladeguard's `SE_1vs1_CS05_CS06_oppA`: see "Two leftovers" below.
- **Effects** (`MirrorEffects`, `EffectsBegin`): the flash of a fist, sparks and dust stand on the other side as well. An effect's bone gives way to a point
  where that bone would be in the mirror, and its place in the move's data is turned round while the game updates that figure, and back right after. Shots
  a donor fires inside a paired move are not mirrored.
- **Who gets the mark:** the blade is in the left hand and the right holds a pistol, a gun, a shield, a staff or nothing. Not: weapons held in both hands, a real
  blade in each. Seven such models have `"leftHanded": false`: looked at, and not named again. `tools/hand_check.py` names models without either; `--sheet
  <folder>` draws them in their strikes. A better local model (`models/override`) never takes the mark over, its own `.json` says it.
- `[Test] LeftHanded=false` is the old way, `SyncFilm=<n> SyncFilmOf=<models>` films every blow of a model, `PoseLog=true` with `tools/pose_compare.py <run>
  <run>` shows that other models get the very same poses in two versions.

![Lord, Celestian and Striking Scorpion before and now](img/left-hand.jpg)

Runs (2026-12-31, films of every blow of the named models in a match, no plugin fault in any): before = the same test tools without the change.

| Run | What it shows **[game]** |
|---|---|
| `lh-old6-wea`, `lh-new6-wea` | World Eaters' Lord in the same moves: the pistol arm swings, the axe hangs; now the axe strikes. Berzerkers unchanged |
| `lh-old6-sob`, `lh-new6-sob` | Celestians in the same moves: now the sword strikes. 668 poses of theirs differ, as they should |
| `lh-old3-eld`, `lh-new6-eld` | Striking Scorpions with the chainsword; Banshees and their Exarch unchanged |
| `lh-old4-gua`, `lh-new6-gua` | the Commissar, the one left-handed figure on Mechanicus rules: unchanged, his donor is a rifleman |
| `lh-new7-inq`, `lh-new7-vot`, `lh-new7-tso` | Purifiers' sword and High Kahl's axe strike. Magnus, the Sorcerer and the Lord of the Thousand Sons are mirrored and whole, but their blade cannot be followed in the crowd |
| `lh-det5` (build `e6314227`, the one on `main`) | `tools/determinism.sh` step H with Celestians and a Palatine sent into a fight before the camera: recorded with `LeftHanded=false` (none of 17 paired moves mirrored), replayed with `true` (all 17 mirrored), **3841 ticks the same**. `lh-det4`: the same before the merge, 16 moves |
| `lh-det3` | step B, three packs with computer players: 5201 ticks the same, but no paired move was on camera, so it says nothing about the mirror |
| `lh-fin9-sob` | the build that went to `main` (`e6314227`, commit 07e79a8, merged with the small faults of task #64): sword of the Celestians and the Palatine strikes, all 508 Celestian poses as before the merge |

Five models that are not mirrored (Berzerker and champion, Banshee, Exarch, Commissar) made 1829 poses in both versions, 1763 the same to the last bit. 64 of
the others are idle and the step into and out of a fight, clips the game has twice under one name; two runs of the same version differ in those as well. The last two are
single frames of one paired move whose other frames are the same. No figure on Ork rules is left-handed, so none is shown.
Not seen in a match on the final rule: the Lords of Chaos, Death Guard and the Emperor's Children, the two Lords with a maul, three of the four Sorcerers and
the Palatine with the chainsword; for them there is the measurement, and `sync_check.py` finds nothing torn.

## Right-handed models on a donor that strikes with the left (2026-12-31)

The other half of the fault above: assault intercessors, terminators and the captain with the assault cannon strike with the left hand. A figure of ours with its blade in
the right then swung the empty arm and held the blade still. The mirror is the same, the mark is `"rightHanded": true`, the donors are in `SyncMoves.LeftStriking`.
`"leftHanded": false` is not that mark: it means "looked at, a weapon in both hands".

**Mirrored**, way of the blade's tip in a strike (`tools/blade_check.py`, middle of all strikes of the donor) **[data]**:

| Model | Donor | as it is | mirrored |
|---|---|---|---|
| Custodes' Vigilators | Assault Intercessor | 10.7 m | 16.9 m |
| their leader | his sergeant, three weapons | 10.7 to 10.8 | 13.2 to 13.3 |
| Sisters' Repentia | Assault Intercessor | 12.2 | 20.3 |
| Sisters' Legatine | Terminator and sergeant | 5.9 | 10.0 |
| Thousand Sons' Rubric Marine with blade | Assault Intercessor | 7.6 | 12.0 |
| Inquisition's Justicar with sword | Intercessor sergeant | 10.3 | 14.3 |
| Inquisition's Terminator Justicar | Terminator sergeant | 8.5 | 13.9 |
| Eldar Avatar | only the captain with assault cannon | 14.9 | 28.7 |
| local better models: Repentia / Rubric with blade / Howling Banshee | Assault Intercessor | 12.1 / 18.1 / 10.8 | 18.6 / 25.9 / 17.7 |

- **The Intercessor sergeant** holds a rifle in both hands and leads with the left. He is in the list for marked models only, like all of them.
- **The Avatar** is right as he is on the other two captains, who strike with the right.
- **The local Howling Banshee** has her sword in the right hand and the pistol in the left, the pack's own model the other way round. The tool finds such cases since it looks at local
  better models too (marked `*`).
- **Left as they are:** Sentinels, their leader (15.7 m as it is, 9.3 mirrored) and the Knight-Centura (10.7 and 9.4) are on donors that strike with the right. Wyches hold the
  trident in the left hand already, Chaos Terminators strike with the left fist like their donor. The other models that `blade_check.py` marks "other way" carry guns: Wraithguard,
  Rubric, Chaos and Plague Marines, Legionaries, Noise Marines, Sagittarum, Retributors, Dark Reapers, Fire Dragons, Purgation Squad, Hearthkyn and others.
- **The local better Bloodletter** (sword in the right hand) on the Choppa Boy, the one case on Ork rules, was left open here and is marked since 2027-01-01: "Two leftovers" below.
- **Jump packs** could not be measured (their export has no body), and no figure with a blade in the right hand is known on them.
- **Four moves stay as they are** (`SyncMoves.NotMirroredLeft`): the opponent stands 20 to 74 degrees to the side, and mirrored our blade would land 1.3 to 2.8 m beside him, farther than
  as it is. `tools/mirror_check.py` puts our models into the move beside its opponent and measures from their own blades: of 444 pairs of move and model in which the donor's
  weapon reaches the opponent, our blade comes within 1.2 m of him in 356 as it is and in 404 mirrored.
- **Found on the way, changed on 2027-01-01** ("Two leftovers" below): the first version of that tool laid the blade across the right hand instead of along it. Measured rightly, one more move of the *left-handed* models
  above was better unmirrored: `SE_1vs1_CS05_CS06_oppA` of the Bladeguard (mirrored 1.75 m off, as it is 0.69).
- `[Test] RightHanded=false` is the old way.

![Vigilators' leader, Repentia and Legatine before and now, a Vigilator dying in a mirrored move](img/right-hand.jpg)

**Seen in matches [game]** (OrkTest; one build with the switch off and on; plugin `009b7b0a`, the Avatar with `526dc78f`):

- Vigilators, their leader, Repentia, Legatine and the Terminator Justicar before and now; the Justicar with sword, the Rubric Marine with blade (the pack's model and the local better
  one) and the Avatar with the mirror. They cut with the blade. None looks worse than before, no mark was taken back.
- **Dying in a mirrored move:** Vigilators, Repentia and Legatine, on a test copy of the packs with little health (`SyncFilmDeaths`). They fall whole, the corpse stays
  where the move ended, 0 faults.
- **Others move as before** (`tools/pose_compare.py`, switch off against on): Sentinels' leader 303 of 303 poses equal, Celestian 319 of 319, Sentinels 474 of 476 (two frames of one move
  whose other 44 are the same). Grey Knight and Terminator differ in the clips for turning, walking off and standing (and one frame of a move); two runs with the switch in the same
  position differ in the same ones.
- **A replay stays the same:** recorded with the switch off, replayed with it on, 3841 ticks equal; in the replay 18 of 18 clips were mirrored (`tools/determinism.sh`, plugin `526dc78f`,
  the final one; it differs from the first only in where the film camera stands).

**Not seen on film:** the local better Repentia and Howling Banshee (she fought in the Eldar run, no fault), the Vigilators' leader on the two other sergeants. For them there is the measurement, and `sync_check.py` finds
nothing torn. Shots a donor fires inside a paired move are still not mirrored.

### Two leftovers (2027-01-01, task #80)

1. **The Bladeguard's `SE_1vs1_CS05_CS06_oppA` is shown as it is** for left-handed models (`SyncMoves.NotMirrored`): the opponent stands 41 degrees to the side, mirrored the blade
   lands 1.75 m beside him, as it is 0.69 **[data]**. Of the donors that strike with the right only he and his sergeant have this move. It concerns Celestians, Striking
   Scorpions and Purifiers.
2. **The local better Bloodletter is marked `"rightHanded": true`** (`tools/battlesector.json`, which writes it into the model's own `.json`), and `ork_choppaboy_choppa` is in
   `SyncMoves.LeftStriking`: the Choppa Boy has the choppa in the left hand and the slugga in the right **[data]**. The sword's tip now travels 20.6 m in a strike instead of 16.4.
   Mirrored alone it would reach the opponent a little less often (14 of 22 moves within 1.2 m, 16 as it is), so the four moves in which he stands 15 to 58 degrees to the side stay as
   they are (`NotMirroredLeft`): with them it is 18 of 22. The Burna Boy holds his burna in both hands and is not in the list: a Bloodletter on him moves as before. The pack's own
   Bloodletter and the Bloodreaper have no mark and are unchanged.

`tools/mirror_check.py` measures Ork donors too now and names no move that is missing in the lists. One old entry is broader than it has to be: `SE_1vs1_HI_CS21_oppA_var02` counts for
all captains, and on the Terminator captain without a hammer (Lord of the Thousand Sons) the mirror would come nearer (1.11 m against 1.76); left as it is.

**Seen in matches [game]** (plugin `a17885bf`, commit cfd32be, no plugin fault in any run):

| Run | What it shows |
|---|---|
| `mel80-det1` | `tools/determinism.sh` step H, Bloodletters (the local model) and Celestians against blades before the camera: recorded with both switches off, replayed with both on, **3842 ticks the same**; in the replay 61 of 78 clips were mirrored, in the recording none |
| `mel80-w1-dae`, `mel80-w2-dae` | the same waves of Bloodletters with the mark working and with `RightHanded=false` (`PoseLog`): `SE_1vs1_HI_CS04_oppA`, one of the four moves, has the same 66 of 66 poses, every other move on the Choppa Boy differs |
| `mel80-film1` | eight films of Bloodletters: whole, the sword cuts (picture) |
| `mel80-w1-sob`, `mel80-sob1`, `mel80-fair1`, `mel80-fair2` | Celestians against blades: 0 faults, their other moves mirrored as before |

**Not seen in a match:** `SE_1vs1_CS05_CS06_oppA` itself on the new build. None of these five runs with Celestians happened to play it. That it is played for them, under exactly this
name, is in the record of `lh-old2-sob` (107 poses on the Bladeguard and his sergeant); the list it stands in works the same way as the one of the four Bloodletter moves. The other
three of those four moves did not come up either.

![A Bloodletter's blow, mirrored: the sword swings in his right hand](img/bloodletter-sword.jpg)

## Integration

Steps 1 and 2 are done, 3 and 4 are not.

### 1. Play the donor's choreography on our models (the main step)

`spikes/synckill/retarget.py` does it offline. The model's bind pose is turned limb by limb to point like the donor's, then each
bone takes the donor bone's world rotation change; the hips' offset is scaled by the leg length ratio. Travel is not scaled, which
keeps partners together whatever their size; in the game the object does it for us, so only rotations and the hips are left.

Reach: every Ultimate Apocalypse humanoid has the same 3ds Max Biped skeleton (`bip01 ...`), so one bone table serves all packs.
75 models have every bone, 41 more lack one to five (a neck, clavicles, a third spine bone), which the chain rule bridges. The Ork
and Space Marine infantry donors share bone names; the AdeptusMechanicus Sicarians need a table of their own.

Runtime needs per frame: which action and how far (`SyncPuppet._sharedState`, read raw at 0x48: `PlayingAction` +0x100,
`Progress` +0x1D0), and the donor's bones. The donor's skeleton is optimized away in the game (only a few exposed bones exist), but the engine can bring it back.
`AnimatorUtility.DeoptimizeTransformHierarchy` is stripped from the managed side and still in `UnityPlayer.dll`: resolve the internal call
`UnityEngine.AnimatorUtility::DeoptimizeTransformHierarchy_Injected` and hand it the native pointer (`m_CachedPtr`) of a copy whose
scripts were removed while its parent was inactive. `AnimationClip.SampleAnimation(copy, t)` then poses every bone. Seen in the game: a Choppa Boy
went from 47 to 153 transforms, a Beastboss from 83 to 238, three samples of a kill clip took under 2 ms together, no crash. One copy per
donor model is enough. Never do it to the live donor. Nothing of the game has to be converted or shipped for this.

Death: when the game swaps in its corpse, keep our model, play the victim clip to its end, then leave it lying. No
second `die` clip.

### 2. Models without a humanoid skeleton (some Tyranids, daemon beasts, walkers)

They follow the travel and fit an own clip to the action: a strike, a fall, lying, getting up; stretched to the action's
`Duration`. Coarser, but in the right place at the right time.

### 3. Faction finishers

Two ways, both additions to the twin's own copy of the `PlanningModelData` (clone it with the twin `md_*`):

- **Same victims, new attacker.** Author an attacker clip against a stock victim half (`HI_KDb_var01` has victims in every
  faction) and show it instead of the retargeted one. No data change at all, and it works on every enemy.
- **New pair.** Own tag, own attacker and victim halves. Works only between units that carry both, so only pack against pack.

The Ultimate Apocalypse models bring DoW1's own pairs (`sync_kill_1..3`, `sync_death_1..4`, standard for all troopers, like here). The
converter drops them today. They run 3 to 6 s where DoW4's kills run 0.7 to 6.3 s (median 1.7), and the hits fall at other
moments, so against a stock victim they do not line up. For the second way, pack against pack, they fit as they are.

### 4. Tuning without new clips

- Give a twin a richer set than its donor's: `CombatDirectorConfig` of another model with the same skeleton. Kill clips as an
  opener: Bladeguard 34, Assault Intercessor 11, Meganob 14, Choppa Boy 8, Intercessor 6, Skitarii Ranger 1.
- `SignatureMelee` on more actions, or `PowerLevel` raised, for a commander or an elite that should finish enemies off.

## The Chaos legions, 2026-12-28

Staged melee (`tools/sync_fight.sh`, ids `wea dgu tso emc`), no plugin faults:

| Pack | Paired moves in the winning fight | Deaths in a paired move, fight with weakened copies |
|---|---|---|
| World Eaters | 28 | 4 |
| Death Guard | 45 | 5 |
| Thousand Sons | 25 | 1; 12 with the Space Marine 2 models |
| Emperor's Children | 33 | 6 |

- Space Marine 2 skeletons and this project's own rigs (Magnus, Abaddon) are now known to `SyncMoves`. Before, those models fell back
  to their own clips.
- Tanks, dreadnoughts, daemon engines, beasts and riders have no humanoid skeleton: they strike and die with their own clips, as in the
  other packs. `tools/sync_check.py <pack folder name>` lists them.
- A fight without a single paired move proves nothing: look for `close combat` in the log first, the armies may never have met.
