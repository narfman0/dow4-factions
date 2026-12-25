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
| 1 | `damage` scaled only `WeaponSharedData.Damage`: also `AreaBlastDamage` (+ `OVERRIDE_KEY_BlastDamage`), `DamagePerSec` (+ `DamageDecreasePerSec`; the dump has no separate per-minute number, `DamagePerMinute` is a flag), the weapon's projectile (`_impactDamage`/`_blastDamage` + `OVERRIDE_KEY_ImpactDamage`/`_BlastDamage`), the explosion it names by `ExplosionIdentifier` (own values and its `AreaOfEffect`), adaptive projectile sets and the combi weapon; shared assets are copied per twin, only when `damage` != 1 or `ap` != 0, and the weapon's simulation ids (`ProjectileIdentifier`, `AdaptiveProjectileIdentifier`, `AttachedCombiWeaponSimulationDataIdentifier`) are pointed at the copies (only when they named the donor asset; otherwise the stats line says so). `StatsNoProjectiles=true` turns the copies off | done, not run in the game | c08933d |
| 2 | AI rating of twins | done, not run in the game: `_rating`, `OVERRIDE_KEY_Rating` and `RatingForSkirmish` (when >= 0) x squad ratio x sqrt(hp x damage); reasoning in the README | c08933d |
| 3 | units.json combat keys `armor` (+points, 0-10, `_armor` + `OVERRIDE_KEY_Armor`), `invuln` (`_invulnerabilitySave` + override), `ap` (+points on weapons, projectiles, explosions), `melee` (`IsMeleeSpecialist`), `tag` (`CombatSimulationData.Tag`), `concealed` (`CombatSimulationData.ConcealedRange`), `aoc` (`_armourOfContempt` of models/vehicles + override, `ArmorOfContemptMultiplierPerModelKill`, 0 clears `GainArmorOfContemptPerKill`); absent keys change nothing | done, not run in the game | c08933d |
| 4 | Proof in one run: a `stats <unit>` line per twin with every changed field old->new (weapons, projectiles, explosions, rating included); with `Census` a `combat <unit>` line per twin with combat keys, read from the live `DamageModel` (tag, size, armour, melee, invulnerable save, Armour of Contempt, visibility stats, concealed/invisible range, max health) and the registered unit data | done, not run in the game | c08933d |
| 5 | `tools/pack_check.py` section 6 (types, ranges, tag names, unknown keys, ids) and selftest cases | done; every current pack's `units.json` reports 0 problems | c08933d, 7731c7f |
| 6 | README section "Unit numbers" with the combat math | done | committed with this table |

Found on the way, not changed: unit `cost` scales only requisition upkeep and unit `time` is read but applied
nowhere; the price and build time of a unit live in its build option data, which the plugin leaves at the donor's.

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
