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
(Batch 4 below changes both.)

## Batch 4 (branch `engine`)

| # | Request | Status | Commit |
|---|---|---|---|
| 1 | Projectile / adaptive projectile / combi copies were never used (`out/runs/b3`: every link read `''`) | cause found in the Patch 2 binary, not in the data: the link is the object field on the weapon asset, `WeaponSharedData.Projectile` (0x190), `.AdaptiveProjectile` (0x198), `.AttachedCombiWeaponSharedData` (0x220). `Register()` runs `WeaponSharedData.ModifySimulationData`, which writes `WeaponSharedSimulationData.ProjectileIdentifier` (0x190), `AdaptiveProjectileIdentifier` (0x198) and `AttachedCombiWeaponSimulationDataIdentifier` (0x168) from those fields' `_identifier` (objdump of the method at 0x18118BD1A-0x18118BF86; Cpp2IL's ISIL of it is cut short). A copy's simulation object is new and empty until its `Register`, and the old code compared those strings before registering, so every check failed although the object fields (set before `Register`) probably already linked the copies in b3. The battle reads the string: the `AdaptiveProjectile` extension's constructor looks up `sharedSimulationData+0x198` in the simulation registry. Explosions: `ProjectileData.ModifySimulationData` makes a new `aoe_<projectile id>` explosion from the projectile's own numbers (`CreateExplosionData`, `TransferSkirmishOverridesToExplosionData`) at every projectile `Register`, so the explosion copy (`exp_`) was dead code and is gone. Fix: swap the object fields, register, read the strings back: `projectile <copy> linked` / `adaptive projectile <copy> linked` / `combi <copy> linked` (or `NOT linked`) per weapon in the stats line, a count per pack (`hive <id>: ... projectile links read back after registration: N linked, M not linked`), the copy's `explosion aoe_prj_... impact .. blast .. ap ..`, adaptive sets `k of n in its simulation are copies`, other system data a projectile carries by class name; with `Census=true` a `census fire:` line the first time a pack slot fires each projectile id, saying whether it was the twin's copy. Done, not run in the game | acb2e05 |
| 2 | How many donor weapons use projectiles at all | counted from the shipped weapon assets (`WeaponConfigurations` bundles, UnityPy, non-null object fields; asset rip in `dow4-assets`, assumed to be Patch 2): SpaceMarine `wpn_spm_*` 30 of 131 (19 projectile, 3 adaptive, 10 combi; intercessor bolt rifles with auxiliary grenades, Invictor, Repulsor Executioner, Redemptor dreadnought, Gladiator, drop pod) plus 2 of 9 building weapons; Ork `wpn_ork_*` 23 of 110 (21 projectile, 3 combi; boyz stikkbombz, meganob rokkits, deff dread, gunwagon kannons, kopta, Gorkanaut, big bosses) plus 6 of 15 building weapons; AdeptusMechanicus 15 of 80 (Skorpius, Knight Castellan, Onager Dunecrawler, Kataphron destroyer), 0 of 6 building weapons; Necron 4 of 51 plus 1 of 7 building weapons. Ork stikkbombz thrown by an ability name `prjctl_ork_boyz_stikkbombz` in the ability's action; those stay the donor's (abilities are twinned, projectiles by id are not) | finding | - |
| 3 | units.json `cost` / `time` on the purchase price and build time | done, not run in the game: in each pack building copy (after the twin rewrite, never the donor's objects), for build options whose `Unit` is a twin of this pack with `cost` or `time` != 1: `UnitBuildOptionSimulationData._buildCost` (every resource, rounded to whole numbers) and `OVERRIDE_KEY_ResourceCost`, `_buildTime` and `OVERRIDE_KEY_Duration`, cache `_cachedCombinedBuildCost` cleared; the same fields of `ReserveBuildOptionSimulationData`; `time` also on `UnitRestorationOptionSimulationData.RestorationTime`. Requisition upkeep as before. The `stats` line is now written after the buildings and carries `price <old> -> <new> (override ...)` / `build time <old>-><new>` (with a count when several buildings make the unit) or `no build option of a pack building makes this unit`; after registration `price read back <unit> in <building>: ...` gives the game's own `BuildCost` / `BuildTime` getters. Buildings: unchanged (`buildings` `cost` = construction option `_buildCost` + override, `time` = construction points), they already worked. A multiplier that is not a positive number is now refused with a note (pack_check already said so) | acb2e05 |
| 4 | selftest / pack_check | schema unchanged (the keys were read before); selftest: `cost`/`time` pass, `time: 0` is listed (125 checks green) | acb2e05 |
| 5 | README "Unit numbers" | done | acb2e05 |

Test snapshot for the coordinator's run (scratch `packs-b3`, edited for this batch): Eldar `unit_spm_intercessor` gets
`time` 1.25 (cost 0.9, damage 0.7 as before), `unit_spm_invictor` `time` 0.8 (cost 0.85, damage 1.5); Dark Eldar
`unit_ork_shootaboy` `damage` 2, `cost` 1.5, `time` 1.5 and `unit_ork_meganob` `damage` 2, `time` 0.5.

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

## Batch 4, black bakes, re-bake, showcase gaps (branch `tools4`)

From the seven faction reviews of all converted models. "Not run" as above: nothing was converted, baked, rendered
or played for these. The bake was tried in Blender (5.2.4 and 5.3.1) on a made-up scene only
(`tools/bake_selftest.py`, run by `tools/selftest.py`); the measurements are read-only passes over the built
`out/glb/*.glb` and the source files.

| # | Fault | Cause found (measured) | Fix and status | Commit |
|---|---|---|---|---|
| 1a | Whole materials black: Tau `tau_broadside_up`, `tau_commander_a1`, `hammerhead_a1`, `tau_hq_alpha/bravo`, `tau_montka_a1`, `commtower1`; Eldar `wraithlord_body_unit`; Dark Eldar `bld_arena`, `bld_foundry`; Chaos `chaos_commandhq_hood`, `brick_tile_chaos`, `backpack_2`; Inquisition `bld_turret`; Daemons `daemonette`, `plaguebearer` legs | the faces lie outside the 0..1 square of their picture (tiled or offset coordinates) and Blender's bake writes a face only where its coordinates fall inside the picture; the exported material repeats, so those faces read texels nobody wrote. Share of the material's surface outside the square / black: `wraithlord_body_unit` 100 / 100 %, `tau_hq_alpha` 100 / 100 %, `tau_hq_bravo` 95 / 100 %, `tau_broadside_up` 94 / 99 %, `hammerhead_a1` 100 / 75 %, `dh_turret_heavy_bolter_02` 100 / 100 % (its missing `_default.wtp` is not the cause: the `.rsh` picture is there), `bld_arena` 90 / 99 %, `daemonets` 51 / 68 %. Same on the made-up scene with the old bake: a quad one tile over 100 % black, a mirrored one 100 %, a face crossing the edge 64 % | `tools/ua_bake.py`: such a material is baked a second time through the whole tile (source picture sampled with the wrapped coordinates into a picture the exported coordinates address), per material. On the made-up scene every row is 0 % black with colour errors of 3-4 of 255. Not run on a real model | bfcf5f3 |
| 1b | Black parts inside the picture: Chaos sorcerer staff, `chaos_thermo_rgb`, `chaos_temple_03`, Daemons `bloodthirster` axe | a hidden mesh that the last animation fades (alpha 0 at the bake frame) shares texels with a shown one and is baked over it: surface under such cover is 100 % black in all five models measured (sorcerer, bld_temple, bld_generator, bld_power_node, bloodthirster) against 1.5-22.5 % elsewhere. The source pictures are not black there (sorcerer staff: diffuse mean 78). Not explained: Eldar buildings have 90-100 % of their surface under such cover and are not black | faded meshes are baked at full alpha. Not run on a real model | bfcf5f3 |
| 1c | Sisters `bld_turret_large` untextured | one mesh without faces (`lf_03`) makes Blender's bake fail for every material (`Error: No faces found in the object "lf_03"`) | meshes without faces are left out of the bake and named. Not run on a real model | bfcf5f3 |
| 1d | A material whose source picture is missing | bakes black | drawn in the flat team colour (primary) with a `UA_CONVERT_WARN`; no model in the seven packs was shown to be this case | bfcf5f3 |
| 1e | Partly black surface inside the picture on models nobody reported (Daemons `flesh_hound` body 24 %, Chaos terminator shoulder pads 9-32 %, raptor cloth 32-38 %) | the source `.rsh` picture is black on exactly those texels (mean 1-5 of 255 there, 65-101 elsewhere): it is in the art as the importer reads it. Whether the original game draws those texels through a team-colour layer was not established | none; below the check's thresholds | - |
| 2 | The black-bake warning missed most of 1a and warned about materials only hidden meshes use | it counted black pixels of the baked picture (over 98 %) | `tools/glb_black.py <glb, folder or pack repo>... [--json] [--all] [--names]`: per model and material the share of the shown surface that is black (seven sample points per triangle through the texture's wrap mode, weighted by area, black = brightest channel under 4 of 255: what a bake leaves where it wrote nothing; at 12 and above dark art counts). Flags a material when whole meshes are black, when its surface outside the 0..1 square is black, or when most of it is black, each above a share of the model. The converter's `UA_CONVERT_WARN black bake` uses the same measure. Over the built packs it flags 42 models (list in the README of the batch report); not flagged, on purpose: `seraphim`, biker `head 5`, dreadnought `dark_apostle_parts` (hidden meshes only), `slaughterer` (`armsbt07 copy`, `wings copy`, `axe copy` cover 0.0 % of the shown surface), `fury`, `nurgling` (row 7). Possibly a false alarm: Inquisition `bld_hq` `support_shadow_*` (2.9 %, shadow planes) | bfcf5f3 |
| 3 | No way to convert again only what is black | | `tools/pack_rebake.sh <pack repo>...`: the models `glb_black.py --names` gives (plus `ALSO="..."`) are converted again with `FORCE=1 pack_convert.sh <repo> <models>`, then the sheets and those models' cards; `DRY=1` lists and writes only `out/dry-rebake-*.log`. Dry-run on all seven packs; the real run has never been made | 9dea7b8 |
| 4 | `unit_tau_commander` drawn as `fire_warrior_carbine` | the donor (AdeptusMechanicus Skitarii Marshal) is one vehicle with an escort of two models; the plugin gave the vehicle clone and the model clone the same id and `ModelAlias` kept the last one. Only that unit has both in the three donor dumps (SpaceMarine 0, Ork 0, AdeptusMechanicus 1 of each kind) | the escort's clone is named `<id>_escort`; a note is logged if two clones ever share an id again; the showcase knows such a unit by its vehicle. Compiles; not run | e17449b |
| 5a | Squad leaders and upgrade weapons never photographed | the roster had one unit per *first* model of a squad; a leader is a second model. Default Space Marine squads already hold a sergeant, but no roster entry asked for his picture; Ork squads get a nob only in the `_nob` variant | every pack model that is nobody's first model gets a squad that has it (one that is spawned anyway, else the best variant) and a roster entry of its own. Compiles; not run | 1c8e1cb |
| 5b | Structures spawned at x >= 198 never appeared; 5-8 buildings had no spot | those spots are in slot 2's yard, not slot 1's: on the test map a wall closes slot 1's yard at x 164 (map data), slot 2's AI builds there (pylons at 213..220,-333..-338, 242,-293, 256..261,-334 in the s03 runs). The spawned structures did get an entity (`spawns.tsv`) but in several runs no puppet; why not is not established | 25 building spots and 32 or 43 unit spots, all inside slot 1's yard, its lane and its square (`tools/showcase.sh`, made with `tools/showcase_spots.py --within`); three seconds after the spawn the plugin asks the game which structures have an entity and logs it. Compiles; not run | 1c8e1cb |
| 5c | Pictures blocked by scenery or a neighbour | the camera only looked for other pack models, each as a sphere of 0.6 x height + 0.5, at one pitch | three rays to the subject against the real bounds of the other models and of every drawn mesh around; 13 headings at pitches 25, 40 and 55 degrees, both front quarters before the sides; `view blocked: ...` when nothing is clear. Compiles; not run. Scenery is judged by renderer bounds (boxes), so a thing the box overstates can be taken for a blocker: the log names the first three | 1c8e1cb |
| 5d | `production1_s2` sized from its `_buildup` object (16.43 m against 11.06 m) | an upgraded tier of the Space Marine production buildings has no finished object: its data lists one phase object, `..._s2_buildup`, which draws it for as long as it stands (donor dump: `bdg_spm_production1/2/3_s2`). The overlay took it for a construction site, measured the object itself and grew the model out of the ground for 35 s | a site, preview or upgrade object is sized from the building's own finished object when one has been seen, else from the finished tier below it, else from itself, and sized again when a better measure appears; a one-object building is not grown. Compiles; not run | 1c8e1cb |
| 5e | `ShowcaseNoAI` never tried | it changed `BattleSetup.Slot.AIType` in the `Game.SetupBattle` prefix. From the Cpp2IL dump: `ServiceGame.SetupClient` has already turned that field into `BattleSetup.OperatorsConfig` (`CreateOperatorsConfig`, instruction 93; `Game.SetupBattle` is called at 552), and the battle is built from the operator list (`Battle..ctor` -> `BattleParticipantSystem..ctor` -> `AIOperator..ctor`; `AISystem..ctor` makes AI players for `GetAIs(Campaign)` and `GetAIs(Skirmish)` only). So as written it did nothing | the prefix now sets `AIType = None` on the slot's `AIOperatorConfig` in `BattleSetup.OperatorsConfig.Operators` as well; on by default for showcase runs (`NOAI=0` of `tools/showcase.sh` keeps the AI). Compiles; never run: if a showcase battle does not start, try `NOAI=0` first | 1c8e1cb |
| 6a | A 23-row sheet cannot be reviewed; dropped models still on sheets and cards | | `pack_sheet.sh` also writes pages of three model rows (`out/sheet-units-01.png`, ...; `tools/sheet_pages.py`) and leaves out GLBs whose model is not in `pack/sources.json`; portraits and cards likewise. Nothing is deleted | 9dea7b8 |
| 6b | `pack_check.py` listed every base-game voice set as missing | `SPEECH_ROOTS` was not set in that shell | says "speech root not set" instead | 9dea7b8 |
| 6c | One team colour per pack | | `sources.json` model entry `"teamcolour": "<file>"`; it is part of that model's stamp | 9dea7b8 |
| 6d | Markers and anchors exported through `show`; Daemons `fiend` lost 4 of 9 meshes silently | `fiend` calls its look animation plain `vis`, which the converter's default look does not take | `draft_art.py` reports a `show` name the finished look hides and a default look that drops meshes another vis animation shows (on today's seven packs: 0 and 0 reports; `fiend` as it was then: reported) | 9dea7b8 |
| 6e | `whm_info.py` collapsed meshes of one name | | one entry with `copies` and `each` (`tau_heavy_builder.whm`: `techmarine` x2, `helmet` x4) | 9dea7b8 |
| 7 | Near-black Daemons bodies | `daemonette`: bake fault of row 1a (68 % of the model exact black; its team-colour picture is 512x1024 against a 512x512 diffuse). `plaguebearer`: legs are row 1a (48 % of that material), body and arms are dark art (mean 30-37 of 255, colour 55,24,11). `fury`: not a bake fault (2 % exact black); its body has no dirt layer and a weak primary mask (mean 61 of 255), so the importer's team colour sum gives about 2 x mask x Primary = 23,19,16 with `daemons_of_chaos_undivided` (Primary 104,93,82); under `daemons_of_khorne` (124,16,18) it would be a dark red of the same depth. `nurgling`: neither, mean 73 (84,71,55), as bright as its source picture (77-82) | row 1a re-bake for daemonette and plaguebearer; per-model team colour (6c) changes the hue of fury and nurgling, not their depth | - |

Found on the way: 63 model jobs of the seven packs are already out of date against their stamps (tables changed
since the last build); the next `pack_all.sh` converts them with the new bake whether flagged or not. A model that
is up to date and not flagged is left alone: `CONVERTER_VERSION` was not raised.

## Batch 5, what the showcase pictures of all seven packs showed (branch `eng5`)

Compiled (0 errors) and `tools/selftest.py` green (207 checks); nothing of it has run in the game. Read from the
`t02-<id>` showcase runs (logs and pictures), the Cpp2IL dump and the pack tables.

| # | Fault | Cause found (evidence) | Fix and status | Commit |
|---|---|---|---|---|
| 1 | A column of cyan glyphs above the chest of every Tau model | the AdeptusMechanicus Noosphere buff (`StatusEffectType.NoosphereBuff` = 16), which every model standing in its own network carries. Evidence: `md_tau_skiranger_arquebus-max` has three effect entries in the log (`Level-Up` on `main`, `NoosphereBuff` on `spline03_JNT`, `IngrainedSuperiority`) and its picture shows the column at the chest; `md_tau_commander` has no `NoosphereBuff` entry and the battlesuit has no column, his escort has both. On infantry the entry is NAMED `StatusEffect_Anihilith_Corrupted` (a copied name; the status says what it is), on vehicles `StatusEffect_NoosphereBuff`. Why it is drawn with the donor hidden: `ModelInstanceVfxController.SpawnVisualEffect` asks `IEffectManager.SpawnVisualEffect(asset, attachment, ...)`, and a `VisualEffectPooledVFX` in single-instance / texture-binding mode (`UseSingleInstance`, `PlayTextureBinding`, `VfxTransformDataManager.Add`, `VFXMultipleInstanceBinder`) is ONE effect graph under the effect pool that is handed the position of each model's target bone every frame: no renderer of it is under the donor, so `forceRenderingOff` on the donor does nothing (the overlay re-hides the donor's renderers every 0.5 s and it stayed) | `pack.json` `"hideEffects"` (status or effect names) and `"keepEffects"`; `NoosphereBuff` is removed by default for every pack on AdeptusMechanicus; one `-> removed (pack list / donor default / Waaagh / samples the donor's mesh)` line per model and entry (the old 600-line cap cut the log: 601 lines in `t02-tau`). `Census=true`: a `photo effects:` line per picture names what is PLAYING (the controller's spawned flags) on the subject and over all the pack's donors. Unverified: that the list is filtered before the buff is first played for twins that keep donor model ids (it is for `md_<pack>_*` clones) | 9c00045 |
| 2a | Pictures all black or one surface (`tau vespid`, `dae soul_grinder`, `dae plaguebearer`, `sob canoness / confessor / living_saint / arcoflagellant`, `csm vindicator / terminator`, `inq death_cultist / justicar / terminator / terminator_incinerator`) | `Frame()` skipped every obstacle whose box held the camera (`if (o.B.Contains(cp)) continue;`, "a shell"), so a place inside a neighbouring building's or model's box counted as clear: all of those log `0 things in the line of sight` | a place inside any box (other pack models, scenery) or under the ground (`Physics.Raycast` down from above, and the subject's own floor) costs more than a view from behind and is taken only when all 39 have that fault, which is then said; the camera stays outside the sphere around the subject's box plus a margin; boxes the subject itself stands in are "rooms" (a camera outside one pays a little). Each `photo` line gives box, distance and what the camera is inside of. Whether the scene has ground colliders for the ray is unknown (it then falls back to the subject's floor height) | 9c00045 |
| 2b | `dae fiend` from behind though the log says `camera +35 degrees off the model's front` | the camera is placed from the overlay holder's forward, which already is the donor's facing turned by `yaw`; the model itself faces the other way under that holder (its source faces backwards). Of the 25 pages only `fiend` is clearly from behind (checked at full size: `inq interceptor`, `eld dark_reaper`, `dke scourge`, `csm dreadnought` are from the front) | **Wrong, taken back 2026-12-29:** the source faces forward (head at +Z, tail at -Z in every clip), and `"yaw": 180` made Fiends walk tail first in Daemons and Emperor's Children until the player saw it; the matches' `moves BACKWARDS` lines had said so. The `facing` line compares the yaw with the way travelled, not the mesh. First fix: pack table `"yaw": 180` for `fiend`. `Census=true`: `facing <pack>/<model>: moves along its front / moves BACKWARDS ...` from 40 samples of a moving model, so a match run names every such model for certain | 9c00045 |
| 3 | The Tau commander's two escort Fire Warriors stand inside him | the escort puppets are objects of their own (`scene:` lines: `md_tau_commander_escort ... chain [adm_skivanguard_plasmacaliv(Clone)]`, not under the vehicle's `adm_skimarshaluniq_base(Clone)`); the game stands squad members by their data's body size (`ModelSimulationData.BodyRadius` / `BodyToSpacing`, `VehicleSimulationData.BodyWidth/BodyLength/BodyToSpacing`), here a man-sized marshal: the photo lines put the escort 1.35 m from the commander's middle, and the battlesuit drawn over the marshal is wider than that | mapping key value `"none"`: the puppet is hidden, nothing drawn; keys are now tried against a clone's own puppet name (`tau_commander_escort`) before the donor model's. The escort still fights (its shots come from beside the commander) and its corpse is hidden like the others. Not done: scaling `BodyToSpacing` of the clone (would move the escort out instead; it also changes pathing) . **Undone 2026-12-30: the escort is drawn again, see "The Tau Commander's escort" below** | 9c00045 |
| 4 | Tall translucent blue walls across the Tau base | NOT the pack's shield model: `tools/whm_info.py` on `Tau_shield_generator.whm` and the built GLB list 9 opaque meshes (`object01..06`, `shield_gen01/02`, `tau_barracks`) inside a box of 8.5 x 8 x 9.5 units, drawn 6 m and 9 m high (photo lines: box middles at 6.61 and 8.22). It is the donor's shield itself: `ShieldingSystemService.OnShieldAdded` makes a `ShieldedAreaRepresentation` whose `_pooledEffect` is `ShieldedAreaData.VisualEffect`, a dome of `ShieldedAreaSimulationData.Radius` around `bdg_tau_shieldsmall_s1` (86,-348) and `bdg_tau_shieldlarge_s1` (110,-252): a working shield with health, drawn by the game for every faction | nothing to change in the tables (no hide list, no size); a blue energy dome suits a Tau shield generator. The photo camera standing in the dome wall is what made it a curtain | - |
| 5 | No test of a whole match | | `tools/matchrun.sh` + `tools/match_summary.py` (README); plugin: `Follow=<pack id>` camera (army from `EntityService.GetBattleSlotEntities` + `SpatialService.TryGetFloorPosition`, falls back to the puppets in the scene), voice counters (`voices <pack>: lines played N [...]; shouts without a line M [...]`), `lockeys.tsv` rows for pack keys with a source column (pack / prefix / donor / none), `imagekeys.tsv` rows `key, model, served or missed`, `models <pack>: drawn ... never drawn ...` every minute, HUD sprite list no longer capped at 450. The local slot IS AI-played in a lobby start on the test map (dow4-mods `diag/run43`: `lobby slot 1: local player ... AI Skirmish VeryHard`, decided after 568 s of play). Dry-checked: request JSON, arguments, the summary on `t02-eld`, `h02`, `run43` and a made-up run in the self-test. Never run: the script against the game, `Follow`, every new log line | 7efc386 |
| 6 | Five packs still show the donor's HUD | from `h02` (local slot on Tau): the AdeptusMechanicus HUD is 28 `ADM_HUD_*` sprites (atlases `ADM_UnitBar_Atlas`, `IngameHUDAtlas`) plus 24 shared `SM_HUD_*` and 2 `SPM_*`, none of them tinted (colour is in the pixels); the only coloured tints are on shared sprites: hue 43 sat 0.56 (gold selection frames, 14 sprites), hue 356 (red warnings), 120, 182-210. Screenshots: the AdeptusMechanicus frames are steel grey, the Space Marine ones stone grey with pale gold trim, so a hue band finds little to shift | `hud` gets `"minSat"` and `"wash"` (grey pixels of the named sprites take a hue); first-guess blocks for the five packs are in the batch report; `Census=true` now appends to each faction sprite's line what its pixels are (grey share, coloured share, hue range), so one run gives the real bands | ff060b1 |

## Batch 6 (AI), a pack slot's AI plays like its donor's (branch `eng6`)

Compiled (0 errors) and `tools/selftest.py` green; nothing of it has run in the game. Read from the match runs
`m01-eld`, `m01-tau`, `m02-tau` (and every earlier AI match), and the Cpp2IL dump. The audit, the choice and the
lines that prove each item in one run: [ai-ids.md](ai-ids.md).

| # | Fault | Cause found (evidence) | Fix and status |
|---|---|---|---|
| 1 | A pack slot never upgrades anything: no listening post stage 2 or 3, no power generator, no production building tier, no unit upgrade (every AI match run so far; stock slots in the same matches do) | not the AI: the scenario's per-slot `UpgradesWhitelist` (425 stock ids on the skirmish maps). `UpgradeSystem..ctor` registers for a slot exactly the listed upgrades when the list is not empty, and `RegisterUpgradeOptionsOnSlot` skips what is not registered, so a twin entity has no upgrade options at all. Holds for a human player on a pack slot too | `plugin/Whitelists.cs`: at `Game.SetupBattle` every pack slot's construction, production, research and upgrade lists get an entry per twin with its donor's status. `[Test] Whitelists=false` = as before. Unrun |
| 2 | `Could not find Whitelist entry for con_<pack>_...` (two lines per twin construction) | `ConstructionSystem.InitializeConstructionOptions` sets every construction option of a slot's faction up for the slot (twins have the donor's faction, so a stock donor slot gets them too) and warns when the slot's list does not name it; the option is then Visible. Not a restriction | same file: the entries are added (to stock slots as well, construction list only). The `con_tyr_*` lines are the Tyranid plugin's and stay |
| 3 | The AI wants no building upgrade and no unit upgrade | `BuildingUpgradeAgent.TryFindOption` / `WantToUpgrade` and `UnitUpgradeAgent.WantToUpgrade` compare the phase's upgrade ids (donor) with the ids of the slot's upgrade options (twin) by inlined string equality: no method to hook an argument of | the AI of a pack slot gets the donor's phase data copied with the pack's ids (`plugin/Ai.cs`, choice (b) in ai-ids.md). Unrun |
| 4 | Production building 2 and 3 are never urgent; desired structure and fortification counts are never found | two faults of the earlier hooks: `CanStructureProduceUnit` got only its unit id translated (donor building, twin unit: never equal), and `GetDesiredStructureCount` / `TryGetDesiredStructureCount` / `TryGetDesiredFortificationCount` got their id translated to the twin while the phase table has donor keys | gone with (b): both sides are the pack's ids. With `AiPhases=false` they are as they were |
| 5 | Every unit kind appears twice in the AI's list of what it owns | the `cacbe72` fix files each book entry under the donor id as well, and `FillOwnedUnitIdentifiers` iterates the keys | the second entry is only written for a pack whose AI is on donor ids (fallback or `AiPhases=false`) |
| 6 | Pack units fight with default AI settings (fight to death, behaviour utility) | `Blackboard.TryGetUnitSettings` looks the entity's id (twin) up in `IdentifierToUnitSettings` (donor keys) | twin keys added to the shared table, in both modes |
| 7 | A pack's AI never uses its bombardment or drop stratagem | `StratagemAgentContext.FindAvailableStratagem` looks the agents' compiled-in ids up in the stratagem system's (slot, id) table directly. This row said "the slot's entries are twins": wrong, they were the donor's until 2026-12-30, so the order found nothing | the twins of the listed ids are added to each agent's list, in both modes; since 2026-12-30 the table knows the twins too ([ai-ids.md](ai-ids.md#stratagems-the-slots-table)) |
| 8 | No way to see what an AI is doing | | `Census=true`: per pack slot and for one stock slot of each pack's donor faction, a line a minute `ai <pack or stock Faction> slot N: phase <i> <name>, army ..., income req/power now/required/target, noosphere, owns structures {..}, units {..}, production buildings, resource points, wants structures [..], building upgrades wanted [..], unit upgrades wanted [..], unit whitelist [..], purchases N, last [..]` (the last twelve orders of the purchase scheduler by agent); once per slot `N of M upgrades of the pack are registered`. `tools/match_summary.py`: `## AI: what every slot built (side by side)` |

Not covered: Necron `SteeleAgent` (owned entities against a constant); the AI's cost estimate of a pack whose
buildings have a cost multiplier (the build spots keep the donor option's costs); research done / wanted is not on
the blackboard (the census shows research orders in `last [...]` instead). The Tyranid plugin has faults 1 and 2 as
well (its own repo).

## Batch 7 (AI, AdeptusMechanicus donor) (branch `eng7`)

Compiled (0 errors) and `tools/selftest.py` green; nothing of it has run in the game. Read from `out/runs/m03-tau`,
`m03-eld`, `m02-csm`, `m02-dae`, the donor dump of `h02`, the Cpp2IL dump and `0Harmony.dll`. Details and the lines
that prove each item: [ai-ids.md](ai-ids.md), "Batch 7".

| # | Fault | Cause found (evidence) | Fix and status |
|---|---|---|---|
| A | The Tau slot (AdeptusMechanicus donor) stays in `phase 0 Ultra Early Game`, Noosphere 0, one production building, no unit bought | its relay and its production building are never built: both stay ghosts (`_preview` visuals for entities 1286 and 1300 all match). The AI's build request is never confirmed: `ConstructionScheduler.HandleStructureSpawned` compares the request's construction option (`bdg_adm_pylon_s1`, the donor's) with the spawned structure (`bdg_tau_pylon_s1`). The option is the donor's because the hooks on the systems' lookups never translated anything: HarmonyX writes `object[] __args` back for by-ref parameters only | typed prefixes on the 51 lookups, `[Test] SlotLookups=construction` (default; `all`, `off`); the spawn is announced to the scheduler under the other id when nothing was confirmed, `[Test] AiBuildConfirm`. Compiled, not run |
| B | Fewer unit kinds on the packs that do play (Chaos 4 of 6, Eldar 6 of 8) | fallback mode: no production building tier is ever bought (`3 (0 upgraded)` against `3 (3 upgraded)`), the upgrade agents compare donor ids of the phase with twin ids of the options; `CanStructureProduceUnit` half translated | `[Test] AiUpgrades` (the pack's ids appended to the donor phases' two upgrade lists), `AiProducers`, `AiDesiredCounts`. Compiled, not run |
| B2 | More power generators than the control | not an id fault: the pack slot held three power nodes, the control one | none |
| C | The phase copy cannot be built (`a CompositionItem put into a list reads back x0 priority 0`) | not done. Not known from the logs whether the interop `Add` or the interop read of a struct with a text field is the broken half | needs a game run to settle that, then the three struct lists (16-byte items: reference 0x0, int or float 0x8, int 0xC) written and read through the list's array (`il2cpp_gc_wbarrier_set_field` for the text), as `Ai.Requests` now reads the scheduler's. Should be its own run: switching the AI to pack ids changes everything at once |
| D | No way to see why a slot does not build | | census: `build requests N (Pending a, InProgress b, ...)`, `can produce [...]` per whitelisted unit, `noosphere .. (highest reached H)`, `build sites confirmed ...`, one `structure ... spawned as ...: confirmed a build request` line per building, `hive lookups (...)` counters; `match_summary.py` lists them |
| E | `tools/testrun.sh` and `tools/showcase.sh` ignored `DRY=1` | | both print what they would do and stop before any ssh; `testrun.sh`'s default pack list skips git worktrees. Checked with `bash -n` only |

Not covered: `OptionalUnitUpgrades` in the fallback (a struct list); `SlotLookups=all` (the other 48 lookups, among
them the capture of a neutral point) is there to try, not the default; a human-played Tau match (the HUD path does
not use the scheduler, so fault A should not exist there; no run shows it).

## Open

| Request | Note |
|---|---|
| Building footprints: no mapping field for the ground a building model should cover | the plugin sizes a building by height only (`fit` / `height`); a wide low model on a narrow donor needs a second number |
| Building attack clips: turrets never play a fire clip | done: `plugin/Combat.cs` reads attack states and targets from the simulation for everything without a `VisualPuppetController`; guns turn by `"aim"` in the mapping |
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

## Batch 8 (resource) (branch `eng8`)

A resource of its own for every pack ([parity-plan.md](parity-plan.md) section 2). The audit, the block's meaning,
the text keys and sprite names: [resources.md](resources.md). **Nothing of this batch has run in the game**; "done"
means it compiles, its tools are checked on made-up inputs (`tools/selftest.py`) and the game-side logic follows the
dump. (This section sits after "Open" so that it merges cleanly with batch 7, written at the same time.)

| # | Request | Status | Commit |
|---|---|---|---|
| 1 | Audit: every way the Ork, SpaceMarine and AdeptusMechanicus brokers earn their resource, which type, where a per-slot switch can cut it | done, from the dump ([resources.md](resources.md) section 2). Every reward of the three brokers is a method of the broker (`Plan` + message handlers) and can be skipped per slot. Found on the way: the SpaceMarine, AdeptusMechanicus and Necron brokers share one native function per handler (only `Plan` differs), so those hooks sit on one class and decide by slot; `GrantResource` multiplies every command point grant by the slot's `CommandPointsGrantMultiplier` itself; the Noosphere is not a resource; "command points per Noosphere node" is really "per conquerable held" | c82db5d |
| 2 | `plugin/Resource.cs`: `"resource"` block per pack (`name`, `blurb`, `donorIncome`, `income.kill/loss/time/damage/capture`), donor income off per slot for all three donors, the rule granted in the broker's plan step, a pack without the block unchanged, the scenario's income modifier honoured | done, not run in the game. Differences from the Tyranid plugin's Biomass: `FinalizeTick` is left running (it only adds up damage; the rule's `damage` reads that total), grants go out once a second (time and damage every fourth), `OnBattleSlotChanged` is used for captures. Kill semantics are Biomass's (fatal damage, attacker and victim slots both above 0 and different, `hero` = downed hero, reason `Kill`) | c82db5d |
| 3 | Names and HUD | texts: done, not run (`tooltip_resource_waaagh_title/_content`, `tooltip_command_point_counter_title/_content`, every key containing `waaagh` / `command_point`, `rec_<donor>_...` hints, and the donor's word in borrowed texts through the pack's `words`). Meter word: the Ork meter's WAAAGH! is sprites, not a text, so a pack supplies pictures `hud/<sprite name>.png` (names in resources.md section 4); `Hud.cs` now replaces any sprite that has such a picture, with or without a `hud` block (before: only sprites the block's name list covered). No art tool for the seven-letter word yet (the Tyranid plugin's `tools/make_hud.py` is the model) | c82db5d |
| 4 | Evidence: census line a minute per pack slot, `## Resource` in `tools/match_summary.py`, `tools/pack_check.py` checks, selftest | done: also a line per stock Ork / SpaceMarine / AdeptusMechanicus slot (meter and the damage its broker counted: the control, and the first measurement of what a stock slot earns), written with `Resources=false` too; pack_check section 7; 226 selftest checks green | c82db5d |
| 5 | `[Test] Resources` switch (default true) | done: false = no rule, no name, no income hooks; with `Census=true` the meters are still logged | c82db5d |
| 6 | Tables for the seven packs and the Tyranids | below and in `tools/resource_tables.json`; the pack repositories were not edited. `tools/pack_snapshot.py <dest>` writes test copies of the packs with the blocks added (for `PACKS=`) | this commit |

### The tables

First guesses, scaled so that a pack earns about what its donor is estimated to earn in a "fighting minute" (10
enemy models, 1/3 vehicle, 1/4 building, 1/10 hero killed; 8 own models lost; 6000 damage dealt; 1/4 point captured;
1 headquarters, 3 production buildings, 1 research centre, 1 redeployment building owned): about 3.5 Waaagh a minute,
about 0.5 command points a minute before the game's +60 %. Where those two targets come from and why they are
estimates: [resources.md](resources.md) section 6. The stock lines of the first census run replace them.

**Dark Eldar** (`dke`, `dow4-dark-eldar`; Ork / Waaagh). Fighting minute: 10 x 0.25 + 1/3 x 1.5 + 1/4 x 0.5 + 1/10 x 4.0 = 3.5.

```json
"resource": {
  "name": "Soul Essence",
  "blurb": "Torn from the dying: every enemy your raiders kill feeds it.",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.25, "vehicle": 1.5, "structure": 0.5, "manable": 0.25, "hero": 4.0 }
  }
}
```

**Chaos Daemons** (`dae`, `dow4-daemons`; Ork / Waaagh). Fighting minute: kills 10 x 0.15 + 1/3 x 1.0 + 1/4 x 1.0 + 1/10 x 2.0 = 2.28, losses 8 x 0.15 = 1.2: 3.5.

```json
"resource": {
  "name": "Warp Favour",
  "blurb": "The gods watch the slaughter: every death your host deals or suffers earns their favour.",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.15, "vehicle": 1.0, "structure": 1.0, "manable": 0.3, "hero": 2.0 },
    "loss": { "model": 0.15, "vehicle": 1.0, "hero": 2.0 }
  }
}
```

**Eldar** (`eld`, `dow4-eldar`; SpaceMarine / command points). Fighting minute: 0.10 + hq 0.05 + Soul Shrine (`researchcenter`) 0.15 + Webway Gate (`redeployment`) 0.10 = 0.40, kills 10 x 0.005 + 1/10 x 0.1 = 0.06: 0.46.

```json
"resource": {
  "name": "Psychic Might",
  "blurb": "Gathered by the seers over time; Soul Shrines and Webway Gates quicken it.",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.005, "hero": 0.1 },
    "time": {
      "perMinute": 0.1,
      "perStructure": { "hq": 0.05, "researchcenter": 0.15, "redeployment": 0.1 }
    }
  }
}
```

**Sisters of Battle** (`sob`, `dow4-sisters`; SpaceMarine / command points). Fighting minute: losses 8 x 0.03 = 0.24, Shrine of the Saint (`redeployment`) 0.10 + Sanctuary (`researchcenter`) 0.08 + chapel (`hq`) 0.05 = 0.23: 0.47.

```json
"resource": {
  "name": "Faith",
  "blurb": "Martyrdom and devotion: it grows with every Sister who falls and every shrine you hold.",
  "donorIncome": false,
  "income": {
    "loss": { "model": 0.03, "vehicle": 0.15, "hero": 0.3 },
    "time": {
      "perStructure": { "hq": 0.05, "researchcenter": 0.08, "redeployment": 0.1 }
    }
  }
}
```

**Inquisition** (`inq`, `dow4-inquisition`; SpaceMarine / command points). Fighting minute: 1/3 x 0.5 + 1/10 x 1.0 + 1/4 x 0.15 + 10 x 0.01 = 0.40, Librarium (`researchcenter`) 0.15: 0.55. "Research finished" is not an income source of the schema; the rate per Librarium stands in for it.

```json
"resource": {
  "name": "Sanction",
  "blurb": "Granted for purges: heroes, vehicles and monsters destroyed, and the Librarium's work.",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.01, "vehicle": 0.5, "structure": 0.15, "manable": 0.1, "hero": 1.0 },
    "time": {
      "perStructure": { "researchcenter": 0.15 }
    }
  }
}
```

**Chaos Space Marines** (`csm`, `dow4-chaos`; SpaceMarine / command points). Fighting minute: 10 x 0.03 + 1/3 x 0.2 + 1/4 x 0.15 + 1/10 x 0.4 = 0.44, captures 1/4 x 0.4 = 0.10: 0.54.

```json
"resource": {
  "name": "Dark Glory",
  "blurb": "Won by killing and by taking ground in the sight of the gods.",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.03, "vehicle": 0.2, "structure": 0.15, "manable": 0.05, "hero": 0.4 },
    "capture": 0.4
  }
}
```

**Tau Empire** (`tau`, `dow4-tau`; AdeptusMechanicus / command points). Fighting minute: 0.10 + 4 Drone Beacons (`pylon`) x 0.06 + hq 0.05 + 3 production buildings x 0.03 = 0.48. Every living pylon counts, connected to the network or not. `donorIncome: false` is as safe here as on a SpaceMarine donor (same broker code); with the AdeptusMechanicus-donor AI fault still open, `true` with these numbers halved is the cautious alternative.

```json
"resource": {
  "name": "Unity",
  "blurb": "The cadre's network: every Drone Beacon and building in it adds to the Greater Good.",
  "donorIncome": false,
  "income": {
    "time": {
      "perMinute": 0.1,
      "perStructure": { "hq": 0.05, "pylon": 0.06, "production": 0.03 }
    }
  }
}
```

**Tyranids (Biomass as it is today)** (`tyr`, `dow4-tyranids`; Ork / Waaagh). Fighting minute: 10 x 0.15 + 1/3 x 1.5 + 1/4 x 2.0 + 1/10 x 3.0 = 2.8.

```json
"resource": {
  "name": "Biomass",
  "donorIncome": false,
  "income": {
    "kill": { "model": 0.15, "vehicle": 1.5, "structure": 2.0, "manable": 0.5, "hero": 3.0 }
  }
}
```

### Runs wanted

One AI match per donor kind with the test copies, and one without the feature (the lines are in the batch report):
the `resource <id> slot 1:` lines should show income from the sources the table names and a rising meter, the
`resource stock slot N (<donor>)` line the donor's own pace beside it, `donor income calls skipped` above zero, no
`resource: ... failed` line, and `lockeys.tsv` the tooltip keys the game really asks.

## The Tau Commander's escort (2026-12-30, owner's report: his Fire Warriors are invisible)

Batch 5 row 3 had hidden them. The `"none"` entry is out of the Tau tables, so they are drawn as `fire_warrior_carbine`, and `unit_tau_commander`
has `"spacing": 2.2` in `units.json` (`plugin/Escort.cs`).

What was wrong, measured with the test order `track` (once a second: metres from the commander to each of them). His suit reaches 1.05 m from
its middle (idle, 95 % of the model), a Fire Warrior 0.49 m, so below about 1.5 m they touch.

| | when the squad appears | later, standing | walking |
|---|---|---|---|
| before (escort only made visible) | **1.22 m** | 2.2 m and more | 2.2 m and more |
| `BodyToSpacing` of the escort x2.2 (the way named in batch 5) | 2.7 m | 6 to 9 m behind him | 5 to 8 m behind him; gave up two of the narrow places |
| first version of 2026-12-30: only the ring they appear in x2.2 | 2.7 m | alone 1.83 m and more; **joined with a squad as near as 0.37 m, inside him** | 2.0 m and more on long walks |
| now: that ring, and room kept around him at rest | 2.7 m | 1.69 m and more, alone or with a squad, in 122 rests | the same |

**Where they appear.** `SpawnUtil` puts the models in a ring around the vehicle without a look at the vehicle's size. Only that ring is wider
(hook on `SpawnUtil.GetAverageModelSpawnParameters`, for the escort's own model id). Body, squad circle and pathing are the donor's. A larger
`BodyToSpacing` also widens the squad circle (3.0 to 5.6 m); that is what kept him out of the narrow places.

**At rest with a squad.** The first version missed this, and its report left it out: in `escort-1` a Fire Warrior stood 0.84 m from his middle for the
last 111 seconds. It is the game's own formation. When a squad has stopped, `RunAndGunSystem.ConsolidateGroup` packs its models around the squad's
middle. The list it packs holds infantry only; the commander is a vehicle, so a model can be given a place inside him, and nothing moves it away
again. A man-sized Marshal hides that. It hits the squad's own Fire Warriors as well as the escort. Now a place nearer than 2.1 m to him (0.95 x
`spacing`) is moved to the nearest free walkable one, and a squad that already stands with a model within 1.7 m of him closes up once more. When
that may happen (no path, no melee) stays the game's decision, and walking is not touched.

| six commanders, each joined with a squad from about 30 m away, then six short walks (`WHAT=joins`) | rests | with a model inside him (under 1.5 m) | nearest |
|---|---|---|---|
| first version (`[Test] StockEscort=true`, `escort-joins-old`) | 42 | **8**, four of them right after joining | escort 0.37 m, squad 0.67 m |
| now (`escort-joins-new`, `escort-joins-final`) | 42 and 43 | **0** | escort 1.89 m, squad 1.69 m |

Seen in the game (`tools/escort_test.sh`, AdmTest map, scripted orders; `tools/escort_rests.py` lists the rests of a run):

- Standing, walking, fighting, with each of the four weapons, with the larger escort (four), after the reinforcement ability, joined with a squad:
  nobody inside him in the pictures (`escort-all-final/sheet_states.jpg`; `escort-joins-final/sheet_joined.jpg` shows before and now).
- 32 more rests after short walks, alone and with a squad (`escort-stops-2`): 2.13 m and more. Once settled nobody shifts about: every distance stays the
  same to the end of the run.
- Narrow places: all legs through gaps about 6 m wide reached, in the same time as before (a few ticks either way).
- Dying: both fall beside him (`escort-dies`, first version; this part is unchanged). The carbine model's death move throws the body about 3 m backwards,
  so one who stood in front of him ends up at his feet. Every Fire Warrior with that gun dies like that; not changed.

What stays: **on the move** a model can brush through him for about a second while a joined squad turns round or comes to a halt: in the two runs 12 of
355 moving seconds had one nearer than 1.5 m (10 of 188 before), nearest 0.58 m. Eleven times it was one of the squad's own Fire Warriors, once one of
the escort (1.21 m); in `escort-stops-2` it happened once more to the escort (1.3 m, just after joining). With only his escort around him it was not
seen. Curing that means changing how the squad walks.

Same result when repeated: a recorded battle in which he is bought, joins a squad by his own ability and walks nine times was played again from the recording
with the escort code now on `main` (`escort-determinism-3`, commit 71698a5, build 6bb5ad79, `tools/determinism.sh` step H with `GRANT`). All 3841 ticks have equal checksums, and the
hook moved the same eight places in both. The replay named here before, `escort-determinism-2`, had run on the older build 48b33191, not on 78608e92 as was
written. An online match with it has not been played.

Cost, median time of a tick (62.5 ms are allowed), old way against now: 5.5 against 6.1 ms in the general run (`escort-final`, `escort-all-final`), 5.3 against
6.3 ms with six Commanders in squads (`escort-joins-old`, `escort-joins-final`). So 0.6 to 1.0 ms more in battles where the Tau play. Single runs: two
runs of the first version were as far apart from each other (5.5 and 6.3 ms, `escort-final` and `escort-1`).

Found on the way: every weapon upgrade of the Commander left a dead Commander lying behind him. Cured the same day in a task of its own
(`docs/weapon-upgrades.md`).

Not seen: an online match, and the computer player's Commander looked at from near. His "Drone Escort" ability and the "Accompanied by Fire
Warriors" line in the panel do not agree; the names belong to the Tau pass.

Runs (`out/runs/`, not in git), by the plugin they ran on:

| build | escort code | runs |
|---|---|---|
| 6bb5ad79 (71698a5) and 78608e92 | the one on `main`; the two differ only in the commit number written into the file | replay `escort-determinism-3` on the first; `escort-joins-final`, `escort-all-final` on the second |
| 48b33191 | an earlier version of the rest hook: it read the Commander's place a second time after the game had packed the squad, now the first reading is kept | `escort-joins-new`, `escort-all-2`, `escort-stops-2`, `escort-joins-old` (hook off, `StockEscort=true`), replay `escort-determinism-2` |
| 4b88e32e (495ba17) | first version, ring only | `escort-final`, `escort-dies` |
| 53f6d7b1 | first version | `escort-1`, `escort-stops-new`, `escort-gaps-new`, `escort-stops-old` (escort only made visible) |
| 5b5756f3 | the ways tried before it | `escort-gaps-a`, `escort-gaps-b`, `escort-gaps-old` (escort only made visible) |
