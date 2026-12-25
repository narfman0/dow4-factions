# Requests to the engine

One line per request from the faction workers and the coordinator: what was asked, where it stands, which commit.
Status is what the code does; "not run" means it compiles and its logic is checked on made-up inputs
(`tools/selftest.py`) but no real conversion or game run has exercised it yet.

## Batch 2 (branch `engine`)

| # | Request | Status | Commit |
|---|---|---|---|
| 1 | Mesh, vis and clip names with spaces or commas: `show`, `hide`, `vis`, `clips` as JSON arrays in `sources.json`, written to `pack/art/<model>.json` and passed as `--job`; the old `args` string unchanged; the job file's content is part of the stamp | done, not run in Blender | 5133224 |
| 2 | Clips derived from the final mapping entry when a model has no clip list; `"clips": []` = no animation (and `--clips none` keeps working) in `ua_convert.py`, `glb2tyrm.py` (`--no-clips`), `pack_models.py` | done, not run in Blender | 5133224 |
| 3 | Shadow copies left out unless `show` names them; `UA_CONVERT_WARN` for names not in the model, selections that matched nothing, the "under a quarter of the triangles: export everything" fallback and missing clips; warning count in `pack_convert.sh`'s `ok` line | done, with one change to the wording asked: only a mesh named `<other mesh>_shadow` counts as a shadow copy, because real parts are called `non_shadow` and `generator_no_shadow` (Inquisition); not run in Blender | 5133224 |
| 4 | `glb2tyrm.py` loop flag for `IDLE_1`-style names; `pack_models.py` rebuilds a model only when its GLB or what the mapping asks of the file changed (`FORCE=1` / `--force` rebuilds all) | done | 5133224 |
| 5 | `Mapping.For`: next-longest key when the first one's model is not built or fails to load; `_wreck` puppets only by a key that names them whole | done, not run in the game | bd9748a |
| 6 | `keys` on a model entry (raw mapping keys); hand `mapping` merged before the "no move clip" note | done | 5133224 |
| 7 | Dry run: `.whe` found whatever its letter case | done | 5133224 |
| 8 | Voices: an empty voice list is silent; voice sets of another race written `race/set` | done; the plugin part not run in the game, the build part not run on real speech (only `--list`) | bd9748a, 5133224 |
| 9 | `tools/pack_check.py` | done | 5798c0a |
| 10 | Do `mod_<word>_*` unit twins get `stats`? | finding, no change: they never do (a `stats` prefix is matched against the start of the donor id, and every pack writes `unit_<word>_...`). Not a gap as far as the data shows: the 31 `mod_spm_*` units are one-model test squads (veterancy `vet_debug`, names like `_targetDummy`, `dummy_multiple`) that no unit, building, build option or upgrade in the Space Marine dump refers to. Research, stratagem and ability data are not in that dump, so a reference from there is not ruled out | - |
| 11 | `tools/whm_info.py` (mesh names, bounds, visibility per animation, no Blender); `draft_art.py` checks every show/hide/vis/clips name against the source model and records the shown meshes' own height in the job file | done | 5133224 |
| 13 | `glb2tyrm.py` dropped clips whose name differed in letter case; `pack_models.py` prints clips written and clips not found per model and counts such models | done | 5133224 |
| 14 | The box a model is sized by | checked, small change: the box was already built only from meshes in the GLB; it now counts only vertices that triangles use. The half-size Eldar models had their banner pole in the GLB (converted before they had `show` lists). See README "Which parts of a source model" and the header of `tools/glb2tyrm.py` | 5133224 |
| 15 | `UA_CONVERT_WARN black bake <material>` when over 98 % of a bake's written pixels are black; bake failures warned too | done, not run in Blender | 5133224 |
| 16 | `Mapping.For`: Last Stand puppets (`tls_vehicle_spm_primarch_lion`) matched without their `tls_` when no key with `tls_` fits | done, not run in the game | bd9748a |
| 17 | Showcase photos: no depth of field or motion blur, one model at about 70 % of the picture height from its front three-quarter side, only settled idle models, a reason for every entry without a picture; plus a camera tour, because entries outside the game camera's view get no puppet at all | done, not run in the game | c6f6f42 |
| 18 | `CONVERTER_VERSION` (in `ua_convert.py`) and `TYRM_VERSION` (in `glb2tyrm.py`) in the stamps, both bumped to 2 | done | 5133224 |

(12 is this file.)

## Batch 3 (branch `engine`)

From a review of DoW-study (MIT, `NewbornAI/DoW-study` `notes/hidden-bonuses.md`, `faction-mechanics.md`) checked
against our Patch 2 Cpp2IL dump. All in c08933d; selftest additions landed in 7731c7f (swept into another
session's commit in the same worktree).

| # | Request | Status | Commit |
|---|---|---|---|
| 1 | `damage` scaled only `WeaponSharedData.Damage`: also `AreaBlastDamage` (+ `OVERRIDE_KEY_BlastDamage`), `DamagePerSec` (+ `DamageDecreasePerSec`; the dump has no separate per-minute number, `DamagePerMinute` is a flag), the weapon's projectile (`_impactDamage`/`_blastDamage` + `OVERRIDE_KEY_ImpactDamage`/`_BlastDamage`), the explosion it names by `ExplosionIdentifier` (own values and its `AreaOfEffect`), adaptive projectile sets and the combi weapon; shared assets are copied per twin, only when `damage` != 1 or `ap` != 0, and the weapon's simulation ids (`ProjectileIdentifier`, `AdaptiveProjectileIdentifier`, `AttachedCombiWeaponSimulationDataIdentifier`) are pointed at the copies (only when they named the donor asset; otherwise the stats line says so). `StatsNoProjectiles=true` turns the copies off | partly works in the game (`out/runs/b3`, 2026-12-25): weapon `Damage`, `AreaBlastDamage` and overrides scale (Invictor incendium blast 750->1125). Projectile/explosion/combi copies are made but never used: all 39 weapon link reads came back `''` (`projectile id '' is not prjctl_...: left`), so the weapons still fire the donor's projectiles. Open: read the link from where it really lives (sim data after `Register`, or the serialized field under another name) | c08933d |
| 2 | AI rating of twins | done, values reach the unit data in the game (`b3`: rating 1000->907, skirmish 8->7 on Guardians; Census `rating` matches); effect on AI choices not measured: `_rating`, `OVERRIDE_KEY_Rating` and `RatingForSkirmish` (when >= 0) x squad ratio x sqrt(hp x damage); reasoning in the README | c08933d |
| 3 | units.json combat keys `armor` (+points, 0-10, `_armor` + `OVERRIDE_KEY_Armor`), `invuln` (`_invulnerabilitySave` + override), `ap` (+points on weapons, projectiles, explosions), `melee` (`IsMeleeSpecialist`), `tag` (`CombatSimulationData.Tag`), `concealed` (`CombatSimulationData.ConcealedRange`), `aoc` (`_armourOfContempt` of models/vehicles + override, `ArmorOfContemptMultiplierPerModelKill`, 0 clears `GainArmorOfContemptPerKill`); absent keys change nothing | works in the game (`b3`, test snapshot on the Eldar pack): Census read back from the live damage model matched every `want` for farseer (armor 2, invuln 0.5, aoc none), avatar (armor 10, tag Monster, melee, aoc x2), guardians (tag LightInfantry, armor 3, aoc none), eradicator twins (concealed 20), war walker (tag HeavyVehicle). Combat effect (damage taken) not measured | c08933d |
| 4 | Proof in one run: a `stats <unit>` line per twin with every changed field old->new (weapons, projectiles, explosions, rating included); with `Census` a `combat <unit>` line per twin with combat keys, read from the live `DamageModel` (tag, size, armour, melee, invulnerable save, Armour of Contempt, visibility stats, concealed/invisible range, max health) and the registered unit data | works (`b3`: 70 `stats` lines, 6 `combat` lines, no read failures) | c08933d |
| 5 | `tools/pack_check.py` section 6 (types, ranges, tag names, unknown keys, ids) and selftest cases | done; every current pack's `units.json` reports 0 problems | c08933d, 7731c7f |
| 6 | README section "Unit numbers" with the combat math | done | committed with this table |

Found on the way, not changed: unit `cost` scales only requisition upkeep and unit `time` is read but applied
nowhere; the price and build time of a unit live in its build option data, which the plugin leaves at the donor's.

## Batch 3, build and showcase faults (branch `engine`)

From the first art build of all seven packs and one showcase run per pack (`out/runs/s02`, `out/runs/s03-<id>`).
"Not run" as above: no conversion, decode or game run was made for these; what was tried instead is named.

| # | Fault | Cause found | Fix and status | Commit |
|---|---|---|---|---|
| 1 | Converter died on the Chaos `champion` (`'NoneType' object has no attribute 'animation_data'`) | a clip it borrows (`--xref`) from the Space Marine force commander, `sync_kill_7`, moves the camera `killcam_1`; the borrower has no camera, and blender_dow's animation reader keys a camera without checking that it found one. `tools/whm_info.py` now lists cameras; of all packs' jobs only this one borrows such a clip | while a clip loads, a camera that is not there gets a stand-in; the camera track is dropped with one `UA_CONVERT_WARN`, the clip keeps its bones. Models that convert today are untouched, so `CONVERTER_VERSION` stays 2. Tried in Blender 5.3.1 with blender_dow's own reader on a made-up animation chunk (the error without the guard, none with it, a camera the model has is still keyed); the real model not converted | 3aa8439, 7731c7f |
| 2 | Daemons voices: 737 of 811 clips "failed opening" (Inquisition 2 of 658) | every one of those files starts with the sound folder (`FOLDFDA `), without the `DATAFBIF` FileBurnInfo chunk that Relic's own files have; vgmstream skips whatever chunk comes first and expects the sound folder after it. Same codec and settings as the files that decode, so no codec is missing; letter case plays no part | `tools/pack_audio.py` hands such a file to vgmstream as a temporary copy with an empty FileBurnInfo chunk in front; WAV/AIFF/Ogg/MP3 under the `.fda` name go straight to ffmpeg; each failure says what the file is. `tools/vgmstream_setup.sh` builds the decoder. Tried with the real decoder on made-up silence in both layouts; no game file decoded. 19 of the files say 48 kHz, which the decoder treats as 44.1 kHz: listen to one | 70ca93a, 7731c7f |
| 3 | Tau showcase: 0 pictures, 7 models loaded | the roster held `bdg_tau_katadelivery_s1` (twin of an AdeptusMechanicus structure that is only a construction site which drops a unit). Spawned as a finished building it got no place in the world (`has no valid SpatialModel`), the skirmish AI then threw in `StructureSystem.GetIdentifier` and the battle was disposed (`SimulationException` in Player.log, the only one in all runs); after that nothing of any slot exists. Not the camera | the showcase leaves out structures whose data has no finished-building phase and names them; when nothing of the slot is left in the scene the report says so instead of blaming the camera; not run in the game | 04689fd |
| 4 | 6-12 entries per run without a picture | (a) map y runs against Unity world z (a building spawned at 98,-296 is drawn at x 98 z +296): the tour pulled its aim back the wrong way and looked at fogged ground (18 visits, 0 pictures in the Chaos run); (b) with no model drawn at all the photo code returned before asking the tour on, so the camera stayed at the empty place (Daemons: one move, then nothing); (c) slot 1 is played by the skirmish AI, which walks the spawned units off (Chaos Marines 180 m away within 40 s); (d) the on-screen test of the report used the wrong sign too | signs fixed (tour, slot 1's start, report); the tour checks where the middle of the screen landed and corrects it, goes to where the model stands now, units first, each entry once before any twice (3 visits at most), stays until the picture or 6 s (12 s while an overlay is there but not ready); pictures as soon as a model is ready (2 a second at most); a moving model is taken after 4 s and once more when idle; every entry without a picture ends with what became of its puppets (drawn as which model / appeared but no model mapped = mapping fault / never appeared); `ShowcaseNoAI=true` takes the AI off the slot (off by default: untried). Not run in the game | 04689fd, 9ecd1ba |
| 5 | Models photographed from behind; one figure with its arms out | from behind, by the scoring code (no run can confirm it yet): in a squad a member at the back has another member in every front line of sight, and a view from behind cost less than one model in the way; no pack sets `yaw`. Arms out: that figure is the squad's sergeant, drawn as another model, `aspiring_champion` (`spm_intercessorsgt*` in the Chaos mapping), and it stands the same way in its own picture. The model loaded with all 10 clips; its three idle clips are borrowed from the Space Marine sergeant (57 of its 71 source clips are) and do move its arms off the bind pose (upper arms 39 and 47 degrees, right forearm 128 at frame 0, the same in the GLB and the `.tyrm`). So the clip table is neither empty nor short and the plugin has a clip to play: what the picture shows is that borrowed clip on this model (a pack and conversion matter), unless the next run's photo line says `clip NONE` | the squad member with the clearest front view is photographed, from behind only as a last resort; the photo line gives yaw, heading and clip (still from behind with a front heading logged = the model itself faces backwards and its mapping needs `"yaw": 180`). Found on the way and fixed: a clip name of the mapping that is not in the model file gave no clip at all and left that model in its bind pose (now the next name is played and the missing one is named once). Not run in the game | 04689fd |
| 6 | this table | | | |

Also found: `out/runs/h02/factions/` already holds `dump_AdeptusMechanicus.txt` and `dump_Ork.txt`, so the run asked
for under "Open" below has been made.

## Open

| Request | Note |
|---|---|
| Building footprints: no mapping field for the ground a building model should cover | the plugin sizes a building by height only (`fit` / `height`); a wide low model on a narrow donor needs a second number |
| Building attack clips: turrets never play a fire clip | attack states are read from a unit puppet's `VisualPuppetController` (`plugin/Overlay.cs` `Decide`); buildings have none, so they only ever get idle (the same holds for commanders and vehicles without that component) |
| Per-pack `cards` table for donor picture keys that do not contain the donor stem (`Icon_UnitCard_SPM_Cyrus`) | partly: the plugin already reads `mapping.json` `"cards": {"<part of the key, lower case>": "<model>"}`, and `draft_art.py` now copies a top-level `"cards"` table of `sources.json` into `mapping.json` instead of dropping it on a redraft (ad74e9a); still missing: the list of such keys per donor (a Census run's `imagekeys.tsv` has them) and a game run that shows one replaced |
| Advisor voice set | `voices.json` `"advisor"` is read by the plugin; no pack names one yet and no run has listened for it |
| Donor data dumps for Ork and AdeptusMechanicus | needs one game run by the coordinator, see below |
| Stratagem text key form | unchanged from batch 1: needs a hover or a stratagem data dump |
| A mesh with a non-Latin name (`wraithwalker.whm`) | found while checking `whm_info.py` against the survey: it reads the name as Latin-1, the converter drops those letters, so the two spell it differently; take the name from the converter's report if it has to be listed |

### The run that is needed for the donor dumps

Any run that reaches a battle with the plugin loaded, with this line in the `[Test]` section (as a `key=value`
argument of `tools/testrun.sh`):

    DumpFaction=Ork,AdeptusMechanicus

Add `Census=true` and put one Ork-donor and one AdeptusMechanicus-donor pack in slots (`LobbySlots=1:dke,2:tau`)
to refresh the twin lists in the same run. Wanted back, from the run's `factions/` folder:
`dump_Ork.txt`, `dump_AdeptusMechanicus.txt` (and `twins_<id>.tsv`). `tools/pack_check.py` finds them by itself
under `out/runs/*/factions/` and then checks the Dark Eldar, Daemons and Tau unit keys, which it cannot today.
