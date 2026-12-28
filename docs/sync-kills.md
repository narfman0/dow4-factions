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
